# ---------------------------------------------------------------------------
# regime_regnskap: henter regnskapstall fra SEC (XBRL, companyfacts) for
# gullselskapene i config/gullgruver_kandidater.csv. Fase 2 i
# verdsettelsesregimer, vei 2 (Frodes valg 03.12.2026: «Kjør vei 2»).
#
# Kjøres:  SEC_UA="Navn epost@adresse" python3 regime_regnskap.py
# SEC krever en kontaktadresse i User-Agent. Skriptet leser den BARE fra
# miljøvariabelen SEC_UA og stopper hvis den mangler; adressen står ikke i
# koden.
#
# Hva som hentes:
#   1. SECs liste over tickere og CIK (company_tickers.json). Et selskap
#      kobles til en CIK med tickeren i kandidatlisten (uten børssuffiks),
#      ellers med navnet (alle ord i kandidatens navn må stå i SECs navn).
#      Koblingen skrives til serier/regnskap_sec_cik.csv og må kontrolleres.
#   2. companyfacts for hver CIK. Bare taggene i TAGGER under, bare fakta
#      med periodeslutt fra 2015, og bare fra årsrapporter (10-K, 20-F, 40-F
#      og endringer) og kvartalsrapporter (10-Q). Kvartalstall brukes ikke i
#      første omgang, men tas vare på.
#   Utdata: serier/regnskap_sec.csv i langt format, én rad per faktum:
#   selskap, cik, tagg, verdi, enhet, start, slutt, aar, del, skjema,
#   innlevert, ramme.
#
# TID: «innlevert» er datoen SEC mottok rapporten (dato, uten klokkeslett,
# amerikansk østkysttid). Et tall regnes som kjent fra dagen ETTER
# innlevert, så en rapport levert etter børsslutt aldri brukes samme dag.
# Det gjøres i sonden som bruker tallene, ikke her.
#
# Valuta: enheten står per faktum (USD, ZAR, CAD ...). Omregning gjøres i
# sonden, med valutakursen ved periodens slutt.
# ---------------------------------------------------------------------------

import json
import os
import re
import sys
import time

import pandas as pd
import requests

UA = os.environ.get("SEC_UA", "").strip()
if "@" not in UA:
    sys.exit("Sett SEC_UA til navn og e-postadresse, f.eks. SEC_UA=\"Navn adresse\" python3 regime_regnskap.py")
HODE = {"User-Agent": UA}
FRA = "2015-01-01"
SKJEMA = ("10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A", "10-Q", "10-Q/A")

TAGGER = {
    "us-gaap": [
        "Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
        "RevenueFromContractWithCustomerIncludingAssessedTax",
        "NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations",
        "PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireMiningAssets",
        "OperatingIncomeLoss",
        "DepreciationDepletionAndAmortization", "DepreciationAndAmortization", "DepreciationAmortizationAndAccretionNet",
        "CostDepreciationAmortizationAndDepletion",
        "CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
        "LongTermDebt", "LongTermDebtNoncurrent", "LongTermDebtCurrent", "DebtLongtermAndShorttermCombinedAmount",
        "LongTermDebtAndCapitalLeaseObligations", "DebtCurrent",
        "Assets", "NetIncomeLoss", "StockholdersEquity",
        "WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic",
        "CommonStockSharesOutstanding",
    ],
    "ifrs-full": [
        "Revenue", "RevenueFromContractsWithCustomers",
        "CashFlowsFromUsedInOperatingActivities", "CashFlowsFromUsedInOperatingActivitiesContinuingOperations",
        "PurchaseOfPropertyPlantAndEquipmentClassifiedAsInvestingActivities", "PurchaseOfPropertyPlantAndEquipment",
        "PurchaseOfPropertyPlantAndEquipmentIntangibleAssetsOtherThanGoodwillInvestmentPropertyAndOtherNoncurrentAssets",
        "ProfitLossFromOperatingActivities",
        "DepreciationAndAmortisationExpense", "AdjustmentsForDepreciationAndAmortisationExpense",
        "DepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss",
        "AdjustmentsForDepreciationAmortisationAndImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss",
        "CashAndCashEquivalents",
        "Borrowings", "NoncurrentPortionOfNoncurrentBorrowings", "CurrentPortionOfNoncurrentBorrowings",
        "LongtermBorrowings", "ShorttermBorrowings", "CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings",
        "NoncurrentBorrowings", "Assets", "ProfitLoss", "ProfitLossAttributableToOwnersOfParent",
        "Equity", "EquityAttributableToOwnersOfParent",
        "WeightedAverageShares", "AdjustedWeightedAverageShares", "NumberOfSharesOutstanding",
    ],
    "dei": ["EntityCommonStockSharesOutstanding"],
}


def hent(url):
    for forsok in range(4):
        r = requests.get(url, headers=HODE, timeout=60)
        if r.status_code == 200:
            time.sleep(0.15)
            return r
        if r.status_code == 404:
            return None
        time.sleep(2 * (forsok + 1))
    raise RuntimeError(f"{url}: {r.status_code}")


def ord_(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


kand = pd.read_csv("config/gullgruver_kandidater.csv", sep=";", dtype=str, keep_default_na=False)
tick = hent("https://www.sec.gov/files/company_tickers.json").json()
sec = pd.DataFrame(tick.values())
per_ticker = dict(zip(sec.ticker, zip(sec.cik_str, sec.title)))

kobling = []
for _, k in kand.iterrows():
    treff, hvordan = None, ""
    for t in [t for t in k.tickere.split("|") if t and "." not in t]:
        if t in per_ticker:
            treff, hvordan = per_ticker[t], f"ticker {t}"
            break
    if treff is None:
        ko = ord_(k.navn) - {"gold", "mining", "resources", "minerals", "the"} or ord_(k.navn)
        kandidater = sec[[ko <= ord_(tt) for tt in sec.title]]
        kandidater = kandidater.drop_duplicates("cik_str")
        if len(kandidater) == 1:
            treff, hvordan = (kandidater.cik_str.iloc[0], kandidater.title.iloc[0]), "navn"
        elif len(kandidater) > 1:
            hvordan = "flere navnetreff: " + "; ".join(kandidater.title.head(4))
    kobling.append(dict(selskap=k.navn, status=k.status, cik=treff[0] if treff else "",
                        sec_navn=treff[1] if treff else "", hvordan=hvordan))
kobling = pd.DataFrame(kobling)
kobling.to_csv("serier/regnskap_sec_cik.csv", index=False)
print("KOBLING TIL SEC (kontroller navnene):")
for _, r in kobling.iterrows():
    if r.cik != "" or r.hvordan:
        print(f"   {r.selskap:28} {str(r.cik):>8}  {r.sec_navn[:40]:40} ({r.hvordan})")
print(f"   {(kobling.cik != '').sum()} av {len(kobling)} koblet\n")

rader = []
for _, r in kobling[kobling.cik != ""].iterrows():
    cik = int(r.cik)
    res = hent(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json")
    if res is None:
        print(f"   {r.selskap}: ingen companyfacts")
        continue
    j = res.json()
    n0 = len(rader)
    for ns, tagger in TAGGER.items():
        fakta = j.get("facts", {}).get(ns, {})
        for tagg in tagger:
            if tagg not in fakta:
                continue
            for enhet, liste in fakta[tagg].get("units", {}).items():
                for f in liste:
                    if f.get("form") not in SKJEMA or f.get("end", "") < FRA:
                        continue
                    rader.append(dict(selskap=r.selskap, cik=cik, tagg=f"{ns}:{tagg}", verdi=f.get("val"),
                                      enhet=enhet, start=f.get("start", ""), slutt=f.get("end"),
                                      aar=f.get("fy"), del_=f.get("fp"), skjema=f.get("form"),
                                      innlevert=f.get("filed"), ramme=f.get("frame", "")))
    skjema = sorted({x["skjema"] for x in rader[n0:]})
    print(f"   {r.selskap:28} {len(rader) - n0:6d} fakta  {', '.join(skjema)}")

ut = pd.DataFrame(rader).rename(columns={"del_": "del"})
ut.to_csv("serier/regnskap_sec.csv", index=False)
print(f"\nLagret serier/regnskap_sec.csv ({len(ut)} fakta) og serier/regnskap_sec_cik.csv")
