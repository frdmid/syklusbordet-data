# ---------------------------------------------------------------------------
# sonde_kjor_daqo_elkem: kan Daqo mot Elkem registreres som en regel?
#
# Frodes valg 07.12.2026 etter den brede letingen: "Ja, maal Daqo". Treffet
# der var Elkems oekt mot Daqos amerikanske oekt dagen foer, b 0,047 med
# t 3,73 paa 2184 dager, t 3,51 med First Solar og SPY i samme regresjon.
# Daqo (DQ) er kinesisk polysilisium notert i USA; Elkem lager silisium.
#
# TRE TING SKILLER DENNE SONDEN FRA SCREENINGEN, og de er grunnen til at den
# kan gi et ANNET svar:
#
# 1. BARE LANGE HANDLER. Screeningen maalte fortegn ganger oekt, altsaa ogsaa
#    shorting. Frode shorter ikke. Halvparten av handlene faller bort, og det
#    er ikke gitt at den LANGE halvdelen er den som bar resultatet. Samme
#    regel som for Hydro: "1,9 ga stoerre gevinst per handel, men bare ti
#    LANGE handler".
# 2. TERSKELEN VELGES UTEN AA SE FREMOVER. Standardavviket regnes paa
#    TRENINGSPERIODEN alene (22.03.2018 til 31.08.2022) og gjoeres om til en
#    FAST prosentgrense, slik alu-regelen har 1,6. Screeningen brukte
#    standardavviket for hele perioden, som er aa bruke fremtiden.
# 3. HOLDEPERIODEN ER SKILT UT. 01.09.2022 til i dag brukes bare til
#    kontroll. PROVENIENS, og den skal staa: jeg har ALT sett ETT tall for
#    denne perioden, nemlig at screeningens toveis-regel paa 1,0 sd ga
#    +0,152 prosent netto der mot +0,286 i foerste halvdel. Perioden er
#    altsaa ikke uberoert. Den er likevel verdt aa skille ut, fordi tallet
#    jeg har sett er for en ANNEN regel (toveis, annen terskel) og fordi
#    alternativet er aa maale alt i ett.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst):
#   Signalet er Daqos oekt, aapning til lukk paa Nasdaq, FERDIG 22:00 norsk
#   tid. I de ukene USA har sommertid og Europa ikke, er amerikansk lukk
#   21:00 norsk tid. Begge ligger minst elleve timer foer Elkem aapner 09:00,
#   saa vinduet beroerer ikke oekten som handles, og det finnes ingen
#   sommertidsbrist av den typen Shanghai og NOD har.
#   Signalet brukes paa den FOERSTE Oslo-dagen ETTER den amerikanske dagen,
#   funnet med searchsorted, aldri med en fast forskyvning. Helger og ulike
#   helligdager haandteres da av seg selv.
#   Handelen er Elkems oekt: aapning 09:00 til lukk 16:25, lukk delt paa
#   aapning. Ingen paagaaende oekt, ingen posisjon over natten.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  LANGE HANDLER ALENE, hele historikken, paa den valgte grensen:
#       minst 30 handler, treffrate minst 55 prosent, netto snitt over null
#       etter 0,073 prosent kostnad, ensidig binomialtest p under 0,10.
#   K2  TERSKELVALGET: grensen er den LAVESTE av 0,5, 1,0, 1,5 og 2,0
#       standardavvik (av treningsperioden) som i TRENINGSPERIODEN gir minst
#       25 lange handler OG netto over +0,20 prosent. Finnes ingen slik, er
#       svaret nei, og ingen annen grense proeves.
#   K3  HOLDEPERIODEN: samme faste prosentgrense maa gi netto over null og
#       treffrate minst 52 prosent etter 01.09.2022.
#   K4  SIGNALET MAA VAERE POLYSILISIUM OG IKKE DAQO: byttes signalet til et
#       likevektet snitt av Daqo og JinkoSolar (JKS), maa regelen fortsatt gi
#       netto over null. Virker bare Daqo, er det ett selskaps saerheter og
#       ikke raavaren, og da registreres ingenting.
#   K5  IKKE BAARET AV FAA DAGER: uten de tre beste handlene fortsatt netto
#       over null. Verste enkelthandel rapporteres.
#   K6  KOSTNADEN: netto ogsaa med 0,10 prosent spread lagt til, fordi Elkem
#       omsetter 2,2 millioner euro per dag mot Hydros 28.
#   K7  HANDLEBART I PRAKSIS: minst 10 lange handler per aar i snitt, ellers
#       tar kravet om 30 nye handler mer enn tre aar.
#
# BESLUTNINGSREGEL: sonden registrerer INGENTING. Bestaar alle syv, er det en
# kandidat Frode kan velge aa registrere som CHALLENGER (Champion er fryst
# fra 07.10.2026), med egen startdato og krav om 30 nye handler. Faller en av
# dem, er svaret nei, og det skal staa like tydelig.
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
TRENING_SLUTT = pd.Timestamp("2022-08-31")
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


def forrige(s, datoer):
    """Siste amerikanske verdi FOER hver Oslo-dato. Ferdig 22:00 norsk tid."""
    s = s.sort_index()
    i = s.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    return pd.Series([s.iloc[j] if j >= 0 else np.nan for j in i],
                     index=pd.DatetimeIndex(datoer))


def fortegnstest(treff, n):
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def lange(df, grense, kost=KOST, uten_beste=0):
    """Regelen: Daqo OPP mer enn grensen, kjoep Elkem i aapningen, selg i
    lukk. Bare lange handler, ingen shorting."""
    s = df[df.sig >= grense]
    if not len(s):
        return {"handler": 0}
    br = s.okt - kost
    if uten_beste and len(br) > uten_beste:
        br = br.sort_values().iloc[:-uten_beste]
    tr = int((br > 0).sum())
    aar = max((s.index.max() - s.index.min()).days / 365.25, 0.5)
    return {"grense_pst": round(float(grense), 3), "handler": int(len(br)),
            "treffrate": round(100 * tr / len(br), 1),
            "netto_snitt": round(float(br.mean()), 3),
            "netto_median": round(float(br.median()), 3),
            "p": round(float(fortegnstest(tr, len(br))), 4),
            "per_aar": round(len(s) / aar, 1),
            "verste": round(float(br.min()), 2),
            "beste": round(float(br.max()), 2),
            "fra": f"{s.index.min():%Y-%m-%d}", "til": f"{s.index.max():%Y-%m-%d}"}


def vis(navn, m):
    if not m.get("handler"):
        print(f"   {navn:42} ingen handler")
        return
    print(f"   {navn:42} {m['handler']:4} lange, treff {m['treffrate']:5.1f} %, "
          f"netto {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.3f} %, "
          f"p {m['p']:.4f}, {m['per_aar']:.1f} per aar")


if __name__ == "__main__":
    print("=" * 104)
    print("KAN DAQO MOT ELKEM REGISTRERES? BARE LANGE HANDLER, TERSKEL VALGT PAA TRENINGEN")
    print("=" * 104)
    elk = yahoo("ELK.OL")
    dq, jks = okt(yahoo("DQ")), okt(yahoo("JKS"))
    df = pd.concat({"sig": forrige(dq, elk.index), "okt": okt(elk),
                    "sol": forrige((dq + jks) / 2, elk.index)}, axis=1).dropna(
                        subset=["sig", "okt"])
    tren, hold = df[df.index <= TRENING_SLUTT], df[df.index > TRENING_SLUTT]
    sd = float(tren.sig.std())
    print(f"   Elkem: {len(elk)} dager, {elk.index.min():%d.%m.%Y} til "
          f"{elk.index.max():%d.%m.%Y}")
    print(f"   felles med Daqo: {len(df)} dager. Trening {len(tren)} dager til "
          f"{TRENING_SLUTT:%d.%m.%Y}, holdeperiode {len(hold)} dager etter.")
    print(f"   Daqos standardavvik i TRENINGEN: {sd:.3f} % (hele perioden: "
          f"{df.sig.std():.3f} %)")
    print(f"   korrelasjon signal mot Elkems oekt, hele perioden: "
          f"{df.sig.corr(df.okt):+.3f}")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "kost_pst": KOST, "spread_pst": SPREAD, "sd_trening_pst": round(sd, 3),
           "n": len(df), "n_trening": len(tren), "n_hold": len(hold),
           "korr": round(float(df.sig.corr(df.okt)), 3)}

    print("\nK2  TERSKELVALGET, MAALT BARE I TRENINGSPERIODEN")
    print("    kravet: laveste terskel med minst 25 lange handler og netto over +0,20 %")
    res["k2"] = {}
    valgt = None
    for k in SD_STEG:
        g = k * sd
        m = lange(tren, g)
        res["k2"][str(k)] = m
        ok = m.get("handler", 0) >= 25 and m.get("netto_snitt", -9) > 0.20
        vis(f"{k} sd  = {g:.2f} %" + ("   <-- VALGT" if ok and valgt is None else ""), m)
        if ok and valgt is None:
            valgt = (k, g)
    if valgt is None:
        print("\n   K2: NEI. Ingen terskel oppfyller kravet i treningsperioden.")
        print("   Da proeves ingen annen grense, og sonden stopper her.")
        res["dom"] = "K2 feilet"
        with open(os.path.join(ROT, "sonder", "daqo_elkem.json"), "w",
                  encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        raise SystemExit(0)
    k, g = valgt
    res["valgt_sd"], res["valgt_grense_pst"] = k, round(g, 3)
    print(f"\n   VALGT GRENSE: {g:.2f} prosent (= {k} standardavvik i treningen)")

    print("\nK1  HELE HISTORIKKEN PAA DEN VALGTE GRENSEN")
    m_alle = lange(df, g)
    vis(f"{g:.2f} %, 2018 til 2026", m_alle)
    res["k1"] = m_alle

    print("\nK3  HOLDEPERIODEN, SAMME FASTE GRENSE")
    m_tren, m_hold = lange(tren, g), lange(hold, g)
    vis(f"trening  {m_tren.get('fra','')} til {m_tren.get('til','')}", m_tren)
    vis(f"holde    {m_hold.get('fra','')} til {m_hold.get('til','')}", m_hold)
    res["k3"] = {"trening": m_tren, "holde": m_hold}

    print("\nK4  SIGNALET SOM SNITT AV DAQO OG JINKOSOLAR")
    d2 = df.dropna(subset=["sol"]).copy()
    d2["sig"] = d2.sol
    sd2 = float(d2[d2.index <= TRENING_SLUTT].sig.std())
    m_sol = lange(d2, k * sd2)
    print(f"   snittets standardavvik i treningen: {sd2:.3f} %, grense "
          f"{k * sd2:.2f} %")
    vis(f"Daqo og Jinko, {k} sd", m_sol)
    res["k4"] = {"sd_trening_pst": round(sd2, 3), "grense_pst": round(k * sd2, 3),
                 **m_sol}

    print("\nK5  UTEN DE TRE BESTE HANDLENE")
    m_u3 = lange(df, g, uten_beste=3)
    vis("hele historikken uten tre beste", m_u3)
    print(f"   verste enkelthandel: {m_alle['verste']:+.2f} %, "
          f"beste: {m_alle['beste']:+.2f} %")
    res["k5"] = m_u3

    print("\nK6  MED 0,10 PROSENT SPREAD I TILLEGG")
    m_sp = lange(df, g, kost=KOST + SPREAD)
    vis(f"kostnad {KOST + SPREAD:.3f} %", m_sp)
    res["k6"] = m_sp

    print("\n" + "=" * 104)
    print("MOT KRITERIENE")
    print("=" * 104)
    d = {}
    d["K1"] = (m_alle["handler"] >= 30 and m_alle["treffrate"] >= 55
               and m_alle["netto_snitt"] > 0 and m_alle["p"] < 0.10)
    d["K2"] = True
    d["K3"] = m_hold.get("handler", 0) > 0 and m_hold["netto_snitt"] > 0 \
        and m_hold["treffrate"] >= 52
    d["K4"] = m_sol.get("handler", 0) > 0 and m_sol["netto_snitt"] > 0
    d["K5"] = m_u3.get("handler", 0) > 0 and m_u3["netto_snitt"] > 0
    d["K6"] = m_sp.get("handler", 0) > 0 and m_sp["netto_snitt"] > 0
    d["K7"] = m_alle["per_aar"] >= 10
    for kk in sorted(d):
        print(f"   {kk}: {'ja' if d[kk] else 'NEI'}")
    alle = all(d.values())
    print(f"\n   -> {'BESTAATT' if alle else 'IKKE BESTAATT'}")
    print("\n   Uansett utfall registrerer sonden ingenting. Bestaatt betyr en")
    print("   kandidat Frode kan velge aa registrere som CHALLENGER, med egen")
    print("   startdato og krav om 30 NYE handler. Champion er fryst fra")
    print("   07.10.2026 og beroeres ikke.")
    res["dom"] = {kk: bool(v) for kk, v in d.items()}
    res["bestaatt"] = bool(alle)

    ut = os.path.join(ROT, "sonder", "daqo_elkem.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
