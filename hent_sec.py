# hent_sec: henter årsrapporter (10-K, 20-F, 40-F) fra SEC for gitte CIK-er
# og regnskapsår, til kilder_sec/ (ikke i git). Brukes av Cowork til å lese
# tall for hånd til config/regime_manuell.csv. Filnavnet har CIK, periode,
# skjema og datoen SEC registrerte dokumentet.
# Kjøres:  SEC_UA="Navn adresse" python3 hent_sec.py 1164727:2018-2020 [flere]
# Adressen leses bare fra miljøvariabelen SEC_UA.
import json, os, sys, time, pathlib, urllib.request

UA = os.environ.get("SEC_UA", "").strip()
if "@" not in UA:
    sys.exit("Sett SEC_UA")
UT = pathlib.Path(__file__).parent / "kilder_sec"
UT.mkdir(exist_ok=True)
SKJEMA = {"10-K", "20-F", "40-F"}

def hent(url):
    time.sleep(0.15)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

for arg in sys.argv[1:]:
    cik, aar = arg.split(":")
    a0, a1 = (int(x) for x in aar.split("-"))
    sub = json.loads(hent(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json"))
    blokker = [sub["filings"]["recent"]]
    for f in sub["filings"].get("files", []):
        blokker.append(json.loads(hent("https://data.sec.gov/submissions/" + f["name"])))
    for b in blokker:
        for i, skj in enumerate(b["form"]):
            if skj not in SKJEMA:
                continue
            periode = b["reportDate"][i] or ""
            if not periode or not (a0 <= int(periode[:4]) <= a1):
                continue
            acc = b["accessionNumber"][i].replace("-", "")
            dok = b["primaryDocument"][i]
            navn = f"{int(cik)}_{periode}_{skj.replace('-', '')}_{b['filingDate'][i]}_{dok}"
            mal = UT / navn
            if not mal.exists():
                mal.write_bytes(hent(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{dok}"))
            print(skj, periode, "levert", b["filingDate"][i], mal.name, mal.stat().st_size)
