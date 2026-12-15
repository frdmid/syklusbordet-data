# ---------------------------------------------------------------------------
# sonde_kjor_indekser_ndx_oslo: gir bordets A og Ad paa P/E et signal for
# Nasdaq-100 og Oslo?
#
# Frodes bestilling 15.12.2026: "Kjoer sonder for nasdaq og oslo ogsaa",
# etter CAPE-sonden for S&P 500 (sonde_kjor_cape_spx.py), med de samme
# vanlige kravene: ulike nivaaer for signal og flere holdetider.
#
# KJOERES LOKALT og staar i sonder_ferdige.txt fra foerste kjoering, som
# CAPE-sonden. Utskrift i sonder/indekser_ndx_oslo.txt og .json.
#
# HVA SOM MAALES
#   Signalet: bordets A og Ad (kontekst_miners, kopi av de frosne formlene i
#   priser.py) paa log(P/E), maanedlig, fra kontekst_indekser.hent_worldperatio:
#     Nasdaq-100  P/E paa QQQ, brukt fra 1999-03 (fondets start)
#     Norge       P/E paa MSCI Norway via NORW, brukt fra 2010-11
#   Former: "A og Ad >= T" og "Ad >= T", T = 70, 75, 80, 85, 90.
#   Holdetider h = 1, 3, 6, 9, 12, 24, 36 og 60 maaneder.
#   Utfall, NOMINELT i fondets valuta (grunnraten maales likt i samme
#   periode, saa inflasjonen faller i stor grad bort i sammenligningen):
#     Nasdaq-100  HOVED: QQQ utbyttejustert (USD). KONTROLL: ^NDX kursindeks.
#     Oslo        HOVED: OSEBX.OL (hovedindeksen, GI med utbytte, NOK), fra
#                 2013-03 hos Yahoo; lukkekursene er i orden (se loggen
#                 07.12.2026 om aapningskursen, som ikke brukes her).
#                 KONTROLL: NORW utbyttejustert (USD), fondet P/E-en er
#                 regnet paa.
#   P/E-en er for MSCI Norway, ikke OSEBX. Utfallet paa OSEBX maaler om
#   verdsettelsen av de store norske selskapene sier noe om hovedindeksen.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst
#   15.12.2026 15:22: 0 feil, 1 eldre advarsel som ikke gjelder dette):
#   Yahoo-dagsbarer leses med dato i boersens tidssone (_dagskurs i
#   kontekst_miners), og maanedskursen er siste sluttkurs i maaneden.
#   WorldPERatio merker maaned m med den siste verdien i maaneden (dagens
#   verdi for inneverende maaned), regnet paa amerikanske sluttkurser, altsaa
#   kjent tidligst 22:00 norsk tid (21:00 i ukene USA og Europa har ulik
#   sommertid) siste handelsdag. Da er Oslo stengt. Signalet for maaned t
#   handles derfor foerst ved utgangen av maaned t+1 (PUBL = 1), for begge.
#   Inneverende maaned (desember 2026) kuttes, i norsk tid.
#   Usikkerhet: det er ikke kjent om WorldPERatio sin historikk er punkt i
#   tid (inntjening slik den var kjent da) eller regnet senere.
#
# EPISODER: foerste maaned signalet er paa etter minst 12 maaneder uten.
#   Grunnraten er ALLE maaneder med skaar i samme periode, maalt likt.
#
# KRITERIENE, SKREVET FOER KJOERING (de vanlige, som i masse- og CAPE-
# sonden):
#   K1  Hovedutfallet, begge halvdeler av perioden med skaar: paa h = 12 OG
#       h = 24 maa episodenes median vaere over grunnratens median, og minst
#       60 prosent positive, i HVER halvdel, med minst 4 episoder per halvdel.
#   K2  Kontrollutfallet, hele perioden: paa h = 12 OG h = 24 maa
#       episodenes median vaere over grunnratens median, med minst 3
#       episoder.
#   K3  Anbefalt nivaa er det laveste T som bestaar K1 og K2, per form.
#   K4  Sonden endrer INGENTING paa bordet.
#
# TELT FOER KRITERIENE BLE SKREVET (bare naar signalet er paa, ingen utfall
# sett): Nasdaq-100 har 3 episoder (2004, 2008-10, 2010) for alle T, alle i
# foerste halvdel. Norge har 1 til 2 (2017/2018, 2021/2022). K1 KAN DERFOR
# IKKE PROEVES for noen av dem, og sonden er i praksis BESKRIVENDE. Det
# skrives som "for faa episoder", adskilt fra "proevd og falt". Kriteriene er
# likevel de vanlige og er ikke tilpasset dataene.
#
# BESKRIVENDE TILLEGG, avgjoer ingenting:
#   a) Alle maaneder signalet er paa, mot grunnraten (overlappende maaneder,
#      ikke uavhengige observasjoner).
#   b) WorldPERatio sin HELE serie, ogsaa aarene foer fondene startet, der
#      kilden er ukjent (Nasdaq-100 fra 1990, Norge fra 1994). Utfall:
#      ^NDX for Nasdaq og OBX.OL (fra 2004) for Oslo.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import sys

import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
from kontekst_indekser import hent_worldperatio, WPE  # noqa: E402
from kontekst_miners import _expanding_pct, _detrend, _dagskurs  # noqa: E402
from sonde_kjor_cape_spx import episoder, maal, kort, vurder, samlet  # noqa: E402

OSLO = ZoneInfo("Europe/Oslo")
NAA = pd.Period(dt.datetime.now(OSLO).strftime("%Y-%m"), "M")
TER = [70, 75, 80, 85, 90]
HOLD = [1, 3, 6, 9, 12, 24, 36, 60]
KRAV_H = [12, 24]
PUBL = 1

OPPSETT = {
    "ndx": {"navn": "Nasdaq-100", "hoved": "QQQ", "kontroll": "^NDX", "hel_utfall": "^NDX"},
    "nor": {"navn": "Norge (MSCI Norway) mot Oslo", "hoved": "OSEBX.OL", "kontroll": "NORW",
            "hel_utfall": "OBX.OL"},
}


def mnd(sym):
    d = _dagskurs(sym)
    m = d.resample("ME").last().dropna()
    m.index = m.index.to_period("M")
    return m[m.index < NAA]


def fram(serie, h):
    return 100 * (serie.shift(-(PUBL + h)) / serie.shift(-PUBL) - 1)


def maaneder(paa, utfall, idx):
    u = utfall.reindex(idx).dropna()
    p = paa.reindex(u.index).fillna(False).astype(bool)
    if not p.any():
        return None
    return {"n_mnd": int(p.sum()), "median": float(u[p].median()),
            "pos": float((u[p] > 0).mean()), "grunn_median": float(u.median())}


def kort_mnd(x):
    if x is None:
        return "ingen maaneder"
    return (f"{x['n_mnd']:3} mnd, med {x['median']:+6.1f} % (grunn {x['grunn_median']:+5.1f}), "
            f"pos {100*x['pos']:3.0f} %")


def regler(pe):
    lv = np.log(pe.values)
    A = pd.Series((1 - _expanding_pct(lv)) * 100, index=pe.index)
    Ad = pd.Series(_detrend(lv), index=pe.index)
    idx = pe.index[(A.notna() & Ad.notna()).values]
    r = {}
    for T in TER:
        r[f"A og Ad >= {T}"] = ((A >= T) & (Ad >= T)).reindex(idx)
        r[f"Ad >= {T}"] = (Ad >= T).reindex(idx)
    return A, Ad, idx, r


def hoved(nokkel, pe, utf_h, utf_k):
    A, Ad, idx, rg = regler(pe)
    midt = idx[len(idx) // 2]
    print(f"   P/E {pe.index[0]} til {pe.index[-1]}, skaar fra {idx[0]}, halvdelene deles ved "
          f"{midt}. I dag ({pe.index[-1]}): P/E {pe.iloc[-1]:.2f}, A {A.iloc[-1]:.1f}, "
          f"Ad {Ad.iloc[-1]:.1f}")
    res = {"deling": str(midt), "pe_naa": round(float(pe.iloc[-1]), 2),
           "A_naa": round(float(A.iloc[-1]), 1), "Ad_naa": round(float(Ad.iloc[-1]), 1),
           "regler": {}}
    for navn, paa in rg.items():
        nep = len(episoder(paa))
        r = {"maaneder": int(paa.sum()), "episoder": nep, "paa_naa": bool(paa.iloc[-1]),
             "episodeliste": [str(p) for p in episoder(paa)], "utfall": {}}
        print("\n" + "-" * 112)
        print(f"{navn}:   {int(paa.sum())} maaneder paa, {nep} episoder {r['episodeliste']}, "
              f"paa i dag: {'JA' if r['paa_naa'] else 'nei'}")
        print("-" * 112)
        for h in HOLD:
            fh, fk = fram(utf_h, h), fram(utf_k, h)
            f1 = maal(paa, fh, idx, til=midt)
            f2 = maal(paa, fh, idx, fra=midt + 1)
            fkon = maal(paa, fk, idx)
            mm = maaneder(paa, fh, idx)
            print(f"   h {h:2}  foerste: {kort(f1)}  andre: {kort(f2)}")
            print(f"         kontroll: {kort(fkon)}  alle mnd paa: {kort_mnd(mm)}")
            r["utfall"][h] = {"foerste": f1, "andre": f2, "kontroll": fkon, "maaneder": mm}
        k1 = samlet([vurder(r["utfall"][h][d], 4, True) for h in KRAV_H for d in ("foerste", "andre")])
        k2 = samlet([vurder(r["utfall"][h]["kontroll"], 3, False) for h in KRAV_H])
        r["k1"], r["k2"] = k1, k2
        print(f"   K1 hovedutfallet, begge halvdeler, 12 og 24 mnd: {k1}    "
              f"K2 kontrollutfallet, 12 og 24 mnd: {k2}")
        res["regler"][navn] = r
    res["anbefalt"] = {}
    for form in ("A og Ad >= ", "Ad >= "):
        kand = [T for T in TER if res["regler"][f"{form}{T}"]["k1"] == "ja"
                and res["regler"][f"{form}{T}"]["k2"] == "ja"]
        res["anbefalt"][form.strip()] = kand[0] if kand else None
        print(f"   K3 {form}T:  {'T = ' + str(kand[0]) if kand else 'ingen bestaar'}   (K1/K2: " +
              ", ".join(f"{T}: {res['regler'][f'{form}{T}']['k1']}/{res['regler'][f'{form}{T}']['k2']}"
                        for T in TER) + ")")
    return res


def hel_beskrivende(pe, utf):
    """Tillegg b: hele WorldPERatio-serien, bare h = 12 og 24, avgjoer ingenting."""
    A, Ad, idx, rg = regler(pe)
    print(f"   P/E {pe.index[0]} til {pe.index[-1]}, skaar fra {idx[0]}, utfall fra {utf.index[0]}")
    ut = {}
    for navn, paa in rg.items():
        rad = {"episoder": [str(p) for p in episoder(paa)]}
        txt = []
        for h in (12, 24):
            x = maal(paa, fram(utf, h), idx)
            rad[h] = x
            txt.append(f"h {h}: {kort(x)}")
        print(f"   {navn:15} " + "   ".join(txt))
        ut[navn] = rad
    return ut


if __name__ == "__main__":
    print("=" * 112)
    print("NASDAQ-100 OG OSLO: GIR BORDETS A OG Ad PAA P/E ET SIGNAL, 1 TIL 60 MAANEDER?")
    print("=" * 112)
    alt = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M")}
    for nokkel, o in OPPSETT.items():
        url, fra, fond = WPE[nokkel]
        hel, dato = hent_worldperatio(url)
        hel = hel[hel.index < NAA]
        pe = hel[hel.index >= pd.Period(fra, "M")]
        uh, uk, uhel = mnd(o["hoved"]), mnd(o["kontroll"]), mnd(o["hel_utfall"])
        print("\n" + "=" * 112)
        print(f"{o['navn'].upper()}   (P/E fra {fond}, WorldPERatio per {dato})")
        print(f"   hovedutfall {o['hoved']} {uh.index[0]} til {uh.index[-1]}, "
              f"kontroll {o['kontroll']} {uk.index[0]} til {uk.index[-1]}")
        print("=" * 112)
        res = hoved(nokkel, pe, uh, uk)
        print(f"\n   TILLEGG b, hele WorldPERatio-serien (ukjent kilde foer {fra}), "
              f"utfall {o['hel_utfall']}, avgjoer ingenting:")
        res["hel_serie"] = hel_beskrivende(hel, uhel)
        alt[nokkel] = res
    print("\n   Bestaatt betyr et forslag. Sonden endrer ingenting paa bordet.")
    ut = os.path.join(ROT, "sonder", "indekser_ndx_oslo.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(alt, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {ut}")
