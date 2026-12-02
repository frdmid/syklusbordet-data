# ---------------------------------------------------------------------------
# sonde_kjor_elkem_silisium: forutsier kinesisk silisium Elkems oekt?
#
# Frodes bestilling 02.12.2026, etter spoersmaalet om raavarer med futures som
# kan kobles til Elkem, Borregaard eller Norske Skog. Svaret var at bare Elkem
# har en god kandidat, og at de to andre egner seg som kontroller.
#
# SIGNALENE
#   SI  industrielt silisium, Guangzhou Futures Exchange, notert 22.12.2022
#   SF  ferrosilisium, Zhengzhou Commodity Exchange, notert 2014
# Begge har bare dagoekt, 09:00 til 15:00 Beijing, maalt 02.12.2026 i
# timesbarene fra Sina (ingen barer utenom 10:00, 11:15, 14:15, 15:00). Det
# er 02:00 til 08:00 norsk VINTERTID, altsaa helt mens Oslo er stengt og
# ferdig en time foer aapning. Om SOMMEREN er det 03:00 til 09:00, og da
# slutter oekten i samme sekund som Oslo-auksjonen. Det er samme brist som
# NOD-regelen har, og den rapporteres for seg.
#
# SIGNALET ER AAPNING TIL LUKK I DAGOEKTEN, ikke lukk til lukk. To grunner:
#   1. Lukk til lukk starter 08:00 dagen foer og overlapper Oslos oekt, saa
#      en del av informasjonen er alt priset inn i Elkem.
#   2. Sinas kontinuerlige serie (SI0, SF0) hopper naar hovedkontrakten
#      rulles. Innenfor en dag er det samme kontrakt, saa aapning til lukk
#      er fri for rullehopp. Lukk til lukk er det ikke.
#
# PERIODEN: hvert signal maales paa all felles historikk med Elkem. For SI
# er det fra 22.12.2022, for SF fra Elkems notering i 2018. SF faar altsaa
# flere markedsfaser. Merk proveniens: det foerste utkastet kuttet SF til
# samme periode som SI, og det ble endret til full historikk etter at SI-
# tallene var sett, men FOER noe SF-tall var sett.
#
# KONTROLLER, valgt foer kjoering:
#   BRG.OL    Borregaard, liten og syklisk, ingen silisiumkobling
#   NSKOG.OL  Norske Skog, liten og syklisk, ingen silisiumkobling
#   CSI 300   kinesiske aksjer i SAMME oekt. Silisium beveger seg med
#             kinesisk risikostemning; er det stemningen som virker, viser
#             CSI 300 det samme, og da er det ikke silisium.
#   SPY       amerikansk oekt dagen foer, global risikostemning
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  SIGNALET: i regresjonen Elkems oekt mot signalet maa b vaere
#       positiv med t minst 2,3. Ikke 2,0, fordi TO signaler testes.
#   K2  HANDELEN: paa terskelen 1,0 standardavvik av signalet: minst 25
#       handler, treffrate minst 55 prosent, netto snitt over null etter
#       0,073 prosent kostnad, ensidig binomialtest p under 0,10. Og netto
#       over null ogsaa paa 0,5 og 1,5 standardavvik, saa det ikke er et
#       heldig punkt. Tersklene er i standardavvik fordi SI og SF svinger
#       ulikt; da kan de sammenlignes uten at jeg velger tall for hver.
#   K3  STABILT: netto over null i BEGGE halvdeler av perioden, paa 1,0.
#   K4  KONTROLLENE:
#       a) samme signal mot Borregaard og mot Norske Skog: t under 2.
#       b) i regresjonen Elkems oekt mot signalet, CSI 300 og SPY samtidig
#          maa signalets b fortsatt ha t minst 2,0.
#   K5  IKKE BAARET AV FAA DAGER: uten de tre beste handlene paa 1,0 maa
#       netto snitt fortsatt vaere over null.
#
# BESLUTNINGSREGEL: sonden registrerer ingenting. Bestaar et signal alle fem,
# er det en kandidat Frode kan velge aa registrere, med egen grense og
# startdato. Bestaar ingen, er svaret nei, og det skal staa like tydelig.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import re
import time
from math import comb

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
KOST_PST = 0.073
TERSKLER_SD = [0.5, 1.0, 1.5]
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SINA = {"User-Agent": UA["User-Agent"], "Referer": "https://finance.sina.com.cn"}
SIGNALER = {"SI": "industrielt silisium (GFEX)", "SF": "ferrosilisium (ZCE)"}
MAAL = "ELK.OL"
KONTROLL_AKSJER = {"BRG.OL": "Borregaard", "NSKOG.OL": "Norske Skog"}


def sina(sym):
    """Dagsbarer for hovedkontrakten. Returnerer aapning til lukk i prosent."""
    u = (f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}0="
         f"/InnerFuturesNewService.getDailyKLine?symbol={sym}0")
    t = requests.get(u, headers=SINA, timeout=60).text
    d = json.loads(re.search(r"\((\[.*\])\)", t, re.S).group(1))
    df = pd.DataFrame(d)
    df.index = pd.to_datetime(df.d)
    o, c = df.o.astype(float), df.c.astype(float)
    return 100 * (c / o - 1)


def yahoo(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                     f"?period1=0&period2={int(time.time())}&interval=1d",
                     headers=UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    d = d[(d.open > 0) & (d.close > 0)]
    return d


def okt(d):
    return 100 * (d.close / d.open - 1)


def gap(d):
    return 100 * (d.open / d.close.shift(1) - 1)


def ols(y, X):
    """b og t for hver kolonne i X, med konstantledd."""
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


def handler(df, grense):
    s = df[df.s.abs() >= grense]
    if not len(s):
        return None, s
    br = np.sign(s.s) * s.o
    return br, s


def maal(df, grense):
    br, s = handler(df, grense)
    if br is None:
        return {"handler": 0}
    netto = br - KOST_PST
    tr = int((br > 0).sum())
    beste3 = netto.sort_values().iloc[:-3] if len(netto) > 3 else netto.iloc[:0]
    return {"grense_pst": round(float(grense), 3), "handler": int(len(s)),
            "lange": int((s.s > 0).sum()),
            "treffrate": round(100 * tr / len(s), 1),
            "netto_snitt": round(float(netto.mean()), 3),
            "netto_median": round(float(netto.median()), 3),
            "p": round(float(fortegnstest(tr, len(s))), 4),
            "uten_tre_beste": round(float(beste3.mean()), 3) if len(beste3) else None,
            "verste": round(float(netto.min()), 2), "beste": round(float(netto.max()), 2)}


def vis(navn, m):
    if not m.get("handler"):
        print(f"   {navn:36} ingen handler")
        return
    print(f"   {navn:36} {m['handler']:4} handler, treff {m['treffrate']:5.1f} %, "
          f"netto {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.2f} %, "
          f"p {m['p']:.4f}")


def sommertid(idx):
    return pd.Series([bool(pd.Timestamp(x).tz_localize(OSLO).dst()) for x in idx], index=idx)


if __name__ == "__main__":
    print("=" * 96)
    print("FORUTSIER KINESISK SILISIUM ELKEMS OEKT?")
    print("=" * 96)
    elk = yahoo(MAAL)
    elk_okt, elk_gap = okt(elk), gap(elk)
    kontroller = {k: okt(yahoo(k)) for k in KONTROLL_AKSJER}
    # Yahoo ga ingen rader for 000300.SS, saa CSI 300 hentes som indeksfuturen
    # IF fra Sina, CFFEX, oekt 09:30 til 15:00 Beijing. Samme vindu og kilde
    # som signalene, og aapning til lukk som dem.
    csi = sina("IF")
    # SPY: amerikansk oekt dagen foer, ferdig 22:00 norsk, brukt paa Oslo-dag t.
    spy_raa = okt(yahoo("SPY"))
    spy = pd.Series({d: spy_raa[spy_raa.index < d].iloc[-1]
                     for d in elk.index if (spy_raa.index < d).any()})

    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "kost_pst": KOST_PST, "signaler": {}}
    for sym, navn in SIGNALER.items():
        s = sina(sym)
        df = pd.concat({"s": s, "o": elk_okt, "g": elk_gap, "csi": csi, "spy": spy},
                       axis=1, sort=True).dropna(subset=["s", "o"])
        sd = float(df.s.std())
        print(f"\n{sym}  {navn}   {len(df)} felles dager fra {df.index.min():%d.%m.%Y}, "
              f"signalets standardavvik {sd:.2f} %")

        # K1
        b, t = ols(df.o.values, df[["s"]].values)
        kg = float(df.s.corr(df.g))
        print(f"   K1 Elkems oekt mot signalet: b {b[0]:+.3f}, t {t[0]:+.2f}, "
              f"korr {df.s.corr(df.o):+.3f}   (gapet: korr {kg:+.3f})")
        k1 = b[0] > 0 and t[0] >= 2.3

        # K2
        kurve = {}
        for x in TERSKLER_SD:
            m = maal(df, x * sd)
            kurve[str(x)] = m
            vis(f"terskel {x} sd ({x * sd:.2f} %)", m)
        m1 = kurve["1.0"]
        k2 = (m1.get("handler", 0) >= 25 and m1.get("treffrate", 0) >= 55
              and m1.get("netto_snitt", -9) > 0 and m1.get("p", 1) < 0.10
              and all(kurve[str(x)].get("netto_snitt", -9) > 0 for x in TERSKLER_SD))

        # K3
        midt = df.index[len(df) // 2]
        h1, h2 = maal(df[df.index < midt], sd), maal(df[df.index >= midt], sd)
        vis("foerste halvdel, 1,0 sd", h1)
        vis("andre halvdel, 1,0 sd", h2)
        k3 = h1.get("netto_snitt", -9) > 0 and h2.get("netto_snitt", -9) > 0

        # K4a
        print("   K4a samme signal mot kontrollaksjene:")
        k4a, kontr = True, {}
        for k, kn in KONTROLL_AKSJER.items():
            dk = pd.concat({"s": s, "o": kontroller[k]}, axis=1, sort=True).dropna()
            dk = dk[dk.index >= df.index.min()]
            bk, tk = ols(dk.o.values, dk[["s"]].values)
            mk = maal(dk, sd)
            kontr[k] = {"b": round(float(bk[0]), 3), "t": round(float(tk[0]), 2), "handel": mk}
            print(f"      {kn:14} b {bk[0]:+.3f}, t {tk[0]:+.2f}", end="")
            print(f"   handel 1,0 sd: netto {mk.get('netto_snitt', 0):+.3f} %, "
                  f"treff {mk.get('treffrate', 0):.1f} %")
            k4a = k4a and tk[0] < 2

        # K4b
        dj = df.dropna(subset=["csi", "spy"])
        bj, tj = ols(dj.o.values, dj[["s", "csi", "spy"]].values)
        print(f"   K4b samtidig regresjon ({len(dj)} dager): signal b {bj[0]:+.3f} t {tj[0]:+.2f}, "
              f"CSI 300 b {bj[1]:+.3f} t {tj[1]:+.2f}, SPY b {bj[2]:+.3f} t {tj[2]:+.2f}")
        k4b = tj[0] >= 2.0
        bc, tc = ols(dj.o.values, dj[["csi"]].values)
        print(f"       CSI 300 alene mot Elkem: b {bc[0]:+.3f}, t {tc[0]:+.2f}")

        # K5
        k5 = (m1.get("uten_tre_beste") or -9) > 0
        print(f"   K5 uten de tre beste handlene: netto {m1.get('uten_tre_beste')}")

        # sommer og vinter, bare til opplysning
        st = sommertid(df.index)
        mv, ms = maal(df[~st], sd), maal(df[st], sd)
        vis("vinter, signalet ferdig 08:00", mv)
        vis("sommer, signalet ferdig 09:00", ms)

        dom = {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3), "K4a": bool(k4a),
               "K4b": bool(k4b), "K5": bool(k5)}
        print("   DOM: " + "  ".join(f"{k} {'JA' if v else 'NEI'}" for k, v in dom.items()))
        res["signaler"][sym] = {
            "navn": navn, "dager": int(len(df)), "fra": f"{df.index.min():%Y-%m-%d}",
            "sd_pst": round(sd, 3), "K1_b": round(float(b[0]), 3), "K1_t": round(float(t[0]), 2),
            "korr_okt": round(float(df.s.corr(df.o)), 3), "korr_gap": round(kg, 3),
            "kurve": kurve, "halvdeler": [h1, h2], "kontroller": kontr,
            "samtidig": {"b": [round(float(x), 3) for x in bj],
                         "t": [round(float(x), 2) for x in tj], "dager": int(len(dj))},
            "csi_alene": {"b": round(float(bc[0]), 3), "t": round(float(tc[0]), 2)},
            "vinter": mv, "sommer": ms, "dom": dom, "bestaatt": all(dom.values())}

    print("\n" + "=" * 96)
    for sym, r in res["signaler"].items():
        print(f"   {sym}: {'BESTAATT ALLE' if r['bestaatt'] else 'IKKE BESTAATT'}")
    print("   Sonden registrerer ingenting.")
    sti = os.path.join(ROT, "sonder", "elkem_silisium.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
