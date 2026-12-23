# ---------------------------------------------------------------------------
# sonde_kjor_ad_regimer_fase2: REGELFAMILIEN, protokoll_ad_regimer.md §3 til §7
#
# Test null besto 23.12.2026 15:27 (+0,208 paa gruppenivaa, bootstrap -0,024 til
# +0,153). Protokollen sier undersoekelsen da gaar videre hit.
#
# PRIMAERMAALET er uendret fra fase 1: rangkorrelasjon mellom skaaren ved t og
# MERavkastningen 24 mnd fram, mot den likevektede kurven som starter samme
# kalendermaaned. Aggregert per segment, saa per gruppe, saa paa tvers.
#
# REGLENE (§3), parametre fastsatt i protokollen FOER kjoering:
#   R0  dagens metode, expanding_pct_detrend, minn=60        (referansen)
#   RA  ingen detrending, persentil av realprisen selv        (GULVET)
#   R1  rullende 240 maaneder, ellers som R0
#   R2  regimeforankret kontrollkart, K=3,0, min_regime=36
#   R3  BOCPD, lambda=120, min_regime=36
#
# R3 SINE PRIORVERDIER var ikke spesifisert i protokollen og settes her, FOER
# kjoering, og justeres ikke etterpaa: Normal-Gamma med mu0=0, kappa0=1,
# alpha0=1, beta0=0,01. beta0 svarer til en forventet maanedlig standardavvik
# rundt 10 %, som er rimelig for raavarer foer noe er maalt.
#
# BESLUTNINGSREGLENE (§7). En regel foretrekkes framfor R0 bare hvis ALLE fire:
#   B1  slaar R0 med minst 0,03 i sett A
#   B2  slaar R0 med minst 0,03 i sett B
#   B3  gjoer det i begge halvdeler av tidssplitten (skille 2000-01)
#   B4  ligger utenfor 5 til 95 % av kontroll C1
#
# REKKEFOELGEN: B1 til B3 regnes foerst, fordi de er billige. C1 kjoeres bare
# for regler som har klart B1 til B3. Det er ikke en lempning: kriteriene er
# uendret, og en regel som faller paa B1 kan ikke reddes av B4. Det sparer en
# halvtimes bootstrap paa regler som alt er forkastet.
#
# Championens 16 fryste filer roeres ikke. Vinner en regel, blir den en
# Challenger med egen startdato, aldri en endring av Championen.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

OSLO = ZoneInfo("Europe/Oslo")
MINN, HORISONT, SIM, BLOKK = 60, 24, 400, 12
K_R2, MIN_REGIME, LAMBDA = 3.0, 36, 120
B_KRAV, TIDSSKILLE = 0.03, "2000-01"
rng = np.random.default_rng(20261223)

GRUPPER = [
    ["aluminium", "kobber", "sink"], ["bly"], ["brent", "wti"], ["gold"],
    ["henryhub"], ["jernmalm"], ["kakao"], ["kull"], ["laks"], ["nikkel"],
    ["oljeservice"], ["palmeolje"], ["tinn"], ["ttf"], ["uran"],
]
SETT_A = [g for i, g in enumerate(GRUPPER) if i % 2 == 0]
SETT_B = [g for i, g in enumerate(GRUPPER) if i % 2 == 1]


# --------------------------- reglene --------------------------------------
def r0(y, minn=MINN):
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


def ra(y, minn=MINN):
    y = np.asarray(y, float); out = np.full(len(y), np.nan)
    for i in range(minn - 1, len(y)):
        out[i] = 1 - (y[: i + 1] <= y[i]).sum() / (i + 1)
    return out * 100


def r1(y, vindu=240, minn=MINN):
    y = np.asarray(y, float); out = np.full(len(y), np.nan)
    for i in range(minn - 1, len(y)):
        s = max(0, i - vindu + 1)
        yy = y[s : i + 1]; n = len(yy); t = np.arange(n, dtype=float)
        b, a = np.polyfit(t, yy, 1)
        r = yy - (a + b * t)
        out[i] = 1 - (r <= r[-1]).sum() / n
    return out * 100


def _regime_pct(y, start, i, fallback):
    n = i - start + 1
    if n < 12:
        return fallback
    yy = y[start : i + 1]; t = np.arange(n, dtype=float)
    b, a = np.polyfit(t, yy, 1)
    r = yy - (a + b * t)
    if n < MIN_REGIME:
        return fallback
    return (1 - (r <= r[-1]).sum() / n) * 100


def r2(y, k=K_R2, minn=MINN):
    y = np.asarray(y, float); fall = r0(y, minn)
    out = np.full(len(y), np.nan); start = 0
    for i in range(len(y)):
        n = i - start + 1
        if n >= 12:
            yy = y[start : i + 1]; t = np.arange(n, dtype=float)
            b, a = np.polyfit(t, yy, 1)
            r = yy - (a + b * t); sd = float(np.std(r))
            if sd > 0 and abs(r[-1]) > k * sd:
                start = i
                out[i] = fall[i]
                continue
        out[i] = _regime_pct(y, start, i, fall[i])
    return out


_lgamma = np.vectorize(__import__("math").lgamma)


def bocpd_maplengde(x, lam=LAMBDA, mu0=0.0, kappa0=1.0, alpha0=1.0, beta0=0.01):
    """Adams og MacKay, Normal-Gamma prior, Student-t prediktiv.
    Returnerer MAP-loepelengden ved hver t. Kausal."""
    x = np.asarray(x, float); n = len(x)
    H = 1.0 / lam
    R = np.zeros(n + 1); R[0] = 1.0
    mu = np.array([mu0]); kap = np.array([kappa0])
    al = np.array([alpha0]); be = np.array([beta0])
    ut = np.zeros(n, dtype=int)
    for t in range(n):
        # Student-t prediktiv: df=2a, loc=mu, skala=sqrt(b(k+1)/(a k)).
        # Gamma-konstantene MAA vaere med: df vokser med loepelengden, saa de
        # kansellerer IKKE paa tvers av loepelengder.
        df = 2 * al
        skala = np.sqrt(be * (kap + 1) / (al * kap))
        z = (x[t] - mu) / skala
        logp = (_lgamma((df + 1) / 2) - _lgamma(df / 2)
                - 0.5 * np.log(df * np.pi) - np.log(skala)
                - 0.5 * (df + 1) * np.log1p(z * z / df))
        p = np.exp(logp - logp.max())
        aktiv = R[: t + 1]
        vekst = aktiv * p * (1 - H)
        brudd = float((aktiv * p * H).sum())
        R = np.zeros(n + 1)
        R[1 : t + 2] = vekst
        R[0] = brudd
        s = R.sum()
        if s > 0:
            R /= s
        ut[t] = int(np.argmax(R[: t + 2]))
        # oppdater suffisiente statistikker
        mu_n = np.concatenate([[mu0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[kappa0], kap + 1])
        al_n = np.concatenate([[alpha0], al + 0.5])
        be_n = np.concatenate([[beta0], be + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        mu, kap, al, be = mu_n, kap_n, al_n, be_n
    return ut


def r3(y, minn=MINN):
    y = np.asarray(y, float); fall = r0(y, minn)
    d = np.diff(y, prepend=y[0])
    ml = bocpd_maplengde(d)
    out = np.full(len(y), np.nan)
    for i in range(len(y)):
        start = max(0, i - int(ml[i]))
        out[i] = _regime_pct(y, start, i, fall[i])
    return out


REGLER = {"R0": r0, "RA": ra, "R1": r1, "R2": r2, "R3": r3}


# --------------------------- maalet ---------------------------------------
def spearman(x, y, minobs=30):
    m = (~np.isnan(x)) & (~np.isnan(y))
    if m.sum() < minobs:
        return np.nan
    a = pd.Series(x[m]).rank().values; b = pd.Series(y[m]).rank().values
    if np.std(a) == 0 or np.std(b) == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def mer_avkastning(panel):
    lp = panel.values; n = len(panel)
    fram = np.full_like(lp, np.nan)
    if n > HORISONT:
        fram[:-HORISONT] = lp[HORISONT:] - lp[:-HORISONT]
    with np.errstate(invalid="ignore"):
        kurv = np.nanmean(fram, axis=1)
    return fram - kurv[:, None]


def skaarer(panel, regel):
    """Alle segmenters skaar for en regel."""
    n = len(panel); ut = {}
    for seg in panel.columns:
        y = panel[seg].dropna()
        if len(y) < MINN + HORISONT + 30:
            continue
        s = pd.Series(np.nan, index=panel.index)
        s.loc[y.index] = regel(y.values)
        ut[seg] = s
    return pd.DataFrame(ut).reindex(panel.index)


def aggreger(per_seg, grupper):
    g = []
    for grp in grupper:
        v = [per_seg[s] for s in grp if s in per_seg and not np.isnan(per_seg[s])]
        if v:
            g.append(float(np.mean(v)))
    return float(np.mean(g)) if g else np.nan


def mal_regel(panel, mer, regel, maske=None):
    sk = skaarer(panel, regel)
    per = {}
    for j, seg in enumerate(panel.columns):
        if seg not in sk.columns:
            continue
        x = sk[seg].values.copy()
        y = mer[:, j].copy()
        if maske is not None:
            x = x[maske]; y = y[maske]
        per[seg] = spearman(x, y)
    return per


def k(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"REGELFAMILIEN, protokoll_ad_regimer.md §3 til §7, "
      f"kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene og parametrene sto i protokollen foer kjoeringen.")
print("Championens fryste filer er uberoert.\n")

d = pd.read_csv("serier/priser_mnd.csv")
panel = np.log(d.pivot_table(index="t", columns="segment", values="real").sort_index())
mer = mer_avkastning(panel)
tidlig = np.array([str(t) < TIDSSKILLE for t in panel.index])
sen = ~tidlig
print(f"Panel: {panel.shape[0]} maaneder x {panel.shape[1]} segmenter")
print(f"Tidssplitt ved {TIDSSKILLE}: {int(tidlig.sum())} tidlige, {int(sen.sum())} sene maaneder")

res = {}
for navn, f in REGLER.items():
    per = mal_regel(panel, mer, f)
    res[navn] = {
        "per": per,
        "alle": aggreger(per, GRUPPER),
        "A": aggreger(per, SETT_A),
        "B": aggreger(per, SETT_B),
        "tidlig": aggreger(mal_regel(panel, mer, f, tidlig), GRUPPER),
        "sen": aggreger(mal_regel(panel, mer, f, sen), GRUPPER),
    }
    print(f"   {navn} ferdig")

print("\n" + "=" * 94)
print("1. HOVEDTABELL: rangkorrelasjon mot meravkastning 24 mnd fram")
print("=" * 94)
print(f"   {'regel':<6}{'alle':>9}{'sett A':>9}{'sett B':>9}{'foer 2000':>11}{'fra 2000':>11}")
for navn in REGLER:
    r = res[navn]
    print(f"   {navn:<6}{k(r['alle']):>9}{k(r['A']):>9}{k(r['B']):>9}"
          f"{k(r['tidlig']):>11}{k(r['sen']):>11}")

print("\n" + "=" * 94)
print("2. DIFFERANSE MOT R0 (positiv betyr bedre enn dagens metode)")
print("=" * 94)
base = res["R0"]
print(f"   {'regel':<6}{'sett A':>9}{'sett B':>9}{'foer 2000':>11}{'fra 2000':>11}   B1-B3")
klarte = []
for navn in REGLER:
    if navn == "R0":
        continue
    r = res[navn]
    dA = r["A"] - base["A"]; dB = r["B"] - base["B"]
    dt_ = r["tidlig"] - base["tidlig"]; ds = r["sen"] - base["sen"]
    b1 = dA >= B_KRAV; b2 = dB >= B_KRAV
    b3 = (dt_ >= B_KRAV) and (ds >= B_KRAV)
    ok = b1 and b2 and b3
    if ok:
        klarte.append(navn)
    merk = "KLARTE" if ok else ("B1 " if not b1 else "") + ("B2 " if not b2 else "") + ("B3" if not b3 else "")
    print(f"   {navn:<6}{k(dA):>9}{k(dB):>9}{k(dt_):>11}{k(ds):>11}   {merk}")

print("\n" + "=" * 94)
print("3. METNINGSDIAGNOSE (sekundaer, avgjoer ingenting)")
print("=" * 94)
print(f"   {'regel':<6}{'andel over 95':>16}{'lengste strekk over 95':>26}")
for navn, f in REGLER.items():
    sk = skaarer(panel, f)
    v = sk.values[~np.isnan(sk.values)]
    andel = 100 * (v >= 95).mean() if len(v) else np.nan
    lengste = 0
    for seg in sk.columns:
        a = sk[seg].dropna().values >= 95
        løp = 0
        for x in a:
            løp = løp + 1 if x else 0
            lengste = max(lengste, løp)
    print(f"   {navn:<6}{f'{andel:.1f} %'.replace('.', ','):>16}{f'{lengste} mnd':>26}")

print("\n" + "=" * 94)
print("4. DOM, etter beslutningsreglene i protokollen §7")
print("=" * 94)
if not klarte:
    print("   INGEN REGEL klarte B1 til B3. Etter §7 forkastes de alle, og C1")
    print("   kjoeres ikke: en regel som faller paa B1 kan ikke reddes av B4.")
    print("   Dagens metode R0 staar.")
    if res["RA"]["alle"] >= base["alle"]:
        print("\n   MERK: RA, altsaa INGEN detrending, er like god som eller bedre")
        print("   enn R0 samlet. Protokollen §7 sier det skal rapporteres like")
        print("   tydelig som ethvert annet utfall.")
else:
    print(f"   KLARTE B1 til B3: {', '.join(klarte)}. C1 maa kjoeres for disse")
    print("   foer noen konklusjon. Det gjoeres i en egen kjoering.")
