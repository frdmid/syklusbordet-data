# ---------------------------------------------------------------------------
# dram_dashbord: tallene til DRAM-dashbordet (Frodes bestilling 30.11.2026)
#
# Dashbordet skal hjelpe med KORTE handler, og Frode sier selv at han ikke er
# ekspert paa det. Derfor er hver stoerrelse her ledsaget av teksten som skal
# staa ved siden av den paa siden: hva tallet er, hva man eventuelt gjoer,
# hva det koster og hva som kan gaa galt. Teksten ligger i koden og ikke bare
# i HTML, slik at den foelger tallet og ikke kan bli staaende igjen naar
# tallet endres.
#
# HVORFOR ET SKRIPT OG IKKE HENTING I SIDEN: en publisert artifact faar ikke
# hente fra noe eksternt nettsted. Det ble maalt 18.11.2026, baade mot
# raw.githubusercontent og jsDelivr: «TypeError: Failed to fetch», stanset av
# sandkassens CSP. Siden leser derfor sin egen database, og dette skriptet
# fyller den.
#
# FOELGEN FOR BRUKEREN, og den staar ogsaa paa siden: tallene er saa ferske
# som siste kjoering, ikke live. For en dagshandel er det avgjoerende, saa
# siden viser alderen stort og sier fra naar den er for gammel til aa brukes.
#
# HVA SOM IKKE ER MED: MemoryIndex sine kontraktspriser. Lisensen sier intern
# bruk, og en publisert artifact er distribusjon. De ligger i data_privat/.
#
# Kilder, begge offentlige: Hyperliquid (xyz:DRAM, mark, orakel, funding,
# timescandles) og Yahoo (Roundhill Memory ETF, ticker DRAM).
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
PERP, DEX, ETF = "xyz:DRAM", "xyz", "DRAM"
UT_TIME, INN_TIME = 21, 14
GRENSE_PST, KOST_PST = 3.0, 0.25
OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))


def post(kropp):
    r = requests.post("https://api.hyperliquid.xyz/info", json=kropp, timeout=60)
    r.raise_for_status()
    return r.json()


def candles(interval):
    d = post({"type": "candleSnapshot",
              "req": {"coin": PERP, "interval": interval,
                      "startTime": 0, "endTime": int(time.time() * 1000)}})
    return pd.Series({pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d})


def yahoo(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s", utc=True).date))
    return d.dropna()


def naa_ctx():
    d = post({"type": "metaAndAssetCtxs", "dex": DEX})
    for i, x in enumerate(d[0].get("universe") or []):
        if x.get("name") == PERP:
            c = d[1][i]
            return {k: (float(c[k]) if c.get(k) is not None else None)
                    for k in ("markPx", "oraclePx", "dayNtlVlm", "openInterest", "funding", "premium")}
    raise RuntimeError(f"fant ikke {PERP}")


def bygg():
    naa = dt.datetime.now(OSLO)
    ctx = naa_ctx()
    t1 = candles("1h")
    etf = yahoo(ETF)

    # natten saa langt: fra siste 21:00 UTC til siste tilgjengelige time
    na_utc = dt.datetime.now(dt.timezone.utc)
    start = na_utc.replace(hour=UT_TIME, minute=0, second=0, microsecond=0)
    if na_utc.hour < UT_TIME:
        start -= dt.timedelta(days=1)
    i_start = pd.Timestamp(start)
    etter = t1[t1.index >= i_start]
    natt_pst = (100 * (float(etter.iloc[-1]) / float(etter.iloc[0]) - 1)) if len(etter) > 1 else None
    ferdig = na_utc.hour >= INN_TIME and na_utc >= i_start + dt.timedelta(hours=17)

    # historikken bak regelen, fra sonden
    sti = os.path.join(ROT, "sonder", "dram_natt.json")
    sonde = json.load(open(sti, encoding="utf-8")) if os.path.exists(sti) else {}
    iu = sonde.get("i_utvalget", {})

    # 30 dagers kontekst
    d1 = candles("1d")
    d1.index = pd.to_datetime(d1.index.date)
    sist30 = d1.tail(31)
    vol30 = float(np.log(sist30).diff().std() * np.sqrt(252) * 100) if len(sist30) > 5 else None

    fund = ctx.get("funding")
    doc = {
        "id": "dram",
        "laget": naa.strftime("%Y-%m-%d %H:%M"),
        "laget_tz": "Europe/Oslo",
        "om": ("Tallene til DRAM-dashbordet. Fylt av dram_dashbord.py. En publisert "
               "artifact faar ikke hente selv, saa alderen under er alt siden er."),
        "perp": {
            "marked": PERP, "mark": ctx["markPx"], "orakel": ctx["oraclePx"],
            "premie_pst": (None if not ctx.get("oraclePx") else
                           round(100 * (ctx["markPx"] / ctx["oraclePx"] - 1), 3)),
            "doegnvolum_usd": ctx.get("dayNtlVlm"),
            "aapen_balanse": ctx.get("openInterest"),
            "funding_time_pst": None if fund is None else round(100 * fund, 5),
            "funding_aar_pst": None if fund is None else round(100 * fund * 24 * 365, 1),
            "vol_aar_pst": None if vol30 is None else round(vol30, 1),
        },
        "etf": {
            "ticker": ETF, "navn": "Roundhill Memory ETF",
            "siste": round(float(etf.close.iloc[-1]), 2),
            "dato": str(etf.index[-1].date()),
            "endr_dag_pst": round(100 * (float(etf.close.iloc[-1]) / float(etf.close.iloc[-2]) - 1), 2),
        },
        "natt": {
            "vindu": f"{UT_TIME}:00 til {INN_TIME}:00 UTC",
            "saa_langt_pst": None if natt_pst is None else round(natt_pst, 2),
            "ferdig": bool(ferdig),
            "grense_pst": GRENSE_PST,
            "utloest": None if natt_pst is None else bool(abs(natt_pst) >= GRENSE_PST),
            "retning": None if natt_pst is None else ("opp" if natt_pst > 0 else "ned"),
        },
        "regel": {
            "kost_pst": KOST_PST,
            "i_utvalget": {
                "handler": iu.get("handler"), "riktig_fortegn": iu.get("riktig_fortegn"),
                "netto_snitt": iu.get("netto_snitt"), "netto_median": iu.get("netto_median"),
                "fra": iu.get("fra"), "til": iu.get("til"), "netter": iu.get("netter"),
            },
            "registrert": "2026-11-30", "min_handler": 30,
        },
    }
    return doc


if __name__ == "__main__":
    d = bygg()
    ut = os.path.join(ROT, "dashbord", "dram_data.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d, ensure_ascii=False, indent=1))
    print(f"\nSkrevet {ut}")
