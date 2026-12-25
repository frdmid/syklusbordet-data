# ---------------------------------------------------------------------------
# sonde_kjor_volinngang2: utvidet aksjeunivers, for aa faa nok styrke til aa
# avgjoere om volatiliteten ved inngang predikerer avkastningen paa bordets
# bunnsonesignaler.
#
# Frodes bestilling 25.12.2026: «Utvid aksjeuniverset».
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# HVORFOR. sonde_kjor_volinngang samme dag fikk rho = +0,115 paa aksjene mot
# en terskel paa +0,273, og rho = +0,163 paa raavarenes andre halvdel mot
# +0,189. Observert effekt ligger rundt 0,13, men sonden kunne bare skille
# 0,19 til 0,27. Spoersmaalet ble derfor UAVKLART, ikke lukket. Aarsaken var
# at bare 8 av 30 aksjer fikk nok signaler, altsaa 47 unike serie-aar-par.
# Denne sonden utvider universet for aa loefte styrken der holdoutet faktisk
# er uavhengig.
#
# REGELEN ENDRES IKKE. Bunnsone er fortsatt BAADE raa A >= 80 OG detrendet
# A >= 80, med bordets egne funksjoner. Aa senke terskelen for aksjer ville
# vaert en ANNEN hypotese, ikke mer styrke paa den samme. Bare antallet
# navn oekes.
#
# DE 8 GAMLE AKSJENE ER IKKE LENGER UBEROERTE. Jeg har sett resultatet deres.
# Derfor deles aksjene i tre, og bare den foerste er proeven:
#   T1N  NYE aksjer, som ikke var med 25.12. ENESTE rene holdout. K1 gjelder
#        denne alene.
#   T1G  De 8 GAMLE. Rapporteres, men er SETT FOER og er ikke bevis.
#   T1A  Alle aksjer samlet. Stoerst styrke, men delvis forurenset. Tas med
#        som anslag paa stoerrelse.
#
# EN SKJEVHET SOM PEKER I HYPOTESENS FAVOER, og den maa staa her foer tallene
# kommer: et univers av aksjer som er NOTERT I DAG med lang historikk er et
# utvalg av OVERLEVERE. Selskaper som gikk konkurs paa en raavarebunn er
# borte. Konkursene skjedde nettopp i de dypeste og mest volatile bunnene,
# altsaa i den terciIen hypotesen sier skal vaere best. Overlevelsesskjevheten
# BLAASER DERFOR OPP hoeyvolatile innganger.
# Konsekvens, bestemt paa forhaand: et POSITIVT utslag her er svakere bevis
# enn tallet ser ut som, mens et NULLRESULTAT er sterkere bevis MOT hypotesen
# enn ellers. Det staar i dommen uansett hvilken vei det gaar.
#
# MAAL, NULL OG KRITERIER som i sonde_kjor_volinngang, uendret:
#   Maal:  Spearman mellom volatilitetsrangen ved inngang og realavkastningen
#          24 mnd fram, regnet INNAD i hver serie og slaatt sammen. Ingen
#          tercilkutt.
#   Null:  SIRKULAER tidsforskyvning av volatilitetsserien innad i hver serie.
#          Beholder autokorrelasjonen i begge seriene, oedelegger bare
#          samstillingen. Vanlig stokking gir for smalt baand.
#   K1     T1N, de nye aksjene: rho POSITIV og over 95-persentilen.
#   K2     Styrken skal faktisk ha oekt: terskelen i T1N skal vaere LAVERE enn
#          de +0,273 som 8 aksjer ga. Oeker ikke styrken, er utvidelsen
#          mislykket uansett hva rho ble, og det skal sies rett ut.
#
#   DOMMEN, skrevet paa forhaand:
#     K1 og K2 -> effekten holder i et rent, men overlevelsesskjevt holdout.
#                 Neste steg er en Challenger etter bordets vanlige regler.
#     K2 men ikke K1 -> sonden er naa sterk nok, og effekten slaar likevel
#                 ikke ut. Sammen med skjevheten over er det et reelt
#                 argument MOT hypotesen. Lukkes.
#     ikke K2  -> fortsatt for svak. Uavklart, og flere navn hjelper ikke.
#
# DATA. Aksjer: maanedsbarer fra Yahoo, deflatert med cpi_kopi.csv til
# realpris. A og Ad med bordets egne funksjoner kopiert linje for linje fra
# priser.py, MIN_HIST = 60.
#
# TIDSREGLER. Yahoo-maanedsbarer er merket med maanedens START, og maaneden
# som paagaar forkastes. period1 og period2, aldri range=max. Ingen
# tidspunkter uten tidssone. Alt som vises er norsk tid. Punkt-i-tid:
# volatiliteten bruker bare maaneder FOER inngangen, avkastningen maales fra
# maaneden ETTER.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import time
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
MIN_HIST, VOL_VINDU, FRAM, SIM = 60, 12, 24, 2000
MIN_SIG = 9

# De 8 som fikk nok signaler 25.12 og derfor ER SETT. Fylles etter henting.
GAMLE_SYM = {"^GSPC", "XOM", "CVX", "COP", "BHP", "RIO", "VALE", "FCX", "NEM",
             "AA", "MT", "SCCO", "TECK", "AEM", "GOLD", "LIF.TO", "CIA.TO",
             "SU", "CNQ", "NHY.OL", "EQNR.OL", "TGS.OL", "AKRBP.OL", "YAR.OL",
             "SUBC.OL", "DVN", "HAL", "SLB", "MOS", "NUE"}

NYE = {
    # USA energi
    "OXY": "Occidental", "EOG": "EOG", "APA": "APA", "HES": "Hess",
    "WMB": "Williams", "KMI": "Kinder Morgan", "OKE": "Oneok", "VLO": "Valero",
    "MPC": "Marathon Pet", "PSX": "Phillips 66", "BKR": "Baker Hughes",
    "NOV": "NOV", "RIG": "Transocean", "CHX": "ChampionX", "WHD": "Cactus",
    # USA metall og materialer
    "CLF": "Cleveland-Cliffs", "X": "US Steel", "STLD": "Steel Dynamics",
    "RS": "Reliance", "CMC": "Commercial Metals", "ATI": "ATI", "CRS": "Carpenter",
    "KALU": "Kaiser Alu", "CENX": "Century Alu", "MP": "MP Materials",
    "HL": "Hecla", "CDE": "Coeur", "PAAS": "Pan American", "AU": "AngloGold",
    "GFI": "Gold Fields", "HMY": "Harmony", "SBSW": "Sibanye", "RGLD": "Royal Gold",
    "FNV": "Franco-Nevada", "WPM": "Wheaton",
    # USA kjemi, gjoedsel, landbruk
    "CF": "CF Industries", "NTR": "Nutrien", "FMC": "FMC", "DOW": "Dow",
    "LYB": "LyondellBasell", "EMN": "Eastman", "CE": "Celanese", "HUN": "Huntsman",
    "ADM": "ADM", "BG": "Bunge", "IP": "International Paper", "WY": "Weyerhaeuser",
    "PKG": "Packaging Corp",
    # Canada
    "IMO": "Imperial Oil", "CVE": "Cenovus", "TRP": "TC Energy", "ENB": "Enbridge",
    "PPL.TO": "Pembina", "FM.TO": "First Quantum", "LUN.TO": "Lundin Mining",
    "K.TO": "Kinross", "ELD.TO": "Eldorado", "IVN.TO": "Ivanhoe",
    "CS.TO": "Capstone", "ERO.TO": "Ero Copper", "NG.TO": "NovaGold",
    # Europa og Norden
    "SHEL": "Shell", "BP": "BP", "TTE": "TotalEnergies", "E": "Eni",
    "GLEN.L": "Glencore", "AAL.L": "Anglo American", "ANTO.L": "Antofagasta",
    "BORR": "Borr Drilling", "FRO": "Frontline", "GOGL": "Golden Ocean",
    "ORK.OL": "Orkla", "BRG.OL": "Borregaard", "SALM.OL": "SalMar",
    "LSG.OL": "Leroy", "MOWI.OL": "Mowi", "AKSO.OL": "Aker Solutions",
    "ODL.OL": "Odfjell Drilling", "PGS.OL": "PGS", "DNO.OL": "DNO",
    "ELK.OL": "Elkem", "NEL.OL": "Nel",
    # Latin-Amerika og Asia
    "PBR": "Petrobras", "SID": "CSN", "GGB": "Gerdau", "BVN": "Buenaventura",
    "SQM": "SQM", "ASR": "ASR", "PKX": "POSCO", "HMC": "Honda",
    # Sektorindekser og fond med lang historikk
    "XLE": "XLE energi", "XLB": "XLB materialer", "GDX": "GDX gullgruver",
    "XME": "XME metall", "IYM": "IYM materialer", "VAW": "VAW materialer",
    "^OSEAX": "Oslo Boers", "^SPGSCI": "GSCI raavarer",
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


rng = np.random.default_rng(20261225)


def yahoo_mnd(sym):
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
                    if c is not None and c > 0:
                        ut[f"{dt.datetime.fromtimestamp(t, dt.timezone.utc):%Y-%m}"] = float(c)
                ut.pop(f"{dt.datetime.now(OSLO):%Y-%m}", None)
                return ut
            if r.status_code in (404, 401):
                return None
        except Exception:                                          # noqa: BLE001
            pass
        time.sleep(1.2 * (i + 1))
    return None


def signaler(t, p):
    lr = np.log(p)
    A = (1 - expanding_pct(lr)) * 100
    Ad = expanding_pct_detrend(lr)
    r = np.diff(lr)
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])
    return [(i, vol[i], p[i + 1 + FRAM] / p[i + 1] - 1.0, t[i])
            for i in range(len(p))
            if (np.isfinite(A[i]) and np.isfinite(Ad[i]) and A[i] >= 80 and Ad[i] >= 80
                and np.isfinite(vol[i]) and i + 2 + FRAM <= len(p))]


def rang(x):
    x = np.asarray(x, float)
    return x.argsort().argsort() / max(len(x) - 1, 1)


def rho_innad(data):
    rv, ra = [], []
    for navn, s in data.items():
        if len(s) < MIN_SIG:
            continue
        rv.append(rang([x[1] for x in s]))
        ra.append(rang([x[2] for x in s]))
    if not rv:
        return np.nan, 0, 0
    a, b = np.concatenate(rv), np.concatenate(ra)
    return float(np.corrcoef(a, b)[0, 1]), len(a), len(rv)


def null_sirkulaer(SER, data, sim=SIM):
    ut = []
    for _ in range(sim):
        falsk = {}
        for navn, s in data.items():
            if len(s) < MIN_SIG:
                continue
            vols = SER[navn][2]
            sk = int(rng.integers(VOL_VINDU + 2, max(VOL_VINDU + 3, len(vols) - 1)))
            ny = [(i, vols[(i + sk) % len(vols)], a, m) for (i, _, a, m) in s
                  if np.isfinite(vols[(i + sk) % len(vols)])]
            if len(ny) >= MIN_SIG:
                falsk[navn] = ny
        r, _, _ = rho_innad(falsk)
        if np.isfinite(r):
            ut.append(r)
    return np.array(ut)


def dom(navn, r, nf, n, k, merk=""):
    if not np.isfinite(r) or len(nf) < 50:
        print(f"   {navn:<30}   for lite data (n = {n}, serier = {k})")
        return False, np.nan
    p95 = float(np.percentile(nf, 95))
    print(f"   {navn:<30}{r:>8.3f}{p95:>11.3f}{n:>7}{k:>8}   "
          f"{'OVER' if r > p95 else 'under':<6}{merk}")
    return r > p95, p95


naa = dt.datetime.now(OSLO)
print("SONDE: UTVIDET AKSJEUNIVERS, VOLATILITET VED INNGANG")
print(f"{naa:%d.%m.%Y %H:%M} norsk tid. Kriteriene sto i filen foer kjoering.")
print("Regelen er UENDRET. Bare antallet navn er oekt.")
print("Bare de NYE aksjene er et rent holdout; de 8 gamle er sett foer.\n")

KPI = {r["mnd"]: float(r["kpi"]) for r in csv.DictReader(open("cpi_kopi.csv", encoding="utf-8"))}
sistek = KPI[max(KPI)]

SER, SIG_N, SIG_G, forsok, feil = {}, {}, {}, 0, 0
for sym, navn in NYE.items():
    forsok += 1
    d = yahoo_mnd(sym)
    time.sleep(0.8)
    if not d:
        feil += 1
        continue
    k = sorted(m for m in d if m in KPI)
    if len(k) < MIN_HIST + VOL_VINDU + FRAM + 10:
        continue
    t = np.array(k)
    p = np.array([d[m] * (sistek / KPI[m]) for m in k], float)
    r = np.diff(np.log(p))
    vol = np.full(len(p), np.nan)
    for i in range(VOL_VINDU + 1, len(p)):
        vol[i] = np.std(r[i - VOL_VINDU - 1: i - 1])
    SER[navn] = (t, p, vol)
    s = signaler(t, p)
    if len(s) >= MIN_SIG:
        (SIG_G if sym in GAMLE_SYM else SIG_N)[navn] = s

print(f"   Proevd {forsok} nye symboler, {feil} svarte ikke, "
      f"{len(SER)} hadde nok historikk")
print(f"   NYE med minst {MIN_SIG} signaler: {len(SIG_N)} serier, "
      f"{sum(len(v) for v in SIG_N.values())} signaler")
uav_n = len({(nv, x[3][:4]) for nv, s in SIG_N.items() for x in s})
print(f"   Unike serie-aar-par i det nye holdoutet: {uav_n} "
      f"(mot 47 i sonden 25.12)")

HODE = (f"\n   {'test':<30}{'rho':>8}{'null 95 %':>11}{'n':>7}{'serier':>8}   dom")

print("\n" + "=" * 96)
print("1. T1N PRIMAERTEST: BARE DE NYE AKSJENE. Eneste rene holdout.")
print("=" * 96)
print(HODE)
K1, p95n = False, np.nan
if SIG_N:
    rn, nn, kn = rho_innad(SIG_N)
    nfn = null_sirkulaer(SER, SIG_N)
    K1, p95n = dom("T1N nye aksjer (HOLDOUT)", rn, nfn, nn, kn)
else:
    print("   Ingen av de nye aksjene fikk nok bunnsonesignaler.")

print("\n" + "=" * 96)
print("2. K2 STYRKE: ble sonden faktisk sterkere?")
print("=" * 96)
print("   8 aksjer 25.12 ga terskel +0,273. Lavere terskel betyr mer styrke.")
if np.isfinite(p95n):
    K2 = p95n < 0.273
    print(f"   Ny terskel: {p95n:+.3f}  mot  +0,273 tidligere")
    print(f"   K2 (styrken oekte): {'OPPFYLT' if K2 else 'IKKE OPPFYLT'}")
    print(f"   Observert effekt laa rundt +0,13. Sonden skiller naa "
          f"{'NED TIL' if p95n < 0.15 else 'bare ned til'} {p95n:+.3f}.")
else:
    K2 = False
    print("   Kan ikke avgjoeres: for lite data i det nye holdoutet.")

print("\n" + "=" * 96)
print("3. T1G og T1A: de gamle, og alle samlet. SETT FOER, ikke bevis.")
print("=" * 96)
print(HODE)
if SIG_G:
    rg, ng, kg = rho_innad(SIG_G)
    dom("T1G gamle aksjer", rg, null_sirkulaer(SER, SIG_G), ng, kg, "  (sett foer)")
ALLE = {**SIG_G, **SIG_N}
if ALLE:
    ra, na, ka = rho_innad(ALLE)
    dom("T1A alle aksjer", ra, null_sirkulaer(SER, ALLE), na, ka, "  (delvis sett)")

print("\n" + "=" * 96)
print("4. BESLUTNINGEN paa det nye holdoutet")
print("=" * 96)
if SIG_N:
    alle_a, valgt = [], []
    for navn, s in SIG_N.items():
        if len(s) < MIN_SIG:
            continue
        rv = rang([x[1] for x in s])
        for j, x in enumerate(s):
            alle_a.append(x[2])
            if rv[j] > 0.5:
                valgt.append(x[2])
    if valgt:
        ma, mv = 100 * float(np.median(alle_a)), 100 * float(np.median(valgt))
        print(f"   alle signaler    n = {len(alle_a):>5}   median 24 mnd = {ma:>7.1f} %")
        print(f"   bare hoey vol    n = {len(valgt):>5}   median 24 mnd = {mv:>7.1f} %")
        print(f"   endring {mv - ma:+.1f} prosentpoeng, mister "
              f"{100 * (1 - len(valgt) / len(alle_a)):.0f} % av handlene")

print("\n" + "=" * 96)
print("5. DOM")
print("=" * 96)
print(f"   K1 nye aksjer over null : {'JA' if K1 else 'NEI'}")
print(f"   K2 styrken oekte        : {'JA' if K2 else 'NEI'}")
print()
if K1 and K2:
    print("   DOM: effekten holder i et rent holdout med oekt styrke. MEN")
    print("   overlevelsesskjevheten peker samme vei som hypotesen, saa")
    print("   utslaget er svakere bevis enn tallet ser ut som. Neste steg er")
    print("   en Challenger etter bordets vanlige regler, ikke en endring.")
elif K2 and not K1:
    print("   DOM: sonden er naa sterk nok, og effekten slaar likevel IKKE ut.")
    print("   Sammen med at overlevelsesskjevheten peker i hypotesens favoer,")
    print("   er dette et reelt argument MOT hypotesen. Spoersmaalet lukkes.")
else:
    print("   DOM: fortsatt for svak. Spoersmaalet er uavklart, og flere navn")
    print("   loeser det ikke. Grunnen er at raa A >= 80 er streng paa aksjer")
    print("   som stiger i realpris, saa signalene blir faa uansett univers.")
print()
print("   FORBEHOLD:")
print("   - OVERLEVELSESSKJEVHET: universet er aksjer notert I DAG med lang")
print("     historikk. Selskaper som gikk konkurs paa en raavarebunn mangler,")
print("     og konkursene skjedde i de mest volatile bunnene. Skjevheten")
print("     BLAASER OPP hoeyvolatile innganger. Dette sto i filen foer kjoering.")
print("   - Aksjer i realpris er en utvidelse av bordets metode, ikke bordets")
print("     metode. Championen er uroert.")
