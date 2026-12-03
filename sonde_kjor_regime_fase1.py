# ---------------------------------------------------------------------------
# sonde_kjor_regime_fase1: fase 1 i prosjektet om verdsettelsesregimer for
# gullgruver (Frodes bestilling 03.12.2026: «Start i 2010 og bygg fase 1»).
# Designet står i notater/2026-12-03_verdsettelsesregimer_gruver.md, del 7
# og 9. Skriver ingenting til dashbordet, og registrerer ingen regel.
#
# HVA FASE 1 GJØR (bare kurser, ikke håndarbeid):
#   1. Måler universet: hvor mange gullselskaper som har kurser og oppfyller
#      kravene, måned for måned, og hvor mange som mangler (døde selskaper).
#   2. Regner fire egenskaper fra kurser alene: størrelse, momentum,
#      særegen svingning og fall fra topp.
#   3. Faktoravkastningen for hver egenskap, måned for måned.
#   4. Port G1: skifter faktorpremiene mer enn tilfeldig, etter at gull er
#      regnet bort?
#   5. Motor B (faktormomentum) og en foreløpig motor D0 (lav særegen
#      svingning, i stedet for kvalitet, som krever regnskap), med
#      porteføljeregelen fra notatet: målestokkene motor C senere må slå.
#
# AVVIK FRA DESIGNET, BEGRUNNET:
#   - Motor D (fast kvalitet) trenger fri kontantstrøm og gjeld. Det finnes
#     ikke i kurser. D0 bruker lav særegen svingning som stedfortreder, og
#     byttes ut når regnskapene kommer i fase 2.
#   - Markedsverdi krever aksjeantall bakover i tid, som ikke finnes gratis.
#     Størrelse måles med omsetning i dollar (median siste 63 handelsdager,
#     summert over alle noteringene). «Store» er de 10 med høyest omsetning i
#     universet den måneden. Byttes til markedsverdi i fase 2.
#   - Selskaper notert bare i Sydney eller Johannesburg regnes IKKE som
#     kjøpbare i fase 1. Om de kan kjøpes i Frankfurt med nok omsetning, er
#     ikke målt ennå.
#
# DATA OG TID (skillen tid-og-tidssoner, tidskontroll.py kjørt 03.12.2026
# 12:13: ADVARSEL bare for eldre sonder, ingen feil):
#   - Kilde: Yahoo chart, interval=1d, fra 01.01.2007. Tidsstempelet på en
#     dagsbar er ÅPNINGEN; datoen leses i børsens egen tidssone
#     (meta.exchangeTimezoneName), aldri i UTC. Bare dagsbarer brukes.
#   - Justert sluttkurs (utbytte og splitt) for avkastning, sluttkurs ganger
#     volum for omsetning. Valuta til dollar med Yahoos dagskurser
#     (CADUSD=X osv.), datert etter London. GBp og ZAc deles på 100.
#   - Gull er GLD (ETF i New York, stenger samtidig med New York og Toronto).
#     Sektoren er GDX.
#   - Månedsslutt: siste kurs på eller før siste kalenderdag, i børsens egen
#     kalender. Sydney stenger mange timer før New York samme dato; for
#     måneder og kvartaler betyr det lite. For ukeavkastning (beta)
#     brukes Dimson: gullets uke og uken før, summert, så Sydney og
#     Johannesburg ikke får for lav beta.
#   - Ingen fasit i signalet: egenskapene ved en rebalansering regnes bare
#     med kurser FØR rebalanseringsdagen (dagen før sluttkursen det handles
#     på). Ukene som brukes, er hele uker som sluttet før den dagen.
#     Faktorpremiene motor B vekter etter, er de 12 siste månedene som
#     sluttet ved forrige månedsslutt.
#   - Bare ferdige måneder: siste rebalansering er siste hele måned før
#     dagens dato i norsk tid.
#
# UNIVERS (hver måned, med det som var kjent da):
#   alle i config/gullgruver_kandidater.csv med kurs ved månedsslutten (siste
#   kurs høyst 7 dager før), minst 80 av 104 hele uker før, og omsetning minst
#   0,5 mill. dollar per dag. Kjøpbar: minst én notering i New York, Toronto,
#   London, Frankfurt eller Norden som har kurser.
#   GJENBRUKTE TICKERE: etter oppkjøp kan en ticker gå til et annet selskap
#   (03.12.2026: RIC.TO, MML.AX, NXG og RIO.TO). Sonden skriver NAVNEAVVIK
#   når Yahoos navn ikke inneholder kandidatens navn, og slike tickere er
#   fjernet fra kandidatlisten.
#   OVERLEVELSE: Yahoo har ingen kurser for selskaper som er kjøpt opp eller
#   avnotert (prøvd 03.12.2026: Goldcorp, Yamana, Newcrest, Randgold,
#   Kirkland Lake, Centamin, Detour og flere). Universet er i praksis de som
#   lever i dag. Det trekker resultatene opp, mest for de små og risikable
#   og mest før 2020. Hullet telles år for år fra kandidatlistens døde
#   selskaper, med omtrentlige år.
#
# EGENSKAPENE (høy verdi = mye av egenskapen):
#   storrelse  log omsetning i dollar
#   momentum   avkastning i dollar fra 12 til 1 måned før
#   saeregen   særegen svingning: standardavviket til restleddet når
#              ukeavkastningen forklares med GDX (uken og uken før), 104 uker,
#              årlig
#   fall       hvor langt under høyeste kurs siste 3 år (positivt tall)
#   beta_gull  Dimson-beta mot GLD, 104 uker. Brukes bare til å låse
#              porteføljens følsomhet for gull, ikke til å velge.
#
# FAKTORPREMIE: hver måned, likevektet avkastning for øverste tredjedel minus
#   nederste tredjedel av universet, neste måned, i dollar.
#
# PORT G1 (satt før kjøring): faktorpremien summeres til kvartaler (februar,
#   mai, august, november), og gull regnes bort (minste kvadrater mot GLDs
#   kvartalsavkastning). Testtallet er variansen i det rullende snittet over 8
#   kvartaler. Nullfordelingen: 2000 sirkulære blokktrekk av restleddene,
#   blokker på 4 kvartaler. Benjamini-Hochberg 10 % over de 4 egenskapene.
#   «Skift finnes» hvis minst én egenskap består. Hvis ingen består: fase 2
#   stopper eller snevres inn, som i designet.
#
# MOTORENE:
#   B   faktormomentum. Vekt per egenskap = snittet av de 12 siste månedlige
#       premiene (månedene som sluttet ved forrige månedsslutt), delt på summen av absoluttverdiene. Skår = sum av vekt ganger
#       standardisert rang. Starter når 12 måneder med premier finnes.
#   D0  alltid lav særegen svingning (skår = minus standardisert rang).
#
# PORTEFØLJEREGELEN (notatet, del 9.4):
#   8 selskaper (følsomhet 5 og 10 vises, avgjør ikke), bare kjøpbare.
#   Minst 2 store og 2 små, minst 3 regioner, høyst 40 % av plassene i én
#   region (3 av 8). Buffer: et selskap beholdes så lenge det er blant de
#   1,5 ganger N beste kjøpbare. Vekter fra likevekt, låst slik at
#   porteføljens beta mot gull er lik universets (krympet beta: 0,6 egen +
#   0,4 snitt), innenfor 7 til 20 % (5 selskaper: 10 til 30 %, 10 selskaper:
#   5 til 16 %). Går låsingen ikke, brukes de nærmeste vektene, og det telles.
#   Kvartalsvis: siste kurs i februar, mai, august og november (hoved), og de
#   to andre forskyvningene (mars, juni ...; januar, april ...). Månedlig
#   handel som sammenligning.
#   Kostnad per vei: 0,20 % for store, 0,50 % for små, pluss 0,25 % valuta.
#
# MÅLESTOKKER: universets kjøpbare selskaper likevektet (hoved for
#   utvalget), GDX og GDXJ 50/50 (det Frode ellers ville kjøpt; de amerikanske
#   fondene brukes fordi GDX.L og GDXJ.L er for unge), og 1000 tilfeldige
#   porteføljer med samme regler (hovedforskyvningen, før kostnader).
#
# PORT G2 (satt før kjøring, avgjør bare hva motor C må slå):
#   Motor B «virker som målestokk» hvis meravkastningen mot universet etter
#   kostnader er over null for hovedforskyvningen OG medianen av de tre
#   forskyvningene, OG meravkastningen før kostnader er over 90-persentilen
#   av de tilfeldige porteføljene. Ellers: «ikke bedre enn tilfeldig».
#   Kontroll: korrelasjonen mellom meravkastningen mot universet og gullets
#   kvartalsavkastning skal være under 0,2 i absoluttverdi. Er den ikke det,
#   virker låsingen ikke, og det sies.
#
# Utdata: sonder/regime_fase1.txt (utskriften), sonder/regime_fase1_premier.csv,
# sonder/regime_fase1_kvartal.csv, sonder/regime_fase1_univers.csv,
# sonder/regime_fase1_dekning.csv.
# Kjøres: python3 sonde_kjor_regime_fase1.py | tee sonder/regime_fase1.txt
# Mellomlager for kursene: miljøvariabelen REGIME_CACHE (en mappe), valgfri.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
OSLO = ZoneInfo("Europe/Oslo")
START = dt.datetime(2007, 1, 1, tzinfo=dt.timezone.utc)
CACHE = os.environ.get("REGIME_CACHE")
KJOEPBARE_SUFFIKS = ("", ".TO", ".V", ".L", ".DE", ".F", ".ST", ".HE", ".CO", ".OL")
EGENSKAPER = ["storrelse", "momentum", "saeregen", "fall"]
MIN_OMS = 0.5e6
N_STORE = 10
KOST_STOR, KOST_LITEN, KOST_VALUTA = 0.0020, 0.0050, 0.0025
GRENSER = {5: (0.10, 0.30), 8: (0.07, 0.20), 10: (0.05, 0.16)}
FORSKYVNINGER = {"feb-mai-aug-nov": (2, 5, 8, 11), "mar-jun-sep-des": (3, 6, 9, 12),
                 "jan-apr-jul-okt": (1, 4, 7, 10)}
HOVED = "feb-mai-aug-nov"
REGIONNAVN = {"NA": "Nord-Amerika", "LA": "Latin-Amerika", "AF": "Afrika",
              "AU": "Australia og Stillehavet", "EA": "Europa, Asia og resten"}
rng = np.random.default_rng(20261203)

naa_oslo = dt.datetime.now(OSLO)
SISTE_MND = pd.Period(naa_oslo.strftime("%Y-%m"), "M") - 1   # siste hele måned


# ------------------------------------------------------------------ henting
def hent(sym):
    fil = os.path.join(CACHE, sym.replace("=", "_").replace("^", "_") + ".json") if CACHE else None
    if fil and os.path.exists(fil):
        j = json.load(open(fil))
    else:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}",
                         params={"period1": int(START.timestamp()), "period2": int(time.time()),
                                 "interval": "1d", "events": "div,split"},
                         headers=UA, timeout=60)
        j = r.json()
        time.sleep(0.25)
        if fil:
            os.makedirs(CACHE, exist_ok=True)
            json.dump(j, open(fil, "w"))
    res = (j.get("chart") or {}).get("result")
    if not res:
        return None
    res = res[0]
    m = res.get("meta") or {}
    ts = res.get("timestamp")
    if not ts:
        return None
    if m.get("dataGranularity") != "1d":
        raise ValueError(f"{sym}: ikke dagsbarer ({m.get('dataGranularity')})")
    tz = ZoneInfo(m["exchangeTimezoneName"])
    datoer = [dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(tz).date() for t in ts]
    q = res["indicators"]["quote"][0]
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]
    df = pd.DataFrame({"close": q["close"], "vol": q["volume"], "adj": adj},
                      index=pd.DatetimeIndex(pd.to_datetime(datoer)))
    df = df[~df.index.duplicated(keep="last")].dropna(subset=["close", "adj"])
    df = df[(df.close > 0) & (df.adj > 0)].sort_index()
    df["vol"] = df["vol"].fillna(0)
    if df.empty:
        return None
    return dict(df=df, cur=m.get("currency"), tz=m["exchangeTimezoneName"],
                navn=m.get("longName") or m.get("shortName") or "",
                bors=m.get("fullExchangeName") or m.get("exchangeName") or "")


FX = {}


def til_usd(d):
    cur, df = d["cur"], d["df"].copy()
    skala = 1.0
    if cur in ("GBp", "GBX"):
        cur, skala = "GBP", 0.01
    elif cur == "ZAc":
        cur, skala = "ZAR", 0.01
    elif cur == "ILA":
        cur, skala = "ILS", 0.01
    if cur == "USD":
        kurs = pd.Series(1.0, index=df.index)
    else:
        if cur not in FX:
            f = hent(f"{cur}USD=X")
            if f is None:
                raise ValueError(f"mangler valuta {cur}")
            FX[cur] = f["df"]["close"]
        kurs = FX[cur].reindex(df.index.union(FX[cur].index)).sort_index().ffill().bfill().reindex(df.index)
    df["adj_usd"] = df["adj"] * skala * kurs
    df["oms_usd"] = df["close"] * skala * kurs * df["vol"]
    return df


def hopp(df, sym):
    r = df["close"] / df["close"].shift(1)
    n = int(((r > 20) | (r < 0.05)).sum())
    if n:
        print(f"   ADVARSEL {sym}: {n} dagshopp over 20x eller under 1/20 i sluttkursen")
    return n


# --------------------------------------------------------- kandidater og kurser
# keep_default_na=False: ellers leser pandas regionkoden «NA» (Nord-Amerika)
# som en tom verdi (feilen ble funnet i kjøringen 03.12.2026 og rettet før
# resultatene ble brukt)
kand = pd.read_csv("config/gullgruver_kandidater.csv", sep=";", dtype=str, keep_default_na=False)
ukjent = set(kand.region) - set(REGIONNAVN)
if ukjent:
    raise ValueError(f"ukjente regionkoder i kandidatlisten: {ukjent}")
print(f"SONDE regime_fase1, kjørt {naa_oslo:%d.%m.%Y %H:%M} norsk tid. Siste hele måned: {SISTE_MND}")
print(f"Kandidater: {len(kand)} ({(kand.status == 'levende').sum()} levende, {(kand.status == 'doed').sum()} døde)\n")

PRIM, OMS, INFO = {}, {}, {}
for _, k in kand.iterrows():
    tick = [t for t in k.tickere.split("|") if t]
    funnet = []
    for t in tick:
        try:
            d = hent(t)
        except Exception as e:
            print(f"   {k.navn}: {t} feilet ({e})")
            d = None
        if d is not None and len(d["df"]) >= 250:
            funnet.append((t, d))
    if not funnet:
        INFO[k.navn] = dict(kurs=False, kjoepbar=False, region=k.region, status=k.status, type=k.type,
                            fra=k.aktiv_fra, til=k.aktiv_til, primaer="", yahoo_navn="", bors="")
        continue
    # primær: tidligste start; den først oppførte vinner hvis den starter innen ett år etter
    tidligst = min(d["df"].index[0] for _, d in funnet)
    prim_t, prim_d = next((t, d) for t, d in funnet if d["df"].index[0] <= tidligst + pd.Timedelta(days=365))
    # navnekontroll: tickere gjenbrukes av andre selskaper etter oppkjøp
    if k.navn.split()[0].lower()[:4] not in prim_d["navn"].lower():
        print(f"   NAVNEAVVIK {k.navn}: {prim_t} er «{prim_d['navn']}» hos Yahoo; kontroller for hånd")
    dfp = til_usd(prim_d)
    hopp(prim_d["df"], prim_t)
    oms = sum(til_usd(d)["oms_usd"].reindex(dfp.index).fillna(0) for _, d in funnet)
    PRIM[k.navn] = dfp["adj_usd"]
    OMS[k.navn] = oms
    kjoep = any(("." + t.split(".")[-1] if "." in t else "") in KJOEPBARE_SUFFIKS for t, _ in funnet)
    INFO[k.navn] = dict(kurs=True, kjoepbar=kjoep, region=k.region, status=k.status, type=k.type,
                        fra=k.aktiv_fra, til=k.aktiv_til, primaer=prim_t, yahoo_navn=prim_d["navn"],
                        bors=prim_d["bors"], start=str(dfp.index[0].date()), slutt=str(dfp.index[-1].date()))

print("KURSER FUNNET (kontroller at Yahoos navn er riktig selskap):")
for n, i in INFO.items():
    if i["kurs"]:
        print(f"   {n:28} {i['primaer']:10} {i['start']} til {i['slutt']}  "
              f"{'kjøpbar' if i['kjoepbar'] else 'ikke kjøpbar'}  Yahoo: {i['yahoo_navn'][:40]}")
mangler = [n for n, i in INFO.items() if not i["kurs"]]
print(f"\nINGEN KURSER ({len(mangler)}): " + ", ".join(mangler) + "\n")

gld = til_usd(hent("GLD"))["adj_usd"]
gdx = til_usd(hent("GDX"))["adj_usd"]
gdxj = til_usd(hent("GDXJ"))["adj_usd"]


# ------------------------------------------------------------ hjelpeserier
def uke(s):
    return s.resample("W-FRI").last().dropna()


def mndslutt(s):
    """Siste kurs i hver måned, med datoen den ble satt."""
    g = s.groupby(s.index.to_period("M"))
    return pd.DataFrame({"kurs": g.last(), "dato": g.apply(lambda x: x.index[-1])})


UKE = {n: uke(s) for n, s in PRIM.items()}
MND = {n: mndslutt(s) for n, s in PRIM.items()}
GLD_U, GDX_U = uke(gld), uke(gdx)
GLD_M = mndslutt(gld)["kurs"]
FOND_M = pd.DataFrame({"GDX": mndslutt(gdx)["kurs"], "GDXJ": mndslutt(gdxj)["kurs"]})


RG = np.log(GLD_U).diff().dropna()
RS = np.log(GDX_U).diff().dropna()


def dimson(y, x):
    d = pd.concat([y, x, x.shift(1)], axis=1, keys=["y", "x0", "x1"], sort=True).dropna()
    if len(d) < 80:
        return np.nan, np.nan
    X = np.column_stack([np.ones(len(d)), d.x0, d.x1])
    b, *_ = np.linalg.lstsq(X, d.y.values, rcond=None)
    rest = d.y.values - X @ b
    return b[1] + b[2], rest.std(ddof=3) * np.sqrt(52)


MAANEDER = pd.period_range("2009-01", SISTE_MND, freq="M")


def egenskaper(m):
    """Egenskapene ved månedsslutt m, regnet bare med kurser før rebalanseringsdagen."""
    slutt = m.to_timestamp(how="end").normalize()
    rader = {}
    for n, s in PRIM.items():
        mm = MND[n]
        if m not in mm.index:
            continue
        dag = mm.loc[m, "dato"]
        if (slutt - dag).days > 7:
            continue
        foer = s[s.index < dag]
        if len(foer) < 300:
            continue
        o = OMS[n][OMS[n].index < dag].tail(63)
        if len(o) < 40:
            continue
        oms = float(o.median())
        u = UKE[n]
        u = u[u.index < dag].tail(105)
        ru = np.log(u).diff().dropna()
        beta, _ = dimson(ru, RG[RG.index < dag])
        _, saer = dimson(ru, RS[RS.index < dag])
        if not np.isfinite(beta) or not np.isfinite(saer):
            continue
        p1 = mm["kurs"].get(m - 1, np.nan)
        p12 = mm["kurs"].get(m - 12, np.nan)
        mom = p1 / p12 - 1 if np.isfinite(p1) and np.isfinite(p12) else np.nan
        topp = foer[foer.index >= dag - pd.Timedelta(days=3 * 365)].max()
        fall = 1 - foer.iloc[-1] / topp
        rader[n] = dict(oms=oms, storrelse=np.log(max(oms, 1.0)), momentum=mom, saeregen=saer,
                        fall=fall, beta_gull=beta, kurs=mm.loc[m, "kurs"])
    df = pd.DataFrame.from_dict(rader, orient="index")
    if df.empty:
        return df
    df = df[(df.oms >= MIN_OMS) & df.momentum.notna()].copy()
    df["kjoepbar"] = [INFO[n]["kjoepbar"] for n in df.index]
    df["region"] = [INFO[n]["region"] for n in df.index]
    df["stor"] = df.oms.rank(ascending=False) <= N_STORE
    return df


print("Regner egenskapene måned for måned ...")
EG = {m: egenskaper(m) for m in MAANEDER}
EG = {m: d for m, d in EG.items() if len(d) >= 9}
MND_LISTE = sorted(EG)


def _gyldig(n):
    mm = MND[n]
    slutt = mm.index.to_timestamp(how="end").normalize()
    ok = (slutt - pd.DatetimeIndex(mm["dato"])).days <= 7
    return mm["kurs"].where(ok)


PX = pd.DataFrame({n: _gyldig(n) for n in PRIM})


def avk(navn, m0, m1):
    """Avkastning i dollar fra månedsslutt m0 til m1; NaN hvis kursen mangler
    eller er eldre enn 7 dager ved månedsslutten."""
    navn = list(navn)
    if m0 not in PX.index or m1 not in PX.index:
        return pd.Series(np.nan, index=navn)
    return (PX.loc[m1, navn] / PX.loc[m0, navn] - 1).astype(float)


def fond(m0, m1):
    r = FOND_M.loc[m1] / FOND_M.loc[m0] - 1
    return 0.5 * r["GDX"] + 0.5 * r["GDXJ"]


def gull(m0, m1):
    return GLD_M.loc[m1] / GLD_M.loc[m0] - 1


# ------------------------------------------------------------ faktorpremier
def premie(d, r, e):
    x = d[e].astype(float)
    r = r.reindex(d.index)
    ok = r.notna()
    x, r = x[ok], r[ok]
    if len(x) < 9:
        return np.nan
    q = x.rank(pct=True)
    return r[q > 2 / 3].mean() - r[q <= 1 / 3].mean()


PREM = []
for m in MND_LISTE:
    if m + 1 > SISTE_MND:
        continue
    r = avk(EG[m].index, m, m + 1)
    PREM.append(dict(mnd=str(m), n=len(EG[m]), gull=gull(m, m + 1),
                     **{e: premie(EG[m], r, e) for e in EGENSKAPER}))
PREM = pd.DataFrame(PREM).set_index("mnd")
PREM.index = pd.PeriodIndex(PREM.index, freq="M")


# ------------------------------------------------------------ dekning
print("\nDEKNING ÅR FOR ÅR (snitt per måned; døde uten kurs fra kandidatlistens omtrentlige år)")
dekning = []
for aar in range(2009, SISTE_MND.year + 1):
    ms = [m for m in MND_LISTE if m.year == aar]
    if not ms:
        continue
    n = np.mean([len(EG[m]) for m in ms])
    nk = np.mean([EG[m].kjoepbar.sum() for m in ms])
    reg = {r: np.mean([(EG[m].region == r).sum() for m in ms]) for r in REGIONNAVN}
    doede = [nv for nv, i in INFO.items() if not i["kurs"] and i["fra"] and int(i["fra"]) <= aar <= int(i["til"])]
    dekning.append(dict(aar=aar, univers=round(n, 1), kjoepbare=round(nk, 1), doede_uten_kurs=len(doede),
                        **{f"region_{r}": round(v, 1) for r, v in reg.items()}))
    print(f"   {aar}: univers {n:5.1f}, kjøpbare {nk:5.1f}, døde uten kurs {len(doede):2d}  | "
          + ", ".join(f"{r} {v:.1f}" for r, v in reg.items()))
pd.DataFrame(dekning).to_csv("sonder/regime_fase1_dekning.csv", index=False)


# ------------------------------------------------------------ port G1
def bh(p, q=0.10):
    p = np.asarray(p)
    o = np.argsort(p)
    k = max([i + 1 for i in range(len(p)) if p[o[i]] <= q * (i + 1) / len(p)], default=0)
    ok = np.zeros(len(p), bool)
    ok[o[:k]] = True
    return ok


def kvartal(serie, slutt_mnd):
    """Summerer månedlige tall til kvartaler som slutter i slutt_mnd."""
    g = []
    for m in serie.index:
        k = m
        while k.month not in slutt_mnd:
            k += 1
        g.append(k)
    return serie.groupby(g).sum(min_count=3)


print("\nPORT G1: skifter faktorpremiene mer enn tilfeldig, med gull regnet bort?")
# premien for måned m gjelder måneden som slutter i m+1
pr = PREM.copy()
pr.index = pr.index + 1
kv = {e: kvartal(pr[e], FORSKYVNINGER[HOVED]) for e in EGENSKAPER}
kv_g = kvartal(pr["gull"], FORSKYVNINGER[HOVED])
g1 = []
for e in EGENSKAPER:
    d = pd.concat([kv[e], kv_g], axis=1, keys=["p", "g"]).dropna()
    X = np.column_stack([np.ones(len(d)), d.g])
    b, *_ = np.linalg.lstsq(X, d.p.values, rcond=None)
    rest = d.p.values - X @ b
    stat = pd.Series(rest).rolling(8).mean().var()
    null = []
    T = len(rest)
    for _ in range(2000):
        start = rng.integers(0, T, size=int(np.ceil(T / 4)))
        idx = np.concatenate([(s + np.arange(4)) % T for s in start])[:T]
        null.append(pd.Series(rest[idx]).rolling(8).mean().var())
    p = (np.sum(np.array(null) >= stat) + 1) / 2001
    ac = pd.Series(rest).autocorr(1)
    g1.append(dict(egenskap=e, kvartaler=T, beta_gull=b[1], snitt=b[0], p=p, ak1=ac))
G1 = pd.DataFrame(g1)
G1["bestaar"] = bh(G1.p.values)
for _, r in G1.iterrows():
    print(f"   {r.egenskap:10} {r.kvartaler} kvartaler, snitt {100 * r.snitt:+.1f} %/kvartal, beta mot gull {r.beta_gull:+.2f}, "
          f"autokorrelasjon {r.ak1:+.2f}, p {r.p:.3f}, {'BESTÅR' if r.bestaar else 'består ikke'}")
print(f"   AVGJØRELSE G1: {'skift finnes' if G1.bestaar.any() else 'ingen skift utover tilfeldighet'}")

print("\nFAKTORPREMIENE ÅR FOR ÅR (sum av månedene, prosentpoeng; øverste minus nederste tredjedel)")
aar = pr.groupby(pr.index.year)[EGENSKAPER + ["gull"]].sum()
for y, r in aar.iterrows():
    print(f"   {y}: " + "  ".join(f"{e} {100 * r[e]:+6.1f}" for e in EGENSKAPER) + f"  | gull {100 * r['gull']:+6.1f}")
PREM.to_csv("sonder/regime_fase1_premier.csv")


# ------------------------------------------------------------ motorene
def zrang(x):
    r = x.rank()
    return (r - r.mean()) / r.std(ddof=0)


def skaar(motor, m):
    d = EG[m]
    if motor == "D0":
        return -zrang(d["saeregen"].astype(float)), None
    # premien med indeks k gjelder måneden fra k til k+1; de 12 siste som
    # sluttet ved forrige månedsslutt (m-1) har indeks m-13 til m-2
    hist = PREM[(PREM.index <= m - 2) & (PREM.index >= m - 13)]
    if len(hist) < 12 or hist[EGENSKAPER].isna().any().any():
        return None, None
    mu = hist[EGENSKAPER].mean()
    w = mu / mu.abs().sum()
    s = sum(w[e] * zrang(d[e].astype(float)) for e in EGENSKAPER)
    return s, w


META = {}


def meta(m):
    if m not in META:
        d = EG[m]
        META[m] = (d["region"].to_dict(), {k: bool(v) for k, v in d["stor"].items()},
                   {k: bool(v) for k, v in d["kjoepbar"].items()}, krympet(d),
                   list(d.index[d.kjoepbar.astype(bool)]))
    return META[m]


def velg(rekke, m, N, beholdt):
    """Velger N kjøpbare etter skår med reglene for størrelse, region og buffer."""
    reg, stor, kj, _, _ = meta(m)
    kand_ = [n for n in rekke if kj[n]]
    plass = {n: i for i, n in enumerate(kand_)}
    maxreg = int(np.floor(0.4 * N))
    sel, valgt, rc = [], set(), {}
    nst = 0

    def legg(n):
        nonlocal nst
        sel.append(n)
        valgt.add(n)
        rc[reg[n]] = rc.get(reg[n], 0) + 1
        nst += stor[n]

    for n in sorted([b for b in beholdt if b in plass and plass[b] < int(1.5 * N)], key=plass.get):
        if rc.get(reg[n], 0) < maxreg and len(sel) < N:
            legg(n)
    for n in kand_:
        if len(sel) >= N:
            break
        if n in valgt or rc.get(reg[n], 0) >= maxreg:
            continue
        st2 = nst + stor[n]
        sm2 = len(sel) + 1 - st2
        nreg2 = len(rc) + (0 if reg[n] in rc else 1)
        igjen = N - len(sel) - 1
        if max(0, 2 - st2) + max(0, 2 - sm2) > igjen or max(0, 3 - nreg2) > igjen:
            continue
        legg(n)
    brudd = len(sel) < N or nst < 2 or len(sel) - nst < 2 or len(rc) < 3
    return sel, brudd


def laas(beta, maal, lo, hi):
    n = len(beta)
    w = np.full(n, 1.0 / n)
    A = np.vstack([np.ones(n), beta])
    b = np.array([1.0, maal])
    P = A.T @ np.linalg.pinv(A @ A.T)
    for _ in range(200):
        w = w - P @ (A @ w - b)
        w = np.clip(w, lo, hi)
    ok = abs(w.sum() - 1) < 1e-3 and abs(w @ beta - maal) < 0.02
    return w / w.sum(), ok


def krympet(d):
    b = d["beta_gull"].astype(float)
    return 0.6 * b + 0.4 * b.mean()


def kjor(motor, maaneder, N=8, tilfeldig=False, beholdning=True):
    lo, hi = GRENSER[N]
    rader, forrige_w, forrige_slutt = [], {}, None
    for i, m in enumerate(maaneder[:-1]):
        m1 = maaneder[i + 1]
        if m not in EG or m1 > SISTE_MND:
            continue
        d = EG[m]
        if tilfeldig:
            rekke = list(rng.permutation(d.index))
            s = None
        else:
            s, _ = skaar(motor, m)
            if s is None:
                continue
            rekke = list(s.sort_values(ascending=False).index)
        sel, brudd = velg(rekke, m, N, list(forrige_w) if (beholdning and not tilfeldig) else [])
        if len(sel) < 3:
            continue
        _, stor_m, _, bk, kb = meta(m)
        w, ok = laas(bk.loc[sel].values, bk.loc[kb].mean(), lo, hi)
        w = pd.Series(w, index=sel)
        r = avk(kb, m, m1)
        r_u = r.mean()
        r_sel = r.reindex(sel).fillna(r_u)
        brutto = float((w * r_sel).sum())
        # kostnad: fra drevne vekter forrige periode til nye vekter
        gammel = forrige_slutt if forrige_slutt is not None else pd.Series(dtype=float)
        alle = set(w.index) | set(gammel.index)
        kost = 0.0
        for n in alle:
            dv = abs(w.get(n, 0.0) - gammel.get(n, 0.0))
            kost += dv * ((KOST_STOR if stor_m.get(n, False) else KOST_LITEN) + KOST_VALUTA)
        drift = w * (1 + r_sel)
        forrige_slutt = drift / drift.sum()
        forrige_w = dict(w)
        rader.append(dict(motor=motor, N=N, fra=str(m), til=str(m1), brutto=brutto, netto=brutto - kost,
                          kost=kost, univers=r_u, fond=fond(m, m1), gull=gull(m, m1),
                          laast=ok, brudd=brudd, mangler=int(r.reindex(sel).isna().sum()),
                          beholdning="|".join(f"{n}:{w[n]:.3f}" for n in sel)))
    return pd.DataFrame(rader)


def oppsummer(df, per_aar):
    if df.empty:
        return {}
    eks_n = df.netto - df.univers
    eks_b = df.brutto - df.univers
    return dict(perioder=len(df), fra=df.fra.iloc[0], til=df.til.iloc[-1],
                netto_aar=((1 + df.netto).prod() ** (per_aar / len(df)) - 1),
                univers_aar=((1 + df.univers).prod() ** (per_aar / len(df)) - 1),
                fond_aar=((1 + df.fond).prod() ** (per_aar / len(df)) - 1),
                eks_netto=eks_n.mean() * per_aar, eks_brutto=eks_b.mean() * per_aar,
                eks_fond=(df.netto - df.fond).mean() * per_aar,
                ir=eks_n.mean() / eks_n.std() * np.sqrt(per_aar) if eks_n.std() > 0 else np.nan,
                verste_aar=eks_n.rolling(per_aar).sum().min(),
                korr_gull=np.corrcoef(eks_n, df.gull)[0, 1],
                kost_aar=df.kost.mean() * per_aar, ikke_laast=int((~df.laast).sum()), brudd=int(df.brudd.sum()))


def skriv(navn, o):
    if not o:
        print(f"   {navn}: ingen perioder")
        return
    print(f"   {navn:34} {o['fra']} til {o['til']} ({o['perioder']}): portefølje {100 * o['netto_aar']:+.1f} %/år netto, "
          f"univers {100 * o['univers_aar']:+.1f}, GDX/GDXJ {100 * o['fond_aar']:+.1f} | mer enn univers "
          f"{100 * o['eks_netto']:+.1f} netto ({100 * o['eks_brutto']:+.1f} brutto), mer enn fond {100 * o['eks_fond']:+.1f}, "
          f"IR {o['ir']:+.2f}, verste år {100 * o['verste_aar']:+.1f}, korr. gull {o['korr_gull']:+.2f}, "
          f"kostnad {100 * o['kost_aar']:.1f}/år, ikke låst {o['ikke_laast']}, regelbrudd {o['brudd']}")


def kvartalsmaaneder(fsk):
    return [m for m in MND_LISTE if m.month in FORSKYVNINGER[fsk] and m >= pd.Period("2010-01", "M")]


print("\nMOTORENE (kvartalsvis, 8 selskaper, alt i dollar)")
RES, ALLE = {}, []
for motor in ("B", "D0"):
    for fsk in FORSKYVNINGER:
        df = kjor(motor, kvartalsmaaneder(fsk))
        df["forskyvning"] = fsk
        ALLE.append(df)
        RES[(motor, fsk)] = oppsummer(df, 4)
        skriv(f"{motor} {fsk}", RES[(motor, fsk)])

print("\nFØLSOMHET (motor B, hovedforskyvningen; avgjør ikke)")
for N in (5, 10):
    df = kjor("B", kvartalsmaaneder(HOVED), N=N)
    df["forskyvning"] = HOVED
    ALLE.append(df)
    skriv(f"B {N} selskaper", oppsummer(df, 4))
mnd_df = kjor("B", [m for m in MND_LISTE if m >= pd.Period("2010-01", "M")])
mnd_df["forskyvning"] = "maanedlig"
ALLE.append(mnd_df)
skriv("B månedlig handel", oppsummer(mnd_df, 12))

print("\nTILFELDIGE PORTEFØLJER (1000, hovedforskyvningen, før kostnader, samme regler)")
qm = kvartalsmaaneder(HOVED)
tilf = []
for _ in range(1000):
    df = kjor("tilfeldig", qm, tilfeldig=True)
    tilf.append((df.brutto - df.univers).mean() * 4)
tilf = np.array(tilf)
for motor in ("B", "D0"):
    o = RES[(motor, HOVED)]
    pct = (tilf < o["eks_brutto"]).mean() * 100
    print(f"   {motor}: brutto mer enn univers {100 * o['eks_brutto']:+.1f} %/år, persentil {pct:.0f} av tilfeldige "
          f"(tilfeldige: median {100 * np.median(tilf):+.1f}, 90-persentil {100 * np.percentile(tilf, 90):+.1f})")
    RES[(motor, HOVED)]["persentil"] = pct

print("\nPORT G2: virker motor B som målestokk?")
oB = RES[("B", HOVED)]
med = np.median([RES[("B", f)]["eks_netto"] for f in FORSKYVNINGER])
g2 = oB["eks_netto"] > 0 and med > 0 and oB["persentil"] > 90
print(f"   hoved netto {100 * oB['eks_netto']:+.1f}, median tre forskyvninger {100 * med:+.1f}, "
      f"persentil {oB['persentil']:.0f}: {'VIRKER SOM MÅLESTOKK' if g2 else 'IKKE BEDRE ENN TILFELDIG'}")
for motor in ("B", "D0"):
    k = RES[(motor, HOVED)]["korr_gull"]
    print(f"   kontroll {motor}: korrelasjon meravkastning mot gull {k:+.2f} "
          f"({'låsingen virker' if abs(k) < 0.2 else 'LÅSINGEN VIRKER IKKE FULLT UT'})")

pd.concat(ALLE).to_csv("sonder/regime_fase1_kvartal.csv", index=False)
univ = []
for m in MND_LISTE:
    d = EG[m].copy()
    d["mnd"] = str(m)
    univ.append(d)
pd.concat(univ).rename_axis("selskap").reset_index().to_csv("sonder/regime_fase1_univers.csv", index=False)

print(f"\nI DAG (rebalansering {SISTE_MND}, bare til informasjon, ikke en anbefaling):")
if SISTE_MND in EG:
    d = EG[SISTE_MND]
    s, w = skaar("B", SISTE_MND)
    if w is not None:
        print("   vekter motor B: " + ", ".join(f"{e} {w[e]:+.2f}" for e in EGENSKAPER))
    for motor in ("B", "D0"):
        s, _ = skaar(motor, SISTE_MND)
        if s is None:
            continue
        sel, brudd = velg(list(s.sort_values(ascending=False).index), SISTE_MND, 8, [])
        bk = krympet(d)
        vv, ok = laas(bk.loc[sel].values, bk.loc[d[d.kjoepbar].index].mean(), *GRENSER[8])
        print(f"   motor {motor}{' (regelbrudd)' if brudd else ''}{'' if ok else ' (ikke låst)'}:")
        for n, x in sorted(zip(sel, vv), key=lambda t: -t[1]):
            print(f"      {n:28} {100 * x:5.1f} %  {REGIONNAVN[d.loc[n, 'region']]:25} "
                  f"{'stor' if d.loc[n, 'stor'] else 'liten'}  beta gull {d.loc[n, 'beta_gull']:.2f}")
print("\nLagret sonder/regime_fase1_premier.csv, _kvartal.csv, _univers.csv, _dekning.csv")
