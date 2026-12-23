# ---------------------------------------------------------------------------
# sonde_kjor_rytme_raavarer: hver raavares egen rytme, og hva den sier om
# holdetiden.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# Frodes spoersmaal 23.12.2026: kan vi finne egne varighetsindikatorer for hver
# raavare, basert paa musikkanalogien?
#
# HVORFOR DENNE SONDEN IKKE GJOER DET DIREKTE. Aa tilpasse en egen
# varighetsregel per raavare er 18 modeller paa 20 til 60 effektive
# observasjoner hver, med 6 botter og et terskelvalg i hver. Det ER oppskriften
# paa aa finne stoey. Varighetsfunnet paa S&P hvilte paa TRE uavhengige
# episoder og falt i aatte av ni markeder samme dag. Aa dele det paa 18 gjoer
# ikke grunnlaget sterkere.
#
# DET SONDEN GJOER I STEDET, og som er aerlig med samme data:
#   DEL 1  BESKRIVER hver raavares rytme. Puls (tid mellom vendepunkter),
#          dynamikk (bevegelsens stoerrelse), synkopering (hvor ujevn pulsen
#          er) og lengste pause. Dette er beskrivelse, ikke prediksjon, og
#          paastaar ingenting om framtiden.
#   DEL 2  stiller spoersmaalet beskrivelsen faktisk kan svare paa: bordets
#          holdetid er 24 maaneder for ALLE segmenter. Passer den til
#          segmentenes egne rytmer, eller er den for kort for noen og for lang
#          for andre?
#   DEL 3  tester EN hypotese, ikke atten: har raavarer som KLASSE motsatt
#          varighetsfortegn av aksjer? Hintet er olje +41,1 % og kobber
#          +13,7 % i NED 4-12 mot S&P sine -11,6 % (sonde_kjor_varighet_marked
#          samme dag). Mekanismen ville vaere bordets egen premiss: et langt
#          prisfall oedelegger tilbud.
#
# KRITERIUM FOR DEL 3, satt foer kjoering: hypotesen staar bare hvis NED 4-12
# har HOEYERE median meravkastning enn de oevrige bottene i minst 10 av de 15
# GRUPPENE fra protokoll_ad_regimer.md, og differansen for gruppene samlet
# ligger utenfor 5 til 95 % av 300 blokk-bootstrap. Grupper, ikke segmenter:
# brent og wti er én observasjon.
#
# MERAVKASTNING som i protokollen: mot den likevektede kurven av alle
# segmenter som starter samme kalendermaaned. Raatall maaler kalenderklynging.
#
# Sikksakkterskel 8 logpoeng, som i rytmeanalysen og tilstand.py. Alderen
# regnes i KALENDERMAANEDER, ikke barer.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
TERSKEL, HORISONT, SIM, BLOKK = 0.08, 24, 300, 12
BORDETS_HOLDETID = 24
KRAV_GRUPPER = 10
rng = np.random.default_rng(20261223)

GRUPPER = [
    ["aluminium", "kobber", "sink"], ["bly"], ["brent", "wti"], ["gold"],
    ["henryhub"], ["jernmalm"], ["kakao"], ["kull"], ["laks"], ["nikkel"],
    ["oljeservice"], ["palmeolje"], ["tinn"], ["ttf"], ["uran"],
]


def sikksakk(lp, terskel=TERSKEL):
    v = np.asarray(lp, float)
    vend, sist, retning = [0], 0, 0
    for i in range(1, len(v)):
        e = v[i] - v[sist]
        if retning >= 0 and e <= -terskel:
            vend.append(i); sist, retning = i, -1
        elif retning <= 0 and e >= terskel:
            vend.append(i); sist, retning = i, 1
        elif (retning > 0 and v[i] > v[sist]) or (retning < 0 and v[i] < v[sist]):
            sist = i; vend[-1] = i
    return vend


def rytme(lp, mnd):
    v = sikksakk(lp)
    if len(v) < 6:
        return None
    iv = np.array([mnd[v[j]] - mnd[v[j - 1]] for j in range(1, len(v))], float)
    beveg = np.diff(np.asarray(lp, float)[v]) * 100
    opp = iv[beveg > 0]; ned = iv[beveg < 0]
    return {"n": len(v), "puls": float(np.median(iv)),
            "synk": float(np.std(iv) / np.mean(iv)),
            "dyn": float(np.median(np.abs(beveg))),
            "pause": float(iv.max()),
            "opp": float(np.median(opp)) if len(opp) else np.nan,
            "ned": float(np.median(ned)) if len(ned) else np.nan}


def tilstand(lp, mnd, terskel=TERSKEL):
    n = len(lp)
    ret, alder = np.zeros(n, int), np.zeros(n, int)
    r, ytter, start = 0, lp[0], 0
    for i in range(1, n):
        if r >= 0 and lp[i] <= ytter - terskel:
            r, ytter, start = -1, lp[i], i
        elif r <= 0 and lp[i] >= ytter + terskel:
            r, ytter, start = 1, lp[i], i
        elif r > 0:
            ytter = max(ytter, lp[i])
        elif r < 0:
            ytter = min(ytter, lp[i])
        ret[i], alder[i] = r, mnd[i] - mnd[start]
    return ret, alder


def mer_panel(panel):
    lp = panel.values; n = len(panel)
    fram = np.full_like(lp, np.nan)
    if n > HORISONT:
        fram[:-HORISONT] = lp[HORISONT:] - lp[:-HORISONT]
    with np.errstate(invalid="ignore"):
        kurv = np.nanmean(fram, axis=1)
    return 100 * (fram - kurv[:, None])


def ned_fordel(panel):
    """Per segment: median meravkastning i NED 4-12 minus snittet av oevrige."""
    mer = mer_panel(panel)
    ut = {}
    for j, seg in enumerate(panel.columns):
        y = panel[seg].dropna()
        if len(y) < 120:
            continue
        idx = panel.index.get_indexer(y.index)
        mnd_full = np.array([int(str(p)[:4]) * 12 + int(str(p)[5:7]) for p in panel.index])
        lp = np.full(len(panel), np.nan); lp[idx] = y.values
        ret, alder = tilstand(y.values, mnd_full[idx])
        R = np.zeros(len(panel), int); A = np.zeros(len(panel), int)
        R[idx] = ret; A[idx] = alder
        botter = {}
        m = mer[:, j]
        for i in idx:
            if R[i] == 0 or np.isnan(m[i]):
                continue
            a = A[i]
            b = (("NED 0-3" if a <= 3 else "NED 4-12" if a <= 12 else "NED 13+")
                 if R[i] < 0 else
                 ("OPP 0-3" if a <= 3 else "OPP 4-12" if a <= 12 else "OPP 13+"))
            botter.setdefault(b, []).append(m[i])
        botter = {k: np.array(v) for k, v in botter.items() if len(v) >= 10}
        if "NED 4-12" not in botter or len(botter) < 3:
            continue
        ned = float(np.median(botter["NED 4-12"]))
        ovr = float(np.mean([np.median(v) for k, v in botter.items() if k != "NED 4-12"]))
        ut[seg] = ned - ovr
    return ut


def agg_gruppe(per):
    g = []
    for grp in GRUPPER:
        v = [per[s] for s in grp if s in per and not np.isnan(per[s])]
        if v:
            g.append(float(np.mean(v)))
    return g


def kom(x, d=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: RAAVARENES EGEN RYTME, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Del 1 og 2 BESKRIVER. Bare del 3 tester en hypotese, og den er EN, ikke atten.\n")

d = pd.read_csv("serier/priser_mnd.csv")
panel = np.log(d.pivot_table(index="t", columns="segment", values="real").sort_index())

print("=" * 98)
print("1. RYTMEN I HVERT SEGMENT (beskrivelse, ingen paastand om framtiden)")
print("=" * 98)
print(f"   {'segment':<13}{'mnd':>6}{'vend':>6}{'puls':>7}{'opp':>6}{'ned':>6}"
      f"{'synkop':>8}{'dynamikk':>10}{'lengste pause':>15}")
ryt = {}
for seg in panel.columns:
    y = panel[seg].dropna()
    mnd = np.array([int(str(p)[:4]) * 12 + int(str(p)[5:7]) for p in y.index])
    k = rytme(y.values, mnd)
    if not k:
        print(f"   {seg:<13}{len(y):>6}   for faa vendepunkter")
        continue
    ryt[seg] = k
    print(f"   {seg:<13}{len(y):>6}{k['n']:>6}{k['puls']:>7.0f}{k['opp']:>6.0f}{k['ned']:>6.0f}"
          f"{k['synk']:>8.2f}{k['dyn']:>9.0f} %{k['pause']:>13.0f} mnd".replace(".", ","))

print("\n" + "=" * 98)
print(f"2. PASSER BORDETS HOLDETID PAA {BORDETS_HOLDETID} MAANEDER TIL RYTMEN?")
print("=" * 98)
print("   Sammenligner medianen for et OPPBEIN med holdetiden. Er oppbeinet mye")
print("   kortere, slipper man toppen og sitter inn i neste nedtur. Er det mye")
print("   lengre, gaar man ut midt i oppturen.")
print(f"\n   {'segment':<13}{'opp-bein':>10}{'holdetid':>10}{'forhold':>10}   vurdering")
for seg in sorted(ryt, key=lambda s: ryt[s]["opp"]):
    o = ryt[seg]["opp"]
    f = o / BORDETS_HOLDETID
    v = ("MYE KORTERE enn holdetiden" if f < 0.6 else
         "mye lengre enn holdetiden" if f > 1.8 else "omtrent som holdetiden")
    print(f"   {seg:<13}{o:>8.0f} m{BORDETS_HOLDETID:>8} m{f:>9.2f}   {v}".replace(".", ","))

print("\n" + "=" * 98)
print("3. HYPOTESEN: har raavarer MOTSATT varighetsfortegn av aksjer?")
print("=" * 98)
per = ned_fordel(panel)
g = agg_gruppe(per)
positive = sum(1 for x in g if x > 0)
print(f"   NED 4-12 minus oevrige botter, per segment (positiv = raavarelogikk):")
for seg in sorted(per, key=lambda s: -per[s]):
    print(f"      {seg:<13}{kom(per[seg]):>9} pp")
print(f"\n   Grupper med positivt fortegn: {positive} av {len(g)} (kravet er {KRAV_GRUPPER})")
print(f"   Gruppesnitt: {kom(float(np.mean(g)))} pp")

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
    gg = agg_gruppe(ned_fordel(pd.DataFrame(kol).reindex(panel.index)))
    if gg:
        sim.append(float(np.mean(gg)))
    if (s + 1) % 100 == 0:
        print(f"      bootstrap {s + 1} av {SIM}")
sim = np.array(sim)
lo, hi = np.percentile(sim, [5, 95])
ekte = float(np.mean(g))
print(f"\n   Bootstrap: median {kom(float(np.median(sim)))} pp, "
      f"5 til 95 % {kom(float(lo))} til {kom(float(hi))}  (n={len(sim)})")

k1 = positive >= KRAV_GRUPPER
k2 = ekte < lo or ekte > hi
print("\n" + "=" * 98)
print("4. DOM for del 3, etter kriteriene som sto foer kjoering")
print("=" * 98)
print(f"   K1  minst {KRAV_GRUPPER} grupper positive: {positive}   "
      f"{'OPPFYLT' if k1 else 'IKKE OPPFYLT'}")
print(f"   K2  utenfor bootstrapen: {'OPPFYLT' if k2 else 'IKKE OPPFYLT'}")
print()
if k1 and k2:
    print("   DOM: HYPOTESEN STAAR. Raavarer har motsatt varighetsfortegn av")
    print("   aksjer, og mekanismen er bordets egen premiss: et langt prisfall")
    print("   oedelegger tilbud. Det er EN hypotese paa 15 grupper, ikke 18")
    print("   tilpassede regler, og den maa registreres som Challenger.")
else:
    print("   DOM: HYPOTESEN STAAR IKKE. Olje- og kobberfunnet generaliserer ikke")
    print("   til raavarer som klasse. Da finnes det ingen felles rytmeregel aa")
    print("   bygge paa, og 18 egne regler ville vaert stoeytilpasning.")
