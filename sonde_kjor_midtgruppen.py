# ---------------------------------------------------------------------------
# sonde_kjor_midtgruppen: er maaned 7 til 24 i en rekke over 80 noe annet enn
# resten, eller er det bare gode aar for alle raavarer?
#
# Frodes bestilling 23.12.2026, rett etter sonde_kjor_vedvarenhet samme dag.
#
# HYPOTESEN ER FOEDT I DISSE DATAENE, OG DET ER SONDENS HOVEDPROBLEM.
# Vedvarenhetssonden fant at midtgruppen (maaned 7 til 24 i en rekke der
# detrendet A er 80 eller mer) ga median +5,4 % over 12 maaneder og +12,3 %
# over 24, mot svakere tall for ferske og gamle rekker. Det ble IKKE
# forhaandsregistrert, og det sto i loggen at det ikke skal brukes foer en
# egen sonde har testet det. Dette er den sonden. Den kan derfor ikke
# BEKREFTE noe. Den kan bare FORKASTE, og det er med vilje.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG SKAL IKKE ENDRES ETTER
#
# DEN NAERLIGGENDE FELLEN, som sonden er bygget for aa fange: midtgruppens
# maaneder kan klumpe seg i perioder der ALLE raavarer steg, for eksempel
# 2002 til 2008. Da maaler man kalenderen og ikke signalet. Forrige sonde
# sammenlignet bare de tre gruppene med hverandre og aldri med noe utenfor.
#
# HOVEDMAAL, derfor: MERAVKASTNING MOT KURVEN. For hver observasjon trekkes
# det likevektede snittet av framoverkastet til ALLE segmenter som starter i
# NOEYAKTIG samme kalendermaaned. Klumper midtgruppen seg i gode aar, gaar
# dette maalet mot null av seg selv.
#
# DATA     serier/priser_mnd.csv, kolonnen real, log, 18 segmenter. Detrendet
#          A med dagens metode fra priser.py, kopiert linje for linje,
#          punkt-i-tid. Samme grunnlag som de to foregaaende sondene.
# GRUPPER  FERSK maaned 1 til 6, MIDT 7 til 24, GAMMEL 25 og senere, som i
#          sonde_kjor_vedvarenhet. Grensene flyttes ikke.
# HORISONT 12 maaneder avgjoer. 24 rapporteres og avgjoer ikke.
#
# KRITERIER, satt foer kjoering. MIDT bestaar bare hvis ALLE FIRE holder:
#   K1  samlet median meravkastning mot kurven, 12 mnd, er minst +3,0
#       prosentpoeng. Lavere krav enn de 5 i forrige sonde, fordi dette er en
#       meravkastning og ikke en forskjell mellom to raa grupper.
#   K2  den er positiv i et FLERTALL av segmentene med minst 12 observasjoner
#       i gruppen.
#   K3  den er positiv i BEGGE halvdelene naar utvalget deles paa
#       mediandatoen. En effekt som bare finnes i en av dem, er ikke en
#       effekt.
#   K4  den er positiv i BEGGE halvdelene naar segmentene deles alfabetisk i
#       to like store grupper. Dette er en svak deling, men den avsloerer en
#       effekt som bare ligger i noen faa segmenter.
#
# UTFALL   Bestaar MIDT alle fire, er dommen IKKE FORKASTET. Ikke bekreftet,
#          ikke et signal, og ingenting som skal brukes. Hypotesen er funnet i
#          de samme dataene, og den eneste ekte proeven er framover i tid.
#          Faller en av de fire, er dommen FORKASTET, og saken er slutt.
#
# HVA SONDEN IKKE GJOER
#   Championen er fryst fra 07.10.2026 og endres ikke. Sonden maaler raavarens
#   realpris, ikke papirene, og sier ingenting om hva en handel ville gitt
#   etter kostnader. Framoverkastene overlapper, saa ingen p-verdi regnes.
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
KRAV_PP = 3.0
MIN_OBS = 12


def expanding_pct_detrend(x, minn=MINN):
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
    ut, n = np.zeros(len(a), dtype=int), 0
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
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{des}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: MIDTGRUPPEN, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Hypotesen er foedt i disse dataene,")
print("saa sonden kan bare FORKASTE, aldri bekrefte. Championen endres ikke.\n")

d = pd.read_csv("serier/priser_mnd.csv")
segs = sorted(d["segment"].unique())

# avkastning framover for ALLE maaneder i alle segmenter, til kurven
avk = {}
alle = []
for seg in segs:
    s = d[d["segment"] == seg].sort_values("t").reset_index(drop=True)
    lr = np.log(s["real"].astype(float).values)
    if len(lr) < MINN + 24:
        continue
    ad = expanding_pct_detrend(lr)
    al = alder(ad)
    for h in (12, 24):
        for i in range(len(lr) - h):
            avk.setdefault((h, s["t"][i]), []).append(100 * (np.exp(lr[i + h] - lr[i]) - 1))
    alle.append((seg, s["t"].tolist(), lr, al))

rader = []
for seg, tt, lr, al in alle:
    for i in range(len(lr)):
        g = gruppe(al[i])
        if g is None:
            continue
        for h in (12, 24):
            if i + h >= len(lr):
                continue
            r = 100 * (np.exp(lr[i + h] - lr[i]) - 1)
            kurv = float(np.mean(avk[(h, tt[i])]))
            rader.append({"segment": seg, "t": tt[i], "gruppe": g, "h": h,
                          "avk": r, "kurv": kurv, "mer": r - kurv})

df = pd.DataFrame(rader)
print(f"Observasjoner: {len(df)}. Segmenter: {df['segment'].nunique()}\n")

print("=" * 94)
print("1. RAA AVKASTNING MOT MERAVKASTNING MOT KURVEN")
print("=" * 94)
for h in (12, 24):
    x = df[df["h"] == h]
    print(f"\n   {h} maaneder fram:")
    print(f"      {'gruppe':<9}{'n':>7}{'raa median':>13}{'kurven':>11}{'MERAVK median':>16}{'andel over kurven':>20}")
    for g in ("FERSK", "MIDT", "GAMMEL"):
        y = x[x["gruppe"] == g]
        if len(y):
            print(f"      {g:<9}{len(y):>7}{kom(med(y['avk'].values)):>12} %"
                  f"{kom(med(y['kurv'].values)):>10} %{kom(med(y['mer'].values)):>15} %"
                  f"{kom(100 * float((y['mer'] > 0).mean()), 0):>19} %")

x12 = df[(df["h"] == 12) & (df["gruppe"] == "MIDT")]
m12 = med(x12["mer"].values)

print("\n" + "=" * 94)
print("2. K2, FORTEGN PER SEGMENT (12 mnd, MIDT, meravkastning mot kurven)")
print("=" * 94)
print(f"   {'segment':<13}{'n':>6}{'meravk median':>16}")
pos = neg = 0
for seg in segs:
    y = x12[x12["segment"] == seg]["mer"].values
    if len(y) >= MIN_OBS:
        m = med(y)
        pos, neg = (pos + 1, neg) if m > 0 else (pos, neg + 1)
        print(f"   {seg:<13}{len(y):>6}{kom(m):>15} %")
print(f"\n   Positiv i {pos} segmenter, negativ i {neg}")

print("\n" + "=" * 94)
print("3. K3, DELT PAA MEDIANDATOEN")
print("=" * 94)
skille = sorted(x12["t"])[len(x12) // 2]
tidlig = x12[x12["t"] <= skille]["mer"].values
sen = x12[x12["t"] > skille]["mer"].values
print(f"   Skille: {skille}")
print(f"   Foer og med: n {len(tidlig):>4}, median {kom(med(tidlig))} %")
print(f"   Etter:       n {len(sen):>4}, median {kom(med(sen))} %")

print("\n" + "=" * 94)
print("4. K4, SEGMENTENE DELT ALFABETISK I TO")
print("=" * 94)
halv = segs[: len(segs) // 2]
a = x12[x12["segment"].isin(halv)]["mer"].values
b = x12[~x12["segment"].isin(halv)]["mer"].values
print(f"   Gruppe A ({', '.join(halv)}): n {len(a)}, median {kom(med(a))} %")
print(f"   Gruppe B (resten): n {len(b)}, median {kom(med(b))} %")

print("\n" + "=" * 94)
print("5. DOM, etter kriteriene som sto foer kjoering")
print("=" * 94)
k1 = (not np.isnan(m12)) and m12 >= KRAV_PP
k2 = pos > neg
k3 = med(tidlig) > 0 and med(sen) > 0
k4 = med(a) > 0 and med(b) > 0
for navn, ok, tekst in (("K1", k1, f"samlet meravkastning minst +{KRAV_PP:.0f} pp: {kom(m12)} pp"),
                        ("K2", k2, f"flertall av segmentene positive: {pos} mot {neg}"),
                        ("K3", k3, f"positiv i begge tidshalvdeler: {kom(med(tidlig))} og {kom(med(sen))}"),
                        ("K4", k4, f"positiv i begge segmenthalvdeler: {kom(med(a))} og {kom(med(b))}")):
    print(f"   {navn}  {'OPPFYLT    ' if ok else 'IKKE OPPFYLT'}  {tekst}")
print()
if k1 and k2 and k3 and k4:
    print("   DOM: IKKE FORKASTET.")
    print("   Det betyr IKKE bekreftet. Hypotesen ble funnet i de samme dataene, og")
    print("   den eneste ekte proeven er framover i tid. Skal den brukes, maa den")
    print("   registreres som en Challenger med egen startdato. Frode avgjoer.")
else:
    print("   DOM: FORKASTET.")
    print("   Midtgruppens fortrinn overlever ikke kontrollen. Saken er slutt, og")
    print("   funnet fra vedvarenhetssonden skal ikke brukes til noe.")
print()
print("   Framoverkastene overlapper, saa observasjonene er ikke uavhengige.")
print("   Ingen p-verdi er regnet, med vilje. Sonden maaler raavaren, ikke papirene.")
