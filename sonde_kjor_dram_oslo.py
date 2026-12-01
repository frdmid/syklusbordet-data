# ---------------------------------------------------------------------------
# sonde_kjor_dram_oslo: virker nattsignalet paa norske aksjer?
#
# Frodes spoersmaal 01.12.2026. Oslo Boers aapner 09:00, samme klokkeslett
# som Xetra, saa det REGISTRERTE vinduet (22:00 til 09:00 norsk tid) kan
# brukes uendret. Det er det eneste som er enkelt med dette spoersmaalet.
#
# FELLEN, og hele grunnen til at sonden er bygget som den er: perpens
# nattbevegelse er i praksis en temperaturmaaler paa amerikansk teknologi
# over natten. Nesten ALLE norske aksjer foelger den litt, fordi hele Oslo
# aapner i takt med hva som skjedde i USA. Finner vi en korrelasjon paa en
# enkeltaksje, er standardforklaringen «Oslo foelger USA», ikke «denne
# aksjen foelger minnebrikker». Sonden maa derfor skille de to, og det
# gjoeres som i resten av prosjektet: ved aa trekke ut markedet.
#   raa   = korrelasjon mellom natten og aksjens egen oekt
#   rm    = samme, men mot det som er IGJEN av oekten naar OSEBX sin oekt
#           er regnet bort (residualen fra en regresjon paa OSEBX)
# Bare rm sier noe om aksjen selv.
#
# UNIVERSET ER BESTEMT FOER KJOERING og utvides ikke etterpaa. Det bestaar av
# en mekanismekandidat og elleve kontroller. Kontrollene er ikke pynt: de er
# der for aa vise hva et tilfeldig norsk selskap gir, slik at kandidaten kan
# maales mot det.
#   NOD.OL   Nordic Semiconductor. Naermeste norske halvlederselskap, men
#            det lager radiobrikker og ikke minne. Mekanismen er altsaa
#            svakere enn navnet antyder.
#   Kontroller: EQNR, NHY, KOG, TOM, YAR, MOWI, TEL, DNB, AKRBP, ORK, SCATC
#   OSEBX.OL er markedet selv, og rapporteres for seg.
#
# OTC ER IKKE MED, og det er en begrunnet utelatelse og ikke latskap. NOTC
# er ingen regulert boers med ordrebok: det er en rapporteringsplass med
# avtalte handler, uten aapningsauksjon, ofte uten en eneste handel paa en
# gitt dag. En regel som krever kjoep paa aapningskursen og salg paa lukk
# har bokstavelig talt ingen inngang der. Det finnes heller ingen fri
# kilde til daglige OHLC-kurser. Peker Frode paa et konkret OTC-papir med
# en prisserie, kan det maales, men da maa regelen formuleres paa nytt.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Raa korrelasjon mellom natten og aksjens oekt minst 0,20.
#       (DRAM.DE har 0,28 paa de samme dagene, saa 0,20 er en mild terskel.)
#   K2  Etter at OSEBX er regnet bort maa korrelasjonen vaere minst 0,15.
#       Uten dette maaler vi bare at Oslo foelger USA.
#   K3  Minst 25 handler paa grensen 3 %, treffrate minst 60 % og netto
#       snitt over null etter 0,25 % kostnad.
#   K4  Vi tester tolv aksjer samtidig, og den beste av tolv ser alltid bra
#       ut. Den hoeyeste raa korrelasjonen i universet maa derfor vaere
#       hoeyere enn 95. persentil av den HOEYESTE korrelasjonen man faar
#       naar nattserien forskyves tilfeldig i tid (500 trekninger). Dette
#       er testen mot at vi har fisket.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. En aksje som bestaar
# alle fire er en KANDIDAT til en egen regel med egen startdato. Den
# registrerte DRAM.DE-regelen staar laast og krever 30 nye handler.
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
MARKED = "OSEBX.OL"
KANDIDAT = "NOD.OL"
KONTROLLER = ["EQNR.OL", "NHY.OL", "KOG.OL", "TOM.OL", "YAR.OL", "MOWI.OL",
              "TEL.OL", "DNB.OL", "AKRBP.OL", "ORK.OL", "SCATC.OL"]
SAMMENLIGN = "DRAM.DE"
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


def okt(sym):
    """Dagens oekt i prosent: lukk mot aapning. Dagens uferdige dag ut."""
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return 100 * (d.close / d.open - 1)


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


def rest_etter_marked(serie, marked):
    """Det som er igjen av aksjens oekt naar markedets oekt er regnet bort."""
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
            "netto_median": round(float(netto.median()), 2)}


if __name__ == "__main__":
    print("=" * 96)
    print("VIRKER NATTSIGNALET PAA NORSKE AKSJER?")
    print("=" * 96)
    c1 = perp_timer()
    serier, feil = {}, []
    for sym in [KANDIDAT] + KONTROLLER + [MARKED, SAMMENLIGN]:
        try:
            serier[sym] = okt(sym)
        except Exception as e:
            feil.append(f"{sym} ({type(e).__name__})")
    if feil:
        print("   hentet ikke: " + ", ".join(feil))

    felles = serier[MARKED].index
    natt = natt_per_dag(c1, [d.date() for d in felles])
    print(f"   {len(natt)} boersdager med nattbevegelse, "
          f"{int((natt.abs() >= GRENSE).sum())} av dem over grensen paa {GRENSE} %")
    print(f"   kostnad {KOST} % tur og retur\n")

    marked = serier[MARKED]
    rad = []
    for sym in [KANDIDAT] + KONTROLLER:
        o = serier.get(sym)
        if o is None:
            continue
        df = pd.concat({"n": natt, "o": o}, axis=1).dropna()
        raa = float(df.n.corr(df.o))
        rest = rest_etter_marked(o, marked)
        df2 = pd.concat({"n": natt, "r": rest}, axis=1).dropna()
        rm = float(df2.n.corr(df2.r)) if len(df2) > 20 else float("nan")
        h = handel(natt, o)
        rad.append({"sym": sym, "raa": round(raa, 3), "rm": round(rm, 3), **h})

    df_m = pd.concat({"n": natt, "o": marked}, axis=1).dropna()
    m_raa = float(df_m.n.corr(df_m.o))
    h_m = handel(natt, marked)
    df_d = pd.concat({"n": natt, "o": serier[SAMMENLIGN]}, axis=1).dropna()
    d_raa = float(df_d.n.corr(df_d.o))

    print(f"   {'papir':10} {'raa':>7} {'rm':>7} {'handler':>8} {'treff':>7} {'netto':>8}")
    print("   " + "-" * 50)
    for r in sorted(rad, key=lambda x: -x["raa"]):
        print(f"   {r['sym']:10} {r['raa']:+7.3f} {r['rm']:+7.3f} {r.get('handler', 0):8} "
              f"{r.get('treffrate', 0):6.1f} % {r.get('netto_snitt', 0):+7.2f} %")
    print("   " + "-" * 50)
    print(f"   {MARKED:10} {m_raa:+7.3f} {'':>7} {h_m.get('handler', 0):8} "
          f"{h_m.get('treffrate', 0):6.1f} % {h_m.get('netto_snitt', 0):+7.2f} %   markedet selv")
    print(f"   {SAMMENLIGN:10} {d_raa:+7.3f} {'':>7}   til sammenligning, dagens instrument")

    # ------------------------------------------------- K4, nullfordelingen
    rng = np.random.default_rng(20261201)
    n_arr = natt.values
    maks_null = []
    for _ in range(500):
        skift = int(rng.integers(5, len(n_arr) - 5))
        falsk = pd.Series(np.roll(n_arr, skift), index=natt.index)
        beste = 0.0
        for sym in [KANDIDAT] + KONTROLLER:
            o = serier.get(sym)
            if o is None:
                continue
            df = pd.concat({"n": falsk, "o": o}, axis=1).dropna()
            c = abs(float(df.n.corr(df.o)))
            beste = max(beste, c)
        maks_null.append(beste)
    terskel = float(np.percentile(maks_null, 95))
    best = max(rad, key=lambda x: x["raa"])
    print(f"\n   NULLFORDELING (500 tilfeldige forskyvninger av nattserien):")
    print(f"   hoeyeste korrelasjon i universet blir {np.mean(maks_null):.3f} i snitt, "
          f"95. persentil {terskel:.3f}")

    k1 = best["raa"] >= 0.20
    k2 = best["rm"] >= 0.15
    k3 = (best.get("handler", 0) >= 25 and best.get("treffrate", 0) >= 60
          and best.get("netto_snitt", -9) > 0)
    k4 = best["raa"] > terskel

    print("\n" + "=" * 96)
    print(f"MOT KRITERIENE, for den beste ({best['sym']})")
    print("=" * 96)
    for navn, v, hva in (("K1 raa minst 0,20", k1, f"{best['raa']:+.3f}"),
                         ("K2 rm minst 0,15", k2, f"{best['rm']:+.3f}"),
                         ("K3 handel holder", k3, f"{best.get('handler', 0)} handler, "
                          f"{best.get('treffrate', 0):.0f} %, {best.get('netto_snitt', 0):+.2f} %"),
                         ("K4 slaar nullfordelingen", k4, f"{best['raa']:.3f} mot {terskel:.3f}")):
        print(f"   {navn:26} {'ja ' if v else 'NEI'}  ({hva})")
    print(f"\n   {'KANDIDAT FUNNET' if (k1 and k2 and k3 and k4) else 'INGEN NORSK AKSJE BESTOD'}")
    print("\n   OTC er ikke testet: NOTC har ingen aapningsauksjon og ingen ordrebok,")
    print("   saa regelen har ingen inngang der. Se begrunnelsen i toppen av filen.")
    print("   Den registrerte DRAM.DE-regelen staar uansett laast.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "dager": int(len(natt)), "kost_pst": KOST, "grense_pst": GRENSE,
          "papirer": rad, "marked": {"sym": MARKED, "raa": round(m_raa, 3), **h_m},
          "sammenligning": {"sym": SAMMENLIGN, "raa": round(d_raa, 3)},
          "null_95": round(terskel, 3), "beste": best["sym"],
          "dom": {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4": bool(k4),
                  "kandidat": bool(k1 and k2 and k3 and k4)},
          "otc": "ikke testet: NOTC har ingen aapningsauksjon eller ordrebok"}
    sti = os.path.join(ROT, "sonder", "dram_oslo.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
