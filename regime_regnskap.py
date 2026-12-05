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
#      ellers bare hvis SECs navn er LIKT kandidatens navn når selskapsformer
#      (Inc, Corp, Ltd, plc ...) er tatt bort. Rettet 03.12.2026 etter første
#      henting: et løsere navnetreff koblet «Regis», «Resolute», «Evolution»
#      og lignende til selskaper utenfor gruvedrift.
#      KONTROLL: hver kobling godtas bare hvis SECs bransjekode (SIC, fra
#      submissions) er gruvedrift: 1000, 1040, 1090 eller 6795. Andre koder
#      avvises og skrives ut. Koblingen skrives til serier/regnskap_sec_cik.csv.
#      MANUELLE KOBLINGER: selskaper som har en annen ticker i New York enn i
#      kandidatlisten og derfor falt ut av den strenge navnekontrollen.
#      Kontrollert av Cowork 03.12.2026: Centerra er «Centerra Gold Inc.»
#      (CIK 1854640), Skeena er «Skeena Resources Ltd» (CIK 1713748). De går
#      også gjennom bransjekontrollen. Aris Mining prøves med ARMN (ikke
#      kontrollert for hånd; bransjekontrollen avgjør).
#   2. companyfacts for hver CIK. Bare taggene i TAGGER under, bare fakta
#      med periodeslutt fra 2015, og bare fra årsrapporter (10-K, 20-F, 40-F
#      og endringer) og kvartalsrapporter (10-Q). Kvartalstall brukes ikke i
#      første omgang, men tas vare på.
#   3. UTVIDET 05.12.2026 (før noen resultater i fase 2a var sett): i tillegg
#      til TAGGER tas ALLE tagger i us-gaap og ifrs-full som passer MONSTER
#      under, men bare fra årsrapporter. Grunnen: med listen alene fikk bare
#      9 til 12 selskaper EBITDA. Newmont, Barrick, AngloGold og Gold Fields
#      viser ikke driftsresultat; Alamos, Aris, Caledonia, DRDGOLD og IAMGOLD
#      merker avskrivningene med andre tagger; B2Gold merker inntekten med en
#      annen tagg. Mønsteret tar med resultat før skatt, finanskostnader og
#      flere navn på inntekt, avskrivninger, investeringer og gjeld.
#      Hvilken tagg som brukes til hva, avgjøres i sonden, ikke her.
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
#
# SHIPPING (lagt til 05.12.2026): med REGNSKAP_SETT=shipping hentes samme
# tagger for selskapene i config/shipping_univers.csv, og utdata skrives til
# serier/regnskap_sec_shipping.csv og serier/regnskap_sec_shipping_cik.csv.
# Bransjekontrollen godtar da sjøtransport (SIC 4400 til 4499) og
# fraktformidling (4731). Et CIK i kolonnen «cik» i universlisten brukes
# direkte (bransjekoden skrives ut, men avviser ikke). Selskaper som ikke
# lenger står i SECs tickerliste (avnoterte), søkes opp med SECs navnesøk;
# bare et LIKT navn godtas. De som ikke finnes, skrives ut, og CIK kan føres
# for hånd i universlisten. Uten REGNSKAP_SETT er alt som før (gull).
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
AARLIG = ("10-K", "10-K/A", "20-F", "20-F/A", "40-F", "40-F/A")
MONSTER = re.compile(
    r"^(Revenue|SalesRevenue|OperatingIncome|ProfitLossFromOperating|OperatingProfit|GrossProfit"
    r"|Depreciation|Depletion|Amorti[sz]ation|AdjustmentsForDepreciation|AdjustmentsForAmorti|CostDepreciation"
    r"|IncomeLossFromContinuingOperationsBeforeIncomeTaxes|ProfitLossBeforeTax"
    r"|InterestExpense|FinanceCosts|FinanceIncome|InvestmentIncomeInterest|InterestIncome"
    r"|NetCashProvidedByUsedInOperating|CashFlowsFromUsedInOperating"
    r"|PaymentsToAcquire|PaymentsToDevelop|PaymentsForMin|PurchaseOfPropertyPlant|PurchaseOfMin|PurchaseOfExploration"
    r"|CashAndCashEquivalents|CashCashEquivalents"
    r"|LongTermDebt|DebtCurrent|DebtLongterm|DebtInstrumentCarrying|ShortTermBorrowings|Borrowings"
    r"|NoncurrentBorrowings|CurrentBorrowings|LongtermBorrowings|ShorttermBorrowings|CurrentPortionOfNoncurrentBorrowings"
    r"|NoncurrentPortionOfNoncurrentBorrowings|SeniorNotes|ConvertibleNotesPayable|LongTermNotesPayable)")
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


SELSKAPSFORMER = {"inc", "corp", "corporation", "ltd", "limited", "plc", "co", "company", "nl",
                  "sa", "saa", "s", "a", "the", "de", "del", "cia", "compania", "compa"}
SETT = os.environ.get("REGNSKAP_SETT", "gull")
if SETT == "shipping":
    KANDIDATER = "config/shipping_univers.csv"
    UT, UT_CIK = "serier/regnskap_sec_shipping.csv", "serier/regnskap_sec_shipping_cik.csv"
    GRUVE_SIC = {str(k) for k in range(4400, 4500)} | {"4731"}
    MANUELL_CIK, EKSTRA_TICKER = {}, {}
elif SETT == "gull":
    KANDIDATER = "config/gullgruver_kandidater.csv"
    UT, UT_CIK = "serier/regnskap_sec.csv", "serier/regnskap_sec_cik.csv"
    GRUVE_SIC = {"1000", "1040", "1090", "6795"}
    MANUELL_CIK = {"Centerra": 1854640, "Skeena": 1713748}
    EKSTRA_TICKER = {"Aris Mining": ["ARMN"]}
else:
    sys.exit(f"ukjent REGNSKAP_SETT: {SETT}")


def ord_(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def kjerne(s):
    return ord_(s) - SELSKAPSFORMER


kand = pd.read_csv(KANDIDATER, sep=";", dtype=str, keep_default_na=False)
if "cik" in kand.columns:
    MANUELL_CIK.update({r.navn: int(r.cik) for r in kand.itertuples() if r.cik.strip()})


def navnesok(navn):
    """SECs navnesøk (samme som søkefeltet på sec.gov). Gir (cik, navn) bare
    ved ETT treff med likt kjernenavn, ellers None."""
    try:
        r = hent("https://efts.sec.gov/LATEST/search-index?keysTyped=" + requests.utils.quote(navn))
        treff = [] if r is None else r.json().get("hits", {}).get("hits", [])
    except Exception as e:
        print(f"   navnesøk feilet for {navn}: {type(e).__name__}")
        return None
    like = {(int(h["_id"]), h["_source"].get("entity", "")) for h in treff
            if kjerne(h["_source"].get("entity", "")) == kjerne(navn)}
    return like.pop() if len(like) == 1 else None

tick = hent("https://www.sec.gov/files/company_tickers.json").json()
sec = pd.DataFrame(tick.values())
per_ticker = dict(zip(sec.ticker, zip(sec.cik_str, sec.title)))

kobling = []
for _, k in kand.iterrows():
    treff, hvordan = None, ""
    if k.navn in MANUELL_CIK:
        cik_m = MANUELL_CIK[k.navn]
        tittel = sec.loc[sec.cik_str == cik_m, "title"]
        treff, hvordan = (cik_m, tittel.iloc[0] if len(tittel) else ""), "manuell"
    for t in [] if treff else [t for t in k.tickere.split("|") if t and "." not in t] + EKSTRA_TICKER.get(k.navn, []):
        if t in per_ticker:
            treff, hvordan = per_ticker[t], f"ticker {t}"
            break
    if treff is None:
        kandidater = sec[[kjerne(tt) == kjerne(k.navn) for tt in sec.title]].drop_duplicates("cik_str")
        if len(kandidater) == 1:
            treff, hvordan = (kandidater.cik_str.iloc[0], kandidater.title.iloc[0]), "navn"
        elif len(kandidater) > 1:
            hvordan = "flere like navn, ikke koblet: " + "; ".join(kandidater.title.head(4))
    if treff is None and SETT == "shipping" and not hvordan:
        ns = navnesok(k.navn)
        if ns:
            treff, hvordan = ns, "navnesøk"
    sic, sic_tekst = "", ""
    if treff is not None:
        sub = hent(f"https://data.sec.gov/submissions/CIK{int(treff[0]):010d}.json")
        if sub is not None:
            sj = sub.json()
            sic, sic_tekst = str(sj.get("sic", "")), sj.get("sicDescription", "")
        if sic not in GRUVE_SIC and hvordan == "manuell":
            hvordan += f"; bransjekode {sic} {sic_tekst} (godtatt, ført for hånd)"
        elif sic not in GRUVE_SIC:
            hvordan += f"; AVVIST, bransjekode {sic} {sic_tekst}"
            print(f"   AVVIST {k.navn}: {treff[1]} har bransjekode {sic} ({sic_tekst})")
            treff = None
    kobling.append(dict(selskap=k.navn, status=k.status, cik=treff[0] if treff else "",
                        sec_navn=treff[1] if treff else "", sic=sic, sic_tekst=sic_tekst,
                        hvordan=hvordan))
kobling = pd.DataFrame(kobling)
kobling.to_csv(UT_CIK, index=False)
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
    for ns in ("us-gaap", "ifrs-full", "dei"):
        fakta = j.get("facts", {}).get(ns, {})
        for tagg in sorted(fakta):
            fast = tagg in TAGGER.get(ns, [])
            if not fast and not (ns != "dei" and MONSTER.match(tagg)):
                continue
            tillatt = SKJEMA if fast else AARLIG
            for enhet, liste in fakta[tagg].get("units", {}).items():
                for f in liste:
                    if f.get("form") not in tillatt or f.get("end", "") < FRA:
                        continue
                    rader.append(dict(selskap=r.selskap, cik=cik, tagg=f"{ns}:{tagg}", verdi=f.get("val"),
                                      enhet=enhet, start=f.get("start", ""), slutt=f.get("end"),
                                      aar=f.get("fy"), del_=f.get("fp"), skjema=f.get("form"),
                                      innlevert=f.get("filed"), ramme=f.get("frame", "")))
    skjema = sorted({x["skjema"] for x in rader[n0:]})
    print(f"   {r.selskap:28} {len(rader) - n0:6d} fakta  {', '.join(skjema)}")

ut = pd.DataFrame(rader).rename(columns={"del_": "del"})
ut.to_csv(UT, index=False)
print(f"\nLagret {UT} ({len(ut)} fakta) og {UT_CIK}")
