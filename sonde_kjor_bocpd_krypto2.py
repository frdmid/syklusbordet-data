# ---------------------------------------------------------------------------
# sonde_kjor_bocpd_krypto2: ANDRE test. BOCPD paa volatilitet i stedet for
# avkastning.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# DETTE ER TEST NUMMER TO. Den foerste (sonde_kjor_bocpd_krypto) feilet alle
# tre kriteriene. To tester paa samme spoersmaal oeker sjansen for et tilfeldig
# treff, og det skal staa i dommen uansett utfall.
#
# HVORFOR EN TEST TIL LIKEVEL. Den foerste feilet ikke tomt, den feilet med en
# identifisert aarsak:
#   - 270 brudd paa 4482 dager, ett hvert 17. doegn, enda hazard-prioren ba om
#     ett per 180.
#   - P(brudd) stod paa 0,01 i ALLE de ti sterkeste, altsaa omtrent prioren
#     1/180 = 0,0056. Posterioren samlet seg aldri paa «brudd naa».
#   - 65 % av alle dager havnet innenfor «etter brudd», saa kontrasten mot
#     resten av utvalget var meningsloes.
# Diagnose: en GAUSSISK observasjonsmodell paa et av de mest haletunge
# aktivaene som finnes. Hver -15 %-dag leses som et regimeskifte. BOCPD fant
# haler, ikke regimer. Det er ikke en svakhet ved BOCPD, det er feil
# observasjonsmodell, og det er hele poenget: BOCPD er aldri bedre enn
# fordelingen du gir den.
#
# FIKSEN, og den er standard, ikke oppfunnet for anledningen: kjoer BOCPD paa
# en VOLATILITETSPROXY i stedet for paa avkastningen. log(r^2) er langt
# naermere normalfordelt enn r, og den maaler direkte det BOCPD beviselig er
# god paa. Paa den syntetiske kontrollen 23.12.2026 fant BOCPD et
# volatilitetsskifte fra 1 til 6 % paa fem barer, mens et nivaaskifte under ett
# standardavvik tok tretten.
#
# KRITERIENE ER DE SAMME som i test 1, med vilje, saa de kan sammenlignes:
#   K1  BOCPDs volatilitetsanslag skal ha hoeyere rangkorrelasjon med faktisk
#       volatilitet 20 dager fram enn rullende 20-dagers volatilitet, i dagene
#       innenfor 20 etter et oppdaget brudd, paa BAADE BTC og ETH.
#   K2  Skal staa i begge halvdeler.
#   K3  Skal ligge utenfor 5 til 95 % av 300 blokk-bootstrap.
#   ARKONTROLL: «etter brudd» skal nu daekke en MINDRE del av utvalget enn de
#   65 % i test 1. Gjoer den ikke det, er haleproblemet ikke loest, og da er
#   svaret paa K1 ikke til aa tolke uansett fortegn.
#
# LAMBDA er som foer satt a priori til 180 og vises ogsaa for 90 og 365.
#
# Tidsforutsetninger som i test 1: Yahoo 1d, crypto er 24/7 og UTC, aldri
# range=max med 1d.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

OSLO = ZoneInfo("Europe/Oslo")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
LAMBDA, LAMBDA_ALT = 180.0, (90.0, 365.0)
VINDU, FRAM, BRUDD_VINDU = 20, 20, 20
SIM, BLOKK = 300, 60
DEKNING_TEST1 = 0.65
rng = np.random.default_rng(20261224)
_lgamma = np.vectorize(math.lgamma)


def hent(sym):
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    feil = None
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={p2}&interval=1d", headers=UA, timeout=60)
            if r.status_code == 200:
                d = r.json()["chart"]["result"][0]
                idx = [dt.datetime.fromtimestamp(t, dt.timezone.utc).date() for t in d["timestamp"]]
                s = pd.Series(d["indicators"]["quote"][0]["close"], index=idx).dropna()
                return s[~s.index.duplicated(keep="last")].sort_index()
            feil = f"HTTP {r.status_code}"
        except Exception as e:                                    # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{sym}: {feil}")


def bocpd(x, lam, mu0=0.0, kappa0=1.0, alfa0=1.0, beta0=1.0):
    """Normal-Gamma BOCPD i logrom. Gammakonstantene er med: df = 2*alfa vokser
    med loeplengden og forkortes ikke bort mellom loeplengder."""
    n = len(x)
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([mu0]), np.array([kappa0]), np.array([alfa0]), np.array([beta0])
    logR = np.array([0.0])
    map_r, p_br, snitt = np.zeros(n, int), np.zeros(n), np.full(n, np.nan)
    for t in range(n):
        df = 2 * alf
        skala = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / skala
        logp = (_lgamma((df + 1) / 2) - _lgamma(df / 2) - 0.5 * np.log(df * np.pi)
                - np.log(skala) - 0.5 * (df + 1) * np.log1p(z * z / df))
        log_vekst = logR + logp + np.log1p(-H)
        log_brudd = np.logaddexp.reduce(logR + logp + np.log(H))
        ny = np.concatenate([[log_brudd], log_vekst])
        ny -= np.logaddexp.reduce(ny)
        mu_n = np.concatenate([[mu0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[kappa0], kap + 1])
        alf_n = np.concatenate([[alfa0], alf + 0.5])
        bet_n = np.concatenate([[beta0], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        behold = ny > (ny.max() - 20)
        behold[0] = True
        logR, mu, kap, alf, bet = ny[behold], mu_n[behold], kap_n[behold], alf_n[behold], bet_n[behold]
        logR -= np.logaddexp.reduce(logR)
        i = int(np.argmax(logR))
        map_r[t] = np.flatnonzero(behold)[i]
        p_br[t] = float(np.exp(ny[0]))
        snitt[t] = mu[i]                     # forventet log(r^2) i gjeldende regime
    return map_r, p_br, snitt


def spearman(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 30:
        return np.nan
    return float(np.corrcoef(pd.Series(a[m]).rank().values,
                             pd.Series(b[m]).rank().values)[0, 1])


def kom(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{d}f}".replace(".", ",")


def analyser(s, lam):
    r = np.log(s.values[1:] / s.values[:-1])
    n = len(r)
    # VOLATILITETSPROXY: log(r^2). Gulvet hindrer log(0) paa en flat dag.
    gulv = np.nanpercentile(np.abs(r[np.abs(r) > 0]), 1) ** 2
    y = np.log(np.maximum(r ** 2, gulv))
    map_r, p_br, mu_regime = bocpd(y, lam)
    # BOCPDs volatilitetsanslag: exp(mu/2) er standardavviket regimet tilsier,
    # korrigert for at E[log(r^2)] = log(sigma^2) - 1,2704 naar r er normal
    vol_b = np.exp((mu_regime + 1.2704) / 2)
    vol_r = pd.Series(r).rolling(VINDU).std().values
    fram = np.full(n, np.nan)
    for i in range(n - FRAM):
        fram[i] = np.std(r[i + 1: i + 1 + FRAM])
    brudd = np.zeros(n, bool)
    brudd[1:] = map_r[1:] < map_r[:-1]
    etter = np.zeros(n, bool)
    for i in np.flatnonzero(brudd):
        etter[i: i + BRUDD_VINDU] = True
    return dict(r=r, datoer=s.index[1:], map_r=map_r, p_br=p_br, vol_b=vol_b,
                vol_r=vol_r, fram=fram, brudd=brudd, etter=etter)


naa = dt.datetime.now(OSLO)
print(f"SONDE 2: BOCPD PAA VOLATILITET, crypto, {naa:%d.%m.%Y %H:%M} norsk tid")
print("TEST NUMMER TO paa samme spoersmaal. Test 1 feilet alle tre kriteriene.")
print("At to tester er kjoert staar i dommen uansett utfall.\n")

serier = {}
for sym, navn in (("BTC-USD", "Bitcoin"), ("ETH-USD", "Ethereum")):
    try:
        serier[navn] = hent(sym)
        print(f"   {navn:<10} {len(serier[navn])} dagsbarer")
    except Exception as e:                                        # noqa: BLE001
        print(f"   {navn:<10} IKKE HENTET: {e}")
if not serier:
    raise SystemExit("ingen serier")

A = {navn: analyser(s, LAMBDA) for navn, s in serier.items()}

print("\n" + "=" * 94)
print("1. ARKONTROLL FOERST: er haleproblemet fra test 1 loest?")
print("=" * 94)
print(f"   Test 1 hadde 65 % av dagene innenfor «etter brudd», som gjorde")
print(f"   kontrasten meningsloes.\n")
print(f"   {'marked':<10}{'brudd':>8}{'ett per':>10}{'daekning':>11}   dom")
ar_ok = True
for navn, a in A.items():
    nb = int(a["brudd"].sum()); d = a["etter"].mean()
    ok = d < DEKNING_TEST1 - 0.10
    ar_ok &= ok
    print(f"   {navn:<10}{nb:>8}{len(a['r']) / max(1, nb):>9.0f}d{100 * d:>10.0f} %"
          f"   {'bedre' if ok else 'IKKE bedre'}")
print(f"\n   Arkontroll: {'bestaatt' if ar_ok else 'IKKE bestaatt, K1 er ikke til aa tolke'}")

print("\n" + "=" * 94)
print("2. K1: slaar BOCPD rullende vol rett etter et brudd?")
print("=" * 94)
print(f"   {'marked':<10}{'utvalg':<16}{'dager':>7}{'BOCPD':>9}{'rullende':>10}{'diff':>9}")
diffs = {}
for navn, a in A.items():
    for merke, maske in (("etter brudd", a["etter"]), ("ellers", ~a["etter"])):
        c_b = spearman(np.where(maske, a["vol_b"], np.nan), a["fram"])
        c_r = spearman(np.where(maske, a["vol_r"], np.nan), a["fram"])
        if merke == "etter brudd":
            diffs[navn] = c_b - c_r
        print(f"   {navn:<10}{merke:<16}{int(maske.sum()):>7}{kom(c_b):>9}{kom(c_r):>10}{kom(c_b - c_r):>9}")
k1 = all(v > 0 for v in diffs.values())
print(f"\n   K1: {'OPPFYLT' if k1 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print("3. K2: begge halvdeler?")
print("=" * 94)
print(f"   {'marked':<10}{'halvdel':<12}{'dager':>7}{'diff':>9}")
k2 = True
for navn, a in A.items():
    n = len(a["r"]); h = n // 2
    for merke, sl in (("foerste", slice(0, h)), ("andre", slice(h, None))):
        m = np.zeros(n, bool); m[sl] = True; m &= a["etter"]
        d = (spearman(np.where(m, a["vol_b"], np.nan), a["fram"])
             - spearman(np.where(m, a["vol_r"], np.nan), a["fram"]))
        k2 &= bool(np.isfinite(d) and d > 0)
        print(f"   {navn:<10}{merke:<12}{int(m.sum()):>7}{kom(d):>9}")
print(f"\n   K2: {'OPPFYLT' if k2 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print(f"4. K3: blokk-bootstrap, {SIM} trekk")
print("=" * 94)
k3 = True
for navn, s in serier.items():
    r = np.log(s.values[1:] / s.values[:-1])
    sim = []
    for _ in range(SIM):
        nb = int(np.ceil(len(r) / BLOKK))
        st = rng.integers(0, max(1, len(r) - BLOKK), nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        aa = analyser(pd.Series(np.exp(np.cumsum(np.concatenate([[0.0], r0])))), LAMBDA)
        c_b = spearman(np.where(aa["etter"], aa["vol_b"], np.nan), aa["fram"])
        c_r = spearman(np.where(aa["etter"], aa["vol_r"], np.nan), aa["fram"])
        if np.isfinite(c_b) and np.isfinite(c_r):
            sim.append(c_b - c_r)
    sim = np.array(sim)
    lo, hi = np.percentile(sim, [5, 95])
    ute = diffs[navn] < lo or diffs[navn] > hi
    k3 &= bool(ute)
    print(f"   {navn:<10} ekte {kom(diffs[navn])}, bootstrap {kom(float(lo))} til "
          f"{kom(float(hi))} (median {kom(float(np.median(sim)))})   "
          f"{'UTENFOR' if ute else 'innenfor'}")
print(f"\n   K3: {'OPPFYLT' if k3 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print("5. LAMBDA-FOELSOMHET")
print("=" * 94)
print(f"   {'marked':<10}{'lambda':>8}{'brudd':>8}{'daekning':>11}{'diff':>10}")
for navn, s in serier.items():
    for lam in (LAMBDA_ALT[0], LAMBDA, LAMBDA_ALT[1]):
        aa = analyser(s, lam)
        d = (spearman(np.where(aa["etter"], aa["vol_b"], np.nan), aa["fram"])
             - spearman(np.where(aa["etter"], aa["vol_r"], np.nan), aa["fram"]))
        print(f"   {navn:<10}{lam:>8.0f}{int(aa['brudd'].sum()):>8}"
              f"{100 * aa['etter'].mean():>10.0f} %{kom(d):>10}")

print("\n" + "=" * 94)
print("6. DOM")
print("=" * 94)
print(f"   Arkontroll (haleproblemet loest) : {'JA' if ar_ok else 'NEI'}")
print(f"   K1 BOCPD best etter brudd        : {'JA' if k1 else 'NEI'}")
print(f"   K2 begge halvdeler               : {'JA' if k2 else 'NEI'}")
print(f"   K3 utenfor bootstrapen           : {'JA' if k3 else 'NEI'}")
print()
if ar_ok and k1 and k2 and k3:
    print("   DOM: BELAGT, MEN DETTE ER TEST TO AV TO. Den foerste feilet, og")
    print("   et treff paa andre forsoek skal leses deretter. Skal dette brukes,")
    print("   maa det registreres og provest paa data som ikke er brukt her.")
elif ar_ok:
    print("   DOM: IKKE BELAGT. Haleproblemet ble loest, saa testen var til aa")
    print("   tolke, og svaret er likevel nei. To tester er kjoert, begge")
    print("   feilet, og da er det et reelt negativt svar og ikke en tabbe.")
else:
    print("   DOM: IKKE TIL AA TOLKE. Haleproblemet staar, saa K1 betyr lite")
    print("   uansett fortegn.")
