# ---------------------------------------------------------------------------
# sonde_kjor_dram_helg: boer hele helgen regnes som natten til mandag?
#
# Frodes spoersmaal 30.11.2026. Den registrerte regelen maaler 22:00 til
# 09:00 norsk tid, ogsaa paa mandager. Da ser den bare de siste elleve
# timene av en pause paa rundt 63 timer: perpen handles hele helgen, mens
# Xetra har vaert stengt siden fredag 17:30. Spoersmaalet er om de timene
# inneholder informasjon regelen i dag kaster.
#
# TRE VINDUER, maalt paa de SAMME dagene:
#   A  registrert:  22:00 forrige dag  ->  09:00        (dagens regel)
#   B  hele pausen: 18:00 forrige BOERSDAG -> 09:00     (tar med den
#      amerikanske oekten hver dag, og hele helgen foer mandag)
#   C  bare helgen: som A, men mandager maales fra fredag 18:00
#
# 18:00 og ikke 17:30 fordi perpen bare har timescandles. 18:00 er etter
# Xetra-lukk, saa ingen av vinduene ser inn i oekten de skal forutsi.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Et nytt vindu maa oeke korrelasjonen mot oekten med minst 0,05
#       mot A, maalt paa de samme dagene.
#   K2  Det maa ha minst 25 handler, treffrate minst like hoey som A, og
#       netto snitt minst like hoeyt som A.
#   K3  Mandagene alene maa peke samme vei som helheten. Er gevinsten
#       baaret av en eller to mandager, teller den ikke.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte
# regelen fra 30.11.2026 staar laast og krever 30 nye handler uansett hva
# denne sonden viser. Bestaar et nytt vindu alle tre kriteriene, er det en
# KANDIDAT til en egen, ny regel med egen startdato, ikke en endring av den
# gamle. Det ville vaere aa flytte maalstengene etter at ballen er sparket.
#
# Terskelen: B og C har lengre vinduer og dermed stoerre utslag, saa de faar
# flere signaler paa samme grense. Derfor rapporteres begge deler: samme
# grense (3 %) og en grense justert slik at antall handler blir omtrent likt.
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
AAPNER, STENGER_ETTER = 9, 18          # norsk tid
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def perp_timer():
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": PERP, "interval": "1h",
                                    "startTime": 0,
                                    "endTime": int(time.time() * 1000)}}).json()
    return {pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d}


def etf_dager():
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{ETF}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    # Dagens uferdige oekt ut, samme rettelse som i hovedsonden 30.11.2026.
    return d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]


def kurs(c1, dato, time_no):
    """Perpkursen paa et klokkeslett i norsk tid, hentet som timescandle."""
    t = dt.datetime(dato.year, dato.month, dato.day, time_no, tzinfo=OSLO)
    return c1.get(pd.Timestamp(t.astimezone(dt.timezone.utc)).floor("h"))


def bevegelser(c1, eu):
    """Ett rad per boersdag: de tre vinduene og oekten de skal forutsi."""
    dager = list(eu.index)
    rader = []
    for i in range(1, len(dager)):
        d, forrige = dager[i], dager[i - 1]
        slutt = kurs(c1, d, AAPNER)
        a0 = kurs(c1, d - pd.Timedelta(days=1), 22)
        b0 = kurs(c1, forrige, STENGER_ETTER)
        if slutt is None or a0 is None or b0 is None:
            continue
        okt = 100 * (eu.close[d] / eu.open[d] - 1)
        mandag = d.weekday() == 0
        rader.append({"dato": d, "mandag": mandag,
                      "timer_b": (d.normalize() + pd.Timedelta(hours=AAPNER)
                                  - (forrige.normalize() + pd.Timedelta(hours=STENGER_ETTER))
                                  ).total_seconds() / 3600,
                      "A": 100 * (slutt / a0 - 1),
                      "B": 100 * (slutt / b0 - 1),
                      "C": 100 * (slutt / (b0 if mandag else a0) - 1),
                      "okt": okt})
    return pd.DataFrame(rader).set_index("dato")


def maal(df, kol, grense):
    s = df[df[kol].abs() >= grense]
    if not len(s):
        return {"handler": 0}
    br = np.sign(s[kol]) * s.okt
    netto = br - KOST
    return {"handler": len(s), "treff": int((br > 0).sum()),
            "treffrate": round(100 * float((br > 0).mean()), 1),
            "netto_snitt": round(float(netto.mean()), 2),
            "netto_median": round(float(netto.median()), 2),
            "korr": round(float(df[kol].corr(df.okt)), 3),
            "grense": grense}


def grense_for_likt(df, kol, mal):
    """Grensen som gir omtrent like mange handler som A paa 3 %."""
    beste, avstand = GRENSE, 1e9
    for g in np.arange(2.0, 12.01, 0.1):
        n = int((df[kol].abs() >= g).sum())
        if abs(n - mal) < avstand:
            beste, avstand = round(float(g), 1), abs(n - mal)
    return beste


def linje(navn, m):
    if not m.get("handler"):
        print(f"   {navn:28} ingen handler")
        return
    print(f"   {navn:28} {m['handler']:3} handler, korr {m['korr']:+.3f}, "
          f"treff {m['treffrate']:5.1f} %, netto snitt {m['netto_snitt']:+.2f} %, "
          f"median {m['netto_median']:+.2f} %")


if __name__ == "__main__":
    print(__doc__ if __doc__ else "")
    print("=" * 78)
    print("BOER HELE HELGEN REGNES SOM NATTEN TIL MANDAG?")
    print("=" * 78)
    c1, eu = perp_timer(), etf_dager()
    df = bevegelser(c1, eu)
    print(f"   {len(df)} boersdager, {int(df.mandag.sum())} av dem mandager")
    print(f"   vindu B er {df[~df.mandag].timer_b.median():.0f} timer paa vanlige dager "
          f"og {df[df.mandag].timer_b.median():.0f} timer paa mandager")
    print(f"   vindu A er alltid 11 timer")
    print()

    print("SAMME GRENSE FOR ALLE TRE (3 %)")
    a = maal(df, "A", GRENSE)
    linje("A registrert 22:00", a)
    linje("B hele pausen 18:00", maal(df, "B", GRENSE))
    linje("C bare helgen", maal(df, "C", GRENSE))
    print()

    print("GRENSE JUSTERT SLIK AT ANTALL HANDLER BLIR LIKT")
    gb, gc = grense_for_likt(df, "B", a["handler"]), grense_for_likt(df, "C", a["handler"])
    linje(f"B ved {gb} %", maal(df, "B", gb))
    linje(f"C ved {gc} %", maal(df, "C", gc))
    print()

    print("MANDAGENE ALENE (K3)")
    man = df[df.mandag]
    print(f"   {len(man)} mandager i utvalget")
    for kol, g in (("A", GRENSE), ("B", GRENSE), ("C", GRENSE)):
        linje(f"{kol} paa mandager", maal(man, kol, g))
    print()

    print("=" * 78)
    print("MOT KRITERIENE")
    print("=" * 78)
    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "dager": len(df), "mandager": int(df.mandag.sum()),
          "samme_grense": {k: maal(df, k, GRENSE) for k in "ABC"},
          "likt_antall": {"B": maal(df, "B", gb), "C": maal(df, "C", gc)},
          "mandager_alene": {k: maal(man, k, GRENSE) for k in "ABC"}}
    for kol in ("B", "C"):
        m = ut["likt_antall"][kol]
        k1 = m.get("korr", -9) >= a["korr"] + 0.05
        k2 = (m.get("handler", 0) >= 25 and m.get("treffrate", 0) >= a["treffrate"]
              and m.get("netto_snitt", -9) >= a["netto_snitt"])
        mm, ma = ut["mandager_alene"][kol], ut["mandager_alene"]["A"]
        k3 = mm.get("handler", 0) > 0 and mm.get("netto_snitt", -9) >= ma.get("netto_snitt", 9)
        ut.setdefault("dom", {})[kol] = {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3),
                                         "bestaatt": bool(k1 and k2 and k3)}
        print(f"   {kol}: K1 korrelasjon {'ja' if k1 else 'nei'}, "
              f"K2 handler og netto {'ja' if k2 else 'nei'}, "
              f"K3 mandagene {'ja' if k3 else 'nei'}  ->  "
              f"{'KANDIDAT' if (k1 and k2 and k3) else 'ikke bestaatt'}")
    print()
    print("   Uansett utfall: den registrerte regelen fra 30.11.2026 staar laast")
    print("   og krever 30 nye handler. Et vindu som bestaar her er en NY regel")
    print("   med egen startdato, ikke en endring av den gamle.")
    sti = os.path.join(ROT, "sonder", "dram_helg.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
