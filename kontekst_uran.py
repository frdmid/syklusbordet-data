# ---------------------------------------------------------------------------
# kontekst_uran: holder kontrollserien for uranfutures levende (19.10.2026,
# Frodes bestilling).
#
# uran_futures_uke.csv ble lastet opp for haand 24.09.2026 (UxC-futures,
# nest naermeste kontrakt, ukentlig fra 2007) og ble aldri oppdatert; siste
# notering var 2026-09-20. Fila brukes av uran_kilde.py til aa kontrollere
# Camecos spotpris fra 2022, og av helse.py som en ukentlig kilde.
#
# Dette skriptet legger til en rad i uken: siste notering av naermeste
# UxC-kontrakt hos Yahoo (UX=F, CME). Yahoo gir bare dagens notering, ikke
# historikk, saa hullet fra 2026-09-27 til 2026-10-11 fylles ikke. Datoen er
# soendagen som starter uken noteringen er fra, som i den opprinnelige fila.
# Finnes soendagen fra foer, erstattes verdien. NB: fra 2026-10 er det
# naermeste kontrakt, ikke nest naermeste; forskjellen er liten, og
# kontrollen bruker median over maaneder.
#
# KILDE FRA 04.11.2026: UX=F hos Yahoo sto stille fra 2026-10-22 (kontrakten
# handles sjelden, og Yahoo oppdaterer da ikke), og ukeraden falt bort. Det
# hadde skjedd foer. Naa brukes Sprott Physical Uranium Trust foerst: Sprott
# verdsetter beholdningen daglig til en sammensatt spotpris (TradeTech, UxC,
# S&P Platts og Numerco), og spot = markedsverdien av uranet delt paa pund
# (sprott.com/api/FinancialData/v1/BullionCalculatorData, samme kall som
# fondets egen side gjoer; ingen konto). Sammenlignet 04.11.2026: Sprott
# 92,01 per 3. november, Cameco 91,55 for oktober, UX=F 88,5 per 22. oktober.
# Yahoo brukes bare hvis Sprott ikke svarer. Fra 2026-11 er raden altsaa
# spot, ikke futures; kontrollen i uran_kilde.py sammenligner med Camecos spot
# og blir ikke daarligere av det.
#
# KILDEKOLONNE FRA 23.12.2026 (gjennomgangen 11.11.2026, punkt 11: bruddet
# boer staa som en kolonne, saa en senere sonde ikke blander de to). Fila har
# naa tre kolonner: dato, uxc2, kilde. Kilden er fylt bakover etter de
# dokumenterte grensene over:
#   uxc_fut2   til og med 2026-09-20: UxC-futures, NEST naermeste kontrakt,
#              lastet opp for haand 24.09.2026.                  946 rader
#   uxf_fut1   2026-10-11 og 2026-10-18: Yahoo UX=F, NAERMESTE
#              kontrakt. Uken 2026-10-25 mangler: UX=F sto stille.  2 rader
#   sprott     fra 2026-11-01: Sprott Physical Uranium Trust,
#              sammensatt SPOT (TradeTech, UxC, Platts, Numerco).  8 rader
# Merk at de to ytterpunktene ikke maaler det samme: uxc_fut2 er en
# futureskontrakt, sprott er spot. Det er nettopp derfor kolonnen finnes.
#
# KOLONNEN SKAL ALLTID STAA SIST. uran_kilde.py (hashet av Championen) leser
# fila med iloc[:, :2] og helse.py med split(",")[0]. Begge taaler en kolonne
# bakerst og ingen av dem taaler en ny kolonne foran verdien.
#
# I tillegg (19.10.2026) skrives uran_kontrakt.json: spot og langsiktig
# kontraktspris fra Camecos side, forskjellen (spot / kontrakt - 1) med
# persentil mot egen historikk fra 1996, og de siste 60 maanedene til
# dashbordet (marked/uran_kontrakt). Kontekst, ikke en skaar:
# sonde_kjor_uran_spread fant at forskjellen ikke var et signal.
#
# Kalles hver uke fra shadow_challenger.kjor (som kontekst_laks og
# kontekst_regime). Fila er data, ikke kode, saa Championens hash (der
# uran_kilde.py er med) endres ikke. En feil her rammer ingenting annet.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import time
from zoneinfo import ZoneInfo

import requests

OSLO = ZoneInfo("Europe/Oslo")
FIL = "uran_futures_uke.csv"
SYM = "UX=F"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


SPROTT = "https://sprott.com/api/FinancialData/v1/BullionCalculatorData"


def sprott_spot(forrige=None):
    """Spot fra Sprott Physical Uranium Trust: markedsverdi av uranet / pund.
    Fondene ligger i fast rekkefoelge (gull, soelv, gull og soelv, PSLV-par,
    uran, kobber); fondets egen side leser uran som nummer 4, saa det gjoer vi
    ogsaa. Vakter: 20 til 300 USD per pund, minst 20 millioner pund, og
    hoeyst 40 % fra forrige rad i fila, saa et skifte i rekkefoelgen gir feil
    i stedet for soelvprisen."""
    for i in range(4):
        try:
            r = requests.get(SPROTT, headers=UA, timeout=40)
            d = r.json()
            if isinstance(d, str):
                d = json.loads(d)
            x = d[4]
            lbs, verdi = x.get("totalOunces1"), x.get("totalMarketValue")
            pris = verdi / lbs
            if not (lbs > 2e7 and 20 < pris < 300 and not x.get("totalOunces2")):
                raise ValueError(f"uventet post i Sprott-data: {round(pris, 2)}")
            if forrige and abs(pris / forrige - 1) > 0.4:
                raise ValueError(f"Sprott {round(pris, 2)} mot forrige {forrige}")
            return round(pris, 2), dt.date.fromisoformat(x["dateTimeStamp"][:10])
        except ValueError:
            raise
        except Exception:
            pass
        time.sleep(2 ** (i + 1))
    raise RuntimeError("Sprott ga ingen uranpris")


def siste_notering(forrige=None):
    """Sprott foerst, Yahoo (UX=F) hvis Sprott ikke svarer eller er eldre.
    Returnerer (pris, dato, kilde), der kilde er "sprott" eller "uxf_fut1".
    Kilden foelger med fordi de to ikke maaler det samme: Sprott er en
    sammensatt SPOT, UX=F er en FUTURESKONTRAKT. Se kildekolonnen under."""
    kand = []
    try:
        p, d = sprott_spot(forrige)
        kand.append((p, d, "sprott"))
    except Exception:
        pass
    try:
        p, d = yahoo_notering()
        kand.append((p, d, "uxf_fut1"))
    except Exception:
        pass
    if not kand:
        raise RuntimeError("verken Sprott eller Yahoo ga uranpris")
    return max(kand, key=lambda x: x[1])      # nyeste; Sprott vinner ved lik dato


def yahoo_notering():
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{SYM}",
                             params={"range": "5d", "interval": "1d"}, headers=UA, timeout=40)
            m = r.json()["chart"]["result"][0]["meta"]
            pris, tid = m.get("regularMarketPrice"), m.get("regularMarketTime")
            if pris and tid and 10 < float(pris) < 500:
                return float(pris), dt.datetime.fromtimestamp(int(tid), dt.timezone.utc).date()
        except Exception:
            pass
        time.sleep(2 ** (i + 1))
    raise RuntimeError(f"Yahoo ga ingen notering for {SYM}")


def oppdater(tekst, pris, dato, kilde):
    """Ren funksjon: returnerer ny filtekst med raden for uken til dato.

    KILDEKOLONNEN STAAR SIST, OG DET ER ET KRAV, IKKE EN SMAKSSAK.
    uran_kilde.py (en av Championens 16 hashede filer) leser fila med
    pd.read_csv(...).iloc[:, :2], og helse.py med l.split(",")[0]. Begge
    taaler en kolonne lagt til BAKERST og ingen av dem taaler en kolonne satt
    inn foer verdien. Flytt den aldri, og sett aldri inn en ny kolonne foran
    den."""
    sondag = dato - dt.timedelta(days=(dato.weekday() + 1) % 7)
    linjer = tekst.strip().splitlines()
    hode, rader = linjer[0], linjer[1:]
    if hode.count(",") < 2:                   # fil fra foer 23.12.2026
        hode = hode + ",kilde"
    ny = f"{sondag.isoformat()},{round(pris, 2)},{kilde}"
    if rader and rader[-1].split(",")[0] == sondag.isoformat():
        rader[-1] = ny
    elif rader and rader[-1].split(",")[0] > sondag.isoformat():
        return tekst          # aldri skriv bakover i tid
    else:
        rader.append(ny)
    return "\n".join([hode] + rader) + "\n"


CAMECO = "https://www.cameco.com/invest/markets/uranium-price"
KFIL = "uran_kontrakt.json"


def kontrakt(html=None, idag=None):
    """Spot og langsiktig kontraktspris fra Camecos tabell (maanedsslutt).
    Kontekst, ikke en skaar: sonde_kjor_uran_spread (09.10.2026) fant at
    forskjellen ikke varslet Cameco mot SPY over 12 mnd."""
    import io
    import pandas as pd
    if html is None:
        r = requests.get(CAMECO, headers=UA, timeout=60)
        r.raise_for_status()
        html = r.text
    for t in pd.read_html(io.StringIO(html)):
        ks = [c for c in t.columns if "spot" in str(c).lower()]
        kl = [c for c in t.columns if "long" in str(c).lower()]
        if not ks or not kl:
            continue
        d = pd.to_datetime(t.iloc[:, 0].astype(str), errors="coerce")
        df = pd.DataFrame({"spot": pd.to_numeric(t[ks[0]], errors="coerce").values,
                           "kontrakt": pd.to_numeric(t[kl[0]], errors="coerce").values}, index=d)
        df = df[df.index.notna()].dropna()
        if len(df) < 120:
            continue
        df.index = df.index.to_period("M")
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df["spread"] = 100 * (df.spot / df.kontrakt - 1)
        s = df.spread
        siste = df.index[-1]
        k12 = df.kontrakt.get(siste - 12)
        # Norsk dato, ikke maskinens (prosjektets tidsregel).
        return {"id": "uran_kontrakt", "laget": str(idag or dt.datetime.now(OSLO).date()),
                "mnd": str(siste),
                "spot": round(float(df.spot.iloc[-1]), 2), "kontrakt": round(float(df.kontrakt.iloc[-1]), 2),
                "spread_pst": round(float(s.iloc[-1]), 1),
                "spread_pctl": round(float((s <= s.iloc[-1]).mean() * 100), 0),
                "spread_median": round(float(s.median()), 1),
                "kontrakt_12m_pst": None if k12 is None else round(float(100 * (df.kontrakt.iloc[-1] / k12 - 1)), 1),
                "fra": str(df.index[0]),
                "kilde": "Cameco (UxC og TradeTech), månedsslutt; spot og langsiktig kontraktspris, USD/lb U3O8",
                "serie": [{"t": str(p), "spot": round(float(r.spot), 2), "kontrakt": round(float(r.kontrakt), 2)}
                          for p, r in df.iloc[-60:].iterrows()]}
    raise ValueError("fant ingen tabell med spot og langsiktig pris")


def kjor(lager, note=print):
    try:
        tekst = json.dumps(kontrakt(), ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(KFIL)
        if t is None:
            lager.opprett(KFIL, tekst)
        elif t != tekst:
            lager.erstatt(KFIL, tekst, sha)
        note(f"   kontekst {KFIL}: skrevet")
    except Exception as e:
        note(f"   kontekst {KFIL} feilet: {type(e).__name__}: {str(e)[:80]}")
    try:
        t, sha = lager.les(FIL)
        if t is None:
            raise RuntimeError(f"{FIL} finnes ikke")
        try:
            forrige = float(t.strip().splitlines()[-1].split(",")[1])
        except Exception:
            forrige = None
        pris, dato, kilde = siste_notering(forrige)
        # Norsk dato, ikke maskinens: date.today() er forbudt i prosjektet.
        if (dt.datetime.now(OSLO).date() - dato).days > 10:
            raise RuntimeError(f"notering fra {dato} er for gammel")
        ny = oppdater(t, pris, dato, kilde)
        if ny != t:
            lager.erstatt(FIL, ny, sha)
        note(f"   kontekst {FIL}: {dato} {pris} ({kilde})")
    except Exception as e:
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    p, d, k = siste_notering()
    print(p, d, k)
    print(oppdater(open(FIL, encoding="utf-8").read(), p, d, k).strip().splitlines()[-3:])
