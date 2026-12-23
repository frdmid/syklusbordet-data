# ---------------------------------------------------------------------------
# sonde_kjor_vedvarenhet: betyr det noe HVOR LENGE detrendet A har staatt over
# terskelen?
#
# Frodes bestilling 23.12.2026. Bakgrunn: sonde_kjor_trendvindu samme dag
# felte dom etter andel maaneder, og dommen var at metoden staar. Men
# oljeservice skilte seg ut paa noe kriteriene IKKE maalte: en PAAGAAENDE
# rekke paa 135 maaneder over 80, mens alle de sytten andre segmentene staar
# paa null. Det ble sagt i rapporten at kriteriene bommet, og at en senere
# sonde kan forhaandsregistrere paa vedvarenhet. Dette er den sonden.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG SKAL IKKE ENDRES ETTER
#
# SPOERSMAAL  Er en fersk kryssing over 80 i detrendet A noe annet enn en som
#             har staatt lenge? Hvis en gammel rekke varsler like godt som en
#             fersk, er vedvarenhet uinteressant. Hvis den varsler daarligere,
#             er en lang rekke et tegn paa at maalet har sluttet aa skille.
#
# DATA        serier/priser_mnd.csv, kolonnen real, log, 18 segmenter. Samme
#             grunnlag som sonde_kjor_trendvindu. Detrendet A regnes med
#             dagens metode, expanding_pct_detrend fra priser.py, kopiert
#             linje for linje, punkt-i-tid uten fasit bakover.
#
# MAALT       Hver maaned der Ad >= 80 merkes med alderen paa rekken den
#             tilhoerer:
#               FERSK   maaned 1 til 6 i rekken
#               MIDT    maaned 7 til 24
#               GAMMEL  maaned 25 og senere
#             For hver slik maaned regnes raavarens egen realprisavkastning
#             12 og 24 maaneder fram. Maaneder uten full horisont utelates.
#
# KRITERIER, satt foer kjoering:
#   INFORMATIV  Vedvarenhet er informativ hvis BEGGE holder over 12 maaneder:
#               (1) samlet median for FERSK er minst 5 prosentpoeng hoeyere
#                   enn for GAMMEL, og
#               (2) fortegnet gaar samme vei i et FLERTALL av segmentene som
#                   har minst 12 maaneder i begge gruppene.
#   UINTERESSANT ellers. Da er en lang rekke verken bedre eller verre enn en
#               fersk, og oljeservice er bare et segment der maalet staar paa
#               lenge uten at det betyr noe.
#   24 maaneder rapporteres ved siden av og avgjoer ikke.
#
# INGEN p-VERDI, med vilje. Framoverkastene overlapper kraftig (12 og 24
# maaneders vinduer fra naboliggende maaneder), saa en vanlig signifikanstest
# ville talt de samme kronene mange ganger og gitt et tall som ser sterkt ut
# og ikke betyr noe. Derfor avgjoeres det paa samlet median OG fortegn per
# segment, og antall UAVHENGIGE REKKER rapporteres ved siden av antall
# maaneder, saa leseren ser hvor tynt grunnlaget er.
#
# HVA SONDEN IKKE MAALER
#   Bare detrendet A alene, ikke Championens bunnsone, som ogsaa krever raa A
#   over 80. For oljeservice har bunnsonen aldri staatt paa, maalt 23.12.2026.
#   Sonden maaler raavarens pris, ikke papirene, og sier ingenting om hva en
#   handel ville gitt. Championen er fryst og endres ikke av denne sonden.
#
# TIDSFORUTSETNINGER (skillen tid-i-finans): bare maanedsserier fra repoet,
# ingen kurshenting, ingen tidssoner, ingen vinduer. Dagens dato med
# ZoneInfo("Europe/Oslo").
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN = 60
TERSKEL = 80.0
FERSK_TIL, MIDT_TIL = 6, 24
KRAV_PP = 5.0
MIN_PER_GRUPPE = 12


def expanding_pct_detrend(x, minn=MINN):
    """Kopiert linje for linje fra priser.py."""
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100


def alder(a, terskel=TERSKEL):
    """Alder i maaneder innen rekken, 0 der Ad er under terskelen eller NaN."""
    ut = np.zeros(len(a), dtype=int)
    n = 0
    for i, v in enumerate(a):
        n = n + 1 if (not np.isnan(v) and v >= terskel) else 0
        ut[i] = n
    return ut


def gruppe(n):
    if n == 0:
        return None
    return "FERSK" if n <= FERSK_TIL else ("MIDT" if n <= MIDT_TIL else "GAMMEL")


def med(xs):
    return float(np.median(xs)) if len(xs) else float("nan")


def kom(x, des=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{des}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: VEDVARENHET I DETRENDET A, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Championen endres ikke av denne sonden.\n")

d = pd.read_csv("serier/priser_mnd.csv")
rader, per_seg = [], {}
for seg in sorted(d["segment"].unique()):
    s = d[d["segment"] == seg].sort_values("t").reset_index(drop=True)
    lr = np.log(s["real"].astype(float).values)
    if len(lr) < MINN + 24:
        continue
    ad = expanding_pct_detrend(lr)
    al = alder(ad)
    # antall uavhengige rekker
    rekker = sum(1 for i in range(len(al)) if al[i] == 1)
    per_seg[seg] = {"rekker": rekker, "n": len(lr),
                    "paagaar": int(al[-1]), "lengste": int(al.max())}
    for i in range(len(lr)):
        g = gruppe(al[i])
        if g is None:
            continue
        for h in (12, 24):
            if i + h < len(lr):
                rader.append({"segment": seg, "t": s["t"][i], "gruppe": g, "alder": al[i],
                              "h": h, "avk": 100 * (np.exp(lr[i + h] - lr[i]) - 1)})

df = pd.DataFrame(rader)
print(f"Segmenter maalt: {len(per_seg)}. Observasjoner: {len(df)} (maaneder x horisont)\n")

print("=" * 92)
print("1. REKKER OVER 80: HVOR VANLIG ER EN LANG, PAAGAAENDE REKKE?")
print("=" * 92)
print(f"   {'segment':<13}{'maaneder':>10}{'antall rekker':>15}{'lengste rekke':>15}{'paagaar naa':>13}")
for seg, v in sorted(per_seg.items(), key=lambda x: -x[1]["paagaar"]):
    merk = "   <- eneste paagaaende" if v["paagaar"] > 0 else ""
    print(f"   {seg:<13}{v['n']:>10}{v['rekker']:>15}{v['lengste']:>15}{v['paagaar']:>13}{merk}")

print("\n" + "=" * 92)
print("2. AVKASTNING FRAMOVER ETTER ALDEREN PAA REKKEN, SAMLET")
print("=" * 92)
for h in (12, 24):
    x = df[df["h"] == h]
    print(f"\n   {h} maaneder fram:")
    print(f"      {'gruppe':<9}{'n mnd':>8}{'median':>10}{'snitt':>10}{'andel opp':>12}")
    for g in ("FERSK", "MIDT", "GAMMEL"):
        y = x[x["gruppe"] == g]["avk"].values
        if len(y):
            print(f"      {g:<9}{len(y):>8}{kom(med(y)):>9} %{kom(float(np.mean(y))):>9} %"
                  f"{kom(100 * float((y > 0).mean()), 0):>11} %")
    f = x[x["gruppe"] == "FERSK"]["avk"].values
    gm = x[x["gruppe"] == "GAMMEL"]["avk"].values
    if len(f) and len(gm):
        print(f"      FERSK minus GAMMEL, median: {kom(med(f) - med(gm))} prosentpoeng")

print("\n" + "=" * 92)
print("3. FORTEGN PER SEGMENT, 12 MAANEDER (bare segmenter med nok i begge grupper)")
print("=" * 92)
x12 = df[df["h"] == 12]
print(f"   {'segment':<13}{'n FERSK':>9}{'n GAMMEL':>10}{'med FERSK':>12}{'med GAMMEL':>12}{"diff":>9}")
tell_for, tell_mot, brukt = 0, 0, []
for seg in sorted(per_seg):
    f = x12[(x12["segment"] == seg) & (x12["gruppe"] == "FERSK")]["avk"].values
    g = x12[(x12["segment"] == seg) & (x12["gruppe"] == "GAMMEL")]["avk"].values
    if len(f) >= MIN_PER_GRUPPE and len(g) >= MIN_PER_GRUPPE:
        diff = med(f) - med(g)
        brukt.append(seg)
        if diff > 0:
            tell_for += 1
        else:
            tell_mot += 1
        print(f"   {seg:<13}{len(f):>9}{len(g):>10}{kom(med(f)):>11} %{kom(med(g)):>11} %{kom(diff):>8}")
print(f"\n   Segmenter med nok i begge grupper: {len(brukt)}")
print(f"   FERSK bedre enn GAMMEL i {tell_for}, daarligere i {tell_mot}")

print("\n" + "=" * 92)
print("4. DOM, etter kriteriene som sto foer kjoering")
print("=" * 92)
f12 = x12[x12["gruppe"] == "FERSK"]["avk"].values
g12 = x12[x12["gruppe"] == "GAMMEL"]["avk"].values
diff = med(f12) - med(g12) if len(f12) and len(g12) else float("nan")
k1 = (not np.isnan(diff)) and diff >= KRAV_PP
k2 = len(brukt) > 0 and tell_for > tell_mot
print(f"   Kriterium 1, FERSK minst {KRAV_PP:.0f} pp bedre enn GAMMEL samlet: "
      f"{kom(diff)} pp, {'OPPFYLT' if k1 else 'ikke oppfylt'}")
print(f"   Kriterium 2, flertall av segmentene samme vei: {tell_for} mot {tell_mot}, "
      f"{'OPPFYLT' if k2 else 'ikke oppfylt'}")
print()
if k1 and k2:
    print("   DOM: VEDVARENHET ER INFORMATIV. En lang rekke over 80 varsler")
    print("   daarligere enn en fersk kryssing. Det stoetter aa behandle en gammel")
    print("   rekke som et tegn paa at maalet har sluttet aa skille for det")
    print("   segmentet. Utfallet er et FORSLAG, ikke en endring av Championen.")
else:
    print("   DOM: VEDVARENHET ER IKKE VIST INFORMATIV.")
    print("   En lang rekke varsler ikke daarligere enn en fersk kryssing, maalt")
    print("   paa raavarens egen pris. Oljeservice er da bare et segment der")
    print("   maalet staar paa lenge, uten at lengden i seg selv betyr noe.")
print()
print("   Framoverkastene overlapper, saa gruppene er ikke uavhengige observasjoner.")
print("   Antall rekker i punkt 1 viser hvor tynt grunnlaget er. Ingen p-verdi er")
print("   regnet, med vilje. Sonden maaler raavaren, ikke papirene.")
