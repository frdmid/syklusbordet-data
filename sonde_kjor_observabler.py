# ---------------------------------------------------------------------------
# sonde_kjor_observabler: finnes det en observabel i krypto med et STOERRE
# regimeskifte enn driftens 0,8 standardavvik?
#
# DETTE HOERER IKKE TIL SYKLUSBORDET.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# UTGANGSPUNKTET, maalt 25.12.2026:
#   Kryptos TRENDskifter er rundt 0,8 sd per bar (BTC 0,74, ETH 0,79,
#   SOL 0,89). BOCPDs praktiske terskel er rundt 2 sd: 3 sd oppdages paa
#   1 bar i 19 av 20 kjoeringer, 2 sd paa 3 barer i 16 av 20, mens 1,0 og
#   0,8 sd oppdages i 1 av 20. Gapet er grunnen til at fem tester feilet.
#   Det er en grense i signal mot stoey, ikke en svakhet ved detektoren.
#   Konklusjonen var derfor: let etter en OBSERVABEL med stoerre skifte,
#   ikke etter en bedre detektor.
#
# MAALEMETODEN ER IDENTISK MED DEN SOM GA 0,8, slik at tallene kan
# sammenlignes direkte: standardiser observabelen, finn de 60 barene med
# hoeyest snitt og de 60 med lavest, og la d vaere forskjellen i snitt maalt
# i standardavvik. Begge er kirsebaerplukket, akkurat som driftstallet var.
#
# TO KONTROLLER, og uten dem er hele oevelsen verdiloes:
#
#   AUTOKORRELASJON. En observabel som er sterkt autokorrelert faar stor d
#   nesten gratis, fordi naboliggende barer ikke er uavhengige. Da bryter den
#   ogsaa BOCPDs antakelse om uavhengige observasjoner, og en hoey d er da et
#   maaleartefakt og ikke et loefte. Volatilitet og volum ER autokorrelert i
#   alle markeder. Lag-1-autokorrelasjonen rapporteres derfor ved siden av d,
#   og enhver observabel over 0,3 merkes som ikke direkte brukbar.
#
#   STOKKING. Hvis stokkede data gir samme d, maaler d bare observabelens
#   egne haler og ikke regimer. Samme kontroll som felte enkeltmyntene 25.12.
#
# KRITERIENE:
#   O1  d skal overstige 1,5, altsaa klart over driftens 0,8 og i naerheten
#       av detektorens terskel paa 2.
#   O2  d skal ligge utenfor 5 til 95 % av 200 stokkinger.
#   O3  BOCPD skal oppdage det spleisede skiftet innen 20 barer, altsaa innen
#       en tredel av regimets lengde. Driften brukte 22 til 58 barer, eller
#       aldri, av 60.
#   Alle tre maa holde. O1 uten O2 er haler. O1 og O2 uten lav
#   autokorrelasjon er et artefakt.
#
# KANDIDATENE, alle per bar og uten glattevindu der det er mulig:
#   drift              referansen, forventet rundt 0,8
#   log(r^2)           realisert volatilitet
#   Parkinson          log(hoey/lav), en mindre stoeyete volatilitetsmaaler
#   |avkastning|       enkel volatilitetsproxy
#   log volum
#   log antall handler
#   spredning          tverrsnittets standardavvik over myntene
#   bredde             andelen mynter opp
#   korrelasjon        rullende 20 bars snittkorrelasjon, MERKET som vindus-
#                      basert og derfor autokorrelert ved konstruksjon
#
# AVLESNINGEN er P(r <= 5), massen paa «tidlig i et nytt regime». P(r=0) er
# ALGEBRAISK alltid lik hazard-prioren, uansett data, og maaler ingenting.
# Det ble funnet 25.12.2026 og staar i den sondens docstring.
#
# TIDSREGLER. Kraken-barer merkes med STARTEN, siste bar paagaar og forkastes.
# Alt i UTC, alt som vises i norsk tid.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import time
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
LAMBDA, L_REGIME, SIM = 180.0, 60, 200
AC_GRENSE, D_GRENSE, FORS_GRENSE = 0.30, 1.5, 20
UTE = {"USDT", "USDC", "DAI", "PYUSD", "RLUSD", "USDG", "EUR", "GBP", "AUD",
       "CAD", "CHF", "JPY", "EURC", "EURT", "USDS", "TUSD", "USDQ", "USDR"}
rng = np.random.default_rng(20261225)
_lg = np.vectorize(math.lgamma)


def univers(n=26):
    par = requests.get("https://api.kraken.com/0/public/AssetPairs", timeout=60).json()["result"]
    usd = {k: v.get("wsname", "") for k, v in par.items()
           if v.get("quote") in ("ZUSD", "USD") and v.get("status") == "online"}
    tick = requests.get("https://api.kraken.com/0/public/Ticker", timeout=60).json()["result"]
    rader = []
    for k, ws in usd.items():
        base = ws.split("/")[0] if "/" in ws else ""
        if not base or base in UTE or k not in tick:
            continue
        try:
            rader.append((float(tick[k]["v"][1]) * float(tick[k]["c"][0]), k, base))
        except (KeyError, ValueError):
            continue
    rader.sort(reverse=True)
    return [(k, b) for _, k, b in rader[:n]]


def ohlc(par, iv=1440):
    for i in range(4):
        try:
            r = requests.get("https://api.kraken.com/0/public/OHLC",
                             params={"pair": par, "interval": iv}, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if not j.get("error"):
                    nk = [k for k in j["result"] if k != "last"][0]
                    rr = j["result"][nk][:-1]
                    return {int(x[0]): (float(x[2]), float(x[3]), float(x[4]),
                                        float(x[6]), float(x[7])) for x in rr}
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(par)


def bocpd_pr(x, lam=LAMBDA, kort=5):
    """P(r <= kort). P(r=0) er algebraisk lik prioren og maaler ingenting."""
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([0.]), np.array([1.]), np.array([1.]), np.array([1.])
    logR, lengder = np.array([0.]), np.array([0])
    pb = np.zeros(len(x))
    for t in range(len(x)):
        df = 2 * alf
        sk = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / sk
        lp = (_lg((df + 1) / 2) - _lg(df / 2) - .5 * np.log(df * np.pi) - np.log(sk)
              - .5 * (df + 1) * np.log1p(z * z / df))
        ny = np.concatenate([[np.logaddexp.reduce(logR + lp + np.log(H))], logR + lp + np.log1p(-H)])
        ny -= np.logaddexp.reduce(ny)
        mu_n = np.concatenate([[0.], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[1.], kap + 1])
        alf_n = np.concatenate([[1.], alf + .5])
        bet_n = np.concatenate([[1.], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        l_n = np.concatenate([[0], lengder + 1])
        k = ny > (ny.max() - 20)
        k[0] = True
        logR, mu, kap, alf, bet, lengder = ny[k], mu_n[k], kap_n[k], alf_n[k], bet_n[k], l_n[k]
        logR -= np.logaddexp.reduce(logR)
        m = lengder <= kort
        pb[t] = float(np.exp(np.logaddexp.reduce(logR[m]))) if m.any() else 0.
    return pb


def std(x):
    x = np.asarray(x, float)
    g = np.isfinite(x)
    if g.sum() < 30:
        return None
    s = np.std(x[g])
    return (x - np.mean(x[g])) / s if s > 1e-12 else None


def skifte(x, L=L_REGIME):
    """d: forskjell i snitt mellom beste og verste L-bars strekk, maalt i
    STANDARDAVVIK. Observabelen standardiseres derfor foerst, ellers ville d
    vaere i raae enheter og ikke sammenlignbar med driftens 0,8."""
    y = std(x)
    if y is None:
        return None
    y = y[np.isfinite(y)]
    if len(y) < 3 * L:
        return None
    sn = np.array([y[i:i + L].mean() for i in range(len(y) - L)])
    hi, lo = int(np.argmax(sn)), int(np.argmin(sn))
    return abs(sn[hi] - sn[lo]), y[hi:hi + L], y[lo:lo + L]


def ac1(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(np.corrcoef(x[:-1], x[1:])[0, 1]) if len(x) > 30 else np.nan


naa = dt.datetime.now(OSLO)
print(f"SONDE: LETER ETTER OBSERVABEL MED SKIFTE OVER 0,8 SD")
print(f"{naa:%d.%m.%Y %H:%M} norsk tid. Kriteriene sto i filen foer kjoering.")
print("Samme maalemetode som ga 0,8 for drift, saa tallene er sammenlignbare.\n")

U = univers()
print(f"   Univers: {len(U)} mynter")
SER, navn_ok = {}, []
for par, base in U:
    try:
        d = ohlc(par)
        if len(d) > 400:
            SER[base] = d
            navn_ok.append(base)
    except Exception:                                              # noqa: BLE001
        pass
    time.sleep(1.1)
felles = sorted(set.intersection(*[set(v) for v in SER.values()]))
print(f"   {len(SER)} mynter med nok historikk, {len(felles)} felles dagsbarer")
print(f"   {dt.datetime.fromtimestamp(felles[0], dt.timezone.utc):%Y-%m-%d} til "
      f"{dt.datetime.fromtimestamp(felles[-1], dt.timezone.utc):%Y-%m-%d}")

H = np.array([[SER[b][t][0] for t in felles] for b in navn_ok])
L = np.array([[SER[b][t][1] for t in felles] for b in navn_ok])
C = np.array([[SER[b][t][2] for t in felles] for b in navn_ok])
V = np.array([[SER[b][t][3] for t in felles] for b in navn_ok])
N = np.array([[SER[b][t][4] for t in felles] for b in navn_ok])
R = np.log(C[:, 1:] / C[:, :-1])

# ---- kandidatene, per mynt der det gir mening, ellers paa tvers
KAND = {}
for i, b in enumerate(navn_ok[:3]):
    r = R[i]
    KAND[f"drift ({b})"] = r
    KAND[f"log(r^2) ({b})"] = np.log(np.maximum(r ** 2, np.percentile(np.abs(r[r != 0]), 1) ** 2))
    KAND[f"Parkinson ({b})"] = np.log(np.maximum(H[i, 1:] / np.maximum(L[i, 1:], 1e-12), 1 + 1e-9))
    KAND[f"|avkastning| ({b})"] = np.abs(r)
    KAND[f"log volum ({b})"] = np.log(np.maximum(V[i, 1:], 1e-9))
    KAND[f"log handler ({b})"] = np.log(np.maximum(N[i, 1:], 1.0))
KAND["spredning (tverrsnitt)"] = R.std(axis=0)
KAND["bredde (andel opp)"] = (R > 0).mean(axis=0)
korr = np.full(R.shape[1], np.nan)
for t in range(20, R.shape[1]):
    M = np.corrcoef(R[:, t - 20:t])
    iu = np.triu_indices_from(M, 1)
    korr[t] = float(np.nanmean(M[iu]))
KAND["korrelasjon (vindu 20)"] = korr

print("\n" + "=" * 100)
print("1. O1 OG AUTOKORRELASJON: hvor stort er skiftet, og er det ekte eller treghet?")
print("=" * 100)
print(f"   Driftens referanse er 0,8. Detektorens terskel er rundt 2,0.")
print(f"   Autokorrelasjon over {AC_GRENSE} betyr at d er oppblaast av treghet.\n")
print(f"   {'observabel':<26}{'d':>7}{'mot drift':>11}{'autokorr':>10}{'stokket 5-95 %':>18}  dom")
RES = {}
for navn, x in KAND.items():
    sk = skifte(x)
    if sk is None:
        continue
    d, hoy, lav = sk
    a = ac1(x)
    xs = np.asarray(x, float)
    xs = xs[np.isfinite(xs)]
    sim = []
    for _ in range(SIM):
        s2 = skifte(rng.permutation(xs))
        if s2:
            sim.append(s2[0])
    lo, hi = np.percentile(sim, [5, 95]) if sim else (np.nan, np.nan)
    ute = np.isfinite(lo) and (d < lo or d > hi)
    treg = abs(a) > AC_GRENSE
    RES[navn] = (d, a, ute, hoy, lav, treg)
    dom = "TREGHET" if treg else ("lovende" if d > D_GRENSE and ute else "nei")
    print(f"   {navn:<26}{d:>7.2f}{d / 0.8:>10.1f}x{a:>10.2f}"
          f"{f'{lo:.2f} til {hi:.2f}':>18}  {dom}")

print("\n" + "=" * 100)
print(f"2. O3: oppdager BOCPD det spleisede skiftet innen {FORS_GRENSE} barer?")
print("=" * 100)
print(f"   Spleis: {L_REGIME} barer hoeyt regime, saa {L_REGIME} barer lavt.")
print("   Driften brukte 22 til 58 barer, eller aldri, av 60.\n")
print(f"   {'observabel':<26}{'d':>7}{'forsinkelse':>14}{'topp P(r<=5)':>15}  dom")
BEST = []
for navn, (d, a, ute, hoy, lav, treg) in sorted(RES.items(), key=lambda kv: -kv[1][0]):
    # hoy og lav er allerede standardiserte (skifte() standardiserer foerst),
    # saa de spleises direkte. Da er nivaaforskjellen i serien noeyaktig d.
    x = np.concatenate([hoy, lav])
    pb = bocpd_pr(x)
    e = np.flatnonzero(pb[len(hoy):] > 0.5)
    f = int(e[0]) if len(e) else None
    s = f"{f} barer" if f is not None else "oppdages aldri"
    ok = (f is not None and f <= FORS_GRENSE) and d > D_GRENSE and ute and not treg
    if ok:
        BEST.append((navn, d, f))
    print(f"   {navn:<26}{d:>7.2f}{s:>14}{100 * pb[len(hoy):].max():>14.0f} %  "
          f"{'BESTAAR ALT' if ok else ('treghet' if treg else 'nei')}")

print("\n" + "=" * 100)
print("3. DOM")
print("=" * 100)
if BEST:
    print("   Observabler som bestaar O1, O2, O3 OG har lav autokorrelasjon:")
    for navn, d, f in sorted(BEST, key=lambda x: -x[1]):
        print(f"      {navn:<26} d = {d:.2f}, oppdaget paa {f} barer")
else:
    print("   INGEN observabel bestaar alle fire. Se kolonnen for aarsak.")
print()
print("   FORBEHOLD:")
print("   - d er kirsebaerplukket (beste mot verste strekk), akkurat som")
print("     driftens 0,8. Sammenligningen er rettferdig, nivaaet er optimistisk.")
print("   - Korrelasjon bruker et 20-bars vindu og er autokorrelert ved")
print("     KONSTRUKSJON. Den er med som referanse, ikke som kandidat.")
print("   - Volatilitet og volum er autokorrelert i alle markeder. Hoey d der")
print("     er delvis treghet, ikke bare regimer.")
