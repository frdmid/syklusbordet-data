# ---------------------------------------------------------------------------
# sonde_kjor_dram_natt: leder DRAM-perpen den amerikanske oekten?
#
# Frodes bestilling 30.11.2026: «kan det vaere mulig aa finne signaler der for
# kortere trader», etter at xyz:DRAM viste seg aa vaere en perp paa Roundhill
# Memory ETF og ikke en DRAM-pris.
#
# ===========================================================================
# KRITERIENE
# ===========================================================================
# PROVENIENS, foerst og tydelig: de utforskende tallene ble maalt 30.11.2026
# FOER denne fila ble skrevet, av Frodes spoersmaal. De er altsaa i utvalget
# og fra ETT regime: vinduet 04.05 til 30.11.2026 inneholder en historisk
# minneboom og et krakk, der indeksen gikk fra 82 i juni til 32 i november.
# Fila gjengir dem reproduserbart, og det er alt de er verdt.
#
# DET SOM KAN ETABLERE NOE er derfor ikke tallene under, men REGELEN som
# defineres her, foer noen ny natt, og som maales ut av utvalget etterpaa.
#
# REGELEN, satt naa og uten aa flyttes siden:
#   inngang   Perpens bevegelse fra 21:00 UTC (rett etter amerikansk
#             stengning) til 14:00 UTC dagen etter (rett foer aapning) er
#             3,0 % eller mer i absoluttverdi. Tre prosent er et rundt tall
#             valgt foran medianen paa 2,86 %, ikke etter den.
#   handel    Kjoep ETFen (DRAM) i aapningen hvis natten var positiv, selg
#             kort hvis den var negativ. Ut i samme dags lukk. Ingen
#             posisjon over natten.
#   kostnad   0,25 % tur-retur, trukket fra hver handel. ETFen er liten og
#             aapningsauksjonen er dagens mest volatile minutt, saa en
#             billigere forutsetning ville vaere uaerlig. Handles perpen i
#             stedet, kommer funding i tillegg og tallet er for lavt.
#   utfall    Netto avkastning per handel etter kostnad.
#
# BESLUTNINGSREGELEN, satt naa: ingen konklusjon foer MINST 30 nye handler
# er registrert etter denne datoen. Stoettet hvis snittet netto per handel
# er positivt OG andelen riktige fortegn er over 55 % med p under 0,10 i en
# ensidig fortegnstest. Ellers forkastet. Tersklene 3,0 %, 0,25 %, 30
# handler og 55 % skal ikke flyttes etterpaa.
#
# REGIMEKONTROLLEN, satt naa: resultatet deles paa om ETFen laa over eller
# under sitt eget 20-dagers snitt ved inngangen. Grunnen er at asymmetrien i
# de utforskende tallene (median oekt -1,93 % etter nednetter mot +0,91 %
# etter oppnetter) ligner mer paa momentum i et fallende marked enn paa en
# stabil sammenheng. Virker regelen bare i nedtrend, er den en regimevariant
# og ikke et signal, og det skal staa i konklusjonen.
#
# DETTE ER IKKE BORDET. Bordet er maanedlig, verdibasert og holder i 24
# maaneder. Et lead-lag-signal paa dagshorisont deler ingen maskineri med
# det: ingen A, ingen B, ingen C, ingen D, ingen Shadow-OOS. Sonden endrer
# ingenting noe sted, og regelen er ikke satt i drift.
#
# OM DATAENE OVERLEVER: Hyperliquid gir hoeyst 5000 candles per kall, saa
# timesoploesningen rekker rundt 208 dager bakover. Kjoeres sonden paa nytt
# minst hvert halvaar, gaar ingen netter tapt. En daglig innhenting er ikke
# satt opp, og det er Frodes valg om den skal bli det.
# ===========================================================================

import json
import os
import time

import numpy as np
import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
PERP, ETF = "xyz:DRAM", "DRAM"
UT_TIME, INN_TIME = 21, 14          # UTC: etter amerikansk lukk, foer aapning
GRENSE_PST = 3.0
KOST_PST = 0.25
MIN_HANDLER, MIN_TREFF = 30, 55.0
MA_DAGER = 20
ROT = os.path.dirname(os.path.abspath(__file__))


def hl(coin, interval):
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": coin, "interval": interval,
                                    "startTime": 0, "endTime": int(time.time() * 1000)}}).json()
    return pd.Series({pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d})


def yahoo(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s", utc=True).date))
    return d.dropna()


def fortegnstest(treff, n):
    """Ensidig binomial mot 50 %, uten scipy."""
    if n == 0:
        return 1.0
    from math import comb
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


print("=" * 78)
print("sonde_kjor_dram_natt: leder DRAM-perpen den amerikanske oekten?")
print("Kriteriene og regelen staar i toppen. De utforskende tallene er I")
print("UTVALGET og fra ett regime; bare nye netter kan etablere noe.")
print("=" * 78)

time_h = hl(PERP, "1h")
natt = {}
for d0 in sorted({x.date() for x in time_h.index}):
    t0 = pd.Timestamp(d0, tz="UTC") + pd.Timedelta(hours=UT_TIME)
    t1 = pd.Timestamp(d0, tz="UTC") + pd.Timedelta(days=1, hours=INN_TIME)
    if t0 in time_h.index and t1 in time_h.index:
        natt[pd.Timestamp(d0) + pd.Timedelta(days=1)] = 100 * (float(time_h.loc[t1]) / float(time_h.loc[t0]) - 1)
natt = pd.Series(natt, name="natt")

e = yahoo(ETF)
e["gap"] = 100 * (e.open / e.close.shift(1) - 1)
e["okt"] = 100 * (e.close / e.open - 1)
e["ma"] = e.close.rolling(MA_DAGER).mean()
e["over_ma"] = e.close.shift(1) > e.ma.shift(1)
d = pd.concat({"natt": natt, "gap": e.gap, "okt": e.okt, "over_ma": e.over_ma}, axis=1).dropna()
# concat gir object-kolonne for bool, og ~ paa object er bitvis negasjon av
# heltall. Caster eksplisitt, ellers feiler regimekontrollen.
d["over_ma"] = d.over_ma.astype(bool)
print(f"\nGRUNNLAG: {len(d)} netter, {d.index[0].date()} til {d.index[-1].date()}")

print("\nSAMMENHENGENE (i utvalget)")
print(f"   natt mot gap : korr {np.corrcoef(d.natt, d.gap)[0, 1]:+.3f}"
      f"   (gapet tar {np.polyfit(d.natt, d.gap, 1)[0]:.0%} av natten)")
print(f"   natt mot oekt: korr {np.corrcoef(d.natt, d.okt)[0, 1]:+.3f}")
print(f"   median absolutt: natt {d.natt.abs().median():.2f} %, "
      f"gap {d.gap.abs().median():.2f} %, oekt {d.okt.abs().median():.2f} %")

print(f"\nREGELEN: natt 3,0 % eller mer, handel i aapningen, ut i lukk, "
      f"{KOST_PST} % kostnad")
sig = d[d.natt.abs() >= GRENSE_PST].copy()
sig["retning"] = np.sign(sig.natt)
sig["brutto"] = sig.retning * sig.okt
sig["netto"] = sig.brutto - KOST_PST
treff = int((sig.brutto > 0).sum())
p = fortegnstest(treff, len(sig))
print(f"   handler              {len(sig)} av {len(d)} netter")
print(f"   riktig fortegn       {treff} ({100*treff/max(len(sig),1):.0f} %), ensidig p {p:.3f}")
print(f"   brutto per handel    snitt {sig.brutto.mean():+.2f} %, median {sig.brutto.median():+.2f} %")
print(f"   netto per handel     snitt {sig.netto.mean():+.2f} %, median {sig.netto.median():+.2f} %")
print(f"   verste og beste      {sig.netto.min():+.2f} % / {sig.netto.max():+.2f} %")

print("\nREGIMEKONTROLLEN: ETFen over eller under sitt 20-dagers snitt")
for navn, bit in (("over snittet", sig[sig.over_ma]), ("under snittet", sig[~sig.over_ma])):
    if not len(bit):
        print(f"   {navn:14}: ingen handler")
        continue
    t = int((bit.brutto > 0).sum())
    print(f"   {navn:14}: {len(bit):3} handler, riktig fortegn {100*t/len(bit):3.0f} %, "
          f"netto snitt {bit.netto.mean():+6.2f} %, median {bit.netto.median():+6.2f} %")

print("\nRETNING: lang mot kort")
for navn, bit in (("lange", sig[sig.retning > 0]), ("korte", sig[sig.retning < 0])):
    if len(bit):
        print(f"   {navn:6}: {len(bit):3} handler, netto snitt {bit.netto.mean():+6.2f} %, "
              f"riktig fortegn {100*(bit.brutto > 0).mean():3.0f} %")

print("\n" + "=" * 78)
print("HVA DETTE BETYR, etter beslutningsregelen i toppen")
print("=" * 78)
print(f"   Beslutningsregelen krever {MIN_HANDLER} NYE handler etter 30.11.2026,")
print(f"   snitt netto over null og over {MIN_TREFF:.0f} % riktige fortegn med p under 0,10.")
print("   Tallene over er i utvalget og teller ikke mot det kravet.")
print("   Kjoer sonden paa nytt minst hvert halvaar: timescandles rekker rundt")
print("   208 dager bakover, saa ingen netter gaar tapt saa lenge det gjoeres.")

os.makedirs(os.path.join(ROT, "sonder"), exist_ok=True)
with open(os.path.join(ROT, "sonder", "dram_natt.json"), "w", encoding="utf-8") as f:
    json.dump({"regel": {"grense_pst": GRENSE_PST, "kost_pst": KOST_PST,
                         "vindu_utc": [UT_TIME, INN_TIME], "etf": ETF, "perp": PERP},
               "i_utvalget": {
                   "netter": len(d), "fra": str(d.index[0].date()), "til": str(d.index[-1].date()),
                   "korr_natt_gap": round(float(np.corrcoef(d.natt, d.gap)[0, 1]), 3),
                   "korr_natt_okt": round(float(np.corrcoef(d.natt, d.okt)[0, 1]), 3),
                   "handler": len(sig), "riktig_fortegn": treff, "p": round(p, 4),
                   "netto_snitt": round(float(sig.netto.mean()), 3),
                   "netto_median": round(float(sig.netto.median()), 3)},
               "beslutning": {"min_handler": MIN_HANDLER, "min_treff_pst": MIN_TREFF,
                              "registrert": "2026-11-30"},
               "merknad": ("Utforskende tall maalt foer fila ble skrevet, i utvalget og fra "
                           "ett regime (minneboom og krakk 2026). Bare nye handler etter "
                           "30.11.2026 teller mot beslutningsregelen. Ikke bordets maskineri.")},
              f, ensure_ascii=False, indent=1)
print("\nLagret sonder/dram_natt.json")
