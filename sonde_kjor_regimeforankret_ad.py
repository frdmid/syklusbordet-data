# ---------------------------------------------------------------------------
# sonde_kjor_regimeforankret_ad: ville en detrending som nullstilles ved hvert
# taktskifte endret EN BESLUTNING paa bordet?
#
# Frodes bestilling 23.12.2026. Ideen hans: la detrendingen starte paa nytt
# ved hvert brudd og bygge historikk saa lenge takten varer, i stedet for aa
# trekke en rett linje gjennom hele historien.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG SKAL IKKE ENDRES ETTER
#
# SPOERSMAALET ER SNEVERT MED VILJE. Sonden maaler IKKE om regimeforankret
# detrending er BEDRE. Den maaler om den i det hele tatt endrer noe som fører
# til en annen beslutning. Trendvindusonden samme dag viste at bytte av vindu
# flyttet enkelttall voldsomt (oljeservice fra Ad 98 til 30) uten at ETT
# eneste segments dom endret seg. Blir svaret det samme her, er resten av
# diskusjonen akademisk, og ingen Challenger trengs.
#
# DAGENS METODE (fasit aa sammenligne mot): expanding_pct_detrend fra
# priser.py, kopiert linje for linje. Trend tilpasset paa HELE historikken
# fram til i, persentil av residualet mot alle residualer fram til i.
#
# REGIMEFORANKRET METODE, kausal, med EN knott:
#   Ved hver t tilpasses trenden bare paa maanedene siden forrige brudd.
#   BRUDD erklaeres naar dagens residual er stoerre enn K ganger regimets
#   egen residualspredning. Da nullstilles regimet til og med denne maaneden.
#   Alt bruker bare data til og med t. Ingen fasit bakover.
#   KALDSTART: foer et regime har MIN_REGIME maaneder, faller vi tilbake paa
#   dagens metode. Uten dette ville Ad vaert verdiloes rett etter hvert brudd.
#   K proeves med 2,5, 3,0 og 4,0 for aa vise hvor foelsom den er.
#
# PARAMETRE, satt foer kjoering:
#   MIN_REGIME = 36 maaneder foer regimet brukes
#   MINN       = 60 maaneder som i priser.py
#   TERSKEL    = 80 som i Championen
#
# KRITERIER for at endringen er VESENTLIG, satt foer kjoering. Minst ett:
#   V1  bunnsonen (raa A >= 80 OG detrendet A >= 80) er forskjellig i minst
#       5 prosent av de maalte maanedene, samlet over segmentene.
#   V2  minst TO segmenters dom I DAG endrer seg.
# Ellers er endringen KOSMETISK: tallene flytter seg, beslutningene ikke.
#
# HVA SONDEN IKKE KAN
#   Den sier ingenting om hvilken metode som er riktig. En vesentlig endring
#   er ikke en forbedring; det ville krevd en Challenger med egen startdato
#   og framovertesting. Championen er fryst og endres ikke.
#
# TIDSFORUTSETNINGER (skillen tid-i-finans): bare maanedsserier fra repoet,
# ingen kurshenting, ingen tidssoner, ingen vinduer. Dato med ZoneInfo.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN, MIN_REGIME, TERSKEL = 60, 36, 80.0
KNOTTER = (2.5, 3.0, 4.0)
V1_ANDEL, V2_ANTALL = 0.05, 2


def expanding_pct(x, minn=MINN):
    v = np.asarray(x, float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i + 1 >= minn:
            out[i] = (v[: i + 1] <= v[i]).sum() / (i + 1)
    return (1 - out) * 100


def expanding_pct_detrend(x, minn=MINN):
    """Dagens metode, kopiert fra priser.py."""
    v = np.asarray(x, float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100


def regime_detrend(x, k, minn=MINN, min_regime=MIN_REGIME):
    """Kausal: trenden tilpasses bare paa maanedene siden forrige brudd.
    Returnerer (Ad, antall brudd, regimealder ved hver t)."""
    v = np.asarray(x, float)
    out = np.full(len(v), np.nan)
    alder = np.zeros(len(v), dtype=int)
    fall = expanding_pct_detrend(v, minn)      # tilbakefall ved kaldstart
    start, brudd = 0, 0
    for i in range(len(v)):
        n = i - start + 1
        alder[i] = n
        if n >= 12:                            # nok til en trendlinje
            y = v[start : i + 1]
            t = np.arange(n)
            b, a = np.polyfit(t, y, 1)
            r = y - (a + b * t)
            sd = float(np.std(r))
            if sd > 0 and abs(r[-1]) > k * sd:  # BRUDD erklaert naa
                start, brudd = i, brudd + 1
                alder[i] = 1
                out[i] = fall[i]
                continue
            if n >= min_regime:
                out[i] = (1 - (r <= r[-1]).sum() / n) * 100
            else:
                out[i] = fall[i]
        else:
            out[i] = fall[i]
    return out, brudd, alder


naa = dt.datetime.now(OSLO)
print(f"SONDE: REGIMEFORANKRET DETRENDING, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Maaler om metoden endrer en BESLUTNING, ikke om den er bedre.")
print("Kriteriene sto i filen foer kjoering. Championen endres ikke.\n")

d = pd.read_csv("serier/priser_mnd.csv")
segs = sorted(d["segment"].unique())
res = {}
for seg in segs:
    s = d[d["segment"] == seg].sort_values("t").reset_index(drop=True)
    lr = np.log(s["real"].astype(float).values)
    if len(lr) < MINN + 24:
        continue
    A = expanding_pct(lr)
    ad0 = expanding_pct_detrend(lr)
    rad = {"t": s["t"].tolist(), "A": A, "ad0": ad0, "n": len(lr)}
    for k in KNOTTER:
        adk, brudd, alder = regime_detrend(lr, k)
        rad[f"ad{k}"] = adk
        rad[f"brudd{k}"] = brudd
        rad[f"alder{k}"] = alder
    res[seg] = rad

print("=" * 98)
print("1. HVOR OFTE NULLSTILLES REGIMET, OG HVOR LANGE BLIR DE?")
print("=" * 98)
print(f"   {'segment':<13}{'mnd':>6}" + "".join(f"{f'K={k}: brudd / median alder':>30}" for k in KNOTTER))
for seg, r in res.items():
    linje = f"   {seg:<13}{r['n']:>6}"
    for k in KNOTTER:
        al = r[f"alder{k}"]
        linje += f"{f'{r["brudd" + str(k)]} / {int(np.median(al))} mnd':>30}"
    print(linje)

print("\n" + "=" * 98)
print("2. ENDRER BUNNSONEN SEG? (raa A >= 80 OG detrendet A >= 80)")
print("=" * 98)
print(f"   {'segment':<13}{'maalte mnd':>12}" + "".join(f"{f'K={k} ulik':>14}" for k in KNOTTER))
sum_ulik = {k: 0 for k in KNOTTER}
sum_maalt = 0
for seg, r in res.items():
    A = r["A"]
    m0 = (~np.isnan(A)) & (~np.isnan(r["ad0"]))
    sone0 = (A >= TERSKEL) & (r["ad0"] >= TERSKEL)
    linje = f"   {seg:<13}{int(m0.sum()):>12}"
    for k in KNOTTER:
        adk = r[f"ad{k}"]
        m = m0 & (~np.isnan(adk))
        sonek = (A >= TERSKEL) & (adk >= TERSKEL)
        ulik = int((sone0[m] != sonek[m]).sum())
        sum_ulik[k] += ulik
        linje += f"{ulik:>14}"
    sum_maalt += int(m0.sum())
    print(linje)
print(f"\n   {'SUM':<13}{sum_maalt:>12}" + "".join(f"{sum_ulik[k]:>14}" for k in KNOTTER))
print(f"   {'andel':<13}{'':>12}" + "".join(f"{f'{100*sum_ulik[k]/sum_maalt:.2f} %'.replace('.', ','):>14}"
                                            for k in KNOTTER))

print("\n" + "=" * 98)
print("3. ENDRER DOMMEN I DAG SEG? (siste maaned i serien)")
print("=" * 98)
print(f"   {'segment':<13}{'raa A':>8}{'Ad i dag':>10}" + "".join(f"{f'K={k}':>9}" for k in KNOTTER)
      + "   endring i dom?")
endringer = {k: [] for k in KNOTTER}
for seg, r in res.items():
    A, ad0 = r["A"][-1], r["ad0"][-1]
    sone0 = (A >= TERSKEL) and (ad0 >= TERSKEL)
    linje = f"   {seg:<13}{A:>8.0f}{ad0:>10.0f}"
    merk = []
    for k in KNOTTER:
        adk = r[f"ad{k}"][-1]
        linje += f"{adk:>9.0f}"
        sonek = (A >= TERSKEL) and (not np.isnan(adk)) and (adk >= TERSKEL)
        if sonek != sone0:
            endringer[k].append(seg)
            merk.append(f"K={k}")
    print(linje + ("   JA: " + ", ".join(merk) if merk else ""))

print("\n" + "=" * 98)
print("4. DOM, etter kriteriene som sto foer kjoering")
print("=" * 98)
vesentlig = False
for k in KNOTTER:
    a = sum_ulik[k] / sum_maalt
    v1 = a >= V1_ANDEL
    v2 = len(endringer[k]) >= V2_ANTALL
    vesentlig = vesentlig or v1 or v2
    print(f"   K={k}:  V1 bunnsone ulik i {100 * a:.2f} % "
          f"({'OPPFYLT' if v1 else 'under 5 %'}),  "
          f"V2 {len(endringer[k])} segmenter endrer dom i dag "
          f"({'OPPFYLT' if v2 else 'under 2'})".replace(".", ","))
print()
if vesentlig:
    print("   DOM: ENDRINGEN ER VESENTLIG. Regimeforankret detrending ville faktisk")
    print("   endret beslutninger. Det betyr IKKE at den er bedre. Neste steg maatte")
    print("   vaere en Challenger med egen startdato, ikke en endring av Championen.")
else:
    print("   DOM: ENDRINGEN ER KOSMETISK. Tallene flytter seg, beslutningene ikke.")
    print("   Samme utfall som trendvindusonden samme dag. Da trengs ingen Challenger,")
    print("   og ideen kan legges bort uten at noe er tapt.")
