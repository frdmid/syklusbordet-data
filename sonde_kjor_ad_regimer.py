# ---------------------------------------------------------------------------
# sonde_kjor_ad_regimer: TEST NULL fra notater/protokoll_ad_regimer.md
#
# Protokollen ble registrert 23.12.2026 FOER denne kjoeringen. Kriteriene under
# er kopiert derfra og endres ikke. Championens 16 fryste filer roeres ikke.
#
# SPOERSMAALET: predikerer Ad noe som helst som KONTINUERLIG SKAAR? Bordets
# bevisgrunnlag er flaggbasert med sju makroklynger paa 40 aar, men som skaar
# har Ad rundt 8 700 segmentmaaneder. Faller test null, stopper undersoekelsen
# der, og det er i seg selv et resultat.
#
# PRIMAERMAALET (protokollen §4): rangkorrelasjon (Spearman) mellom R0-skaaren
# ved maaned t og MERavkastningen 24 maaneder fram. Meravkastning betyr
# differansen mot den likevektede kurven av alle segmenter som starter i SAMME
# KALENDERMAANED. Det er definisjonen, ikke et tillegg: midtgruppesonden samme
# dag ga +5,4 % raatt og kurven i de samme maanedene ga +7,5, saa hele
# fortrinnet var kalenderklynging.
#
# AGGREGERING, i denne rekkefoelgen: per segment, saa snitt innen gruppe, saa
# snitt paa tvers av grupper. Treff telles per gruppe, aldri per segment.
#
# KRITERIENE (protokollen §2). Test null bestaar bare hvis ALLE tre holder:
#   T0a  snitt rangkorrelasjon paa gruppenivaa minst +0,10, forventet fortegn
#        (hoey Ad = billig = hoeyere meravkastning framover)
#   T0b  det holder i BEGGE halvdeler av segmentsplitten
#   T0c  det ligger utenfor 5 til 95 % av kontroll C1
#
# C1: 400 blokk-bootstrap, blokker paa 12 maaneder, trukket per segment fra
# segmentets egen avkastningsserie. Bevarer fete haler og volatilitetsklynging,
# oedelegger rekkefoelgen. Hele regelen og hele maalet regnes paa nytt.
#
# TIDSFORUTSETNINGER: bare maanedsserier fra repoet, ingen kurshenting. Dato
# med ZoneInfo.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN, HORISONT, SIM, BLOKK = 60, 24, 400, 12
T0A_KRAV = 0.10
rng = np.random.default_rng(20261223)

# Protokollen §5, skrevet ut der og kopiert hit uendret.
GRUPPER = [
    ["aluminium", "kobber", "sink"], ["bly"], ["brent", "wti"], ["gold"],
    ["henryhub"], ["jernmalm"], ["kakao"], ["kull"], ["laks"], ["nikkel"],
    ["oljeservice"], ["palmeolje"], ["tinn"], ["ttf"], ["uran"],
]
SETT_A = [g for i, g in enumerate(GRUPPER) if i % 2 == 0]
SETT_B = [g for i, g in enumerate(GRUPPER) if i % 2 == 1]


def expanding_pct_detrend_rask(y, minn=MINN):
    """R0, matematisk identisk med priser.py, men med lukket OLS-form i stedet
    for polyfit i loekka. Likheten verifiseres i §0 under."""
    y = np.asarray(y, float)
    n_tot = len(y)
    out = np.full(n_tot, np.nan)
    t = np.arange(n_tot, dtype=float)
    cy, cty = np.cumsum(y), np.cumsum(t * y)
    for i in range(minn - 1, n_tot):
        n = i + 1.0
        St = n * (n - 1) / 2
        Stt = (n - 1) * n * (2 * n - 1) / 6
        nenner = n * Stt - St * St
        if nenner <= 0:
            continue
        b = (n * cty[i] - St * cy[i]) / nenner
        a = (cy[i] - b * St) / n
        r = y[: i + 1] - (a + b * t[: i + 1])
        out[i] = 1 - (r <= r[i]).sum() / n
    return out * 100


def spearman(x, y):
    m = (~np.isnan(x)) & (~np.isnan(y))
    if m.sum() < 30:
        return np.nan
    a = pd.Series(x[m]).rank().values
    b = pd.Series(y[m]).rank().values
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def maal_panel(priser):
    """priser: DataFrame maaned x segment med LOG realpris.
    Returnerer rangkorrelasjon per segment mot MERavkastning 24 mnd fram."""
    segs = list(priser.columns)
    lp = priser.values
    n = len(priser)

    # avkastning 24 mnd fram per segment
    fram = np.full_like(lp, np.nan)
    if n > HORISONT:
        fram[:-HORISONT] = lp[HORISONT:] - lp[:-HORISONT]

    # kurven: likevektet snitt over segmenter med data, per kalendermaaned
    with np.errstate(invalid="ignore"):
        kurv = np.nanmean(fram, axis=1)
    mer = fram - kurv[:, None]          # MERavkastning

    ut = {}
    for j, seg in enumerate(segs):
        y = lp[:, j]
        gyldig = ~np.isnan(y)
        if gyldig.sum() < MINN + HORISONT + 30:
            ut[seg] = np.nan
            continue
        # R0 regnes paa segmentets egen sammenhengende serie
        idx = np.flatnonzero(gyldig)
        skaar = np.full(n, np.nan)
        skaar[idx] = expanding_pct_detrend_rask(y[idx])
        ut[seg] = spearman(skaar, mer[:, j])
    return ut


def aggreger(per_seg, grupper):
    """Snitt innen gruppe, saa snitt paa tvers av grupper."""
    gruppesnitt = []
    for g in grupper:
        v = [per_seg[s] for s in g if s in per_seg and not np.isnan(per_seg[s])]
        if v:
            gruppesnitt.append(float(np.mean(v)))
    return (float(np.mean(gruppesnitt)) if gruppesnitt else np.nan), len(gruppesnitt)


def k(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"TEST NULL, protokoll_ad_regimer.md §2, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Predikerer Ad noe som helst som kontinuerlig skaar?")
print("Kriteriene sto i protokollen foer denne kjoeringen.\n")

d = pd.read_csv("serier/priser_mnd.csv")
panel = np.log(d.pivot_table(index="t", columns="segment", values="real").sort_index())
print(f"Panel: {panel.shape[0]} maaneder x {panel.shape[1]} segmenter, "
      f"{int(panel.notna().sum().sum())} segmentmaaneder")

# --- §0 Verifiser at den raske R0 er identisk med priser.py ---------------
print("\n" + "=" * 92)
print("0. KONTROLL AV IMPLEMENTASJONEN: er rask R0 identisk med priser.py?")
print("=" * 92)


def expanding_pct_detrend_original(x, minn=MINN):
    v = np.asarray(x, float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100


for seg in ("uran", "kobber", "laks"):
    y = panel[seg].dropna().values
    a_, b_ = expanding_pct_detrend_rask(y), expanding_pct_detrend_original(y)
    m = ~np.isnan(a_) & ~np.isnan(b_)
    print(f"   {seg:<12} {int(m.sum()):>4} maaneder, stoerste avvik "
          f"{np.abs(a_[m] - b_[m]).max():.2e}")

# --- Ekte maaling ---------------------------------------------------------
per_seg = maal_panel(panel)
print("\n" + "=" * 92)
print("1. RANGKORRELASJON PER SEGMENT: R0-skaar mot MERavkastning 24 mnd fram")
print("=" * 92)
print(f"   {'segment':<14}{'rho':>9}    {'segment':<14}{'rho':>9}")
navn = sorted(per_seg)
for i in range(0, len(navn), 2):
    rad = f"   {navn[i]:<14}{k(per_seg[navn[i]]):>9}"
    if i + 1 < len(navn):
        rad += f"    {navn[i+1]:<14}{k(per_seg[navn[i+1]]):>9}"
    print(rad)

alle, n_alle = aggreger(per_seg, GRUPPER)
a_val, n_a = aggreger(per_seg, SETT_A)
b_val, n_b = aggreger(per_seg, SETT_B)
print("\n" + "=" * 92)
print("2. AGGREGERT PAA GRUPPENIVAA")
print("=" * 92)
print(f"   Alle grupper ({n_alle}):  {k(alle)}")
print(f"   Sett A ({n_a} grupper):     {k(a_val)}")
print(f"   Sett B ({n_b} grupper):     {k(b_val)}")

# --- C1 -------------------------------------------------------------------
print("\n" + "=" * 92)
print(f"3. KONTROLL C1: {SIM} blokk-bootstrap, blokker paa {BLOKK} maaneder")
print("=" * 92)
print("   Hele regelen og hele maalet regnes paa nytt paa hver replikat.")
avk = panel.diff()
sim = []
for s in range(SIM):
    kol = {}
    for seg in panel.columns:
        y = panel[seg].dropna()
        r = avk[seg].dropna().values
        if len(r) < BLOKK * 3:
            continue
        nb = int(np.ceil(len(r) / BLOKK))
        st = rng.integers(0, len(r) - BLOKK, nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        ny = np.concatenate([[y.values[0]], y.values[0] + np.cumsum(r0)])
        kol[seg] = pd.Series(ny, index=y.index[: len(ny)])
    rep = pd.DataFrame(kol).reindex(panel.index)
    v, _ = aggreger(maal_panel(rep), GRUPPER)
    if not np.isnan(v):
        sim.append(v)
    if (s + 1) % 100 == 0:
        print(f"      {s + 1} av {SIM} ferdig")
sim = np.array(sim)
lo, hi = np.percentile(sim, [5, 95])
print(f"\n   Bootstrap: median {k(float(np.median(sim)))}, "
      f"5 til 95 % {k(float(lo))} til {k(float(hi))}  (n={len(sim)})")

# --- Dom ------------------------------------------------------------------
t0a = (not np.isnan(alle)) and alle >= T0A_KRAV
t0b = (not np.isnan(a_val) and a_val >= T0A_KRAV) and (not np.isnan(b_val) and b_val >= T0A_KRAV)
t0c = (not np.isnan(alle)) and (alle < lo or alle > hi)
print("\n" + "=" * 92)
print("4. DOM, etter kriteriene som sto i protokollen foer kjoering")
print("=" * 92)
print(f"   T0a  snitt minst {k(T0A_KRAV)} paa gruppenivaa: {k(alle)}   "
      f"{'OPPFYLT' if t0a else 'IKKE OPPFYLT'}")
print(f"   T0b  holder i begge halvdeler: A {k(a_val)}, B {k(b_val)}   "
      f"{'OPPFYLT' if t0b else 'IKKE OPPFYLT'}")
print(f"   T0c  utenfor bootstrapen: {'OPPFYLT' if t0c else 'IKKE OPPFYLT'}")
print()
if t0a and t0b and t0c:
    print("   TEST NULL BESTAATT. Ad har prediktiv kraft som kontinuerlig skaar.")
    print("   Undersoekelsen gaar videre til regelfamilien i protokollen §3.")
else:
    print("   TEST NULL FALT. Etter protokollen §2 stopper undersoekelsen her:")
    print("   aa sammenligne detrendingsvarianter ville vaere aa sammenligne")
    print("   nyanser av ingenting. Det er i seg selv et resultat.")
