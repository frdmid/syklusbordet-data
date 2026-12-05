# ---------------------------------------------------------------------------
# sonde_kjor_vvix_faktorer: gir ulike regimer av VIX og VVIX ulik avkastning
# på kjente faktorer i aksjemarkedet? (Frodes bestilling 05.12.2026 rundt
# 21:10: «Sjekk om ulike vvix vs vix regimer påvirker ulike kjente faktorer i
# markedet».) Forhåndsregistrert i notater/2026-12-05_vvix_faktorer.md.
#
# BAKGRUNN. sonde_kjor_vvix_sjokk (11.11.2026) og sonde_kjor_vvix_regime
# (16.11.2026) testet VVIX mot råvaresignalet, månedlig, og fant ingenting som
# holdt; VVIX kunne ikke avgjøres med månedsdata. Her brukes dagsdata og
# faktorene, som er et annet spørsmål. Prioren er lav.
#
# DATA.
#   Faktorer: Kenneth Frenchs datasett, daglig: Mkt-RF, SMB, HML, RMW, CMA
#     (F-F_Research_Data_5_Factors_2x3_daily) og Mom
#     (F-F_Momentum_Factor_daily). Prosent per dag, fra sluttkurs til
#     sluttkurs i New York (16:00 østkysttid). Datoen er handelsdagen.
#   ^VIX og ^VVIX fra Yahoo, dagsbarer. Datoen tas i børsens tidssone
#     (Chicago for VIX, New York for VVIX); begge er handelsdagen i USA.
#     Sluttverdien settes 16:15 østkysttid, det vil si 22:15 norsk tid, men
#     21:15 norsk tid i ukene i mars og oktober/november når bare USA har
#     byttet mellom sommer- og vintertid. Sommertid påvirker ikke datoen.
#   Periode: 2007-01-03 (første VVIX) til siste dag i faktorfilen.
#
# TID. Regimet ved sluttkurs dag t-1 brukes for faktoravkastningen dag t
#   (sluttkurs t-1 til sluttkurs t). Ingen informasjon fra dag t brukes.
#
# REGIMER, absolutte grenser fra regimepanelet (11.11.2026), ikke valgt her:
#   VIX høy fra 20, VVIX høy fra 105. Fire celler:
#     rolig       VIX < 20, VVIX < 105
#     urolig      VIX < 20, VVIX >= 105   («urolig forventning» i panelet)
#     spent       VIX >= 20, VVIX < 105   («spent nivå»)
#     begge       VIX >= 20, VVIX >= 105
#
# TESTER (12, satt før kjøring):
#   K1 urolig minus rolig  (VVIX når VIX er lav)
#   K2 begge minus spent   (VVIX når VIX er høy)
#   for hver av de seks faktorene. Forskjellen er snittet per dag x 252
#   (prosentpoeng per år).
# KRITERIER, alle må holde:
#   (a) |forskjellen| minst 5 prosentpoeng per år,
#   (b) p under 0,05 tosidig mot sirkulært forskjøvet regimeserie (forskyvning
#       minst 252 handelsdager, 2000 trekk, fast frø 20261205),
#   (c) samme fortegn i 2007 til 2016 og 2017 til 2026,
#   (d) minst 5 episoder i hver celle i hver halvdel (ny episode når cellen
#       inntreffer etter minst 21 handelsdager utenfor). Talt før kjøring på
#       VIX og VVIX alene: urolig 14 og 22, rolig 11 og 11, spent 11 og 13,
#       begge 19 og 20; urolig har bare 57 dager i første halvdel,
#   (e) Benjamini-Hochberg på 10 % over de 12 testene.
# BESKRIVENDE (avgjør ingenting): snitt per år i alle fire celler, og
#   forholdet VVIX/VIX i tredjedeler mot det som var kjent (utvidende vindu,
#   minst 252 dager).
#
# Utdata: sonder/vvix_faktorer.txt og sonder/vvix_faktorer.csv. Skriver
# ingenting til dashbordet eller shadow.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import time
import zipfile
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

OSLO = ZoneInfo("Europe/Oslo")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
FF = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FAKTORER = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "Mom"]
VIX_H, VVIX_H = 20.0, 105.0
KONTRASTER = {"K1 urolig-rolig": ("urolig", "rolig"), "K2 begge-spent": ("begge", "spent")}
MIN_DIFF, P_GRENSE, BH_Q, MIN_EP, TREKK, MIN_SKIFT = 5.0, 0.05, 0.10, 5, 2000, 252
HALVDELER = {"2007-2016": ("2007-01-01", "2016-12-31"), "2017-2026": ("2017-01-01", "2026-12-31")}
UT = []


def ut(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    UT.append(s)


def hent(url, **kw):
    for forsok in range(6):
        try:
            r = requests.get(url, timeout=90, **kw)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(4 * (forsok + 1))
    raise RuntimeError(url)


def french(fil):
    z = zipfile.ZipFile(io.BytesIO(hent(FF + fil).content))
    tekst = z.read(z.namelist()[0]).decode("latin-1").splitlines()
    start = next(i for i, l in enumerate(tekst) if l.startswith(","))
    rader = []
    for l in tekst[start + 1:]:
        d = l.split(",")
        if not d[0].strip().isdigit() or len(d[0].strip()) != 8:
            break
        rader.append([d[0].strip()] + [float(x) for x in d[1:]])
    kol = [c.strip() for c in tekst[start].split(",")[1:]]
    df = pd.DataFrame(rader, columns=["dato"] + kol)
    df.index = pd.to_datetime(df.pop("dato"), format="%Y%m%d")
    return df


def yahoo(sym):
    j = hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}", headers=UA,
             params={"period1": int(dt.datetime(2006, 1, 1, tzinfo=dt.timezone.utc).timestamp()),
                     "period2": int(time.time()), "interval": "1d"}).json()["chart"]["result"][0]
    assert j["meta"]["dataGranularity"] == "1d"
    tz = ZoneInfo(j["meta"]["exchangeTimezoneName"])
    datoer = [dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(tz).date() for t in j["timestamp"]]
    s = pd.Series(j["indicators"]["quote"][0]["close"], index=pd.to_datetime(datoer)).dropna()
    return s[~s.index.duplicated(keep="last")]


def episoder(maske):
    ep, ute = 0, 10 ** 6
    for v in maske:
        if v:
            ep += ute >= 21
            ute = 0
        else:
            ute += 1
    return ep


# ------------------------------------------------------------------ data
ut(f"VVIX- OG VIX-REGIMER MOT FAKTORER, kjørt {dt.datetime.now(OSLO):%d.%m.%Y %H:%M} norsk tid")
F = french("F-F_Research_Data_5_Factors_2x3_daily_CSV.zip").join(
    french("F-F_Momentum_Factor_daily_CSV.zip"), how="inner")
V = pd.concat([yahoo("^VIX"), yahoo("^VVIX")], axis=1, keys=["vix", "vvix"]).dropna()
celle = np.where(V.vix < VIX_H, np.where(V.vvix < VVIX_H, "rolig", "urolig"),
                 np.where(V.vvix < VVIX_H, "spent", "begge"))
V["celle"] = celle
V["forhold"] = V.vvix / V.vix
# regimet ved sluttkurs forrige handelsdag i USA
V["celle_forrige"] = V.celle.shift(1)
V["forhold_forrige"] = V.forhold.shift(1)
D = F.join(V[["celle_forrige", "forhold_forrige"]], how="inner").dropna(subset=["celle_forrige"])
D = D[D.index >= "2007-01-04"]
ut(f"Dager: {len(D)}, {D.index[0]:%d.%m.%Y} til {D.index[-1]:%d.%m.%Y}. "
   f"Faktordager uten VIX-dag forrige handelsdag er utelatt.")
mangler = F[(F.index >= "2007-01-04") & (F.index <= D.index[-1])].index.difference(D.index)
ut(f"Faktordager som falt ut: {len(mangler)}")

# ------------------------------------------------------------------ beskrivende
ut("\n1. SNITT PER ÅR (prosentpoeng), regime ved sluttkurs dagen før")
CELLER = ["rolig", "urolig", "spent", "begge"]
ut(f"   {'celle':8} {'dager':>6} " + " ".join(f"{f:>7}" for f in FAKTORER))
for c in CELLER:
    x = D[D.celle_forrige == c]
    ut(f"   {c:8} {len(x):6d} " + " ".join(f"{x[f].mean() * 252:7.1f}" for f in FAKTORER))
ut("\n   Episoder per halvdel (kriterium d):")
EP = {}
for h, (a, b) in HALVDELER.items():
    x = D.loc[a:b]
    EP[h] = {c: episoder((x.celle_forrige == c).values) for c in CELLER}
    ut(f"   {h}: " + ", ".join(f"{c} {EP[h][c]} ({(x.celle_forrige == c).sum()} dager)" for c in CELLER))

# ------------------------------------------------------------------ tester
ut("\n2. TESTER (12, forhåndsregistrert)")
rng = np.random.default_rng(20261205)
n = len(D)
cel = D.celle_forrige.values
skift = rng.integers(MIN_SKIFT, n - MIN_SKIFT, TREKK)
rader = []
for navn, (a, b) in KONTRASTER.items():
    for f in FAKTORER:
        r = D[f].values
        diff = (r[cel == a].mean() - r[cel == b].mean()) * 252
        null = np.array([(r[np.roll(cel, s) == a].mean() - r[np.roll(cel, s) == b].mean()) * 252 for s in skift])
        p = (np.sum(np.abs(null) >= abs(diff)) + 1) / (TREKK + 1)
        halv = {}
        for h, (fra, til) in HALVDELER.items():
            x = D.loc[fra:til]
            halv[h] = (x.loc[x.celle_forrige == a, f].mean() - x.loc[x.celle_forrige == b, f].mean()) * 252
        rader.append(dict(kontrast=navn, faktor=f, diff=diff, p=p,
                          h1=halv["2007-2016"], h2=halv["2017-2026"],
                          ep_ok=all(EP[h][a] >= MIN_EP and EP[h][b] >= MIN_EP for h in HALVDELER)))
T = pd.DataFrame(rader)
rang = T.p.rank(method="first")
m = len(T)
grense = BH_Q * rang / m
under = T.p.values <= grense.values
k = int(rang[under].max()) if under.any() else 0
T["bh"] = rang <= k
T["a"] = T["diff"].abs() >= MIN_DIFF
T["b"] = T.p < P_GRENSE
T["c"] = np.sign(T.h1) == np.sign(T.h2)
T["holder"] = T.a & T.b & T.c & T.ep_ok & T.bh
ut(f"   {'kontrast':16} {'faktor':6} {'diff/år':>8} {'p':>6} {'07-16':>7} {'17-26':>7}  a b c d e  HOLDER")
for r in T.itertuples():
    ja = lambda v: "x" if v else "."
    ut(f"   {r.kontrast:16} {r.faktor:6} {r.diff:8.1f} {r.p:6.3f} {r.h1:7.1f} {r.h2:7.1f}  "
       f"{ja(r.a)} {ja(r.b)} {ja(r.c)} {ja(r.ep_ok)} {ja(r.bh)}  {'JA' if r.holder else 'nei'}")
ut(f"\n   Holder: {int(T.holder.sum())} av {len(T)}.")

# ------------------------------------------------------------------ forholdet
ut("\n3. BESKRIVENDE: VVIX/VIX i tredjedeler mot det som var kjent (snitt per år)")
q = D.forhold_forrige
lav = q.expanding(252).quantile(1 / 3).shift(1)
hoy = q.expanding(252).quantile(2 / 3).shift(1)
tredel = np.where(q <= lav, "lav", np.where(q >= hoy, "høy", "midt"))
tredel = pd.Series(tredel, index=D.index)[lav.notna()]
for t in ["lav", "midt", "høy"]:
    x = D.loc[tredel.index[tredel == t]]
    ut(f"   {t:5} {len(x):5d} dager " + " ".join(f"{f} {x[f].mean() * 252:6.1f}" for f in FAKTORER))
ut("   (høyt forhold betyr at VVIX er høy i forhold til VIX: rolig nivå, men frykt for hopp)")

T.to_csv("sonder/vvix_faktorer.csv", index=False)
open("sonder/vvix_faktorer.txt", "w").write("\n".join(UT) + "\n")
