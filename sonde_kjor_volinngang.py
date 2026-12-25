# ---------------------------------------------------------------------------
# sonde_kjor_volinngang: predikerer VOLATILITETEN VED INNGANG den framtidige
# avkastningen paa bordets bunnsonesignaler?
#
# Frodes bestilling 25.12.2026: «Skriv sonden», etter at
# sonde_kjor_volregime_storrelse samme dag fant en effekt som ikke overlevde
# en tidsklynget kontroll.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# ÆRLIGHETEN FOERST, for den styrer hele designet. Sonden 25.12 kl. 13:15
# maalte dette paa RAAVARENE i hele utvalget og fikk +35,5 %, som krympet til
# +17,5 % innad i hver raavare, med et aarsblokk-baand paa -0,1 til +32,1 %
# som inneholdt null. **Jeg har altsaa allerede sett raavarepanelet i fullt
# utvalg.** Det kan derfor ikke brukes til aa BEKREFTE hypotesen: en ny test
# paa de samme dataene er samme titt en gang til. Denne sonden stiller
# hypotesen opp paa forhaand og proever den paa data som IKKE er brukt.
#
# HYPOTESEN, retningen bestemt paa forhaand:
#   H: Innad i hver serie henger volatiliteten ved inngang POSITIVT sammen
#      med realavkastningen 24 maaneder fram, blant bunnsonesignalene.
#   Retningen er spesifisert, saa proevingen er ENSIDIG.
#
# TESTENE, i rekkefoelge etter hvor mye de er verdt:
#   T1  HOLDOUT I AKTIVA, og dette er primaertesten. De 11 til 25 aksjene ble
#       ALDRI brukt i V4-analysen 25.12. A og Ad regnes paa dem med bordets
#       egne funksjoner, paa KPI-deflatert realpris, akkurat som paa
#       raavarene. Dette er et ekte holdout for hypotesen.
#   T2  HOLDOUT I TID. Raavarene deles ved medianen av signaldatoene. Den
#       foerste halvdelen er i praksis det som skapte hypotesen; den ANDRE
#       halvdelen er proeven.
#   T3  HELE RAAVAREPANELET. Tas med som ANSLAG PAA EFFEKTENS STOERRELSE, og
#       uttrykkelig IKKE som uavhengig bevis.
#   T4  STYRKE. Med det effektive antallet uavhengige observasjoner: hvor
#       stor sammenheng KAN i det hele tatt oppdages? Dette leses FOER noen
#       nullresultat tolkes. Er sonden for svak, er et nullresultat ikke
#       bevis for at effekten mangler, og det skal da staa i dommen.
#   T5  BESLUTNINGEN, etter Frodes egen regel «maal om det endrer en
#       beslutning foerst». Hadde han bare tatt signalene i oeverste halvdel
#       av volatilitet innad i serien: hvor mye endres medianavkastningen, og
#       hvor mange handler mister han?
#
# MAALET er Spearmans rangkorrelasjon mellom volatilitetsrangen ved inngang
# og avkastningen 24 mnd fram, regnet INNAD i hver serie og slaatt sammen.
# Ingen tercilkutt: de inviterer til fisking, og tercilene er alt brukt.
#
# NULLHYPOTESEN er SIRKULAER TIDSFORSKYVNING av volatilitetsserien innad i
# hver serie. Den beholder autokorrelasjonen i BEGGE seriene og oedelegger
# bare samstillingen mellom dem. Det er riktig null her, fordi baade
# volatilitet og avkastning er tidsklynget, og en vanlig stokking ville gitt
# et altfor smalt baand. Nettopp det feilet i sonden 25.12, der den foerste
# permutasjonen ga -9,1 til +9,2 % mens aarsblokkene ga -0,1 til +32,1 %.
#
# KRITERIENE:
#   K1  T1, aksjeholdout: rho skal vaere POSITIV og over 95-persentilen i
#       nullfordelingen.
#   K2  T2, tidsholdout andre halvdel: rho skal vaere POSITIV og over
#       95-persentilen.
#   K3  T5, beslutningen: medianavkastningen skal endres med minst 5
#       prosentpoeng, ellers er effekten ikke verdt aa handle paa uansett.
#
#   DOMMEN, skrevet paa forhaand:
#     K1 OG K2 -> effekten er ekte nok til aa bygge paa. Neste steg er en
#                 Challenger etter bordets vanlige regler, ikke en endring.
#     EN av to -> et spor som trenger mer data. Ingen handling.
#     INGEN    -> lukket. Tas ikke opp igjen uten NYE data, med mindre T4
#                 viser at sonden var for svak til aa avgjoere det.
#
# DATA. Raavarer: bordets serier/priser_mnd.csv, kolonnen real. Aksjer:
# maanedsbarer fra Yahoo, deflatert med cpi_kopi.csv. A og Ad med bordets
# egne funksjoner kopiert linje for linje fra priser.py, MIN_HIST = 60.
# Bunnsone krever BAADE raa A >= 80 OG detrendet A >= 80, som i bordet.
#
# FORBEHOLD SOM STAAR UANSETT UTFALL: aksjer i realpris er en UTVIDELSE av
# bordets metode, ikke bordets metode. Aksjer stiger i realpris over tid, saa
# raa A er streng paa dem. Det kan gi faa signaler, og da er T1 svak. Det
# maales i T4 og rapporteres.
#
# TIDSREGLER. Yahoo-maanedsbarer er merket med maanedens START, og maaneden
# som paagaar forkastes. period1 og period2, aldri range=max. Ingen
# tidspunkter uten tidssone. Alt som vises er norsk tid. Alt punkt-i-tid:
# volatiliteten bruker bare maaneder FOER inngangen, avkastningen maales fra
# maaneden ETTER.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import time
from collections import defaultdict
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
MIN_HIST, VOL_VINDU, FRAM, SIM = 60, 12, 24, 2000
MIN_SIG = 9                      # minst saa mange signaler for aa telle med
rng = np.random.default_rng(20261225)

AKSJER = {
    "^GSPC": "S&P 500", "XOM": "Exxon", "CVX": "Chevron", "COP": "ConocoPhillips",
    "BHP": "BHP", "RIO": "Rio Tinto", "VALE": "Vale", "FCX": "Freeport",
    "NEM": "Newmont", "AA": "Alcoa", "MT": "ArcelorMittal", "SCCO": "Southern Copper",
    "TECK": "Teck", "AEM": "Agnico", "GOLD": "Barrick", "LIF.TO": "Labrador",
    "CIA.TO": "Champion", "SU": "Suncor", "CNQ": "Canadian Natural",
    "NHY.OL": "Hydro", "EQNR.OL": "Equinor", "TGS.OL": "TGS", "AKRBP.OL": "Aker BP",
    "YAR.OL": "Yara", "SUBC.OL": "Subsea 7", "DVN": "Devon", "HAL": "Halliburton",
    "SLB": "SLB", "MOS": "Mosaic", "NUE": "Nucor",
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
    """Maanedsbarer. Yahoo merker dem med maanedens START. Maaneden som
    paagaar forkastes. period1/period2, aldri range=max."""
    naa = dt.datetime.now(dt.timezone.utc)
    p1 = int(dt.datetime(1970, 1, 2, tzinfo=dt.timezone.utc).timestamp())
    for i in range(3):
        try:
            r = requests.get(
                f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}",
                params={"period1": p1, "period2": int(naa.timestamp()), "interval": "1mo"},
                headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            if r.status_code == 200:
                res = r.json()["chart"]["result"][0]
                ind = res["indicators"]
                cl = ind["adjclose"][0]["adjclose"] if ind.get("adjclose") else ind["quote"][0]["close"]
                ut = {}
                for t, c in zip(res["timestamp"], cl):
                    if c is not None:
                        ut[f"{dt.datetime.fromtimestamp(t, dt.timezone.utc):%Y-%m}"] = float(c)
                ut.pop(f"{dt.datetime.now(OSLO):%Y-%m}", None)
                return ut
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.5 * (i + 1))
    return None


def signaler(t, p):
    """Bordets bunnsone: BAADE raa A >= 80 OG detrendet A >= 80.
    Returnerer (indekser, volatilitet ved inngang, avkastning 24 mnd,
    maanedsmerke). Alt punkt-i-tid."""
    lr = np.log(p)
    A = (1 - expanding_pct(lr)) * 100
    Ad = expanding_pct_detrend(lr)
    r = np.diff(lr)
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])      # bare mnd FOER i
    ut = []
    for i in range(len(p)):
        if (np.isfinite(A[i]) and np.isfinite(Ad[i]) and A[i] >= 80 and Ad[i] >= 80
                and np.isfinite(vol[i]) and i + 2 + FRAM <= len(p)):
            ut.append((i, vol[i], p[i + 1 + FRAM] / p[i + 1] - 1.0, t[i]))
    return ut


def rang(x):
    x = np.asarray(x, float)
    return x.argsort().argsort() / max(len(x) - 1, 1)


def rho_innad(data, bare=None):
    """Spearman innad i hver serie, slaatt sammen over seriene.
    data: {navn: [(i, vol, avk, mnd), ...]}"""
    rv, ra = [], []
    for navn, s in data.items():
        if bare is not None:
            s = [x for x in s if bare(x)]
        if len(s) < MIN_SIG:
            continue
        rv.append(rang([x[1] for x in s]))
        ra.append(rang([x[2] for x in s]))
    if not rv:
        return np.nan, 0, 0
    a, b = np.concatenate(rv), np.concatenate(ra)
    return float(np.corrcoef(a, b)[0, 1]), len(a), len(rv)


def null_sirkulaer(SER, data, bare=None, sim=SIM):
    """NULL: sirkulaer tidsforskyvning av volatilitetsserien innad i hver
    serie. Beholder autokorrelasjonen i BEGGE seriene, oedelegger bare
    samstillingen. En vanlig stokking gir for smalt baand naar begge er
    tidsklynget."""
    ut = []
    for _ in range(sim):
        falsk = {}
        for navn, s in data.items():
            if bare is not None:
                s = [x for x in s if bare(x)]
            if len(s) < MIN_SIG:
                continue
            n_tot = len(SER[navn][1])
            skift = int(rng.integers(VOL_VINDU + 2, max(VOL_VINDU + 3, n_tot - 1)))
            vols = SER[navn][2]
            falsk[navn] = [(i, vols[(i + skift) % len(vols)], a, m)
                           for (i, _, a, m) in s if np.isfinite(vols[(i + skift) % len(vols)])]
        r, _, _ = rho_innad(falsk)
        if np.isfinite(r):
            ut.append(r)
    return np.array(ut)


def dom(navn, r, nullf, n, k):
    if not np.isfinite(r) or len(nullf) < 50:
        print(f"   {navn:<28}   for lite data (n = {n}, serier = {k})")
        return False
    p95 = float(np.percentile(nullf, 95))
    ok = r > p95
    print(f"   {navn:<28}{r:>8.3f}{p95:>12.3f}{n:>8}{k:>8}   "
          f"{'OVER' if ok else 'under'}")
    return ok


naa = dt.datetime.now(OSLO)
print("SONDE: VOLATILITET VED INNGANG PAA BORDETS BUNNSIGNALER")
print(f"{naa:%d.%m.%Y %H:%M} norsk tid. Kriteriene sto i filen foer kjoering.")
print("Hypotesen og retningen er bestemt paa forhaand. Ensidig proeving.")
print("Raavarepanelet er alt sett i fullt utvalg 25.12, saa T1 og T2 er proeven.\n")

# --- raavarer ---------------------------------------------------------------
RAA = defaultdict(list)
for rad in csv.DictReader(open("serier/priser_mnd.csv", encoding="utf-8")):
    RAA[rad["segment"]].append((rad["t"], float(rad["real"])))
SER_R, SIG_R = {}, {}
for seg, rows in RAA.items():
    rows.sort()
    t = np.array([x[0] for x in rows])
    p = np.array([x[1] for x in rows], float)
    r = np.diff(np.log(p))
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])
    SER_R[seg] = (t, p, vol)
    s = signaler(t, p)
    if len(s) >= MIN_SIG:
        SIG_R[seg] = s

# --- aksjer, deflatert med KPI ----------------------------------------------
KPI = {r["mnd"]: float(r["kpi"]) for r in csv.DictReader(open("cpi_kopi.csv", encoding="utf-8"))}
sistek = KPI[max(KPI)]
SER_A, SIG_A, hentet = {}, {}, 0
for sym, navn in AKSJER.items():
    d = yahoo_mnd(sym)
    time.sleep(0.9)
    if not d:
        continue
    k = sorted(m for m in d if m in KPI)
    if len(k) < MIN_HIST + VOL_VINDU + FRAM + 10:
        continue
    hentet += 1
    t = np.array(k)
    p = np.array([d[m] * (sistek / KPI[m]) for m in k], float)      # realpris
    r = np.diff(np.log(p))
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])
    SER_A[navn] = (t, p, vol)
    s = signaler(t, p)
    if len(s) >= MIN_SIG:
        SIG_A[navn] = s

print(f"   Raavarer: {len(SIG_R)} av {len(SER_R)} med minst {MIN_SIG} signaler, "
      f"{sum(len(v) for v in SIG_R.values())} signaler")
print(f"   Aksjer:   {len(SIG_A)} av {hentet} med minst {MIN_SIG} signaler, "
      f"{sum(len(v) for v in SIG_A.values())} signaler")

HODE = f"\n   {'test':<28}{'rho':>8}{'null 95 %':>12}{'n':>8}{'serier':>8}   dom"

print("\n" + "=" * 94)
print("1. T1 PRIMAERTEST: AKSJENE, som aldri ble brukt i V4-analysen 25.12")
print("=" * 94)
print("   Ekte holdout for hypotesen. Realpris, bordets A og Ad, samme regel.")
print(HODE)
if SIG_A:
    r1, n1, k1 = rho_innad(SIG_A)
    nf1 = null_sirkulaer(SER_A, SIG_A)
    K1 = dom("T1 aksjer (holdout)", r1, nf1, n1, k1)
else:
    print("   Ingen aksjeserie fikk nok bunnsonesignaler.")
    K1, n1, k1 = False, 0, 0

print("\n" + "=" * 94)
print("2. T2 HOLDOUT I TID: raavarenes ANDRE halvdel")
print("=" * 94)
alle_mnd = sorted(x[3] for s in SIG_R.values() for x in s)
delpunkt = alle_mnd[len(alle_mnd) // 2] if alle_mnd else "1990-01"
print(f"   Delt ved medianen av signaldatoene: {delpunkt}.")
print("   Foerste halvdel skapte i praksis hypotesen. Andre halvdel er proeven.")
print(HODE)
r2a, n2a, k2a = rho_innad(SIG_R, bare=lambda x: x[3] < delpunkt)
nf2a = null_sirkulaer(SER_R, SIG_R, bare=lambda x: x[3] < delpunkt)
dom(f"T2a foer {delpunkt} (ikke proeve)", r2a, nf2a, n2a, k2a)
r2, n2, k2 = rho_innad(SIG_R, bare=lambda x: x[3] >= delpunkt)
nf2 = null_sirkulaer(SER_R, SIG_R, bare=lambda x: x[3] >= delpunkt)
K2 = dom(f"T2b fra {delpunkt} (PROEVEN)", r2, nf2, n2, k2)

print("\n" + "=" * 94)
print("3. T3 HELE RAAVAREPANELET: anslag paa stoerrelse, IKKE uavhengig bevis")
print("=" * 94)
print(HODE)
r3, n3, k3 = rho_innad(SIG_R)
nf3 = null_sirkulaer(SER_R, SIG_R)
dom("T3 raavarer (sett foer)", r3, nf3, n3, k3)
if len(nf3) > 50:
    print(f"\n   Bredden paa nullfordelingen: 5-95 % = "
          f"{np.percentile(nf3, 5):+.3f} til {np.percentile(nf3, 95):+.3f}")
    print("   Sammenlign med en vanlig stokking, som ville gitt et langt")
    print("   smalere baand. Forskjellen ER tidsklyngingen.")

print("\n" + "=" * 94)
print("4. T4 STYRKE: hva KAN denne sonden i det hele tatt oppdage?")
print("=" * 94)
uav_r = len({(nv, x[3][:4]) for nv, s in SIG_R.items() for x in s})
uav_a = len({(nv, x[3][:4]) for nv, s in SIG_A.items() for x in s})
print(f"   Raavarer: {sum(len(v) for v in SIG_R.values())} signalmaaneder, men bare "
      f"{uav_r} unike serie-aar-par.")
print(f"   Aksjer:   {sum(len(v) for v in SIG_A.values())} signalmaaneder, men bare "
      f"{uav_a} unike serie-aar-par.")
print("   Med 24 maaneders horisont overlapper nabomaaneder nesten helt, saa")
print("   det effektive antallet ligger naermere serie-aar-parene.")
for navn, nf, uav in (("aksjer", nf1 if SIG_A else np.array([]), uav_a),
                      ("raavarer, andre halvdel", nf2, uav_r // 2)):
    if len(nf) > 50:
        p95 = float(np.percentile(nf, 95))
        print(f"   {navn:<26} minste rho som kan skilles fra null: {p95:+.3f}")
print("   Et nullresultat under denne terskelen er IKKE bevis for at")
print("   effekten mangler, bare at sonden ikke kan avgjoere den.")

print("\n" + "=" * 94)
print("5. T5 BESLUTNINGEN: endrer det noe aa droppe de rolige inngangene?")
print("=" * 94)
print("   Frodes regel: maal om det endrer en beslutning foerst.")
print("   Regel: ta bare signaler i OEVERSTE halvdel av volatilitet innad i serien.\n")
for merke, SIG in (("raavarer", SIG_R), ("aksjer", SIG_A)):
    if not SIG:
        continue
    alle, valgt = [], []
    for navn, s in SIG.items():
        if len(s) < MIN_SIG:
            continue
        rv = rang([x[1] for x in s])
        for j, x in enumerate(s):
            alle.append(x[2])
            if rv[j] > 0.5:
                valgt.append(x[2])
    if not valgt:
        continue
    ma, mv = 100 * float(np.median(alle)), 100 * float(np.median(valgt))
    print(f"   {merke}:")
    print(f"      alle signaler      n = {len(alle):>5}   median 24 mnd = {ma:>7.1f} %")
    print(f"      bare hoey vol      n = {len(valgt):>5}   median 24 mnd = {mv:>7.1f} %")
    print(f"      endring {mv - ma:+.1f} prosentpoeng, mister "
          f"{len(alle) - len(valgt)} handler ({100 * (1 - len(valgt) / len(alle)):.0f} %)")
    if merke == "raavarer":
        K3 = abs(mv - ma) >= 5.0
        print(f"      K3 (minst 5 prosentpoeng): {'OPPFYLT' if K3 else 'IKKE OPPFYLT'}")
    print()

print("=" * 94)
print("6. DOM")
print("=" * 94)
K3 = locals().get("K3", False)
print(f"   K1 aksjeholdout over null : {'JA' if K1 else 'NEI'}")
print(f"   K2 tidsholdout over null  : {'JA' if K2 else 'NEI'}")
print(f"   K3 endrer beslutningen    : {'JA' if K3 else 'NEI'}")
print()
if K1 and K2:
    print("   DOM: effekten holder i BEGGE holdoutene. Neste steg er en")
    print("   Challenger etter bordets vanlige regler, ikke en endring av")
    print("   Championen.")
elif K1 or K2:
    print("   DOM: ett av to holdout. Et SPOR som trenger mer data.")
    print("   Ingen handling naa.")
else:
    print("   DOM: ingen av holdoutene bestaar. Spoersmaalet lukkes, MED")
    print("   mindre T4 viser at sonden var for svak til aa avgjoere det.")
    print("   Les T4 foer dette leses som at effekten ikke finnes.")
print()
print("   FORBEHOLD:")
print("   - Aksjer i realpris er en UTVIDELSE av bordets metode. Aksjer")
print("     stiger i realpris, saa raa A er streng paa dem.")
print("   - T3 er ikke uavhengig bevis: de dataene er sett foer.")
print("   - Nullen er sirkulaer forskyvning, som beholder tidsklyngingen.")
print("     Et smalere baand fra vanlig stokking ville vaert for optimistisk.")
