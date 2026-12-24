# Kontroll av de to beskrivende observasjonene fra sonde_kjor_bocpd_trend.
# KRITERIENE STAAR HER, SKREVET FOER KJOERING.
#
# OBSERVASJON A: BOCPD finner ett trendskifte per 17 til 40 barer paa ALLE
# tidsopploesninger, enda lambda ber om ett per 180. Hvis det ogsaa gjelder
# for stokkede avkastninger, er det en egenskap ved METODEN og ikke ved
# krypto. Kriterium: tettheten i ekte data skal ligge utenfor 5 til 95 % av
# 200 stokkinger. Ellers er "skalainvarians" en illusjon.
#
# OBSERVASJON B: BTCs skifter faller sammen med ETHs og SOLs, mest paa korte
# opploesninger. MEN sammenfall oeker av seg selv naar signalene er tette.
# Kriterium: den observerte andelen skal ligge over sjanseandelen, som regnes
# eksakt av antall signaler og vinduet, og utenfor 95-persentilen av 200
# trekk der ETHs og SOLs signaler legges tilfeldig.

import datetime as dt, math, time
import numpy as np, requests

MYNTER = (("XBTUSD", "Bitcoin"), ("ETHUSD", "Ethereum"), ("SOLUSD", "Solana"))
OPPL = ((60, "1 time"), (240, "4 timer"), (1440, "1 doegn"), (10080, "1 uke"))
LAM, VOL_VINDU, SIM, NAER = 180.0, 20, 200, 3
rng = np.random.default_rng(20261225)
_lg = np.vectorize(math.lgamma)


def kraken(par, iv):
    for i in range(4):
        try:
            r = requests.get("https://api.kraken.com/0/public/OHLC",
                             params={"pair": par, "interval": iv}, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if not j.get("error"):
                    nk = [k for k in j["result"] if k != "last"][0]
                    return np.array([float(x[4]) for x in j["result"][nk][:-1]])
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(par)


def bocpd_map(x, lam):
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([0.0]), np.array([1.0]), np.array([1.0]), np.array([1.0])
    logR = np.array([0.0])
    mr = np.zeros(len(x), int)
    for t in range(len(x)):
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
        mr[t] = np.flatnonzero(k)[int(np.argmax(logR))]
    return mr


def signaler_fra(r):
    z = np.full(len(r), np.nan)
    for i in range(VOL_VINDU, len(r)):
        s = np.std(r[i - VOL_VINDU:i])
        if s > 1e-12:
            z[i] = r[i] / s
    g = np.flatnonzero(np.isfinite(z))
    if len(g) < 60:
        return [], 0
    mr = bocpd_map(z[g[0]:], LAM)
    return [g[0] + i for i in range(1, len(mr)) if mr[i] < mr[i - 1]], len(r)


print(f"KONTROLL AV TRENDSONDENS BESKRIVENDE FUNN")
print(f"{dt.datetime.now(dt.timezone.utc):%d.%m.%Y %H:%M} UTC. Kriteriene sto i filen foer kjoering.\n")

P, SIG = {}, {}
for par, navn in MYNTER:
    for iv, ivn in OPPL:
        try:
            p = kraken(par, iv)
            if len(p) > 100:
                r = np.log(p[1:] / p[:-1])
                P[(navn, ivn)] = r
                SIG[(navn, ivn)] = signaler_fra(r)[0]
        except Exception as e:                                     # noqa: BLE001
            print(f"   {navn} {ivn}: {e}")
        time.sleep(1.2)

print("=" * 90)
print("A. ER REGIMETETTHETEN EN EGENSKAP VED KRYPTO ELLER VED METODEN?")
print("=" * 90)
print(f"   {SIM} stokkinger per serie. Stokking beholder fordelingen og fjerner")
print("   rekkefoelgen. Lambda ber om ett skifte per 180 barer.\n")
print(f"   {'mynt':<10}{'opploesning':<12}{'ekte':>7}{'stokket 5-95 %':>20}  dom")
for (navn, ivn), r in P.items():
    ekte = len(SIG[(navn, ivn)])
    if ekte == 0:
        continue
    sim = []
    for _ in range(SIM):
        s, _n = signaler_fra(rng.permutation(r))
        sim.append(len(s))
    lo, hi = np.percentile(sim, [5, 95])
    ute = ekte < lo or ekte > hi
    print(f"   {navn:<10}{ivn:<12}{ekte:>7}{f'{lo:.0f} til {hi:.0f}':>20}  "
          f"{'UTENFOR' if ute else 'innenfor, altsaa metoden'}")

print("\n" + "=" * 90)
print("B. SAMMENFALL MELLOM MYNTER, MOT SJANSE")
print("=" * 90)
print(f"   Vindu +/- {NAER} barer. Sjanse regnes av antall signaler og seriens lengde.\n")
print(f"   {'opploesning':<12}{'par':<22}{'observert':>11}{'sjanse':>9}{'95-pst':>9}  dom")
for iv, ivn in OPPL:
    b = SIG.get(("Bitcoin", ivn))
    if not b:
        continue
    n = len(P[("Bitcoin", ivn)])
    for annen in ("Ethereum", "Solana"):
        a = SIG.get((annen, ivn))
        if not a:
            continue
        obs = sum(1 for x in b if any(abs(y - x) <= NAER for y in a)) / len(b)
        sjanse = 1 - (1 - (2 * NAER + 1) / n) ** len(a)
        sim = []
        for _ in range(SIM):
            t = rng.choice(n, size=len(a), replace=False)
            sim.append(sum(1 for x in b if np.any(np.abs(t - x) <= NAER)) / len(b))
        p95 = float(np.percentile(sim, 95))
        print(f"   {ivn:<12}{'BTC mot ' + annen:<22}{100 * obs:>10.0f} %{100 * sjanse:>8.0f} %"
              f"{100 * p95:>8.0f} %  {'UTENFOR' if obs > p95 else 'innenfor'}")
