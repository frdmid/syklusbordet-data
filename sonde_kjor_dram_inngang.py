# ---------------------------------------------------------------------------
# sonde_kjor_dram_inngang: hvor mye av fordelen taper man paa aa komme sent inn?
#
# Frodes spoersmaal 01.12.2026. Bakgrunnen er praktisk: Nordnet oppgir Xetra
# som aapen "mellom kl. 09:00 og 17:30", og har ingen dokumentasjon paa om en
# ordre lagt foer 09:00 sendes inn i aapningsauksjonen. Kommer man ikke inn i
# auksjonen, faar man ikke aapningskursen, og da er inngangen en annen enn den
# regelen er maalt paa. Dette er den maalingen.
#
# SKILLET MOT LIMIT-SONDEN: der spurte vi om en limit PAA aapningskursen, og
# svaret var nei, fordi vi mistet nettopp de beste dagene. Her er vi med paa
# ALLE signaldagene, men kjoeper noen minutter senere, til den kursen som da
# gjelder. Ingen dager faller bort. Spoersmaalet er bare hva ventetiden koster.
#
# OPPLOESNING OG UTVALG, og de henger sammen:
#   5-minutters barer rekker 60 dager bakover  ->  9 lange signaldager
#   15-minutters barer rekker 60 dager         ->  9 lange signaldager
#   timesbarer rekker hele utvalget            -> 17 lange signaldager
# De fine tallene er altsaa de usikreste. Det er motsatt av hva man skulle
# oenske, og det staar i veien for en skarp konklusjon paa de foerste
# minuttene. Derfor rapporteres antallet ved siden av hvert tall.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  En forsinket inngang er en BRUKBAR reserve hvis den beholder minst
#       70 prosent av auksjonsinngangens netto snitt, maalt paa de samme
#       dagene.
#   K2  Minst 15 signaldager for at et tall skal kalles en maaling. Under
#       det er det en indikasjon, og det skal staa i svaret.
#   K3  Konklusjonen maa holde for BEGGE retninger, lange og korte.
#   K4  Retningen maa vaere den samme paa grov og fin opploesning: taper man
#       paa aa vente en time, skal man ikke tjene paa aa vente et kvarter.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte regelen
# (kjoep i aapningen) staar laast. Dette maaler hva det koster aa IKKE faa den
# inngangen, slik at Frode vet hva han taper hvis Nordnet ikke slipper ham inn
# i auksjonen.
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
PERP, ETF = "xyz:DRAM", "DRAM.DE"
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


def barer(omraade, steg):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{ETF}"
                     f"?range={omraade}&interval={steg}", headers=UA, timeout=60).json()
    d = r["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    dager = {}
    for i, ts in enumerate(d["timestamp"]):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(OSLO)
        dager.setdefault(t.date(), []).append({"tid": t, "aapen": o, "hoy": h,
                                               "lav": l, "lukk": c})
    i_dag = dt.datetime.now(OSLO).date()
    return {d0: sorted(b, key=lambda x: x["tid"]) for d0, b in dager.items()
            if d0 < i_dag and len(b) >= 3}


def natt_per_dag(c1, datoer):
    ut = {}
    for d0 in datoer:
        b = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, tzinfo=OSLO)
        a = b - dt.timedelta(hours=24 - UT_TIME + INN_TIME)
        ka = c1.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("h"))
        kb = c1.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("h"))
        if ka and kb:
            ut[d0] = 100 * (kb / ka - 1)
    return ut


def signaldager(bar, natt, retning=None):
    ut = []
    for d0 in sorted(bar):
        n = natt.get(d0)
        if n is None or abs(n) < GRENSE:
            continue
        r = 1 if n > 0 else -1
        if retning is not None and r != retning:
            continue
        ut.append({"dato": d0, "natt": n, "retn": r, "barer": bar[d0]})
    return ut


def inngang(h, minutter):
    """Kursen man kjoeper til naar man er `minutter` sen. 0 betyr auksjonen,
    altsaa dagens aapningskurs. Ellers aapningskursen i den foerste baren som
    starter paa eller etter det tidspunktet."""
    b = h["barer"]
    if minutter == 0:
        return b[0]["aapen"]
    start = b[0]["tid"]
    for rad in b:
        if (rad["tid"] - start).total_seconds() / 60 >= minutter:
            return rad["aapen"]
    return None


def netto(dager, minutter):
    ut = []
    for h in dager:
        inn = inngang(h, minutter)
        if not inn:
            continue
        ut.append(100 * (h["barer"][-1]["lukk"] / inn - 1) * h["retn"] - KOST)
    return np.array(ut)


def tabell(dager, navn, forsinkelser):
    print(f"\n{navn}  ({len(dager)} signaldager)")
    grunn = netto(dager, 0)
    if not len(grunn):
        print("   ingen dager")
        return {}
    res = {}
    for m in forsinkelser:
        v = netto(dager, m)
        if not len(v):
            continue
        andel = 100 * v.mean() / grunn.mean() if grunn.mean() else float("nan")
        merke = "auksjonen" if m == 0 else f"{m} min sen (09:{m:02d})" if m < 60 else f"{m // 60} time sen (10:00)"
        print(f"   {merke:22} snitt {v.mean():+6.2f} %, median {np.median(v):+6.2f} %, "
              f"treff {100 * (v > 0).mean():5.1f} %"
              + ("" if m == 0 else f", igjen av fordelen {andel:5.0f} %"))
        res[m] = {"snitt": round(float(v.mean()), 2),
                  "median": round(float(np.median(v)), 2),
                  "treff_pst": round(float(100 * (v > 0).mean()), 1),
                  "andel_igjen_pst": None if m == 0 else round(float(andel), 1),
                  "dager": int(len(v))}
    return res


if __name__ == "__main__":
    print("=" * 92)
    print("HVA KOSTER DET AA KOMME SENT INN, NAAR MAN ER MED PAA ALLE DAGENE?")
    print("=" * 92)
    c1 = perp_timer()
    b60 = barer("730d", "60m")
    b15 = barer("60d", "15m")
    b05 = barer("60d", "5m")
    n60 = natt_per_dag(c1, sorted(b60))
    n15 = natt_per_dag(c1, sorted(b15))
    n05 = natt_per_dag(c1, sorted(b05))
    print(f"   timesbarer {len(b60)} dager, 15-min {len(b15)} dager, 5-min {len(b05)} dager")
    print(f"   kostnad {KOST} % tur og retur, lik for alle inngangene")

    r = {}
    r["time_lange"] = tabell(signaldager(b60, n60, 1),
                             "TIMESBARER, hele utvalget, LANGE", [0, 60])
    r["time_korte"] = tabell(signaldager(b60, n60, -1),
                             "TIMESBARER, hele utvalget, KORTE", [0, 60])
    r["kv_lange"] = tabell(signaldager(b15, n15, 1),
                           "15-MINUTTERS, 60 dager, LANGE", [0, 15, 30, 45, 60])
    r["kv_korte"] = tabell(signaldager(b15, n15, -1),
                           "15-MINUTTERS, 60 dager, KORTE", [0, 15, 30, 45, 60])
    r["fem_lange"] = tabell(signaldager(b05, n05, 1),
                            "5-MINUTTERS, 60 dager, LANGE", [0, 5, 10, 15, 30])
    r["fem_korte"] = tabell(signaldager(b05, n05, -1),
                            "5-MINUTTERS, 60 dager, KORTE", [0, 5, 10, 15, 30])

    def andel(d, m):
        return (d.get(m) or {}).get("andel_igjen_pst")

    k1_time = (andel(r["time_lange"], 60) or 0) >= 70
    k2 = (r["time_lange"].get(0, {}).get("dager", 0) >= 15)
    k3 = ((andel(r["time_lange"], 60) or 0) >= 70) == ((andel(r["time_korte"], 60) or 0) >= 70)
    grov = andel(r["time_lange"], 60) or 0
    fin = andel(r["kv_lange"], 15) or 0
    k4 = (grov >= 100) == (fin >= 100)

    print("\n" + "=" * 92)
    print("MOT KRITERIENE")
    print("=" * 92)
    for navn, v, hva in (
            ("K1 en time beholder 70 %", k1_time, f"{grov:.0f} % igjen"),
            ("K2 minst 15 dager", k2, f"{r['time_lange'].get(0, {}).get('dager', 0)} dager"),
            ("K3 holder begge veier", k3, f"korte: {andel(r['time_korte'], 60) or 0:.0f} % igjen"),
            ("K4 grov og fin peker likt", k4, f"time {grov:.0f} % mot kvarter {fin:.0f} %")):
        print(f"   {navn:28} {'ja ' if v else 'NEI'}  ({hva})")
    print(f"\n   En time sen inngang er {'BRUKBAR' if (k1_time and k3) else 'IKKE brukbar'} som reserve.")
    print("   De fine tallene bygger paa ni dager og er indikasjoner, ikke maalinger.")
    print("\n   Den registrerte regelen staar uansett laast og krever 30 nye handler.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "kost_pst": KOST,
          "resultat": r, "dom": {"K1": bool(k1_time), "K2": bool(k2), "K3": bool(k3),
                                 "K4": bool(k4)}}
    sti = os.path.join(ROT, "sonder", "dram_inngang.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
