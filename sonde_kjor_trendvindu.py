# ---------------------------------------------------------------------------
# sonde_kjor_trendvindu: er detrendet A mettet, og hjelper et rullende
# trendvindu?
#
# Frodes bestilling 23.12.2026, etter funnet i oljeservice samme dag: Ad har
# ligget over 95 i 114 av 180 maaneder (63 %) og sammenhengende i 2,8 aar.
# Forslaget sto allerede i den uavhengige gjennomgangen 11.11.2026, punkt 11:
# "Detrendet A tilpasser en rett linje paa hele det voksende vinduet. For
# serier med brudd er trenden skjoer, og etter en lang oppgang sier Ad billig
# mot en trend som er dratt opp. Forslag til sonde, ikke endring av Champion."
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG SKAL IKKE ENDRES ETTER
#
# SPOERSMAAL  Gir dagens voksende trendvindu en detrendet A som staar paa
#             eller nær taket i lange perioder, og retter et rullende vindu
#             det?
#
# DATA        serier/priser_mnd.csv, kolonnen real (realpris, deflatert med
#             amerikansk KPI slik bordet gjoer det). 18 segmenter. Tremasse,
#             gullgruver og skipssegmentene har ingen realprisserie der og er
#             utenfor sonden. Log av realprisen, som i priser.py.
#
# METODER     Alle punkt-i-tid: ved hver dato brukes bare det som var kjent
#             da. Ingen fasit bakover.
#   VOKSENDE  dagens metode, expanding_pct_detrend fra priser.py, kopiert
#             linje for linje: trend tilpasset paa HELE historikken fram til
#             i, persentil av residualet mot alle residualer fram til i.
#   RULL20    samme, men baade trendtilpasning og persentil bare paa de siste
#             240 maanedene.
#   RULL10    samme med 120 maaneder, som Ar allerede bruker for raa A.
#   Minstekrav 60 maaneder i alle tre, som minn=60 i priser.py.
#
# MAAL        Terskelen som betyr noe er 80, ikke 95: bunnsone krever at BAADE
#             raa og detrendet A er 80 eller mer. Derfor maales andelen
#             maaneder med Ad >= 80. Andel over 95 rapporteres ved siden av.
#
# KRITERIER, satt foer kjoering:
#   METTET    et segment er mettet under en metode hvis Ad er 80 eller mer i
#             MER ENN 40 % av de maalte maanedene. Begrunnelse: bunnsonen
#             skal vaere sjelden. Prosjektets egen bakovertest fant sju
#             klynger paa femten aar. En komponent som staar paa i mer enn
#             to femdeler av tiden kan ikke bidra til et sjeldent signal; den
#             slipper gjennom alt raa A sender.
#   FRAGIL    et segment er fragilt hvis det er METTET under VOKSENDE og IKKE
#             under RULL20.
#   DOM       Dagens voksende vindu kalles fragilt som metode hvis MINST TRE
#             av de 18 segmentene er fragile, ELLER hvis medianandelen over
#             80 paa tvers av segmentene er over 40 % under VOKSENDE og under
#             40 % under RULL20. Ellers kalles funnet i oljeservice et
#             enkelttilfelle.
#
# HVA SONDEN IKKE KAN GJOERE
#   Championen er fryst fra 07.10.2026 og endres ikke av denne sonden,
#   uansett utfall. Et positivt funn gir hoeyden et forslag om en Challenger
#   med egen startdato, og den beslutningen er Frodes. Sonden maaler ogsaa
#   bare hvor ofte en komponent staar paa, ikke om signalet tjener penger.
#   Et mettet maal kan i prinsippet vaere riktig; det testes ikke her.
#
# TIDSFORUTSETNINGER (skillen tid-i-finans): bare maanedsserier fra repoet,
# ingen kurshenting, ingen tidssoner og ingen vinduer. Dagens dato hentes med
# ZoneInfo("Europe/Oslo").
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN = 60
TERSKEL = 80.0
METTET_ANDEL = 0.40
FRAGILE_KRAV = 3


def expanding_pct_detrend(x, minn=MINN):
    """Kopiert linje for linje fra priser.py, dagens metode."""
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100


def rullende_pct_detrend(x, w, minn=MINN):
    """Som over, men trend og persentil bare paa de siste w maanedene."""
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        lo = max(0, i - w + 1)
        y = v[lo : i + 1]
        if len(y) < minn:
            continue
        t = np.arange(len(y))
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[-1]).sum() / len(r)
    return (1 - out) * 100


def expanding_pct(x, minn=MINN):
    """Raa A, som i priser.py (MIN_HIST der; minn her)."""
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i + 1 >= minn:
            out[i] = (v[: i + 1] <= v[i]).sum() / (i + 1)
    return (1 - out) * 100


def andel(a, terskel):
    m = ~np.isnan(a)
    return float((a[m] >= terskel).mean()) if m.sum() else float("nan")


def lengste_hale(a, terskel):
    """Lengste sammenhengende rekke paa eller over terskelen, fram til slutt."""
    best = n = 0
    for v in a:
        if not np.isnan(v) and v >= terskel:
            n += 1
            best = max(best, n)
        else:
            n = 0
    return best


def hale_naa(a, terskel):
    n = 0
    for v in reversed(a):
        if not np.isnan(v) and v >= terskel:
            n += 1
        else:
            break
    return n


def kom(x, des=0, pst=True):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "n/a"
    s = f"{100 * x:.{des}f}" if pst else f"{x:.{des}f}"
    return s.replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: TRENDVINDUET I DETRENDET A, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Championen endres ikke av denne sonden.\n")

d = pd.read_csv("serier/priser_mnd.csv")
segs = sorted(d["segment"].unique())
print(f"Segmenter i serier/priser_mnd.csv: {len(segs)}")
print(f"Utenfor sonden (ingen realprisserie der): tremasse, gullgruver, skip\n")

rader = []
for seg in segs:
    s = d[d["segment"] == seg].sort_values("t")
    lr = np.log(s["real"].astype(float).values)
    if len(lr) < MINN:
        print(f"   {seg}: bare {len(lr)} maaneder, hoppes over")
        continue
    A = expanding_pct(lr)
    vok = expanding_pct_detrend(lr)
    r20 = rullende_pct_detrend(lr, 240)
    r10 = rullende_pct_detrend(lr, 120)
    rad = {"segment": seg, "n": len(lr), "fra": s["t"].iloc[0], "til": s["t"].iloc[-1],
           "A_naa": A[-1], "vok_naa": vok[-1], "r20_naa": r20[-1], "r10_naa": r10[-1]}
    for navn, a in (("vok", vok), ("r20", r20), ("r10", r10)):
        rad[f"{navn}_a80"] = andel(a, TERSKEL)
        rad[f"{navn}_a95"] = andel(a, 95.0)
        rad[f"{navn}_hale"] = lengste_hale(a, TERSKEL)
        rad[f"{navn}_naa_hale"] = hale_naa(a, TERSKEL)
    # bunnsone: baade raa og detrendet over 80
    for navn, a in (("vok", vok), ("r20", r20), ("r10", r10)):
        m = (~np.isnan(A)) & (~np.isnan(a))
        rad[f"{navn}_sone"] = float(((A >= TERSKEL) & (a >= TERSKEL))[m].mean()) if m.sum() else np.nan
    rad["mettet_vok"] = rad["vok_a80"] > METTET_ANDEL
    rad["mettet_r20"] = rad["r20_a80"] > METTET_ANDEL
    rad["fragil"] = rad["mettet_vok"] and not rad["mettet_r20"]
    rader.append(rad)

df = pd.DataFrame(rader).set_index("segment")

print("=" * 100)
print("1. ANDEL MAANEDER MED DETRENDET A PAA 80 ELLER MER")
print("=" * 100)
print(f"   {'segment':<13}{'n':>5}{'VOKSENDE':>11}{'RULL20':>10}{'RULL10':>10}   {'mettet?':<10}{'fragil?'}")
for seg, r in df.sort_values("vok_a80", ascending=False).iterrows():
    merk = "METTET" if r["mettet_vok"] else ""
    print(f"   {seg:<13}{int(r['n']):>5}{kom(r['vok_a80']):>10} %{kom(r['r20_a80']):>9} %"
          f"{kom(r['r10_a80']):>9} %   {merk:<10}{'JA' if r['fragil'] else ''}")
print(f"\n   median      {'':>5}{kom(df['vok_a80'].median()):>10} %{kom(df['r20_a80'].median()):>9} %"
      f"{kom(df['r10_a80'].median()):>9} %")

print("\n" + "=" * 100)
print("2. LENGSTE SAMMENHENGENDE REKKE OVER 80, I MAANEDER")
print("=" * 100)
print(f"   {'segment':<13}{'VOKSENDE':>10}{'RULL20':>9}{'RULL10':>9}   {'paagaar naa (vok)':>18}")
for seg, r in df.sort_values("vok_hale", ascending=False).iterrows():
    print(f"   {seg:<13}{int(r['vok_hale']):>10}{int(r['r20_hale']):>9}{int(r['r10_hale']):>9}"
          f"{int(r['vok_naa_hale']):>18}")

print("\n" + "=" * 100)
print("3. HVOR OFTE BUNNSONEN VILLE STAATT PAA (raa OG detrendet over 80)")
print("=" * 100)
print(f"   {'segment':<13}{'VOKSENDE':>11}{'RULL20':>10}{'RULL10':>10}")
for seg, r in df.sort_values("vok_sone", ascending=False).iterrows():
    print(f"   {seg:<13}{kom(r['vok_sone']):>10} %{kom(r['r20_sone']):>9} %{kom(r['r10_sone']):>9} %")
print(f"\n   median      {kom(df['vok_sone'].median()):>10} %{kom(df['r20_sone'].median()):>9} %"
      f"{kom(df['r10_sone'].median()):>9} %")

print("\n" + "=" * 100)
print("4. STATUS I DAG, SISTE MAANED I SERIEN")
print("=" * 100)
print(f"   {'segment':<13}{'raa A':>8}{'VOKSENDE':>11}{'RULL20':>9}{'RULL10':>9}   endrer metoden dagens dom?")
for seg, r in df.sort_values("vok_naa", ascending=False).iterrows():
    sone_v = (r["A_naa"] >= TERSKEL) and (r["vok_naa"] >= TERSKEL)
    sone_r = (r["A_naa"] >= TERSKEL) and (not np.isnan(r["r20_naa"])) and (r["r20_naa"] >= TERSKEL)
    endrer = "JA: " + ("sone faller bort" if sone_v and not sone_r else
                       "ny sone" if sone_r and not sone_v else "") if sone_v != sone_r else ""
    print(f"   {seg:<13}{kom(r['A_naa'], 0, False):>8}{kom(r['vok_naa'], 0, False):>11}"
          f"{kom(r['r20_naa'], 0, False):>9}{kom(r['r10_naa'], 0, False):>9}   {endrer}")

print("\n" + "=" * 100)
print("5. DOM, etter kriteriene som sto foer kjoering")
print("=" * 100)
fragile = df[df["fragil"]].index.tolist()
med_vok, med_r20 = df["vok_a80"].median(), df["r20_a80"].median()
k1 = len(fragile) >= FRAGILE_KRAV
k2 = med_vok > METTET_ANDEL and med_r20 <= METTET_ANDEL
print(f"   Fragile segmenter: {len(fragile)} ({', '.join(fragile) if fragile else 'ingen'})")
print(f"   Kriterium 1, minst {FRAGILE_KRAV} fragile: {'OPPFYLT' if k1 else 'ikke oppfylt'}")
print(f"   Medianandel over 80: VOKSENDE {kom(med_vok)} %, RULL20 {kom(med_r20)} %")
print(f"   Kriterium 2, median over 40 % som faller under: {'OPPFYLT' if k2 else 'ikke oppfylt'}")
print()
if k1 or k2:
    print("   DOM: DAGENS VOKSENDE TRENDVINDU ER FRAGILT SOM METODE.")
    print("   Utfallet er et FORSLAG om en Challenger med egen startdato, ikke en")
    print("   endring av Championen. Frode avgjoer.")
else:
    print("   DOM: FUNNET I OLJESERVICE STAAR SOM ET ENKELTTILFELLE.")
    print("   Metoden er ikke vist fragil paa tvers av segmentene. Championen staar,")
    print("   og oljeservice er uansett merket 'observasjon, ikke flagg' i bordet.")
print()
print("   Sonden maaler hvor ofte en komponent staar paa, ikke om signalet tjener")
print("   penger. Et mettet maal kan i prinsippet vaere riktig; det er ikke testet her.")
