# ---------------------------------------------------------------------------
# sonde_kjor_bocpd_marked: BOCPD paa et MARKEDSAGGREGAT av kryptovaluta.
#
# DETTE HOERER IKKE TIL SYKLUSBORDET. Frittstaaende modell under utvikling.
# Den roerer ikke Championen, bordet eller dashbordet.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# HVORFOR ET AGGREGAT. Kontrollen 25.12.2026 viste det alvorligste funnet
# saa langt: STOKKEDE avkastninger gir like mange BOCPD-brudd som ekte i
# 11 av 12 serier. Paa en enkelt mynt baerer bruddantallet altsaa nesten
# ingen informasjon. Samtidig besto ett funn kontrollen: sammenfallet mellom
# mynter ligger over sjanse paa 1 time (60 og 53 %) og 4 timer (50 og 38 %),
# og innenfor paa doegn og uke. Korte trendskifter ser ut til aa vaere en
# MARKEDShendelse.
#
# Hvis det stemmer, er enkeltmynten feil maaleenhet. Den myntspesifikke
# stoeyen kanselleres naar mange mynter snittes, mens den felles driften blir
# staaende. Det er den ene veien rundt advarselen over: et aggregat kan ha
# signal der hver enkelt serie bare har stoey.
#
# OBSERVABELEN. For hver mynt: z = avkastning delt paa EGEN kausal
# etterslepende volatilitet. Aggregatet er tverrsnittssnittet av z, altsaa
# markedets drift per risikoenhet, likevektet i risiko og ikke i
# markedsverdi. Aggregatet standardiseres saa med sin EGEN kausale
# etterslepende volatilitet, slik at det behandles likt med enkeltmyntene.
#
# TO NULLHYPOTESER, og forskjellen mellom dem er hele poenget:
#   NULL A  SAMME permutasjon paa alle mynter. Tverrsnittskorrelasjonen
#           beholdes, tidsrekkefoelgen oedelegges. Svarer paa: betyr det NAAR
#           ting skjer, eller bare at myntene beveger seg sammen?
#   NULL B  UAVHENGIG permutasjon per mynt. Baade rekkefoelge og samvariasjon
#           oedelegges. Svarer paa: hva kommer av samvariasjonen alene?
#
# KRITERIENE:
#   K1  EKSISTENS. Bruddantallet i det ekte aggregatet skal ligge UTENFOR
#       5 til 95 % av NULL A. Ligger det innenfor, baerer aggregatet ingen
#       informasjon om tidsstruktur, og da stopper modellen her. Dette er
#       den samme kontrollen som felte enkeltmyntene, og den er med vilje
#       satt foerst.
#   K2  KONSENTRASJON. Gjennomsnittlig P(brudd) ved de oppdagede bruddene
#       skal vaere minst DOBBELT av hazard-prioren 1/lambda, og hoeyere enn
#       i NULL A. Dette gaar rett paa feilmodusen fra 24.12, der P(brudd) laa
#       paa 0,01 overalt, altsaa paa prioren. En modell som aldri lar
#       posterioren samle seg har ikke oppdaget noe.
#   K3  NYTTE. Fortegnet paa driften i det NYE regimet skal predikere
#       markedets avkastning de neste FRAM barene, og ligge utenfor en
#       blokk-bootstrap. Maales fra bar t+1, aldri fra bar t.
#
#   K1 og K2 maa begge holde foer K3 betyr noe. Faller K1, er resten stoey.
#
# UNIVERS. Krakens mest omsatte USD-par, med stablecoins og valuta FJERNET:
# de har ingen kryptotrend og ville trekke aggregatet mot null.
#
# TIDSREGLER. Kraken-barer er merket med STARTEN. Siste bar PAAGAAR og
# forkastes alltid. Et signal fra bar t kan tidligst handles paa bar t+1.
# Crypto er 24/7, alt regnes i UTC, alt som vises er norsk tid.
#
# DATAGRENSE. Kraken gir cirka 720 barer per kall uansett intervall, saa
# timesbarene daekker rundt 30 doegn og firetimersbarene rundt 120. Det staar
# i dommen.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import time
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
OPPL = ((60, "1 time"), (240, "4 timer"), (1440, "1 doegn"))
LAMBDA, LAMBDA_ALT = 180.0, (90.0, 365.0)
VOL_VINDU, FRAM, SIM, BLOKK = 20, 10, 200, 40
MIN_MYNTER, MAKS_MYNTER = 12, 26
# Stablecoins og valuta. Disse har ingen kryptotrend.
UTE = {"USDT", "USDC", "DAI", "PYUSD", "RLUSD", "USDG", "EUR", "GBP", "AUD",
       "CAD", "CHF", "JPY", "EURC", "EURT", "USDS", "TUSD", "USDQ", "USDR"}
rng = np.random.default_rng(20261225)
_lg = np.vectorize(math.lgamma)


def univers(n=MAKS_MYNTER):
    """Mest omsatte USD-par siste doegn, uten stablecoins og valuta."""
    par = requests.get("https://api.kraken.com/0/public/AssetPairs", timeout=60).json()["result"]
    usd = {k: v.get("wsname", "") for k, v in par.items()
           if v.get("quote") in ("ZUSD", "USD") and v.get("status") == "online"}
    tick = requests.get("https://api.kraken.com/0/public/Ticker", timeout=60).json()["result"]
    rader = []
    for k, ws in usd.items():
        base = ws.split("/")[0] if "/" in ws else ""
        if not base or base in UTE:
            continue
        d = tick.get(k)
        if not d:
            continue
        try:
            rader.append((float(d["v"][1]) * float(d["c"][0]), k, base))
        except (KeyError, ValueError):
            continue
    rader.sort(reverse=True)
    return [(k, b) for _, k, b in rader[:n]]


def ohlc(par, iv):
    feil = None
    for i in range(4):
        try:
            r = requests.get("https://api.kraken.com/0/public/OHLC",
                             params={"pair": par, "interval": iv}, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if not j.get("error"):
                    nk = [k for k in j["result"] if k != "last"][0]
                    rader = j["result"][nk][:-1]          # siste bar paagaar
                    return {int(x[0]): float(x[4]) for x in rader}
                feil = str(j["error"])[:50]
            else:
                feil = f"HTTP {r.status_code}"
        except Exception as e:                                     # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(feil)


def bocpd(x, lam):
    """Normal-Gamma BOCPD i logrom. Gammakonstantene MAA vaere med: df = 2*alfa
    vokser med loeplengden og forkortes ikke bort mellom loeplengder."""
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([0.0]), np.array([1.0]), np.array([1.0]), np.array([1.0])
    logR = np.array([0.0])
    n = len(x)
    mr, pb, drift = np.zeros(n, int), np.zeros(n), np.full(n, np.nan)
    for t in range(n):
        df = 2 * alf
        sk = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / sk
        lp = (_lg((df + 1) / 2) - _lg(df / 2) - .5 * np.log(df * np.pi) - np.log(sk)
              - .5 * (df + 1) * np.log1p(z * z / df))
        ny = np.concatenate([[np.logaddexp.reduce(logR + lp + np.log(H))], logR + lp + np.log1p(-H)])
        ny -= np.logaddexp.reduce(ny)
        mu_n = np.concatenate([[0.0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[1.0], kap + 1])
        alf_n = np.concatenate([[1.0], alf + .5])
        bet_n = np.concatenate([[1.0], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        k = ny > (ny.max() - 20)
        k[0] = True
        logR, mu, kap, alf, bet = ny[k], mu_n[k], kap_n[k], alf_n[k], bet_n[k]
        logR -= np.logaddexp.reduce(logR)
        i = int(np.argmax(logR))
        mr[t] = np.flatnonzero(k)[i]
        pb[t] = float(np.exp(ny[0]))
        drift[t] = mu[i]
    return mr, pb, drift


def standardiser(r):
    """KAUSALT: volatiliteten bruker bare barer FOER den som standardiseres."""
    z = np.full(len(r), np.nan)
    for i in range(VOL_VINDU, len(r)):
        s = np.std(r[i - VOL_VINDU: i])
        if s > 1e-12:
            z[i] = r[i] / s
    return z


def aggregat(R):
    """R: matrise (mynt x bar) med raa logavkastning. Returnerer markedets
    drift per risikoenhet, standardisert med sin egen kausale volatilitet."""
    Z = np.vstack([standardiser(R[i]) for i in range(R.shape[0])])
    with np.errstate(invalid="ignore"):
        m = np.nanmean(Z, axis=0)
    m[np.all(~np.isfinite(Z), axis=0)] = np.nan
    return standardiser(np.nan_to_num(m, nan=0.0)), m


def kjor(m, lam):
    g = np.flatnonzero(np.isfinite(m))
    if len(g) < 80:
        return [], np.array([]), np.array([]), 0
    mr, pb, drift = bocpd(m[g[0]:], lam)
    br = [g[0] + i for i in range(1, len(mr)) if mr[i] < mr[i - 1]]
    return br, pb, drift, g[0]


def kom(x, d=3):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: BOCPD PAA MARKEDSAGGREGAT AV KRYPTO, {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Hoerer ikke til Syklusbordet.\n")

U = univers()
print(f"   Univers: {len(U)} mynter, mest omsatte USD-par uten stablecoins og valuta")
print("   " + ", ".join(b for _, b in U))

DATA = {}
for iv, ivn in OPPL:
    serier, navn = {}, []
    for par, base in U:
        try:
            d = ohlc(par, iv)
            if len(d) > 200:
                serier[base] = d
                navn.append(base)
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.1)
    if len(serier) < MIN_MYNTER:
        print(f"   {ivn}: bare {len(serier)} mynter, hoppes over")
        continue
    felles = sorted(set.intersection(*[set(v) for v in serier.values()]))
    if len(felles) < 200:
        print(f"   {ivn}: bare {len(felles)} felles barer, hoppes over")
        continue
    M = np.array([[serier[b][t] for t in felles] for b in navn])
    R = np.log(M[:, 1:] / M[:, :-1])
    DATA[ivn] = (navn, felles[1:], R)

print("\n" + "=" * 92)
print("1. DATAGRUNNLAG")
print("=" * 92)
print(f"   {'opploesning':<12}{'mynter':>8}{'barer':>7}{'fra':>13}{'til':>13}")
for ivn, (navn, tid, R) in DATA.items():
    a = dt.datetime.fromtimestamp(tid[0], dt.timezone.utc)
    b = dt.datetime.fromtimestamp(tid[-1], dt.timezone.utc)
    print(f"   {ivn:<12}{len(navn):>8}{R.shape[1]:>7}   {a:%Y-%m-%d}   {b:%Y-%m-%d}")

print("\n" + "=" * 92)
print("2. K1: EKSISTENS. Skiller aggregatet seg fra NULL A?")
print("=" * 92)
print("   NULL A: samme permutasjon paa alle mynter. Samvariasjonen beholdes,")
print("   tidsrekkefoelgen oedelegges. NULL B: uavhengig permutasjon per mynt.\n")
print(f"   {'opploesning':<12}{'ekte':>6}{'NULL A 5-95 %':>17}{'NULL B 5-95 %':>17}  dom")
AGG, K1 = {}, {}
for ivn, (navn, tid, R) in DATA.items():
    m, _ = aggregat(R)
    br, pb, drift, off = kjor(m, LAMBDA)
    AGG[ivn] = (m, br, pb, drift, off)
    simA, simB = [], []
    for _ in range(SIM):
        pA = rng.permutation(R.shape[1])
        mA, _ = aggregat(R[:, pA])
        simA.append(len(kjor(mA, LAMBDA)[0]))
        RB = np.vstack([R[i, rng.permutation(R.shape[1])] for i in range(R.shape[0])])
        mB, _ = aggregat(RB)
        simB.append(len(kjor(mB, LAMBDA)[0]))
    loA, hiA = np.percentile(simA, [5, 95])
    loB, hiB = np.percentile(simB, [5, 95])
    ute = len(br) < loA or len(br) > hiA
    K1[ivn] = ute
    print(f"   {ivn:<12}{len(br):>6}{f'{loA:.0f} til {hiA:.0f}':>17}{f'{loB:.0f} til {hiB:.0f}':>17}"
          f"  {'UTENFOR' if ute else 'innenfor'}")

print("\n" + "=" * 92)
print("3. K2: KONSENTRASJON. Samler posterioren seg, eller ligger den paa prioren?")
print("=" * 92)
print(f"   Hazard-prioren er 1/{LAMBDA:.0f} = {1 / LAMBDA:.4f}.".replace(".", ","))
print("   Feilmodusen 24.12 var at P(brudd) laa paa prioren overalt.\n")
print(f"   {'opploesning':<12}{'P(brudd) ved brudd':>20}{'mot prior':>11}{'NULL A':>9}  dom")
K2 = {}
for ivn, (m, br, pb, drift, off) in AGG.items():
    if not br:
        continue
    p_ved = float(np.mean([pb[i - off] for i in br]))
    simA = []
    for _ in range(max(40, SIM // 4)):
        mA, _ = aggregat(DATA[ivn][2][:, rng.permutation(DATA[ivn][2].shape[1])])
        bA, pA, _, oA = kjor(mA, LAMBDA)
        if bA:
            simA.append(float(np.mean([pA[i - oA] for i in bA])))
    pa = float(np.mean(simA)) if simA else np.nan
    ok = p_ved > 2 / LAMBDA and (not np.isfinite(pa) or p_ved > pa)
    K2[ivn] = ok
    print(f"   {ivn:<12}{p_ved:>20.4f}{p_ved / (1 / LAMBDA):>10.1f}x{pa:>9.4f}  "
          f"{'OPPFYLT' if ok else 'ikke oppfylt'}")

print("\n" + "=" * 92)
print(f"4. K3: NYTTE. Predikerer regimets drift markedet de neste {FRAM} barene?")
print("=" * 92)
print("   Maalt fra bar t+1. Markedet = likevektet snitt av raa logavkastning.\n")
print(f"   {'opploesning':<12}{'brudd':>7}{'treff':>8}{'bootstrap 5-95 %':>20}  dom")
K3 = {}
for ivn, (m, br, pb, drift, off) in AGG.items():
    navn, tid, R = DATA[ivn]
    mkt = R.mean(axis=0)
    par = []
    for i in br:
        if i - off < len(drift) and i + 1 + FRAM <= len(mkt):
            d = drift[i - off]
            if np.isfinite(d) and abs(d) > 1e-9:
                par.append((np.sign(d), mkt[i + 1: i + 1 + FRAM].sum()))
    if len(par) < 5:
        print(f"   {ivn:<12}{len(br):>7}   for faa brudd")
        continue
    treff = float(np.mean([1.0 if s * f > 0 else 0.0 for s, f in par]))
    sim = []
    for _ in range(SIM):
        nb = int(np.ceil(len(mkt) / BLOKK))
        st = rng.integers(0, max(1, len(mkt) - BLOKK), nb)
        mk = np.concatenate([mkt[x:x + BLOKK] for x in st])[:len(mkt)]
        t2 = [1.0 if s * mk[i + 1: i + 1 + FRAM].sum() > 0 else 0.0
              for (s, _), i in zip(par, br) if i + 1 + FRAM <= len(mk)]
        if t2:
            sim.append(float(np.mean(t2)))
    lo, hi = np.percentile(sim, [5, 95])
    ute = treff < lo or treff > hi
    K3[ivn] = ute
    print(f"   {ivn:<12}{len(par):>7}{100 * treff:>7.0f} %"
          f"{f'{100 * lo:.0f} til {100 * hi:.0f} %':>20}  {'UTENFOR' if ute else 'innenfor'}")

print("\n" + "=" * 92)
print("5. LAMBDA-FOELSOMHET")
print("=" * 92)
print(f"   {'opploesning':<12}{'l=90':>8}{'l=180':>8}{'l=365':>8}   brudd")
for ivn, (navn, tid, R) in DATA.items():
    m, _ = aggregat(R)
    rad, ant = [], []
    for lam in (LAMBDA_ALT[0], LAMBDA, LAMBDA_ALT[1]):
        b, pbb, dr, o = kjor(m, lam)
        ant.append(len(b))
        mkt = R.mean(axis=0)
        par = [(np.sign(dr[i - o]), mkt[i + 1: i + 1 + FRAM].sum()) for i in b
               if i - o < len(dr) and i + 1 + FRAM <= len(mkt) and np.isfinite(dr[i - o])]
        rad.append(float(np.mean([1.0 if s * f > 0 else 0.0 for s, f in par])) if len(par) >= 5 else np.nan)
    print(f"   {ivn:<12}{kom(rad[0], 2):>8}{kom(rad[1], 2):>8}{kom(rad[2], 2):>8}   "
          f"{ant[0]}, {ant[1]}, {ant[2]}")

print("\n" + "=" * 92)
print("6. DOM")
print("=" * 92)
for ivn in DATA:
    print(f"   {ivn:<12} K1 {'JA ' if K1.get(ivn) else 'NEI'}   "
          f"K2 {'JA ' if K2.get(ivn) else 'NEI'}   K3 {'JA' if K3.get(ivn) else 'NEI'}")
alle = [i for i in DATA if K1.get(i) and K2.get(i) and K3.get(i)]
print(f"\n   Opploesninger som bestaar alle tre: {', '.join(alle) if alle else 'ingen'}")
print()
print("   FORBEHOLD:")
print("   - Femte gang BOCPD proeves paa krypto. De fire foerste feilet.")
print("   - Timesbarene daekker rundt 30 doegn, firetimersbarene rundt 120.")
print("   - Faller K1, er K2 og K3 uten betydning: da skiller ikke aggregatet")
print("     seg fra stokkede data, og det er samme dom som enkeltmyntene fikk.")
