# ---------------------------------------------------------------------------
# sonde_kjor_nod_registrering: tallene NOD-regelen registreres med
#
# Frode vil foelge Nordic Semiconductor framover (01.12.2026). Dette er ikke
# et nytt soek etter en sammenheng; den er allerede funnet og forkastet som
# in-sample i sonde_kjor_dram_oslo.py. Hensikten her er aa feste tallene
# regelen REGISTRERES med, slik at den kan doemmes paa nye data.
#
# ET PROBLEM SOM IKKE LOT SEG LOESE, og som maa staa her:
# Oslo Boers avgjoer aapningsauksjonen 09:00:00, altsaa i samme sekund som
# nattvinduet lukkes. Paa Xetra prises ETFen foerst rundt 09:04, saa der
# rekker man aa se hele vinduet og saa handle. Paa Oslo gjoer man ikke det.
# Foerste utkast til denne sonden skulle derfor maale et vindu som slutter
# 08:55, som er det man faktisk kan handle paa.
#
# DET GAAR IKKE. Hyperliquids candles rekker ulikt langt tilbake etter
# opploesning: timescandler rundt 145 dager, 5-minutters bare ELLEVE. Et
# vindu som slutter 08:55 kan ikke treffes med timescandler, og med
# 5-minutters finnes det fem signaldager i alt. Fem dager er ingen maaling.
# Vinduet til 08:55 er altsaa uMAALBART paa historikk, i dag og for alltid
# bakover.
#
# FOELGEN FOR REGISTRERINGEN: regelen registreres med vinduet til 09:00,
# som er det eneste som kan maales, og med en aapen operasjonell brist:
# signalet er ferdig i samme sekund som auksjonen prises. I praksis maa
# Frode velge mellom aa handle paa avlesningen 08:55 og godta at de siste
# fem minuttene er ukjente, ELLER aa kjoepe rett etter aapning og godta
# glidningen. DE TO ER FORSKJELLIGE REGLER. Hva han faktisk gjorde, maa
# foeres for hver handel, ellers maaler de 30 handlene et gjennomsnitt av
# to ting. Dette er den svakeste siden ved NOD-regelen, og den er svakere
# enn paa DRAM.DE, der de fire minuttene til 09:04 gir rom.
#
# KOSTNAD: Nordnet Gold i Norden er 0,035 %, minimum 39 kroner. Paa rundt
# 107 000 kroner er 0,035 % lik 37 kroner, saa minimumet gjelder: 39 kroner
# hver vei, 78 kroner tur og retur, altsaa 0,073 %. Ingen veksling, siden
# papiret er i kroner. Det er under en tiendedel av kostnaden paa DRAM.DE.
#
# DETTE ER IKKE ARBITRASJE. Frode bruker ordet, og det er verdt aa si klart
# fra: det finnes ingen risikofri gevinst her. Dette er en statistisk skjevhet
# som kan vaere ekte eller innbilt, og som i verste fall taper penger hver
# gang. Arbitrasje ville krevd at man samtidig eide og solgte det samme.
#
# KRITERIENE FOR DEN REGISTRERTE REGELEN, satt naa og ikke senere:
#   Regelen er bestaatt naar 30 NYE handler etter 01.12.2026 gir
#   treffrate minst 60 prosent OG netto snitt over null etter kostnad,
#   med ensidig binomialtest p under 0,10.
#   Under det er den forkastet. Ingen mellomting, ingen forlengelse.
#
# IN-SAMPLE-TALLENE UNDER TELLER IKKE MOT DET KRAVET. De staar her bare for
# at man senere skal kunne se hva vi trodde da vi registrerte.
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
NOD, MARKED, SAMMENLIGN = "NOD.OL", "OSEBX.OL", "DRAM.DE"
GRENSE = 3.0
KOST_NOD_PST = 0.073          # 39 NOK hver vei paa ca 107 000
KOST_DRAM_PST = 0.25
UT_TIME = 22
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def perp(interval):
    """Merk: Hyperliquid gir ulik historikk per opploesning. 1h rekker rundt
    145 dager, 5m bare 11. Det er grunnen til at 08:55 ikke kan maales."""
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": PERP, "interval": interval,
                                    "startTime": 0, "endTime": int(time.time() * 1000)}}).json()
    return {pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d}


def okt(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return 100 * (d.close / d.open - 1)


def natt(c5, datoer, slutt_t, slutt_m):
    """Nattbevegelsen fra 22:00 til et valgt klokkeslett, fra 5-minutters
    candles saa 08:55 kan treffes noeyaktig."""
    ut = {}
    for d0 in datoer:
        b = dt.datetime(d0.year, d0.month, d0.day, slutt_t, slutt_m, tzinfo=OSLO)
        a = dt.datetime(d0.year, d0.month, d0.day, UT_TIME, 0, tzinfo=OSLO) - dt.timedelta(days=1)
        ka = c5.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("5min"))
        kb = c5.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("5min"))
        if ka and kb:
            ut[pd.Timestamp(d0)] = 100 * (kb / ka - 1)
    return pd.Series(ut)


def fortegnstest(treff, n):
    from math import comb
    if n == 0:
        return 1.0
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def mal(n_serie, o_serie, kost, navn):
    df = pd.concat({"n": n_serie, "o": o_serie}, axis=1).dropna()
    s = df[df.n.abs() >= GRENSE]
    if not len(s):
        print(f"   {navn:34} ingen handler")
        return {}
    br = np.sign(s.n) * s.o
    netto = br - kost
    tr = int((br > 0).sum())
    lange = s[s.n > 0]
    br_l = lange.o - kost
    print(f"   {navn:34} {len(s):3} handler, treff {100 * tr / len(s):5.1f} %, "
          f"netto snitt {netto.mean():+.2f} %, median {netto.median():+.2f} %, "
          f"korr {df.n.corr(df.o):+.3f}, p {fortegnstest(tr, len(s)):.3f}")
    return {"handler": int(len(s)), "treff": tr,
            "treffrate": round(float(100 * tr / len(s)), 1),
            "netto_snitt": round(float(netto.mean()), 2),
            "netto_median": round(float(netto.median()), 2),
            "korr": round(float(df.n.corr(df.o)), 3),
            "p": round(float(fortegnstest(tr, len(s))), 3),
            "lange": int(len(lange)),
            "lange_netto_snitt": round(float(br_l.mean()), 2) if len(lange) else None,
            "lange_treffrate": round(float(100 * (br_l + kost > 0).mean()), 1) if len(lange) else None,
            "verste": round(float(netto.min()), 2), "beste": round(float(netto.max()), 2)}


if __name__ == "__main__":
    print("=" * 94)
    print("TALLENE NOD-REGELEN REGISTRERES MED")
    print("=" * 94)
    c1, c5 = perp("1h"), perp("5m")
    nod, dram = okt(NOD), okt(SAMMENLIGN)
    datoer = [d.date() for d in nod.index]
    n900 = natt(c1, datoer, 9, 0)
    n855 = natt(c5, datoer, 8, 55)
    print(f"   timescandler rekker {len(n900)} dager tilbake, "
          f"5-minutters bare {len(n855)}")
    print(f"   DERFOR kan vinduet til 08:55 ikke maales: "
          f"{int((n855.abs() >= GRENSE).sum())} signaldager finnes, og det er ingen maaling")
    print(f"   kostnad NOD {KOST_NOD_PST} % (Nordnet Gold Norden, 39 kr hver vei), "
          f"DRAM.DE {KOST_DRAM_PST} %\n")

    r = {}
    print("NOD.OL")
    r["nod_0900"] = mal(n900, nod, KOST_NOD_PST, "vindu til 09:00, 145 dager")
    print("\nDRAM.DE til sammenligning")
    r["dram_0900"] = mal(n900, dram, KOST_DRAM_PST, "vindu til 09:00, registrert regel")
    print("\nVinduet til 08:55, som IKKE kan registreres (elleve dager med data)")
    r["nod_0855_for_faa"] = mal(n855, nod, KOST_NOD_PST, "NOD, for faa dager")
    r["dram_0855_for_faa"] = mal(n855, dram, KOST_DRAM_PST, "DRAM.DE, for faa dager")

    a = b = r.get("nod_0900", {})
    print("\n" + "=" * 94)
    print("HVA SOM REGISTRERES")
    print("=" * 94)
    print(f"   Instrument      NOD.OL, Nordic Semiconductor, Oslo Boers, NOK")
    print(f"   Signal          perpens bevegelse 22:00 til 09:00 norsk tid, "
          f"grense {GRENSE} %")
    print(f"   Handel          kjoep i aapningsauksjonen 09:00, salg i sluttauksjonen 16:25")
    print(f"   BRIST           signalet er ferdig i samme sekund som auksjonen prises.")
    print(f"                   Foer hver handel maa det foeres om den ble gjort paa")
    print(f"                   avlesningen 08:55 eller rett etter aapning.")
    print(f"   Kostnad         {KOST_NOD_PST} % tur og retur")
    print(f"   Startdato       2026-12-01")
    print(f"   Krav            30 nye handler, treffrate minst 60 %, netto over null, p under 0,10")
    print(f"   In-sample       {b.get('handler', 0)} handler, {b.get('treffrate', 0)} % treff, "
          f"{b.get('netto_snitt', 0):+.2f} % netto, p {b.get('p', 1)}")
    print(f"   Til sammenligning DRAM.DE: {r.get('dram_0900', {}).get('treffrate', 0)} % og "
          f"{r.get('dram_0900', {}).get('netto_snitt', 0):+.2f} %")
    print("\n   In-sample-tallene teller IKKE mot kravet. Dette er ikke arbitrasje,")
    print("   det er en statistisk skjevhet som kan vaere innbilt.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "instrument": NOD, "grense_pst": GRENSE, "kost_pst": KOST_NOD_PST,
          "vindu": "22:00 til 09:00 norsk tid", "startdato": "2026-12-01",
          "brist": ("signalet er ferdig naar auksjonen prises; foer per handel om den "
                    "ble gjort paa avlesningen 08:55 eller rett etter aapning"),
          "umaalbart": ("vinduet til 08:55 kan ikke maales: Hyperliquids 5-minutters "
                        "candles rekker bare 11 dager tilbake"),
          "krav": {"handler": 30, "treffrate_pst": 60, "netto_snitt_over": 0, "p_under": 0.10},
          "in_sample": r}
    sti = os.path.join(ROT, "sonder", "nod_registrering.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
