# ---------------------------------------------------------------------------
# challenger_indekser_d_v1: kapitulasjon D paa aksjeindekser, 24 maaneders
# holdetid (Frodes bestilling 15.12.2026: «Lag en Challenger for D med 24
# maaneders holdetid»). Registrert foer den ser nye data; endres aldri. En
# endret regel er en ny Challenger.
#
# BAKGRUNN (in-sample, holdt ikke paa bordets vanlige krav): sonde_kjor_
# indekser_d (15.12.2026) testet bordets D paa S&P 500 fra 1927, Nasdaq-100 fra
# 1985 og Oslo fra 1980, med CAPE mot renta som tilleggskrav for S&P. Ingen
# nivaa bestod, fordi D kommer for tidlig for kravet paa 12 maaneder. Paa 24
# maaneder laa signalet over grunnraten nesten overalt. Holdetiden og nivaaet
# er valgt ETTER at utfallene var sett; derfor en Challenger, som bare
# avgjoeres paa data fra startdatoen.
#
# REGEL (tre nye segmenter; Championens segmenter er ikke med):
#   indeks_spx   bottom_zone = D >= 60 OG ECY ikke i den dyreste tredjedelen
#   indeks_ndx   bottom_zone = D >= 60
#   indeks_oslo  bottom_zone = D >= 60
#   D: bordets formel (kapitulasjon_d.ledd og kontekst_miners._d), kopiert
#     hit og frosset: fall fra rullende femaarstopp (maanedsslutt, minst 12
#     maaneder) og andel av siste 52 uker under 200-dagers snitt (u200), hver
#     som persentil mot egen historikk (minst 60 maaneder), snittet, ganget
#     med |fall|/30 (maks 1). Inneværende maaned bruker siste kjente
#     sluttkurs, som kapitulasjon_d.
#   ECY: Shillers Excess CAPE Yield. "Ikke dyrt" = persentilen av siste kjente
#     maaned mot all ECY-historikk til og med den (minst 60 maaneder) er over
#     1/3. Hoey ECY = billig.
#   Nivaa 60: det laveste nivaaet der S&P 500 hadde nok episoder til at
#     kravene kunne proeves (10 episoder 1933 til 2026), og der "D >= 60 og
#     ikke dyrt" var positiv paa 24 maaneder i alle episodene i begge
#     halvdeler. Samme nivaa for alle tre, saa ingenting er tilpasset per
#     indeks.
#   watch: NULL (bare bottom_zone brukes).
#   Data: serier/indekser_d.json fra kontekst_indekser_d.py, lest med les().
#     Er en indeks eller ECY eldre enn 8 dager, eller kan D ikke regnes,
#     settes bottom_zone til NULL og feltet listes i missing_fields.
#   Papirer (utfallet): SPY, QQQ (utbyttejustert, USD) og OSEBX.OL (GI, NOK).
#     Kursen lagres i snapshotet hver uke, med USD/NOK i usd_per_unit, saa
#     24-maanedersutfallet kan regnes av Challengerens egne snapshots.
#     shadow_utfall finner dem ikke i logg/kurser_uke.csv og skriver
#     mangler_kurs; det er ventet og staar i spesifikasjonen.
#   Referansene OSEBX.OL og IWDA.L kopieres fra Championens snapshot.
#   Ny episode: Championens regel (minst 12 maaneder uten signal), som i
#     sonden.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import warnings

import numpy as np
import pandas as pd

CID = "challenger_indekser_d_v1"
MIN_HIST, TOPPVINDU, FULLT_FALL = 60, 60, 30
NIVAA = 60
MAKS_ALDER = 8
SEGMENTER = {
    "indeks_spx": ("spx", "SPY", "S&P 500 (SPY)", "NYSE Arca", "USD", True),
    "indeks_ndx": ("ndx", "QQQ", "Nasdaq-100 (QQQ)", "Nasdaq", "USD", False),
    "indeks_oslo": ("oslo", "OSEBX.OL", "Oslo Børs hovedindeks (OSEBX)", "Oslo Børs", "NOK", False),
}


def _exp_pct(v, minn=MIN_HIST):
    v = np.asarray(v, float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i + 1 >= minn and not np.isnan(v[i]):
            h = v[: i + 1]
            h = h[~np.isnan(h)]
            if len(h) >= minn:
                out[i] = (1 - (h <= v[i]).sum() / len(h)) * 100
    return out


def d_serie(mnd):
    """mnd: liste med {t, lukk, u200}. Gir pandas-serie med D per maaned."""
    idx = pd.PeriodIndex([r["t"] for r in mnd], freq="M")
    m = pd.Series([float(r["lukk"]) for r in mnd], index=idx)
    a = pd.Series([np.nan if r["u200"] is None else float(r["u200"]) for r in mnd], index=idx)
    topp = m.rolling(TOPPVINDU, min_periods=12).max()
    fall = (m / topp - 1) * 100
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", category=RuntimeWarning)
        d = np.nanmean(np.vstack([_exp_pct(fall.values), _exp_pct(-a.values)]), axis=0)
    d = d * np.clip(np.abs(fall.values) / FULLT_FALL, 0, 1)
    return pd.Series(d, index=idx), fall


def ecy_ikke_dyrt(ecy):
    v = np.array([float(r["ecy"]) for r in ecy])
    if len(v) < MIN_HIST:
        return None, None
    pct = (v <= v[-1]).sum() / len(v)
    return bool(pct > 1 / 3), ecy[-1]["t"]


def _alder(dato, idag):
    try:
        return (idag - dt.date.fromisoformat(dato)).days
    except Exception:
        return 10 ** 6


def snapshot(champion_rader, kontekst):
    idag = kontekst["snapshot_date"]
    try:
        data = json.loads(kontekst["les"]("serier/indekser_d.json") or "null")
    except Exception:
        data = None
    ut = []
    for c in champion_rader:
        if c.get("level") == "benchmark":
            ut.append({k: (v if v != "" else None) for k, v in c.items()
                       if k not in ("snapshot_id", "model_version", "run_id", "created_at", "code_changed")})
    felles = {"snapshot_date": idag.isoformat(), "iso_week": kontekst["uke"]}
    for sid, (nokkel, tk, navn, bors, val, med_ecy) in SEGMENTER.items():
        mangler, D, fall, mnd, dyrt_ok, ecy_mnd = [], None, None, None, None, None
        ind = ((data or {}).get("indekser") or {}).get(nokkel)
        if not ind or _alder(ind.get("hentet"), idag) > MAKS_ALDER:
            mangler.append(f"D ({nokkel} mangler eller er eldre enn {MAKS_ALDER} dager)")
        else:
            try:
                ds, fs = d_serie(ind["mnd"])
                if np.isnan(ds.iloc[-1]):
                    mangler.append("D (kan ikke regnes)")
                else:
                    D, fall, mnd = float(ds.iloc[-1]), float(fs.iloc[-1]), str(ds.index[-1])
            except Exception as e:
                mangler.append(f"D ({type(e).__name__})")
        if med_ecy:
            e = (data or {}).get("ecy")
            if not e or _alder(e.get("hentet"), idag) > MAKS_ALDER:
                mangler.append(f"ECY (mangler eller er eldre enn {MAKS_ALDER} dager)")
            else:
                dyrt_ok, ecy_mnd = ecy_ikke_dyrt(e["mnd"])
                if dyrt_ok is None:
                    mangler.append("ECY (for kort historikk)")
        if mangler:
            bz = None
        else:
            bz = D >= NIVAA and (dyrt_ok if med_ecy else True)
        regel = f"D >= {NIVAA}" + (" og ECY ikke i dyreste tredjedel" if med_ecy else "")
        sv = (f"bottom_zone = {regel}; D {'mangler' if D is None else f'{D:.1f}'} ({mnd})"
              + (f", ECY {'mangler' if dyrt_ok is None else ('ikke dyrt' if dyrt_ok else 'dyrt')} ({ecy_mnd})"
                 if med_ecy else ""))
        ut.append({**felles, "segment": sid, "level": "segment", "D": None if D is None else round(D, 1),
                   "watch": None, "bottom_zone": bz, "strong_candidate": None, "d95": None,
                   "months_in_zone": None, "observation_only": False, "drawdown_pct":
                   None if fall is None else round(fall, 1), "observation_date": mnd,
                   "missing_fields": ";".join(mangler) or None, "data_stale": bool(mangler),
                   "source_version": sv})
        p = ((data or {}).get("papirer") or {}).get(tk)
        nok = ((data or {}).get("papirer") or {}).get("NOK=X")
        usd_per = None
        if val == "USD":
            usd_per = 1.0
        elif nok and nok.get("kurs"):
            usd_per = round(1.0 / float(nok["kurs"]), 8)
        ut.append({**felles, "segment": sid, "instrument": tk, "level": "instrument", "company_name": navn,
                   "exchange": bors, "currency": val, "instrument_type": "indeksfond" if val == "USD" else "indeks",
                   "instrument_price": p.get("kurs") if p else None, "price_date": p.get("kursdato") if p else None,
                   "usd_per_unit": usd_per, "D_instrument": None if D is None else round(D, 1),
                   "tradeable": True, "on_dashboard": False, "instrument_eligible": True,
                   "missing_fields": None if p else "instrument_price", "data_stale": not bool(p)})
    return ut
