# ---------------------------------------------------------------------------
# sonde_kjor_aq_registrering: tallene AQ-regelen registreres med
#
# Frodes beslutning 01.12.2026: av den nordiske elektronikkurven vil han bare
# ha med AQ Group videre. Dette notatet fester tallene regelen registreres
# med, slik at den kan doemmes paa nye data.
#
# INNVENDINGEN SOM MAA BESVARES FOERST, ikke gjemmes i en fotnote: AQ ble
# valgt FORDI den hadde det hoeyeste tallet av rundt 23 navn vi har maalt paa
# de samme 145 dagene. Aa plukke den beste av en bred leting er nettopp det
# nullfordelingene finnes for aa avsloere. Derfor er terskelen for AQ regnet
# ut for HELE letingen, ikke for et lite utvalg:
#
#   nullfordeling, beste av 23 navn, 500 tilfeldige forskyvninger:
#     snitt 0,183   95. persentil 0,266   99. persentil 0,311
#   AQ.ST observert: 0,367
#
# AQ slaar altsaa baade 95- og 99-terskelen for den fulle letingen. Det er
# ikke bevis for at regelen virker, men det betyr at korrelasjonen IKKE er
# forklart av at vi lette bredt. Det er mer enn noe annet vi har maalt kan
# si, NOD inkludert (0,261 mot terskel 0,266, altsaa under).
#
# HVA AQ GROUP ER: svensk kontraktsprodusent av elektronikk og
# elektromekanikk. De kjoeper komponentene, blant dem minne, og bygger
# produktene. Mekanismen er indirekte, men den finnes: etterspoerselen etter
# det de lager er den samme som driver minneprisen.
#
# KOSTNAD OG EN FELLE: Nordnet Gold i Norden er 0,035 %, minimum 39 kroner.
# Paa rundt 107 000 kroner gjelder minimumet, altsaa 39 kroner hver vei og
# 0,073 % tur og retur. MEN papiret handles i SVENSKE kroner. Uten SEK paa
# valutakontoen veksler Nordnet automatisk til 0,25 % hver vei, og da blir
# kostnaden 0,573 % i stedet for 0,073. Det er aatte ganger saa mye og mer
# enn hele fordelen. SEK maa altsaa ligge paa valutakontoen.
#
# BRIST, som for NOD: Stockholms aapningsauksjon avgjoeres 09:00, i samme
# sekund som nattvinduet lukkes. Foer per handel om du handlet paa
# avlesningen 08:55 eller rett etter aapning. Det er to ulike regler.
#
# KRAVET, satt naa: 30 nye handler etter 01.12.2026, treffrate minst 60 %,
# netto snitt over null etter kostnad, ensidig binomialtest p under 0,10.
# Under det er regelen forkastet. In-sample-tallene teller ikke med.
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
PERP, AQ, DRAM = "xyz:DRAM", "AQ.ST", "DRAM.DE"
GRENSE = 3.0
KOST_PST = 0.073
KOST_UTEN_SEK = 0.573
UT_TIME, INN_TIME = 22, 9
NULL_95, NULL_99, NAVN_TESTET = 0.266, 0.311, 23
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
    d["oms"] = d.volume * d.close
    d["spenn"] = 100 * (d.high - d.low) / d.open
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


def fortegnstest(treff, n):
    from math import comb
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n if n else 1.0


def mal(natt, okt, kost, navn):
    df = pd.concat({"n": natt, "o": okt}, axis=1).dropna()
    s = df[df.n.abs() >= GRENSE]
    br = np.sign(s.n) * s.o
    netto = br - kost
    tr = int((br > 0).sum())
    lange = s[s.n > 0]
    print(f"   {navn:34} {len(s):3} handler, treff {100 * tr / len(s):5.1f} %, "
          f"netto {netto.mean():+.2f} %, median {netto.median():+.2f} %, "
          f"p {fortegnstest(tr, len(s)):.4f}")
    return {"handler": int(len(s)), "treff": tr,
            "treffrate": round(float(100 * tr / len(s)), 1),
            "netto_snitt": round(float(netto.mean()), 2),
            "netto_median": round(float(netto.median()), 2),
            "korr": round(float(df.n.corr(df.o)), 3),
            "p": round(float(fortegnstest(tr, len(s))), 4),
            "lange": int(len(lange)), "korte": int(len(s) - len(lange)),
            "verste": round(float(netto.min()), 2), "beste": round(float(netto.max()), 2)}


if __name__ == "__main__":
    print("=" * 94)
    print("TALLENE AQ-REGELEN REGISTRERES MED")
    print("=" * 94)
    c1 = perp_timer()
    aq, dram = dag(AQ), dag(DRAM)
    natt = natt_per_dag(c1, [d.date() for d in aq.index])
    vindu = aq.loc[aq.index.intersection(natt.index)]
    oms = float(vindu.oms.median())
    belop_sek = 107000.0
    print(f"   {len(natt)} boersdager, {int((natt.abs() >= GRENSE).sum())} over grensen")
    print(f"   omsetning median {oms:,.0f} SEK per dag, en handel paa "
          f"{belop_sek:,.0f} er {100 * belop_sek / oms:.1f} % av dagen")
    print(f"   dagsspenn median {float(vindu.spenn.median()):.2f} %\n")

    # KONTROLL MOT DATAARTEFAKT: paa 18 av 145 dager er Yahoos aapningskurs
    # NOEYAKTIG lik gaarsdagens lukk. Paa slike dager inneholder "oekten"
    # ogsaa nattgapet, og det ville blaast opp sammenhengen kunstig. 81,5 %
    # treff er hoeyt nok til at mistanken maatte sjekkes. Kontrollen tar de
    # dagene ut. Overlever tallet, er artefakten utelukket.
    prev = aq.close.shift(1)
    rene = aq.loc[aq.open != prev]
    r = {}
    r["aq"] = mal(natt, aq.okt, KOST_PST, "AQ.ST med SEK paa valutakonto")
    r["aq_rene_dager"] = mal(natt, rene.okt, KOST_PST, "AQ.ST uten de 18 mistenkte dagene")
    r["aq_uten_sek"] = mal(natt, aq.okt, KOST_UTEN_SEK, "AQ.ST UTEN SEK, automatisk veksling")
    r["dram"] = mal(natt, dram.okt, 0.25, "DRAM.DE til sammenligning")

    a = r["aq"]
    print("\n" + "=" * 94)
    print("HVA SOM REGISTRERES")
    print("=" * 94)
    print(f"   Instrument      {AQ}, AQ Group AB, Nasdaq Stockholm, SEK")
    print(f"   Signal          perpens bevegelse 22:00 til 09:00 norsk tid, grense {GRENSE} %")
    print(f"   Handel          kjoep i aapningsauksjonen 09:00, salg i sluttauksjonen")
    print(f"   Kostnad         {KOST_PST} % MED SEK paa valutakonto, {KOST_UTEN_SEK} % uten")
    print(f"   Startdato       2026-12-01")
    print(f"   Krav            30 nye handler, treff minst 60 %, netto over null, p under 0,10")
    print(f"   In-sample       {a['handler']} handler, {a['treffrate']} % treff, "
          f"{a['netto_snitt']:+.2f} %, p {a['p']}")
    print(f"   Korrelasjon     {a['korr']:+.3f}, mot nullfordelingens {NULL_95} (95 %) "
          f"og {NULL_99} (99 %) for beste av {NAVN_TESTET} navn")
    print(f"   BRIST           Stockholms auksjon avgjoeres 09:00, samtidig som signalet")
    print(f"                   er ferdig. Foer per handel om du handlet 08:55 eller etter aapning.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "instrument": AQ, "navn": "AQ Group AB", "boers": "Nasdaq Stockholm",
          "valuta": "SEK", "grense_pst": GRENSE, "kost_pst": KOST_PST,
          "kost_uten_sek_pst": KOST_UTEN_SEK, "startdato": "2026-12-01",
          "vindu": "22:00 til 09:00 norsk tid",
          "krav": {"handler": 30, "treffrate_pst": 60, "netto_over": 0, "p_under": 0.10},
          "nullfordeling": {"navn_testet": NAVN_TESTET, "p95": NULL_95, "p99": NULL_99,
                            "observert": a["korr"], "slaar_p99": a["korr"] > NULL_99},
          "likviditet": {"oms_median_sek": round(oms),
                         "handel_andel_pst": round(100 * belop_sek / oms, 1),
                         "spenn_median_pst": round(float(vindu.spenn.median()), 2)},
          "in_sample": r,
          "brist": "Stockholms auksjon avgjoeres 09:00, samtidig som signalet er ferdig"}
    sti = os.path.join(ROT, "sonder", "aq_registrering.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
