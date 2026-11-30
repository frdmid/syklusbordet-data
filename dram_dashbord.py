# ---------------------------------------------------------------------------
# dram_dashbord: tallene til DRAM-bordet (Frodes bestilling 30.11.2026)
#
# Dashbordet skal hjelpe med KORTE handler, og Frode sier selv at han ikke er
# ekspert paa det. Derfor foelger forklaringen tallet: hva det er, hva man
# eventuelt gjoer, hva det koster, hva som kan gaa galt. Teksten staar paa
# siden, tallene her.
#
# EU-VARIANTEN ER DEN SOM GJELDER (Frodes valg 30.11.2026). To grunner:
#   1. Den amerikanske ETFen (Roundhill, ticker DRAM) er i praksis utilgjengelig
#      for en norsk privatkunde: EU krever noekkelinformasjonsdokument, og
#      amerikanske fond lager det ikke.
#   2. Informasjonen i nattbevegelsen spises opp av den europeiske formiddagen.
#      Maalt 30.11.2026 over 111 dager: vinduet 22:00 til 09:00 norsk tid
#      korrelerer +0,285 med den EUROPEISKE oekten og +0,022 med den
#      amerikanske. Naar New York aapner 15:30 er signalet borte.
# Instrumentet er derfor Defiance Memory UCITS ETF, ISIN IE000CEUZ052,
# Xetra-ticker DRAM.DE, og vinduet slutter naar Xetra aapner.
#
# TIDENE ER I NORSK TID, ikke UTC, fordi boersene flytter seg med sommertid.
# Vinduet er 22:00 (amerikansk stengning) til 09:00 (Xetra aapner).
#
# INGEN AVHENGIGHETER UTENOM STANDARDBIBLIOTEKET, med vilje: skriptet skal
# kunne kjoeres av en skyrutine som ikke har pandas installert.
#
# HVORFOR ET SKRIPT OG IKKE HENTING I SIDEN: en publisert artifact faar ikke
# hente fra noe eksternt nettsted (maalt 18.11.2026). Siden leser sin egen
# database, og dette skriptet fyller den.
#
# Kilder, begge offentlige: Hyperliquid (xyz:DRAM, timescandles, mark, orakel,
# funding) og Yahoo (DRAM.DE og DRAM).
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import urllib.request
from zoneinfo import ZoneInfo

PERP, DEX = "xyz:DRAM", "xyz"
ETF_EU, ETF_US = "DRAM.DE", "DRAM"
UT_TIME, INN_TIME = 22, 9            # norsk tid: amerikansk lukk, Xetra aapner
GRENSE_PST, KOST_PST = 3.0, 0.25
# Simuleringen nederst paa bordet (Frodes forutsetninger 30.11.2026):
# bare lange handler, 10 000 euro per handel, 60 euro i kostnad per handel.
# 60 av 10 000 er 0,60 %, altsaa mer enn det dobbelte av KOST_PST over, og
# naermere det et ungt fond paa Xetra faktisk koster. De to tallene staar
# side om side med vilje: KOST_PST er forutsetningen regelen ble maalt med,
# SIM_KOST er Frodes egen.
SIM_BELOP, SIM_KOST = 10000.0, 60.0
OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def _hent(url, kropp=None):
    data = json.dumps(kropp).encode() if kropp is not None else None
    hd = {"User-Agent": UA}
    if data:
        hd["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hd)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def hl(kropp):
    return _hent("https://api.hyperliquid.xyz/info", kropp)


def candles(interval):
    na = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    d = hl({"type": "candleSnapshot",
            "req": {"coin": PERP, "interval": interval, "startTime": 0, "endTime": na}})
    return {dt.datetime.fromtimestamp(x["t"] / 1000, dt.timezone.utc): float(x["c"]) for x in d}


def yahoo(sym):
    na = int(dt.datetime.now(dt.timezone.utc).timestamp())
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?period1=0&period2={na}&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None or q["open"][i] is None:
            continue
        ut.append({"dato": dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat(),
                   "aapen": q["open"][i], "lukk": q["close"][i]})
    return ut


def ctx():
    d = hl({"type": "metaAndAssetCtxs", "dex": DEX})
    for i, x in enumerate(d[0].get("universe") or []):
        if x.get("name") == PERP:
            c = d[1][i]
            return {k: (float(c[k]) if c.get(k) is not None else None)
                    for k in ("markPx", "oraclePx", "dayNtlVlm", "openInterest", "funding")}
    raise RuntimeError(f"fant ikke {PERP}")


def natt_saa_langt(c1, naa):
    """Bevegelsen fra siste 22:00 norsk til siste hele time, i prosent."""
    start = naa.replace(hour=UT_TIME, minute=0, second=0, microsecond=0)
    if naa.hour < UT_TIME:
        start -= dt.timedelta(days=1)
    slutt = naa.replace(hour=INN_TIME, minute=0, second=0, microsecond=0)
    if slutt <= start:
        slutt += dt.timedelta(days=1)
    s_utc = start.astimezone(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    etter = sorted(t for t in c1 if t >= s_utc and t <= min(naa, slutt).astimezone(dt.timezone.utc))
    if len(etter) < 2:
        return None, start, slutt
    return 100 * (c1[etter[-1]] / c1[etter[0]] - 1), start, slutt


def simuler(c1, eu):
    """Bare lange handler: natten over grensen og opp, kjoep paa aapning,
    salg paa lukk samme dag. Dette er de SAMME dagene regelen ble funnet i,
    altsaa i utvalget. Det er ingen prognose."""
    natt = {}
    for t_utc in sorted(c1):
        d_no = t_utc.astimezone(OSLO)
        if d_no.hour != UT_TIME:
            continue
        slutt = (d_no + dt.timedelta(days=1)).replace(hour=INN_TIME, minute=0,
                                                      second=0, microsecond=0)
        s_utc = slutt.astimezone(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
        if s_utc in c1:
            natt[slutt.date().isoformat()] = 100 * (c1[s_utc] / c1[t_utc] - 1)
    # Trenden ved inngang: lukk i gaar mot snittet av de 20 foregaaende
    # dagene. Punkt-i-tid, altsaa bare dager FOER handelen, ellers maaler vi
    # med fasit i haanden.
    lukk = [r["lukk"] for r in eu]
    handler, sum_netto = [], 0.0
    for i, rad in enumerate(eu):
        n = natt.get(rad["dato"])
        if n is None or n < GRENSE_PST:          # bare lange
            continue
        if not rad["aapen"] or not rad["lukk"]:
            continue
        trend = None
        if i >= 21:
            snitt = sum(lukk[i - 21:i - 1]) / 20.0
            trend = "opp" if lukk[i - 1] > snitt else "ned"
        avk = rad["lukk"] / rad["aapen"] - 1
        brutto = SIM_BELOP * avk
        netto = brutto - SIM_KOST
        sum_netto += netto
        handler.append({"dato": rad["dato"], "natt_pst": round(n, 2), "trend": trend,
                        "okt_pst": round(100 * avk, 2), "brutto_eur": round(brutto),
                        "netto_eur": round(netto), "sum_eur": round(sum_netto)})
    if not handler:
        return {"antall": 0}
    netto = [h["netto_eur"] for h in handler]
    treff = sum(1 for x in netto if x > 0)
    # Uten den beste handelen. Samme kontroll som papirportefoeljen fikk med
    # «uten 2020» 16.11.2026: baeres summen av ett enkelt utfall, skal det
    # staa paa bordet og ikke i en fotnote.
    uten = sorted(netto)[:-1]
    return {"antall": len(handler), "treff": treff,
            "uten_beste_sum_eur": round(sum(uten)) if uten else 0,
            "uten_beste_snitt_eur": round(sum(uten) / len(uten)) if uten else 0,
            "belop_eur": SIM_BELOP, "kost_eur": SIM_KOST,
            "sum_eur": round(sum_netto), "snitt_eur": round(sum_netto / len(handler)),
            "median_eur": round(sorted(netto)[len(netto) // 2]),
            "beste_eur": max(netto), "verste_eur": min(netto),
            "trend": {k: {"antall": len(v), "treff": sum(1 for x in v if x > 0),
                          "sum_eur": round(sum(v)), "snitt_eur": round(sum(v) / len(v)),
                          "median_eur": round(sorted(v)[len(v) // 2])}
                      for k in ("opp", "ned")
                      for v in [[h["netto_eur"] for h in handler if h["trend"] == k]] if v},
            "fra": handler[0]["dato"], "til": handler[-1]["dato"],
            "handler": handler[-12:],
            "kost_pst": round(100 * SIM_KOST / SIM_BELOP, 2)}


def bygg():
    naa = dt.datetime.now(OSLO)
    c1 = candles("1h")
    k = ctx()
    eu, us = yahoo(ETF_EU), yahoo(ETF_US)
    natt, start, slutt = natt_saa_langt(c1, naa)
    fund = k.get("funding")
    sti = os.path.join(ROT, "sonder", "dram_natt.json")
    sonde = json.load(open(sti, encoding="utf-8")) if os.path.exists(sti) else {}
    return {
        "id": "dram",
        "laget": naa.strftime("%Y-%m-%d %H:%M"),
        "laget_tz": "Europe/Oslo",
        "om": ("Tallene til DRAM-bordet, EU-varianten. Fylt av dram_dashbord.py. "
               "En publisert artifact faar ikke hente selv, saa alderen er alt siden er."),
        "perp": {"marked": PERP, "mark": k["markPx"], "orakel": k["oraclePx"],
                 "premie_pst": (None if not k.get("oraclePx") else
                                round(100 * (k["markPx"] / k["oraclePx"] - 1), 3)),
                 "doegnvolum_usd": k.get("dayNtlVlm"), "aapen_balanse": k.get("openInterest"),
                 "funding_time_pst": None if fund is None else round(100 * fund, 5),
                 "funding_aar_pst": None if fund is None else round(100 * fund * 24 * 365, 1)},
        "etf": {"ticker": ETF_EU, "navn": "Defiance Memory UCITS ETF", "isin": "IE000CEUZ052",
                "boers": "Xetra", "valuta": "EUR",
                "siste": round(eu[-1]["lukk"], 2) if eu else None,
                "dato": eu[-1]["dato"] if eu else None,
                "endr_dag_pst": (round(100 * (eu[-1]["lukk"] / eu[-2]["lukk"] - 1), 2)
                                 if len(eu) > 1 else None),
                "us_siste": round(us[-1]["lukk"], 2) if us else None},
        "natt": {"vindu": f"{UT_TIME}:00 til {INN_TIME:02d}:00 norsk tid",
                 "fra": start.strftime("%Y-%m-%d %H:%M"), "til": slutt.strftime("%Y-%m-%d %H:%M"),
                 "saa_langt_pst": None if natt is None else round(natt, 2),
                 "ferdig": bool(naa >= slutt),
                 "grense_pst": GRENSE_PST,
                 "utloest": None if natt is None else bool(abs(natt) >= GRENSE_PST),
                 "retning": None if natt is None else ("opp" if natt > 0 else "ned")},
        "simulering": simuler(c1, eu),
        "regel": {"versjon": "EU", "kost_pst": KOST_PST, "registrert": "2026-11-30",
                  "min_handler": 30,
                  "i_utvalget": (sonde.get("eu") or {}),
                  "handel": {"kjop": "Xetra-aapningen 09:00", "salg": "Xetra-lukk 17:30"}},
    }


if __name__ == "__main__":
    d = bygg()
    ut = os.path.join(ROT, "dashbord", "dram_data.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d["natt"], ensure_ascii=False))
    print(f"Skrevet {ut}")
