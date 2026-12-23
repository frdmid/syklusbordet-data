# ---------------------------------------------------------------------------
# sonde_kjor_ad_port: tilfoerer Ad noe som PORT, naar den ikke gjoer det som skaar?
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNN. Samme dag, 23.12.2026, viste `sonde_kjor_ad_regimer_fase2.py` at
# ingen detrendingsvariant slaar dagens R0 som KONTINUERLIG SKAAR, og at raa A
# sitt tilsynelatende fortrinn er mekanisk. Men bordet bruker ikke Ad som skaar.
# Det bruker den som PORT: bunnsonen krever raa A over 80 OG detrendet A over 80
# samtidig. En skaar kan vaere svakere alene og likevel bidra i en konjunksjon,
# ved aa luke ut falske treff. Det er et annet spoersmaal, og det er dette.
#
# PORTENE som sammenlignes:
#   PA   raa A >= 80 alene
#   PAD  detrendet A >= 80 alene
#   PK   KONJUNKSJONEN, raa A >= 80 OG detrendet A >= 80  (Championens bunnsone)
# Terskelen 80 er Championens og brukes som den er. Den justeres ikke.
#
# MAALET: MERavkastning 24 maaneder fram, altsaa mot den likevektede kurven av
# alle segmenter som starter samme kalendermaaned. Samme definisjon som
# protokollen, og av samme grunn: midtgruppesonden viste at raatall maaler
# kalenderklynging.
#
# DET STORE PROBLEMET, sagt foerst: portene er SJELDNE og observasjonene
# kraftig overlappende. 24 maaneders avkastning maalt maanedlig gir 24 gangers
# overlapp, og flaggene klumper seg i makroklynger. Derfor rapporteres BAADE
# maaneder OG episoder, der en episode er et sammenhengende strekk med porten
# aapen i ett segment. Episoder er det aerlige antallet.
#
# KRITERIER. Konjunksjonen tilfoerer noe bare hvis ALLE tre holder:
#   P1  PK sin median meravkastning overstiger PA sin med minst 3
#       prosentpoeng
#   P2  det holder i BEGGE halvdeler av segmentsplitten fra protokollen
#   P3  differansen ligger UTENFOR 5 til 95 % av 400 blokk-bootstrap
#
# P3 er ikke valgfri. En konjunksjon plukker mekanisk en delmengde, og aa
# plukke en delmengde av en positiv fordeling med et korrelert kriterium
# hever snittet av seg selv. Uten P3 maaler vi det, og ikke om porten virker.
#
# HVA SONDEN IKKE KAN: den sier ingenting om C-porten, B eller D, og den kan
# ikke endre Championen uansett utfall.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN, HORISONT, TERSKEL = 60, 24, 80.0
SIM, BLOKK, P1_KRAV = 400, 12, 3.0
rng = np.random.default_rng(20261223)

GRUPPER = [
    ["aluminium", "kobber", "sink"], ["bly"], ["brent", "wti"], ["gold"],
    ["henryhub"], ["jernmalm"], ["kakao"], ["kull"], ["laks"], ["nikkel"],
    ["oljeservice"], ["palmeolje"], ["tinn"], ["ttf"], ["uran"],
]
SETT_A = sorted({s for i, g in enumerate(GRUPPER) if i % 2 == 0 for s in g})
SETT_B = sorted({s for i, g in enumerate(GRUPPER) if i % 2 == 1 for s in g})


def pct_raa(y, minn=MINN):
    y = np.asarray(y, float); out = np.full(len(y), np.nan)
    for i in range(minn - 1, len(y)):
        out[i] = 1 - (y[: i + 1] <= y[i]).sum() / (i + 1)
    return out * 100


def pct_detrend(y, minn=MINN):
    y = np.asarray(y, float); n_tot = len(y)
    out = np.full(n_tot, np.nan); t = np.arange(n_tot, dtype=float)
    cy, cty = np.cumsum(y), np.cumsum(t * y)
    for i in range(minn - 1, n_tot):
        n = i + 1.0
        St = n * (n - 1) / 2; Stt = (n - 1) * n * (2 * n - 1) / 6
        nev = n * Stt - St * St
        if nev <= 0:
            continue
        b = (n * cty[i] - St * cy[i]) / nev
        a = (cy[i] - b * St) / n
        r = y[: i + 1] - (a + b * t[: i + 1])
        out[i] = 1 - (r <= r[i]).sum() / n
    return out * 100


def samle(panel, segmenter=None):
    """Returnerer per port: liste av meravkastninger, og antall episoder."""
    lp = panel.values; n = len(panel)
    fram = np.full_like(lp, np.nan)
    if n > HORISONT:
        fram[:-HORISONT] = lp[HORISONT:] - lp[:-HORISONT]
    with np.errstate(invalid="ignore"):
        kurv = np.nanmean(fram, axis=1)
    mer = 100 * (fram - kurv[:, None])

    ut = {p: [] for p in ("PA", "PAD", "PK")}
    epi = {p: 0 for p in ("PA", "PAD", "PK")}
    for j, seg in enumerate(panel.columns):
        if segmenter is not None and seg not in segmenter:
            continue
        y = panel[seg].dropna()
        if len(y) < MINN + HORISONT + 12:
            continue
        idx = panel.index.get_indexer(y.index)
        A = np.full(n, np.nan); Ad = np.full(n, np.nan)
        A[idx] = pct_raa(y.values); Ad[idx] = pct_detrend(y.values)
        m = mer[:, j]
        porter = {"PA": A >= TERSKEL, "PAD": Ad >= TERSKEL,
                  "PK": (A >= TERSKEL) & (Ad >= TERSKEL)}
        for navn, p in porter.items():
            p = p & (~np.isnan(m))
            ut[navn].extend(m[p].tolist())
            epi[navn] += int(((p.astype(int)) - np.concatenate([[0], p[:-1].astype(int)]) == 1).sum())
    return {p: np.array(v) for p, v in ut.items()}, epi


def med(v):
    return float(np.median(v)) if len(v) else np.nan


def kom(x, d=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: AD SOM PORT, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Championen endres ikke.\n")

d = pd.read_csv("serier/priser_mnd.csv")
panel = np.log(d.pivot_table(index="t", columns="segment", values="real").sort_index())
alle, epi = samle(panel)

print("=" * 90)
print("1. PORTENE, hele panelet")
print("=" * 90)
print(f"   {'port':<6}{'maaneder':>10}{'episoder':>10}{'median mer':>13}{'snitt mer':>12}{'andel over 0':>14}")
for p, navn in (("PA", "PA"), ("PAD", "PAD"), ("PK", "PK")):
    v = alle[p]
    print(f"   {navn:<6}{len(v):>10}{epi[p]:>10}{kom(med(v)):>12} %{kom(float(np.mean(v))):>11} %"
          f"{f'{100 * (v > 0).mean():.0f} %':>14}")

print(f"\n   Konjunksjonen beholder {100 * len(alle['PK']) / max(len(alle['PA']), 1):.0f} % av "
      f"PA sine maaneder og {100 * epi['PK'] / max(epi['PA'], 1):.0f} % av episodene"
      .replace(".", ","))

print("\n" + "=" * 90)
print("2. SEGMENTSPLITTEN")
print("=" * 90)
delt = {}
for navn, segs in (("sett A", SETT_A), ("sett B", SETT_B)):
    v, e = samle(panel, segs)
    delt[navn] = (v, e)
    print(f"\n   {navn} ({len(segs)} segmenter):")
    print(f"      {'port':<6}{'maaneder':>10}{'episoder':>10}{'median mer':>13}")
    for p in ("PA", "PAD", "PK"):
        print(f"      {p:<6}{len(v[p]):>10}{e[p]:>10}{kom(med(v[p])):>12} %")

ekte_diff = med(alle["PK"]) - med(alle["PA"])
dA = med(delt["sett A"][0]["PK"]) - med(delt["sett A"][0]["PA"])
dB = med(delt["sett B"][0]["PK"]) - med(delt["sett B"][0]["PA"])

print("\n" + "=" * 90)
print(f"3. KONTROLL P3: {SIM} blokk-bootstrap paa differansen PK minus PA")
print("=" * 90)
avk = panel.diff(); sim = []
for s in range(SIM):
    kol = {}
    for seg in panel.columns:
        y = panel[seg].dropna(); r = avk[seg].dropna().values
        if len(r) < BLOKK * 3:
            continue
        nb = int(np.ceil(len(r) / BLOKK)); st = rng.integers(0, len(r) - BLOKK, nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        ny = np.concatenate([[y.values[0]], y.values[0] + np.cumsum(r0)])
        kol[seg] = pd.Series(ny, index=y.index[: len(ny)])
    v, _ = samle(pd.DataFrame(kol).reindex(panel.index))
    if len(v["PK"]) >= 12 and len(v["PA"]) >= 12:
        sim.append(med(v["PK"]) - med(v["PA"]))
    if (s + 1) % 100 == 0:
        print(f"      {s + 1} av {SIM} ferdig")
sim = np.array([x for x in sim if not np.isnan(x)])
lo, hi = np.percentile(sim, [5, 95])
print(f"\n   Ekte differanse PK minus PA: {kom(ekte_diff)} pp")
print(f"   Bootstrap: median {kom(float(np.median(sim)))} pp, "
      f"5 til 95 % {kom(float(lo))} til {kom(float(hi))}  (n={len(sim)})")

p1 = (not np.isnan(ekte_diff)) and ekte_diff >= P1_KRAV
p2 = (not np.isnan(dA) and dA >= P1_KRAV) and (not np.isnan(dB) and dB >= P1_KRAV)
p3 = (not np.isnan(ekte_diff)) and (ekte_diff < lo or ekte_diff > hi)

print("\n" + "=" * 90)
print("4. DOM, etter kriteriene som sto foer kjoering")
print("=" * 90)
print(f"   P1  minst {P1_KRAV:.0f} pp bedre enn PA: {kom(ekte_diff)} pp   "
      f"{'OPPFYLT' if p1 else 'IKKE OPPFYLT'}")
print(f"   P2  begge halvdeler: A {kom(dA)} pp, B {kom(dB)} pp   "
      f"{'OPPFYLT' if p2 else 'IKKE OPPFYLT'}")
print(f"   P3  utenfor bootstrapen: {'OPPFYLT' if p3 else 'IKKE OPPFYLT'}")
print()
if p1 and p2 and p3:
    print("   DOM: KONJUNKSJONEN TILFOERER NOE. Ad har verdi som port selv om den")
    print("   ikke har det som skaar. Det forklarer hvorfor bordet er bygget slik.")
else:
    print("   DOM: KONJUNKSJONEN TILFOERER IKKE NOK etter kriteriene over.")
    print("   Det er ikke det samme som at bunnsonen er verdiloes: denne sonden")
    print("   maaler bare Ad-leddet, med C, B og D holdt utenfor.")
