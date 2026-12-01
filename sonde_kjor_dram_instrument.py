# ---------------------------------------------------------------------------
# sonde_kjor_dram_instrument: boer bordet bytte fra DRAM.DE til DRUP.DE?
#
# Frodes spoersmaal 01.12.2026. Han oppgir at DRUP er mer likvid, har lavere
# avgifter og mindre spread. Sonden tar ikke det for gitt, den maaler det.
#
# DE TO PAPIRENE
#   DRAM.DE  Defiance Memory UCITS ETF, Xetra, EUR, notert 19.06.2026.
#            Dagens registrerte instrument.
#   DRUP.DE  Amundi Global Memory Chips UCITS ETF Accumulation, Xetra, EUR,
#            notert 17.06.2024. To aar lengre historikk.
#
# DEN LENGRE HISTORIKKEN HJELPER IKKE paa testen, og det er verdt aa forstaa
# hvorfor: regelen trenger perpens timeskurser for aa regne nattbevegelsen,
# og Hyperliquid gir bare rundt 208 dager bakover. Flaskehalsen er perpen,
# ikke ETFen. DRUPs historikk fra 2024 kan altsaa ikke brukes til aa teste
# regelen lenger tilbake. Sonden maaler derfor paa de SAMME dagene som
# DRAM.DE har, slik at tallene er sammenlignbare.
#
# AVGIFT (TER) ER NESTEN IRRELEVANT HER, og det boer sies tydelig: en
# dagshandel holder papiret i aatte og en halv time. En TER-forskjell paa
# 0,2 prosentpoeng i aaret er 0,0008 prosent for en dag. Spread og kurtasje
# er tusen ganger viktigere. Sonden maaler derfor spread-proxy og omsetning,
# ikke TER.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  SIGNALET: korrelasjonen mellom nattbevegelsen og papirets egen oekt
#       maa vaere minst like hoey for DRUP som for DRAM.DE, maalt paa de
#       samme dagene.
#   K2  HANDELEN: paa de samme signaldagene maa DRUP gi minst like hoey
#       treffrate OG minst like hoyt netto snitt.
#   K3  LIKVIDITETEN: Frodes premiss maa stemme. DRUP maa ha hoeyere
#       omsetning i euro (median) OG lavere dagsspenn i prosent (median).
#       Dagsspennet er proxyen for spread: et tynt papir svinger mer innad
#       i dagen enn et tykt.
#   K4  IKKE BAARET AV FAA DAGER: ta vekk den beste enkelthandelen for
#       begge, og rangeringen i K2 maa holde.
#
# HVA SOM SKJER MED RESULTATET: et bytte av instrument er en NY regel med
# egen startdato, ikke en endring av den laaste. Men merk en ting som taler
# for aa avgjoere dette NAA: av de 30 nye handlene regelen krever, er 0
# gjort. Bytter vi i dag, kaster vi ingen oppsamlet bevisbyrde. Venter vi
# til handel 15, maa telleverket starte paa null igjen.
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
PERP = "xyz:DRAM"
GAMMEL, NY = "DRAM.DE", "DRUP.DE"
GRENSE, KOST = 3.0, 0.25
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


def dager(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "high": q["high"], "low": q["low"],
                      "close": q["close"], "volume": q["volume"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]   # dagens oekt ut
    d["okt"] = 100 * (d.close / d.open - 1)
    d["spenn"] = 100 * (d.high - d.low) / d.open
    d["oms"] = d.volume * d.close
    return d, r["meta"].get("longName") or r["meta"].get("shortName")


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


def maal(df, kol):
    s = df[df.natt.abs() >= GRENSE]
    br = np.sign(s.natt) * s[kol]
    netto = br - KOST
    return {"handler": int(len(s)), "treff": int((br > 0).sum()),
            "treffrate": round(float(100 * (br > 0).mean()), 1),
            "netto_snitt": round(float(netto.mean()), 2),
            "netto_median": round(float(netto.median()), 2),
            "korr": round(float(df.natt.corr(df[kol])), 3),
            "verste": round(float(netto.min()), 2), "beste": round(float(netto.max()), 2),
            "_netto": netto}


if __name__ == "__main__":
    print("=" * 88)
    print("BOER BORDET BYTTE FRA DRAM.DE TIL DRUP.DE?")
    print("=" * 88)
    g, navn_g = dager(GAMMEL)
    n, navn_n = dager(NY)
    print(f"   {GAMMEL}: {navn_g}")
    print(f"             {len(g)} dager, fra {g.index[0].date()} til {g.index[-1].date()}")
    print(f"   {NY}: {navn_n}")
    print(f"             {len(n)} dager, fra {n.index[0].date()} til {n.index[-1].date()}")

    c1 = perp_timer()
    felles = g.index.intersection(n.index)
    natt = natt_per_dag(c1, [d.date() for d in felles])
    df = pd.DataFrame({"natt": natt,
                       "okt_g": g.okt.reindex(natt.index),
                       "okt_n": n.okt.reindex(natt.index)}).dropna()
    print(f"\n   {len(felles)} felles boersdager, {len(df)} av dem med nattbevegelse "
          f"fra perpen (perpens timescandles rekker ikke lenger bakover)")
    print(f"   korrelasjon mellom de to oektene: {df.okt_g.corr(df.okt_n):+.3f}")

    print("\nK3 LIKVIDITET, paa de felles dagene (Frodes premiss)")
    for sym, d in ((GAMMEL, g.loc[felles]), (NY, n.loc[felles])):
        print(f"   {sym:8} omsetning median {d.oms.median():12,.0f} EUR/dag, "
              f"dagsspenn median {d.spenn.median():5.2f} %, "
              f"dager uten omsetning {int((d.volume == 0).sum())}")

    print("\nK1 og K2, paa de SAMME dagene")
    mg, mn = maal(df.rename(columns={"okt_g": "okt"}), "okt"), maal(df.rename(columns={"okt_n": "okt"}), "okt")
    for sym, m in ((GAMMEL, mg), (NY, mn)):
        print(f"   {sym:8} korr {m['korr']:+.3f}, {m['handler']:3} handler, "
              f"treff {m['treffrate']:5.1f} %, netto snitt {m['netto_snitt']:+.2f} %, "
              f"median {m['netto_median']:+.2f} %, verste {m['verste']:+.2f} %")

    print("\nK4 UTEN DEN BESTE ENKELTHANDELEN")
    ug = np.sort(mg["_netto"].values)[:-1]
    un = np.sort(mn["_netto"].values)[:-1]
    print(f"   {GAMMEL:8} snitt {ug.mean():+.2f} %, treff {100 * (ug > 0).mean():5.1f} %")
    print(f"   {NY:8} snitt {un.mean():+.2f} %, treff {100 * (un > 0).mean():5.1f} %")

    k1 = mn["korr"] >= mg["korr"]
    k2 = mn["treffrate"] >= mg["treffrate"] and mn["netto_snitt"] >= mg["netto_snitt"]
    k3 = (n.loc[felles].oms.median() > g.loc[felles].oms.median()
          and n.loc[felles].spenn.median() < g.loc[felles].spenn.median())
    k4 = un.mean() >= ug.mean() and (un > 0).mean() >= (ug > 0).mean()

    print("\n" + "=" * 88)
    print("MOT KRITERIENE")
    print("=" * 88)
    for navn, v in (("K1 signalet", k1), ("K2 handelen", k2),
                    ("K3 likviditeten", k3), ("K4 ikke faa dager", k4)):
        print(f"   {navn:20} {'ja' if v else 'NEI'}")
    print(f"\n   {'BYTT' if (k1 and k2 and k3 and k4) else 'IKKE BYTT'} "
          f"(alle fire maa vaere ja)")
    print("\n   Et bytte er uansett en NY regel med egen startdato. Men 0 av 30")
    print("   nye handler er gjort, saa et bytte i dag kaster ingen bevisbyrde.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "gammel": {"ticker": GAMMEL, "navn": navn_g, "dager": len(g),
                     "fra": str(g.index[0].date())},
          "ny": {"ticker": NY, "navn": navn_n, "dager": len(n),
                 "fra": str(n.index[0].date())},
          "felles_dager": len(df), "korr_mellom_oektene": round(float(df.okt_g.corr(df.okt_n)), 3),
          "likviditet": {s: {"oms_median_eur": round(float(d.oms.median())),
                             "spenn_median_pst": round(float(d.spenn.median()), 2)}
                         for s, d in ((GAMMEL, g.loc[felles]), (NY, n.loc[felles]))},
          "signal": {GAMMEL: {k: v for k, v in mg.items() if not k.startswith("_")},
                     NY: {k: v for k, v in mn.items() if not k.startswith("_")}},
          "uten_beste": {GAMMEL: round(float(ug.mean()), 2), NY: round(float(un.mean()), 2)},
          "dom": {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4": bool(k4),
                  "bytt": bool(k1 and k2 and k3 and k4)}}
    sti = os.path.join(ROT, "sonder", "dram_instrument.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
