# ---------------------------------------------------------------------------
# sonde_kjor_perp_terskel: er 3,0 prosent det riktige nivaaet for perpsignalet?
#
# Frodes spoersmaal 01.12.2026: «kanskje er den bedre paa 2,9 eller 3,1?»
#
# DENNE SONDEN SKAL IKKE FINNE DEN BESTE TERSKELEN, og det er viktig nok aa
# si foerst. De tre perpreglene er REGISTRERT paa 3,0 med telleverk paa 0 av
# 30. Aa flytte grensen til det tallet som maaler best paa de SAMME dagene
# som fant sammenhengen, er aa tilpasse regelen til stoeyen i sitt eget
# utvalg. Det er den klassiske maaten aa lure seg selv paa, og den er verre
# her enn i Hydro-tilfellet: der ble 1,6 valgt FOER registrering, paa 558
# netter. Her ville 2,9 bli valgt ETTER registrering, paa rundt 145 dager i
# ETT regime.
#
# Dessuten: flytter vi grensen, er det en NY regel med ny startdato, og
# telleverket starter paa null igjen. Det er samme regnestykke som ved
# instrumentbyttet DRAM/DRUP: akkurat naa koster det ingenting, men gevinsten
# maa vaere ekte for aa vaere verdt det.
#
# HVA SONDEN GJOER I STEDET: den maaler FOELSOMHETSKURVEN som en test paa
# regelen vi allerede har. Det er en helt annen bruk av samme tall:
#   En flat kurve rundt 3,0 betyr at regelen ikke henger paa terskelen, og
#   det STYRKER den registrerte regelen.
#   En spiss topp paa 3,0 med svake naboer betyr at 3,0-tallet er stoey, og
#   det SVEKKER den registrerte regelen. Da skal 3,0 fortsatt staa, men vi
#   vet at vi har mindre aa gaa paa.
# Utfallet jeg HAAPER paa er altsaa det kjedelige.
#
# KRITERIENE, SKREVET FOER KJOERING:
#   K1  PLATAA: netto snitt maa vaere positivt paa ALLE tersklene 2,6 / 2,8 /
#       3,0 / 3,2 / 3,4, for alle tre papirene. Et papir der bare 3,0 er
#       positivt, har en spiss topp.
#   K2  NABOENE: ingen av naboene 2,8 og 3,2 maa miste mer enn HALVE netto
#       snittet til 3,0. Mister de mer, er 3,0 et heldig punkt.
#   K3  TERSKELFRI: korrelasjonen mellom nattbevegelsen og papirets egen
#       oekt regnes paa ALLE dager, uavhengig av terskel. Er den solid,
#       hviler regelen paa korrelasjonen og terskelen er bare et
#       handelsfilter. Det er det sterkeste argumentet for aa la 3,0 staa.
#   K4  HANDLER PER AAR: antall signaler per aar skal staa for hver terskel,
#       slik at Hydro-laerdommen er synlig: en stoerre gevinst per handel er
#       verdiloes hvis regelen aldri kan avgjoeres.
#
# BESLUTNINGSREGELEN, satt naa: denne sonden endrer IKKE grensen. Den har to
# mulige utfall, «stol mer» eller «stol mindre», og begge foeres i loggen.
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
PERP = "xyz:DRAM"
UT_TIME, INN_TIME = 22, 9
REGISTRERT = 3.0
TERSKLER = [round(2.0 + 0.1 * i, 1) for i in range(21)]      # 2,0 til 4,0
K1_PUNKT = [2.6, 2.8, 3.0, 3.2, 3.4]
PAPIRER = [("DRAM.DE", "Defiance Memory ETF", 0.25),
           ("NOD.OL", "Nordic Semiconductor", 0.073),
           ("AQ.ST", "AQ Group", 0.073)]
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def perp_1h():
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": PERP, "interval": "1h",
                                    "startTime": 0,
                                    "endTime": int(time.time() * 1000)}}).json()
    return {pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d}


def okt(sym):
    """Papirets egen oekt i prosent: aapning til lukk, per boersdag."""
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return 100 * (d.close / d.open - 1)


def natt(c1, datoer):
    """Nattbevegelsen 22:00 til 09:00 norsk tid, per boersdag."""
    ut = {}
    for d0 in datoer:
        b = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, 0, tzinfo=OSLO)
        a = (dt.datetime(d0.year, d0.month, d0.day, UT_TIME, 0, tzinfo=OSLO)
             - dt.timedelta(days=1))
        ka = c1.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("h"))
        kb = c1.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("h"))
        if ka and kb:
            ut[pd.Timestamp(d0)] = 100 * (kb / ka - 1)
    return pd.Series(ut)


def fortegnstest(treff, n):
    if n == 0:
        return 1.0
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def maal(df, grense, kost, aar):
    s = df[df.n.abs() >= grense]
    if not len(s):
        return None
    br = np.sign(s.n) * s.o
    netto = br - kost
    tr = int((netto > 0).sum())
    # Telleverket paa bordet maaler «riktig» paa BRUTTO, slik regelen ble
    # registrert. Begge staar her, for paa DRAM.DE med 0,25 % kostnad skiller
    # de seg: en regel kan bestaa 60-prosentkravet brutto og likevel ha under
    # 60 prosent handler som tjener penger.
    tr_b = int((br > 0).sum())
    lange = s[s.n > 0]
    return {"grense": grense, "handler": int(len(s)), "lange": int(len(lange)),
            "per_aar": round(len(s) / aar, 1),
            "treffrate": round(float(100 * tr / len(s)), 1),
            "treffrate_brutto": round(float(100 * tr_b / len(s)), 1),
            "netto_snitt": round(float(netto.mean()), 3),
            "netto_median": round(float(netto.median()), 3),
            "p": round(float(fortegnstest(tr, len(s))), 4),
            "verste": round(float(netto.min()), 2),
            "beste": round(float(netto.max()), 2)}


if __name__ == "__main__":
    print("=" * 96)
    print("FOELSOMHETSKURVEN FOR PERPSIGNALETS GRENSE (registrert paa 3,0 %)")
    print("=" * 96)
    c1 = perp_1h()
    res, dom = {}, {}

    for sym, navn, kost in PAPIRER:
        o = okt(sym)
        n = natt(c1, [d.date() for d in o.index])
        df = pd.concat({"n": n, "o": o}, axis=1).dropna()
        aar = max(len(df) / 252, 1e-9)
        korr = float(df.n.corr(df.o))
        print(f"\n{sym}  {navn}   kostnad {kost} %")
        print(f"   {len(df)} felles dager ({aar:.2f} aar).  "
              f"K3 terskelfri korrelasjon natt mot oekt: {korr:+.3f}")
        print(f"   {'grense':>7} {'handler':>8} {'per aar':>8} {'treff':>8} "
              f"{'brutto':>8} {'netto':>10} {'median':>9} {'p':>8}")
        rader = []
        for x in TERSKLER:
            m = maal(df, x, kost, aar)
            if m is None:
                print(f"   {x:7.1f}      ingen handler")
                continue
            rader.append(m)
            merke = "  <-- REGISTRERT" if abs(x - REGISTRERT) < 1e-9 else ""
            print(f"   {x:7.1f} {m['handler']:8} {m['per_aar']:8.1f} "
                  f"{m['treffrate']:6.1f} % {m['treffrate_brutto']:6.1f} % "
                  f"{m['netto_snitt']:+8.3f} % "
                  f"{m['netto_median']:+7.2f} % {m['p']:8.4f}{merke}")
        res[sym] = {"navn": navn, "kost_pst": kost, "dager": int(len(df)),
                    "aar": round(aar, 2), "korr_terskelfri": round(korr, 3),
                    "kurve": rader}
        ved = {r["grense"]: r for r in rader}
        n30 = ved.get(3.0)
        k1 = all(ved.get(x, {}).get("netto_snitt", -9) > 0 for x in K1_PUNKT)
        if n30:
            k2 = all(ved.get(x, {}).get("netto_snitt", -9) >= 0.5 * n30["netto_snitt"]
                     for x in (2.8, 3.2))
        else:
            k2 = False
        dom[sym] = {"K1_plataa": bool(k1), "K2_naboene": bool(k2),
                    "K3_korr": round(korr, 3),
                    "netto_30": n30["netto_snitt"] if n30 else None,
                    "netto_28": ved.get(2.8, {}).get("netto_snitt"),
                    "netto_32": ved.get(3.2, {}).get("netto_snitt"),
                    "beste_terskel": (max(rader, key=lambda r: r["netto_snitt"])["grense"]
                                      if rader else None)}
        print(f"   K1 plataa 2,6-3,4 positivt: {'JA' if k1 else 'NEI'}    "
              f"K2 naboene holder halvparten: {'JA' if k2 else 'NEI'}    "
              f"best maalte terskel: {dom[sym]['beste_terskel']}")

    print("\n" + "=" * 96)
    print("DOMMEN")
    print("=" * 96)
    alle = all(d["K1_plataa"] and d["K2_naboene"] for d in dom.values())
    print(f"   K1 og K2 for alle tre papirer: {'BESTAATT' if alle else 'IKKE BESTAATT'}")
    print("   Grensen endres IKKE av denne sonden. Utfallet er «stol mer» eller")
    print("   «stol mindre» paa regelen som alt er registrert paa 3,0.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "spoersmaal": "er 3,0 % riktig nivaa for perpsignalet",
          "registrert_grense": REGISTRERT,
          "hensikt": ("foelsomhetskurve som TEST paa den registrerte regelen, "
                      "ikke soek etter beste terskel"),
          "beslutningsregel": "sonden endrer ikke grensen",
          "papirer": res, "dom": dom, "alle_bestaatt": bool(alle)}
    os.makedirs(os.path.join(ROT, "sonder"), exist_ok=True)
    sti = os.path.join(ROT, "sonder", "perp_terskel.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
