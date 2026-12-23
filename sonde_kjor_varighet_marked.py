# ---------------------------------------------------------------------------
# sonde_kjor_varighet_marked: virker varighetsindikatoren utenfor S&P?
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNN. 23.12.2026 fant vi at S&P sin avkastning 12 maaneder fram henger
# sammen med hvilket BEIN markedet staar i og hvor gammelt beinet er:
#   NED 0-3    +17,3 %   friskt fall
#   OPP 0-3    +15,7 %
#   OPP 4-12   +13,7 %
#   OPP 13+     +8,5 %   modent
#   NED 4-12   -11,6 %   malende bjoern, bare 22 maaneder og tre episoder
# Spennet var 28,9 pp mot en bootstrap paa 3,6 til 21,6. Men funnet hviler paa
# TRE uavhengige episoder i den avgjoerende botta: 2001, 2008 og 2022. Det er
# derfor dette maales paa andre markeder.
#
# AVHENGIGHETEN, sagt foerst og bygget inn: aksjeindekser er MYE mer korrelerte
# enn raavaresegmentene. Faller S&P, faller Oslo, Tokyo og Bombay samtidig. «Det
# virker i 8 av 10 indekser» er derfor nesten EN observasjon, ikke aatte.
# Sonden maaler og rapporterer derfor effektivt antall uavhengige markeder, og
# teller treff per AKTIVAKLASSE, ikke per ticker.
#
# MARKEDENE, valgt for spredning paa aktivaklasse og region, ikke for utfall:
#   Aksjer:    ^GSPC (USA), ^N225 (Japan), OBX.OL (Norge), ^BSESN (India)
#   Renter:    TLT (lange amerikanske statsobligasjoner)
#   Raavarer:  GULL (bordets egen serie), CL=F (olje), HG=F (kobber)
#   Valuta:    DX-Y.NYB (dollarindeksen)
#
# REGELEN er uendret fra tilstand.py: et bein snur naar kursen har beveget seg
# 8 logpoeng mot loepende ytterpunkt. Kausal: tilstanden ved t bruker bare data
# til og med t. Bottene er de samme, og flyttes ikke.
#
# MAALET: avkastning 12 maaneder fram, per botte. 12 og ikke 24, fordi det var
# horisonten funnet ble gjort paa.
#
# KRITERIER. Funnet replikerer i et marked bare hvis BEGGE holder:
#   V1  NED 4-12 har LAVERE median enn snittet av de oevrige bottene
#   V2  spennet mellom beste og verste botte ligger UTENFOR 5 til 95 % av 300
#       blokk-bootstrap paa det markedet
# Og funnet replikerer SAMLET bare hvis det holder i minst TO av de FIRE
# aktivaklassene. Ett marked beviser ingenting.
#
# HVA SONDEN IKKE KAN: vektene fra tilstand.py er in-sample valgt paa S&P, og
# testes ikke her. Dette tester moensteret, ikke vektene.
#
# Tidsforutsetninger (tid-i-finans): Yahoo 1mo med period1, dato i boersens
# egen tidssone. range=max er IKKE brukt: det gir kvartalsbarer, maalt
# 23.12.2026. GULL leses fra repoet, fordi GC=F har 44 hull.
# ---------------------------------------------------------------------------

import datetime as dt
import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

OSLO = ZoneInfo("Europe/Oslo")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
TERSKEL, HORISONT, SIM, BLOKK = 0.08, 12, 300, 12
rng = np.random.default_rng(20261223)

MARKEDER = [
    ("^GSPC", "S&P 500", "Aksjer", "America/New_York"),
    ("^N225", "Nikkei 225", "Aksjer", "Asia/Tokyo"),
    ("OBX.OL", "Oslo OBX", "Aksjer", "Europe/Oslo"),
    ("^BSESN", "Sensex", "Aksjer", "Asia/Kolkata"),
    ("TLT", "Lange stats", "Renter", "America/New_York"),
    ("GULL", "Gull", "Raavarer", "America/New_York"),
    ("CL=F", "Olje WTI", "Raavarer", "America/New_York"),
    ("HG=F", "Kobber", "Raavarer", "America/New_York"),
    ("DX-Y.NYB", "Dollarindeks", "Valuta", "America/New_York"),
]


def _yahoo(sym, boers):
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    feil = None
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={p2}&interval=1mo", headers=UA, timeout=60)
            if r.status_code == 200:
                d = r.json()["chart"]["result"][0]
                idx = [pd.Period(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(boers).date(),
                                 freq="M") for t in d["timestamp"]]
                s = pd.Series(d["indicators"]["quote"][0]["close"], index=idx).dropna()
                return s[~s.index.duplicated(keep="last")].sort_index()
            feil = f"HTTP {r.status_code}"
        except Exception as e:                                    # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(feil)


def hent(sym, tz):
    if sym == "GULL":
        d = pd.read_csv("serier/priser_mnd.csv")
        g = d[d["segment"] == "gold"].sort_values("t")
        return pd.Series(g["nom"].astype(float).values,
                         index=[pd.Period(x, freq="M") for x in g["t"]])
    return _yahoo(sym, ZoneInfo(tz))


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


def botte(r, a):
    if r == 0:
        return None
    if r < 0:
        return "NED 0-3" if a <= 3 else ("NED 4-12" if a <= 12 else "NED 13+")
    return "OPP 0-3" if a <= 3 else ("OPP 4-12" if a <= 12 else "OPP 13+")


def bottene(lp, mnd):
    ret, alder = tilstand(lp, mnd)
    ut = {}
    for i in range(len(lp) - HORISONT):
        b = botte(ret[i], alder[i])
        if b:
            ut.setdefault(b, []).append(100 * (np.exp(lp[i + HORISONT] - lp[i]) - 1))
    return {k: np.array(v) for k, v in ut.items() if len(v) >= 10}


def kom(x, d=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: VARIGHETSINDIKATOREN PAA ANDRE MARKEDER, {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Treff telles per aktivaklasse.\n")

serier, feil = {}, []
for sym, navn, klasse, tz in MARKEDER:
    try:
        s = hent(sym, tz)
        if len(s) < 120:
            feil.append(f"{navn}: bare {len(s)} maaneder")
            continue
        serier[sym] = (navn, klasse, s)
    except Exception as e:                                        # noqa: BLE001
        feil.append(f"{navn}: {e}")

print("=" * 96)
print("1. AVHENGIGHETEN MELLOM MARKEDENE (maales foer noe annet)")
print("=" * 96)
w = pd.DataFrame({sym: np.log(v[2]) for sym, v in serier.items()}).sort_index().diff()
cm = w.corr(min_periods=60)
c = np.array(cm.fillna(0.0).values, float, copy=True)
np.fill_diagonal(c, 1.0)
ev = np.clip(np.linalg.eigvalsh(c), 0, None)
print(f"   {len(serier)} markeder, median parvis korrelasjon "
      f"{np.median([cm.iloc[i, j] for i in range(len(cm)) for j in range(i + 1, len(cm)) if not np.isnan(cm.iloc[i, j])]):.2f}"
      .replace(".", ","))
print(f"   Effektivt antall uavhengige: {ev.sum() ** 2 / (ev ** 2).sum():.1f}".replace(".", ","))

print("\n" + "=" * 96)
print("2. AVKASTNING 12 MAANEDER FRAM PER BOTTE, PER MARKED")
print("=" * 96)
botte_navn = ["NED 0-3", "NED 4-12", "NED 13+", "OPP 0-3", "OPP 4-12", "OPP 13+"]
print(f"   {'marked':<14}{'mnd':>5}" + "".join(f"{b:>11}" for b in botte_navn))
resultat = {}
for sym, (navn, klasse, s) in serier.items():
    lp = np.log(s.values)
    mnd = np.array([p.year * 12 + p.month for p in s.index])
    b = bottene(lp, mnd)
    resultat[sym] = b
    linje = f"   {navn:<14}{len(s):>5}"
    for bn in botte_navn:
        linje += f"{(kom(float(np.median(b[bn]))) + ' %') if bn in b else '-':>11}"
    print(linje)

print("\n" + "=" * 96)
print(f"3. KRITERIENE, med {SIM} blokk-bootstrap per marked")
print("=" * 96)
print(f"   {'marked':<14}{'klasse':<10}{'NED 4-12':>10}{'oevrige':>10}{'spenn':>9}"
      f"{'bootstrap 5-95':>18}{'V1':>5}{'V2':>5}")
klasser_ok = {}
for sym, (navn, klasse, s) in serier.items():
    b = resultat[sym]
    if "NED 4-12" not in b or len(b) < 3:
        print(f"   {navn:<14}{klasse:<10}   for faa observasjoner i NED 4-12")
        continue
    ned = float(np.median(b["NED 4-12"]))
    ovr = float(np.mean([np.median(v) for k, v in b.items() if k != "NED 4-12"]))
    spenn = max(np.median(v) for v in b.values()) - min(np.median(v) for v in b.values())
    lp = np.log(s.values); r = np.diff(lp)
    mnd = np.array([p.year * 12 + p.month for p in s.index])
    sim = []
    for _ in range(SIM):
        nb = int(np.ceil(len(r) / BLOKK))
        st = rng.integers(0, max(1, len(r) - BLOKK), nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        bb = bottene(np.concatenate([[lp[0]], lp[0] + np.cumsum(r0)]), mnd)
        if len(bb) >= 3:
            sim.append(max(np.median(v) for v in bb.values()) - min(np.median(v) for v in bb.values()))
    lo, hi = np.percentile(sim, [5, 95]) if sim else (np.nan, np.nan)
    v1 = ned < ovr
    v2 = bool(sim) and (spenn < lo or spenn > hi)
    klasser_ok.setdefault(klasse, []).append(v1 and v2)
    print(f"   {navn:<14}{klasse:<10}{kom(ned):>9} %{kom(ovr):>9} %{spenn:>8.1f}"
          f"{f'{lo:.1f} til {hi:.1f}'.replace('.', ','):>18}"
          f"{'ja' if v1 else 'nei':>5}{'ja' if v2 else 'nei':>5}")

print("\n" + "=" * 96)
print("4. DOM, etter kriteriene som sto foer kjoering")
print("=" * 96)
ok_klasser = [k for k, v in klasser_ok.items() if any(v)]
print(f"   {'aktivaklasse':<12}{'markeder':>10}{'replikerer':>13}")
for kl, v in klasser_ok.items():
    print(f"   {kl:<12}{len(v):>10}{sum(v):>13}")
print(f"\n   Aktivaklasser der minst ett marked replikerer: {len(ok_klasser)} "
      f"({', '.join(ok_klasser) if ok_klasser else 'ingen'})")
print()
if len(ok_klasser) >= 2:
    print("   DOM: REPLIKERER. Moensteret finnes i minst to aktivaklasser, saa det")
    print("   er ikke noe saeregent ved S&P. Vektene er fortsatt in-sample og")
    print("   ikke testet her.")
else:
    print("   DOM: REPLIKERER IKKE. Moensteret staar ikke i minst to aktivaklasser.")
    print("   Da er funnet fra S&P sannsynligvis saeregent for S&P, eller for")
    print("   svakt til aa maales med denne mengden data.")
if feil:
    print("\n   IKKE HENTET: " + "; ".join(feil))
