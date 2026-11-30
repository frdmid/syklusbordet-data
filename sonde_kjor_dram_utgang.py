# ---------------------------------------------------------------------------
# sonde_kjor_dram_utgang: finnes det en bedre utgang enn salg paa lukk?
#
# Frodes spoersmaal 30.11.2026. Inngangen ligger fast: signal i natt, kjoep i
# aapningen 09:00. Spoersmaalet er bare hva man gjoer resten av dagen. Han
# nevnte tre familier, og de er med alle tre: selg paa en prosentstigning,
# selg paa et klokkeslett, selg paa et moenster.
#
# DATAGRUNNLAG: timesbarer for DRAM.DE fra Yahoo, som rekker hele utvalget
# (116 dager fra noteringen 22.06.2026). Ni barer per oekt, 09:00 til 17:30.
# Nattbevegelsen regnes som i den registrerte regelen: perpens kurs 22:00
# norsk tid mot 09:00 neste dag, fra Hyperliquids timescandles.
#
# TO TING SOM GJOER TALLENE SVAKERE ENN DE SER UT:
#   1. En timesbar skjuler veien inni seg. Naar bade gevinstmaalet og stoppen
#      ligger innenfor samme bar, vet vi ikke hva som kom foerst. Da antas
#      STOPPEN foerst. Det er den konservative siden, og den gjoer
#      gevinstmaal med stopp systematisk litt daarligere enn virkeligheten,
#      ikke bedre.
#   2. Alle utgangene maales paa de SAMME 43 handlene regelen ble funnet i.
#      Jeg proever rundt tjue regler paa dem. Den beste av tjue ser alltid bra
#      ut. Derfor K4 under.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Regelen maa slaa salg paa lukk paa BADE snitt og median, netto.
#   K2  Minst 25 handler, og forbedringen maa ikke snu fortegn i delmengden
#       av bare lange handler (den Frode faktisk simulerer).
#   K3  Ta vekk den beste enkelthandelen: regelen maa fortsatt slaa lukk paa
#       snitt. Ellers er det en handel og ikke en regel.
#   K4  Forbedringen maa vaere stoerre enn 95. persentil av det en TILFELDIG
#       utgang gir. Nullfamilien er 500 trekninger der hver handel avsluttes
#       paa en tilfeldig bar i oekten. Slaar ikke den beste regelen den
#       terskelen, er funnet stoey, uansett hvor pent snittet ser ut.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte regelen
# fra 30.11.2026 (kjoep 09:00, salg 17:30) staar laast og krever 30 nye
# handler uansett hva som staar her. En utgang som bestaar alle fire er en
# KANDIDAT til en egen, ny regel med egen startdato. Aa bytte utgang paa den
# laaste regelen naa ville vaere aa flytte maalstengene etter at ballen er
# sparket, og det er nettopp det Shadow-OOS er bygget for aa hindre.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
PERP, ETF = "xyz:DRAM", "DRAM.DE"
GRENSE, KOST = 3.0, 0.25
UT_TIME, INN_TIME = 22, 9
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def perp_timer():
    d = requests.post("https://api.hyperliquid.xyz/info", timeout=60,
                      json={"type": "candleSnapshot",
                            "req": {"coin": PERP, "interval": "1h",
                                    "startTime": 0, "endTime": int(time.time() * 1000)}}).json()
    return {pd.Timestamp(x["t"], unit="ms", tz="UTC"): float(x["c"]) for x in d}


def etf_barer(omraade="730d", steg="60m"):
    """Intradagbarer i norsk tid, gruppert per boersdag."""
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{ETF}"
                     f"?range={omraade}&interval={steg}", headers=UA, timeout=60).json()
    d = r["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    dager = {}
    for i, ts in enumerate(d["timestamp"]):
        o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
        if None in (o, h, l, c):
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(OSLO)
        dager.setdefault(t.date(), []).append({"tid": t, "aapen": o, "hoy": h, "lav": l, "lukk": c})
    i_dag = dt.datetime.now(OSLO).date()
    return {d0: sorted(b, key=lambda x: x["tid"]) for d0, b in dager.items() if d0 < i_dag}


def natt_per_dag(c1, datoer):
    ut = {}
    for d0 in datoer:
        a = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, tzinfo=OSLO) - dt.timedelta(hours=24 - UT_TIME + INN_TIME)
        b = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, tzinfo=OSLO)
        ka = c1.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("h"))
        kb = c1.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("h"))
        if ka and kb:
            ut[d0] = 100 * (kb / ka - 1)
    return ut


# ----------------------------------------------------------------- utgangene
def ut_lukk(b, inn, retn):
    return b[-1]["lukk"]


def ut_tid(timen):
    def f(b, inn, retn):
        for r in b:
            if r["tid"].hour >= timen:
                return r["lukk"]
        return b[-1]["lukk"]
    return f


def _naadd(rad, maal, opp):
    """Ble nivaaet beroert inne i baren?"""
    return rad["hoy"] >= maal if opp else rad["lav"] <= maal


def ut_maal(gevinst=None, stopp=None):
    """Gevinstmaal og stopp, begge regnet fra inngangen og speilvendt for
    korte handler. Ligger begge inne i samme bar, antas STOPPEN foerst."""
    def f(b, inn, retn):
        g = inn * (1 + retn * gevinst / 100) if gevinst else None
        s = inn * (1 - retn * stopp / 100) if stopp else None
        for rad in b:
            traff_s = s is not None and _naadd(rad, s, retn < 0)
            traff_g = g is not None and _naadd(rad, g, retn > 0)
            if traff_s:
                return s
            if traff_g:
                return g
        return b[-1]["lukk"]
    return f


def ut_trail(avstand):
    """Glidende stopp: ut naar kursen faller avstand prosent fra beste nivaa
    hittil i oekten, maalt paa barenes topp og bunn."""
    def f(b, inn, retn):
        beste = inn
        for rad in b:
            beste = max(beste, rad["hoy"]) if retn > 0 else min(beste, rad["lav"])
            niva = beste * (1 - retn * avstand / 100)
            if _naadd(rad, niva, retn < 0):
                return niva
        return b[-1]["lukk"]
    return f


def ut_null(etter):
    """Moenster: er handelen foerst `etter` prosent i pluss, settes stoppen
    paa inngangen. Ellers holdes den til lukk."""
    def f(b, inn, retn):
        oppe = False
        for rad in b:
            if not oppe and _naadd(rad, inn * (1 + retn * etter / 100), retn > 0):
                oppe = True
                continue
            if oppe and _naadd(rad, inn, retn < 0):
                return inn
        return b[-1]["lukk"]
    return f


def ut_halv(b, inn, retn):
    """Moenster: ut naar halvparten av dagens beste gevinst er gitt tilbake."""
    beste = inn
    for rad in b:
        beste = max(beste, rad["hoy"]) if retn > 0 else min(beste, rad["lav"])
        if retn * (beste - inn) <= 0:
            continue
        niva = inn + (beste - inn) / 2
        if _naadd(rad, niva, retn < 0):
            return niva
    return b[-1]["lukk"]


def ut_foerste_ned(b, inn, retn):
    """Moenster: ut paa lukk i foerste bar som lukker mot deg."""
    for i in range(1, len(b)):
        if retn * (b[i]["lukk"] - b[i - 1]["lukk"]) < 0:
            return b[i]["lukk"]
    return b[-1]["lukk"]


REGLER = [("lukk 17:30 (dagens regel)", ut_lukk)]
REGLER += [(f"tid {t}:00", ut_tid(t)) for t in (10, 11, 12, 13, 14, 15, 16, 17)]
REGLER += [(f"gevinstmaal +{g}", ut_maal(gevinst=g)) for g in (0.5, 1, 2, 3)]
REGLER += [(f"stopp -{s}", ut_maal(stopp=s)) for s in (1, 2, 3)]
REGLER += [(f"maal +{g} og stopp -{s}", ut_maal(gevinst=g, stopp=s))
           for g, s in ((1, 1), (2, 2), (2, 1), (3, 2))]
REGLER += [(f"glidende stopp {a}", ut_trail(a)) for a in (1, 2)]
REGLER += [(f"nullstopp etter +{e}", ut_null(e)) for e in (1, 2)]
REGLER += [("halv gevinst gitt tilbake", ut_halv), ("foerste bar mot deg", ut_foerste_ned)]


def kjoer(handler, f):
    ut = []
    for h in handler:
        pris = f(h["barer"], h["inn"], h["retn"])
        ut.append(100 * (pris / h["inn"] - 1) * h["retn"] - KOST)
    return np.array(ut)


def rad(navn, v, grunn=None):
    s = (f"   {navn:28} {len(v):3} handler, snitt {v.mean():+6.2f} %, "
         f"median {np.median(v):+6.2f} %, treff {100 * (v > 0).mean():5.1f} %, "
         f"verste {v.min():+6.2f} %")
    if grunn is not None:
        s += f", mot lukk {v.mean() - grunn.mean():+6.2f} pp"
    return s


if __name__ == "__main__":
    print("=" * 94)
    print("FINNES DET EN BEDRE UTGANG ENN SALG PAA LUKK?")
    print("=" * 94)
    barer = etf_barer()
    c1 = perp_timer()
    natt = natt_per_dag(c1, sorted(barer))

    handler = []
    for d0 in sorted(barer):
        n = natt.get(d0)
        if n is None or abs(n) < GRENSE:
            continue
        b = barer[d0]
        if len(b) < 3:
            continue
        handler.append({"dato": d0, "natt": n, "retn": 1 if n > 0 else -1,
                        "inn": b[0]["aapen"], "barer": b})
    lange = [h for h in handler if h["retn"] > 0]
    print(f"   {len(barer)} boersdager med timesbarer, {len(handler)} signaldager, "
          f"{len(lange)} av dem lange")
    print(f"   median antall barer per oekt: {int(np.median([len(h['barer']) for h in handler]))}")
    print(f"   kostnad {KOST} % tur og retur, lik for alle utganger")
    print()

    grunn = kjoer(handler, ut_lukk)
    res = {}
    print("ALLE SIGNALDAGER (lang paa signal opp, kort paa signal ned)")
    for navn, f in REGLER:
        v = kjoer(handler, f)
        res[navn] = v
        print(rad(navn, v, None if navn.startswith("lukk") else grunn))
    print()

    g_lang = kjoer(lange, ut_lukk)
    print("BARE LANGE HANDLER (den Frode simulerer)")
    for navn, f in REGLER:
        v = kjoer(lange, f)
        print(rad(navn, v, None if navn.startswith("lukk") else g_lang))
    print()

    # ---------------------------------------------------------------- K4
    print("NULLFAMILIEN: hva en TILFELDIG utgang gir (500 trekninger)")
    rng = np.random.default_rng(20261130)
    null = []
    for _ in range(500):
        v = []
        for h in handler:
            b = h["barer"]
            pris = b[rng.integers(0, len(b))]["lukk"]
            v.append(100 * (pris / h["inn"] - 1) * h["retn"] - KOST)
        null.append(np.mean(v) - grunn.mean())
    null = np.array(null)
    terskel = float(np.percentile(null, 95))
    print(f"   snitt {null.mean():+.2f} pp, 95. persentil {terskel:+.2f} pp mot lukk")
    print()

    print("=" * 94)
    print("MOT KRITERIENE")
    print("=" * 94)
    best, dom = None, {}
    for navn, v in res.items():
        if navn.startswith("lukk"):
            continue
        k1 = v.mean() > grunn.mean() and np.median(v) > np.median(grunn)
        vl, gl = kjoer(lange, dict(REGLER)[navn]), g_lang
        k2 = len(v) >= 25 and (vl.mean() - gl.mean()) > 0
        i = int(np.argmax(v))
        uten = np.delete(v, i)
        uten_g = np.delete(grunn, i)
        k3 = uten.mean() > uten_g.mean()
        k4 = (v.mean() - grunn.mean()) > terskel
        dom[navn] = {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4": bool(k4),
                     "bestaatt": bool(k1 and k2 and k3 and k4),
                     "mot_lukk_pp": round(float(v.mean() - grunn.mean()), 2)}
        if k1 and k2 and k3 and k4:
            print(f"   BESTAATT: {navn}  ({v.mean() - grunn.mean():+.2f} pp mot lukk)")
        if best is None or v.mean() > res[best].mean():
            best = navn
    if not any(x["bestaatt"] for x in dom.values()):
        print("   INGEN utgang bestod alle fire kriteriene.")
    b = dom[best]
    print(f"\n   Beste snitt hadde «{best}», {b['mot_lukk_pp']:+.2f} pp mot lukk: "
          f"K1 {'ja' if b['K1'] else 'nei'}, K2 {'ja' if b['K2'] else 'nei'}, "
          f"K3 {'ja' if b['K3'] else 'nei'}, K4 {'ja' if b['K4'] else 'nei'}")
    print("\n   Uansett utfall: den registrerte regelen (kjoep 09:00, salg 17:30)")
    print("   staar laast og krever 30 nye handler. En utgang som bestaar her er")
    print("   en NY regel med egen startdato, ikke en endring av den gamle.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "dager": len(barer), "handler": len(handler), "lange": len(lange),
          "kost_pst": KOST, "null_95_pp": round(terskel, 2),
          "lukk": {"snitt": round(float(grunn.mean()), 2),
                   "median": round(float(np.median(grunn)), 2),
                   "treff_pst": round(float(100 * (grunn > 0).mean()), 1)},
          "regler": {navn: {"snitt": round(float(v.mean()), 2),
                            "median": round(float(np.median(v)), 2),
                            "treff_pst": round(float(100 * (v > 0).mean()), 1),
                            "mot_lukk_pp": round(float(v.mean() - grunn.mean()), 2)}
                     for navn, v in res.items()},
          "dom": dom}
    sti = os.path.join(ROT, "sonder", "dram_utgang.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
