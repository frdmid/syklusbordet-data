# ---------------------------------------------------------------------------
# sonde_kjor_cape_spx: gir bordets A og Ad paa S&P 500-CAPE et signal?
#
# Frodes bestilling 15.12.2026: "Test S&P med cape som sonde. Vanlige krav:
# test ulike nivaaer for signal og flere holdetider". Samme oppsett som
# sonde_kjor_masse_signal (08.12.2026), med de samme kravene der de passer.
#
# KJOERES LOKALT, ikke i Actions: Shiller-fila er .xls og trenger xlrd, som
# ikke staar i requirements.txt. Sonden staar derfor i sonder_ferdige.txt fra
# foerste kjoering, og utskriften ligger i sonder/cape_spx.txt.
#
# HVA SOM MAALES
#   Signalet: bordets egne skaarer (kontekst_miners, kopi av de frosne
#   formlene i priser.py) paa log(CAPE). Hoey A betyr billig.
#     A og Ad begge minst T   (bordets form, "bunnsone" paa T=80)
#     Ad alene minst T
#   for T = 70, 75, 80, 85 og 90.
#   Utfallet: S&P 500 realt med utbytte reinvestert (Shillers "Real Total
#   Return Price"), endring i prosent over h maaneder.
#   Holdetider h = 1, 3, 6, 9, 12, 24, 36 og 60 maaneder.
#
# CAPE PUNKT-I-TID (skrevet foer kjoering): Shillers inntjening for maaned t
#   er interpolert mellom kvartaler og publiseres med etterslep, saa den er
#   fullt kjent foerst rundt seks maaneder senere. Hovedtesten bruker derfor
#   en CAPE regnet her: realkurs i maaned t delt paa snittet av realinntjening
#   i de 120 maanedene som slutter i t-6. Shillers egen CAPE-kolonne (den
#   kontekst_indekser.py viser) kjoeres som kontroll og rapporteres, men
#   avgjoer ingenting.
#
# TIDSREGLENE (skillen tid-og-tidssoner):
#   Shillers kurs er maanedssnittet av daglige sluttkurser, kjent ved
#   utgangen av maaneden. Signalet for maaned t handles derfor i maaned t+1,
#   og utfallet regnes fra maaned t+1 til t+1+h. Inneverende maaned
#   (desember 2026, der Shiller bruker kursen 3. desember) kuttes, i norsk
#   tid. Persentilen i maaned t bruker bare historikken til og med t.
#
# EPISODER, ikke maaneder: en episode er foerste maaned signalet er paa
#   etter minst 12 maaneder uten. Grunnraten er ALLE maaneder med skaar i
#   samme periode, maalt likt.
#
# KRITERIENE FOR AA ANBEFALE ET NIVAA, SKREVET FOER KJOERING:
#   K1  HELE HISTORIKKEN, begge halvdeler (delt der antall maaneder med skaar
#       er likt): paa h = 12 OG h = 24 maa episodenes median vaere over
#       grunnratens median, og andelen positive episoder minst 60 prosent, i
#       HVER halvdel. Minst 4 episoder per halvdel.
#   K2  NYERE TID, fra 1993-01 (SPY finnes, indeksen er handlbar): paa h = 12
#       OG h = 24 maa episodenes median vaere over grunnratens median, med
#       minst 3 episoder. Tilsvarer papirkravet i masse-sonden.
#   K3  VALGET: anbefalt nivaa er det LAVESTE T som bestaar K1 og K2, per
#       form. Bestaar ingen, anbefales ingen.
#   Har en regel for faa episoder til at et krav kan proeves, skrives det som
#   "for faa episoder", adskilt fra "proevd og falt". (Laerdom fra masse-
#   sonden, der kravet om fire episoder i foerste halvdel aldri kunne innfris.)
#   h = 1, 3, 6, 9, 36 og 60 rapporteres som beskrivelse, ikke som krav.
#   K4  Sonden endrer INGENTING paa bordet. Bestaatt betyr et forslag, og om
#       S&P 500 skal paa bordet i det hele tatt er Frodes beslutning.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import sys

import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
from kontekst_indekser import hent_shiller  # noqa: E402
from kontekst_miners import _expanding_pct, _detrend  # noqa: E402

OSLO = ZoneInfo("Europe/Oslo")
NAA = pd.Period(dt.datetime.now(OSLO).strftime("%Y-%m"), "M")
TER = [70, 75, 80, 85, 90]
HOLD = [1, 3, 6, 9, 12, 24, 36, 60]
KRAV_H = [12, 24]
PUBL = 1           # signalet for maaned t handles i maaned t+1
ELAG = 6           # maaneder foer inntjeningen er kjent
PAUSE = 12         # maaneder uten signal foer en ny episode
NYERE = pd.Period("1993-01", "M")


def les(innhold):
    d = pd.read_excel(io.BytesIO(innhold), sheet_name="Data", header=None, skiprows=8)
    d = d.iloc[:, [0, 1, 3, 4, 9, 12]]
    d.columns = ["dato", "P", "E", "CPI", "TR", "CAPE"]
    d = d[pd.to_numeric(d["dato"], errors="coerce").notna()].copy()
    d = d.apply(pd.to_numeric, errors="coerce")
    aar = np.floor(d["dato"]).astype(int)
    mnd = np.rint((d["dato"] - aar) * 100).astype(int)
    d.index = pd.PeriodIndex([f"{a}-{m:02d}" for a, m in zip(aar, mnd)], freq="M")
    return d[d.index < NAA]


def egen_cape(d):
    sist = d["CPI"].iloc[-1]
    rp = d["P"] * sist / d["CPI"]
    re_ = d["E"] * sist / d["CPI"]
    snitt = re_.shift(ELAG).rolling(120, min_periods=120).mean()
    return (rp / snitt).dropna()


def skaarer(cape):
    lv = np.log(cape.values)
    A = pd.Series((1 - _expanding_pct(lv)) * 100, index=cape.index)
    Ad = pd.Series(_detrend(lv), index=cape.index)
    return A, Ad


def fram(serie, h):
    return 100 * (serie.shift(-(PUBL + h)) / serie.shift(-PUBL) - 1)


def episoder(paa):
    ut, siste = [], None
    for p, v in paa.items():
        if v and (siste is None or (p - siste).n > PAUSE):
            ut.append(p)
        if v:
            siste = p
    return ut


def maal(paa, utfall, idx, fra=None, til=None):
    u = utfall.reindex(idx)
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
        return "  ingen episoder                           "
    return (f"{x['n']:2} ep, med {x['median']:+6.1f} % (grunn {x['grunn_median']:+5.1f}), "
            f"pos {100*x['pos']:3.0f} %")


def vurder(x, nmin, krav_pos):
    """'ja', 'NEI' eller 'faa' (for faa episoder til aa proeve)."""
    if x is None or x["n"] < nmin:
        return "faa"
    ok = x["median"] > x["grunn_median"] and (not krav_pos or x["pos"] >= 0.60)
    return "ja" if ok else "NEI"


def samlet(vs):
    if all(v == "ja" for v in vs):
        return "ja"
    if any(v == "NEI" for v in vs):
        return "NEI"
    return "for faa episoder"


def kjor_test(navn_cape, cape, tr, vis=True):
    A, Ad = skaarer(cape)
    med = A.notna() & Ad.notna()
    idx = cape.index[med.values]
    midt = idx[len(idx) // 2]
    print(f"   {navn_cape}: {cape.index[0]} til {cape.index[-1]}, skaar fra {idx[0]}, "
          f"halvdelene deles ved {midt}. I dag ({cape.index[-1]}): CAPE {cape.iloc[-1]:.2f}, "
          f"A {A.iloc[-1]:.1f}, Ad {Ad.iloc[-1]:.1f}")
    res = {"fra": str(cape.index[0]), "til": str(cape.index[-1]), "deling": str(midt),
           "cape_naa": round(float(cape.iloc[-1]), 2), "A_naa": round(float(A.iloc[-1]), 1),
           "Ad_naa": round(float(Ad.iloc[-1]), 1), "regler": {}}
    regler = {}
    for T in TER:
        regler[f"A og Ad >= {T}"] = ((A >= T) & (Ad >= T)).reindex(idx)
        regler[f"Ad >= {T}"] = (Ad >= T).reindex(idx)
    for navn, paa in regler.items():
        nep = len(episoder(paa))
        r = {"maaneder": int(paa.sum()), "episoder": nep, "paa_naa": bool(paa.iloc[-1]),
             "utfall": {}}
        if vis:
            print("\n" + "-" * 112)
            print(f"{navn}:   {int(paa.sum())} maaneder paa, {nep} episoder totalt, "
                  f"paa i dag: {'JA' if bool(paa.iloc[-1]) else 'nei'}")
            print("-" * 112)
        for h in HOLD:
            f = fram(tr, h)
            f1 = maal(paa, f, idx, til=midt)
            f2 = maal(paa, f, idx, fra=midt + 1)
            fn = maal(paa, f, idx, fra=NYERE)
            if vis:
                print(f"   h {h:2}  foerste: {kort(f1)}  andre: {kort(f2)}")
                print(f"         fra 1993: {kort(fn)}")
            r["utfall"][h] = {"foerste": f1, "andre": f2, "nyere": fn}
        k1 = samlet([vurder(r["utfall"][h][d], 4, True) for h in KRAV_H for d in ("foerste", "andre")])
        k2 = samlet([vurder(r["utfall"][h]["nyere"], 3, False) for h in KRAV_H])
        r["k1"], r["k2"] = k1, k2
        if vis:
            print(f"   K1 begge halvdeler, 12 og 24 mnd: {k1}    K2 fra 1993, 12 og 24 mnd: {k2}")
        res["regler"][navn] = r
    anbef = {}
    for form in ("A og Ad >= ", "Ad >= "):
        kand = [T for T in TER if res["regler"][f"{form}{T}"]["k1"] == "ja"
                and res["regler"][f"{form}{T}"]["k2"] == "ja"]
        anbef[form.strip()] = kand[0] if kand else None
        print(f"   K3 {form}T:  {'T = ' + str(kand[0]) if kand else 'ingen bestaar'}   "
              f"(K1/K2 per T: " + ", ".join(
                  f"{T}: {res['regler'][f'{form}{T}']['k1']}/{res['regler'][f'{form}{T}']['k2']}"
                  for T in TER) + ")")
    res["anbefalt"] = anbef
    return res


if __name__ == "__main__":
    print("=" * 112)
    print("S&P 500 CAPE: GIR BORDETS A OG Ad ET SIGNAL, OG HVA SKJER ETTER 1 TIL 60 MAANEDER?")
    print("=" * 112)
    innhold, url = hent_shiller()
    d = les(innhold)
    tr = d["TR"].dropna()
    print(f"   kilde {url}, data til {d.index[-1]} (inneverende maaned {NAA} kuttet)")
    print(f"   utfall: real totalavkastning, {tr.index[0]} til {tr.index[-1]}")

    print("\nHOVEDTEST, CAPE PUNKT-I-TID (inntjening forskjoevet 6 maaneder)")
    hoved = kjor_test("egen CAPE", egen_cape(d), tr)

    print("\n" + "=" * 112)
    print("KONTROLL, SHILLERS EGEN CAPE-KOLONNE (avgjoer ingenting)")
    print("=" * 112)
    kontroll = kjor_test("Shiller CAPE", d["CAPE"].dropna(), tr, vis=False)

    print("\n   Bestaatt betyr et forslag. Sonden endrer ingenting paa bordet.")
    ut = os.path.join(ROT, "sonder", "cape_spx.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
                   "hoved": hoved, "kontroll": kontroll}, f, ensure_ascii=False, indent=1,
                  default=str)
    print(f"\nLagret {ut}")
