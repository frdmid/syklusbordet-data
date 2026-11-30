# ---------------------------------------------------------------------------
# kontekst_dram: ukentlig innhenting av DRAM-indeksen (Frodes bestilling
# 30.11.2026)
#
# HVORFOR. sonde_kjor_halvleder forkastet halvledere som segment 30.11.2026,
# og grunnen var maalestokken: den amerikanske produsentprisen er
# kvalitetsjustert og maaler Moores lov, ikke DRAM-syklusen. Ingen av de fem
# minnepapirene kom i naerheten av korrelasjonskravet. En ekte DRAM-pris
# ville vaert et annet spoersmaal, men den fantes bare bak betalingsmur.
#
# Frode fant en som ikke gjor det: indeksen xyz:DRAM paa Hyperliquid, et
# utsteder-deployet perpetual-marked (HIP-3). APIet er offentlig og krever
# ingen noekkel. Maalt 30.11.2026: orakelpris 40,31, mark 40,35, altsaa
# premie paa 0,08 %, 47 millioner dollar omsatt siste doegn og 1,56
# millioner kontrakter i aapen balanse. Det er et levende marked.
#
# HISTORIKKEN ER FOR KORT TIL EN SKAAR, og det er hele poenget med denne
# modulen. Foerste daglige candle er 04.05.2026, altsaa sju maaneder. Bordet
# regner persentiler paa tiaar. Samme situasjon som kurveformen, der
# innhentingen er satt opp og persentilen kommer naar historikken er 36
# maaneder, og som tankratene, som staar uten persentil fordi serien starter
# i 2022. Modulen bygger altsaa historikk, den lager ingen skaar og roerer
# ikke bordet.
#
# HVA DEN LAGRER. En rad per DAG i serier/dram_dag.csv: dato, sluttkurs og
# volum fra candleSnapshot. Dagens candle hoppes over, siden den ikke er
# ferdig. Foerste kjoering henter alt som finnes (211 dager 30.11.2026), og
# senere kjoeringer legger til dagene som har kommet til. Bare tillegg,
# gjennom so.legg_til_rader: en rad som alt staar skrives aldri paa nytt.
#
# HVA SOM MAA UNDERSOEKES FOER SERIEN BRUKES TIL NOE. APIet oppgir ikke hva
# orakelet maaler: hvilken DRAM-kontrakt, hvilken leverandoer av indeksen,
# hvilken metode. Det maa avklares foer tallene brukes i en skaar, ikke
# etterpaa. Inntil da er dette raadata vi samler, ikke en pris vi stoler paa.
# Av samme grunn lagres vaar EGEN kopi i repoet, slik uran_reserve.csv og
# bdi.json gjoer: en boers kan avnotere, og en utsteder kan endre indeksen.
#
# ORAKEL, IKKE MARK. Sluttkursen i candles er markedets egen pris, altsaa en
# derivatpris med funding og basis. Orakelprisen er selve indeksen, og den
# lagres i tillegg som ukentlig punkt i serier/dram_uke.csv, slik at avviket
# mellom dem kan foelges. Maalt 30.11.2026 var det 0,08 %.
#
# io:DRAM er et tynnere marked paa samme indeksnivaa (75 dager, rundt 43 000
# i daglig volum mot 2,4 millioner). Det hentes ikke. xyz:H100 og para:H100
# finnes, men har ingen candles i det hele tatt: AI compute har fortsatt
# ingen prishistorikk.
#
# ROBUSTHET. Alt er pakket i try/except: en feil her skal aldri stoppe
# resten av ukekjeden. Skriver til serier/, ikke til shadow/.
#
# Kalles fra shadow_challenger.kjor, som de andre kontekstmodulene.
# ---------------------------------------------------------------------------

import datetime as dt
import json
from zoneinfo import ZoneInfo

import requests

import shadow_oos as so

API = "https://api.hyperliquid.xyz/info"
MARKED = "xyz:DRAM"
DEX = "xyz"
FIL_DAG = "serier/dram_dag.csv"
FIL_UKE = "serier/dram_uke.csv"
F_DAG = ["dato", "lukk", "volum", "marked"]
F_UKE = ["uke", "dato", "marked", "orakel", "mark", "doegnvolum_usd", "aapen_balanse", "avvik_pst"]
OSLO = ZoneInfo("Europe/Oslo")
MIN_PRIS, MAKS_PRIS = 0.01, 100000.0


def _post(kropp, timeout=45):
    r = requests.post(API, json=kropp, timeout=timeout,
                      headers={"Content-Type": "application/json"})
    r.raise_for_status()
    return r.json()


def _tall(x):
    """Pris: maa vaere et tall innenfor et fornuftig omraade."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if MIN_PRIS <= v <= MAKS_PRIS else None


def _mengde(x):
    """Volum og aapen balanse har ingen oevre grense; 47 millioner dollar i
    doegnvolum er normalt her, saa prisgrensene over gjelder ikke dem."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return 0.0
    return v if v >= 0 else 0.0


def candles(til_og_med):
    """Daglige candles til og med dagen FOER i dag (ferdige doegn)."""
    na = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    d = _post({"type": "candleSnapshot",
               "req": {"coin": MARKED, "interval": "1d", "startTime": 0, "endTime": na}})
    ut = []
    for c in d or []:
        dato = dt.datetime.fromtimestamp(c["t"] / 1000, dt.timezone.utc).date()
        if dato > til_og_med:
            continue
        lukk = _tall(c.get("c"))
        if lukk is None:
            continue
        ut.append({"dato": dato.isoformat(), "lukk": lukk,
                   "volum": _mengde(c.get("v")), "marked": MARKED})
    return ut


def naa_tall():
    """Orakel, mark, doegnvolum og aapen balanse akkurat naa."""
    d = _post({"type": "metaAndAssetCtxs", "dex": DEX})
    meta, ctx = d[0], d[1]
    for i, x in enumerate(meta.get("universe") or []):
        if x.get("name") == MARKED:
            c = ctx[i]
            return {"orakel": _tall(c.get("oraclePx")), "mark": _tall(c.get("markPx")),
                    "doegnvolum_usd": _mengde(c.get("dayNtlVlm")),
                    "aapen_balanse": _mengde(c.get("openInterest"))}
    return None


def kjor(lager, note=print, naa=None):
    try:
        naa_dt = naa or dt.datetime.now(OSLO)
        uke = so.periodenokkel(naa_dt.date())

        # ---------------------------------------------------- daglig serie
        gamle = so.fra_csv(lager.les(FIL_DAG)[0])
        sist = max((r.get("dato", "") for r in gamle), default="")
        nye = [r for r in candles(naa_dt.date() - dt.timedelta(days=1))
               if r["dato"] > sist]
        if nye:
            so.legg_til_rader(lager, FIL_DAG, F_DAG, nye)
            note(f"   dram {FIL_DAG}: {len(nye)} nye dager, til {nye[-1]['dato']} "
                 f"(lukk {nye[-1]['lukk']})")
        else:
            note(f"   dram {FIL_DAG}: ingen nye dager etter {sist or 'tom fil'}")

        # ------------------------------------------------ ukentlig oerakel
        gamle_uke = so.fra_csv(lager.les(FIL_UKE)[0])
        if any(r.get("uke") == uke for r in gamle_uke):
            note(f"   dram {FIL_UKE}: {uke} staar alt, skriver ikke")
            return
        n = naa_tall()
        if not n or n.get("orakel") is None:
            note(f"   dram {FIL_UKE}: fant ikke {MARKED} eller ugyldig orakelpris, skriver ikke")
            return
        avvik = (None if not n.get("mark") else
                 round(100.0 * (n["mark"] / n["orakel"] - 1), 4))
        so.legg_til_rader(lager, FIL_UKE, F_UKE, [{
            "uke": uke, "dato": naa_dt.strftime("%Y-%m-%d %H:%M"), "marked": MARKED,
            "orakel": n["orakel"], "mark": n["mark"],
            "doegnvolum_usd": round(n["doegnvolum_usd"]),
            "aapen_balanse": round(n["aapen_balanse"]),
            "avvik_pst": avvik}])
        note(f"   dram {FIL_UKE}: {uke} skrevet, orakel {n['orakel']}, "
             f"mark {n['mark']} (avvik {avvik} %), doegnvolum "
             f"{round(n['doegnvolum_usd']):,} USD".replace(",", " "))
    except Exception as e:
        note(f"   dram feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    n = naa_tall()
    print(f"{MARKED} naa:", json.dumps(n, ensure_ascii=False))
    c = candles(dt.date.today() - dt.timedelta(days=1))
    print(f"candles: {len(c)} dager, {c[0]['dato'] if c else '-'} til {c[-1]['dato'] if c else '-'}")
