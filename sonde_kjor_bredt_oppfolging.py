# ---------------------------------------------------------------------------
# sonde_kjor_bredt_oppfolging: oppfoelging av screeningen 07.12.2026
#
# To ting skal avgjoeres etter sonde_kjor_leadlag_bredt.py:
#
# 1. DET ENE TREFFET. Daqo (DQ), kinesisk polysilisium notert i USA, mot
#    ELKEMS OEKT: b 0,047 med t 3,75 paa 2183 dager. Det var den eneste av 150
#    celler som naadde kravet 3,5, og kontrollene var svakere (Orkla -0,13,
#    Norske Skog 0,63, Hydro 1,84, Borregaard 2,63). Men screeningen maalte
#    ikke om det kan handles.
#
# 2. EN FEIL I SCREENINGEN SOM MAA RETTES. Blokk D brukte OSEBX-oekten som
#    markedsmaal. Yahoos OSEBX.OL har median |gap| paa 0,004 prosent: AAPNINGEN
#    ER FORRIGE LUKK. Indeksens "oekt" inneholder derfor gapet, og OSEBX fikk
#    b 0,323 med t 15,9 mot forrige SPY-oekt der enkeltaksjene har rundt 0.
#    Naar den trekkes fra, blir ALLE aksjer kunstig negative, og det er
#    nettopp det blokk D viste: Orkla -0,210, Hydro -0,222, Elkem -0,192,
#    alle med store t. Det tallet betyr ingenting. Her brukes i stedet et
#    likevektet snitt av OEKTENE til ekte Oslo-aksjer, uten aksjen selv.
#    Den LANGSOMME delen av blokk D brukte bare lukkekurser og er uberoert:
#    der sto Orkla -0,400 (t -4,69), Elkem +0,514 (t +3,65), Norske Skog
#    +0,055 (t +0,25). Det er Frodes hypotese, og den proeves videre her.
#
# TIDSREGLENE: som i screeningen. Amerikansk oekt dagen foer er ferdig 22:00
# norsk tid. Ingen paagaaende oekt. tidskontroll.py kjoert foerst.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K7  DAQO MOT ELKEM, handelbart og robust:
#       a) med forrige SPY-oekt og forrige FSLR-oekt i samme regresjon maa
#          Daqos b fortsatt ha t minst 3,0. Ellers er det solenergi eller
#          marked generelt, ikke Daqo.
#       b) paa terskelen 1,0 standardavvik: minst 25 handler og positiv netto
#          etter 0,073 prosent kostnad. Og positiv netto ogsaa paa 0,5 og 1,5.
#       c) positiv netto i BEGGE halvdeler.
#       d) uten de tre beste handlene fortsatt positiv.
#   K8  DEN RASKE ROTASJONEN, maalt mot kurven av ekte aksjer: for at Frodes
#       hypotese skal gjelde over natten maa Orkla ha NEGATIV b mot forrige
#       Nasdaq-oekt med t under -2, OG vaere tydelig mer negativ enn Elkem og
#       Norske Skog. Er alle like, er det ikke defensiv rotasjon.
#   K9  DEN LANGSOMME ROTASJONEN, etter at beta er regnet bort: Orklas
#       20-dagersavkastning regresseres foerst paa OSEBX, og RESTEN paa
#       Nasdaq. Holder t seg under -2, er det rotasjon ut over lav beta.
#       Faller den, reduseres hypotesen til "Orkla har lav beta", som er noe
#       annet enn at pengene soeker Orkla naar annet er ufristende.
#   K10 DEFENSIV MINUS SYKLISK som ett signal: forrige oekt i XLP minus
#       forrige oekt i QQQ. Screeningen ga Elkem t rundt -2,2 til -2,7 mot
#       FIRE amerikanske staples hver for seg, og det er mer enn en enkelt
#       t-verdi. Kravet: t minst -3,0 mot Elkems oekt, altsaa at Elkem faller
#       i oekten naar defensive papirer slo Nasdaq kvelden foer.
#
#   Ingenting registreres. Bestaar K7, er Daqo en KANDIDAT Frode kan velge aa
#   maale som en ny regel med egen startdato og krav om 30 handler.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import time
from math import comb

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
KOST = 0.073
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
MAAL = {"ORK.OL": "Orkla", "ELK.OL": "Elkem", "NSKOG.OL": "Norske Skog",
        "NHY.OL": "Norsk Hydro", "BRG.OL": "Borregaard"}
# Kurven: likvide Oslo-aksjer med ekte aapningskurser, brukt som markedsmaal
# i stedet for indeksen. Aksjen som maales tas alltid ut av kurven.
KURV = ["EQNR.OL", "DNB.OL", "NHY.OL", "YAR.OL", "TEL.OL", "MOWI.OL",
        "AKRBP.OL", "STB.OL", "SALM.OL", "KOG.OL", "ORK.OL", "SUBC.OL",
        "GJF.OL", "TOM.OL", "AKER.OL"]
# SCHA.OL ga ingen rader hos Yahoo og ble byttet til AKER.OL FOER noe
# K8-tall var sett. Kurven er et markedsmaal, ikke et kriterium.


def yahoo(sym):
    for i in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={int(time.time())}&interval=1d",
                             headers=UA, timeout=60).json()["chart"]["result"][0]
            break
        except Exception:
            if i == 2:
                raise
            time.sleep(3)
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return d[(d.open > 0) & (d.close > 0)]


def okt(d):
    return 100 * (d.close / d.open - 1)


def forrige(s, datoer):
    s = s.sort_index()
    i = s.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    return pd.Series([s.iloc[j] if j >= 0 else np.nan for j in i],
                     index=pd.DatetimeIndex(datoer))


def ols(y, X):
    X1 = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    s2 = e @ e / (len(y) - X1.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    return b[1:], (b / se)[1:], e


def fortegnstest(treff, n):
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def handel(sig, o, grense, uten_beste=0):
    m = sig.abs() >= grense
    if not m.any():
        return {"handler": 0}
    br = np.sign(sig[m]) * o[m] - KOST
    if uten_beste and len(br) > uten_beste:
        br = br.sort_values().iloc[:-uten_beste]
    tr = int((br > 0).sum())
    return {"grense_sd": round(float(grense), 3), "handler": int(len(br)),
            "treffrate": round(100 * tr / len(br), 1),
            "netto_snitt": round(float(br.mean()), 3),
            "netto_median": round(float(br.median()), 3),
            "p": round(float(fortegnstest(tr, len(br))), 4)}


def vis(navn, m):
    if not m.get("handler"):
        print(f"      {navn:38} ingen handler")
        return
    print(f"      {navn:38} {m['handler']:4} handler, treff {m['treffrate']:5.1f} %, "
          f"netto {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.3f} %, "
          f"p {m['p']:.4f}")


if __name__ == "__main__":
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "kost_pst": KOST}
    aksjer = {k: yahoo(k) for k in MAAL}
    oekter = {k: okt(v) for k, v in aksjer.items()}
    us = {k: okt(yahoo(k)) for k in ("DQ", "FSLR", "SPY", "QQQ", "XLP")}

    print("=" * 100)
    print("K7  DAQO MOT ELKEMS OEKT")
    print("=" * 100)
    elk = aksjer["ELK.OL"]
    d = pd.concat({"dq": forrige(us["DQ"], elk.index),
                   "fslr": forrige(us["FSLR"], elk.index),
                   "spy": forrige(us["SPY"], elk.index),
                   "o": oekter["ELK.OL"]}, axis=1).dropna()
    b, t, _ = ols(d.o.values, d[["dq"]].values)
    print(f"   alene:            b {b[0]:+.4f}  t {t[0]:+.2f}   {len(d)} dager fra "
          f"{d.index.min():%d.%m.%Y}, signalets sd {d.dq.std():.2f} %")
    bj, tj, _ = ols(d.o.values, d[["dq", "fslr", "spy"]].values)
    print(f"   K7a med FSLR og SPY:  Daqo b {bj[0]:+.4f} t {tj[0]:+.2f}, "
          f"FSLR b {bj[1]:+.4f} t {tj[1]:+.2f}, SPY b {bj[2]:+.4f} t {tj[2]:+.2f}")
    sd = float(d.dq.std())
    print("   K7b tersklene, i standardavvik av signalet:")
    h = {}
    for k in (0.5, 1.0, 1.5):
        h[k] = handel(d.dq, d.o, k * sd)
        vis(f"{k} sd  ({k*sd:.2f} %)", h[k])
    print("   K7c halvdelene, paa 1,0 sd:")
    midt = len(d) // 2
    for navn, del_ in (("foerste", d.iloc[:midt]), ("andre", d.iloc[midt:])):
        vis(f"{navn} halvdel ({del_.index.min():%Y-%m} til {del_.index.max():%Y-%m})",
            handel(del_.dq, del_.o, sd))
    print("   K7d uten de tre beste:")
    vis("1,0 sd uten tre beste", handel(d.dq, d.o, sd, uten_beste=3))
    res["k7"] = {"n": len(d), "b_alene": round(float(b[0]), 4),
                 "t_alene": round(float(t[0]), 2),
                 "b_med_kontroll": round(float(bj[0]), 4),
                 "t_med_kontroll": round(float(tj[0]), 2),
                 "sd_pst": round(sd, 3), "terskler": h,
                 "uten_tre_beste": handel(d.dq, d.o, sd, uten_beste=3)}

    print("\n" + "=" * 100)
    print("K8  DEN RASKE ROTASJONEN, MOT EN KURV AV EKTE AKSJER")
    print("=" * 100)
    kurv = {k: okt(yahoo(k)) for k in KURV}
    print(f"   kurven: {len(kurv)} aksjer, likevektet snitt av oektene, "
          f"aksjen selv alltid utelatt")
    res["k8"] = {}
    for a in MAAL:
        andre = pd.concat([v for k, v in kurv.items() if k != a], axis=1).mean(axis=1)
        df = pd.concat({"s": forrige(us["QQQ"], aksjer[a].index),
                        "o": oekter[a], "m": andre}, axis=1).dropna()
        br, tr, _ = ols((df.o - df.m).values, df[["s"]].values)
        bq, tq, _ = ols(df.o.values, df[["s"]].values)
        print(f"   {MAAL[a]:14} {len(df):5} dg   raa b {bq[0]:+.3f} t {tq[0]:+5.2f}   "
              f"relativ mot kurven b {br[0]:+.3f} t {tr[0]:+5.2f}")
        res["k8"][a] = {"n": len(df), "b_raa": round(float(bq[0]), 3),
                        "t_raa": round(float(tq[0]), 2),
                        "b_rel": round(float(br[0]), 3), "t_rel": round(float(tr[0]), 2)}

    print("\n" + "=" * 100)
    print("K9  DEN LANGSOMME ROTASJONEN, FOER OG ETTER AT BETA ER REGNET BORT")
    print("   20 dagers IKKE-OVERLAPPENDE blokker, bare lukkekurser")
    print("=" * 100)
    ose = yahoo("OSEBX.OL")
    qqq = yahoo("QQQ")
    res["k9"] = {}
    for a in MAAL:
        df = pd.concat({"a": aksjer[a].close, "m": ose.close, "q": qqq.close},
                       axis=1, sort=True).dropna()
        bl = df.iloc[::20]
        r = pd.concat({"a": 100 * bl.a.pct_change(), "m": 100 * bl.m.pct_change(),
                       "q": 100 * bl.q.pct_change()}, axis=1).dropna()
        # Uten betajustering: aksjen minus OSEBX mot Nasdaq.
        b1, t1, _ = ols((r.a - r.m).values, r[["q"]].values)
        # Med: foerst beta mot OSEBX, saa resten mot Nasdaq.
        bb, tb, rest = ols(r.a.values, r[["m"]].values)
        b2, t2, _ = ols(rest, r[["q"]].values)
        print(f"   {MAAL[a]:14} {len(r):4} blokker   minus OSEBX b {b1[0]:+.3f} t {t1[0]:+5.2f}"
              f"   beta {bb[0]:+.2f}   resten mot Nasdaq b {b2[0]:+.3f} t {t2[0]:+5.2f}")
        res["k9"][a] = {"blokker": len(r), "b_minus_osebx": round(float(b1[0]), 3),
                        "t_minus_osebx": round(float(t1[0]), 2),
                        "beta": round(float(bb[0]), 3),
                        "b_rest": round(float(b2[0]), 3), "t_rest": round(float(t2[0]), 2)}

    print("\n" + "=" * 100)
    print("K10  DEFENSIV MINUS SYKLISK SOM ETT SIGNAL (forrige XLP-oekt minus QQQ-oekt)")
    print("=" * 100)
    res["k10"] = {}
    for a in MAAL:
        df = pd.concat({"x": forrige(us["XLP"] - us["QQQ"], aksjer[a].index),
                        "o": oekter[a]}, axis=1).dropna()
        b, t, _ = ols(df.o.values, df[["x"]].values)
        sdx = float(df.x.std())
        hh = handel(-df.x, df.o, sdx)
        print(f"   {MAAL[a]:14} {len(df):5} dg   b {b[0]:+.3f} t {t[0]:+5.2f}   "
              f"signalets sd {sdx:.2f} %")
        vis("handel paa 1,0 sd, motsatt fortegn", hh)
        res["k10"][a] = {"n": len(df), "b": round(float(b[0]), 3),
                         "t": round(float(t[0]), 2), "handel_1sd": hh}

    ut = os.path.join(ROT, "sonder", "bredt_oppfolging.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
