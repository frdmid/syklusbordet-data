# ---------------------------------------------------------------------------
# sonde_kjor_dram_norden: virker signalet paa nordiske halvledere?
#
# Frodes spoersmaal 01.12.2026. Og her maa designet forklares foerst, for
# det er valgt stikk i strid med hva som foeles naturlig.
#
# HVORFOR IKKE AATTE NYE ENKELTAKSJER. Vi har allerede maalt femten navn paa
# de SAMME 145 dagene: tolv Oslo-aksjer, pluss ELABS, ENSU og DRAM.DE. Hvert
# nytt navn hever terskelen for ALLE, fordi sjansen for at minst ett av dem
# ser bra ut vokser med antallet. Aa teste aatte til ville ikke gi aatte nye
# sjanser til aa finne noe, det ville gjort funnene vi alt har svakere. Det
# er den vanligste maaten aa lure seg selv paa i dette faget.
#
# DERFOR TRE KURVER, ALTSAA TRE HYPOTESER. Hver kurv er en paastand om en
# mekanisme, ikke en samling lodd:
#   A  HALVLEDERE: NOD.OL, MYCR.ST, SIVE.ST, NAPA.OL
#      Paastand: minnesyklusen flytter nordiske halvlederselskaper.
#   B  ELEKTRONIKKPRODUKSJON: NOTE.ST, HANZA.ST, AQ.ST
#      Paastand: de som BYGGER med brikkene foelger etterspoerselen etter dem.
#   C  STORE TEKNOLOGISELSKAPER: NOKIA.HE, ERIC-B.ST, HEXA-B.ST
#      Paastand: ingen. Dette er kontrollen. Slaar C like godt ut som A, er
#      det ikke minne vi maaler, men nordisk teknologi generelt.
# Kurvene er likevektet paa dagsavkastning i prosent, saa ulike valutaer og
# kursnivaaer ikke spiller inn. Oslo, Stockholm og Helsinki aapner alle
# 09:00 norsk tid, saa det registrerte vinduet passer uendret.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Kurvens raa korrelasjon mot natten minst 0,20.
#   K2  Etter at kurv C er regnet bort maa A eller B ha minst 0,15 igjen.
#       Uten dette maaler vi nordisk teknologi, ikke minne.
#   K3  Minst 25 handler paa grensen 3 %, treffrate minst 60 %, netto over
#       null med 0,25 % kostnad.
#   K4  Beste kurv maa slaa 95. persentil av den hoeyeste korrelasjonen man
#       faar naar nattserien forskyves tilfeldig (500 trekninger, tre kurver).
#   K5  Og det strengeste, som foelger av alt vi alt har lett gjennom:
#       beste kurv maa ha HOEYERE korrelasjon enn DRAM.DE sine 0,283.
#       Etter femten navn og tre kurver er noe svakere enn instrumentet vi
#       alt har, ikke til aa skille fra selve letingen.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. En kurv som bestaar
# alle fem er en kandidat til naermere undersoekelse, ikke en regel. De to
# registrerte reglene staar uroert.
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
PERP, DRAM = "xyz:DRAM", "DRAM.DE"
KURVER = {
    "A halvledere": ["NOD.OL", "MYCR.ST", "SIVE.ST", "NAPA.OL"],
    "B elektronikkproduksjon": ["NOTE.ST", "HANZA.ST", "AQ.ST"],
    "C store teknologiselskaper": ["NOKIA.HE", "ERIC-B.ST", "HEXA-B.ST"],
}
GRENSE, KOST = 3.0, 0.25
DRAM_KORR = 0.283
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


def rest(serie, faktor):
    df = pd.concat({"a": serie, "f": faktor}, axis=1).dropna()
    if len(df) < 20:
        return pd.Series(dtype=float)
    beta = np.polyfit(df.f, df.a, 1)[0]
    return df.a - beta * df.f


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
    print("=" * 96)
    print("VIRKER SIGNALET PAA NORDISKE HALVLEDERE?")
    print("=" * 96)
    c1 = perp_timer()
    enkelt, mangler = {}, []
    for navn, syms in KURVER.items():
        for s in syms:
            if s in enkelt:
                continue
            try:
                enkelt[s] = okt(s)
            except Exception:
                mangler.append(s)
    if mangler:
        print("   hentet ikke: " + ", ".join(mangler))
    enkelt[DRAM] = okt(DRAM)

    kurv = {navn: pd.concat([enkelt[s] for s in syms if s in enkelt], axis=1).mean(axis=1)
            for navn, syms in KURVER.items()}
    natt = natt_per_dag(c1, [d.date() for d in kurv["A halvledere"].index])
    print(f"   {len(natt)} boersdager, {int((natt.abs() >= GRENSE).sum())} over grensen paa {GRENSE} %")
    print(f"   Oslo, Stockholm og Helsinki aapner alle 09:00 norsk tid\n")

    print(f"   {'kurv':28} {'raa':>7} {'etter C':>9} {'handler':>8} {'treff':>7} {'netto':>8}")
    print("   " + "-" * 70)
    rad = []
    for navn, serie in kurv.items():
        df = pd.concat({"n": natt, "o": serie}, axis=1).dropna()
        raa = float(df.n.corr(df.o))
        if navn.startswith("C"):
            rm = float("nan")
        else:
            r2 = rest(serie, kurv["C store teknologiselskaper"])
            d2 = pd.concat({"n": natt, "r": r2}, axis=1).dropna()
            rm = float(d2.n.corr(d2.r)) if len(d2) > 20 else float("nan")
        h = handel(natt, serie)
        rad.append({"kurv": navn, "papirer": KURVER[navn], "raa": round(raa, 3),
                    "etter_C": None if np.isnan(rm) else round(rm, 3), **h})
        print(f"   {navn:28} {raa:+7.3f} {'' if np.isnan(rm) else f'{rm:+9.3f}'}"
              f"{'' if not np.isnan(rm) else '         '} {h.get('handler', 0):8} "
              f"{h.get('treffrate', 0):6.1f} % {h.get('netto_snitt', 0):+7.2f} %")
    print("   " + "-" * 70)
    print("   enkeltpapirene i kurvene, bare som beskrivelse:")
    for s in sorted(enkelt):
        if s == DRAM:
            continue
        df = pd.concat({"n": natt, "o": enkelt[s]}, axis=1).dropna()
        print(f"      {s:11} {float(df.n.corr(df.o)):+.3f}")
    dfd = pd.concat({"n": natt, "o": enkelt[DRAM]}, axis=1).dropna()
    print(f"   {DRAM} til sammenligning: {float(dfd.n.corr(dfd.o)):+.3f}")

    rng = np.random.default_rng(20261201)
    n_arr = natt.values
    maks = []
    for _ in range(500):
        falsk = pd.Series(np.roll(n_arr, int(rng.integers(5, len(n_arr) - 5))), index=natt.index)
        beste = 0.0
        for serie in kurv.values():
            df = pd.concat({"n": falsk, "o": serie}, axis=1).dropna()
            beste = max(beste, abs(float(df.n.corr(df.o))))
        maks.append(beste)
    terskel = float(np.percentile(maks, 95))
    best = max(rad, key=lambda x: x["raa"])

    print(f"\n   NULLFORDELING for tre kurver: 95. persentil {terskel:.3f}")
    print("\n" + "=" * 96)
    print(f"MOT KRITERIENE, for den beste ({best['kurv']})")
    print("=" * 96)
    k1 = best["raa"] >= 0.20
    k2 = (best.get("etter_C") or -9) >= 0.15
    k3 = (best.get("handler", 0) >= 25 and best.get("treffrate", 0) >= 60
          and best.get("netto_snitt", -9) > 0)
    k4 = best["raa"] > terskel
    k5 = best["raa"] > DRAM_KORR
    for navn, v, hva in (("K1 raa minst 0,20", k1, f"{best['raa']:+.3f}"),
                         ("K2 igjen etter kurv C", k2, f"{best.get('etter_C')}"),
                         ("K3 handel holder", k3, f"{best.get('treffrate', 0):.0f} % treff, "
                          f"{best.get('netto_snitt', 0):+.2f} %"),
                         ("K4 slaar nullfordelingen", k4, f"{best['raa']:.3f} mot {terskel:.3f}"),
                         ("K5 slaar DRAM.DE", k5, f"{best['raa']:.3f} mot {DRAM_KORR}")):
        print(f"   {navn:28} {'ja ' if v else 'NEI'}  ({hva})")
    print(f"\n   {'KANDIDAT' if all((k1, k2, k3, k4, k5)) else 'INGEN KURV BESTOD'}")
    print("\n   De to registrerte reglene staar uroert.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "dager": int(len(natt)), "kurver": rad, "null_95": round(terskel, 3),
          "dram_korr": DRAM_KORR, "beste": best["kurv"],
          "enkeltpapirer": {s: round(float(pd.concat({"n": natt, "o": enkelt[s]}, axis=1)
                                           .dropna().corr().iloc[0, 1]), 3)
                            for s in enkelt},
          "dom": {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4": bool(k4),
                  "K5": bool(k5), "kandidat": bool(all((k1, k2, k3, k4, k5)))}}
    sti = os.path.join(ROT, "sonder", "dram_norden.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
