# ---------------------------------------------------------------------------
# sonde_kjor_dram_oslo_smaa: NOD, Elliptic Labs og Ensurge
#
# Frodes oppfoelging 01.12.2026 etter at tolv Oslo-papirer ble maalt og
# forkastet. Han ber om tre navn: NOD.OL, ELABS.OL og ENSU.OL.
#
# NOD ER IKKE EN NY TEST. Den ble maalt i sonde_kjor_dram_oslo.py samme dag
# (raa 0,261, etter OSEBX 0,272, 54 handler, 59,3 % treff). Tallet gjentas
# her for sammenligning, men det er den SAMME maalingen paa de samme dagene,
# og aa kjoere den paa nytt gir ingen ny informasjon. Det som ville vaere
# nytt, er aa forhaandsregistrere NOD alene og samle data FRAMOVER.
#
# ELABS OG ENSU ER NYE, og for dem gjelder noe som maa staa foerst, fordi
# det avgjoer saken uavhengig av hva korrelasjonen blir:
#   ELABS.OL omsetter rundt 0,3 millioner kroner i median per dag
#   ENSU.OL  omsetter rundt 0,26 millioner kroner
#   NOD.OL   omsetter rundt 126 millioner kroner
# En handel paa 10 000 euro er omtrent 117 000 kroner. I ELABS og ENSU er
# det rundt 40 prosent av HELE dagens omsetning, hver vei. Det er ikke en
# handel, det er en hendelse i papiret. ENSU koster dessuten 0,38 kroner, saa
# minste kurssteg alene er rundt 0,26 prosent, og spreaden er flere prosent.
# Derfor er likviditet et kriterium her, ikke en fotnote.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Raa korrelasjon mellom natten og papirets oekt minst 0,20.
#   K2  Etter at OSEBX er regnet bort minst 0,15.
#   K3  Minst 25 handler paa grensen 3 %, treffrate minst 60 %, netto snitt
#       over null med 0,25 % kostnad. Merk at 0,25 % er UOPPNAAELIG for de
#       to smaa; det brukes bare for aa kunne sammenligne tallene.
#   K4  LIKVIDITET: en handel paa 10 000 euro maa vaere hoeyst 10 prosent av
#       median dagsomsetning. Over det flytter man kursen selv, og da maaler
#       sonden noe annet enn det man kan gjoere.
#   K5  Med tre papirer testet maa den beste raa korrelasjonen slaa 95.
#       persentil av den hoeyeste man faar naar nattserien forskyves
#       tilfeldig (500 trekninger).
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte
# DRAM.DE-regelen staar laast og krever 30 nye handler.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
PERP, MARKED = "xyz:DRAM", "OSEBX.OL"
PAPIRER = ["NOD.OL", "ELABS.OL", "ENSU.OL"]
GRENSE, KOST = 3.0, 0.25
BELOP_EUR = 10000.0
MAKS_ANDEL_PST = 10.0
UT_TIME, INN_TIME = 22, 9
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def perp_timer():
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": PERP, "interval": "1h",
                                    "startTime": 0, "endTime": int(time.time() * 1000)}}).json()
    return {pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d}


def dag(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"],
                      "close": q["close"], "volume": q["volume"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    d["okt"] = 100 * (d.close / d.open - 1)
    d["spenn"] = 100 * (d.high - d.low) / d.open
    d["oms"] = d.volume * d.close
    return d


def natt_per_dag(c1, datoer):
    ut = {}
    for d0 in datoer:
        b = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, tzinfo=OSLO)
        a = b - dt.timedelta(hours=24 - UT_TIME + INN_TIME)
        ka = c1.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("h"))
        kb = c1.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("h"))
        if ka and kb:
            ut[pd.Timestamp(d0)] = 100 * (kb / ka - 1)
    return pd.Series(ut)


def eurnok():
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/EURNOK=X"
                     "?range=5d&interval=1d", headers=UA, timeout=60).json()
    return float(r["chart"]["result"][0]["meta"]["regularMarketPrice"])


def rest_etter_marked(serie, marked):
    df = pd.concat({"a": serie, "m": marked}, axis=1).dropna()
    if len(df) < 20:
        return pd.Series(dtype=float)
    beta = np.polyfit(df.m, df.a, 1)[0]
    return df.a - beta * df.m


def handel(natt, serie):
    df = pd.concat({"n": natt, "o": serie}, axis=1).dropna()
    s = df[df.n.abs() >= GRENSE]
    if not len(s):
        return {"handler": 0}
    br = np.sign(s.n) * s.o
    netto = br - KOST
    return {"handler": int(len(s)), "treffrate": round(float(100 * (br > 0).mean()), 1),
            "netto_snitt": round(float(netto.mean()), 2),
            "netto_median": round(float(netto.median()), 2),
            "verste": round(float(netto.min()), 2)}


if __name__ == "__main__":
    print("=" * 98)
    print("NOD, ELLIPTIC LABS OG ENSURGE MOT NATTSIGNALET")
    print("=" * 98)
    c1 = perp_timer()
    d = {s: dag(s) for s in PAPIRER + [MARKED]}
    kurs = eurnok()
    belop_nok = BELOP_EUR * kurs
    natt = natt_per_dag(c1, [x.date() for x in d[MARKED].index])
    print(f"   {len(natt)} boersdager med nattbevegelse, "
          f"{int((natt.abs() >= GRENSE).sum())} over grensen paa {GRENSE} %")
    print(f"   EURNOK {kurs:.2f}, saa en handel paa {BELOP_EUR:,.0f} euro er "
          f"{belop_nok:,.0f} kroner\n")

    print("K4 LIKVIDITET, og dette avgjoer mer enn korrelasjonen")
    print(f"   {'papir':10} {'oms. median':>16} {'handelen er':>12} {'dagsspenn':>11}")
    # RETTELSE under kjoering 01.12.2026: foerste utgave tok medianen over
    # HELE historikken, som for NOD gaar tilbake til nittitallet med helt
    # andre kurser og volumer. Det ga 6,5 millioner i stedet for det papiret
    # faktisk omsetter naa. Likviditeten maales i det samme vinduet som
    # signalet, altsaa de dagene maalingen bruker. Kriteriet er uendret.
    lik = {}
    for s in PAPIRER:
        vindu = d[s].loc[d[s].index.intersection(natt.index)]
        oms = float(vindu.oms.median())
        andel = 100 * belop_nok / oms if oms else float("inf")
        spenn = float(vindu.spenn.median())
        lik[s] = {"oms_median_nok": round(oms), "andel_av_dag_pst": round(andel, 1),
                  "spenn_median_pst": round(spenn, 2),
                  "bestaatt": andel <= MAKS_ANDEL_PST}
        print(f"   {s:10} {oms:16,.0f} {andel:11.1f} % {spenn:10.2f} %"
              f"   {'ok' if andel <= MAKS_ANDEL_PST else 'FOR TYNT'}")

    print("\nK1, K2 og K3")
    print(f"   {'papir':10} {'raa':>7} {'rm':>7} {'handler':>8} {'treff':>7} {'netto':>8} {'verste':>8}")
    rad = []
    for s in PAPIRER:
        o = d[s].okt
        df = pd.concat({"n": natt, "o": o}, axis=1).dropna()
        raa = float(df.n.corr(df.o))
        rest = rest_etter_marked(o, d[MARKED].okt)
        df2 = pd.concat({"n": natt, "r": rest}, axis=1).dropna()
        rm = float(df2.n.corr(df2.r)) if len(df2) > 20 else float("nan")
        h = handel(natt, o)
        rad.append({"sym": s, "raa": round(raa, 3), "rm": round(rm, 3), **h, **lik[s]})
        print(f"   {s:10} {raa:+7.3f} {rm:+7.3f} {h.get('handler', 0):8} "
              f"{h.get('treffrate', 0):6.1f} % {h.get('netto_snitt', 0):+7.2f} % "
              f"{h.get('verste', 0):+7.2f} %")

    rng = np.random.default_rng(20261201)
    n_arr = natt.values
    maks_null = []
    for _ in range(500):
        skift = int(rng.integers(5, len(n_arr) - 5))
        falsk = pd.Series(np.roll(n_arr, skift), index=natt.index)
        beste = 0.0
        for s in PAPIRER:
            df = pd.concat({"n": falsk, "o": d[s].okt}, axis=1).dropna()
            beste = max(beste, abs(float(df.n.corr(df.o))))
        maks_null.append(beste)
    terskel = float(np.percentile(maks_null, 95))
    best = max(rad, key=lambda x: x["raa"])
    print(f"\n   NULLFORDELING for tre papirer: snitt {np.mean(maks_null):.3f}, "
          f"95. persentil {terskel:.3f}")

    print("\n" + "=" * 98)
    print("MOT KRITERIENE, papir for papir")
    print("=" * 98)
    dom = {}
    for r in rad:
        k1 = r["raa"] >= 0.20
        k2 = r["rm"] >= 0.15
        k3 = (r.get("handler", 0) >= 25 and r.get("treffrate", 0) >= 60
              and r.get("netto_snitt", -9) > 0)
        k4 = r["bestaatt"]
        k5 = r["raa"] > terskel
        dom[r["sym"]] = {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3),
                         "K4": bool(k4), "K5": bool(k5),
                         "bestaatt": bool(k1 and k2 and k3 and k4 and k5)}
        merke = "".join(("J" if x else "N") for x in (k1, k2, k3, k4, k5))
        print(f"   {r['sym']:10} K1-K5: {' '.join(merke)}   "
              f"{'BESTAATT' if all((k1, k2, k3, k4, k5)) else 'ikke bestaatt'}")
    print("\n   J betyr ja, N betyr nei. Rekkefoelgen er raa, rm, handel, likviditet, nullfordeling.")
    if not any(v["bestaatt"] for v in dom.values()):
        print("\n   INGEN AV DE TRE BESTOD.")
    print("\n   NOD er den samme maalingen som i sonde_kjor_dram_oslo.py, ikke en ny test.")
    print("   Den registrerte DRAM.DE-regelen staar laast og krever 30 nye handler.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "dager": int(len(natt)), "eurnok": round(kurs, 3),
          "belop_nok": round(belop_nok), "null_95": round(terskel, 3),
          "papirer": rad, "dom": dom,
          "merknad": "NOD er gjentatt fra sonde_kjor_dram_oslo.py, ikke en ny test"}
    sti = os.path.join(ROT, "sonder", "dram_oslo_smaa.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
