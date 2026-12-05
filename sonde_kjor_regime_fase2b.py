# ---------------------------------------------------------------------------
# sonde_kjor_regime_fase2b: fase 2b i prosjektet om verdsettelsesregimer for
# gullgruver. Bygger på sonde_kjor_regime_fase2a.py (kopiert, ikke importert,
# fordi 2a kjører ved import). ALT i hodet til 2a gjelder også her (kurser,
# regnskap fra SEC, markedsverdi, univers, motor C, motor B, porteføljen,
# låsingen, G4), med endringene under. Kriteriene står i notatet
# notater/2026-12-03_verdsettelsesregimer_gruver.md, del 11 og 12, og i del 13
# (Frodes valg 05.12.2026: «Kjør og følg din anbefaling»). Satt før Coworks
# tall for 2b finnes (bare Newmont 2022 til 2025 er ført). Fase 2b avgjør.
#
# ENDRINGER FRA 2a (del 13):
#   1. Egenskapene: de fem fra 2a UTEN margin (margin deler EBITDA med
#      prisingen og gir en mekanisk negativ θ), pluss seks fra Coworks tall:
#        reservelevetid   reserver (P&P) / årsproduksjon, år
#        kostnad          minus AISC (høy = lav kostnad)
#        geografi         produksjonsvektet Fraser-indeks (IAI)
#        diversifisering  antall gruver i drift
#        spesialisering   gullandel av inntekt
#        funn             (R&R i år − R&R i fjor − oppkjøpt) / R&R i fjor, der
#                         R&R = reserver + målte og indikerte + antatte, eller
#                         M&I inklusive reserver + antatte der selskapet
#                         oppgir M&I inklusive (kolonnen ressurser_mi_inkl_moz).
#                         Tomt oppkjoept_moz = ukjent: funn mangler det året.
#                         0 = ingen oppkjøp.
#      Margin regnes fortsatt og lagres, men brukes verken i θ, G3 eller
#      motor C.
#   2. G3 avgjøres med blokker på 4 kvartaler. Blokker på 2 vises, avgjør
#      ikke. Benjamini-Hochberg 10 % over egenskapene som har θ i minst 8
#      kvartaler (endret 05.12.2026 etter Frodes innsnevring av 2b, se del 13).
#   3. Universet: 2a-universet OG en rad i config/regime_manuell.csv som var
#      kjent. Selskaper uten Coworks tall er ute av 2b.
#
# COWORKS TALL, PUNKT I TID: en rad brukes fra dagen etter «publisert», og
#   bare hvis «publisert» er senest to dager før rebalanseringsdagen (samme
#   regel som SEC-tallene). Siste regnskapsår som var publisert, fra 2018, og
#   høyst 450 dager gammel. Fjorårets rad (til funn) må også være publisert.
#   Fraser: siste undersøkelse publisert senest to dager før. Land skrives
#   som i Coworks fil («Canada/Quebec»); finnes ikke delstaten, brukes landet
#   foran skråstreken. Geografi krever at minst 80 % av produksjonen har en
#   indeks; vektene skaleres da til 1.
#   Tomme felt er tomme: ingen anslag, egenskapen mangler for det året.
#
# TIL INFORMASJON (avgjør ikke): EV per unse i reserve og i R&R.
#
# DEKNINGSKRAV: G4 kjøres hvis 2b-universet har minst 15 kjøpbare selskaper i
#   snitt per måned fra januar 2020. θ_k krever minst 12 selskaper med både
#   prising og egenskap k, som i 2a. Ellers venter G4 på flere tall.
#
# Utdata: sonder/regime_fase2b.txt, sonder/regime_fase2b_theta.csv,
# _kvartal.csv, _univers.csv, _regnskap.csv.
# Kjøres: python3 sonde_kjor_regime_fase2b.py > sonder/regime_fase2b.txt
# Dekningsmodus: REGIME_BARE_DEKNING=1, stopper før θ og portene.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import re
import sys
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
BARE_DEKNING = os.environ.get("REGIME_BARE_DEKNING") == "1"
KJOEPBARE_SUFFIKS = ("", ".TO", ".V", ".L", ".DE", ".F", ".ST", ".HE", ".CO", ".OL")
EG_B = ["storrelse_oms", "momentum", "saeregen", "fall"]
EG_R = ["storrelse", "kontantstrom", "soliditet", "vekst", "investering",
        "reservelevetid", "kostnad", "geografi", "diversifisering", "spesialisering", "funn"]
EG_MAN = EG_R[5:]
MAKS_ALDER_MAN = 450
MIN_OMS = 0.5e6
MIN_INNTEKT = 50e6
N_STORE = 10
MIN_THETA = 12
FRA_P = pd.Timestamp("2018-01-01")
MAKS_ALDER = 550
KOST_STOR, KOST_LITEN, KOST_VALUTA = 0.0020, 0.0050, 0.0025
LO, HI = 0.05, 0.25
N_PORT = 8
FORSKYVNINGER = {"feb-mai-aug-nov": (2, 5, 8, 11), "mar-jun-sep-des": (3, 6, 9, 12),
                 "jan-apr-jul-okt": (1, 4, 7, 10)}
HOVED = "feb-mai-aug-nov"
REGIONNAVN = {"NA": "Nord-Amerika", "LA": "Latin-Amerika", "AF": "Afrika",
              "AU": "Australia og Stillehavet", "EA": "Europa, Asia og resten"}
rng = np.random.default_rng(20261205)

naa_oslo = dt.datetime.now(OSLO)
SISTE_MND = pd.Period(naa_oslo.strftime("%Y-%m"), "M") - 1   # siste hele måned

INNTEKT = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
           "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenue", "RevenueFromContractsWithCustomers",
           "RevenueFromSaleOfGoods"]
DRIFT = ["OperatingIncomeLoss", "ProfitLossFromOperatingActivities"]
FOER_SKATT = ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
              "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments",
              "ProfitLossBeforeTax"]
FINANSKOST = ["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt", "FinanceCosts"]
FINANSINNT = ["InvestmentIncomeInterest", "FinanceIncome"]
AVSKR = ["DepreciationDepletionAndAmortization", "DepreciationAndAmortization",
         "DepreciationAmortizationAndAccretionNet", "CostDepreciationAmortizationAndDepletion",
         "DepreciationAndAmortisationExpense", "AdjustmentsForDepreciationAndAmortisationExpense",
         "Depreciation", "DepreciationExpense", "DepreciationPropertyPlantAndEquipment",
         "AdjustmentsForDepreciationExpense"]
OKF = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
       "CashFlowsFromUsedInOperatingActivities", "CashFlowsFromUsedInOperatingActivitiesContinuingOperations"]
CAPEX = ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets",
         "PaymentsToAcquireMiningAssets", "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities",
         "PurchaseOfPropertyPlantAndEquipment",
         "PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets"]
KONT = ["CashAndCashEquivalentsAtCarryingValue", "CashAndCashEquivalents",
        "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"]
GJELD_TOTAL = ["LongTermDebt", "DebtLongtermAndShorttermCombinedAmount", "Borrowings"]
GJELD_LANG = ["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations",
              "NoncurrentPortionOfNoncurrentBorrowings", "NoncurrentBorrowings", "LongtermBorrowings",
              "SeniorNotes", "LongTermNotesPayable", "ConvertibleNotesPayable"]
GJELD_KORT = ["LongTermDebtCurrent", "DebtCurrent", "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
              "CurrentPortionOfNoncurrentBorrowings", "ShorttermBorrowings", "ShortTermBorrowings"]
EIEND = ["Assets"]
AKSJER_P = ["CommonStockSharesOutstanding", "NumberOfSharesOutstanding"]
AKSJER_SNITT = ["WeightedAverageNumberOfDilutedSharesOutstanding", "AdjustedWeightedAverageShares",
                "WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageShares"]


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
    splitt = []
    for v in ((res.get("events") or {}).get("splits") or {}).values():
        d = dt.datetime.fromtimestamp(v["date"], dt.timezone.utc).astimezone(tz).date()
        if v.get("denominator"):
            splitt.append((pd.Timestamp(d), float(v["numerator"]) / float(v["denominator"])))
    return dict(df=df, cur=m.get("currency"), tz=m["exchangeTimezoneName"], splitt=sorted(splitt),
                navn=m.get("longName") or m.get("shortName") or "",
                bors=m.get("fullExchangeName") or m.get("exchangeName") or "")


FX = {}


def fx_serie(cur):
    if cur == "USD":
        return None
    if cur not in FX:
        f = hent(f"{cur}USD=X")
        if f is None:
            raise ValueError(f"mangler valuta {cur}")
        FX[cur] = f["df"]["close"]
    return FX[cur]


def fx_ved(cur, dato):
    """Valutakurs (dollar per enhet) siste handelsdag på eller før dato."""
    s = fx_serie(cur)
    if s is None:
        return 1.0
    s = s[s.index <= dato]
    return float(s.iloc[-1]) if len(s) else np.nan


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
        s = fx_serie(cur)
        kurs = s.reindex(df.index.union(s.index)).sort_index().ffill().bfill().reindex(df.index)
    df["adj_usd"] = df["adj"] * skala * kurs
    df["close_usd"] = df["close"] * skala * kurs
    df["oms_usd"] = df["close"] * skala * kurs * df["vol"]
    return df


# --------------------------------------------------------- kandidater og kurser
kand = pd.read_csv("config/gullgruver_kandidater.csv", sep=";", dtype=str, keep_default_na=False)
ukjent = set(kand.region) - set(REGIONNAVN)
if ukjent:
    raise ValueError(f"ukjente regionkoder i kandidatlisten: {ukjent}")
kob = pd.read_csv("serier/regnskap_sec_cik.csv", dtype=str, keep_default_na=False)
SEC_NAVN = set(kob.loc[kob.cik != "", "selskap"])
kand = kand[kand.navn.isin(SEC_NAVN)]
print(f"SONDE regime_fase2b, kjørt {naa_oslo:%d.%m.%Y %H:%M} norsk tid. Siste hele måned: {SISTE_MND}")
print(f"Selskaper koblet til SEC: {len(kand)}\n")

PRIM, OMS, INFO, MKURS, SPLITT = {}, {}, {}, {}, {}
KONTROLL_ADR = {}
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
        INFO[k.navn] = dict(kurs=False)
        continue
    tidligst = min(d["df"].index[0] for _, d in funnet)
    prim_t, prim_d = next((t, d) for t, d in funnet if d["df"].index[0] <= tidligst + pd.Timedelta(days=365))
    if k.navn.split()[0].lower()[:4] not in prim_d["navn"].lower():
        print(f"   NAVNEAVVIK {k.navn}: {prim_t} er «{prim_d['navn']}» hos Yahoo; kontroller for hånd")
    dfp = til_usd(prim_d)
    PRIM[k.navn] = dfp["adj_usd"]
    OMS[k.navn] = sum(til_usd(d)["oms_usd"].reindex(dfp.index).fillna(0) for _, d in funnet)
    jo = [(t, d) for t, d in funnet if t.endswith(".JO")]
    us = [(t, d) for t, d in funnet if "." not in t]
    mk_t, mk_d = (jo or us or funnet[:1])[0]
    MKURS[k.navn] = til_usd(mk_d)["close_usd"]
    SPLITT[k.navn] = mk_d["splitt"]
    if jo and us:
        KONTROLL_ADR[k.navn] = (us[0][0], til_usd(us[0][1])["close_usd"], us[0][1]["splitt"])
    kjoep = any(("." + t.split(".")[-1] if "." in t else "") in KJOEPBARE_SUFFIKS for t, _ in funnet)
    INFO[k.navn] = dict(kurs=True, kjoepbar=kjoep, region=k.region, primaer=prim_t, mkap_notering=mk_t,
                        yahoo_navn=prim_d["navn"], start=str(dfp.index[0].date()))

print("KURSER (primær for avkastning, notering for markedsverdi):")
for n, i in INFO.items():
    if i["kurs"]:
        print(f"   {n:22} {i['primaer']:9} mkap {i['mkap_notering']:9} fra {i['start']}  "
              f"{'kjøpbar' if i['kjoepbar'] else 'ikke kjøpbar'}  Yahoo: {i['yahoo_navn'][:36]}")
print("   ingen kurser: " + (", ".join(n for n, i in INFO.items() if not i["kurs"]) or "ingen") + "\n")

gld = til_usd(hent("GLD"))["adj_usd"]
gdx = til_usd(hent("GDX"))["adj_usd"]
gdxj = til_usd(hent("GDXJ"))["adj_usd"]


# ------------------------------------------------------------ regnskapspanel
f = pd.read_csv("serier/regnskap_sec.csv", dtype={"start": str}, keep_default_na=False)
f = f[f.skjema.isin(["10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A"]) & f.selskap.isin(PRIM)].copy()
f["kort"] = f.tagg.str.split(":").str[1]
f["slutt"] = pd.to_datetime(f.slutt)
f["start"] = pd.to_datetime(f.start.replace("", None))
f["innlevert"] = pd.to_datetime(f.innlevert)
f["verdi"] = pd.to_numeric(f.verdi, errors="coerce")
f = f.dropna(subset=["verdi"])
f["dager"] = (f.slutt - f.start).dt.days
f["aarlig"] = f.dager.between(300, 400)
f["instant"] = f.start.isna()
f = f[f.aarlig | f.instant]

# oppslag: (selskap, tagg, slutt, aarlig) -> liste av (innlevert, verdi, enhet), sortert
OPPSLAG = {}
for r in f[["selskap", "kort", "slutt", "aarlig", "innlevert", "verdi", "enhet"]].itertuples(index=False):
    OPPSLAG.setdefault((r.selskap, r.kort, r.slutt, r.aarlig), []).append((r.innlevert, r.verdi, r.enhet))
for v in OPPSLAG.values():
    v.sort(key=lambda x: x[0])

# rapporter: (selskap) -> liste av (innlevert, P)
RAPPORTER = {}
for (s, inn), g in f[f.aarlig].groupby(["selskap", "innlevert"]):
    RAPPORTER.setdefault(s, []).append((inn, g.slutt.max()))
for s in RAPPORTER:
    RAPPORTER[s].sort()
# forsidens aksjeantall per rapport: (selskap, innlevert) -> (dato, antall)
DEI = {}
for r in f[f.kort == "EntityCommonStockSharesOutstanding"].itertuples(index=False):
    gml = DEI.get((r.selskap, r.innlevert))
    if gml is None or r.slutt > gml[0] or (r.slutt == gml[0] and r.verdi > gml[1]):
        DEI[(r.selskap, r.innlevert)] = (r.slutt, r.verdi)


def tall(s, tagger, P, grense, aarlig, maate="foerste"):
    """Tallet for periode P, i dollar, fra den seneste rapporten levert på eller før grense."""
    funnet = []
    for t in tagger:
        liste = OPPSLAG.get((s, t, P, aarlig))
        if not liste:
            continue
        kjent = [x for x in liste if x[0] <= grense]
        if not kjent:
            continue
        _, v, enhet = kjent[-1]
        if enhet != "shares":
            v = v * fx_ved(enhet, P)
        funnet.append((t, v))
        if maate == "foerste":
            break
    if not funnet:
        return np.nan, ""
    if maate == "stoerst":
        return max(funnet, key=lambda x: abs(x[1]))[1], max(funnet, key=lambda x: abs(x[1]))[0]
    return funnet[0][1], funnet[0][0]


PANEL_CACHE = {}


def panel(s, grense):
    """Regnskapet for selskap s slik det var kjent på dato grense (innlevert <= grense)."""
    kjente = [x for x in RAPPORTER.get(s, []) if x[0] <= grense]
    if not kjente:
        return None
    siste_inn = kjente[-1][0]
    nokkel = (s, siste_inn)
    if nokkel in PANEL_CACHE:
        return PANEL_CACHE[nokkel]
    P = max(p for _, p in kjente)
    ut = None
    if P >= FRA_P:
        g = grense
        inn, inn_t = tall(s, INNTEKT, P, g, True, "stoerst")
        fjor = [p for (ss, t, p, a) in OPPSLAG if ss == s and a and t in INNTEKT
                and 340 <= (P - p).days <= 380]
        inn_f = tall(s, INNTEKT, max(fjor), g, True, "stoerst")[0] if fjor else np.nan
        drift, _ = tall(s, DRIFT, P, g, True)
        avskr, avskr_t = tall(s, AVSKR, P, g, True, "stoerst")
        avskr = abs(avskr)
        if np.isfinite(drift) and np.isfinite(avskr):
            ebitda, kilde = drift + avskr, "driftsresultat"
        else:
            fs, _ = tall(s, FOER_SKATT, P, g, True)
            fk, _ = tall(s, FINANSKOST, P, g, True)
            fi, _ = tall(s, FINANSINNT, P, g, True)
            if np.isfinite(fs) and np.isfinite(avskr):
                ebitda = fs + (abs(fk) if np.isfinite(fk) else 0) - (abs(fi) if np.isfinite(fi) else 0) + avskr
                kilde = "foer_skatt"
            else:
                ebitda, kilde = np.nan, "mangler"
        okf, _ = tall(s, OKF, P, g, True)
        capex, _ = tall(s, CAPEX, P, g, True, "stoerst")
        capex = abs(capex)
        kont, _ = tall(s, KONT, P, g, False)
        gt, _ = tall(s, GJELD_TOTAL, P, g, False)
        if np.isfinite(gt):
            gjeld, gkilde = gt, "total"
        else:
            gl, _ = tall(s, GJELD_LANG, P, g, False)
            gk, _ = tall(s, GJELD_KORT, P, g, False)
            if np.isfinite(gl) or np.isfinite(gk):
                gjeld, gkilde = np.nansum([gl, gk]), "deler"
            else:
                gjeld, gkilde = 0.0, "ingen_tagg"
        eiend, _ = tall(s, EIEND, P, g, False)
        dei = DEI.get((s, siste_inn))
        if dei is not None:
            aksjer, aksjedato, akilde = dei[1], dei[0], "forside"
        else:
            aksjer, _ = tall(s, AKSJER_P, P, g, False)
            aksjedato, akilde = P, "P"
            if not np.isfinite(aksjer):
                aksjer, _ = tall(s, AKSJER_SNITT, P, g, True)
                akilde = "snitt"
        ut = dict(P=P, innlevert=siste_inn, inntekt=inn, inntekt_tagg=inn_t, inntekt_fjor=inn_f,
                  ebitda=ebitda, ebitda_kilde=kilde, avskr=avskr, avskr_tagg=avskr_t, okf=okf, capex=capex,
                  kont=kont, gjeld=gjeld, gjeld_kilde=gkilde, eiend=eiend, aksjer=aksjer,
                  aksjedato=aksjedato, aksjer_kilde=akilde)
    PANEL_CACHE[nokkel] = ut
    return ut


def splittfaktor(s, fra):
    """Produktet av splitter (nye aksjer per gammel) etter dato fra, til i dag."""
    return float(np.prod([x for d, x in SPLITT[s] if d > fra])) if SPLITT[s] else 1.0


def mkap(s, dato, panel_):
    """Markedsverdi i dollar med siste sluttkurs før dato (strengt før hvis streng=True)."""
    k = MKURS[s][MKURS[s].index <= dato]
    if not len(k) or not np.isfinite(panel_["aksjer"]):
        return np.nan
    return float(k.iloc[-1]) * panel_["aksjer"] * splittfaktor(s, panel_["aksjedato"])


# ------------------------------------------------------------ hjelpeserier
def uke(s):
    return s.resample("W-FRI").last().dropna()


def mndslutt(s):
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


MAANEDER = pd.period_range("2018-01", SISTE_MND, freq="M")


MAN = pd.read_csv("config/regime_manuell.csv", sep=";", dtype=str, keep_default_na=False)
if "ressurser_mi_inkl_moz" not in MAN.columns:
    MAN["ressurser_mi_inkl_moz"] = ""
for c in ["regnskapsaar", "produksjon_koz", "reserver_moz", "ressurser_mi_moz", "ressurser_inf_moz",
          "ressurser_mi_inkl_moz",
          "aisc_usd_oz", "gullandel_inntekt", "gruver_i_drift", "oppkjoept_moz"]:
    MAN[c] = pd.to_numeric(MAN[c].str.replace(",", "."), errors="coerce")
MAN["publisert"] = pd.to_datetime(MAN.publisert, errors="coerce")
ukjente = sorted(set(MAN.selskap) - set(kand.navn) - set(pd.read_csv("config/gullgruver_kandidater.csv", sep=";",
                                                                      dtype=str, keep_default_na=False).navn))
if ukjente:
    print(f"   ADVARSEL: navn i regime_manuell.csv som ikke står i kandidatlisten: {ukjente}")
FRASER = pd.read_csv("config/fraser_iai.csv", sep=";", dtype=str, keep_default_na=False)
FRASER["iai"] = pd.to_numeric(FRASER.iai.str.replace(",", "."), errors="coerce")
FRASER["publisert"] = pd.to_datetime(FRASER.publisert, errors="coerce")
print(f"Coworks tall: {len(MAN)} rader for {MAN.selskap.nunique()} selskaper; Fraser: {len(FRASER)} rader, "
      f"{FRASER.land.nunique()} land\n")


def iai(land, grense):
    for navn in (land, land.split("/")[0]):
        g = FRASER[(FRASER.land == navn) & (FRASER.publisert <= grense)].dropna(subset=["iai"])
        if len(g):
            return float(g.sort_values(["publisert", "surveyaar"]).iai.iloc[-1])
    return np.nan


def geografi(tekst, grense):
    deler = []
    for x in tekst.split("|"):
        if ":" in x:
            land, andel = x.rsplit(":", 1)
            deler.append((land.strip(), float(andel)))
    if not deler:
        return np.nan
    dekket = [(a, iai(l, grense)) for l, a in deler]
    dekket = [(a, v) for a, v in dekket if np.isfinite(v)]
    tot = sum(x for _, x in deler)
    if not dekket or sum(a for a, _ in dekket) < 0.8 * tot:
        return np.nan
    return sum(a * v for a, v in dekket) / sum(a for a, _ in dekket)


def rr_total(r):
    """Reserver + M&I + antatte. Oppgir selskapet M&I INKLUSIVE reserver
    (ressurser_mi_inkl_moz), er summen M&I inkl. + antatte: samme størrelse,
    uten å trekke fra noe (del 13, tillegg 05.12.2026 15:18)."""
    if np.isfinite(r.ressurser_mi_moz):
        return r.reserver_moz + r.ressurser_mi_moz + r.ressurser_inf_moz
    return r.ressurser_mi_inkl_moz + r.ressurser_inf_moz


def manuell(s, grense):
    g = MAN[(MAN.selskap == s) & (MAN.publisert <= grense) & (MAN.regnskapsaar >= 2018)]
    if g.empty:
        return None
    r = g.sort_values(["regnskapsaar", "publisert"]).iloc[-1]
    if (grense - r.publisert).days > MAKS_ALDER_MAN:
        return None
    f = g[g.regnskapsaar == r.regnskapsaar - 1]
    # GEO-regelen (del 13, tillegg 05.12.2026 15:42): produksjon eller AISC i
    # gullekvivalenter brukes bare når gullandelen av inntekten er minst 0,80
    # (ukjent gullandel = ikke brukt). Merket i merknad som «GEO-produksjon» /
    # «GEO-AISC» (Coworks tidligere form «GEO: produksjonen» godtas også).
    gull_ok = np.isfinite(r.gullandel_inntekt) and r.gullandel_inntekt >= 0.80
    prod = r.produksjon_koz
    aisc = r.aisc_usd_oz
    if re.search(r"GEO-produksjon|GEO: produksjonen", r.merknad) and not gull_ok:
        prod = np.nan
    if re.search(r"GEO-AISC", r.merknad) and not gull_ok:
        aisc = np.nan
    rr = rr_total(r)
    funn = np.nan
    if len(f):
        f = f.sort_values("publisert").iloc[-1]
        rr_f = rr_total(f)
        if rr_f > 0:
            funn = (rr - rr_f - r.oppkjoept_moz) / rr_f
    return dict(aar=int(r.regnskapsaar),
                reservelevetid=r.reserver_moz * 1000 / prod if prod > 0 else np.nan,
                kostnad=-aisc, geografi=geografi(r.land_produksjon, grense),
                diversifisering=r.gruver_i_drift, spesialisering=r.gullandel_inntekt, funn=funn,
                reserver_moz=r.reserver_moz, rr_moz=rr)


def egenskaper(m):
    """Universet og egenskapene ved månedsslutt m. Kurser bare før rebalanseringsdagen
    (bortsett fra prisingen, som bruker dagens sluttkurs og aldri går inn i et signal
    for samme måned); regnskap levert senest to dager før."""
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
        pan = panel(n, dag - pd.Timedelta(days=2))
        if pan is None or (dag - pan["P"]).days > MAKS_ALDER or not (pan["inntekt"] >= MIN_INNTEKT):
            continue
        man = manuell(n, dag - pd.Timedelta(days=2))
        if man is None:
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
        mk_foer = mkap(n, dag - pd.Timedelta(days=1), pan)
        mk_dag = mkap(n, dag, pan)
        ev = mk_dag + pan["gjeld"] - (pan["kont"] if np.isfinite(pan["kont"]) else 0.0)
        verd = np.log(ev / pan["ebitda"]) if (pan["ebitda"] > 0 and ev > 0) else np.nan
        inn = pan["inntekt"]
        rader[n] = dict(
            oms=oms, storrelse_oms=np.log(max(oms, 1.0)), momentum=mom, saeregen=saer,
            fall=1 - foer.iloc[-1] / topp, beta_gull=beta, mkap=mk_foer, mkap_dag=mk_dag, ev=ev,
            verdsettelse=verd, P=pan["P"].date(), ebitda_kilde=pan["ebitda_kilde"], gjeld_kilde=pan["gjeld_kilde"],
            storrelse=np.log(inn),
            margin=pan["ebitda"] / inn,
            kontantstrom=(pan["okf"] - pan["capex"]) / inn,
            soliditet=((pan["kont"] if np.isfinite(pan["kont"]) else 0.0) - pan["gjeld"]) / pan["eiend"],
            vekst=inn / pan["inntekt_fjor"] - 1 if pan["inntekt_fjor"] > 0 else np.nan,
            investering=pan["capex"] / pan["avskr"] if pan["avskr"] > 0 else np.nan,
            man_aar=man["aar"], ev_per_oz_reserve=ev / (man["reserver_moz"] * 1e6) if man["reserver_moz"] > 0 else np.nan,
            ev_per_oz_rr=ev / (man["rr_moz"] * 1e6) if man["rr_moz"] > 0 else np.nan,
            **{e: man[e] for e in EG_MAN})
    df = pd.DataFrame.from_dict(rader, orient="index")
    if df.empty:
        return df
    df = df[(df.oms >= MIN_OMS) & df.momentum.notna()].copy()
    df["kjoepbar"] = [INFO[n]["kjoepbar"] for n in df.index]
    df["region"] = [INFO[n]["region"] for n in df.index]
    df["stor"] = df.mkap.rank(ascending=False, na_option="bottom") <= N_STORE
    return df


print("Regner universet og egenskapene måned for måned ...")
EG = {m: egenskaper(m) for m in MAANEDER}
EG = {m: d for m, d in EG.items() if len(d) >= 9}
MND_LISTE = sorted(EG)
if not MND_LISTE:
    n_maks = max((len(egenskaper(m)) for m in MAANEDER[-24:]), default=0)
    print(f"\nINGEN MÅNEDER med minst 9 selskaper i 2b-universet (flest de siste 24 månedene: {n_maks}). "
          "Venter på flere tall fra Cowork.")
    sys.exit(0)

# regnskapspanelet slik det ble kjent, én rad per rapport (til kontroll)
rad = []
for s in PRIM:
    for inn, _ in RAPPORTER.get(s, []):
        p = panel(s, inn)
        if p is not None:
            rad.append(dict(selskap=s, **p))
pd.DataFrame(rad).to_csv("sonder/regime_fase2b_regnskap.csv", index=False)

# ------------------------------------------------------------ dekning
print("\nDEKNING (snitt per måned)")
ANT = {}
for aar in range(2018, SISTE_MND.year + 1):
    ms = [m for m in MND_LISTE if m.year == aar]
    if not ms:
        print(f"   {aar}: ingen måneder med minst 9 selskaper")
        continue
    n = np.mean([len(EG[m]) for m in ms])
    nk = np.mean([EG[m].kjoepbar.sum() for m in ms])
    nv = np.mean([EG[m].verdsettelse.notna().sum() for m in ms])
    ANT[aar] = (n, nk, nv)
    print(f"   {aar}: univers {n:5.1f}, kjøpbare {nk:5.1f}, med prising (EBITDA > 0) {nv:5.1f}")
siste = EG[MND_LISTE[-1]] if MND_LISTE else pd.DataFrame()
if len(siste):
    print(f"\nEBITDA-kilde siste måned ({MND_LISTE[-1]}): " + ", ".join(f"{k} {v}" for k, v in siste.ebitda_kilde.value_counts().items()))
    print(f"Gjeld-kilde siste måned: " + ", ".join(f"{k} {v}" for k, v in siste.gjeld_kilde.value_counts().items()))
    print(f"\nKONTROLL SISTE MÅNED ({MND_LISTE[-1]}): markedsverdi og EV i mrd. dollar")
    for n, r in siste.sort_values("mkap_dag", ascending=False).iterrows():
        evx = np.exp(r.verdsettelse) if np.isfinite(r.verdsettelse) else np.nan
        print(f"   {n:22} P {r.P}  mkap {r.mkap_dag / 1e9:7.2f}  EV {r.ev / 1e9:7.2f}  EV/EBITDA {evx:6.1f}  "
              f"({r.ebitda_kilde}, gjeld {r.gjeld_kilde})")
print("\nKONTROLL ADR (markedsverdi med New York-kursen delt på med Johannesburg; 1,0 = ADR 1:1):")
for n, (t, kurs_us, spl) in KONTROLL_ADR.items():
    kv = []
    for m in MND_LISTE[::6]:
        if n not in EG[m].index:
            continue
        dag = MND[n].loc[m, "dato"]
        pan = panel(n, dag - pd.Timedelta(days=2))
        k1 = kurs_us[kurs_us.index <= dag]
        if len(k1):
            us = float(k1.iloc[-1]) * pan["aksjer"] * float(np.prod([x for d, x in spl if d > pan["aksjedato"]]) if spl else 1.0)
            kv.append(us / EG[m].loc[n, "mkap_dag"])
    if kv:
        print(f"   {n:22} {t:6} median {np.median(kv):6.2f}  (fra {min(kv):.2f} til {max(kv):.2f}, {len(kv)} måneder)")

print("\nCOWORKS EGENSKAPER: antall selskaper med tall, snitt per måned")
for aar in sorted({m.year for m in MND_LISTE}):
    ms = [m for m in MND_LISTE if m.year == aar]
    print(f"   {aar}: " + ", ".join(f"{e} {np.mean([EG[m][e].notna().sum() for m in ms]):.1f}" for e in EG_MAN))
print("\nEV PER UNSE (dollar, median i universet, til informasjon): "
      + ", ".join(f"{aar} reserve {np.nanmedian(np.concatenate([EG[m].ev_per_oz_reserve.values for m in MND_LISTE if m.year == aar])):.0f}"
                  for aar in sorted({m.year for m in MND_LISTE})))
if BARE_DEKNING:
    print("\nDEKNINGSMODUS: stopper før θ og portene.")
    sys.exit(0)

# ------------------------------------------------------------ θ
THETA = []
for m in MND_LISTE:
    d = EG[m]
    r = dict(mnd=m)
    for e in EG_R:
        x = d[["verdsettelse", e]].astype(float).dropna()
        r[f"n_{e}"] = len(x)
        r[e] = x.verdsettelse.rank().corr(x[e].rank()) if len(x) >= MIN_THETA else np.nan
    THETA.append(r)
THETA = pd.DataFrame(THETA).set_index("mnd")
THETA.to_csv("sonder/regime_fase2b_theta.csv")
print(f"\nθ (rangkorrelasjon mellom log(EV/EBITDA) og egenskapen), snitt per år; minst {MIN_THETA} selskaper")
th_aar = THETA[EG_R].groupby(THETA.index.year).mean()
n_aar = THETA[[f"n_{e}" for e in EG_R]].groupby(THETA.index.year).mean().min(axis=1)
for y, r in th_aar.iterrows():
    print(f"   {y}: " + "  ".join(f"{e} {r[e]:+.2f}" for e in EG_R) + f"   (minste n {n_aar[y]:.0f})")


# ------------------------------------------------------------ port G3
def bh(p, q=0.10):
    p = np.asarray(p)
    o = np.argsort(p)
    k = max([i + 1 for i in range(len(p)) if p[o[i]] <= q * (i + 1) / len(p)], default=0)
    ok = np.zeros(len(p), bool)
    ok[o[:k]] = True
    return ok


def kvartal_snitt(serie, slutt_mnd):
    g = []
    for m in serie.index:
        k = m
        while k.month not in slutt_mnd:
            k += 1
        g.append(k)
    s = serie.groupby(g)
    return s.mean().where(s.count() >= 2)


def g3(blokk):
    rader = []
    for e in EG_R:
        q = kvartal_snitt(THETA[e], FORSKYVNINGER[HOVED]).dropna().values
        T = len(q)
        if T < 8:
            rader.append(dict(egenskap=e, kvartaler=T, p=np.nan, ak1=np.nan, snitt=np.nan))
            continue
        stat = pd.Series(q).rolling(4).mean().var()
        null = []
        for _ in range(2000):
            start = rng.integers(0, T, size=int(np.ceil(T / blokk)))
            idx = np.concatenate([(s + np.arange(blokk)) % T for s in start])[:T]
            null.append(pd.Series(q[idx]).rolling(4).mean().var())
        p = (np.sum(np.array(null) >= stat) + 1) / 2001
        rader.append(dict(egenskap=e, kvartaler=T, p=p, ak1=pd.Series(q).autocorr(1), snitt=q.mean(),
                          fra=q.min(), til=q.max()))
    df = pd.DataFrame(rader)
    # Benjamini-Hochberg bare over egenskapene som har θ i minst 8 kvartaler
    # (del 13, Frodes innsnevring 05.12.2026): en egenskap uten tall er ingen test.
    df["bestaar"] = False
    ok = df.p.notna()
    if ok.any():
        df.loc[ok, "bestaar"] = bh(df.loc[ok, "p"].values)
    return df


print("\nPORT G3: skifter prisene på egenskapene (θ) mer enn tilfeldig? (blokker på 4 kvartaler, del 13)")
G3 = g3(4)
for _, r in G3.iterrows():
    print(f"   {r.egenskap:13} {r.kvartaler} kvartaler, snitt θ {r.snitt:+.2f} (fra {r.get('fra', np.nan):+.2f} til "
          f"{r.get('til', np.nan):+.2f}), autokorrelasjon {r.ak1:+.2f}, p {r.p:.3f}, "
          f"{'BESTÅR' if r.bestaar else 'består ikke'}")
print(f"   AVGJØRELSE G3: {'skift finnes' if G3.bestaar.any() else 'ingen skift utover tilfeldighet'}")
G3b = g3(2)
print("   Til sammenligning, blokker på 2 kvartaler (avgjør ikke): "
      + ", ".join(f"{r.egenskap} p {r.p:.3f}{' består' if r.bestaar else ''}" for _, r in G3b.iterrows()))


# ------------------------------------------------------------ motorene
def zrang(x):
    r = x.rank()
    return ((r - r.mean()) / r.std(ddof=0)).fillna(0.0)


def premie(d, r, e):
    x = d[e].astype(float)
    r = r.reindex(d.index)
    ok = r.notna() & x.notna()
    x, r = x[ok], r[ok]
    if len(x) < 9:
        return np.nan
    q = x.rank(pct=True)
    return r[q > 2 / 3].mean() - r[q <= 1 / 3].mean()


def _gyldig(n):
    mm = MND[n]
    slutt = mm.index.to_timestamp(how="end").normalize()
    ok = (slutt - pd.DatetimeIndex(mm["dato"])).days <= 7
    return mm["kurs"].where(ok)


PX = pd.DataFrame({n: _gyldig(n) for n in PRIM})


def avk(navn, m0, m1):
    navn = list(navn)
    if m0 not in PX.index or m1 not in PX.index:
        return pd.Series(np.nan, index=navn)
    return (PX.loc[m1, navn] / PX.loc[m0, navn] - 1).astype(float)


def fond(m0, m1):
    r = FOND_M.loc[m1] / FOND_M.loc[m0] - 1
    return 0.5 * r["GDX"] + 0.5 * r["GDXJ"]


def gull(m0, m1):
    return GLD_M.loc[m1] / GLD_M.loc[m0] - 1


PREM = []
for m in MND_LISTE:
    if m + 1 > SISTE_MND:
        continue
    r = avk(EG[m].index, m, m + 1)
    PREM.append(dict(mnd=m, **{e: premie(EG[m], r, e) for e in EG_B + EG_R}))
PREM = pd.DataFrame(PREM).set_index("mnd")


def skaar(motor, m):
    d = EG[m]
    if motor == "C":
        th = THETA[EG_R]
        ny = th[(th.index >= m - 3) & (th.index <= m - 1)]
        gml = th[(th.index >= m - 15) & (th.index <= m - 4)]
        dth = pd.Series(0.0, index=EG_R)
        for e in EG_R:
            if ny[e].notna().sum() >= 2 and gml[e].notna().sum() >= 9:
                dth[e] = ny[e].mean() - gml[e].mean()
        if dth.abs().sum() == 0:
            return None, None
        w = dth / dth.abs().sum()
        return sum(w[e] * zrang(d[e].astype(float)) for e in EG_R), w
    eg = EG_B if motor == "B" else EG_R
    hist = PREM[(PREM.index <= m - 2) & (PREM.index >= m - 13)]
    if len(hist) < 12 or hist[eg].isna().any().any():
        return None, None
    mu = hist[eg].mean()
    w = mu / mu.abs().sum()
    return sum(w[e] * zrang(d[e].astype(float)) for e in eg), w


META = {}


def krympet(d):
    b = d["beta_gull"].astype(float)
    return 0.6 * b + 0.4 * b.mean()


def meta(m):
    if m not in META:
        d = EG[m]
        META[m] = (d["region"].to_dict(), {k: bool(v) for k, v in d["stor"].items()},
                   {k: bool(v) for k, v in d["kjoepbar"].items()}, krympet(d),
                   list(d.index[d.kjoepbar.astype(bool)]))
    return META[m]


def regler_ok(sel, reg, stor, N):
    rc = pd.Series([reg[n] for n in sel]).value_counts()
    nst = sum(stor[n] for n in sel)
    return len(sel) == N and nst >= 2 and len(sel) - nst >= 2 and len(rc) >= 3 and rc.max() <= int(np.floor(0.4 * N))


def velg(rekke, m, N, beholdt):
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
    for _ in range(50):
        w = np.clip(w / w.sum(), lo, hi)
    w = w / w.sum()
    ok = abs(w @ beta - maal) < 0.02 and w.max() <= hi + 1e-6
    return w, ok


def laas_med_bytte(sel, rekke, m, N):
    """Låsingen fra del 11: inntil tre bytter når vektene alene ikke når målet."""
    reg, stor, kj, bk, kb = meta(m)
    maal = bk.loc[kb].mean()
    plass = {n: i for i, n in enumerate(rekke)}
    sel = list(sel)
    bytter = 0
    while True:
        w, ok = laas(bk.loc[sel].values, maal, LO, HI)
        if ok or bytter >= 3:
            return sel, w, ok, bytter
        for_lav = w @ bk.loc[sel].values < maal
        ut_kand = sorted([n for n in sel if (bk[n] < maal) == for_lav], key=lambda n: -plass[n])
        inn_kand = sorted([n for n in kb if n not in sel and (bk[n] > maal) == for_lav], key=lambda n: plass[n])
        par = next(((u, i) for u in ut_kand for i in inn_kand
                    if regler_ok([x for x in sel if x != u] + [i], reg, stor, N)), None)
        if par is None:
            return sel, w, ok, bytter
        sel = [x for x in sel if x != par[0]] + [par[1]]
        bytter += 1


def kjor(motor, maaneder, N=N_PORT, tilfeldig=False):
    rader, forrige_w, forrige_slutt = [], {}, None
    for i, m in enumerate(maaneder[:-1]):
        m1 = maaneder[i + 1]
        if m not in EG or m1 > SISTE_MND:
            continue
        d = EG[m]
        if tilfeldig:
            rekke = list(rng.permutation(d.index))
        else:
            s, _ = skaar(motor, m)
            if s is None:
                continue
            rekke = list(s.sort_values(ascending=False).index)
        sel, brudd = velg(rekke, m, N, [] if tilfeldig else list(forrige_w))
        if len(sel) < 3:
            continue
        sel, w, ok, bytter = laas_med_bytte(sel, rekke, m, N)
        _, stor_m, _, _, kb = meta(m)
        w = pd.Series(w, index=sel)
        r = avk(kb, m, m1)
        r_u = r.mean()
        r_sel = r.reindex(sel).fillna(r_u)
        brutto = float((w * r_sel).sum())
        gammel = forrige_slutt if forrige_slutt is not None else pd.Series(dtype=float)
        kost = 0.0
        for n in set(w.index) | set(gammel.index):
            dv = abs(w.get(n, 0.0) - gammel.get(n, 0.0))
            kost += dv * ((KOST_STOR if stor_m.get(n, False) else KOST_LITEN) + KOST_VALUTA)
        drift = w * (1 + r_sel)
        forrige_slutt = drift / drift.sum()
        forrige_w = dict(w)
        rader.append(dict(motor=motor, N=N, fra=str(m), til=str(m1), brutto=brutto, netto=brutto - kost,
                          kost=kost, univers=r_u, fond=fond(m, m1), gull=gull(m, m1), n_univers=len(kb),
                          laast=ok, bytter=bytter, brudd=brudd, mangler=int(r.reindex(sel).isna().sum()),
                          beholdning="|".join(f"{n}:{w[n]:.3f}" for n in sel)))
    return pd.DataFrame(rader)


def oppsummer(df, per_aar=4):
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
                korr_gull=np.corrcoef(eks_n, df.gull)[0, 1] if len(df) > 2 else np.nan,
                kost_aar=df.kost.mean() * per_aar, ikke_laast=int((~df.laast).sum()),
                bytter=int(df.bytter.sum()), brudd=int(df.brudd.sum()))


def skriv(navn, o):
    if not o:
        print(f"   {navn}: ingen perioder")
        return
    print(f"   {navn:28} {o['fra']} til {o['til']} ({o['perioder']}): portefølje {100 * o['netto_aar']:+.1f} %/år netto, "
          f"univers {100 * o['univers_aar']:+.1f}, GDX/GDXJ {100 * o['fond_aar']:+.1f} | mer enn univers "
          f"{100 * o['eks_netto']:+.1f} netto ({100 * o['eks_brutto']:+.1f} brutto), IR {o['ir']:+.2f}, "
          f"korr. gull {o['korr_gull']:+.2f}, kostnad {100 * o['kost_aar']:.1f}/år, ikke låst {o['ikke_laast']}, "
          f"bytter {o['bytter']}, regelbrudd {o['brudd']}")


snitt_kj = np.mean([EG[m].kjoepbar.sum() for m in MND_LISTE if m >= pd.Period("2020-01", "M")])
KJOR_G4 = snitt_kj >= 15
print(f"\nDEKNINGSKRAV FOR G4: {snitt_kj:.1f} kjøpbare selskaper i snitt per måned fra januar 2020 "
      f"({'minst 15, G4 kjøres' if KJOR_G4 else 'under 15, G4 venter på fase 2b'})")

RES, ALLE = {}, []
if KJOR_G4:
    print("\nMOTORENE (kvartalsvis, 8 selskaper, alt i dollar, samme rebalanseringer for alle motorer)")
    FORSTE = {}
    for fsk, mnd in FORSKYVNINGER.items():
        km = [m for m in MND_LISTE if m.month in mnd]
        c_ok = [m for m in km if skaar("C", m)[0] is not None and skaar("B", m)[0] is not None]
        if not c_ok:
            continue
        km = [m for m in km if m >= c_ok[0]]
        FORSTE[fsk] = km
        for motor in ("C", "B", "B_regnskap"):
            df = kjor(motor, km)
            df["forskyvning"] = fsk
            ALLE.append(df)
            RES[(motor, fsk)] = oppsummer(df)
            skriv(f"{motor} {fsk}", RES[(motor, fsk)])

    print("\nTILFELDIGE PORTEFØLJER (1000, hovedforskyvningen, før kostnader, samme regler)")
    qm = FORSTE[HOVED]
    tilf = np.array([(lambda df: (df.brutto - df.univers).mean() * 4)(kjor("tilfeldig", qm, tilfeldig=True))
                     for _ in range(1000)])
    for motor in ("C", "B", "B_regnskap"):
        o = RES[(motor, HOVED)]
        pct = (tilf < o["eks_brutto"]).mean() * 100
        o["persentil"] = pct
        print(f"   {motor:10}: brutto mer enn univers {100 * o['eks_brutto']:+.1f} %/år, persentil {pct:.0f} "
              f"(tilfeldige: median {100 * np.median(tilf):+.1f}, 90-persentil {100 * np.percentile(tilf, 90):+.1f})")

    print("\nPORT G4: virker motor C?")
    oC, oB = RES[("C", HOVED)], RES[("B", HOVED)]
    medC = np.median([RES[("C", f)]["eks_netto"] for f in FORSTE])
    krav = {"netto over null (hoved)": oC["eks_netto"] > 0,
            "median tre forskyvninger over null": medC > 0,
            "over 90-persentilen av tilfeldige": oC["persentil"] > 90,
            "bedre enn motor B etter kostnader": oC["eks_netto"] > oB["eks_netto"]}
    for k, v in krav.items():
        print(f"   {k:38} {'ja' if v else 'NEI'}")
    print(f"   (hoved {100 * oC['eks_netto']:+.1f}, median {100 * medC:+.1f}, persentil {oC['persentil']:.0f}, "
          f"motor B {100 * oB['eks_netto']:+.1f}, B_regnskap {100 * RES[('B_regnskap', HOVED)]['eks_netto']:+.1f})")
    print(f"   AVGJØRELSE G4 (foreløpig, fase 2a): {'MOTOR C VIRKER' if all(krav.values()) else 'motor C virker ikke'}")
    for motor in ("C", "B"):
        k = RES[(motor, HOVED)]["korr_gull"]
        print(f"   kontroll {motor}: korrelasjon meravkastning mot gull {k:+.2f} "
              f"({'låsingen virker' if abs(k) < 0.2 else 'LÅSINGEN VIRKER IKKE FULLT UT'})")
    pd.concat(ALLE).to_csv("sonder/regime_fase2b_kvartal.csv", index=False)

univ = []
for m in MND_LISTE:
    d = EG[m].copy()
    d["mnd"] = str(m)
    univ.append(d)
pd.concat(univ).rename_axis("selskap").reset_index().to_csv("sonder/regime_fase2b_univers.csv", index=False)

if KJOR_G4 and SISTE_MND in EG:
    s, w = skaar("C", SISTE_MND)
    if w is not None:
        print(f"\nI DAG (rebalansering {SISTE_MND}, bare til informasjon, ikke en anbefaling):")
        print("   vekter motor C: " + ", ".join(f"{e} {w[e]:+.2f}" for e in EG_R))
        rekke = list(s.sort_values(ascending=False).index)
        sel, brudd = velg(rekke, SISTE_MND, N_PORT, [])
        sel, vv, ok, bytter = laas_med_bytte(sel, rekke, SISTE_MND, N_PORT)
        d = EG[SISTE_MND]
        for n, x in sorted(zip(sel, vv), key=lambda t: -t[1]):
            print(f"      {n:22} {100 * x:5.1f} %  {REGIONNAVN[d.loc[n, 'region']]:25} "
                  f"{'stor' if d.loc[n, 'stor'] else 'liten'}  beta gull {d.loc[n, 'beta_gull']:.2f}")
print("\nLagret sonder/regime_fase2b_theta.csv, _kvartal.csv, _univers.csv, _regnskap.csv")
