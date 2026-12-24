# ---------------------------------------------------------------------------
# sonde_kjor_bocpd_krypto: har BOCPD en maalbar nytte paa crypto?
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNN. 23.12.2026 ble BOCPD testet i Syklusbordets Ad og var DAARLIGST av
# fem regler (gruppekorrelasjon +0,151 mot dagens +0,208). Grunnen er laererik:
# Ad maaler avstand til en LANG forankring, og BOCPD nullstiller nettopp den
# forankringen ved hvert brudd. Metningen i Ad og signalet i Ad er samme
# fenomen, saa aa fjerne metningen kostet prediktiv kraft.
#
# DEN SAMME MEKANISMEN SIER HVOR BOCPD BURDE VIRKE: ikke der du vil maale
# avstand til en lang historie, men der du vil vite om PARAMETERNE DINE ER
# UTDATERTE. Og paa den syntetiske kontrollen 23.12 fant BOCPD et
# volatilitetsskifte fra 1 til 6 % paa 5 barer, mens et nivaaskifte under ett
# standardavvik tok 13. Styrken er volatilitet, ikke retning.
#
# HVORFOR CRYPTO. Fire ting passer:
#   1) 24/7 uten helge- eller helligdagshull, saa BOCPDs geometriske prior paa
#      regimelengde faktisk gjelder; aksjer og raavarer har kalenderhull.
#   2) Volatilitetsregimene skifter brutalt og stort, som er det BOCPD fanger.
#   3) Daglige data gir tusenvis av observasjoner, saa loeplengder blir
#      statistisk meningsfulle. Bordets maanedsserier gir noen hundre.
#   4) Nattsignaler bruker allerede en Hyperliquid-perp som SIGNALKILDE. Det
#      handles ikke perper: perpens nattbevegelse er varselet, og handelen skjer
#      i aksjen den styrer (xyz:DRAM styrer DRAM.DE, NOD.OL og AQ.ST;
#      xyz:BRENTOIL styrer TGS.OL). Alle fire signalene bruker FASTE terskler
#      (1,0 / 3,0 / 1,6 / 0,5 %). Det er signalKILDEN som maa krysse terskelen,
#      og en fast terskel paa en 24/7-kilde betyr noe helt annet i et rolig enn
#      i et uroelig volatilitetsregime. Nettopp derfor er dette relevant.
#
# HYPOTESEN, spisset til mekanismen og ikke til "virker BOCPD":
# Rullende volatilitet over 20 dager er en STERK referanse og vanskelig aa slaa
# generelt. Men rett ETTER et regimeskifte er den forurenset av 20 dager med
# det GAMLE regimet, mens BOCPD bruker bare data etter bruddet. Nytten skal
# derfor vaere konsentrert i dagene etter et brudd, ikke jevnt utover.
#
# KRITERIER, satt foer kjoering:
#   K1  I dagene innenfor 20 etter et oppdaget brudd skal BOCPDs
#       volatilitetsanslag ha HOEYERE rangkorrelasjon med faktisk realisert
#       volatilitet 20 dager fram enn rullende 20-dagers volatilitet har.
#       Maalt paa BAADE BTC og ETH.
#   K2  Forbedringen skal staa i begge halvdeler av historikken.
#   K3  Forbedringen skal ligge UTENFOR 5 til 95 % av 300 blokk-bootstrap.
#   Og en ARKONTROLL: utenfor bruddvinduet skal forbedringen vaere liten. Er
#   den like stor overalt, maaler vi ikke mekanismen vi tror.
#
# SEKUNDAERT, med forventning om at det FEILER: predikerer loeplengden RETNING
# (avkastning 20 dager fram)? Tas med fordi et negativt svar er like nyttig,
# og fordi det er fristende aa tro det.
#
# LAMBDA (hazard) SKAL IKKE TILPASSES. Den settes a priori til 180 dager, og
# resultatet vises ogsaa for 90 og 365 for aa vise at det ikke er et valg.
# Avhenger svaret sterkt av lambda, er det samme sykdom som K-foelsomheten i
# den regimeforankrede Ad-varianten (gull: 8 brudd ved K 2,5, null ved 3,0).
#
# TIDSFORUTSETNINGER (skillen tid-i-finans): crypto handles 24/7 og Yahoos
# daglige BTC-USD-barer er UTC. range=max er IKKE brukt med 1d: det gir feil
# opploesning. period1/period2 brukes. Ingen tidssonekonvertering trengs for
# selve serien, men alle klokkeslett som vises staar i norsk tid.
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


def bocpd(x, lam, mu0=0.0, kappa0=1.0, alfa0=1.0, beta0=1e-4):
    """BOCPD med Normal-Gamma, altsaa UKJENT snitt OG varians.

    Returnerer (map_loeplengde, p_brudd, vol_anslag). vol_anslag er det
    forventede standardavviket under den mest sannsynlige loeplengden, altsaa
    anslaget som bruker BARE data etter siste brudd.

    Alt i logrom. Gammakonstantene MAA vaere med: frihetsgradene er 2*alfa og
    vokser med loeplengden, saa de forkortes IKKE bort mellom loeplengder. Det
    var feilen i foerste utkast 23.12.2026.
    """
    n = len(x)
    H = 1.0 / lam
    # sufficient statistics per loeplengde
    mu, kap, alf, bet = np.array([mu0]), np.array([kappa0]), np.array([alfa0]), np.array([beta0])
    logR = np.array([0.0])                       # log P(r_t | x_1:t), normalisert
    map_r = np.zeros(n, int)
    p_br = np.zeros(n)
    vol = np.full(n, np.nan)
    for t in range(n):
        # prediktiv: Student-t med df = 2*alfa, skala = sqrt(bet*(kap+1)/(alf*kap))
        df = 2 * alf
        skala = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / skala
        logp = (_lgamma((df + 1) / 2) - _lgamma(df / 2) - 0.5 * np.log(df * np.pi)
                - np.log(skala) - 0.5 * (df + 1) * np.log1p(z * z / df))
        # vekst og brudd
        log_vekst = logR + logp + np.log1p(-H)
        log_brudd = np.logaddexp.reduce(logR + logp + np.log(H))
        ny = np.concatenate([[log_brudd], log_vekst])
        ny -= np.logaddexp.reduce(ny)
        # oppdater statistikk (indeks 0 er en fersk loeplengde)
        mu_n = np.concatenate([[mu0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[kappa0], kap + 1])
        alf_n = np.concatenate([[alfa0], alf + 0.5])
        bet_n = np.concatenate([[beta0], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        # beskjaering: hold de loeplengdene som baerer massen
        behold = ny > (ny.max() - 20)
        behold[0] = True
        logR, mu, kap, alf, bet = ny[behold], mu_n[behold], kap_n[behold], alf_n[behold], bet_n[behold]
        logR -= np.logaddexp.reduce(logR)
        i = int(np.argmax(logR))
        idx = np.flatnonzero(behold)
        map_r[t] = idx[i]
        p_br[t] = float(np.exp(ny[0]))
        # forventet varians under MAP-loeplengden: beta/(alfa-1), alfa>1
        a, b = alf[i], bet[i]
        vol[t] = math.sqrt(b / (a - 1)) if a > 1 else np.nan
    return map_r, p_br, vol


def spearman(a, b):
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 30:
        return np.nan
    ra = pd.Series(a[m]).rank().values
    rb = pd.Series(b[m]).rank().values
    return float(np.corrcoef(ra, rb)[0, 1])


def kom(x, d=3):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: BOCPD PAA CRYPTO, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Lambda er satt a priori, ikke tilpasset.\n")

serier = {}
for sym, navn in (("BTC-USD", "Bitcoin"), ("ETH-USD", "Ethereum")):
    try:
        s = hent(sym)
        serier[navn] = s
        print(f"   {navn:<10} {len(s)} dagsbarer, {s.index[0]} til {s.index[-1]}")
    except Exception as e:                                        # noqa: BLE001
        print(f"   {navn:<10} IKKE HENTET: {e}")

if not serier:
    raise SystemExit("ingen serier hentet")


def analyser(s, lam):
    r = np.log(s.values[1:] / s.values[:-1])
    datoer = s.index[1:]
    map_r, p_br, vol_b = bocpd(r, lam)
    n = len(r)
    # rullende 20-dagers volatilitet, kausal
    ser = pd.Series(r)
    vol_r = ser.rolling(VINDU).std().values
    # faktisk realisert volatilitet 20 dager FRAM
    fram = np.full(n, np.nan)
    for i in range(n - FRAM):
        fram[i] = np.std(r[i + 1: i + 1 + FRAM])
    # dager innenfor BRUDD_VINDU etter et oppdaget brudd (MAP-loeplengden falt)
    brudd = np.zeros(n, bool)
    brudd[1:] = map_r[1:] < map_r[:-1]
    etter = np.zeros(n, bool)
    for i in np.flatnonzero(brudd):
        etter[i: i + BRUDD_VINDU] = True
    return dict(r=r, datoer=datoer, map_r=map_r, p_br=p_br, vol_b=vol_b,
                vol_r=vol_r, fram=fram, brudd=brudd, etter=etter)


print("\n" + "=" * 94)
print(f"1. FINNER DEN KJENTE REGIMESKIFTER? (lambda {LAMBDA:.0f} dager)")
print("=" * 94)
A = {navn: analyser(s, LAMBDA) for navn, s in serier.items()}
for navn, a in A.items():
    b = np.flatnonzero(a["brudd"])
    print(f"\n   {navn}: {len(b)} brudd oppdaget, altsaa ett per "
          f"{len(a['r']) / max(1, len(b)):.0f}. dag".replace(".", ","))
    print("   De ti bruddene med hoeyest bruddsannsynlighet:")
    topp = sorted(b, key=lambda i: -a["p_br"][i])[:10]
    for i in sorted(topp):
        v20 = np.std(a["r"][max(0, i - 20):i]) * math.sqrt(365) * 100
        v20e = np.std(a["r"][i:i + 20]) * math.sqrt(365) * 100
        print(f"      {a['datoer'][i]}  P(brudd) {a['p_br'][i]:.2f}   "
              f"vol foer {v20:>5.0f} %  etter {v20e:>5.0f} %".replace(".", ","))

print("\n" + "=" * 94)
print("2. HOVEDKRITERIET: slaar BOCPD rullende vol RETT ETTER et brudd?")
print("=" * 94)
print(f"   Rangkorrelasjon mot faktisk volatilitet {FRAM} dager fram.\n")
print(f"   {'marked':<10}{'utvalg':<22}{'dager':>7}{'BOCPD':>9}{'rullende':>10}{'diff':>9}")
diffs = {}
for navn, a in A.items():
    for merke, maske in (("etter brudd", a["etter"]), ("ellers", ~a["etter"])):
        c_b = spearman(np.where(maske, a["vol_b"], np.nan), a["fram"])
        c_r = spearman(np.where(maske, a["vol_r"], np.nan), a["fram"])
        d = c_b - c_r
        if merke == "etter brudd":
            diffs[navn] = d
        print(f"   {navn:<10}{merke:<22}{int(maske.sum()):>7}{kom(c_b):>9}{kom(c_r):>10}{kom(d):>9}")

k1 = all(v > 0 for v in diffs.values())
print(f"\n   K1 (BOCPD best etter brudd i BEGGE markeder): "
      f"{'OPPFYLT' if k1 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print("3. K2: staar det i begge halvdeler?")
print("=" * 94)
print(f"   {'marked':<10}{'halvdel':<14}{'dager':>7}{'BOCPD':>9}{'rullende':>10}{'diff':>9}")
k2_ok = {}
for navn, a in A.items():
    n = len(a["r"]); h = n // 2
    ut = []
    for merke, sl in (("foerste", slice(0, h)), ("andre", slice(h, None))):
        m = np.zeros(n, bool); m[sl] = True; m &= a["etter"]
        c_b = spearman(np.where(m, a["vol_b"], np.nan), a["fram"])
        c_r = spearman(np.where(m, a["vol_r"], np.nan), a["fram"])
        ut.append(c_b - c_r)
        print(f"   {navn:<10}{merke:<14}{int(m.sum()):>7}{kom(c_b):>9}{kom(c_r):>10}{kom(c_b - c_r):>9}")
    k2_ok[navn] = all(np.isfinite(x) and x > 0 for x in ut)
k2 = all(k2_ok.values())
print(f"\n   K2: {'OPPFYLT' if k2 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print(f"4. K3: blokk-bootstrap, {SIM} trekk med {BLOKK}-dagers blokker")
print("=" * 94)
k3_ok = {}
for navn, s in serier.items():
    r = np.log(s.values[1:] / s.values[:-1])
    sim = []
    for _ in range(SIM):
        nb = int(np.ceil(len(r) / BLOKK))
        st = rng.integers(0, max(1, len(r) - BLOKK), nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        ss = pd.Series(np.exp(np.cumsum(np.concatenate([[0.0], r0]))),
                       index=pd.RangeIndex(len(r0) + 1))
        aa = analyser(ss, LAMBDA)
        c_b = spearman(np.where(aa["etter"], aa["vol_b"], np.nan), aa["fram"])
        c_r = spearman(np.where(aa["etter"], aa["vol_r"], np.nan), aa["fram"])
        if np.isfinite(c_b) and np.isfinite(c_r):
            sim.append(c_b - c_r)
    sim = np.array(sim)
    lo, hi = np.percentile(sim, [5, 95])
    ute = diffs[navn] < lo or diffs[navn] > hi
    k3_ok[navn] = ute
    print(f"   {navn:<10} ekte {kom(diffs[navn])}, bootstrap {kom(float(lo))} til "
          f"{kom(float(hi))} (median {kom(float(np.median(sim)))}, n={len(sim)})"
          f"   {'UTENFOR' if ute else 'innenfor'}")
k3 = all(k3_ok.values())
print(f"\n   K3: {'OPPFYLT' if k3 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 94)
print("5. ER SVARET AVHENGIG AV LAMBDA?")
print("=" * 94)
print(f"   {'marked':<10}{'lambda':>8}{'brudd':>8}{'diff etter brudd':>20}")
for navn, s in serier.items():
    for lam in (LAMBDA_ALT[0], LAMBDA, LAMBDA_ALT[1]):
        aa = analyser(s, lam)
        c_b = spearman(np.where(aa["etter"], aa["vol_b"], np.nan), aa["fram"])
        c_r = spearman(np.where(aa["etter"], aa["vol_r"], np.nan), aa["fram"])
        print(f"   {navn:<10}{lam:>8.0f}{int(aa['brudd'].sum()):>8}{kom(c_b - c_r):>20}")

print("\n" + "=" * 94)
print("6. SEKUNDAERT, med forventning om at det feiler: predikerer den RETNING?")
print("=" * 94)
print(f"   {'marked':<10}{'loeplengde mot avkastning 20 d fram':<40}{'korrelasjon':>12}")
for navn, a in A.items():
    avk = np.full(len(a["r"]), np.nan)
    for i in range(len(a["r"]) - FRAM):
        avk[i] = np.sum(a["r"][i + 1: i + 1 + FRAM])
    print(f"   {navn:<10}{'MAP-loeplengde':<40}{kom(spearman(a['map_r'].astype(float), avk)):>12}")

print("\n" + "=" * 94)
print("7. DOM")
print("=" * 94)
print(f"   K1 BOCPD best etter brudd, begge markeder : {'JA' if k1 else 'NEI'}")
print(f"   K2 staar i begge halvdeler                : {'JA' if k2 else 'NEI'}")
print(f"   K3 utenfor bootstrapen                    : {'JA' if k3 else 'NEI'}")
print()
if k1 and k2 and k3:
    print("   DOM: BOCPD HAR EN MAALBAR NYTTE paa crypto, og den ligger der")
    print("   mekanismen sa: i volatilitet rett etter et regimeskifte, ikke i")
    print("   retning og ikke jevnt utover. Det er et RISIKOVERKTOEY, altsaa")
    print("   stoerrelse og terskler, ikke et inngangssignal.")
else:
    print("   DOM: IKKE BELAGT etter kriteriene som sto foer kjoering. Se")
    print("   tallene over for hvilket ledd som sviktet.")
