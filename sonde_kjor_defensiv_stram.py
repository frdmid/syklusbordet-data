# ---------------------------------------------------------------------------
# sonde_kjor_defensiv_stram: den defensive kurven uten laks
#
# Frodes valg 07.12.2026: "Ja, uten laks". Svakheten i
# `sonde_kjor_defensiv_kurv.py` var at fire av tolv papirer var laks, og laks
# er en syklisk raavare og ikke noe defensivt. Den trakk kurven mot midten.
#
# DETTE ER TREDJE FORM AV SAMME HYPOTESE I DAG, og det har en pris:
#   1. Orkla alene, over natten og paa 20-dagersblokker.
#   2. Tolv defensive papirer, likevektet.
#   3. Aatte papirer, uten laks. Denne.
# Med tre forsoek paa samme paastand ville ett tilfeldig treff paa t 2 ikke
# vaere overraskende. Derfor er kravet paa DEN AVGJOERENDE testen hevet fra
# t -2 til t -2,5. Og etter denne er hypotesen avgjort uansett utfall: en
# fjerde kurv proeves ikke. Det staar i K6.
#
# KURVEN, ERKLAERT FOER MAALING, paa sektor og ikke paa maalt beta:
#   Orkla og Europris (dagligvare og lavpris), Kid (Frodes valg, og den er
#   egentlig syklisk detaljhandel; den beholdes fordi han navnga den, og
#   maales ogsaa uten), Gjensidige og Protector (skadeforsikring),
#   Storebrand (sparing og liv), Telenor (telekom), Bouvet (IT-raadgivning
#   med staaende utbytte). Likevektet. Felles periode begynner 02.11.2015,
#   da Kid ble notert.
#
# MAALEMETODEN ER IDENTISK med den forrige sonden, og det er sikret ved aa
# IMPORTERE funksjonene derfra i stedet for aa skrive dem om. Da kan ingen
# forskjell i tallene skyldes at jeg regnet annerledes.
#
# KONTROLLKURVEN er den samme sykliske som i forrige sonde: Hydro, Elkem,
# Equinor, Aker BP, Subsea 7, Norske Skog. Den hadde beta 1,41 mot OSEBX og
# ingenting spurioest, saa maalet virker.
#
# HVA VI ALT VET, og hvorfor utgangspunktet er svakt:
#   Tolv papirer: beta 0,61, og etter betajustering er resten mot Nasdaq
#   +0,101 med t +1,95, altsaa om noe POSITIV. Den brukbare, laggede
#   varianten var t -0,43. Natten var -0,053 prosent paa 762 dager.
#   Orkla alene hadde beta 0,14, og HELE det negative tallet (-0,400) var
#   betaen. Spoersmaalet her er om en strammere kurv har lav nok beta til at
#   det kommer tilbake, OG om det da er noe UT OVER beta.
#
# TIDSREGLENE: som i forrige sonde. Bare lukkekurser i den langsomme proeven.
# OSEBX.OL brukes aldri med aapningskurs. tidskontroll.py kjoert foerst.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  BESKRIVELSEN: kurven minus OSEBX mot Nasdaq i samme blokk, og
#       betaen. Rapporteres uten krav, fordi vi alt vet at dette tallet
#       foelger betaen.
#   K2  DEN AVGJOERENDE: naar kurvens beta mot OSEBX er regnet bort, maa
#       RESTEN mot Nasdaq ha b negativ med t under -2,5. Tredje forsoek,
#       derfor 2,5 og ikke 2,0.
#   K3  DEN BRUKBARE: FORRIGE blokks Nasdaq mot denne blokkens relative
#       avkastning: b negativ med t under -2.
#   K4  KONTROLLKURVEN maa ikke vise det samme. Er den sykliske kurvens
#       betajusterte rest ogsaa under -2,5, er maalet i stykker.
#   K5  DEN RASKE: paa dager der forrige SPY-oekt falt mer enn ett
#       standardavvik, maa kurvens oekt minus den sykliske kurvens oekt
#       vaere over +0,10 prosent med treffrate minst 55. Bare papirer som
#       passerer dataporten (aapning lik lukk under 12 prosent av dagene).
#   K6  ETTERPAA: uansett utfall proeves ingen fjerde kurv og ingen annen
#       variant av denne hypotesen. Bestaar K2 og K3, er det en kandidat for
#       en ALLOKERINGSregel, ikke for bordet, og kostnaden fra forrige sonde
#       gjelder: en kurvhandel paa 10 000 euro koster 0,678 prosent tur og
#       retur, saa et bytte hver 20. dag spiser 8,8 prosent i aaret.
#   K7  Sonden registrerer ingenting. Champion er fryst fra 07.10.2026.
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
from sonde_kjor_defensiv_kurv import (  # noqa: E402  identisk maalemetode
    BLOKK, PORT_AAPN_LIK_LUKK, SYKLISKE, TRENING_SLUTT, blokker,
    fortegnstest, ols, yahoo)

OSLO = ZoneInfo("Europe/Oslo")
T_KRAV = -2.5
STRAM = {"ORK.OL": "Orkla", "EPR.OL": "Europris", "KID.OL": "Kid",
         "GJF.OL": "Gjensidige", "PROT.OL": "Protector", "STB.OL": "Storebrand",
         "TEL.OL": "Telenor", "BOUV.OL": "Bouvet"}


def hent(symboler):
    data, port = {}, {}
    for sym in symboler:
        d = yahoo(sym)
        o = 100 * (d.close / d.open - 1)
        port[sym] = 100 * float((o.abs() < 1e-9).mean()) < PORT_AAPN_LIK_LUKK
        data[sym] = d[o.abs() <= 20]
    return data, port


def langsom(navn, data, ose, qqq, syms):
    lukk = pd.concat({s: data[s].close for s in syms}, axis=1).dropna()
    felles = pd.concat({"m": ose.close, "q": qqq.close}, axis=1).dropna()
    i = lukk.index.intersection(felles.index)
    d = pd.concat({"k": blokker(lukk.loc[i]).mean(axis=1),
                   "m": blokker(felles.loc[i].m),
                   "q": blokker(felles.loc[i].q)}, axis=1).dropna()
    rel = d.k - d.m
    b1, t1, _ = ols(rel.values, d[["q"]].values)
    bb, tb, rest = ols(d.k.values, d[["m"]].values)
    b2, t2, _ = ols(rest, d[["q"]].values)
    lag = pd.concat({"r": rel, "q": d.q.shift(1)}, axis=1).dropna()
    b3, t3, _ = ols(lag.r.values, lag[["q"]].values)
    print(f"   {navn}: {len(syms)} papirer, {len(d)} blokker fra {d.index.min():%Y-%m}")
    print(f"      K1 minus OSEBX mot Nasdaq:  b {b1[0]:+.3f}  t {t1[0]:+5.2f}"
          f"     beta mot OSEBX {bb[0]:+.2f}")
    print(f"      K2 RESTEN etter beta:       b {b2[0]:+.3f}  t {t2[0]:+5.2f}"
          f"     (kravet er t under {T_KRAV})")
    print(f"      K3 forrige blokks Nasdaq:   b {b3[0]:+.3f}  t {t3[0]:+5.2f}")
    return {"papirer": len(syms), "blokker": len(d), "fra": f"{d.index.min():%Y-%m}",
            "k1_b": round(float(b1[0]), 3), "k1_t": round(float(t1[0]), 2),
            "beta": round(float(bb[0]), 3),
            "k2_b": round(float(b2[0]), 3), "k2_t": round(float(t2[0]), 2),
            "k3_b": round(float(b3[0]), 3), "k3_t": round(float(t3[0]), 2)}


if __name__ == "__main__":
    print("=" * 106)
    print("DEN DEFENSIVE KURVEN UTEN LAKS. TREDJE OG SISTE FORM AV HYPOTESEN")
    print("=" * 106)
    data, port = hent(list(STRAM) + list(SYKLISKE))
    ose, qqq, spy = yahoo("OSEBX.OL"), yahoo("QQQ"), yahoo("SPY")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "t_krav": T_KRAV}

    print("\nBETAEN TIL HVERT PAPIR, 20 dagers blokker, mot OSEBX")
    felles = pd.concat({"m": ose.close, "q": qqq.close}, axis=1).dropna()
    res["betaer"] = {}
    for s, navn in STRAM.items():
        i = data[s].index.intersection(felles.index)
        d = pd.concat({"a": blokker(data[s].close.loc[i]),
                       "m": blokker(felles.loc[i].m)}, axis=1).dropna()
        b, t, _ = ols(d.a.values, d[["m"]].values)
        print(f"   {navn:13} beta {b[0]:+.2f}  ({len(d)} blokker)"
              f"{'' if port[s] else '   ute av den raske proeven'}")
        res["betaer"][s] = round(float(b[0]), 2)

    print("\n" + "=" * 106)
    print(f"DEN LANGSOMME PROVEN, {BLOKK} DAGERS IKKE-OVERLAPPENDE BLOKKER")
    print("=" * 106)
    res["stram"] = langsom("STRAM KURV (aatte)", data, ose, qqq, list(STRAM))
    res["uten_kid"] = langsom("STRAM KURV uten Kid (syv)", data, ose, qqq,
                              [s for s in STRAM if s != "KID.OL"])
    res["syklisk"] = langsom("SYKLISK KONTROLLKURV", data, ose, qqq, list(SYKLISKE))

    print("\n" + "=" * 106)
    print("K5  DEN RASKE PROVEN")
    print("=" * 106)
    spy_okt = 100 * (spy.close / spy.open - 1)
    d_syms = [s for s in STRAM if port[s]]
    s_syms = [s for s in SYKLISKE if port[s]]
    print(f"   defensive i porten: {', '.join(STRAM[s] for s in d_syms)}")
    d_okt = pd.concat({s: 100 * (data[s].close / data[s].open - 1)
                       for s in d_syms}, axis=1).mean(axis=1)
    s_okt = pd.concat({s: 100 * (data[s].close / data[s].open - 1)
                       for s in s_syms}, axis=1).mean(axis=1)
    datoer = d_okt.dropna().index.intersection(s_okt.dropna().index)
    so = spy_okt.sort_index()
    j = so.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    sig = pd.Series([so.iloc[x] if x >= 0 else np.nan for x in j], index=datoer)
    df = pd.concat({"sig": sig, "d": d_okt, "s": s_okt}, axis=1).dropna()
    sd = float(df[df.index <= TRENING_SLUTT].sig.std())
    ned = df[df.sig <= -sd]
    rel = ned.d - ned.s
    tr = int((rel > 0).sum())
    print(f"   grensen er fall under {-sd:.2f} %. {len(ned)} dager.")
    print(f"   defensiv minus syklisk: snitt {rel.mean():+.3f} %, median "
          f"{rel.median():+.3f} %, treff {100*tr/len(ned):.1f} %, "
          f"p {fortegnstest(tr, len(ned)):.4f}")
    res["k5"] = {"dager": len(ned), "snitt": round(float(rel.mean()), 3),
                 "median": round(float(rel.median()), 3),
                 "treffrate": round(100 * tr / len(ned), 1),
                 "p": round(float(fortegnstest(tr, len(ned))), 4)}

    print("\n" + "=" * 106)
    print("MOT KRITERIENE")
    print("=" * 106)
    st, sy = res["stram"], res["syklisk"]
    d = {"K2": st["k2_b"] < 0 and st["k2_t"] < T_KRAV,
         "K3": st["k3_b"] < 0 and st["k3_t"] < -2,
         "K4": not (sy["k2_b"] < 0 and sy["k2_t"] < T_KRAV),
         "K5": res["k5"]["snitt"] > 0.10 and res["k5"]["treffrate"] >= 55}
    for kk in sorted(d):
        print(f"   {kk}: {'ja' if d[kk] else 'NEI'}")
    print(f"\n   -> {'BESTAATT' if all(d.values()) else 'IKKE BESTAATT'}")
    print("\n   Per K6 proeves ingen fjerde kurv og ingen annen variant.")
    res["dom"] = {kk: bool(v) for kk, v in d.items()}
    res["bestaatt"] = bool(all(d.values()))

    ut = os.path.join(ROT, "sonder", "defensiv_stram.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
