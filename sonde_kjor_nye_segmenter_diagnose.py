# ---------------------------------------------------------------------------
# sonde_kjor_nye_segmenter_diagnose: hvorfor falt skurlast, masse og staal?
#
# DETTE ER EN DIAGNOSE, IKKE KRITERIER. Den er skrevet ETTER at
# `sonde_kjor_nye_segmenter.py` hadde gitt nei for alle fire segmenter, og
# den flytter ingenting i den sonden. Dommen der staar.
#
# Grunnen til diagnosen: papirene laa paa r rundt null mot produsentprisene,
# ogsaa West Fraser mot skurlast (r -0,009), som ville vaert oppsiktsvekkende.
# Mistanken var at BLS-produsentprisene er trege kontraktspriser som kommer
# etter markedet, slik at feilen ligger i serien og ikke i papirene. Det
# proeves her paa tre maater:
#   1. Papiret i maaned t mot produsentprisen i maaned t+1, t+2 og t+3.
#   2. Papirene mot en markedspris i samme maaned: CME-skurlast (LBR=F, fra
#      08.2022), SHFE bleket barvedcellulose (SP0 fra Sina, fra 11.2018,
#      regnet om fra yuan) og CME HRC-staal (HRC=F, fra 10.2008). Kortere
#      vindu enn 72 maaneder godtas bare her, fordi dette er en diagnose.
#   3. Foelger produsentprisens NIVAA futuresnivaaet over tid? Det avgjoer
#      om A kan regnes paa den lange produsentprisen mens papirene proeves
#      mot futures, altsaa om en blandet loesning holder.
#
# TIDSREGLENE: som i hovedsonden. Bare maanedsdata, inneverende maaned
# kuttet i norsk tid. Sina-kursene er maanedssnitt (nivaa) eller siste kurs
# (endringer), merket med kinesisk handelsdato, som er samme kalendermaaned.
# ---------------------------------------------------------------------------

import json
import os
import re
import sys

import numpy as np
import pandas as pd
import requests

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import sonde_kjor_nye_segmenter as m  # noqa: E402  samme hentere og samme korr()


def sina_mnd(kode, hvordan="last"):
    u = (f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{kode}0="
         f"/InnerFuturesNewService.getDailyKLine?symbol={kode}0")
    t = requests.get(u, headers={"User-Agent": m.YUA["User-Agent"],
                                 "Referer": "https://finance.sina.com.cn"}, timeout=60).text
    d = pd.DataFrame(json.loads(re.search(r"\((\[.*\])\)", t, re.S).group(1)))
    c = pd.Series(d.c.astype(float).values, index=pd.to_datetime(d.d))
    g = c.groupby(c.index.strftime("%Y-%m"))
    c = g.last() if hvordan == "last" else g.mean()
    c.index = pd.PeriodIndex(c.index, freq="M")
    c = c[c.index < m.NAA]
    return (c * m.yahoo_mnd("CNYUSD=X").reindex(c.index)).dropna()


def linje(x, y, w):
    k = m.korr(x, y, w)
    return f"r {k.get('r', np.nan):+.2f} rm {k.get('rm', np.nan):+.2f}", k


if __name__ == "__main__":
    cpi = m.fred("CPIAUCSL")
    w = np.log(m.real(m.yahoo_mnd("IWDA.L"), cpi)).diff()
    ppi = {"skurlast": m.fred("WPU0811"), "masse": m.fred("WPU0911"),
           "staal": m.fred("WPU1017")}
    papir = {"skurlast": m.PAPIRER["skurlast"],
             "masse": [p for p in m.PAPIRER["masse"] if p[0] != "NSKOG.OL"],
             "staal": m.PAPIRER["staal"][:3]}
    ys = {s: np.log(m.real(m.yahoo_mnd(s), cpi)).diff()
          for g in papir.values() for s, _ in g}
    res = {"laget": m.dt.datetime.now(m.OSLO).strftime("%Y-%m-%d %H:%M")}

    print("=" * 100)
    print("1. PAPIRET I MAANED t MOT PRODUSENTPRISEN I MAANED t+lag (fast vindu fra 2016)")
    print("=" * 100)
    res["lag"] = {}
    for seg, p in ppi.items():
        x = np.log(m.real(p, cpi)).diff()
        print(f"\n   {seg.upper()}")
        for sym, navn in papir[seg]:
            deler = []
            for lag in (0, 1, 2, 3):
                tekst, k = linje(x.shift(-lag), ys[sym], w)
                deler.append(f"lag {lag}: {tekst}")
                res["lag"][f"{seg}|{sym}|{lag}"] = k
            print(f"      {navn:16} " + "   ".join(deler))

    print("\n" + "=" * 100)
    print("2. PAPIRENE MOT EN MARKEDSPRIS I SAMME MAANED")
    print("=" * 100)
    fut = {"skurlast": ("LBR=F", m.yahoo_mnd("LBR=F")),
           "masse": ("SHFE SP0", sina_mnd("SP")),
           "staal": ("HRC=F", m.yahoo_mnd("HRC=F"))}
    m.MIN_N = 36
    res["futures"] = {}
    for seg, (navn_f, f) in fut.items():
        x = np.log(m.real(f, cpi)).diff()
        print(f"\n   {seg.upper()} mot {navn_f}: {len(f)} mnd fra {f.index.min()}")
        for sym, navn in papir[seg]:
            tekst, k = linje(x, ys[sym], w)
            print(f"      {navn:16} {tekst}  ({k.get('n')} mnd)"
                  f"{'   over 0,30 paa begge' if k.get('r', 0) >= .3 and k.get('rm', 0) >= .3 else ''}")
            res["futures"][f"{seg}|{sym}"] = k
    m.MIN_N = 72

    print("\n" + "=" * 100)
    print("3. FOELGER PRODUSENTPRISENS NIVAA FUTURESNIVAAET? (logniva, realt)")
    print("=" * 100)
    snitt = {"skurlast": m.yahoo_mnd("LBR=F"), "masse": sina_mnd("SP", "mean"),
             "staal": m.yahoo_mnd("HRC=F")}
    res["nivaa"] = {}
    for seg in ppi:
        a, b = np.log(m.real(ppi[seg], cpi)), np.log(m.real(snitt[seg], cpi))
        deler = []
        for lag in (0, 1, 3, 6):
            d = pd.concat({"p": a, "f": b.shift(lag)}, axis=1).dropna()
            deler.append(f"{lag} mnd: {d.p.corr(d.f):+.2f}")
            res["nivaa"][f"{seg}|{lag}"] = round(float(d.p.corr(d.f)), 3)
        d = pd.concat({"p": a, "f": b}, axis=1).dropna()
        r12 = float(d.p.diff(12).corr(d.f.diff(12)))
        res["nivaa"][f"{seg}|12mnd_endring"] = round(r12, 3)
        print(f"   {seg:9} futures foer PPI med " + ",  ".join(deler)
              + f"   |  12-mnd-endringer {r12:+.2f}  ({len(d)} mnd)")

    ut = os.path.join(ROT, "sonder", "nye_segmenter_diagnose.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {ut}")
