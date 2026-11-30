# ---------------------------------------------------------------------------
# memoryindex_privat: bygger en DRAM-, HBM- og NAND-prisserie fra MemoryIndex
# (Frodes bestilling 30.11.2026). Kontekst, ikke skaar, ikke Shadow-OOS.
#
# HVORFOR. sonde_kjor_halvleder forkastet halvledere 30.11.2026 fordi
# maalestokken manglet: den amerikanske PPI-en er kvalitetsjustert og maaler
# Moores lov, Stanford-datasettet bytter produkt fra maaned til maaned (en
# 2 GB DDR3-modul fra 2011 i januar, et 32 GB DDR4-kit i mai), og
# DRAM-markedene paa Hyperliquid viste seg aa vaere perper paa en aksje-ETF.
# MemoryIndex gir det ingen av dem gir: FAST SPESIFIKASJON og pris per die
# eller per stack, altsaa en ekte raavarepris.
#
# LISENSEN ER GRUNNEN TIL AT DETTE SKRIPTET LIGGER UTENFOR UKEKJEDEN.
# Gratisnivaaet svarer «MemoryIndex Free (no key)» og «internal use only», og
# repoet er offentlig. Tallene skal derfor ALDRI i repoet, like lite som
# IAI-tallene for aluminium. data_privat/ staar i .gitignore, og denne fila
# inneholder bare kode. Attribusjonen «Data: MemoryIndex.io» lagres sammen
# med tallene, slik kilden krever.
#
# HVA DEN GJOER. Henter GET /api/public/v1/prices (ingen noekkel), og legger
# til en rad per (ticker, as_of) i data_privat/memoryindex.csv. Noekkelen er
# prisens EGEN dato og ikke kjoeredatoen: gratisnivaaet ligger etter, og
# 30.11.2026 sto DDR4 med as_of 03.11, altsaa 26 dager gammelt. Kjoeres
# skriptet flere ganger i samme periode, skriver det ingenting nytt.
#
# AS_OF HAR ULIKT FORMAT, og det er ikke en feil som skal rettes bort.
# Maalt 30.11.2026: DDR4-8G sto paa «2026-11-03» (dato), HBM3-24G paa
# «2026-07» (maaned) og eSSD-30T paa «2026-Q2» (kvartal). Ferskheten varierer
# altsaa fra 26 dager til et helt kvartal. DRAM-kontraktene er de ferskeste og
# de eneste som er aktuelle for bordet; HBM og NAND lagres fordi de koster
# ingenting aa ta med, ikke fordi de kan brukes til noe naa. Normaliser ikke
# feltet: datoen slik kilden oppgir den er informasjon om hvor gammelt tallet
# er.
#
# HVOR LANGT DETTE REKKER. Vi starter paa null i dag. Om tre aar har vi rundt
# 150 ukentlige punkter: nok til et kontekstfelt med rullende persentil, ikke
# nok til en bunnsone maalt mot tiaar, slik resten av bordet gjoer. Det er
# samme situasjon som kurveformen, der innhentingen ble satt opp og
# persentilen kommer naar historikken er lang nok.
#
# KILDEN BAK KILDEN. Svaret oppgir selv «TrendForce weekly memory spot-price
# update» som source, med lenke. MemoryIndex gjengir altsaa TrendForce sine
# offentlige tall. Endrer de gjengivelsen, endres serien vaar, saa source og
# source_url lagres per rad.
#
# BRUK (manuelt, eller fra en lokal planlagt oppgave, en gang i uka):
#   py -X utf8 memoryindex_privat.py
# Ingen argumenter. Skriver data_privat/memoryindex.csv og
# data_privat/memoryindex_lisens.txt.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import io
import json
import os
import sys
from zoneinfo import ZoneInfo

import requests

URL = "https://memoryindex.io/api/public/v1/prices"
MAPPE = "data_privat"
FIL = os.path.join(MAPPE, "memoryindex.csv")
LISENS = os.path.join(MAPPE, "memoryindex_lisens.txt")
FELT = ["as_of", "ticker", "navn", "segment", "enhet", "pris_usd", "endr_30d_pst",
        "endr_aar_pst", "basis", "kilde", "kilde_url", "hentet", "sesjon_utc"]
OSLO = ZoneInfo("Europe/Oslo")


def hent():
    r = requests.get(URL, timeout=45)
    r.raise_for_status()
    return r.json()


def rader(d, naa):
    ut = []
    for x in d.get("memory") or []:
        pris = x.get("spot_usd")
        if not isinstance(pris, (int, float)) or pris <= 0:
            print(f"   hopper over {x.get('ticker')}: ugyldig pris {pris!r}")
            continue
        if not x.get("as_of") or not x.get("ticker"):
            print(f"   hopper over rad uten ticker eller as_of: {str(x)[:60]}")
            continue
        ut.append({"as_of": x["as_of"], "ticker": x["ticker"], "navn": x.get("name", ""),
                   "segment": x.get("segment", ""), "enhet": x.get("unit", ""),
                   "pris_usd": pris, "endr_30d_pst": x.get("chg_30d_pct"),
                   "endr_aar_pst": x.get("chg_yoy_pct"), "basis": x.get("basis", ""),
                   "kilde": x.get("source", ""), "kilde_url": x.get("source_url", ""),
                   "hentet": naa.strftime("%Y-%m-%d %H:%M"),
                   "sesjon_utc": d.get("session_utc", "")})
    return ut


def les_gamle():
    if not os.path.exists(FIL):
        return [], set()
    with open(FIL, encoding="utf-8", newline="") as f:
        gamle = list(csv.DictReader(f))
    return gamle, {(r["ticker"], r["as_of"]) for r in gamle}


def kjor():
    naa = dt.datetime.now(OSLO)
    os.makedirs(MAPPE, exist_ok=True)
    d = hent()
    print(f"MemoryIndex, sesjon {d.get('session_utc')}, "
          f"{(d.get('counts') or {}).get('memory')} kontrakter")
    nye_alle = rader(d, naa)
    gamle, finnes = les_gamle()
    nye = [r for r in nye_alle if (r["ticker"], r["as_of"]) not in finnes]

    ny_fil = not os.path.exists(FIL)
    with open(FIL, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FELT, lineterminator="\n")
        if ny_fil:
            w.writeheader()
        for r in nye:
            w.writerow(r)
    print(f"   {len(nye)} nye rader skrevet til {FIL} "
          f"({len(nye_alle) - len(nye)} sto alt), totalt {len(gamle) + len(nye)}")
    for r in nye:
        print(f"      {r['as_of']}  {r['ticker']:14} {r['pris_usd']:>9} {r['enhet']:14} "
              f"aar {r['endr_aar_pst']}")

    with open(LISENS, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{d.get('license', '')}\n{d.get('attribution', '')}\n"
                f"Hentet {naa.strftime('%Y-%m-%d %H:%M')} norsk tid fra {URL}\n"
                "Tallene skal ikke i det offentlige repoet. data_privat/ "
                "staar i .gitignore.\n")
    return len(nye)


if __name__ == "__main__":
    try:
        kjor()
    except Exception as e:
        print(f"memoryindex_privat feilet: {type(e).__name__}: {str(e)[:120]}")
        sys.exit(1)
