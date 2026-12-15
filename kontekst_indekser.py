# ---------------------------------------------------------------------------
# kontekst_indekser: verdsettelse av aksjeindekser med bordets A, Ad og Ar
# (Frodes bestilling 15.12.2026: «Kan vi beregne en rå A for indekser som
# OSEBX, SP og Nasdaq basert på P/E og P/B. Og så hente ut detrendet a og
# rullende a fra denne?»). Observasjon, ikke flagg, ikke shadow-data, og IKKE
# koblet inn i kontekstlista i shadow_challenger.py. Om den skal med på bordet,
# er Frodes beslutning.
#
# KRITERIER, skrevet 15.12.2026 FØR første kjøring:
#   K1  Bare gratis kilder uten innlogging, konto eller API-nøkkel. Ingen tall
#       fylles inn for hånd, og ingen serie settes sammen av flere kilder.
#   K2  A, Ad og Ar er bordets egne formler, IMPORTERT fra kontekst_miners
#       (som har dem kopiert ord for ord fra priser.py, der de er fryst), på
#       log(verdsettelsesmål) per måned. Ingen ny definisjon: rå A er
#       persentilen mot hele egen historikk opp til hver måned, Ad persentilen
#       av residualet etter en lineær trend tilpasset bare på det som var kjent
#       da, Ar persentilen i et rullende vindu på 120 måneder. Høy A betyr
#       billig, slik høy A betyr lav pris for et råvaresegment.
#   K3  Et mål får A bare med minst 60 månedlige observasjoner (MIN_HIST i
#       bordet). Ellers står det som «mangler» med grunnen og nærmeste
#       alternativ, og uten tall.
#   K4  Ingen deflatering: P/E og P/B er forholdstall der begge ledd er
#       nominelle, så inflasjonen faller bort av seg selv.
#   K5  Ingen flagg. Bunnregelen (A og Ad over 80) er testet på råvarepriser,
#       ikke på verdsettelse av aksjeindekser.
#
# KILDER, kartlagt 15.12.2026:
#   S&P 500 P/E   Robert Shillers ie_data.xls (shillerdata.com), månedlig fra
#                 1871. P er månedssnittet av daglige sluttkurser, E er
#                 inntjening siste tolv måneder, interpolert fra kvartal, og de
#                 siste månedene er S&P-estimater. E kommer med noen måneders
#                 etterslep; måneder uten E brukes ikke.
#   S&P 500 CAPE  Samme fil (pris delt på tiårssnittet av realinntjening).
#                 Tatt med som nærmeste alternativ fordi P/B ikke kan hentes.
#                 Det er IKKE P/B.
#   S&P 500 P/B   multpl.com er den eneste gratis kilden (kvartalsvis fra
#                 1999), og den nektet tilkobling (ECONNREFUSED) både herfra
#                 og fra en annen maskin 15.12.2026. Andre: GuruFocus krever
#                 innlogging, YCharts er betalt og har avsluttet serien.
#   Nasdaq        Ingen gratis månedshistorikk funnet for verken Nasdaq-100
#                 eller Composite. Siblis Research viser gratis bare ti
#                 årsslutt-tall for Nasdaq-100 (P/E), resten er betalt.
#                 ChartRow har bare dagens P/E og P/B (fra QQQ).
#   OSEBX         Ingen gratis historikk funnet. Börsdata har ti år P/E og P/B,
#                 men krever innlogging. Euronexts faktaark har bare dagens
#                 tall.
#
# Xls-fila leses med xlrd, som IKKE står i requirements.txt. Skal modulen
# kjøres i Actions, må xlrd legges til der først.
#
# Kjøres for hånd: py -X utf8 kontekst_indekser.py  (skriver indekser.json)
# Har samme kjor(lager, note) som kontekst_masse, så den kan kobles inn med én
# linje hvis Frode vil.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import re
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from kontekst_miners import _expanding_pct, _detrend, _rolling, _r, MIN_HIST

FIL = "indekser.json"
SHILLER_SIDE = "https://www.shillerdata.com/"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
VIS_MND = 180

MANGLER = {
    "spx_pb": {
        "grunn": "multpl.com er eneste gratis kilde (kvartalsvis fra 1999) og nektet tilkobling "
                 "15.12.2026. GuruFocus krever innlogging, YCharts er betalt.",
        "alternativ": "CAPE fra samme Shiller-fil er tatt med som nærmeste gratis verdsettelsesmål. "
                      "Kommer multpl tilbake, kan P/B bygges som månedlig pris delt på siste kjente "
                      "bokførte verdi per aksje (kvartalsvis), med 27 års historikk."},
    "ndx_pe": {
        "grunn": "Ingen gratis månedshistorikk for Nasdaq-100 eller Composite. Siblis Research gir "
                 "gratis bare ti årsslutt-tall (Nasdaq-100), som er for lite for A (minst 60 måneder).",
        "alternativ": "Betalt: Siblis Research (månedlig fra 1995). Gratis: dagens P/E fra ChartRow "
                      "(QQQ), uten historikk. Eller en serie vi bygger selv fra QQQ-beholdningene, "
                      "som krever regnskapstall per selskap bakover."},
    "ndx_pb": {
        "grunn": "Ingen gratis historikk for P/B på Nasdaq-100 eller Composite.",
        "alternativ": "Samme som for P/E: betalt hos Siblis, eller bare dagens tall gratis."},
    "osebx_pe": {
        "grunn": "Ingen gratis historikk funnet. Börsdata har ti år, men krever innlogging; "
                 "Euronexts faktaark har bare dagens tall.",
        "alternativ": "Börsdata (konto, Frodes valg). Ødegaards «Empirics of the Oslo Stock "
                      "Exchange» har årlige tall for hele børsen, men årlig gir under 60 "
                      "observasjoner, så A kan ikke regnes med bordets definisjon."},
    "osebx_pb": {
        "grunn": "Som for P/E: ingen gratis historikk funnet.",
        "alternativ": "Börsdata (konto, Frodes valg)."},
}


def _norsk_dato():
    return dt.datetime.now(ZoneInfo("Europe/Oslo")).date()


def hent_shiller():
    """Finn gjeldende ie_data.xls fra forsiden (lenken har versjonsnummer) og les den."""
    side = requests.get(SHILLER_SIDE, headers=UA, timeout=60)
    side.raise_for_status()
    m = re.search(r'href="([^"]*ie_data\.xls[^"]*)"', side.text)
    if not m:
        raise ValueError("fant ikke ie_data.xls på shillerdata.com")
    url = m.group(1)
    url = "https:" + url if url.startswith("//") else url
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    return r.content, url.split("?")[0]


def les_shiller(innhold):
    d = pd.read_excel(io.BytesIO(innhold), sheet_name="Data", header=None, skiprows=8)
    d = d.iloc[:, [0, 1, 3, 12]]
    d.columns = ["dato", "P", "E", "CAPE"]
    d = d[pd.to_numeric(d["dato"], errors="coerce").notna()].copy()
    for k in d.columns:
        d[k] = pd.to_numeric(d[k], errors="coerce")
    # Shiller skriver oktober som 2026.1 og november som 2026.11.
    aar = np.floor(d["dato"]).astype(int)
    mnd = np.rint((d["dato"] - aar) * 100).astype(int)
    d.index = pd.PeriodIndex([f"{a}-{m:02d}" for a, m in zip(aar, mnd)], freq="M")
    if not d.index.is_unique or (mnd < 1).any() or (mnd > 12).any():
        raise ValueError("uventet datoformat i ie_data.xls")
    pe = (d["P"] / d["E"]).where(d["E"] > 0).dropna()
    return {"pe": pe, "cape": d["CAPE"].dropna(), "pris_til": str(d["P"].dropna().index[-1])}


def maal(id_, navn, serie, kilde, kilde_url, merknad):
    serie = serie.dropna().sort_index()
    if len(serie) < MIN_HIST:
        raise ValueError(f"{id_}: {len(serie)} måneder, under {MIN_HIST}")
    lv = np.log(serie.values)
    A = (1 - _expanding_pct(lv)) * 100
    Ad, Ar = _detrend(lv), _rolling(lv)
    rad = lambda i: {"t": str(serie.index[i]), "verdi": _r(serie.iloc[i], 2),
                     "A": _r(A[i]), "Ad": _r(Ad[i]), "Ar": _r(Ar[i])}
    hver_des = [i for i, p in enumerate(serie.index) if p.month == 12] + [len(serie) - 1]
    v = serie.values
    return {
        "id": id_, "navn": navn, "status": "live", "kilde": kilde, "kilde_url": kilde_url,
        "frekvens": "månedlig", "fra": str(serie.index[0]), "til": str(serie.index[-1]),
        "n_mnd": int(len(serie)), "merknad": merknad,
        "siste": rad(len(serie) - 1),
        "fordeling_hele": {"min": _r(v.min(), 2), "p10": _r(np.percentile(v, 10), 2),
                           "median": _r(np.median(v), 2), "p90": _r(np.percentile(v, 90), 2),
                           "max": _r(v.max(), 2)},
        "serie": [rad(i) for i in range(max(0, len(serie) - VIS_MND), len(serie))],
        "aarlig": [rad(i) for i in sorted(set(hver_des))],
    }


def mangler(id_, navn):
    return {"id": id_, "navn": navn, "status": "mangler", **MANGLER[id_]}


def beregn(shiller_innhold, shiller_url, idag=None):
    s = les_shiller(shiller_innhold)
    kilde = "Robert Shiller, ie_data.xls (shillerdata.com)"
    spx = [
        maal("spx_pe", "P/E, siste tolv måneders inntjening", s["pe"], kilde, shiller_url,
             "Månedssnitt av kursen delt på inntjening siste tolv måneder. E kommer med etterslep, "
             f"så siste P/E er fra måneden før E mangler (kursen går til {s['pris_til']})."),
        maal("spx_cape", "CAPE (Shiller P/E10), nærmeste alternativ til P/B", s["cape"], kilde,
             shiller_url,
             "Realkurs delt på tiårssnittet av realinntjening. Tatt med fordi P/B ikke kan hentes "
             "gratis; det er ikke P/B."),
        mangler("spx_pb", "P/B"),
    ]
    return {
        "laget": str(idag or _norsk_dato()),
        "definisjon": ("A, Ad og Ar er bordets egne formler (priser.py, importert via kontekst_miners) "
                       "på log(verdsettelsesmål) per måned, uten deflatering. Høy verdi betyr billig "
                       "mot egen historikk: A mot hele historikken, Ad mot en lineær trend tilpasset "
                       "på det som var kjent da, Ar mot siste 120 måneder. Minst 60 måneder kreves."),
        "observasjon": True, "flagg": False,
        "indekser": [
            {"id": "spx", "navn": "S&P 500", "maal": spx},
            {"id": "ndx", "navn": "Nasdaq-100 (ingen gratis historikk for Composite heller)",
             "maal": [mangler("ndx_pe", "P/E"), mangler("ndx_pb", "P/B")]},
            {"id": "osebx", "navn": "OSEBX",
             "maal": [mangler("osebx_pe", "P/E"), mangler("osebx_pb", "P/B")]},
        ],
    }


def kjor(lager, note=print):
    try:
        tekst = json.dumps(beregn(*hent_shiller()), ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(FIL)
        if t is None:
            lager.opprett(FIL, tekst)
        elif t != tekst:
            lager.erstatt(FIL, tekst, sha)
        note(f"   kontekst {FIL}: skrevet")
    except Exception as e:
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    ut = beregn(*hent_shiller())
    with open(FIL, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ut, ensure_ascii=False, indent=1) + "\n")
    for ind in ut["indekser"]:
        for m in ind["maal"]:
            if m["status"] == "live":
                s = m["siste"]
                print(f"{ind['navn']:8} {m['id']:9} {m['fra']}..{m['til']} n={m['n_mnd']:5}  "
                      f"verdi {s['verdi']}  A {s['A']}  Ad {s['Ad']}  Ar {s['Ar']}")
            else:
                print(f"{ind['navn'][:8]:8} {m['id']:9} mangler")
    print(f"skrevet {FIL}")
