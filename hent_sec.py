# hent_sec: henter årsrapporter (10-K, 20-F, 40-F) fra SEC for gitte CIK-er
# og regnskapsår, med alle vedlegg i HTML (AIF, MD&A, regnskap), til
# kilder_sec/<cik>/<periode>_<skjema>_<levert>/ (ikke i git). Lager også en
# tekstversjon av hvert dokument (.txt) for søk. Brukes av Cowork til å lese
# tall for hånd til config/regime_manuell.csv.
# Kjøres:  SEC_UA="Navn epost@adresse" python3 hent_sec.py 1164727:2018-2021 [flere]
# Adressen leses bare fra miljøvariabelen SEC_UA.
import json, os, re, sys, time, pathlib, urllib.request

UA = os.environ.get("SEC_UA", "").strip()
if "@" not in UA:
    sys.exit("Sett SEC_UA til navn og e-postadresse")
ROT = pathlib.Path(__file__).parent / "kilder_sec"
SKJEMA = {"10-K", "20-F", "40-F", "10-K/A", "20-F/A", "40-F/A"}


def hent(url):
    for forsok in range(4):
        try:
            time.sleep(0.12)
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:
            if forsok == 3:
                raise
            time.sleep(2 + 3 * forsok)


def til_tekst(html):
    from bs4 import BeautifulSoup
    s = BeautifulSoup(html, "lxml")
    for t in s(["script", "style"]):
        t.decompose()
    for td in s.find_all(["td", "th"]):
        td.append(" | ")
    for br in s.find_all(["br", "p", "div", "tr", "li", "h1", "h2", "h3", "h4"]):
        br.append("\n")
    tekst = s.get_text()
    tekst = re.sub(r"[ \t\xa0]+", " ", tekst)
    tekst = re.sub(r"( \| )+\n", "\n", tekst)
    return re.sub(r"\n\s*\n+", "\n", tekst)


def innleveringer(cik):
    sub = json.loads(hent(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
    blokker = [sub["filings"]["recent"]]
    for f in sub["filings"].get("files", []):
        blokker.append(json.loads(hent("https://data.sec.gov/submissions/" + f["name"])))
    for b in blokker:
        for i, skj in enumerate(b["form"]):
            yield skj, b["reportDate"][i] or "", b["filingDate"][i], b["accessionNumber"][i], b["primaryDocument"][i]


for arg in sys.argv[1:]:
    cik, aar = arg.split(":")
    a0, a1 = (int(x) for x in aar.split("-"))
    for skj, periode, levert, acc, dok in innleveringer(cik):
        if skj not in SKJEMA or not periode or not (a0 <= int(periode[:4]) <= a1):
            continue
        mappe = ROT / str(int(cik)) / f"{periode}_{skj.replace('/', '').replace('-', '')}_{levert}"
        mappe.mkdir(parents=True, exist_ok=True)
        base = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc.replace('-', '')}"
        try:
            idx = json.loads(hent(base + "/index.json"))["directory"]["item"]
            navn = [x["name"] for x in idx if x["name"].lower().endswith((".htm", ".html"))
                    and not re.search(r"(index|R\d+\.htm|FilingSummary)", x["name"])]
        except Exception:
            navn = [dok]
        for n in navn:
            mal = mappe / n
            if not mal.exists():
                mal.write_bytes(hent(f"{base}/{n}"))
            txt = mal.with_suffix(".txt")
            if not txt.exists():
                txt.write_text(til_tekst(mal.read_bytes()), encoding="utf-8")
        print(skj, periode, "levert", levert, mappe.relative_to(ROT), len(navn), "dokumenter", flush=True)
