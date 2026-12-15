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
#   Tillegg 15.12.2026, etter Frodes «Søk bredere»: Nasdaq-100 og Norge fra
#       WorldPERatio, bare fra fondenes start (se under). Samme K1 til K5.
#       Sonden sonde_kjor_cape_spx.py prøvde CAPE som signal: ingen nivå kunne
#       prøves, fordi det er for få episoder etter 1956.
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
#   Nasdaq-100 P/E  WorldPERatio (worldperatio.com/index/nasdaq-100/) legger
#                 hele serien i sidekoden, månedlig fra 1990-05, regnet på
#                 QQQ-fondet med faktaarkmetoden (vektet harmonisk snitt, uten
#                 tapsbedrifter). Siste punkt er dagens verdi (oppdateres
#                 daglig). Kontrollert 15.12.2026: november 28,53 mot Siblis
#                 28,61, desember 23,89 mot ChartRows faktaarkmetode 23,7.
#                 BARE FRA 1999-03 BRUKES: QQQ startet da, og kilden for tallene
#                 før er ukjent. Samme nettsted skjøter S&P 500 fra Shiller
#                 (til 1992) med SPY (fra 1993), og SPY-delen ligger rundt 23
#                 prosent lavere og bommer helt i 2008/09 (11 mot Shillers 59
#                 til 124). En skjøt av to metoder gir feil A, derfor bare
#                 fondsperioden. Composite finnes ikke der.
#   Norge P/E     WorldPERatio (area/norway), MSCI Norway via NORW-fondet,
#                 brukt fra 2010-11 (fondets start) av samme grunn. Det er
#                 IKKE OSEBX: MSCI Norway har rundt et dusin store selskaper.
#                 OSEBX selv har ingen gratis historikk: Börsdata krever
#                 innlogging, Euronexts faktaark har bare dagens tall.
#   VARSEL        WorldPERatio viser også P/E 4,2 for MSCI Emerging Markets og
#                 0,25 for Brasil 14.12.2026, som er åpenbart feil. Feltet
#                 hopp_siste_mnd_pst viser endringen siste måned, så et brudd
#                 synes.
#   P/B           Ingen gratis historikk for noen av de tre.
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
    "ndx_pb": {
        "grunn": "Ingen gratis historikk for P/B på Nasdaq-100 eller Composite. Siblis Research "
                 "har den betalt; ChartRow viser bare dagens tall (7,3 den 14.12.2026).",
        "alternativ": "Betalt hos Siblis, eller bare dagens tall gratis."},
    "osebx_pe": {
        "grunn": "Ingen gratis historikk for OSEBX. Börsdata har ti år, men krever innlogging; "
                 "Euronexts faktaark har bare dagens tall.",
        "alternativ": "MSCI Norway (P/E via NORW, WorldPERatio) står under Norge. For OSEBX selv: "
                      "Börsdata (konto, Frodes valg)."},
    "osebx_pb": {
        "grunn": "Som for P/E: ingen gratis historikk funnet.",
        "alternativ": "Börsdata (konto, Frodes valg)."},
}


WPE = {"ndx": ("https://worldperatio.com/index/nasdaq-100/", "1999-03", "QQQ"),
       "nor": ("https://worldperatio.com/area/norway/", "2010-11", "NORW")}
MND = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July",
                                    "August", "September", "October", "November", "December"], 1)}


def hent_worldperatio(url):
    """Månedlig P/E fra serien detailPE_data i sidekoden. Måned m er JavaScript-måned m-1."""
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    m = re.search(r"detailPE_data\s*=\s*\[(.*?)\];", r.text, re.S)
    if not m:
        raise ValueError(f"fant ikke detailPE_data på {url}")
    pkt = re.findall(r"Date\.UTC\((\d+),\s*(\d+),\s*\d+\)\s*,\s*(-?[\d.]+)", m.group(1))
    s = pd.Series([float(v) for *_, v in pkt],
                  index=pd.PeriodIndex([f"{a}-{int(b) + 1:02d}" for a, b, _ in pkt], freq="M"))
    if not s.index.is_unique or not s.index.is_monotonic_increasing:
        raise ValueError(f"uventet rekkefølge i serien på {url}")
    d = re.search(r"calculated on (\d{1,2}) ([A-Z][a-z]+) (\d{4})",
                  re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", r.text)).replace(" ,", ","))
    dato = f"{d.group(3)}-{MND[d.group(2)]:02d}-{int(d.group(1)):02d}" if d else None
    return s, dato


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


def maal_wpe(id_, navn, nokkel, wpe):
    url, fra, fond = WPE[nokkel]
    serie, dato = wpe[nokkel]
    hel = serie
    serie = serie[serie.index >= pd.Period(fra, "M")]
    ut = maal(id_, navn, serie, "WorldPERatio (worldperatio.com), fra fondet " + fond, url,
              f"Regnet på {fond}-fondet med faktaarkmetoden (vektet harmonisk snitt, uten "
              f"tapsbedrifter). Brukt fra {fra}, da fondet startet; WorldPERatio har tall fra "
              f"{hel.index[0]}, men kilden for dem er ukjent. Siste måned er dagens verdi "
              f"({dato}), ikke et månedssnitt.")
    ut["siste_dato"] = dato
    ut["hopp_siste_mnd_pst"] = _r(100 * (serie.iloc[-1] / serie.iloc[-2] - 1), 1)
    return ut


def beregn(shiller_innhold, shiller_url, wpe, idag=None):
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
            {"id": "ndx", "navn": "Nasdaq-100 (Composite finnes ikke gratis)",
             "maal": [maal_wpe("ndx_pe", "P/E, siste tolv måneder (QQQ)", "ndx", wpe),
                      mangler("ndx_pb", "P/B")]},
            {"id": "nor", "navn": "Norge, MSCI Norway (ikke OSEBX)",
             "maal": [maal_wpe("nor_pe", "P/E, siste tolv måneder (NORW)", "nor", wpe)]},
            {"id": "osebx", "navn": "OSEBX",
             "maal": [mangler("osebx_pe", "P/E"), mangler("osebx_pb", "P/B")]},
        ],
    }


def hent_alt():
    return (*hent_shiller(), {k: hent_worldperatio(v[0]) for k, v in WPE.items()})


def kjor(lager, note=print):
    try:
        tekst = json.dumps(beregn(*hent_alt()), ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(FIL)
        if t is None:
            lager.opprett(FIL, tekst)
        elif t != tekst:
            lager.erstatt(FIL, tekst, sha)
        note(f"   kontekst {FIL}: skrevet")
    except Exception as e:
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    ut = beregn(*hent_alt())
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
