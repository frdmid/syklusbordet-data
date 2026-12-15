# ---------------------------------------------------------------------------
# sonde_kjor_indekser_d: bordets kapitulasjon D paa aksjeindekser, med
# verdsettelse som tilleggskrav
#
# Frodes bestilling 15.12.2026: "Ja, kjoer sonden med D og verdsettelse",
# etter forslaget: D paa indeksen som signal (dataene og episodene finnes),
# verdsettelse som tilleggskrav ("falt mye, og ikke dyrt"). For S&P 500 er
# verdsettelsen CAPE mot renta; for Nasdaq-100 og Oslo er P/E bare
# informasjon, fordi historikken er for kort (sondene tidligere i dag).
#
# KJOERES LOKALT og staar i sonder_ferdige.txt fra foerste kjoering (Shiller-
# fila trenger xlrd). Utskrift i sonder/indekser_d.txt og .json.
#
# HVA SOM MAALES
#   D: bordets egen formel (kapitulasjon_d.ledd og kontekst_miners._d): fall
#     fra rullende femaarstopp (maanedsslutt, minst 12 maaneder) og andel av
#     siste 52 uker under 200-dagers snitt, hver som persentil mot egen
#     historikk (minst 60 maaneder), snittet, ganget med |fall|/30 (maks 1).
#     Hoey D = mer kapitulert. Funksjonen d_serie under gir hele serien; at
#     den er lik bordets, kontrolleres ved kjoering mot kontekst_miners._d
#     paa siste maaned (kjoeringen stopper hvis ikke).
#   Indeksene (daglige sluttkurser):
#     S&P 500     ^GSPC hos Yahoo fra 30.12.1927, kursindeks uten utbytte
#     Nasdaq-100  ^NDX hos Yahoo fra 1985-10, kursindeks uten utbytte
#     Oslo        Oedegaards verdivektede Oslo-indeks (VW, daglige
#                 avkastninger fra 1980, ba-odegaard.no) til 04.03.2013,
#                 deretter OSEBX.OL (hovedindeksen, GI). Lenket paa
#                 avkastning. Kontrollert 15.12.2026 paa overlappet 2013 til
#                 2024: korrelasjon 0,98 daglig og 0,97 maanedlig, 8,9 mot
#                 9,8 prosent i aaret. Lukkekurser, aldri aapningskurs.
#   Signalet: "D >= T" for T = 40, 50, 60, 70, 80, 90.
#     For S&P 500 ogsaa "D >= T og ikke dyrt": Shillers Excess CAPE Yield
#     (1/CAPE minus realrente paa tiaarslaan, hans kolonne) skal IKKE ligge i
#     den dyreste tredjedelen av egen historikk opp til maaneden (persentil
#     over 1/3, samme tredjedel som _toppen i kontekst_miners bruker).
#   Utfallet: endring i prosent i samme indeks over h maaneder.
#   Holdetider h = 1, 3, 6, 9, 12, 24, 36 og 60 maaneder.
#
# NIVAAENE ble valgt etter at episodene var TALT (bare naar signalet er paa,
#   ingen utfall sett), 15.12.2026: paa 70 til 90 har S&P 500 bare 3 til 5
#   episoder, paa 50 og 60 har den 11 og 10 (6/5 og 6/4 per halvdel, 3 fra
#   1993). Derfor 40 til 90 i steg paa 10. Nasdaq-100 har 1 til 3 episoder
#   og Oslo 3 til 6 paa alle nivaaer, med 1 til 2 i andre halvdel: K1 KAN
#   IKKE PROEVES for dem, og der er sonden beskrivende.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert 15.12.2026
#   15:22, 0 feil): Yahoo-dagsbarer leses med dato i boersens tidssone.
#   Oedegaards datoer er norske handelsdager. D for maaned t bruker sluttkurser
#   til og med siste handelsdag i t (New York stenger 22:00 norsk tid, 21:00 i
#   ukene USA og Europa har ulik sommertid; Oslo 16:20). Signalet handles ved
#   utgangen av maaned t+1 (PUBL = 1), som i de andre sondene; det er
#   forsiktig, fordi en handel neste dag ville vaert mulig. Inneverende maaned
#   (desember 2026) kuttes, i norsk tid. ECY for maaned t bruker Shillers
#   maanedssnitt og interpolerte inntjening; feilen er liten for et
#   tiaarssnitt.
#
# EPISODER: foerste maaned signalet er paa etter minst 12 maaneder uten.
#   Grunnraten er ALLE maaneder med D i samme periode, maalt likt.
#
# KRITERIENE, SKREVET FOER KJOERING (de vanlige):
#   K1  Begge halvdeler av perioden med D: paa h = 12 OG h = 24 maa
#       episodenes median vaere over grunnratens median, og minst 60 prosent
#       positive, i HVER halvdel, med minst 4 episoder per halvdel.
#   K2  Fra 1993-01: paa h = 12 OG h = 24 maa episodenes median vaere over
#       grunnratens median, med minst 3 episoder.
#   K3  Anbefalt nivaa er det LAVESTE T som bestaar K1 og K2, per indeks og
#       form. "For faa episoder" skilles fra "proevd og falt".
#   K4  Sonden endrer INGENTING paa bordet.
# BESKRIVENDE, avgjoer ingenting: alle maaneder signalet er paa mot
#   grunnraten, og for Nasdaq-100 og Oslo P/E-skaaren A (WorldPERatio) i
#   episodemaanedene der den finnes.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

warnings.filterwarnings("ignore", message="Mean of empty slice")
ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
from kontekst_miners import UA, _dagskurs, _d, _exp_pct, _expanding_pct, TOPPVINDU, FULLT_FALL  # noqa: E402
from kontekst_indekser import hent_shiller, hent_worldperatio, WPE  # noqa: E402
from sonde_kjor_cape_spx import episoder, maal, kort, vurder, samlet  # noqa: E402

OSLO = ZoneInfo("Europe/Oslo")
NAA = pd.Period(dt.datetime.now(OSLO).strftime("%Y-%m"), "M")
TER = [40, 50, 60, 70, 80, 90]
HOLD = [1, 3, 6, 9, 12, 24, 36, 60]
KRAV_H = [12, 24]
PUBL = 1
NYERE = pd.Period("1993-01", "M")
OEDEGAARD = "https://ba-odegaard.no/financial_data/ose_asset_pricing_data/Norway_market_portfolios_daily.csv"


def d_serie(daglig):
    """Hele D-serien, maanedlig, med bordets formel (kapitulasjon_d.ledd og _d)."""
    m = daglig.resample("ME").last().dropna()
    m.index = m.index.to_period("M")
    topp = m.rolling(TOPPVINDU, min_periods=12).max()
    fall = (m / topp - 1) * 100
    ma = daglig.rolling(200, min_periods=120).mean()
    uke = (daglig < ma).resample("W").last().dropna().astype(float)
    a = (uke.rolling(52, min_periods=26).mean() * 100).resample("ME").last()
    a.index = a.index.to_period("M")
    a = a.reindex(fall.index)
    d = np.nanmean(np.vstack([_exp_pct(fall.values), _exp_pct(-a.values)]), axis=0)
    d = d * np.clip(np.abs(fall.values) / FULLT_FALL, 0, 1)
    ut = pd.Series(d, index=fall.index)
    kontroll = _d(daglig)
    siste = ut.dropna()
    assert kontroll is not None and abs(round(float(siste.iloc[-1]), 1) - kontroll[0]) < 1e-9, \
        f"d_serie avviker fra bordets _d: {siste.iloc[-1]} mot {kontroll}"
    return ut, m


def gspc():
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC",
                     params={"period1": -1600000000, "period2": int(time.time()), "interval": "1d"},
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    tz = r["meta"].get("exchangeTimezoneName") or "America/New_York"
    idx = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).normalize().tz_localize(None)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=idx, dtype=float).dropna()
    return s[~s.index.duplicated(keep="last")]


def oslo():
    r = requests.get(OEDEGAARD, headers=UA, timeout=60)
    r.raise_for_status()
    o = pd.read_csv(io.StringIO(r.text))
    o.index = pd.to_datetime(o["date"].astype(str), format="%Y%m%d")
    b = _dagskurs("OSEBX.OL")
    start = b.index[0]
    vw = (1 + o["VW"][o.index <= start]).cumprod()
    vw = vw / vw.iloc[-1] * b.iloc[0]
    return pd.concat([vw[vw.index < start], b]), str(start.date())


def ecy_billighet(innhold):
    d = pd.read_excel(io.BytesIO(innhold), sheet_name="Data", header=None, skiprows=8)
    d = d.iloc[:, [0, 16]]
    d.columns = ["dato", "ECY"]
    d = d[pd.to_numeric(d["dato"], errors="coerce").notna()].apply(pd.to_numeric, errors="coerce")
    aar = np.floor(d["dato"]).astype(int)
    mnd = np.rint((d["dato"] - aar) * 100).astype(int)
    s = pd.Series(d["ECY"].values, index=pd.PeriodIndex(
        [f"{a}-{m:02d}" for a, m in zip(aar, mnd)], freq="M")).dropna()
    s = s[s.index < NAA]
    # hoey ECY = billig; persentil av egen historikk opp til maaneden, 0 til 1
    return pd.Series(_expanding_pct(s.values), index=s.index), s


def fram(serie, h):
    return 100 * (serie.shift(-(PUBL + h)) / serie.shift(-PUBL) - 1)


def maaneder(paa, utfall, idx):
    u = utfall.reindex(idx).dropna()
    p = paa.reindex(u.index).fillna(False).astype(bool)
    if not p.any():
        return None
    return {"n_mnd": int(p.sum()), "median": float(u[p].median()),
            "pos": float((u[p] > 0).mean()), "grunn_median": float(u.median())}


def kort_mnd(x):
    if x is None:
        return "ingen maaneder"
    return (f"{x['n_mnd']:3} mnd, med {x['median']:+6.1f} % (grunn {x['grunn_median']:+5.1f}), "
            f"pos {100*x['pos']:3.0f} %")


def test(navn, D, kurs, ekstra=None, pe_A=None):
    D = D[D.index < NAA]
    kurs = kurs[kurs.index < NAA]
    idx = D.dropna().index
    midt = idx[len(idx) // 2]
    print(f"   D fra {idx[0]} til {idx[-1]} ({len(idx)} mnd), halvdelene deles ved {midt}. "
          f"I dag ({idx[-1]}): D {D[idx[-1]]:.1f}")
    regler = {}
    for T in TER:
        regler[f"D >= {T}"] = (D >= T).reindex(idx)
        if ekstra is not None:
            regler[f"D >= {T} og ikke dyrt"] = ((D >= T) & ekstra.reindex(D.index).fillna(False)).reindex(idx)
    res = {"fra": str(idx[0]), "til": str(idx[-1]), "deling": str(midt),
           "D_naa": round(float(D[idx[-1]]), 1), "regler": {}}
    for rnavn, paa in regler.items():
        eps = episoder(paa)
        r = {"maaneder": int(paa.sum()), "episoder": [str(p) for p in eps],
             "paa_naa": bool(paa.iloc[-1]), "utfall": {}}
        if pe_A is not None:
            r["pe_A_i_episodene"] = {str(p): (None if pd.isna(pe_A.get(p)) else round(float(pe_A[p]), 1))
                                     for p in eps}
        print("\n" + "-" * 112)
        print(f"{navn}  {rnavn}:   {int(paa.sum())} maaneder paa, {len(eps)} episoder "
              f"{[str(p) for p in eps]}")
        if pe_A is not None:
            print(f"   P/E-skaaren A i episodene (WorldPERatio, der den finnes): {r['pe_A_i_episodene']}")
        print("-" * 112)
        for h in HOLD:
            f = fram(kurs, h)
            f1 = maal(paa, f, idx, til=midt)
            f2 = maal(paa, f, idx, fra=midt + 1)
            fn = maal(paa, f, idx, fra=NYERE)
            mm = maaneder(paa, f, idx)
            print(f"   h {h:2}  foerste: {kort(f1)}  andre: {kort(f2)}")
            print(f"         fra 1993: {kort(fn)}  alle mnd paa: {kort_mnd(mm)}")
            r["utfall"][h] = {"foerste": f1, "andre": f2, "nyere": fn, "maaneder": mm}
        k1 = samlet([vurder(r["utfall"][h][d], 4, True) for h in KRAV_H for d in ("foerste", "andre")])
        k2 = samlet([vurder(r["utfall"][h]["nyere"], 3, False) for h in KRAV_H])
        r["k1"], r["k2"] = k1, k2
        print(f"   K1 begge halvdeler, 12 og 24 mnd: {k1}    K2 fra 1993, 12 og 24 mnd: {k2}")
        res["regler"][rnavn] = r
    res["anbefalt"] = {}
    former = ["D >= "] + (["D >= {} og ikke dyrt"] if ekstra is not None else [])
    for form in former:
        navnT = (lambda T: f"{form}{T}") if "{}" not in form else (lambda T: form.format(T))
        kand = [T for T in TER if res["regler"][navnT(T)]["k1"] == "ja"
                and res["regler"][navnT(T)]["k2"] == "ja"]
        nokkel = form.replace("{}", "T") if "{}" in form else form + "T"
        res["anbefalt"][nokkel] = kand[0] if kand else None
        print(f"   K3 {nokkel}:  {'T = ' + str(kand[0]) if kand else 'ingen bestaar'}   (K1/K2: " +
              ", ".join(f"{T}: {res['regler'][navnT(T)]['k1']}/{res['regler'][navnT(T)]['k2']}"
                        for T in TER) + ")")
    return res


def pe_skaar(nokkel):
    url, fra, _ = WPE[nokkel]
    s, _ = hent_worldperatio(url)
    s = s[(s.index >= pd.Period(fra, "M")) & (s.index < NAA)]
    return pd.Series((1 - _expanding_pct(np.log(s.values))) * 100, index=s.index)


if __name__ == "__main__":
    print("=" * 112)
    print("KAPITULASJON D PAA AKSJEINDEKSER, MED VERDSETTELSE SOM TILLEGGSKRAV")
    print("=" * 112)
    alt = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M")}

    innhold, url = hent_shiller()
    bill, ecy = ecy_billighet(innhold)
    ikke_dyrt = bill > 1 / 3
    print(f"   ECY (Shiller) {ecy.index[0]} til {ecy.index[-1]}; i dag {ecy.iloc[-1]*100:.2f} prosent, "
          f"persentil {bill.iloc[-1]*100:.1f} (ikke dyrt: {'ja' if ikke_dyrt.iloc[-1] else 'NEI'})")

    print("\n" + "=" * 112)
    print("S&P 500 (^GSPC fra 1927)")
    print("=" * 112)
    D, m = d_serie(gspc())
    alt["spx"] = test("S&P 500", D, m, ekstra=ikke_dyrt)

    print("\n" + "=" * 112)
    print("NASDAQ-100 (^NDX fra 1985)")
    print("=" * 112)
    D, m = d_serie(_dagskurs("^NDX"))
    alt["ndx"] = test("Nasdaq-100", D, m, pe_A=pe_skaar("ndx"))

    print("\n" + "=" * 112)
    serie, skjot = oslo()
    print(f"OSLO (Oedegaard VW fra 1980, OSEBX fra {skjot})")
    print("=" * 112)
    D, m = d_serie(serie)
    alt["oslo"] = test("Oslo", D, m, pe_A=pe_skaar("nor"))
    alt["oslo"]["skjot"] = skjot

    print("\n   Bestaatt betyr et forslag. Sonden endrer ingenting paa bordet.")
    ut = os.path.join(ROT, "sonder", "indekser_d.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(alt, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {ut}")
