# ---------------------------------------------------------------------------
# sonde_kjor_volregime_storrelse: kan vedvarenhet i volatilitet brukes til
# POSISJONSSTOERRELSE paa raavarer og aksjer?
#
# Frodes bestilling 25.12.2026: «Kan samme modell brukes for vedvarenhet og
# stoerrelse paa raavarer eller aksjer».
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNNEN. Kryptoarbeidet 23. til 25.12.2026 endte negativt for retning,
# men etterlot ett funn: d er 90 % forklart av autokorrelasjon (r = +0,947),
# og de observablene som har STORE skifter er alle retningsloese, mens de som
# baerer retning ligger inne i stoeybaandet. Volum, antall handler og
# volatilitet har ekte VEDVARENDE regimer. De er ubrukelige til retning, men
# kan i prinsippet brukes til stoerrelse: naar man skal vaere liten, ikke
# hvilken vei. Dette er testen av om det holder paa det Frode faktisk eier.
#
# FORSKJELLEN FRA KRYPTO ER HORISONTEN, og den styrer hele designet.
# Syklusbordet leter etter bunner med flere kvartalers horisont. «Stoerrelse»
# betyr da hvor mye som settes inn VED INNGANG, ikke daglig rebalansering.
# Daglig volatilitetsstyring er en annen oevelse med andre kostnader, og den
# testes ikke her.
#
# AT VOLATILITETSSTYRING VIRKER ER IKKE ET NYTT FUNN. Det er alminnelig
# praksis i managed futures og har publisert dekning. Spoersmaalet her er
# ikke om det virker generelt, men om det virker PAA BORDETS EGNE INNGANGER,
# og det er et annet spoersmaal, av grunnen som staar i V3.
#
# KRITERIENE:
#   V1  VEDVARENHET. Lag-1-autokorrelasjonen i log(r^2) skal ligge utenfor
#       det stokkede baandet for et FLERTALL av segmentene.
#   V2  FORUTSIGBARHET. Volatiliteten de siste 12 maanedene skal predikere
#       volatiliteten de NESTE 12, UTEN overlapp mellom vinduene, med
#       korrelasjon utenfor det stokkede baandet. Dette er forutsetningen
#       stoerrelse hviler paa: uten den styrer man stoerrelse etter stoey.
#       Overlappende vinduer er forbudt her, fordi de gir autokorrelasjon ved
#       KONSTRUKSJON. Det var nettopp fellen som ga korrelasjon ac1 = 0,97 i
#       kryptosonden, og den feilen gjentas ikke.
#   V3  KONFLIKTEN. Volatilitetspersentilen ved bordets bunnsonesignaler mot
#       alle andre maaneder. Bordet gaar inn ved KAPITULASJON, og D maaler
#       nedtrekk, saa volatiliteten er trolig HOEY nettopp ved de inngangene
#       bordet finnes for. Er det saa, krymper omvendt volatilitetsstyring
#       systematisk bordets egne signaler, og da motarbeider den strategien.
#   V4  AVVEININGEN. Realavkastning og maksimalt nedtrekk 24 maaneder fram,
#       delt etter volatilitetsterciler ved inngang.
#
#   BESLUTNINGSREGELEN, skrevet foer kjoering: omvendt volatilitetsstyring er
#   forsvarlig BARE hvis hoeyvolatile innganger gir DAARLIGERE eller LIK
#   framtidig avkastning OG stoerre nedtrekk. Gir hoeyvolatile innganger
#   BEDRE avkastning, koster det penger aa krympe der, og svaret er nei
#   uansett hva V1 og V2 viser. Vedvarenhet som finnes er ikke det samme som
#   vedvarenhet som loenner seg.
#
# DATA. Bordets egne maanedsdata, serier/priser_mnd.csv, kolonnen real, 18
# segmenter, opptil 803 maaneder. A og Ad regnes med bordets egne funksjoner,
# kopiert linje for linje fra priser.py: A = (1 - expanding_pct(lr)) * 100 og
# Ad = expanding_pct_detrend(lr), paa lr = log(realpris), MIN_HIST = 60.
# Bunnsone krever at BAADE raa og detrendet A er over 80, som i bordet.
# Aksjer hentes som maanedsbarer fra Yahoo.
#
# TIDSREGLER. Yahoo-maanedsbarer er merket med maanedens START, og maaneden
# som paagaar forkastes. Hentingen bruker period1 og period2, aldri range=max.
# Ingen tidspunkter uten tidssone. Alt som vises er norsk tid. Alt er
# punkt-i-tid: volatiliteten ved inngang anslaas bare paa maaneder FOER
# inngangen, og avkastningen maales fra maaneden ETTER.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import time
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
MIN_HIST = 60
VOL_VINDU, FRAM, SIM = 12, 24, 200
rng = np.random.default_rng(20261225)

AKSJER = {
    "^GSPC": "S&P 500", "^OSEAX": "Oslo Boers", "BHP": "BHP", "RIO": "Rio Tinto",
    "VALE": "Vale", "LIF.TO": "Labrador", "CIA.TO": "Champion", "NHY.OL": "Hydro",
    "AKRBP.OL": "Aker BP", "TGS.OL": "TGS", "MT": "ArcelorMittal", "FCX": "Freeport",
}


# --- bordets egne funksjoner, kopiert linje for linje fra priser.py ---------
def expanding_pct(x):
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        if i + 1 >= MIN_HIST:
            out[i] = (v[: i + 1] <= v[i]).sum() / (i + 1)
    return out


def expanding_pct_detrend(x, minn=60):
    v = np.asarray(x, dtype=float)
    out = np.full(len(v), np.nan)
    for i in range(minn - 1, len(v)):
        y = v[: i + 1]
        t = np.arange(i + 1)
        b, a = np.polyfit(t, y, 1)
        r = y - (a + b * t)
        out[i] = (r <= r[i]).sum() / len(r)
    return (1 - out) * 100
# ---------------------------------------------------------------------------


def yahoo_mnd(sym):
    """Maanedsbarer. Yahoo merker dem med maanedens START, og maaneden som
    paagaar forkastes. period1/period2, aldri range=max."""
    naa = dt.datetime.now(dt.timezone.utc)
    p1 = int(dt.datetime(1970, 1, 2, tzinfo=dt.timezone.utc).timestamp())
    for i in range(4):
        try:
            r = requests.get(
                f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}",
                params={"period1": p1, "period2": int(naa.timestamp()), "interval": "1mo"},
                headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            if r.status_code == 200:
                res = r.json()["chart"]["result"][0]
                ts = res["timestamp"]
                cl = res["indicators"]["adjclose"][0]["adjclose"] if \
                    res["indicators"].get("adjclose") else res["indicators"]["quote"][0]["close"]
                ut = {}
                for t, c in zip(ts, cl):
                    if c is None:
                        continue
                    d = dt.datetime.fromtimestamp(t, dt.timezone.utc)
                    ut[f"{d:%Y-%m}"] = float(c)
                # maaneden som paagaar forkastes
                ut.pop(f"{dt.datetime.now(OSLO):%Y-%m}", None)
                return ut
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.5 * (i + 1))
    return None


def ac1(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(np.corrcoef(x[:-1], x[1:])[0, 1]) if len(x) > 30 else np.nan


def logr2(p):
    r = np.diff(np.log(p))
    gulv = np.percentile(np.abs(r[r != 0]), 1) ** 2 if (r != 0).any() else 1e-12
    return np.log(np.maximum(r ** 2, max(gulv, 1e-14))), r


def maks_nedtrekk(p):
    top = np.maximum.accumulate(p)
    return float(np.min(p / top - 1.0))


naa = dt.datetime.now(OSLO)
print("SONDE: VEDVARENHET I VOLATILITET OG POSISJONSSTOERRELSE")
print(f"{naa:%d.%m.%Y %H:%M} norsk tid. Kriteriene sto i filen foer kjoering.")
print("Raavarer: bordets egne maanedsdata. Aksjer: Yahoo maanedsbarer.\n")

# --- data -------------------------------------------------------------------
RAA = defaultdict(list)
for rad in csv.DictReader(open("serier/priser_mnd.csv", encoding="utf-8")):
    RAA[rad["segment"]].append((rad["t"], float(rad["real"])))
SER = {}
for seg, rows in RAA.items():
    rows.sort()
    SER[seg] = (np.array([x[0] for x in rows]),
                np.array([x[1] for x in rows], float), "raavare")
for sym, navn in AKSJER.items():
    d = yahoo_mnd(sym)
    if d and len(d) > 120:
        k = sorted(d)
        SER[navn] = (np.array(k), np.array([d[x] for x in k], float), "aksje")
    time.sleep(1.0)

print(f"   {sum(1 for v in SER.values() if v[2] == 'raavare')} raavarer, "
      f"{sum(1 for v in SER.values() if v[2] == 'aksje')} aksjer\n")

print("=" * 98)
print("1. V1 VEDVARENHET: har volatiliteten regimer, eller er den stoey?")
print("=" * 98)
print("   Lag-1-autokorrelasjon i log(r^2). Krypto til sammenligning: 0,07 til 0,28\n")
print(f"   {'serie':<16}{'type':<10}{'mnd':>6}{'autokorr':>10}{'stokket 5-95 %':>18}  dom")
V1 = {}
for navn, (t, p, typ) in sorted(SER.items(), key=lambda kv: kv[1][2]):
    lr2, _ = logr2(p)
    a = ac1(lr2)
    sim = [ac1(rng.permutation(lr2)) for _ in range(SIM)]
    lo, hi = np.percentile(sim, [5, 95])
    ute = a < lo or a > hi
    V1[navn] = ute
    print(f"   {navn:<16}{typ:<10}{len(p):>6}{a:>10.2f}{f'{lo:+.2f} til {hi:+.2f}':>18}"
          f"  {'JA' if ute else 'nei'}")
and1 = sum(V1.values())
print(f"\n   V1 (flertall utenfor baandet): {and1} av {len(V1)} "
      f"{'OPPFYLT' if and1 > len(V1) / 2 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 98)
print("2. V2 FORUTSIGBARHET: predikerer siste 12 mnd volatilitet de NESTE 12?")
print("=" * 98)
print("   UTEN overlapp mellom vinduene. Overlapp ville gi autokorrelasjon ved")
print("   konstruksjon, slik korrelasjonsmaalet i kryptosonden fikk 0,97.\n")
print(f"   {'serie':<16}{'type':<10}{'par':>5}{'korr':>8}{'stokket 5-95 %':>18}  dom")
V2 = {}
for navn, (t, p, typ) in sorted(SER.items(), key=lambda kv: kv[1][2]):
    _, r = logr2(p)
    n = len(r) // VOL_VINDU
    if n < 8:
        continue
    bl = np.array([np.std(r[i * VOL_VINDU:(i + 1) * VOL_VINDU]) for i in range(n)])
    bl = np.log(np.maximum(bl, 1e-12))
    k = float(np.corrcoef(bl[:-1], bl[1:])[0, 1])
    sim = [float(np.corrcoef(x[:-1], x[1:])[0, 1]) for x in (rng.permutation(bl) for _ in range(SIM))]
    lo, hi = np.percentile(sim, [5, 95])
    ute = k < lo or k > hi
    V2[navn] = ute
    print(f"   {navn:<16}{typ:<10}{n - 1:>5}{k:>8.2f}{f'{lo:+.2f} til {hi:+.2f}':>18}"
          f"  {'JA' if ute else 'nei'}")
and2 = sum(V2.values())
print(f"\n   V2 (flertall utenfor baandet): {and2} av {len(V2)} "
      f"{'OPPFYLT' if and2 > len(V2) / 2 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 98)
print("3. V3 KONFLIKTEN: er volatiliteten hoey nettopp ved bordets bunnsignaler?")
print("=" * 98)
print("   Bunnsone = BAADE raa A >= 80 OG detrendet A >= 80, som i bordet.")
print("   Volatilitet ved inngang: standardavvik av de 12 maanedene FOER.\n")
print(f"   {'raavare':<16}{'signaler':>9}{'vol ved signal':>16}{'vol ellers':>12}"
      f"{'persentil':>11}")
SIG = {}
pers_alle = []
for navn, (t, p, typ) in SER.items():
    if typ != "raavare":
        continue
    lr = np.log(p)
    A = (1 - expanding_pct(lr)) * 100
    Ad = expanding_pct_detrend(lr)
    r = np.diff(lr)
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])      # bare mnd FOER i
    sig = np.array([bool(np.isfinite(A[i]) and np.isfinite(Ad[i])
                         and A[i] >= 80 and Ad[i] >= 80 and np.isfinite(vol[i]))
                    for i in range(len(p))])
    SIG[navn] = (sig, vol, p, t)
    if sig.sum() < 5:
        print(f"   {navn:<16}{sig.sum():>9}   for faa signaler")
        continue
    g = np.isfinite(vol)
    vs, ve = float(np.mean(vol[sig])), float(np.mean(vol[g & ~sig]))
    pers = float(np.mean(vol[g] <= vs) * 100)
    pers_alle.append(pers)
    print(f"   {navn:<16}{sig.sum():>9}{vs:>16.4f}{ve:>12.4f}{pers:>10.0f} %")
if pers_alle:
    print(f"\n   Snittpersentil for volatiliteten ved bunnsignal: "
          f"{np.mean(pers_alle):.0f} % (50 % = ingen forskjell)")

print("\n" + "=" * 98)
print(f"4. V4 AVVEININGEN: avkastning og nedtrekk {FRAM} mnd fram, etter vol-tercil")
print("=" * 98)
print("   Alle bunnsonesignaler i alle raavarer samlet. Maalt fra maaneden ETTER.\n")
par = []
for navn, (sig, vol, p, t) in SIG.items():
    for i in np.flatnonzero(sig):
        if i + 1 + FRAM <= len(p):
            par.append((vol[i], p[i + 1 + FRAM] / p[i + 1] - 1.0,
                        maks_nedtrekk(p[i + 1: i + 1 + FRAM + 1]), navn))
if len(par) < 30:
    print(f"   For faa observasjoner ({len(par)})")
else:
    v = np.array([x[0] for x in par])
    av = np.array([x[1] for x in par])
    nd = np.array([x[2] for x in par])
    q1, q2 = np.percentile(v, [33.3, 66.7])
    grp = [("lav vol", v <= q1), ("midt", (v > q1) & (v <= q2)), ("hoey vol", v > q2)]
    print(f"   {'tercil':<12}{'n':>5}{'realavkastning 24 mnd':>24}{'maks nedtrekk':>16}")
    res = {}
    for nn, m in grp:
        res[nn] = (float(np.median(av[m])), float(np.median(nd[m])))
        print(f"   {nn:<12}{m.sum():>5}{100 * np.median(av[m]):>23.1f} %"
              f"{100 * np.median(nd[m]):>15.1f} %")
    lav_a, hoy_a = res["lav vol"][0], res["hoey vol"][0]
    lav_d, hoy_d = res["lav vol"][1], res["hoey vol"][1]
    sim = []
    for _ in range(SIM):
        pm = rng.permutation(len(v))
        q = v[pm]
        m1, m3 = q <= q1, q > q2
        if m1.any() and m3.any():
            sim.append(float(np.median(av[m3]) - np.median(av[m1])))
    lo, hi = np.percentile(sim, [5, 95])
    diff = hoy_a - lav_a
    print(f"\n   Hoey minus lav vol, avkastning: {100 * diff:+.1f} %"
          f"   permutasjon 5-95 %: {100 * lo:+.1f} til {100 * hi:+.1f} %"
          f"   {'UTENFOR' if diff < lo or diff > hi else 'innenfor'}")
    print(f"   Hoey minus lav vol, nedtrekk:   {100 * (hoy_d - lav_d):+.1f} %")
    bedre = hoy_a > lav_a
    print(f"\n   BESLUTNINGSREGELEN: hoeyvolatile innganger gir "
          f"{'BEDRE' if bedre else 'daarligere eller lik'} avkastning"
          f" ({100 * hoy_a:+.1f} % mot {100 * lav_a:+.1f} %).")
    print(f"   Omvendt volatilitetsstyring paa bordets innganger: "
          f"{'IKKE FORSVARLIG' if bedre else 'kan forsvares'}.")

print("\n" + "=" * 98)
print("5. DOM")
print("=" * 98)
print(f"   V1 vedvarenhet finnes      : {and1} av {len(V1)}")
print(f"   V2 volatilitet forutsigbar : {and2} av {len(V2)}")
print()
print("   FORBEHOLD:")
print("   - At volatilitetsstyring virker generelt er ikke nytt og ikke maalt")
print("     her. Maalt er om det virker paa BORDETS egne innganger.")
print("   - Maanedsdata og 24 maaneders horisont gir faa uavhengige")
print("     observasjoner. Signalene overlapper i tid mellom raavarer.")
print("   - Aksjene er nominelle fra Yahoo, raavarene er realpris fra bordet.")
print("     V1 og V2 taaler det; de maaler vedvarenhet, ikke nivaa.")
