# ---------------------------------------------------------------------------
# sonde_kjor_hydro_alu: aluminium om natten mot Norsk Hydro neste dag
#
# Frodes bestilling 01.12.2026, etter at Hydro brøt stoerrelsesregelen i
# raavaresonden: likvid papir (25 millioner euro per dag), men b_oekt +0,409
# med t 6,13 mot aluminium over natten, og responsen overlevde at
# dagtidsbevegelsen ble regnet bort.
#
# DETTE ER EN UNDERSOEKELSE SOM SKAL KUNNE AVLIVE FUNNET. Tallet fra
# raavaresonden er lovende nok til at den egentlige jobben er aa lete etter
# grunner til at det IKKE er ekte. Derfor er halve sonden kontroller:
#
#   KONTROLL A, er det aluminium eller bare risiko? Samme regel kjoeres med
#       SPY som signal. Virker SPY like godt, maaler vi global risikostemning
#       og ikke aluminium.
#       RETTET UNDER KJOERING 01.12.2026: foerste utgave brukte vinduet 17:00
#       til 09:00 ogsaa for SPY. SPY har ingen kurs 09:00 norsk tid, saa
#       oppslaget ga null handler og kontrollen maalte ingenting. SPY er en
#       amerikansk aksje-ETF; dens "natt" for Oslo er GAARSDAGENS AMERIKANSKE
#       OEKT, akkurat som i sonde_kjor_leadlag_norden.py. Kriteriet staar
#       uendret, det var maalingen som var feil.
#   KONTROLL B, er det Hydro eller bare Oslo? Samme aluminiumssignal kjoeres
#       mot DNB og Telenor, som ikke har aluminiumseksponering. Virker det
#       der ogsaa, maaler vi noe annet.
#   KONTROLL C, er det nattbevegelsen eller samtidig bevegelse? Oekten
#       regresseres mot nattbevegelsen ETTER at aluminiumsbevegelsen i
#       Oslo-aapningstiden er regnet bort.
#   KONTROLL D, er det faa dager? De tre beste handlene tas vekk.
#
# TERSKELEN VELGES IKKE ETTER HVA SOM SER BEST UT. Regelen maa virke paa
# HELE spennet 0,5 til 2,0 prosent, og vi registrerer 1,0 med mindre den
# faller der. Det er for aa hindre at grensen tilpasses tallene.
#
# EN SVAKHET SOM IKKE LAR SEG FIKSE: ALI=F er CME-kontrakten. LME er den
# egentlige referansen for aluminium og finnes ikke gratis. CME foelger LME,
# men er tynnere, saa signalet vi maaler er en stoeyete versjon av det
# egentlige. Det trekker i retning av at en ekte LME-basert regel ville vaert
# BEDRE, ikke daarligere, men det er en antakelse og ikke en maaling.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  b_oekt maa ha t-verdi over 2 etter kontroll C.
#   K2  Minst 25 handler, treffrate minst 55 prosent og netto over null
#       etter 0,073 prosent kostnad, paa HVER av terskelene 0,5 / 1,0 /
#       1,5 / 2,0 prosent.
#   K3  Positiv netto i BEGGE halvdeler av perioden, paa terskelen 1,0.
#   K4  Uten de tre beste handlene maa netto fortsatt vaere over null.
#   K5  Kontrollene: aluminium mot Hydro maa gi hoeyere netto enn BAADE
#       SPY mot Hydro OG aluminium mot DNB og Telenor. Ellers maaler vi noe
#       annet enn vi tror.
#
# BESTAAR DEN ALT: regelen registreres med egen startdato og krav om 30 nye
# handler, som de tre andre, og faar sin egen fane paa bordet.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
ALU, HYDRO = "ALI=F", "NHY.OL"
KONTROLL_SIGNAL = "SPY"
KONTROLL_AKSJER = ["DNB.OL", "TEL.OL"]
UT_T, INN_T, STENG_T = 17, 9, 16
KOST = 0.073
TERSKLER = [0.5, 1.0, 1.5, 2.0]
REGISTRER_PAA = 1.0


def hent(sym, steg, omr):
    for i in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?range={omr}&interval={steg}", headers=UA, timeout=45).json()
            return r["chart"]["result"][0]
        except Exception:
            if i == 2:
                return None
            time.sleep(3 * (i + 1))


def timer(sym):
    d = hent(sym, "60m", "730d")
    if not d:
        return None
    q = d["indicators"]["quote"][0]
    rader = {}
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None:
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(OSLO)
        rader[t.replace(minute=0, second=0, microsecond=0)] = float(q["close"][i])
    return pd.Series(rader).sort_index()


def aksje(sym):
    d = hent(sym, "1d", "730d")
    if not d:
        return None
    q = d["indicators"]["quote"][0]
    df = pd.DataFrame({"open": q["open"], "close": q["close"], "volume": q["volume"]},
                      index=pd.to_datetime(pd.to_datetime(d["timestamp"], unit="s",
                                                          utc=True).date)).dropna()
    return df[~df.index.duplicated(keep="last")]


def _pris(serie, d0, time_t):
    b = pd.Timestamp(dt.datetime(d0.year, d0.month, d0.day, time_t, tzinfo=OSLO))
    f = serie[(serie.index >= b - pd.Timedelta(hours=4)) & (serie.index <= b)]
    return float(f.iloc[-1]) if len(f) else None


def natt(serie, dager):
    """17:00 forrige boersdag til 09:00. Oslo stenger 16:25 og aapner 09:00,
    saa begge punktene ligger utenfor oekten."""
    ut = {}
    for i in range(1, len(dager)):
        a, b = _pris(serie, dager[i - 1], UT_T), _pris(serie, dager[i], INN_T)
        if a and b:
            ut[pd.Timestamp(dager[i])] = 100 * (b / a - 1)
    return pd.Series(ut)


def dagtid(serie, dager):
    """09:00 til 16:00 samme dag, altsaa mens Oslo er aapen."""
    ut = {}
    for d0 in dager:
        a, b = _pris(serie, d0, INN_T), _pris(serie, d0, STENG_T)
        if a and b:
            ut[pd.Timestamp(d0)] = 100 * (b / a - 1)
    return pd.Series(ut)


def ols(y, x, minst=50):
    d = pd.concat({"y": y, "x": x}, axis=1).dropna()
    n = len(d)
    if n < minst or d.x.std() == 0:
        return None
    b, a = np.polyfit(d.x, d.y, 1)
    rest = d.y - (a + b * d.x)
    se = math.sqrt((rest ** 2).sum() / (n - 2)) / math.sqrt(((d.x - d.x.mean()) ** 2).sum())
    return {"b": float(b), "t": float(b / se) if se else 0.0, "n": int(n)}


def fortegnstest(treff, n):
    from math import comb
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n if n else 1.0


def handel(L, okt, grense, maske=None):
    d = pd.concat({"n": L, "o": okt}, axis=1).dropna()
    if maske is not None:
        d = d[d.index.isin(maske)]
    s = d[d.n.abs() >= grense]
    if len(s) < 3:
        return {"handler": int(len(s))}
    br = np.sign(s.n) * s.o
    netto = br - KOST
    tr = int((br > 0).sum())
    return {"handler": int(len(s)), "treff": tr,
            "treffrate": round(float(100 * tr / len(s)), 1),
            "netto_snitt": round(float(netto.mean()), 3),
            "netto_median": round(float(netto.median()), 3),
            "netto_sum": round(float(netto.sum()), 1),
            "p": round(float(fortegnstest(tr, len(s))), 4),
            "verste": round(float(netto.min()), 2), "beste": round(float(netto.max()), 2),
            "_netto": netto}


def vis(navn, h):
    if h.get("handler", 0) < 3:
        print(f"   {navn:34} for faa handler ({h.get('handler', 0)})")
        return
    print(f"   {navn:34} {h['handler']:3} handler, treff {h['treffrate']:5.1f} %, "
          f"netto {h['netto_snitt']:+.3f} %, median {h['netto_median']:+.3f} %, p {h['p']:.4f}")


if __name__ == "__main__":
    print("=" * 96)
    print("ALUMINIUM OM NATTEN MOT NORSK HYDRO")
    print("=" * 96)
    alu = timer(ALU)
    nhy = aksje(HYDRO)
    dager = list(nhy.index.date)
    L_alu = natt(alu, dager)
    # SPY: gaarsdagens amerikanske oekt, lukk mot aapning, forskjoevet en dag.
    spy_d = aksje(KONTROLL_SIGNAL)
    L_spy = (100 * (spy_d.close / spy_d.open - 1)).shift(1)
    D_alu = dagtid(alu, dager)
    okt = 100 * (nhy.close / nhy.open - 1)
    gap = 100 * (nhy.open / nhy.close.shift(1) - 1)
    oms = float((nhy.volume * nhy.close).median()) / 10.69
    print(f"   {len(L_alu)} netter, Hydro omsetter {oms:,.0f} EUR/dag i median")
    print(f"   en handel paa 10 000 euro er {100 * 10000 / oms:.2f} % av dagen (K5)")
    print(f"   nattbevegelsen i aluminium: median {L_alu.abs().median():.2f} %, "
          f"over 1 % paa {int((L_alu.abs() >= 1).sum())} av {len(L_alu)} netter\n")

    print("GRUNNTALL")
    g, o = ols(gap, L_alu), ols(okt, L_alu)
    print(f"   gapet mot natten   b {g['b']:+.3f}, t {g['t']:+.2f}")
    print(f"   oekten mot natten  b {o['b']:+.3f}, t {o['t']:+.2f}")
    rest = okt - ols(okt, D_alu)["b"] * D_alu
    oc = ols(rest, L_alu)
    print(f"   KONTROLL C, oekten etter at dagtiden er regnet bort: "
          f"b {oc['b']:+.3f}, t {oc['t']:+.2f}")

    print("\nK2, alle terskler")
    res = {}
    for x in TERSKLER:
        h = handel(L_alu, okt, x)
        res[str(x)] = {k: v for k, v in h.items() if not k.startswith("_")}
        vis(f"aluminium, grense {x} %", h)

    print("\nK3, to halvdeler paa terskel 1,0")
    midt = nhy.index[len(nhy) // 2]
    h1 = handel(L_alu, okt, REGISTRER_PAA, maske=nhy.index[nhy.index < midt])
    h2 = handel(L_alu, okt, REGISTRER_PAA, maske=nhy.index[nhy.index >= midt])
    vis("foerste halvdel", h1)
    vis("andre halvdel", h2)

    print("\nK4, uten de tre beste handlene")
    hh = handel(L_alu, okt, REGISTRER_PAA)
    u = np.sort(hh["_netto"].values)[:-3]
    print(f"   {len(u)} handler, netto {u.mean():+.3f} %, treff {100 * (u > 0).mean():.1f} %")

    print("\nK5, kontrollene")
    k_spy = handel(L_spy, okt, REGISTRER_PAA)
    vis("KONTROLL A, SPY mot Hydro", k_spy)
    k_aksje = {}
    for sym in KONTROLL_AKSJER:
        df = aksje(sym)
        o2 = 100 * (df.close / df.open - 1)
        hk = handel(L_alu, o2, REGISTRER_PAA)
        k_aksje[sym] = {k: v for k, v in hk.items() if not k.startswith("_")}
        vis(f"KONTROLL B, aluminium mot {sym}", hk)

    k1 = oc and abs(oc["t"]) > 2
    k2 = all(res[str(x)].get("handler", 0) >= 25 and res[str(x)].get("treffrate", 0) >= 55
             and res[str(x)].get("netto_snitt", -9) > 0 for x in TERSKLER)
    k3 = h1.get("netto_snitt", -9) > 0 and h2.get("netto_snitt", -9) > 0
    k4 = u.mean() > 0
    k5 = (hh["netto_snitt"] > k_spy.get("netto_snitt", 9)
          and all(hh["netto_snitt"] > k_aksje[s].get("netto_snitt", 9) for s in KONTROLL_AKSJER))

    print("\n" + "=" * 96)
    print("MOT KRITERIENE")
    print("=" * 96)
    for navn, v, hva in (("K1 t over 2 etter kontroll C", k1, f"t {oc['t']:+.2f}"),
                         ("K2 alle fire tersklene", k2, ""),
                         ("K3 begge halvdeler", k3, f"{h1.get('netto_snitt')} og {h2.get('netto_snitt')}"),
                         ("K4 uten tre beste", k4, f"{u.mean():+.3f} %"),
                         ("K5 kontrollene", k5, "")):
        print(f"   {navn:30} {'ja ' if v else 'NEI'}  {hva}")
    bestaatt = all((k1, k2, k3, k4, k5))
    print(f"\n   {'REGELEN BESTAAR OG KAN REGISTRERES' if bestaatt else 'BESTOD IKKE'}")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "signal": ALU, "instrument": HYDRO, "vindu": f"{UT_T}:00 til {INN_T}:00 norsk tid",
          "kost_pst": KOST, "terskler": res, "registrer_paa": REGISTRER_PAA,
          "netter": int(len(L_alu)), "oms_eur": round(oms),
          "grunntall": {"b_gap": round(g["b"], 3), "t_gap": round(g["t"], 2),
                        "b_okt": round(o["b"], 3), "t_okt": round(o["t"], 2),
                        "b_okt_etter_dagtid": round(oc["b"], 3), "t_etter_dagtid": round(oc["t"], 2)},
          "halvdeler": {"foerste": {k: v for k, v in h1.items() if not k.startswith("_")},
                        "andre": {k: v for k, v in h2.items() if not k.startswith("_")}},
          "uten_tre_beste": {"handler": int(len(u)), "netto_snitt": round(float(u.mean()), 3)},
          "kontroller": {"spy_mot_hydro": {k: v for k, v in k_spy.items() if not k.startswith("_")},
                         "aluminium_mot_andre": k_aksje},
          "dom": {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4": bool(k4),
                  "K5": bool(k5), "bestaatt": bool(bestaatt)},
          "svakhet": ("ALI=F er CME-kontrakten. LME er den egentlige referansen for "
                      "aluminium og finnes ikke gratis.")}
    sti = os.path.join(ROT, "sonder", "hydro_alu.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
