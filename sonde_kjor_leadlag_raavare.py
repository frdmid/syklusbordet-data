# ---------------------------------------------------------------------------
# sonde_kjor_leadlag_raavare: raavarefutures om natten mot Oslo neste dag
#
# Frodes spoersmaal 01.12.2026, etter at lead-lag-funnet kom: Brent og gass
# handles mens Oslo er stengt. Forteller nattbevegelsen noe om Equinor, Aker
# BP, Vaar Energi neste dag? Aluminium mot Norsk Hydro og Elkem?
#
# DETTE ER EN FORHAANDSSAGT PREDIKSJON, IKKE EN AAPEN LETING. Tverrsnittet
# fra `sonde_kjor_leadlag_norden.py` sier at tykke papirer priser nyheten inn
# i AAPNINGEN og deretter reverserer litt, mens tynne driver videre gjennom
# dagen. Equinor og Aker BP er blant de mest likvide papirene paa Oslo Boers.
# Hypotesen sier altsaa at NETTOPP Frodes to foerste eksempler IKKE skal
# virke, og at det eventuelt er OKEA og BW Energy som gjoer det. Blir det
# motsatt, er funnet fra i sted feil.
#
# DET SOM GJOER DETTE TIL EN BEDRE TEST ENN DEN NORDISKE: her er raavaren den
# samme for alle papirene i gruppen. Oljegruppen spenner fra 74 millioner euro
# i dagsomsetning (Equinor) til 0,3 (BW Energy), altsaa 250 ganger, med SAMME
# eksponering. Da er det likviditeten som varierer og ikke hva selskapet
# driver med.
#
# VINDUET: futuresprisen 17:00 norsk tid mot 09:00 neste boersdag. Oslo
# stenger 16:25 og aapner 09:00, saa begge punktene ligger trygt utenfor
# oekten. Mandagens vindu spenner hele helgen, slik det skal.
#
# EN RAAVARE MAATTE UTELATES, og det er verdt aa si: TTF, europeisk gass, har
# FEM nattetimer i hele materialet. Den handles ikke mens Oslo er stengt og
# kan derfor ikke vaere ledende. Henry Hub er med for Yara, men amerikansk
# gass er en daarlig stedfortreder for europeisk, og tallet skal leses
# deretter. Aluminium er CME-kontrakten; LME er den egentlige referansen og
# finnes ikke gratis.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  REPLIKASJON: innenfor oljegruppen maa andelen av responsen som kommer
#       i oekten FALLE med omsetningen, samme fortegn som i den nordiske
#       sonden.
#   K2  PREDIKSJONEN: Equinor og Aker BP maa ha andel under 0,10, altsaa at
#       gapet tar nesten alt. Viser de vesentlig drift gjennom dagen, er
#       funnet fra den nordiske sonden motsagt, og det skal staa i svaret.
#   K3  HANDELBART: en regel "nattbevegelse over X prosent, handle oekten i
#       samme retning" maa gi minst 25 signaler og positiv netto etter 0,073
#       prosent kostnad, for minst ett papir. X proeves paa 1, 2 og 3.
#   K4  Et handelbart funn maa holde i BEGGE halvdeler av perioden.
#
# HVA SOM SKJER MED RESULTATET: ingenting registreres. De tre reglene paa
# bordet staar uroert. Dette er grunnlagsarbeid.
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
UT_T, INN_T = 17, 9          # norsk tid: etter Oslo-lukk, og ved Oslo-aapning
KOST = 0.073                 # Nordnet Gold i Norden, 39 kroner hver vei
PAR = {
    "Brent (BZ=F)": ("BZ=F", ["EQNR.OL", "AKRBP.OL", "VAR.OL", "SUBC.OL",
                              "AKSO.OL", "DNO.OL", "OKEA.OL", "BWE.OL"]),
    "Aluminium (ALI=F)": ("ALI=F", ["NHY.OL", "ELK.OL"]),
    "Henry Hub gass (NG=F)": ("NG=F", ["YAR.OL"]),
}
VALUTA_NOK = 10.69


def hent(sym, steg="1d", omr="730d"):
    for i in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?range={omr}&interval={steg}", headers=UA, timeout=45).json()
            return r["chart"]["result"][0]
        except Exception:
            if i == 2:
                return None
            time.sleep(3 * (i + 1))


def futures_timer(sym):
    """Futuresprisen per time, i norsk tid."""
    d = hent(sym, "60m", "730d")
    if not d:
        return None
    q = d["indicators"]["quote"][0]
    rader = {}
    for i, ts in enumerate(d["timestamp"]):
        c = q["close"][i]
        if c is None:
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(OSLO)
        rader[t.replace(minute=0, second=0, microsecond=0)] = float(c)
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


def natt(fut, dager):
    """Bevegelsen fra 17:00 forrige boersdag til 09:00 paa dagen. Mandag
    spenner hele helgen, som den skal: Oslo var stengt hele tiden."""
    ut = {}
    for i in range(1, len(dager)):
        d0, forrige = dager[i], dager[i - 1]
        a = pd.Timestamp(dt.datetime(forrige.year, forrige.month, forrige.day,
                                     UT_T, tzinfo=OSLO))
        b = pd.Timestamp(dt.datetime(d0.year, d0.month, d0.day, INN_T, tzinfo=OSLO))
        f = fut[(fut.index >= a - pd.Timedelta(hours=3)) & (fut.index <= a)]
        g = fut[(fut.index >= b - pd.Timedelta(hours=3)) & (fut.index <= b)]
        if len(f) and len(g):
            ut[pd.Timestamp(d0)] = 100 * (g.iloc[-1] / f.iloc[-1] - 1)
    return pd.Series(ut)


def ols(y, x, minst=100):
    d = pd.concat({"y": y, "x": x}, axis=1).dropna()
    n = len(d)
    if n < minst or d.x.std() == 0:
        return None
    b, a = np.polyfit(d.x, d.y, 1)
    rest = d.y - (a + b * d.x)
    se = math.sqrt((rest ** 2).sum() / (n - 2)) / math.sqrt(((d.x - d.x.mean()) ** 2).sum())
    return {"b": float(b), "t": float(b / se) if se else 0.0, "n": int(n)}


def handel(L, okt, grense):
    d = pd.concat({"n": L, "o": okt}, axis=1).dropna()
    s = d[d.n.abs() >= grense]
    if len(s) < 5:
        return {"signaler": int(len(s))}
    br = np.sign(s.n) * s.o
    netto = br - KOST
    return {"signaler": int(len(s)), "treffrate": round(float(100 * (br > 0).mean()), 1),
            "netto_snitt": round(float(netto.mean()), 3),
            "netto_sum": round(float(netto.sum()), 1)}


if __name__ == "__main__":
    print("=" * 100)
    print("RAAVAREFUTURES OM NATTEN MOT OSLO NESTE DAG")
    print("=" * 100)
    alt, rader = {}, []
    for gruppe, (fsym, aksjer) in PAR.items():
        fut = futures_timer(fsym)
        if fut is None:
            print(f"   {gruppe}: fikk ikke data")
            continue
        print(f"\n{gruppe}, {len(fut)} timesbarer")
        print(f"   {'papir':10} {'oms EUR/dag':>14} {'b_gap':>8} {'b_okt':>8} {'t_okt':>7} "
              f"{'andel':>7} | signaler og netto ved grense 1 / 2 / 3 %")
        for sym in aksjer:
            df = aksje(sym)
            if df is None:
                print(f"   {sym:10} ingen data")
                continue
            L = natt(fut, list(df.index.date))
            gap = 100 * (df.open / df.close.shift(1) - 1)
            okt = 100 * (df.close / df.open - 1)
            g, o = ols(gap, L), ols(okt, L)
            if not g or not o:
                print(f"   {sym:10} for faa felles dager")
                continue
            tot = g["b"] + o["b"]
            andel = o["b"] / tot if tot > 0.02 else None
            oms = float((df.volume * df.close).median()) / VALUTA_NOK
            h = {str(x): handel(L, okt, x) for x in (1, 2, 3)}
            rad = {"gruppe": gruppe, "sym": sym, "oms_eur": oms,
                   "b_gap": round(g["b"], 3), "t_gap": round(g["t"], 2),
                   "b_okt": round(o["b"], 3), "t_okt": round(o["t"], 2),
                   "b_tot": round(tot, 3),
                   "andel_okt": None if andel is None else round(andel, 3),
                   "dager": o["n"], "handel": h}
            rader.append(rad)
            hs = " ".join(f"{h[x].get('signaler', 0):3}/{h[x].get('netto_snitt', 0):+.3f}"
                          for x in ("1", "2", "3"))
            print(f"   {sym:10} {oms:14,.0f} {g['b']:+8.3f} {o['b']:+8.3f} {o['t']:+7.2f} "
                  f"{'   nan' if andel is None else f'{andel:+7.3f}'} | {hs}")

    olje = [r for r in rader if r["gruppe"].startswith("Brent") and r["andel_okt"] is not None]
    print("\n" + "=" * 100)
    print("MOT KRITERIENE")
    print("=" * 100)
    if len(olje) >= 5:
        x = pd.Series([math.log10(r["oms_eur"]) for r in olje])
        y = pd.Series([r["andel_okt"] for r in olje])
        res = ols(y, x, minst=5)
        from math import erfc
        p = erfc(abs(res["t"]) / math.sqrt(2)) if res else 1.0
        print(f"   K1 replikasjon i oljegruppen: helning {res['b']:+.3f} per tierpotens, "
              f"t {res['t']:+.2f}, p {p:.3f}  ->  {'ja' if res['b'] < 0 else 'NEI'}")
    else:
        res, p = None, 1.0
        print("   K1 for faa papirer med maalbar respons")
    for sym in ("EQNR.OL", "AKRBP.OL"):
        r = next((x for x in rader if x["sym"] == sym), None)
        if r:
            a = r["andel_okt"]
            print(f"   K2 {sym}: andel {a}  ->  "
                  f"{'ja, gapet tar nesten alt' if a is not None and a < 0.10 else 'NEI'}")
    beste = None
    for r in rader:
        for g, h in r["handel"].items():
            if h.get("signaler", 0) >= 25 and h.get("netto_snitt", -9) > 0:
                if beste is None or h["netto_snitt"] > beste[2]["netto_snitt"]:
                    beste = (r["sym"], g, h)
    print(f"   K3 handelbart: {'INGEN' if not beste else f'{beste[0]} ved grense {beste[1]} %, '
          f'{beste[2][chr(34)+chr(34)] if False else beste[2]}'}")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "vindu": f"{UT_T}:00 til {INN_T}:00 norsk tid", "kost_pst": KOST,
          "papirer": rader,
          "k1": None if not res else {"helning": round(res["b"], 3),
                                      "t": round(res["t"], 2), "p": round(p, 4)},
          "merknad": ("TTF utelatt: fem nattetimer i hele materialet, altsaa ingen "
                      "handel mens Oslo er stengt. Henry Hub er en daarlig stedfortreder "
                      "for europeisk gass. Aluminium er CME, ikke LME.")}
    sti = os.path.join(ROT, "sonder", "leadlag_raavare.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
