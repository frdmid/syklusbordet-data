# ---------------------------------------------------------------------------
# sonde_kjor_borregaard_usa: kan Borregaards drift gjennom oekten handles?
#
# Frodes valg 07.12.2026: "Ja, maal Borregaard". Biproduktet fra den brede
# letingen var at Borregaard, som bare var kontroll der, har t 3,79 mot
# forrige Nasdaq-oekt og 3,39 mot forrige SPY-oekt paa sin EGEN oekt, mens de
# tre maalaksjene ikke har noe. Omsetningen er 1,1 millioner euro per dag.
#
# HYPOTESEN ER STRUKTURELL, IKKE OM BORREGAARD. sonde_kjor_leadlag_norden.py
# fant 01.12.2026 at tykke papirer priser nattnyheten inn i AAPNINGEN mens
# tynne driver gjennom OEKTEN, maalt paa 59 nordiske papirer over fire
# stoerrelsesordener. Borregaard var IKKE i det universet (bare Orkla av
# disse var, med gap b 0,100 t 4,78 og oekt b -0,044 t -1,39, altsaa et tykt
# papir som forventet). Spoersmaalet her er om den drift som tverrsnittet
# forutsier, er stor nok til aa handles i ETT tynt papir etter kostnader.
#
# SIGNALET ER SPY, IKKE QQQ. QQQ ga hoeyere t i screeningen (3,79 mot 3,39),
# og nettopp derfor velges den ikke: aa plukke den beste av to er den
# fiskingen kriteriene skal hindre. SPY er det brede markedet og er det
# `sonde_kjor_leadlag_norden.py` brukte som LEAD_BRED. QQQ rapporteres til
# slutt som en opplysning, ikke som en kandidat.
#
# LAERDOMMEN FRA DAQO, SAMME DAG: regresjonens t bruker BEGGE retninger, og
# en kjoepsregel har bare den lange. Derfor maales bare LANGE handler her,
# fra foerste tall.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst):
#   Signalet er SPYs oekt, aapning til lukk, FERDIG 22:00 norsk tid (21:00 i
#   de ukene USA har sommertid og Europa ikke). Det brukes paa foerste
#   Oslo-dag ETTER den amerikanske dagen, funnet med searchsorted, aldri med
#   en fast forskyvning. Elleve timer foer Oslo aapner.
#   Handelen er Borregaards oekt, aapning 09:00 til lukk 16:25. Ingen
#   paagaaende oekt, ingen posisjon over natten.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  LANGE HANDLER, hele historikken fra 18.10.2012, paa valgt grense:
#       minst 30 handler, treffrate minst 55 prosent, netto over null etter
#       0,073 prosent, ensidig binomialtest p under 0,10.
#   K2  TERSKELVALGET: laveste av 0,5, 1,0, 1,5 og 2,0 standardavvik (av
#       treningsperioden 18.10.2012 til 31.12.2019) som i TRENINGEN gir minst
#       25 lange handler OG netto over +0,10 prosent. Grensen gjoeres om til
#       en fast prosent. Finnes ingen, er svaret nei.
#   K3  HOLDEPERIODEN fra 01.01.2020: netto over null og treffrate minst 52.
#   K4  IKKE BORREGAARDS EGEN TREGHET: i regresjonen av Borregaards oekt mot
#       SPY-signalet, med BORREGAARDS EGEN forrige oekt og DAGENS gap lagt
#       inn som forklaringer, maa SPYs b fortsatt ha t minst 2,5. Tynne
#       papirer er autokorrelerte, og er "signalet" bare papirets eget
#       etterslep, er det ikke nyheter som siver inn.
#   K5  STRUKTUREN: samme regel paa to TYKKE papirer, Equinor og Orkla, maa
#       gi lavere netto enn Borregaard. Paastanden er om tynnhet.
#   K6  KRYSSNITTET, UT AV UTVALGET: samme regel paa 12 tynne Oslo-papirer
#       som ALDRI er maalt slik foer (ikke i det nordiske universet, ikke i
#       screeningen) maa gi positiv netto i MINST 8 av 12. Dette er den
#       egentlige proeven paa mekanismen, fordi Borregaard selv er funnet i
#       utvalget og derfor ikke kan bekrefte seg selv.
#   K7  KOSTNADEN: netto ogsaa med 0,10 prosent spread i tillegg. Borregaard
#       omsetter 1,1 millioner euro per dag.
#   K8  HANDLEBART: minst 10 lange handler per aar.
#
# BESLUTNINGSREGEL: sonden registrerer INGENTING. Bestaar alle aatte, er det
# en kandidat Frode kan velge aa registrere som CHALLENGER med egen
# startdato og krav om 30 nye handler. Champion er fryst fra 07.10.2026.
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
MAAL = "BRG.OL"
TYKKE = ["EQNR.OL", "ORK.OL"]
# Tynne Oslo-papirer som ikke er i det nordiske universet og ikke i
# screeningen. Valgt foer kjoering, paa at de er smaa og har noen aars
# historikk, ikke paa hvordan de oppfoerer seg.
TYNNE = ["VEI.OL", "AFG.OL", "KID.OL", "PROT.OL", "SRBNK.OL", "MING.OL",
         "NONG.OL", "BWLPG.OL", "GSF.OL", "LSG.OL", "SNI.OL", "ODL.OL"]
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
    d = pd.DataFrame({"open": q["open"], "close": q["close"], "volum": q["volume"]},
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


def ols(y, X):
    X1 = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    s2 = e @ e / (len(y) - X1.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    return b[1:], (b / se)[1:]


def fortegnstest(treff, n):
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def lange(df, grense, kost=KOST, uten_beste=0):
    """SPY OPP mer enn grensen, kjoep i aapningen, selg i lukk. Bare lange."""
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
            "verste": round(float(br.min()), 2), "beste": round(float(br.max()), 2),
            "fra": f"{s.index.min():%Y-%m-%d}", "til": f"{s.index.max():%Y-%m-%d}"}


def vis(navn, m):
    if not m.get("handler"):
        print(f"   {navn:44} ingen handler")
        return
    print(f"   {navn:44} {m['handler']:4} lange, treff {m['treffrate']:5.1f} %, "
          f"netto {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.3f} %, "
          f"p {m['p']:.4f}, {m['per_aar']:.1f} per aar")


def sett(sym, lead):
    a = yahoo(sym)
    d = pd.concat({"sig": forrige(lead, a.index), "okt": okt(a), "g": gap(a),
                   "egen": okt(a).shift(1)}, axis=1).dropna(subset=["sig", "okt"])
    oms = float((a.close * a.volum / 11.5).tail(250).median())
    return d, oms


if __name__ == "__main__":
    print("=" * 104)
    print("KAN BORREGAARDS DRIFT GJENNOM OEKTEN HANDLES? SIGNALET ER FORRIGE SPY-OEKT")
    print("=" * 104)
    spy = okt(yahoo("SPY"))
    qqq = okt(yahoo("QQQ"))
    df, oms = sett(MAAL, spy)
    tren, hold = df[df.index <= TRENING_SLUTT], df[df.index > TRENING_SLUTT]
    sd = float(tren.sig.std())
    print(f"   Borregaard: {len(df)} dager, {df.index.min():%d.%m.%Y} til "
          f"{df.index.max():%d.%m.%Y}, omsetning {oms:,.0f} euro per dag")
    print(f"   trening {len(tren)} dager til {TRENING_SLUTT:%d.%m.%Y}, "
          f"holdeperiode {len(hold)} dager etter")
    print(f"   SPYs standardavvik i TRENINGEN: {sd:.3f} % (hele perioden "
          f"{df.sig.std():.3f} %)")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "kost_pst": KOST, "spread_pst": SPREAD, "oms_eur": round(oms),
           "sd_trening_pst": round(sd, 3), "n": len(df)}

    print("\nK2  TERSKELVALGET, BARE I TRENINGSPERIODEN")
    print("    kravet: laveste terskel med minst 25 lange handler og netto over +0,10 %")
    res["k2"], valgt = {}, None
    for k in SD_STEG:
        m = lange(tren, k * sd)
        res["k2"][str(k)] = m
        ok = m.get("handler", 0) >= 25 and m.get("netto_snitt", -9) > 0.10
        vis(f"{k} sd  = {k*sd:.2f} %" + ("   <-- VALGT" if ok and valgt is None else ""), m)
        if ok and valgt is None:
            valgt = (k, k * sd)
    if valgt is None:
        print("\n   K2: NEI. Ingen terskel oppfyller kravet i treningen.")
        print("   Ingen annen grense proeves. Sonden stopper her.")
        res["dom"], res["bestaatt"] = "K2 feilet", False
        with open(os.path.join(ROT, "sonder", "borregaard_usa.json"), "w",
                  encoding="utf-8", newline="\n") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print("\nLagret sonder/borregaard_usa.json")
        raise SystemExit(0)
    k, g = valgt
    res["valgt_sd"], res["valgt_grense_pst"] = k, round(g, 3)
    print(f"\n   VALGT GRENSE: {g:.2f} prosent i SPY (= {k} sd i treningen)")

    print("\nK1  HELE HISTORIKKEN")
    m_alle = lange(df, g)
    vis(f"{g:.2f} %, hele perioden", m_alle)
    res["k1"] = m_alle

    print("\nK3  HOLDEPERIODEN")
    m_tren, m_hold = lange(tren, g), lange(hold, g)
    vis(f"trening  {m_tren.get('fra','')} til {m_tren.get('til','')}", m_tren)
    vis(f"holde    {m_hold.get('fra','')} til {m_hold.get('til','')}", m_hold)
    res["k3"] = {"trening": m_tren, "holde": m_hold}

    print("\nK4  ER DET SPY, ELLER BORREGAARDS EGET ETTERSLEP?")
    d4 = df.dropna(subset=["g", "egen"])
    b1, t1 = ols(d4.okt.values, d4[["sig"]].values)
    b2, t2 = ols(d4.okt.values, d4[["sig", "egen", "g"]].values)
    print(f"   SPY alene:                 b {b1[0]:+.4f}  t {t1[0]:+.2f}   {len(d4)} dager")
    print(f"   med egen forrige oekt og dagens gap:  SPY b {b2[0]:+.4f} t {t2[0]:+.2f}, "
          f"egen b {b2[1]:+.4f} t {t2[1]:+.2f}, gap b {b2[2]:+.4f} t {t2[2]:+.2f}")
    res["k4"] = {"t_alene": round(float(t1[0]), 2),
                 "b_med": round(float(b2[0]), 4), "t_med": round(float(t2[0]), 2),
                 "t_egen": round(float(t2[1]), 2), "t_gap": round(float(t2[2]), 2)}

    print("\nK5  SAMME REGEL PAA TYKKE PAPIRER")
    res["k5"] = {}
    for s in TYKKE:
        d5, o5 = sett(s, spy)
        m = lange(d5, g)
        vis(f"{s} ({o5/1e6:.0f} mill. euro per dag)", m)
        res["k5"][s] = {"oms_eur": round(o5), **m}

    print("\nK6  KRYSSNITTET: 12 TYNNE PAPIRER SOM ALDRI ER MAALT SLIK FOER")
    res["k6"], positive, maalt = {}, 0, 0
    for s in TYNNE:
        try:
            d6, o6 = sett(s, spy)
            m = lange(d6, g)
        except Exception as e:
            print(f"   {s:12} FEILET: {type(e).__name__}")
            continue
        if not m.get("handler"):
            print(f"   {s:12} ingen handler")
            continue
        maalt += 1
        positive += m["netto_snitt"] > 0
        vis(f"{s} ({o6/1e6:.1f} mill. euro per dag)", m)
        res["k6"][s] = {"oms_eur": round(o6), **m}
        time.sleep(0.3)
    print(f"\n   positiv netto i {positive} av {maalt} maalte")
    res["k6_oppsummert"] = {"positive": positive, "maalt": maalt}

    print("\nK7  MED 0,10 PROSENT SPREAD I TILLEGG")
    m_sp = lange(df, g, kost=KOST + SPREAD)
    vis(f"kostnad {KOST + SPREAD:.3f} %", m_sp)
    res["k7"] = m_sp
    print("   uten de tre beste handlene (opplysning, ikke kriterium):")
    vis("hele perioden uten tre beste", lange(df, g, uten_beste=3))

    print("\nQQQ I STEDET FOR SPY (opplysning, ikke en kandidat)")
    dq, _ = sett(MAAL, qqq)
    sdq = float(dq[dq.index <= TRENING_SLUTT].sig.std())
    vis(f"QQQ, {k} sd = {k*sdq:.2f} %", lange(dq, k * sdq))
    res["qqq"] = lange(dq, k * sdq)

    print("\n" + "=" * 104)
    print("MOT KRITERIENE")
    print("=" * 104)
    d = {"K1": (m_alle["handler"] >= 30 and m_alle["treffrate"] >= 55
                and m_alle["netto_snitt"] > 0 and m_alle["p"] < 0.10),
         "K2": True,
         "K3": (m_hold.get("handler", 0) > 0 and m_hold["netto_snitt"] > 0
                and m_hold["treffrate"] >= 52),
         "K4": abs(float(t2[0])) >= 2.5 and float(b2[0]) > 0,
         "K5": all(v.get("netto_snitt", 9) < m_alle["netto_snitt"]
                   for v in res["k5"].values()),
         "K6": positive >= 8,
         "K7": m_sp.get("handler", 0) > 0 and m_sp["netto_snitt"] > 0,
         "K8": m_alle["per_aar"] >= 10}
    for kk in sorted(d):
        print(f"   {kk}: {'ja' if d[kk] else 'NEI'}")
    print(f"\n   -> {'BESTAATT' if all(d.values()) else 'IKKE BESTAATT'}")
    print("\n   Sonden registrerer ingenting. Bestaatt betyr en kandidat Frode kan")
    print("   velge aa registrere som CHALLENGER, med egen startdato og krav om 30")
    print("   nye handler. Champion er fryst fra 07.10.2026 og beroeres ikke.")
    res["dom"] = {kk: bool(v) for kk, v in d.items()}
    res["bestaatt"] = bool(all(d.values()))

    ut = os.path.join(ROT, "sonder", "borregaard_usa.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
