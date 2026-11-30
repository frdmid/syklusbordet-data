# ---------------------------------------------------------------------------
# sonde_kjor_dram_natt: leder DRAM-perpen den amerikanske oekten?
#
# Frodes bestilling 30.11.2026: «kan det vaere mulig aa finne signaler der for
# kortere trader», etter at xyz:DRAM viste seg aa vaere en perp paa Roundhill
# Memory ETF og ikke en DRAM-pris.
#
# ===========================================================================
# RETTELSE 30.11.2026, SAMME DAG SOM REGELEN BLE REGISTRERT
# ===========================================================================
# Regel v1 var IKKE HANDLBAR og er trukket. Vinduet var definert i faste
# UTC-timer, 21:00 til 14:00. Men den amerikanske boersen flytter seg med
# sommertid: i sommertid aapner den 13:30 UTC, ikke 14:30. For 123 av de 142
# nettene i utvalget sluttet «natten» altsaa en halvtime ETTER at oekten den
# skulle forutsi hadde begynt. Det er innsyn i fasiten, ikke et signal.
#
# Maalt da feilen ble oppdaget:
#   gammelt vindu (til 14:00 UTC): korr 0,457, 66 handler, 73 % riktige,
#                                  netto +1,56 % per handel
#   rettet vindu (en halvtime foer faktisk aapning):
#                                  korr 0,363, 63 handler, 68 % riktige,
#                                  netto +1,06 % per handel
# Omtrent en tredel av fordelen var altsaa innsyn.
#
# REGEL V2 bruker NORSK TID og ikke UTC, fordi begge land flytter sommertid
# omtrent samtidig: boersoekten ligger fast paa 15:30 til 22:00 norsk hele
# aaret. Vinduet er derfor 22:00 til 15:00 norsk tid, og det er handlbart:
# tallet leses 15:00, ordren legges foer 15:30.
#
# Dette er en IMPLEMENTASJONSFEIL som gjorde dataene feil, ikke en terskel
# som flyttes for aa treffe bedre. Prosjektet behandler slikt som en ny
# versjon fra en ny dato (som Champion v1.0 til v1.1 12.10.2026), og de gamle
# tallene blir staaende her for sammenligning. Kravet om 30 nye handler
# gjelder v2 og teller fra 30.11.2026.
# ===========================================================================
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
#   inngang   Perpens bevegelse fra 22:00 til 15:00 NORSK TID er 3,0 % eller
#             mer i absoluttverdi. Norsk tid og ikke UTC, slik at vinduet
#             foelger boersen gjennom sommertid og alltid slutter en halvtime
#             foer aapning. Tre prosent er et rundt tall valgt foran medianen
#             paa 2,86 %, ikke etter den.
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

import datetime as dt
import json
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
PERP, ETF = "xyz:DRAM", "DRAM"
# Norsk tid: 22:00 er amerikansk stengning, 15:00 er en halvtime foer
# aapning. Begge ligger fast gjennom aaret fordi USA og Norge flytter
# sommertid omtrent samtidig. Se rettelsen i toppen.
UT_TIME, INN_TIME = 22, 15          # norsk tid
OSLO = ZoneInfo("Europe/Oslo")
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
    d = d.dropna()
    # RETTELSE 2, 30.11.2026 (Frode fant den): Yahoo gir dagens bar FOER
    # oekten er over, med close = kursen akkurat naa. En slik dag er ingen
    # ferdig handel, og tok vi den med, maalte vi en handel som enda ikke
    # har et utfall. Dagens dato ryker derfor ut uansett boers. Det koster
    # oss en dag per kjoering og er den konservative siden aa feile paa.
    i_dag = pd.Timestamp(dt.datetime.now(OSLO).date())
    return d[d.index < i_dag]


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
for d0 in sorted({x.tz_convert(OSLO).date() for x in time_h.index}):
    # Timene finnes i UTC, men vinduet er definert i norsk tid. Konverteres
    # endepunktene, foelger de boersen gjennom sommertid av seg selv.
    t0 = pd.Timestamp(dt.datetime.combine(d0, dt.time(UT_TIME)), tz=OSLO).tz_convert("UTC")
    t1 = pd.Timestamp(dt.datetime.combine(d0 + dt.timedelta(days=1), dt.time(INN_TIME)),
                      tz=OSLO).tz_convert("UTC")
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

print(f"\nREGEL V2: natt 3,0 % eller mer maalt 22:00 til 15:00 norsk tid,"
      f" handel i aapningen 15:30, ut i lukk 22:00, {KOST_PST} % kostnad")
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
# ----------------------------------------------------- EU-VARIANTEN
# Lagt til 30.11.2026 etter at Frode spurte om en europeisk UCITS-ekvivalent
# finnes. Den gjoer det: Defiance Memory UCITS ETF, ISIN IE000CEUZ052,
# Xetra-ticker DRAM.DE, notert 19.06.2026. To ting gjoer den til den som
# gjelder (Frodes valg samme dag):
#   1. En norsk privatkunde kan i praksis ikke kjoepe amerikanske ETFer: EU
#      krever noekkelinformasjonsdokument, og amerikanske fond lager det ikke.
#   2. Informasjonen spises opp av den europeiske formiddagen. Vinduet 22:00
#      til 09:00 norsk korrelerer +0,285 med den EUROPEISKE oekten og +0,022
#      med den amerikanske. Naar New York aapner 15:30 er signalet borte.
# Vinduet slutter derfor naar Xetra aapner, ikke naar New York gjoer det.
EU_LINJE = "=" * 78
print("")
print(EU_LINJE)
print("EU-VARIANTEN: vindu 22:00 til 09:00 norsk, handel paa Xetra")
print(EU_LINJE)
eu_rad = {}
try:
    eu = yahoo("DRAM.DE")
    eu["okt"] = 100 * (eu.close / eu.open - 1)
    natt_eu = {}
    for d0 in sorted({x.tz_convert(OSLO).date() for x in time_h.index}):
        a = pd.Timestamp(dt.datetime.combine(d0, dt.time(22)), tz=OSLO).tz_convert("UTC")
        b = pd.Timestamp(dt.datetime.combine(d0 + dt.timedelta(days=1), dt.time(9)),
                         tz=OSLO).tz_convert("UTC")
        if a in time_h.index and b in time_h.index:
            natt_eu[pd.Timestamp(d0) + pd.Timedelta(days=1)] = 100 * (float(time_h.loc[b]) / float(time_h.loc[a]) - 1)
    de = pd.concat({"natt": pd.Series(natt_eu), "okt": eu.okt}, axis=1).dropna()
    sig_eu = de[de.natt.abs() >= GRENSE_PST].copy()
    sig_eu["br"] = np.sign(sig_eu.natt) * sig_eu.okt
    sig_eu["netto"] = sig_eu.br - KOST_PST
    tr = int((sig_eu.br > 0).sum())
    lange, korte = sig_eu[sig_eu.natt > 0], sig_eu[sig_eu.natt < 0]
    print(f"   {len(de)} dager, {len(sig_eu)} handler")
    print(f"   korr natt mot EUs oekt {np.corrcoef(de.natt, de.okt)[0,1]:+.3f}")
    print(f"   riktig fortegn {tr} ({100*tr/max(len(sig_eu),1):.0f} %), "
          f"netto snitt {sig_eu.netto.mean():+.2f} %, median {sig_eu.netto.median():+.2f} %")
    print(f"   lange {len(lange)} ({100*(lange.br>0).mean():.0f} % riktige, {lange.netto.mean():+.2f} %), "
          f"korte {len(korte)} ({100*(korte.br>0).mean():.0f} %, {korte.netto.mean():+.2f} %)")
    print(f"   verste {sig_eu.netto.min():+.2f} %, beste {sig_eu.netto.max():+.2f} %")
    eu_rad = {"handler": len(sig_eu), "riktig_fortegn": tr,
              "netto_snitt": round(float(sig_eu.netto.mean()), 2),
              "netto_median": round(float(sig_eu.netto.median()), 2),
              "lange": len(lange), "korte": len(korte), "netter": len(de),
              "fra": str(de.index[0].date()), "til": str(de.index[-1].date()),
              "korr_okt": round(float(np.corrcoef(de.natt, de.okt)[0, 1]), 3)}
except Exception as e:
    print(f"   EU-varianten feilet: {type(e).__name__}: {str(e)[:80]}")

print("")
print(EU_LINJE)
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
               "eu": eu_rad,
               "beslutning": {"min_handler": MIN_HANDLER, "min_treff_pst": MIN_TREFF,
                              "registrert": "2026-11-30", "versjon": "EU",
                              "instrument": "DRAM.DE (Defiance Memory UCITS ETF)",
                              "vindu": "22:00 til 09:00 norsk tid"},
               "v1_trukket": {"grunn": ("vinduet var i faste UTC-timer og sluttet en halvtime "
                                        "etter amerikansk aapning i sommertid, altsaa innsyn i "
                                        "fasiten for 123 av 142 netter"),
                              "gamle_tall": {"korr": 0.457, "handler": 66, "treff_pst": 73,
                                             "netto_snitt": 1.56}},
               "merknad": ("Regel v2: vinduet er 22:00 til 15:00 NORSK tid. v1 brukte faste "
                           "UTC-timer og var ikke handlbar; se rettelsen i toppen av fila. "
                           "Utforskende tall maalt foer fila ble skrevet, i utvalget og fra "
                           "ett regime (minneboom og krakk 2026). Bare nye handler etter "
                           "30.11.2026 teller mot beslutningsregelen. Ikke bordets maskineri.")},
              f, ensure_ascii=False, indent=1)
print("\nLagret sonder/dram_natt.json")
