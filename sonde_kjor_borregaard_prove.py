# ---------------------------------------------------------------------------
# sonde_kjor_borregaard_prove: EN eneste prove, ut av utvalget
#
# Frodes valg 07.12.2026: "Ja, siste prove". `sonde_kjor_borregaard_usa.py`
# bestod ikke, men terskelkriteriet der var daarlig utformet: det valgte den
# LAVESTE terskelen med netto over +0,10 prosent, og det ble 0,5
# standardavvik, som har 49,6 prosent treff og NEGATIV median. Kriteriet ble
# ikke flyttet, og sonden regnet holdeperioden BARE paa den terskelen.
#
# DERFOR ER DETTE EN ENESTE PROVE, OG DEN ER AERLIG PAA HVA SOM ER SETT:
#
#   SETT ALT:  treningsperioden paa alle fire terskler. 1,0 sd ga der 206
#              lange handler, 58,7 prosent treff, +0,307 prosent netto og
#              p 0,0073. Terskelregelen under er altsaa utformet MENS jeg
#              visste dette, og jeg vet derfor paa forhaand at den velger
#              1,0 sd. Det later jeg ikke som noe annet.
#   SETT:      holdeperioden paa 0,5 sd (netto -0,046 prosent).
#   USETT:     holdeperioden paa 1,0 sd. DET er proven. Ett tall.
#
# Naar dette er kjoert, er Borregaard brukt opp paa disse dataene. Faller
# proven, proeves ingen annen terskel, ingen annen indeks og ingen annen
# variant. Det staar i K6.
#
# TIDSREGLENE: som i `sonde_kjor_borregaard_usa.py`. Signalet er SPYs oekt,
# aapning til lukk, ferdig 22:00 norsk tid (21:00 i ukene med ulik sommertid),
# brukt paa foerste Oslo-dag etter, funnet med searchsorted. Handelen er
# Borregaards oekt 09:00 til 16:25. Ingen paagaaende oekt.
#
# TERSKELEN, FASTSATT AV DENNE REGELEN PAA TRENINGEN ALENE: den laveste av
# 0,5, 1,0, 1,5 og 2,0 standardavvik som i treningen gir minst 25 lange
# handler, treffrate minst 55 prosent, POSITIV MEDIAN og p under 0,10. Det
# var medianen og treffraten som manglet forrige gang.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  PROVEN, i holdeperioden 01.01.2020 til i dag, paa den faste grensen:
#       minst 25 lange handler, treffrate minst 55 prosent, netto over null
#       etter 0,073 prosent, ensidig binomialtest p under 0,10. Alle fire.
#   K2  SPREAD: netto over null ogsaa med 0,10 prosent spread i tillegg.
#   K3  STABILT INNENFOR HOLDEPERIODEN: positiv netto i BEGGE halvdeler.
#   K4  IKKE BAARET AV 2020: hele 2020 tas ut (koronakrakket ga baade
#       ekstreme SPY-bevegelser og ekstreme Oslo-oekter, og en grense paa
#       0,65 prosent i SPY treffes nesten daglig da). Netto maa fortsatt
#       vaere over null med treffrate minst 52 prosent.
#   K5  HANDLEBART: minst 10 lange handler per aar i holdeperioden.
#   K6  ETTERPAA: uansett utfall proeves ingen annen terskel, indeks eller
#       variant paa Borregaard. Bestaar den, er det en kandidat Frode kan
#       velge aa registrere som CHALLENGER med egen startdato og krav om 30
#       nye handler. Champion er fryst fra 07.10.2026.
#
# I TILLEGG, OG TYDELIG MERKET SOM IKKE EN PROVE: den bedre hypotesen fra
# forrige sonde, "SPY opp men aapningen fulgte ikke etter", maales BARE paa
# treningsperioden. Treningen er alt brukt, saa en hypotese kan formes der
# uten aa bruke opp noe. Den er da utestet og krever ferske data senere.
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
SPREAD = 0.10
TRENING_SLUTT = pd.Timestamp("2019-12-31")
SD_STEG = [0.5, 1.0, 1.5, 2.0]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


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


def gap(d):
    return 100 * (d.open / d.close.shift(1) - 1)


def forrige(s, datoer):
    s = s.sort_index()
    i = s.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    return pd.Series([s.iloc[j] if j >= 0 else np.nan for j in i],
                     index=pd.DatetimeIndex(datoer))


def fortegnstest(treff, n):
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def lange(df, grense, kost=KOST, krav_gap=None):
    """SPY OPP mer enn grensen, kjoep i aapningen, selg i lukk. Bare lange.
    krav_gap: hvis satt, bare dager der Borregaards gap er UNDER dette."""
    s = df[df.sig >= grense]
    if krav_gap is not None:
        s = s[s.g < krav_gap]
    if not len(s):
        return {"handler": 0}
    br = s.okt - kost
    tr = int((br > 0).sum())
    aar = max((s.index.max() - s.index.min()).days / 365.25, 0.5)
    return {"grense_pst": round(float(grense), 3), "handler": int(len(br)),
            "treffrate": round(100 * tr / len(br), 1),
            "netto_snitt": round(float(br.mean()), 3),
            "netto_median": round(float(br.median()), 3),
            "p": round(float(fortegnstest(tr, len(br))), 4),
            "per_aar": round(len(s) / aar, 1),
            "verste": round(float(br.min()), 2), "beste": round(float(br.max()), 2),
            "fra": f"{s.index.min():%Y-%m-%d}", "til": f"{s.index.max():%Y-%m-%d}"}


def vis(navn, m):
    if not m.get("handler"):
        print(f"   {navn:46} ingen handler")
        return
    print(f"   {navn:46} {m['handler']:4} lange, treff {m['treffrate']:5.1f} %, "
          f"netto {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.3f} %, "
          f"p {m['p']:.4f}, {m['per_aar']:.1f} per aar")


if __name__ == "__main__":
    print("=" * 104)
    print("BORREGAARD: EN ENESTE PROVE UT AV UTVALGET")
    print("=" * 104)
    brg = yahoo("BRG.OL")
    spy = okt(yahoo("SPY"))
    df = pd.concat({"sig": forrige(spy, brg.index), "okt": okt(brg),
                    "g": gap(brg)}, axis=1).dropna(subset=["sig", "okt"])
    tren, hold = df[df.index <= TRENING_SLUTT], df[df.index > TRENING_SLUTT]
    sd = float(tren.sig.std())
    print(f"   Borregaard {len(df)} dager. Trening {len(tren)} til "
          f"{TRENING_SLUTT:%d.%m.%Y}, holdeperiode {len(hold)} etter.")
    print(f"   SPYs standardavvik i treningen: {sd:.3f} %")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "kost_pst": KOST, "spread_pst": SPREAD, "sd_trening_pst": round(sd, 3)}

    print("\nTERSKELEN, FASTSATT PAA TRENINGEN ALENE")
    print("   kravet: minst 25 handler, treff minst 55 %, POSITIV median, p under 0,10")
    valgt, res["trening"] = None, {}
    for k in SD_STEG:
        m = lange(tren, k * sd)
        res["trening"][str(k)] = m
        ok = (m.get("handler", 0) >= 25 and m.get("treffrate", 0) >= 55
              and m.get("netto_median", -9) > 0 and m.get("p", 1) < 0.10)
        vis(f"{k} sd = {k*sd:.2f} %" + ("   <-- VALGT" if ok and valgt is None else ""), m)
        if ok and valgt is None:
            valgt = (k, k * sd)
    if valgt is None:
        print("\n   Ingen terskel oppfyller kravet i treningen. Proven faller bort.")
        res["dom"], res["bestaatt"] = "ingen terskel", False
    else:
        k, g = valgt
        res["valgt_sd"], res["valgt_grense_pst"] = k, round(g, 3)
        print(f"\n   GRENSEN ER {g:.2f} PROSENT I SPY (= {k} sd i treningen)")

        print("\n" + "=" * 104)
        print(f"K1  PROVEN: HOLDEPERIODEN 01.01.2020 TIL I DAG PAA {g:.2f} PROSENT")
        print("=" * 104)
        m = lange(hold, g)
        vis("holdeperioden", m)
        res["k1"] = m

        print("\nK2  MED 0,10 PROSENT SPREAD")
        m2 = lange(hold, g, kost=KOST + SPREAD)
        vis(f"kostnad {KOST + SPREAD:.3f} %", m2)
        res["k2"] = m2

        print("\nK3  HALVDELENE AV HOLDEPERIODEN")
        midt = len(hold) // 2
        h1, h2 = hold.iloc[:midt], hold.iloc[midt:]
        m3a, m3b = lange(h1, g), lange(h2, g)
        vis(f"{h1.index.min():%Y-%m} til {h1.index.max():%Y-%m}", m3a)
        vis(f"{h2.index.min():%Y-%m} til {h2.index.max():%Y-%m}", m3b)
        res["k3"] = {"foerste": m3a, "andre": m3b}

        print("\nK4  HOLDEPERIODEN UTEN HELE 2020")
        u20 = hold[hold.index.year != 2020]
        m4 = lange(u20, g)
        vis("2021 til i dag", m4)
        vis("bare 2020, til sammenligning", lange(hold[hold.index.year == 2020], g))
        res["k4"] = m4

        print("\n" + "=" * 104)
        print("MOT KRITERIENE")
        print("=" * 104)
        d = {"K1": (m.get("handler", 0) >= 25 and m.get("treffrate", 0) >= 55
                    and m.get("netto_snitt", -9) > 0 and m.get("p", 1) < 0.10),
             "K2": m2.get("handler", 0) > 0 and m2["netto_snitt"] > 0,
             "K3": (m3a.get("handler", 0) > 0 and m3a["netto_snitt"] > 0
                    and m3b.get("handler", 0) > 0 and m3b["netto_snitt"] > 0),
             "K4": (m4.get("handler", 0) > 0 and m4["netto_snitt"] > 0
                    and m4["treffrate"] >= 52),
             "K5": m.get("per_aar", 0) >= 10}
        for kk in sorted(d):
            print(f"   {kk}: {'ja' if d[kk] else 'NEI'}")
        print(f"\n   -> {'BESTAATT' if all(d.values()) else 'IKKE BESTAATT'}")
        res["dom"] = {kk: bool(v) for kk, v in d.items()}
        res["bestaatt"] = bool(all(d.values()))

    print("\n" + "=" * 104)
    print("IKKE EN PROVE: DEN BEDRE HYPOTESEN, MAALT BARE PAA TRENINGEN")
    print("   'SPY opp, men Borregaards aapning fulgte ikke etter'. Treningen er")
    print("   alt brukt, saa en hypotese kan formes her. Den er UTESTET.")
    print("=" * 104)
    g_h = 1.0 * sd
    res["hypotese_trening"] = {}
    for kg in (0.0, 0.25, 0.5):
        m = lange(tren, g_h, krav_gap=kg)
        vis(f"SPY over {g_h:.2f} % og gap under {kg:+.2f} %", m)
        res["hypotese_trening"][str(kg)] = m
    print("   til sammenligning, uten krav til gapet:")
    vis(f"SPY over {g_h:.2f} %", lange(tren, g_h))

    ut = os.path.join(ROT, "sonder", "borregaard_prove.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
