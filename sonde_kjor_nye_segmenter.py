# ---------------------------------------------------------------------------
# sonde_kjor_nye_segmenter: skal skurlast, masse, raffineringsmargin og staal
# inn paa Syklusbordet?
#
# Frodes bestilling 08.12.2026: "Vurder aa ta disse inn paa syklusbordet",
# med et forslag om tre segmenter: treforedling (skurlast og masse),
# raffineringsmargin og staal (HRC). Forslaget sier selv at raffinering "maa
# testes, ikke antas" og at staal maa sjekkes mot jernmalm-A foer det legges
# inn. Denne sonden gjoer det, og maaler alle fire mot bordets eget opptakskrav.
#
# BORDETS OPPTAKSKRAV (instrumenter.py, 22.09.2026): "Et segment uten et papir
# som folger det er en pris paa en skjerm, ikke en beslutning." Fiskemel,
# urea, kaffe, te, kokosolje, gummi og kalium ble fjernet fordi ingen hadde
# et IKZ-handlbart papir over 0,30 i maanedskorrelasjon. Metoden er den samme
# som i IKZ-sonden: maanedlige logendringer i realpriser (begge sider
# deflatert med amerikansk KPI, papirene regnet om til dollar), r =
# korrelasjonen, rm = partiell korrelasjon etter MSCI World (IWDA.L), fast
# vindu fra 2016-01, minst 72 maaneder.
#
# HVA SOM ALT ER KJENT, og som endrer forslaget:
#   1. MASSE VAR PAA BORDET og ble tatt ut fordi Verdensbanken fjernet
#      woodpulp fra Pink Sheet. FRED har produsentprisen for tremasse,
#      WPU0911, maanedlig fra 1926 (sjekket 08.12.2026).
#   2. PINK SHEET HAR IKKE NORDAMERIKANSK SKURLAST. Kolonnene er "Logs,
#      Cameroon", "Logs, Malaysian", "Sawnwood, Cameroon", "Sawnwood,
#      Malaysian" og "Plywood", altsaa tropisk loevtre. West Fraser, Canfor
#      og Interfor selger nordamerikansk bartre. Riktig serie er FRED
#      WPU0811, produsentprisen for skurlast av bartre, fra 1947. Sonden
#      maaler hvor lite de to har med hverandre aa gjoere.
#   3. STAALVERKENE ER ALT MAALT, men mot jernmalm som INNSATS (IKZ-sonden
#      22.09.2026, "staalverk: malm er innsats"). Her maales de mot
#      staalprisen: FRED WPU1017, staalverksprodukter, fra 1939. Den
#      HRC-spesifikke serien WPU101703 sluttet i 2022 og brukes ikke.
#   4. RAFFINERINGSMARGINEN regnes som 3-2-1: to deler bensin og en del
#      fyringsolje i New York Harbor (FRED DGASNYH og DHOILNYH, dollar per
#      gallon ganger 42) minus Brent (DCOILBRENTEU), maanedssnitt, fra
#      05.1987. Diesel (ULSD) finnes bare fra 2006, saa fyringsolje er
#      destillatet i hele perioden. En margin kan vaere negativ, saa A og
#      endringene regnes paa NIVAAET i dollar per fat, ikke paa logaritmen.
#
# TIDSREGLENE: bare maanedsdata. Inneverende maaned er ikke ferdig og kuttes,
# regnet i norsk tid. Dagsserier blir maanedssnitt, slik Pink Sheet er.
# Papirene: siste dagskurs i maaneden. A regnes punkt-i-tid med de samme
# funksjonene som bordet (kopiert ordrett), slik at ingen maaned ser fremover.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  INSTRUMENT, bordets krav: minst ett IKZ-handlbart papir med r minst
#       0,30 OG rm minst 0,30 mot segmentets serie, minst 72 maaneder fra
#       2016-01. Uten dette tas segmentet ikke inn, uansett hvor god syklusen
#       er.
#   K2  PRISSERIEN: minst 30 aars maanedlig historikk, og en serie som
#       prises paa det papirene faktisk selger.
#   K3  STAAL GIR NOE NYTT (forslagets egen kontroll): korrelasjonen mellom
#       staalets og jernmalmens raa A-serie maa vaere under 0,70, og
#       korrelasjonen i maanedlige realendringer under 0,50. Er den hoeyere,
#       gir segmentet lite nytt.
#   K4  RAFFINERING, BUNNSONEN (forslaget: "maa testes, ikke antas"):
#       bunnsone er raa A og detrendet A begge minst 80, som paa bordet.
#       En episode er foerste maaned i bunnsonen med minst 12 maaneder siden
#       forrige. Kravet: minst 4 episoder; marginen hoeyere 12 maaneder
#       senere i minst 65 prosent av dem; raffineriene (snitt av VLO, MPC,
#       PBF der de finnes) positiv 12-maaneders realavkastning i minst 60
#       prosent; og begge over grunnraten for alle maaneder.
#   K5  Sonden bygger INGENTING paa bordet. Et segment som bestaar K1 og K2
#       (og K3 eller K4 der de gjelder) er et forslag Frode kan godkjenne, og
#       bygges da etter moensteret for oljeservice (29.09.2026).
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
FIKS = "2016-01"
MIN_N = 72
MIN_HIST = 60
GRENSE = 0.30
YUA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                     "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
NAA = pd.Period(dt.datetime.now(OSLO).strftime("%Y-%m"), "M")

PAPIRER = {
    "skurlast": [("WFG", "West Fraser"), ("CFP.TO", "Canfor"), ("IFP.TO", "Interfor")],
    "masse": [("STERV.HE", "Stora Enso"), ("UPM.HE", "UPM"), ("SCA-B.ST", "SCA"),
              ("SUZ", "Suzano"), ("NSKOG.OL", "Norske Skog")],
    "raffinering": [("VLO", "Valero"), ("MPC", "Marathon Petroleum"), ("PBF", "PBF Energy")],
    "staal": [("SSAB-B.ST", "SSAB"), ("MT.AS", "ArcelorMittal"), ("NUE", "Nucor"),
              ("SZG.DE", "Salzgitter"), ("STLD", "Steel Dynamics")],
}
VALUTA = {"CAD": "CADUSD=X", "EUR": "EURUSD=X", "SEK": "SEKUSD=X", "NOK": "NOKUSD=X"}


# ---- Kopiert ordrett fra bordets prisskript, samme A som bordet.
def expanding_pct(x):
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i + 1 >= MIN_HIST:
            out[i] = (v[: i + 1] <= v[i]).sum() / (i + 1)
    return out


def expanding_pct_detrend(x, minn=60):
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100
# ---- slutt paa kopien


def fred(sid):
    """FRED henger paa egne agentnavn, men svarer paa requests sin standard.
    Ingen kontaktadresse sendes."""
    for i in range(3):
        try:
            r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}",
                             timeout=30)
            r.raise_for_status()
            break
        except Exception:
            if i == 2:
                raise
            time.sleep(3)
    d = pd.read_csv(io.StringIO(r.text))
    d.columns = ["dato", "v"]
    d["v"] = pd.to_numeric(d.v, errors="coerce")
    d = d.dropna()
    s = pd.Series(d.v.values, index=pd.PeriodIndex(pd.to_datetime(d.dato), freq="M"))
    s = s.groupby(level=0).mean()          # dagsserier blir maanedssnitt
    return s[s.index < NAA]


_PINK = {}


def pink(kolonne):
    if "x" not in _PINK:
        u = ("https://thedocs.worldbank.org/en/doc/18675f1d1639c7a34d463f59263ba0a2-0050012025/"
             "related/CMO-Historical-Data-Monthly.xlsx")
        r = requests.get(u, timeout=120)
        r.raise_for_status()
        _PINK["x"] = pd.read_excel(io.BytesIO(r.content), sheet_name="Monthly Prices",
                                   header=None)
    x = _PINK["x"]
    hode = [str(c).strip() for c in x.iloc[4].tolist()]
    j = hode.index(kolonne)
    rader = x.iloc[6:, [0, j]].dropna()
    idx = pd.PeriodIndex([str(a).replace("M", "-") for a in rader.iloc[:, 0]], freq="M")
    s = pd.Series(pd.to_numeric(rader.iloc[:, 1], errors="coerce").values, index=idx)
    return s.dropna()


def yahoo_mnd(sym):
    """Siste dagskurs i hver maaned, i dollar. Inneverende maaned kuttes."""
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=YUA, timeout=60).json()["chart"]["result"][0]
    valuta = r["meta"].get("currency", "USD")
    c = pd.Series(r["indicators"]["quote"][0]["close"],
                  index=pd.to_datetime(r["timestamp"], unit="s", utc=True)).dropna()
    c = c.groupby(c.index.tz_convert(OSLO).strftime("%Y-%m")).last()
    c.index = pd.PeriodIndex(c.index, freq="M")
    c = c[c.index < NAA]
    if valuta in VALUTA:
        fx = yahoo_mnd(VALUTA[valuta])
        c = (c * fx.reindex(c.index)).dropna()
    return c


def real(s, cpi):
    return (s * (cpi.iloc[-1] / cpi.reindex(s.index).ffill())).dropna()


def korr(x, y, w):
    """r og partiell rm etter verdensindeksen, paa felles maaneder."""
    d = pd.concat({"x": x, "y": y, "w": w}, axis=1).dropna()
    d = d[d.index >= pd.Period(FIKS, "M")]
    if len(d) < MIN_N:
        return {"n": len(d)}
    rxy = float(d.x.corr(d.y))
    xw, yw = float(d.x.corr(d.w)), float(d.y.corr(d.w))
    nev = np.sqrt((1 - xw ** 2) * (1 - yw ** 2))
    rm = (rxy - xw * yw) / nev if nev > 1e-9 else None
    return {"n": len(d), "r": round(rxy, 3), "rm": round(float(rm), 3)}


if __name__ == "__main__":
    print("=" * 100)
    print("NYE SEGMENTER PAA SYKLUSBORDET: SKURLAST, MASSE, RAFFINERING, STAAL")
    print("=" * 100)
    cpi = fred("CPIAUCSL")
    verden = yahoo_mnd("IWDA.L")
    w = np.log(real(verden, cpi)).diff()

    serier = {"skurlast": real(fred("WPU0811"), cpi),
              "masse": real(fred("WPU0911"), cpi),
              "staal": real(fred("WPU1017"), cpi)}
    gas, ho, brent = fred("DGASNYH"), fred("DHOILNYH"), fred("DCOILBRENTEU")
    margin_nom = ((2 * gas + ho) / 3 * 42 - brent).dropna()
    serier["raffinering"] = real(margin_nom, cpi)
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "segmenter": {}}

    print("\nK2  PRISSERIENE")
    for k, s in serier.items():
        aar = len(s) / 12
        print(f"   {k:12} {len(s):5} maaneder, {s.index.min()} til {s.index.max()}, "
              f"{aar:.0f} aar")
        res["segmenter"][k] = {"maaneder": len(s), "fra": str(s.index.min()),
                               "til": str(s.index.max()), "aar": round(aar, 1)}

    print("\n   Skurlast: Pink Sheets tropiske serier mot nordamerikansk bartre,")
    print("   korrelasjon i maanedlige realendringer fra 2000:")
    bartre = np.log(serier["skurlast"]).diff()
    for kol in ("Sawnwood, Malaysian", "Sawnwood, Cameroon", "Logs, Malaysian"):
        try:
            p = np.log(real(pink(kol), cpi)).diff()
            d = pd.concat({"a": bartre, "b": p}, axis=1).dropna()
            d = d[d.index >= pd.Period("2000-01", "M")]
            print(f"      {kol:22} r {d.a.corr(d.b):+.3f}  ({len(d)} maaneder)")
            res["segmenter"]["skurlast"][f"pink_{kol}"] = round(float(d.a.corr(d.b)), 3)
        except Exception as e:
            print(f"      {kol:22} FEILET {type(e).__name__}")

    print("\n" + "=" * 100)
    print("K1  PAPIRENE MOT SEGMENTET (r og rm, maanedlige realendringer fra 2016-01)")
    print(f"    kravet: minst ett papir med r og rm begge minst {GRENSE:.2f}")
    print("=" * 100)
    for k, papirer in PAPIRER.items():
        s = serier[k]
        x = s.diff() if k == "raffinering" else np.log(s).diff()
        print(f"\n   {k.upper()}" + ("   (endring i dollar per fat, ikke logaritme)"
                                   if k == "raffinering" else ""))
        best, rader = None, {}
        for sym, navn in papirer:
            try:
                y = np.log(real(yahoo_mnd(sym), cpi)).diff()
            except Exception as e:
                print(f"      {navn:20} FEILET {type(e).__name__}")
                continue
            m = korr(x, y, w)
            rader[sym] = m
            if "r" not in m:
                print(f"      {navn:20} bare {m['n']} maaneder")
                continue
            ok = m["r"] >= GRENSE and m["rm"] >= GRENSE
            print(f"      {navn:20} {sym:10} r {m['r']:+.3f}  rm {m['rm']:+.3f}  "
                  f"({m['n']} mnd){'   BESTAAR' if ok else ''}")
            if ok and (best is None or m["rm"] > rader[best]["rm"]):
                best = sym
            time.sleep(0.3)
        res["segmenter"][k]["papirer"] = rader
        res["segmenter"][k]["k1"] = best is not None
        res["segmenter"][k]["beste"] = best

    print("\n" + "=" * 100)
    print("K3  STAAL MOT JERNMALM: GIR SEGMENTET NOE NYTT?")
    print("=" * 100)
    hode = [str(c).strip() for c in _PINK["x"].iloc[4].tolist()]
    malm_kol = next(c for c in hode if c.lower().startswith("iron ore"))
    malm = real(pink(malm_kol), cpi)
    st = serier["staal"]
    a_st = pd.Series((1 - expanding_pct(np.log(st.values))) * 100, index=st.index)
    a_ml = pd.Series((1 - expanding_pct(np.log(malm.values))) * 100, index=malm.index)
    d = pd.concat({"st": a_st, "ml": a_ml}, axis=1).dropna()
    rA = float(d.st.corr(d.ml))
    e = pd.concat({"st": np.log(st).diff(), "ml": np.log(malm).diff()}, axis=1).dropna()
    rE = float(e.st.corr(e.ml))
    e16 = e[e.index >= pd.Period(FIKS, "M")]
    rE16 = float(e16.st.corr(e16.ml))
    print(f"   jernmalmserien er '{malm_kol}'")
    print(f"   raa A-serie, korrelasjon:           {rA:+.3f}  ({len(d)} maaneder fra {d.index.min()})")
    print(f"   maanedlige realendringer:           {rE:+.3f}  ({len(e)} maaneder)")
    print(f"   maanedlige realendringer fra 2016:  {rE16:+.3f}")
    print(f"   staalets A i dag: {a_st.iloc[-1]:.1f}, jernmalmens A i dag: {a_ml.iloc[-1]:.1f}")
    k3 = rA < 0.70 and rE < 0.50
    res["segmenter"]["staal"]["k3"] = {"r_A": round(rA, 3), "r_endring": round(rE, 3),
                                       "r_endring_2016": round(rE16, 3),
                                       "A_staal_naa": round(float(a_st.iloc[-1]), 1),
                                       "A_malm_naa": round(float(a_ml.iloc[-1]), 1),
                                       "bestaatt": bool(k3)}

    print("\n" + "=" * 100)
    print("K4  RAFFINERINGSMARGINEN: HOLDER BUNNSONEN?")
    print("=" * 100)
    m = serier["raffinering"]
    A = pd.Series((1 - expanding_pct(m.values)) * 100, index=m.index)
    Ad = pd.Series(expanding_pct_detrend(m.values), index=m.index)
    bunn = (A >= 80) & (Ad >= 80)
    fram = m.shift(-12) - m
    raff = {}
    for sym, _ in PAPIRER["raffinering"]:
        try:
            raff[sym] = real(yahoo_mnd(sym), cpi)
        except Exception:
            pass
    raff_fram = pd.concat({s: 100 * (v.shift(-12) / v - 1) for s, v in raff.items()},
                          axis=1).mean(axis=1)
    episoder, siste = [], None
    for p in m.index[bunn.values]:
        if siste is None or (p - siste).n >= 12:
            episoder.append(p)
            siste = p
    print(f"   marginen i dag: {m.iloc[-1]:.2f} dollar per fat (realt), A {A.iloc[-1]:.1f}, "
          f"detrendet {Ad.iloc[-1]:.1f}")
    print(f"   {int(bunn.sum())} maaneder i bunnsone, {len(episoder)} episoder:")
    opp_m, opp_r, n_r = 0, 0, 0
    rad_ep = []
    for p in episoder:
        fm = fram.get(p)
        fr = raff_fram.get(p)
        if pd.notna(fm):
            opp_m += fm > 0
        if pd.notna(fr):
            n_r += 1
            opp_r += fr > 0
        print(f"      {p}  margin {m[p]:6.2f}  om 12 mnd {'' if pd.isna(fm) else f'{fm:+6.2f}'}"
              f"   raffinerier 12 mnd {'' if pd.isna(fr) else f'{fr:+6.1f} %'}")
        rad_ep.append({"start": str(p), "margin": round(float(m[p]), 2),
                       "margin_12": None if pd.isna(fm) else round(float(fm), 2),
                       "raff_12_pst": None if pd.isna(fr) else round(float(fr), 1)})
    n_m = sum(1 for p in episoder if pd.notna(fram.get(p)))
    grunn_m = float((fram.dropna() > 0).mean())
    grunn_r = float((raff_fram.dropna() > 0).mean())
    andel_m = opp_m / n_m if n_m else 0
    andel_r = opp_r / n_r if n_r else 0
    print(f"\n   marginen hoeyere 12 mnd senere:   {opp_m} av {n_m} = {100*andel_m:.0f} %"
          f"   (grunnrate alle maaneder {100*grunn_m:.0f} %)")
    print(f"   raffineriene positive 12 mnd:     {opp_r} av {n_r} = {100*andel_r:.0f} %"
          f"   (grunnrate {100*grunn_r:.0f} %)")
    k4 = (n_m >= 4 and andel_m >= 0.65 and andel_r >= 0.60
          and andel_m > grunn_m and andel_r > grunn_r)
    res["segmenter"]["raffinering"]["k4"] = {
        "episoder": rad_ep, "andel_margin": round(andel_m, 3), "grunn_margin": round(grunn_m, 3),
        "andel_raff": round(andel_r, 3), "grunn_raff": round(grunn_r, 3),
        "A_naa": round(float(A.iloc[-1]), 1), "Ad_naa": round(float(Ad.iloc[-1]), 1),
        "bestaatt": bool(k4)}

    print("\n" + "=" * 100)
    print("MOT KRITERIENE")
    print("=" * 100)
    for k in ("skurlast", "masse", "raffinering", "staal"):
        g = res["segmenter"][k]
        k2 = g["aar"] >= 30
        ekstra = ""
        dom = g["k1"] and k2
        if k == "staal":
            dom = dom and g["k3"]["bestaatt"]
            ekstra = f", K3 {'ja' if g['k3']['bestaatt'] else 'NEI'}"
        if k == "raffinering":
            dom = dom and g["k4"]["bestaatt"]
            ekstra = f", K4 {'ja' if g['k4']['bestaatt'] else 'NEI'}"
        g["bestaatt"] = bool(dom)
        print(f"   {k:12} K1 {'ja' if g['k1'] else 'NEI'} (beste {g['beste'] or 'ingen'}), "
              f"K2 {'ja' if k2 else 'NEI'}{ekstra}   ->  "
              f"{'FORSLAG TIL FRODE' if dom else 'tas ikke inn'}")
    print("\n   Sonden bygger ingenting. Et bestaatt segment bygges etter moensteret")
    print("   for oljeservice, etter Frodes godkjenning.")

    ut = os.path.join(ROT, "sonder", "nye_segmenter.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
