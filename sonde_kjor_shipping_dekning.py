# ---------------------------------------------------------------------------
# sonde_kjor_shipping_dekning: DEKNINGSSONDE for verdsettelsesregimer i
# shipping. Regner INGEN θ og ingen avkastning. Svarer bare på om det finnes
# nok selskaper med kurs og regnskap på tidspunktet til at metoden fra gull
# kan prøves. Forhåndsregistrert i notater/2026-12-05_verdsettelsesregimer_shipping.md
# (Frodes beslutning 05.12.2026 rundt 20:00: «Kjør. Det er ok å se på shipping på
# tvers av segmenter for hovedhypotesen. Segment kan være et av kriteriene»).
#
# Univers: config/shipping_univers.csv (74 selskaper, også avnoterte).
#
# Kilder og tid:
#   Kurser: Yahoo chart, dagsbarer. Yahoo merker dagsbaren med tidspunktet
#     for åpningen på børsen; datoen tas i børsens egen tidssone
#     (exchangeTimezoneName), så en dagsbar fra New York og en fra Oslo får
#     handelsdagens dato. Sommertid påvirker ikke en dato. Bare måneder
#     brukes her: et selskap er NOTERT i måned m hvis siste handelsdag i
#     måneden er senest 7 dager før månedens slutt, og KJØPBART hvis
#     medianen av daglig omsetning (alle noteringer summert, i dollar) de
#     siste 60 handelsdagene til og med månedens slutt er minst 0,5 MUSD
#     (samme grense som i gull).
#   ESEF (filings.xbrl.org): årsrapporter for selskaper notert i Oslo,
#     København, Brussel og Milano. Registeret har ikke innleveringsdato for
#     eldre rapporter, så en rapport regnes som kjent fra dagen etter
#     periodeslutt + 120 dager (fristen for årsrapport er 4 måneder). Det er
#     forsiktig: de fleste leverer før.
#   SEC (serier/regnskap_sec_shipping.csv, hentes av Cowork med
#     REGNSKAP_SETT=shipping python3 regime_regnskap.py): bare 10-K, 20-F og
#     40-F. Kjent fra dagen etter «innlevert» (dato på amerikansk østkyst).
#   Et regnskap teller i måned m hvis det er kjent senest 2 dager før
#     månedens slutt og perioden sluttet høyst 18 måneder før.
#
# FULLT REGNSKAP betyr at årsrapporten har egenkapital, kontanter, gjeld og
# aksjetall. Driftskontantstrøm og varige driftsmidler telles også, men
# kreves ikke.
#
# Utdata: sonder/shipping_dekning.txt, sonder/shipping_dekning_mnd.csv,
#         sonder/shipping_dekning_selskap.csv
# Kjøres: SHIPPING_CACHE=<mappe> python3 sonde_kjor_shipping_dekning.py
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

OSLO = ZoneInfo("Europe/Oslo")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
START = dt.datetime(2017, 1, 1, tzinfo=dt.timezone.utc)
CACHE = os.environ.get("SHIPPING_CACHE")
MIN_OMS = 0.5e6
FRA_M, TIL_M = pd.Period("2018-01", "M"), pd.Period("2026-11", "M")
REGEL_FRA = pd.Period("2019-07", "M")      # månedene beslutningsregelen gjelder
MIN_TOTALT, MIN_SEGMENT, ANDEL = 24, 5, 0.80
HOVEDSEGMENT = ["tank", "toerrbulk", "container", "gass"]
API = "https://filings.xbrl.org/api"
LAND = {".OL": "NO", ".CO": "DK", ".BR": "BE", ".MI": "IT", ".DE": "DE"}

UTTEKST = []


def ut(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    UTTEKST.append(s)


def hent_url(url, timeout=90, **kw):
    for forsok in range(5):
        try:
            r = requests.get(url, timeout=timeout, **kw)
            if r.status_code in (200, 404):
                return r
        except requests.RequestException:
            pass
        time.sleep(3 * (forsok + 1))
    raise RuntimeError(f"{url}: ingen svar")


def cachet(navn, hent):
    fil = os.path.join(CACHE, navn) if CACHE else None
    if fil and os.path.exists(fil):
        return json.load(open(fil))
    j = hent()
    if fil:
        os.makedirs(os.path.dirname(fil), exist_ok=True)
        json.dump(j, open(fil, "w"))
    return j


# ------------------------------------------------------------------ Yahoo
def yahoo(sym):
    def hent():
        r = hent_url(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}",
                     params={"period1": int(START.timestamp()), "period2": int(time.time()),
                             "interval": "1d"}, headers=UA, timeout=60)
        time.sleep(0.25)
        return r.json()
    j = cachet(f"yahoo/{sym.replace('=', '_')}.json", hent)
    res = (j.get("chart") or {}).get("result")
    if not res or not res[0].get("timestamp"):
        return None
    res = res[0]
    m = res["meta"]
    if m.get("dataGranularity") != "1d":
        raise ValueError(f"{sym}: ikke dagsbarer")
    tz = ZoneInfo(m["exchangeTimezoneName"])
    datoer = [dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(tz).date() for t in res["timestamp"]]
    q = res["indicators"]["quote"][0]
    df = pd.DataFrame({"close": q["close"], "vol": q["volume"]}, index=pd.DatetimeIndex(pd.to_datetime(datoer)))
    df = df[~df.index.duplicated(keep="last")].dropna(subset=["close"])
    df = df[df.close > 0].sort_index()
    df["vol"] = df["vol"].fillna(0)
    return None if df.empty else dict(df=df, cur=m.get("currency"),
                                      navn=m.get("longName") or m.get("shortName") or "",
                                      bors=m.get("fullExchangeName") or m.get("exchangeName") or "")


FX = {}


def i_usd(d):
    cur, skala = d["cur"], 1.0
    if cur in ("GBp", "GBX"):
        cur, skala = "GBP", 0.01
    if cur == "USD":
        return d["df"].close * d["df"].vol
    if cur not in FX:
        f = yahoo(f"{cur}USD=X")
        if f is None:
            raise ValueError(f"mangler valuta {cur}")
        FX[cur] = f["df"].close
    s = FX[cur]
    kurs = s.reindex(d["df"].index.union(s.index)).sort_index().ffill().bfill().reindex(d["df"].index)
    return d["df"].close * d["df"].vol * skala * kurs


GENERISK = {"inc", "corp", "corporation", "ltd", "limited", "plc", "co", "sa", "asa", "as", "lp", "llc",
            "holdings", "holding", "group", "the", "shipping", "maritime", "partners", "company", "and",
            "tankers", "carriers", "bulk", "lng", "ag", "nv", "a", "s"}


def kjerne(s):
    return set(re.findall(r"[a-z0-9]+", s.lower().replace("ø", "o").replace("æ", "ae"))) - GENERISK


def mnd_slutt(p):
    return p.to_timestamp(how="end").normalize()


# ------------------------------------------------------------------ 1. univers og kurser
U = pd.read_csv("config/shipping_univers.csv", sep=";", dtype=str, keep_default_na=False)
ut(f"DEKNINGSSONDE SHIPPING, kjørt {dt.datetime.now(OSLO):%d.%m.%Y %H:%M} norsk tid")
ut(f"Univers: {len(U)} selskaper. Segmenter: {U.segment.value_counts().to_dict()}\n")
ut("1. KURSER FRA YAHOO (kontroller at Yahoos navn er riktig selskap)")
MND = pd.period_range(FRA_M, TIL_M, freq="M")
NOTERT, KJOEP, SELSKAP = {}, {}, []
for k in U.itertuples():
    oms, funn = None, []
    for t in k.tickere.split("|"):
        d = yahoo(t)
        if d is None:
            funn.append(f"{t}: ingen data")
            continue
        o = i_usd(d)
        merk = ""
        if not (kjerne(d["navn"]) & kjerne(k.navn)):
            merk = "  NAVNET LIKNER IKKE"
        funn.append(f"{t}: {d['df'].index[0]:%Y-%m-%d} til {d['df'].index[-1]:%Y-%m-%d} {d['cur']} «{d['navn'][:34]}»{merk}")
        if merk:
            continue
        oms = o if oms is None else oms.add(o, fill_value=0)
    if oms is not None and k.aktiv_til:
        grense = mnd_slutt(pd.Period(k.aktiv_til, "M"))
        if oms.index[-1] > grense + pd.Timedelta(days=45):
            funn.append(f"data etter avnotering {k.aktiv_til}: kuttet")
        oms = oms[oms.index <= grense]
    if oms is not None and k.aktiv_fra:
        oms = oms[oms.index >= pd.Period(k.aktiv_fra, "M").to_timestamp()]
    n_mnd, n_kj = 0, 0
    if oms is not None and len(oms):
        med60 = oms.rolling(60, min_periods=20).median()
        for m in MND:
            e = mnd_slutt(m)
            s = oms[oms.index <= e]
            notert = len(s) > 0 and s.index[-1] >= e - pd.Timedelta(days=7) and s.index[-1].to_period("M") == m
            NOTERT[(k.navn, m)] = notert
            kj = bool(notert and med60[med60.index <= e].iloc[-1] >= MIN_OMS) if notert else False
            KJOEP[(k.navn, m)] = kj
            n_mnd += notert
            n_kj += kj
    ut(f"   {k.navn:32} {k.segment:12} notert {n_mnd:3d} mnd, kjøpbar {n_kj:3d}   " + " | ".join(funn))
    SELSKAP.append(dict(navn=k.navn, segment=k.segment, undersegment=k.undersegment,
                        mnd_notert=n_mnd, mnd_kjoepbar=n_kj, yahoo=" | ".join(funn)))


# ------------------------------------------------------------------ 2. ESEF
ut("\n2. ESEF (filings.xbrl.org): årsrapporter og hvilke tall som er merket")
FELT = {
    "egenkapital": r"^ifrs-full:(Equity|EquityAttributableToOwnersOfParent)$",
    "kontanter": r"^ifrs-full:CashAndCashEquivalents$",
    "gjeld": r"(?i)(^ifrs-full:(Noncurrent|Current|Longterm|Shortterm)?.*Borrowings|InterestBearing.*(Debt|Liabilit|Loan)|:.*Loans?Payable|:.*Debt)",
    "aksjer": r"(?i)(NumberOfSharesOutstanding|NumberOfSharesIssued|WeightedAverageShares|AdjustedWeightedAverageShares|NumberOfOrdinaryShares)",
    "kontantstroem": r"^ifrs-full:(CashFlowsFromUsedInOperatingActivities|NetCashFlowsFromUsedInOperatingActivities)",
    "anlegg": r"(?i)^ifrs-full:PropertyPlantAndEquipment$|:Vessels",
}
KREVES = ["egenkapital", "kontanter", "gjeld", "aksjer"]
FORK = {"egenkapital": "E", "kontanter": "K", "gjeld": "G", "aksjer": "A", "kontantstroem": "S", "anlegg": "D"}
ENH = {}
for land in sorted({LAND[s] for t in U.tickere for s in LAND if s in t}):
    def hent_land(land=land):
        enh, url, side = {}, f"{API}/filings?include=entity&filter[country]={land}&page[size]=500", 0
        while url and side < 15:
            j = hent_url(url, timeout=120).json()
            for e in j.get("included", []):
                if e.get("type") == "entity":
                    enh[e["id"]] = (e.get("attributes") or {}).get("name", "")
            url, side = (j.get("links") or {}).get("next"), side + 1
            time.sleep(0.4)
        return enh
    ENH.update({v.upper(): k for k, v in cachet(f"esef/enheter_{land}.json", hent_land).items()})
    time.sleep(0.4)

REGNSKAP = []          # (navn, kilde, periodeslutt, kjent_fra, {felt: bool})
for k in U[U.esef_navn != ""].itertuples():
    eid = ENH.get(k.esef_navn.upper())
    if eid is None:
        ut(f"   {k.navn:32} fant ikke enheten «{k.esef_navn}»")
        continue
    liste = cachet(f"esef/filings_{eid}.json",
                   lambda: hent_url(f"{API}/filings?filter[entity.id]={eid}&page[size]=100").json())
    rad = []
    for f in liste.get("data", []):
        a = f.get("attributes", {})
        slutt, url = a.get("period_end"), a.get("json_url")
        if not slutt or not url:
            continue
        u = url if url.startswith("http") else f"https://filings.xbrl.org{url}"
        begreper = cachet(f"esef/begreper_{f['id']}.json", lambda u=u: sorted(set(
            re.findall(r'"concept"\s*:\s*"([^"]+)"', hent_url(u, timeout=180).text))))
        har = {felt: any(re.search(mon, b) for b in begreper) for felt, mon in FELT.items()}
        slutt = pd.Timestamp(slutt[:10])
        REGNSKAP.append((k.navn, "ESEF", slutt, slutt + pd.Timedelta(days=121), har))
        rad.append(f"{slutt:%Y}:" + "".join(FORK[felt] if har[felt] else "." for felt in FELT))
    ut(f"   {k.navn:32} {len(rad)} rapporter  " + "  ".join(sorted(set(rad))))
ut("   (E egenkapital, K kontanter, G gjeld, A aksjetall, S driftskontantstrøm, D varige driftsmidler; punktum = mangler)")


# ------------------------------------------------------------------ 3. SEC
ut("\n3. SEC (10-K, 20-F, 40-F)")
SEC_FIL = "serier/regnskap_sec_shipping.csv"
SEC_HENTET = os.path.exists(SEC_FIL)
SEC_FELT = {
    "egenkapital": r"^(us-gaap:StockholdersEquity(IncludingPortionAttributableToNoncontrollingInterest)?|ifrs-full:Equity|ifrs-full:EquityAttributableToOwnersOfParent)$",
    "kontanter": r"^(us-gaap:CashAndCashEquivalentsAtCarryingValue|us-gaap:CashCashEquivalentsRestricted.*|ifrs-full:CashAndCashEquivalents)$",
    "gjeld": r"(LongTermDebt|DebtCurrent|DebtLongterm|Borrowings|SeniorNotes|NotesPayable|DebtInstrumentCarrying)",
    "aksjer": r"(EntityCommonStockSharesOutstanding|CommonStockSharesOutstanding|NumberOfSharesOutstanding|WeightedAverage.*Shares)",
    "kontantstroem": r"(NetCashProvidedByUsedInOperating|CashFlowsFromUsedInOperating)",
    "anlegg": r"(PropertyPlantAndEquipment|Vessels)",
}
if SEC_HENTET:
    f = pd.read_csv(SEC_FIL, dtype=str, keep_default_na=False)
    f = f[f.skjema.str.match(r"^(10-K|20-F|40-F)")]
    for (navn, innl), g in f.groupby(["selskap", "innlevert"]):
        slutt = pd.Timestamp(g.slutt.max())
        har = {felt: g.tagg.str.contains(mon, regex=True).any() for felt, mon in SEC_FELT.items()}
        REGNSKAP.append((navn, "SEC", slutt, pd.Timestamp(innl) + pd.Timedelta(days=1), har))
    for navn in sorted(f.selskap.unique()):
        r = [x for x in REGNSKAP if x[0] == navn and x[1] == "SEC"]
        ut(f"   {navn:32} {len(r)} årsrapporter  " + "  ".join(
            f"{x[2]:%Y}:" + "".join(FORK[felt] if x[4][felt] else "." for felt in SEC_FELT) for x in sorted(r, key=lambda x: x[2])))
    mangler = sorted(set(U[U.tickere.str.contains(r"(^|\|)[A-Z]+(\||$)")].navn) - set(f.selskap))
    ut(f"   Uten SEC-tall: {', '.join(mangler) if mangler else 'ingen'}")
else:
    ut(f"   {SEC_FIL} finnes ikke ennå. Cowork henter med REGNSKAP_SETT=shipping.")
    ut("   Til da regnes alle selskaper med amerikansk ticker som MULIG fullt regnskap (øvre grense).")

SEC_KAND = set(U[U.tickere.str.contains(r"(^|\|)[A-Z]+(\||$)")].navn)


def fullt(navn, m, kilde=None):
    e = mnd_slutt(m)
    for (n, kl, slutt, kjent, har) in REGNSKAP:
        if n == navn and (kilde is None or kl == kilde) and kjent <= e - pd.Timedelta(days=2) \
                and slutt >= e - pd.DateOffset(months=18) and all(har[x] for x in KREVES):
            return True
    return False


# ------------------------------------------------------------------ 4. måned for måned
ut("\n4. MÅNED FOR MÅNED (kjøpbare selskaper)")
rader = []
for m in MND:
    kj = [k for k in U.itertuples() if KJOEP.get((k.navn, m))]
    esef = [k for k in kj if fullt(k.navn, m, "ESEF")]
    sec = [k for k in kj if fullt(k.navn, m, "SEC")] if SEC_HENTET else []
    full = [k for k in kj if fullt(k.navn, m)] if SEC_HENTET else []
    mulig = [k for k in kj if fullt(k.navn, m) or (not SEC_HENTET and k.navn in SEC_KAND)]
    r = dict(mnd=str(m), notert=sum(NOTERT.get((k.navn, m), False) for k in U.itertuples()),
             kjoepbar=len(kj), esef_fullt=len(esef), sec_fullt=len(sec), fullt=len(full), mulig=len(mulig))
    grunnlag = full if SEC_HENTET else mulig
    for s in sorted(U.segment.unique()):
        r[f"seg_{s}"] = sum(k.segment == s for k in grunnlag)
    rader.append(r)
D = pd.DataFrame(rader)
D.to_csv("sonder/shipping_dekning_mnd.csv", index=False)
seg_kol = [c for c in D.columns if c.startswith("seg_")]
ut(f"   {'mnd':8} {'notert':>6} {'kjøpbar':>7} {'ESEF':>5} {'SEC':>5} {'fullt':>5} {'mulig':>5}   " +
   " ".join(f"{c[4:9]:>5}" for c in seg_kol))
for r in D.itertuples():
    if r.mnd.endswith(("-01", "-04", "-07", "-10")):
        ut(f"   {r.mnd:8} {r.notert:6d} {r.kjoepbar:7d} {r.esef_fullt:5d} {r.sec_fullt if SEC_HENTET else '-':>5} "
           f"{r.fullt if SEC_HENTET else '-':>5} {r.mulig:5d}   " + " ".join(f"{getattr(r, c):5d}" for c in seg_kol))
ut("   (segmentkolonnene teller «fullt» når SEC er hentet, ellers «mulig»)")


# ------------------------------------------------------------------ 5. beslutningsregel
ut("\n5. BESLUTNINGSREGEL (forhåndsregistrert)")
R = D[pd.PeriodIndex(D.mnd, freq="M") >= REGEL_FRA]
kol = "fullt" if SEC_HENTET else "mulig"
andel_tot = (R[kol] >= MIN_TOTALT).mean()
seg_ok = {s: (R[f"seg_{s}"] >= MIN_SEGMENT).mean() for s in HOVEDSEGMENT}
ut(f"   Måneder {REGEL_FRA} til {TIL_M}: {len(R)}. Grunnlag: «{kol}».")
ut(f"   Minst {MIN_TOTALT} selskaper: {andel_tot:.0%} av månedene (krav {ANDEL:.0%}). Median {R[kol].median():.0f}, minste {R[kol].min()}.")
for s, a in seg_ok.items():
    ut(f"   {s:10} minst {MIN_SEGMENT} selskaper: {a:.0%} av månedene. Median {R[f'seg_{s}'].median():.0f}.")
bestatt = andel_tot >= ANDEL and all(a >= ANDEL for a in seg_ok.values())
if not SEC_HENTET:
    ut(f"   FORELØPIG (øvre grense, SEC ikke hentet): {'kan bestå' if bestatt else 'STRYKER ALLEREDE, SEC-henting er unødvendig'}")
else:
    ut(f"   RESULTAT: {'BESTÅTT, videre til preregistrering av θ' if bestatt else 'STRØKET, shipping stoppes på dette grunnlaget'}")

pd.DataFrame(SELSKAP).to_csv("sonder/shipping_dekning_selskap.csv", index=False)
open("sonder/shipping_dekning.txt", "w").write("\n".join(UTTEKST) + "\n")
