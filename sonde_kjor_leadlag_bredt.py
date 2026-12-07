# ---------------------------------------------------------------------------
# sonde_kjor_leadlag_bredt: bred leting etter nattsignaler for Orkla, Elkem
# og Norske Skog, og Frodes rotasjonshypotese
#
# Frodes bestilling 07.12.2026: "Soek etter liknende kortsiktige signaler for
# Orkla, Elkem og Norske Skog. Let bredt etter mulige signaler for en lead
# lag strategi." Underveis la han til hypotesen: "dette er aksjer som kan
# vaere inverse med Nasdaq og generell risk-on. Faar flows naar det ikke er
# andre fristende investeringer." Begge besvares her.
#
# DETTE ER EN SCREENING, IKKE EN REGISTRERINGSSONDE. Rundt 70 celler maales.
# Med t over 2 som krav ville man ventet tre tilfeldige treff. Derfor er
# kravet hevet til 3,5, og en celle teller bare som kandidat hvis paret var
# SPESIFISERT PAA FORHAAND i tabellene under. Resten av tabellen er
# kontrollen: treffer et cellulosesignal Orkla like hardt som Norske Skog,
# er det ikke cellulose.
#
# HVA SOM ALT ER GJORT, og ikke gjentas blindt:
#   sonde_kjor_leadlag_norden.py  tverrsnittet: tykke papirer priser natten
#       inn i AAPNINGEN, tynne driver gjennom oekten. Omsetningen her er
#       Orkla 13,3, Elkem 2,2 og Norske Skog 0,7 millioner euro per dag, saa
#       funnet forutsier at Norske Skog har mest aa hente i oekten og Orkla
#       minst. Det er en prediksjon denne sonden kan motsi.
#   sonde_kjor_leadlag_raavare.py  aluminium mot Elkem: b_okt 0,175 med
#       t 1,82, altsaa under 2. Hydro er 0,409 med t 6,13.
#   sonde_kjor_elkem_silisium.py  GFEX-silisium t 2,13 og ZCE-ferrosilisium
#       t 2,04 mot Elkems oekt, begge under kravet 2,3 den sonden satte.
#       Konklusjonen der var at bare Elkem har en god raavarekandidat.
# Denne sonden utvider i tre retninger: flere kinesiske kontrakter, det
# amerikanske sektoruniverset (som ingen har proevd for disse tre), og
# rotasjonen.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst):
#   Kinesiske futures: dagsbarens aapning til lukk, 09:00 til 15:00 Beijing,
#     altsaa 02:00 til 08:00 norsk VINTERTID og 03:00 til 09:00 om sommeren.
#     Om sommeren slutter signalet i samme sekund som Oslo-auksjonen; andelen
#     sommerdager rapporteres, og vinterhalvaaret maales for seg.
#     Aapning til lukk, ikke lukk til lukk, fordi Sinas kontinuerlige serie
#     hopper ved rullering og fordi lukk til lukk overlapper Oslos oekt.
#   Amerikansk oekt: aapning til lukk paa SISTE amerikanske boersdag FOER
#     Oslo-dagen. Ferdig 22:00 norsk tid, altsaa 11 timer foer aapning.
#   Kveldsvinduet i Yahoo-futures: siste timeskurs 17:00 paa forrige
#     boersdag til siste timeskurs FOER 09:00. Barene merkes med tidspunktet
#     sluttkursen er kjent (tidsstempel + 1 time). Sluttimen rapporteres per
#     kontrakt, fordi kakao, sukker og kaffe nesten ikke handles om natten
#     (maalt 07.12.2026: 1149, 574 og 1153 timesbarer i de 14 nattetimene paa
#     730 dager, mot 4574 for aluminium). For dem er vinduet i praksis
#     17:00 til ICE-lukk, og det skal staa i tabellen.
#   Maalet er alltid Oslo-oekten, lukk delt paa aapning samme dag, og gapet,
#     aapning delt paa forrige lukk. Ingen paagaaende oekt er med.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  KANDIDAT: et paa forhaand spesifisert par maa ha t_okt minst 3,5 med
#       forventet fortegn. 3,5 og ikke 2,0 fordi rundt 70 celler maales.
#   K2  KONTROLLEN: samme signal mot de to andre maalaksjene og mot Hydro og
#       Borregaard maa ha lavere absolutt t_okt enn kandidaten. Ellers er det
#       generell risikoappetitt.
#   K3  HANDELBART: paa terskelen 1,0 standardavvik av signalet: minst 25
#       handler og positiv netto etter 0,073 prosent kostnad.
#   K4  STABILT: positiv netto i BEGGE halvdeler av perioden.
#   K5  ROTASJONSHYPOTESEN, Frodes paastand, med fortegn satt foer kjoering:
#       a) Orklas oekt MINUS OSEBX-oekten mot forrige Nasdaq-oekt maa ha
#          NEGATIV b med t under -2. Raa oekt holder ikke: alt paa Oslo har
#          positiv beta til verden, saa bare det relative maaler rotasjon.
#       b) Elkem og Norske Skog maa ha HOEYERE b enn Orkla. Er alle tre like
#          negative, er det ikke defensiv rotasjon men noe som gjelder hele
#          boersen.
#       c) Den langsomme utgaven: 20 dagers IKKE-OVERLAPPENDE blokker, samme
#          fortegn. Flows er et ukesfenomen, ikke et nattfenomen, saa dette
#          er den egentlige proeven paa hypotesen. Den er SAMTIDIG og ikke
#          ledende, og kan derfor ikke handles paa aapningen.
#       d) Gull og statsobligasjoner maales samme vei. Oppfoerer Orkla seg
#          som dem, er mekanismen den samme: ingen andre fristende steder.
#   K6  Bestaar noe K1 til K4, er det en KANDIDAT Frode kan velge aa maale
#       som en ny regel med egen startdato og krav om 30 handler. Sonden
#       registrerer ingenting. De tre reglene paa bordet staar uroert.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import re
import sys
import time
from math import comb

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
KOST = 0.073
T_KRAV = 3.5
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SINA_H = {"User-Agent": UA["User-Agent"], "Referer": "https://finance.sina.com.cn"}

MAAL = {"ORK.OL": "Orkla", "ELK.OL": "Elkem", "NSKOG.OL": "Norske Skog"}
KONTROLL = {"NHY.OL": "Norsk Hydro", "BRG.OL": "Borregaard"}
ALLE = {**MAAL, **KONTROLL}

# Forventningen per signal, satt foer kjoering: hvilke av maalaksjene paret
# er spesifisert for. Tom liste betyr at signalet bare er med som kontroll.
SINA_SIG = {
    "SP": ("cellulose (SHFE)", ["NSKOG.OL"]),
    "P": ("palmeolje (DCE)", ["ORK.OL"]),
    "SR": ("sukker (ZCE)", ["ORK.OL"]),
    "OI": ("rapsolje (ZCE)", ["ORK.OL"]),
    "SI": ("industrisilisium (GFEX)", ["ELK.OL"]),
    "SF": ("ferrosilisium (ZCE)", ["ELK.OL"]),
    "SM": ("silikomangan (ZCE)", ["ELK.OL"]),
    "PS": ("polysilisium (GFEX)", ["ELK.OL"]),
    "RB": ("armeringsstaal (SHFE)", ["ELK.OL"]),
    "IF": ("CSI 300 (CFFEX)", []),
}
US_SIG = {
    "SUZ": ("Suzano, cellulose", ["NSKOG.OL"]),
    "IP": ("International Paper", ["NSKOG.OL"]),
    "PKG": ("Packaging Corp", ["NSKOG.OL"]),
    "SW": ("Smurfit Westrock", ["NSKOG.OL"]),
    "XLP": ("staples-ETF", ["ORK.OL"]),
    "MDLZ": ("Mondelez", ["ORK.OL"]),
    "GIS": ("General Mills", ["ORK.OL"]),
    "HSY": ("Hershey", ["ORK.OL"]),
    "DQ": ("Daqo, polysilisium", ["ELK.OL"]),
    "FSLR": ("First Solar", ["ELK.OL"]),
    "SPY": ("S&P 500", []),
    "QQQ": ("Nasdaq 100", []),
    "GLD": ("gull", []),
    "IEF": ("statsobligasjoner", []),
}
KVELD_SIG = {
    "ALI=F": ("aluminium (CME)", ["ELK.OL"]),
    "CC=F": ("kakao (ICE)", ["ORK.OL"]),
    "SB=F": ("sukker (ICE)", ["ORK.OL"]),
    "KC=F": ("kaffe (ICE)", ["ORK.OL"]),
    "ZW=F": ("hvete (CBOT)", ["ORK.OL"]),
    "LBR=F": ("tommer (CME)", ["NSKOG.OL"]),
}


def hent(url, headers, forsok=3):
    for i in range(forsok):
        try:
            return requests.get(url, headers=headers, timeout=60)
        except Exception:
            if i == forsok - 1:
                raise
            time.sleep(2 * (i + 1))


def sina(sym):
    """Dagsbarer for hovedkontrakten: aapning til lukk i dagoekten, prosent."""
    u = (f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}0="
         f"/InnerFuturesNewService.getDailyKLine?symbol={sym}0")
    t = hent(u, SINA_H).text
    d = json.loads(re.search(r"\((\[.*\])\)", t, re.S).group(1))
    df = pd.DataFrame(d)
    df.index = pd.to_datetime(df.d)
    o, c = df.o.astype(float), df.c.astype(float)
    s = 100 * (c / o - 1)
    return s[(o > 0) & (c > 0)]


def yahoo(sym):
    """Dagsbarer. Datoen leses i boersens egen sone slik Yahoo gir den, og
    dagens paagaaende oekt kuttes bort."""
    r = hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
             f"?period1=0&period2={int(time.time())}&interval=1d", UA).json()
    r = r["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return d[(d.open > 0) & (d.close > 0)]


def timer(sym):
    """Timesbarer i norsk tid, merket med tidspunktet sluttkursen er KJENT
    (tidsstempel + 1 time). Yahoo merker baren med starten."""
    r = hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
             f"?range=730d&interval=60m", UA).json()["chart"]["result"][0]
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True) + pd.Timedelta(hours=1)
    s = pd.Series(r["indicators"]["quote"][0]["close"], index=ts.tz_convert(OSLO))
    return s.dropna().sort_index()


def okt(d):
    return 100 * (d.close / d.open - 1)


def gap(d):
    return 100 * (d.open / d.close.shift(1) - 1)


def forrige_us(s, datoer):
    """Siste amerikanske verdi FOER hver Oslo-dato. Ingen fasit: den
    amerikanske oekten er ferdig 22:00 norsk tid kvelden foer."""
    s = s.sort_index()
    i = s.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    return pd.Series([s.iloc[j] if j >= 0 else np.nan for j in i],
                     index=pd.DatetimeIndex(datoer))


def kveld(s, datoer):
    """17:00 paa forrige boersdag til siste kurs FOER 09:00. Returnerer
    bevegelsen i prosent og hvilken time sluttkursen faktisk er fra."""
    ut, sluttime = {}, {}
    for forr, d in zip(datoer[:-1], datoer[1:]):
        start = pd.Timestamp(dt.datetime.combine(forr.date(), dt.time(17), OSLO))
        slutt = pd.Timestamp(dt.datetime.combine(d.date(), dt.time(9), OSLO))
        a = s[(s.index <= start) & (s.index >= start - pd.Timedelta(hours=4))]
        b = s[(s.index > start) & (s.index <= slutt)]
        if not len(a) or not len(b):
            continue
        ut[d] = 100 * (b.iloc[-1] / a.iloc[-1] - 1)
        sluttime[d] = b.index[-1].hour
    return pd.Series(ut, dtype=float), pd.Series(sluttime, dtype=float)


def ols(y, X):
    X1 = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    s2 = e @ e / (len(y) - X1.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    return b[1:], (b / se)[1:]


def fortegnstest(treff, n):
    if n == 0:
        return 1.0
    return sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def handel(sig, oekt_, grense):
    """Regelen: signal over grensen, handle oekten i samme retning."""
    m = sig.abs() >= grense
    if not m.any():
        return {"handler": 0}
    br = np.sign(sig[m]) * oekt_[m] - KOST
    tr = int((br > 0).sum())
    return {"grense": round(float(grense), 3), "handler": int(m.sum()),
            "treffrate": round(100 * tr / int(m.sum()), 1),
            "netto_snitt": round(float(br.mean()), 3),
            "netto_median": round(float(br.median()), 3),
            "p": round(float(fortegnstest(tr, int(m.sum()))), 4)}


def celle(sig, oekt_, gap_):
    """En celle i tabellen: signalet mot gapet og mot oekten."""
    df = pd.concat({"s": sig, "o": oekt_, "g": gap_}, axis=1).dropna()
    if len(df) < 120:
        return None
    bo, to = ols(df.o.values, df[["s"]].values)
    bg, tg = ols(df.g.values, df[["s"]].values)
    bt, tt = ols((df.o + df.g).values, df[["s"]].values)
    andel = (float(bo[0]) / float(bo[0] + bg[0])) if (bo[0] + bg[0]) != 0 else None
    return {"n": len(df), "fra": f"{df.index.min():%Y-%m-%d}",
            "sd_pst": round(float(df.s.std()), 3),
            "b_okt": round(float(bo[0]), 3), "t_okt": round(float(to[0]), 2),
            "b_gap": round(float(bg[0]), 3), "t_gap": round(float(tg[0]), 2),
            "b_tot": round(float(bt[0]), 3), "t_tot": round(float(tt[0]), 2),
            "andel_okt": round(andel, 3) if andel is not None else None,
            "_sig": df.s, "_okt": df.o}


def vis_rad(navn, c):
    if c is None:
        print(f"   {navn:44} for lite felles historikk")
        return
    print(f"   {navn:44} {c['n']:5} dg  oekt b {c['b_okt']:+.3f} t {c['t_okt']:+5.2f}   "
          f"gap b {c['b_gap']:+.3f} t {c['t_gap']:+5.2f}   tot t {c['t_tot']:+5.2f}")


if __name__ == "__main__":
    print("=" * 108)
    print("BRED LETING ETTER NATTSIGNALER FOR ORKLA, ELKEM OG NORSKE SKOG")
    print("=" * 108)
    aksjer = {k: yahoo(k) for k in ALLE}
    oekter = {k: okt(v) for k, v in aksjer.items()}
    gaper = {k: gap(v) for k, v in aksjer.items()}
    for k, v in aksjer.items():
        print(f"   {ALLE[k]:16} {k:9} {len(v):5} dager, {v.index.min():%Y-%m-%d} "
              f"til {v.index.max():%Y-%m-%d}")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "kost_pst": KOST, "t_krav": T_KRAV, "a": {}, "b": {}, "c": {}, "d": {}}
    celler = 0

    print("\n" + "=" * 108)
    print("BLOKK A  KINESISKE FUTURES, DAGOEKTEN (02:00 til 08:00 norsk vintertid)")
    print("=" * 108)
    sina_s = {}
    for sym, (navn, par) in SINA_SIG.items():
        try:
            sina_s[sym] = sina(sym)
        except Exception as e:
            print(f"   {sym:4} {navn:30} FEILET: {type(e).__name__}")
            continue
        print(f"\n   {sym}  {navn}   spesifisert for: "
              f"{', '.join(MAAL[p] for p in par) or 'ingen, bare kontroll'}")
        for a in ALLE:
            c = celle(sina_s[sym], oekter[a], gaper[a])
            celler += c is not None
            vis_rad(("* " if a in par else "  ") + ALLE[a], c)
            if c:
                res["a"][f"{sym}|{a}"] = {k: v for k, v in c.items()
                                          if not k.startswith("_")}
                res["a"][f"{sym}|{a}"]["spesifisert"] = a in par
        time.sleep(0.4)

    print("\n" + "=" * 108)
    print("BLOKK B  AMERIKANSK OEKT DAGEN FOER (ferdig 22:00 norsk tid)")
    print("=" * 108)
    us_s = {}
    for sym, (navn, par) in US_SIG.items():
        try:
            us_s[sym] = okt(yahoo(sym))
        except Exception as e:
            print(f"   {sym:6} {navn:30} FEILET: {type(e).__name__}")
            continue
        print(f"\n   {sym}  {navn}   spesifisert for: "
              f"{', '.join(MAAL[p] for p in par) or 'ingen, bare kontroll'}")
        for a in ALLE:
            s = forrige_us(us_s[sym], aksjer[a].index)
            c = celle(s, oekter[a], gaper[a])
            celler += c is not None
            vis_rad(("* " if a in par else "  ") + ALLE[a], c)
            if c:
                res["b"][f"{sym}|{a}"] = {k: v for k, v in c.items()
                                          if not k.startswith("_")}
                res["b"][f"{sym}|{a}"]["spesifisert"] = a in par
        time.sleep(0.5)

    print("\n" + "=" * 108)
    print("BLOKK C  KVELDSVINDUET I YAHOO-FUTURES (17:00 til siste kurs foer 09:00)")
    print("=" * 108)
    for sym, (navn, par) in KVELD_SIG.items():
        try:
            t = timer(sym)
        except Exception as e:
            print(f"   {sym:6} {navn:30} FEILET: {type(e).__name__}")
            continue
        print(f"\n   {sym}  {navn}   spesifisert for: "
              f"{', '.join(MAAL[p] for p in par) or 'ingen, bare kontroll'}")
        for a in ALLE:
            s, st = kveld(t, aksjer[a].index)
            if len(st):
                print(f"      sluttkursen er fra time {int(st.median())}:00 i "
                      f"median, {len(s)} dager med maaling")
            c = celle(s, oekter[a], gaper[a])
            celler += c is not None
            vis_rad(("* " if a in par else "  ") + ALLE[a], c)
            if c:
                res["c"][f"{sym}|{a}"] = {k: v for k, v in c.items()
                                          if not k.startswith("_")}
                res["c"][f"{sym}|{a}"]["spesifisert"] = a in par
                res["c"][f"{sym}|{a}"]["slutt_time"] = int(st.median())
        time.sleep(0.6)

    print("\n" + "=" * 108)
    print("BLOKK D  ROTASJONSHYPOTESEN (Frodes hypotese 07.12.2026)")
    print("   'inverse med Nasdaq og generell risk-on, faar flows naar det ikke")
    print("    er andre fristende investeringer'")
    print("=" * 108)
    osebx = yahoo("OSEBX.OL")
    osebx_okt = okt(osebx)
    print(f"   OSEBX: {len(osebx)} dager fra {osebx.index.min():%Y-%m-%d}")
    for lead in ("QQQ", "SPY", "GLD", "IEF"):
        if lead not in us_s:
            continue
        print(f"\n   LEDENDE: {lead}, forrige amerikanske oekt")
        for a in ALLE:
            s = forrige_us(us_s[lead], aksjer[a].index)
            df = pd.concat({"s": s, "o": oekter[a], "m": osebx_okt}, axis=1).dropna()
            if len(df) < 200:
                print(f"      {ALLE[a]:16} for lite felles historikk")
                continue
            rel = df.o - df.m
            br, tr = ols(rel.values, df[["s"]].values)
            bra, tra = ols(df.o.values, df[["s"]].values)
            ned = df[df.s < -0.5]
            opp = df[df.s > 0.5]
            bn, tn = ols((ned.o - ned.m).values, ned[["s"]].values)
            bp, tp = ols((opp.o - opp.m).values, opp[["s"]].values)
            print(f"      {ALLE[a]:16} {len(df):5} dg  raa b {bra[0]:+.3f} t {tra[0]:+5.2f}   "
                  f"relativ b {br[0]:+.3f} t {tr[0]:+5.2f}   "
                  f"ned-netter b {bn[0]:+.3f} t {tn[0]:+5.2f}   "
                  f"opp-netter b {bp[0]:+.3f} t {tp[0]:+5.2f}")
            res["d"][f"{lead}|{a}"] = {
                "n": len(df), "b_raa": round(float(bra[0]), 3),
                "t_raa": round(float(tra[0]), 2),
                "b_rel": round(float(br[0]), 3), "t_rel": round(float(tr[0]), 2),
                "b_ned": round(float(bn[0]), 3), "t_ned": round(float(tn[0]), 2),
                "n_ned": len(ned),
                "b_opp": round(float(bp[0]), 3), "t_opp": round(float(tp[0]), 2),
                "n_opp": len(opp)}

    print("\n   DEN LANGSOMME UTGAVEN: 20 dagers IKKE-OVERLAPPENDE blokker,")
    print("   aksjen minus OSEBX mot Nasdaq i SAMME blokk. Samtidig, ikke ledende.")
    qqq = yahoo("QQQ")
    for a in ALLE:
        df = pd.concat({"a": aksjer[a].close, "m": osebx.close, "q": qqq.close},
                       axis=1).dropna()
        if len(df) < 400:
            print(f"      {ALLE[a]:16} for lite felles historikk")
            continue
        bl = df.iloc[::20]
        r_a = 100 * (bl.a.pct_change())
        r_m = 100 * (bl.m.pct_change())
        r_q = 100 * (bl.q.pct_change())
        d2 = pd.concat({"r": r_a - r_m, "q": r_q}, axis=1).dropna()
        b, t = ols(d2.r.values, d2[["q"]].values)
        print(f"      {ALLE[a]:16} {len(d2):4} blokker  relativ b {b[0]:+.3f} "
              f"t {t[0]:+5.2f}   korr {d2.r.corr(d2.q):+.3f}")
        res["d"][f"20d|{a}"] = {"blokker": len(d2), "b": round(float(b[0]), 3),
                                "t": round(float(t[0]), 2),
                                "korr": round(float(d2.r.corr(d2.q)), 3)}

    print("\n" + "=" * 108)
    print(f"MOT KRITERIENE   ({celler} celler maalt, kravet er t 3,5)")
    print("=" * 108)
    kand = []
    for blokk in ("a", "b", "c"):
        for nokkel, v in res[blokk].items():
            if v.get("spesifisert") and abs(v["t_okt"]) >= T_KRAV:
                kand.append((blokk, nokkel, v))
    if not kand:
        best = max(((b, k, v) for b in "abc" for k, v in res[b].items()
                    if v.get("spesifisert")), key=lambda x: abs(x[2]["t_okt"]))
        print(f"   K1: NEI. Ingen spesifisert celle naar t 3,5.")
        print(f"       Sterkeste: {best[1]} med t_okt {best[2]['t_okt']:+.2f} "
              f"({best[2]['n']} dager)")
    else:
        for blokk, nokkel, v in sorted(kand, key=lambda x: -abs(x[2]["t_okt"])):
            print(f"   K1: JA for {nokkel}, t_okt {v['t_okt']:+.2f}")
    res["kandidater"] = [f"{b}:{k}" for b, k, v in kand]
    res["celler"] = celler

    ut = os.path.join(ROT, "sonder", "leadlag_bredt.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
