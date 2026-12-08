# ---------------------------------------------------------------------------
# sonde_kjor_masse_signal: hvilket signalnivaa boer masse ha?
#
# Frodes bestilling 08.12.2026: "Kan du regne paa hva som boer vaere
# signalnivaa for masse? Test mot 1, 3, 6, 9, 12 og 24 mnd holdetid."
#
# FORBEHOLDET, skrevet foer kjoering og staaende her med vilje: masse kom
# paa bordet i dag som observasjon, og staar paa A 81,2 og detrendet 83,1.
# Et signalnivaa som velges ETTER at vi vet at segmentet staar i sonen, er
# akkurat den fiskingen bordet skal unngaa. Derfor:
#   1. Regelen for hvordan nivaaet velges staar under, og flyttes ikke.
#   2. Nivaaet maa holde paa PRISENS lange historikk, delt i to halvdeler,
#      og ikke bare paa papirenes 25 aar, som har faa uavhengige bunner.
#   3. Et nivaa som bestaar er et forslag til en CHALLENGER med egen
#      startdato. Championen er fryst fra 07.10.2026 og beroeres ikke.
#
# HVA SOM MAALES
#   Signalet: bordets egne skaarer paa produsentprisen for tremasse (BLS
#   WPU0911, realt med KPI-speilet fra 1913), punkt-i-tid:
#     A og Ad begge minst T   (bordets form, "bunnsone" paa T=80)
#     Ad alene minst T         (raa A alene skilte ikke paa bordet 2011-2026)
#   for T = 70, 75, 80, 85 og 90.
#   Utfallet maales paa to ting:
#     PRISEN: endringen i real produsentpris over h maaneder.
#     PAPIRENE: likevektet realavkastning (dollar, utbyttejustert, deflatert)
#       for UPM og Stora Enso (fra 2000) og Suzano (fra 2008), de som finnes.
#   Holdetider h = 1, 3, 6, 9, 12 og 24 maaneder, som Frode ba om.
#
# TIDSREGLENE (skillen tid-og-tidssoner):
#   BLS publiserer produsentprisen for maaned t rundt den 15. i maaned t+1.
#   Signalet for maaned t kan derfor tidligst handles ved UTGANGEN av t+1,
#   og det er der inngangen settes. Ingen maaned bruker en verdi som ikke
#   var publisert. Skaarene regnes med de samme funksjonene som bordet, saa
#   persentilen i maaned t bruker bare historikken til og med t.
#   Inneverende maaned (desember 2026) er ikke ferdig og kuttes, i norsk tid.
#
# EPISODER, ikke maaneder: overlappende maaneder i samme bunn er ikke
#   uavhengige. En episode er foerste maaned signalet er paa etter minst 12
#   maaneder uten. Grunnraten er ALLE maaneder med skaar, maalt likt.
#
# KRITERIENE FOR AA ANBEFALE ET NIVAA, SKREVET FOER KJOERING:
#   K1  PRISEN, begge halvdeler (1931 til 1978 og 1979 til 2026, delt der
#       antall maaneder med skaar er likt): paa h = 12 OG h = 24 maa
#       episodenes median vaere over grunnratens median, og andelen positive
#       episoder minst 60 prosent, i HVER halvdel. Minst 4 episoder per
#       halvdel.
#   K2  PAPIRENE, fra 2000: paa h = 12 OG h = 24 maa episodenes median vaere
#       over grunnratens median, med minst 3 episoder.
#   K3  VALGET: anbefalt nivaa er det LAVESTE T som bestaar K1 og K2. Lavest,
#       fordi et lavere nivaa gir flere episoder og dermed raskere vet vi om
#       det virker. Bestaar ingen, anbefales ingen, og masse forblir
#       observasjon.
#   h = 1, 3, 6 og 9 rapporteres som beskrivelse, ikke som krav: bordet er
#   bygget for bunner som tar aar, og korte holdetider maaler mest stoey i en
#   pris som kommer tre maaneder etter markedet.
#   K4  Sonden endrer INGENTING paa bordet.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import sonde_kjor_nye_segmenter as m  # noqa: E402  samme FRED-henting og A-funksjoner

OSLO = ZoneInfo("Europe/Oslo")
NAA = m.NAA
TER = [70, 75, 80, 85, 90]
HOLD = [1, 3, 6, 9, 12, 24]
KRAV_H = [12, 24]
PUBL = 1          # maaneder fra maaned t til signalet kan handles (utgangen av t+1)
PAUSE = 12        # maaneder uten signal foer en ny episode
PAPIRER = [("UPM.HE", "UPM"), ("STERV.HE", "Stora Enso"), ("SUZ", "Suzano")]
VALUTA = {"EUR": "EURUSD=X"}


def kpi_speil():
    r = requests.get("https://raw.githubusercontent.com/datasets/cpi-us/main/data/cpiai.csv",
                     timeout=60)
    r.raise_for_status()
    c = pd.read_csv(io.StringIO(r.text))
    s = pd.Series(pd.to_numeric(c.iloc[:, 1], errors="coerce").values,
                  index=pd.PeriodIndex(c.iloc[:, 0].astype(str).str[:7], freq="M")).dropna()
    return s[s.index < NAA]


def yahoo_justert(sym):
    """Utbyttejustert siste kurs i maaneden, i dollar. Inneverende maaned kuttes."""
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=m.YUA, timeout=60).json()["chart"]["result"][0]
    valuta = r["meta"].get("currency", "USD")
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or \
        r["indicators"]["quote"][0]["close"]
    c = pd.Series(adj, index=pd.to_datetime(r["timestamp"], unit="s", utc=True)).dropna()
    c = c.groupby(c.index.tz_convert(OSLO).strftime("%Y-%m")).last()
    c.index = pd.PeriodIndex(c.index, freq="M")
    c = c[c.index < NAA]
    if valuta in VALUTA:
        fx = m.yahoo_mnd(VALUTA[valuta])
        c = (c * fx.reindex(c.index)).dropna()
    return c


def fram(serie, h):
    """Avkastning i prosent fra utgangen av t+PUBL til utgangen av t+PUBL+h,
    plassert paa signalmaaneden t."""
    return 100 * (serie.shift(-(PUBL + h)) / serie.shift(-PUBL) - 1)


def episoder(paa):
    ut, siste = [], None
    for p, v in paa.items():
        if v and (siste is None or (p - siste).n > PAUSE):
            ut.append(p)
        if v:
            siste = p
    return ut


def maal(paa, utfall, fra=None, til=None):
    """Episodenes utfall mot grunnraten for alle maaneder med skaar."""
    u = utfall
    if fra is not None:
        u = u[u.index >= fra]
    if til is not None:
        u = u[u.index <= til]
    grunn = u.dropna()
    ep = [p for p in episoder(paa.reindex(u.index).fillna(False)) if pd.notna(u.get(p))]
    v = np.array([u[p] for p in ep])
    if not len(grunn):
        return None
    return {"n": len(ep), "median": float(np.median(v)) if len(v) else None,
            "pos": float((v > 0).mean()) if len(v) else None,
            "grunn_median": float(grunn.median()), "grunn_pos": float((grunn > 0).mean()),
            "episoder": [str(p) for p in ep]}


def kort(x):
    if x is None or x["median"] is None:
        return "  ingen episoder        "
    return (f"{x['n']:2} ep, med {x['median']:+6.1f} % (grunn {x['grunn_median']:+5.1f}), "
            f"pos {100*x['pos']:3.0f} %")


if __name__ == "__main__":
    print("=" * 108)
    print("MASSE: HVILKET SIGNALNIVAA, OG HVA SKJER ETTER 1 TIL 24 MAANEDER?")
    print("=" * 108)
    cpi = kpi_speil()
    nom = m.fred("WPU0911")
    real = (nom * (cpi.iloc[-1] / cpi.reindex(nom.index).ffill())).dropna()
    lr = np.log(real.values)
    A = pd.Series((1 - m.expanding_pct(lr)) * 100, index=real.index)
    Ad = pd.Series(m.expanding_pct_detrend(lr), index=real.index)
    med_skaar = A.notna() & Ad.notna()
    skaar_idx = real.index[med_skaar.values]
    midt = skaar_idx[len(skaar_idx) // 2]
    print(f"   produsentprisen realt {real.index[0]} til {real.index[-1]}, skaar fra "
          f"{skaar_idx[0]}. Halvdelene deles ved {midt}.")
    print(f"   i dag ({real.index[-1]}): A {A.iloc[-1]:.1f}, Ad {Ad.iloc[-1]:.1f}")

    kurv = {}
    for sym, navn in PAPIRER:
        try:
            kurv[sym] = (yahoo_justert(sym) * (cpi.iloc[-1] / cpi.reindex(
                yahoo_justert(sym).index).ffill())).dropna()
            print(f"   {navn:12} {kurv[sym].index[0]} til {kurv[sym].index[-1]}")
        except Exception as e:
            print(f"   {navn:12} FEILET {type(e).__name__}")

    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "A_naa": round(float(A.iloc[-1]), 1), "Ad_naa": round(float(Ad.iloc[-1]), 1),
           "deling": str(midt), "regler": {}}

    regler = {}
    for T in TER:
        regler[f"A og Ad >= {T}"] = (A >= T) & (Ad >= T)
        regler[f"Ad >= {T}"] = Ad >= T

    for navn, paa in regler.items():
        print("\n" + "-" * 108)
        nep = len(episoder(paa))
        print(f"{navn}:   {int(paa.sum())} maaneder paa, {nep} episoder totalt, "
              f"paa i dag: {'JA' if bool(paa.iloc[-1]) else 'nei'}")
        print("-" * 108)
        r = {"maaneder": int(paa.sum()), "episoder": nep, "paa_naa": bool(paa.iloc[-1]),
             "pris": {}, "papir": {}}
        for h in HOLD:
            pf = fram(real, h)
            f1 = maal(paa, pf, til=midt)
            f2 = maal(paa, pf, fra=midt + 1)
            pap = pd.concat({s: fram(v, h) for s, v in kurv.items()}, axis=1).mean(axis=1)
            pap = pap[pap.index >= pd.Period("2000-01", "M")]
            fp = maal(paa, pap)
            print(f"   h {h:2}  PRIS foerste: {kort(f1)}   andre: {kort(f2)}")
            print(f"         PAPIR 2000-: {kort(fp)}")
            r["pris"][h] = {"foerste": f1, "andre": f2}
            r["papir"][h] = fp

        def ok_pris(x):
            return (x and x["n"] >= 4 and x["median"] is not None
                    and x["median"] > x["grunn_median"] and x["pos"] >= 0.60)

        def ok_papir(x):
            return (x and x["n"] >= 3 and x["median"] is not None
                    and x["median"] > x["grunn_median"])

        k1 = all(ok_pris(r["pris"][h]["foerste"]) and ok_pris(r["pris"][h]["andre"])
                 for h in KRAV_H)
        k2 = all(ok_papir(r["papir"][h]) for h in KRAV_H)
        r["k1"], r["k2"] = bool(k1), bool(k2)
        print(f"   K1 prisen i begge halvdeler, 12 og 24 mnd: {'ja' if k1 else 'NEI'}   "
              f"K2 papirene, 12 og 24 mnd: {'ja' if k2 else 'NEI'}")
        res["regler"][navn] = r

    print("\n" + "=" * 108)
    print("K3  ANBEFALT NIVAA (laveste T som bestaar K1 og K2)")
    print("=" * 108)
    for form in ("A og Ad >= ", "Ad >= "):
        kandidater = [T for T in TER if res["regler"][f"{form}{T}"]["k1"]
                      and res["regler"][f"{form}{T}"]["k2"]]
        valgt = kandidater[0] if kandidater else None
        res[f"anbefalt_{form.strip()}"] = valgt
        print(f"   {form}T:  {'T = ' + str(valgt) if valgt else 'ingen bestaar'}"
              f"   (bestaar: {kandidater or 'ingen'})")
    print("\n   Bestaatt betyr et forslag til en CHALLENGER med egen startdato. Sonden")
    print("   endrer ingenting paa bordet, og Championen er fryst fra 07.10.2026.")

    ut = os.path.join(ROT, "sonder", "masse_signal.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {ut}")
