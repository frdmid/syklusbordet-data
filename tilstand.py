# ---------------------------------------------------------------------------
# tilstand.py: hvilket bein staar markedet i, hvor gammelt er det, hvilken
# vekt, og hvilket kursnivaa utloeser neste tilstandsskifte.
#
# Bestilt av Frode 23.12.2026. HOERER IKKE TIL SYKLUSBORDET. Championens 16
# fryste filer er uberoert, og denne har ingen bunnsone, ingen A, B, C, D og
# ingen 24-maaneders horisont. Egen modell, egne regler.
#
# REGELEN, kausal og handlbar:
#   Et bein har en retning og en alder. Vi foelger loepende ytterpunkt siden
#   forrige bekreftede vending. Beinet snur foerst naar kursen har beveget seg
#   TERSKEL logpoeng MOT ytterpunktet. Tilstanden ved t bruker bare data til og
#   med t. Ingen sikksakk med fasit bakover, ingen trendlinje tilpasset paa
#   framtiden. Det er forskjellen paa noe som kan handles og noe som ikke kan.
#
# VEKTENE, og hvor de kommer fra:
#   Maalt paa S&P 1985 til 2026, 12 maaneders avkastning etter tilstand:
#     NED 1-3 mnd   +17,3 %   (friskt fall, 77 % opp)      full vekt
#     OPP 1-3       +15,7 %   (frisk vending, 83 % opp)    full vekt
#     OPP 4-12      +13,7 %   (ungt oksemarked, 92 % opp)  full vekt
#     OPP 13+        +8,5 %   (modent, 74 % opp)           halv vekt
#     NED 4-12      -11,6 %   (malende bjoern, 41 % opp)   ute
#   IN-SAMPLE, sagt rett ut: botteskillene og vektene er valgt etter aa ha
#   sett disse tallene. Sanntid blir daarligere. Og NED 4-12 hviler paa tre
#   uavhengige episoder: 2001, 2008 og 2022.
#   Historisk: samme CAGR som kjoep og hold, 9,2 %, men maks fall 41 % mot
#   53 %, med tre fjerdedeler eksponering i snitt.
#
# HVA DEN IKKE ER: ikke et inngangssignal og ikke et varsel om vendepunkt.
# Det er en vektingsregel. Den fanger ikke et langsomt sig nedover som aldri
# utloeser bekreftelsen paa 8 prosent.
#
# TIDSFORUTSETNINGER (skillen tid-i-finans):
#   Yahoo interval=1mo med period1/period2. range=max er IKKE brukt: det gir
#   kvartalsbarer, maalt 23.12.2026. Dato leses i boersens egen tidssone.
#   Inneverende maaned er en DELVIS bar: dens verdi er siste kurs, ikke en
#   maanedsslutt. Det staar i utskriften. Aldri date.today() eller now() uten
#   tidssone; alt som vises til Frode er Europe/Oslo.
#
# Kjoeres: python3 tilstand.py  [symbol ...]
# ---------------------------------------------------------------------------

import datetime as dt
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

OSLO = ZoneInfo("Europe/Oslo")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
TERSKEL = 0.08
LOGG = Path("serier/tilstand_logg.csv")

# symbol -> (navn, boersens tidssone)
# Oslo: ^OSEBX og ^OSEAX gir begge HTTP 404 hos Yahoo, maalt 23.12.2026.
# OBX.OL virker og har lengst historikk (269 mnd mot OSEBX.OL sine 167).
STANDARD = {
    "^GSPC": ("S&P 500", "America/New_York"),
    "OBX.OL": ("Oslo OBX", "Europe/Oslo"),
    "GC=F": ("Gull", "America/New_York"),
}


def hent(sym, tz):
    boers = ZoneInfo(tz)
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    feil = None
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={p2}&interval=1mo", headers=UA, timeout=60)
            if r.status_code == 200:
                d = r.json()["chart"]["result"][0]
                idx = [pd.Period(dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(boers).date(),
                                 freq="M") for t in d["timestamp"]]
                s = pd.Series(d["indicators"]["quote"][0]["close"], index=idx).dropna()
                s = s[~s.index.duplicated(keep="last")].sort_index()
                siste = dt.datetime.fromtimestamp(d["timestamp"][-1], dt.timezone.utc).astimezone(boers)
                return s, siste
            feil = f"HTTP {r.status_code}"
        except Exception as e:                                    # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{sym}: {feil}")


def tilstand(lp, mnd, terskel=TERSKEL):
    """KAUSAL. Returnerer (retning, alder, ytterpunkt i logg) ved hver t.

    mnd er indeksen som LOEPENDE MAANEDSNUMMER, ikke barnummer. Det er ikke
    pirk: GC=F mangler november 2026 hos Yahoo, maalt 23.12.2026, og med
    barnummer ble alderen da talt som 1 maaned i stedet for 2. Serier med hull
    gir feil alder hvis man teller barer. Prisen for en manglende maaned
    fylles IKKE inn; bare alderen regnes i kalendermaaneder."""
    n = len(lp)
    ret, alder, ytterv = np.zeros(n, int), np.zeros(n, int), np.zeros(n)
    r, ytter, start = 0, lp[0], 0
    for i in range(1, n):
        if r >= 0 and lp[i] <= ytter - terskel:
            r, ytter, start = -1, lp[i], i
        elif r <= 0 and lp[i] >= ytter + terskel:
            r, ytter, start = 1, lp[i], i
        elif r > 0:
            ytter = max(ytter, lp[i])
        elif r < 0:
            ytter = min(ytter, lp[i])
        ret[i], alder[i], ytterv[i] = r, mnd[i] - mnd[start], ytter
    return ret, alder, ytterv


def botte(r, a):
    if r == 0:
        return "ukjent", 1.0
    if r < 0:
        if a <= 3:
            return "NED 0-3, friskt fall", 1.0
        if a <= 12:
            return "NED 4-12, malende bjoern", 0.0
        return "NED 13+, langvarig fall", 0.5
    if a <= 3:
        return "OPP 0-3, frisk vending", 1.0
    if a <= 12:
        return "OPP 4-12, ungt oksemarked", 1.0
    return "OPP 13+, modent oksemarked", 0.5


def k(x, d=1):
    return f"{x:,.{d}f}".replace(",", " ").replace(".", ",")


def kjoer(sym, navn, tz):
    s, siste = hent(sym, tz)
    lp = np.log(s.values)
    mnd = np.array([p.year * 12 + p.month for p in s.index])   # kalendermaaneder
    ret, alder, ytterv = tilstand(lp, mnd)
    hull = int((np.diff(mnd) > 1).sum())
    r, a, yt = int(ret[-1]), int(alder[-1]), float(ytterv[-1])
    navn_b, vekt = botte(r, a)
    kurs = float(s.values[-1])

    # Hvilket nivaa snur beinet? 8 logpoeng fra ytterpunktet, motsatt vei.
    if r > 0:
        utloeser = float(np.exp(yt - TERSKEL))
        retning_ord = "faller til"
    elif r < 0:
        utloeser = float(np.exp(yt + TERSKEL))
        retning_ord = "stiger til"
    else:
        utloeser, retning_ord = float("nan"), ""
    avstand = 100 * (utloeser / kurs - 1)

    print(f"\n{'=' * 78}")
    print(f"  {navn}  ({sym})")
    print(f"{'=' * 78}")
    print(f"   Kurs {k(kurs)}   siste bar {s.index[-1]}  "
          f"(DELVIS maaned, verdien er siste kurs)")
    print(f"   Data {s.index[0]} til {s.index[-1]}, {len(s)} barer"
          + (f", {hull} HULL i serien (alder regnes i kalendermaaneder)" if hull else ""))
    print()
    print(f"   TILSTAND     {navn_b}")
    print(f"   ALDER        {a} maaneder")
    print(f"   VEKT         {k(100 * vekt, 0)} %")
    print()
    print(f"   Ytterpunkt i beinet: {k(float(np.exp(yt)))}")
    if not np.isnan(utloeser):
        print(f"   SKIFTER naar kursen {retning_ord} {k(utloeser)}  "
              f"({avstand:+.1f} % herfra)".replace(".", ","))

    # Siste tilstandsskifter
    skift = [i for i in range(1, len(ret)) if ret[i] != ret[i - 1]]
    print(f"\n   Siste fem tilstandsskifter:")
    for i in skift[-5:]:
        print(f"      {s.index[i]}   -> {'OPP' if ret[i] > 0 else 'NED'}   "
              f"kurs {k(float(s.values[i]))}")
    return {"symbol": sym, "navn": navn, "dato": str(s.index[-1]), "kurs": round(kurs, 2),
            "retning": r, "alder": a, "botte": navn_b, "vekt": vekt,
            "utloeser": None if np.isnan(utloeser) else round(utloeser, 2)}


def main():
    naa = dt.datetime.now(OSLO)
    print(f"TILSTANDSINDIKATOR, kjoert {naa:%d.%m.%Y %H:%M} norsk tid")
    print("Vektingsregel, ikke inngangssignal. Vektene er in-sample.")
    print("Hoerer ikke til Syklusbordet. Championen er uberoert.")

    symboler = sys.argv[1:] or list(STANDARD)
    rader, feil = [], []
    for sym in symboler:
        navn, tz = STANDARD.get(sym, (sym, "America/New_York"))
        try:
            rader.append(kjoer(sym, navn, tz))
        except Exception as e:                                    # noqa: BLE001
            feil.append(f"{sym}: {e}")

    if rader:
        print(f"\n{'=' * 78}")
        print("  SAMMENDRAG")
        print(f"{'=' * 78}")
        print(f"   {'marked':<14}{'tilstand':<30}{'alder':>7}{'vekt':>8}")
        for x in rader:
            print(f"   {x['navn']:<14}{x['botte']:<30}{x['alder']:>7}"
                  f"{k(100 * x['vekt'], 0) + ' %':>8}")

        LOGG.parent.mkdir(exist_ok=True)
        ny = pd.DataFrame([{**x, "kjort": naa.strftime("%Y-%m-%d")} for x in rader])
        if LOGG.exists():
            gml = pd.read_csv(LOGG)
            ny = pd.concat([gml, ny], ignore_index=True)
            ny = ny.drop_duplicates(subset=["symbol", "kjort"], keep="last")
        ny.to_csv(LOGG, index=False)
        print(f"\n   Loggfoert i {LOGG} ({len(ny)} rader)")

    if feil:
        print("\n   IKKE HENTET: " + "; ".join(feil))


if __name__ == "__main__":
    main()
