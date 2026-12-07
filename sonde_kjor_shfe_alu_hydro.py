# ---------------------------------------------------------------------------
# sonde_kjor_shfe_alu_hydro: hvilket nivaa for Shanghai-aluminium mot Hydro?
#
# Frodes bestilling 02.12.2026, etter det brede nattsoeket
# (sonde_kjor_nattsok_oslo.py), der aluminium paa Shanghai-boersen (SHFE, AL)
# mot Hydros oekt var det eneste nye funnet som overlevde kontrollene: t 8,17
# over 2018 til 2026, og t 2,60 de siste to aarene etter at CME-aluminium,
# kobber, ES og CSI 300 var regnet bort.
#
# SIGNALET: SHFE-aluminiumens dagsbar, aapning til lukk, hovedkontrakten (AL0
# hos Sina). Baren begynner med nattoekten 21:00 Beijing kvelden foer (14:00
# norsk vintertid, 15:00 sommertid) og slutter 15:00 Beijing (08:00 norsk
# vintertid, 09:00 sommertid). HANDELEN: Hydro kjoepes i aapningsauksjonen
# 09:00 og selges i sluttauksjonen 16:25, i signalets retning.
# Nattoekten for aluminium paa SHFE kom i desember 2013, saa signalet har
# samme form fra januar 2014. Foer det er det en annen regel.
#
# OPPLEGGET: Funnet ble gjort paa 2018 til 2026. Perioden 2014 til 2017 er
# ALDRI sett, verken i nattsoeket eller her foer kjoering. Nivaaet velges
# derfor paa 2018 til 2026 (funnperioden) og proeves deretter uendret paa
# 2014 til 2017 (holdeperioden). Det er en ekte proeve baade av at effekten
# finnes og av nivaaet.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   VALG AV NIVAA (funnperioden 2018-01-02 til 2026-12-01):
#     Grensene 0,50 / 0,75 / 1,00 / 1,25 / 1,50 / 1,75 / 2,00 / 2,50 prosent
#     (absolutt bevegelse i AL). For hver: handler i begge retninger, netto
#     etter 0,073 prosent (Nordnet Gold i Norden). Nivaaet er grensen med
#     hoeyest t-verdi for netto per handel, blant grensene med minst 60
#     handler. Hele kurven rapporteres. Ligger valget paa kanten av
#     rutenettet, staar det i svaret.
#   PROEVE I HOLDEPERIODEN (2014-01-02 til 2017-12-29), med det valgte nivaaet:
#     H1  Korrelasjonen mellom AL og Hydros oekt over alle dager er positiv
#         med t >= 2.
#     H2  Minst 20 handler, treffrate minst 55 prosent og netto snitt over
#         null.
#     H3  Bare lange handler (det Frode kan gjoere uten marginkonto): netto
#         snitt over null.
#   TIDSPUNKTET (funnperioden): om sommeren slutter signalet 09:00 norsk tid,
#   samme sekund som Oslo aapner, og kan ikke brukes foer auksjonen. Om
#   vinteren er det ferdig 08:00.
#     V1  Vinterdagene alene (norsk normaltid) maa gi netto over null og
#         treffrate minst 55 prosent paa det valgte nivaaet. Ellers kan
#         effekten ligge i det siste minuttet foer aapning, og den kan ikke
#         handles.
#   KONTROLL (funnperioden): samme regel mot DNB og Telenor, som ikke har
#   aluminium. Netto per handel paa Hydro maa vaere hoeyere enn paa begge.
#   SAMMENLIGNING, bare til informasjon: dagens registrerte Hydro-regel
#   (CME-aluminium 17:00 til 09:00, grense 1,6, med rettet tidsstempel) paa de
#   samme dagene som begge finnes.
#
# HVA SOM SKJER MED RESULTATET: ingenting registreres. Bestaar nivaaet
# H1 til H3 og V1, er det et forslag til en NY regel med egen startdato og
# krav om 30 nye handler, ved siden av eller i stedet for dagens Hydro-regel.
# Det er Frodes valg.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys
import warnings
from math import comb

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import sonde_kjor_nattsok_oslo as S  # noqa: E402
import dram_dashbord as D  # noqa: E402

GRENSER = [0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00, 2.50]
KOST = 0.073
MIN_FUNN = 60
FUNN = ("2018-01-02", "2026-12-01")
HOLD = ("2014-01-02", "2017-12-29")
KONTROLLER = ["DNB", "TEL"]


def oekt(sym):
    """Dagsbarer fra 2013. range=max gir maanedsbarer hos Yahoo, derfor period1."""
    import requests
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.OL"
                     f"?period1=1356998400&period2={int(dt.datetime.now().timestamp())}"
                     f"&interval=1d", headers=S.UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame({"open": q["open"], "close": q["close"]},
                      index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s", utc=True)
                                           .tz_convert(S.OSLO).date)).dropna()
    df = df[(df.open > 0) & (df.close > 0)]
    df = df[~df.index.duplicated(keep="last")]
    s = 100 * (df.close / df.open - 1)
    s = s[s.abs() <= 40]
    idag = pd.Timestamp(dt.datetime.now(S.OSLO).date())
    return s[s.index < idag]


def al_serie():
    """AL0 fra Sina, aapning til lukk, fra 2014."""
    import json as _j
    import re
    import requests
    u = ("https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_AL0="
         "/InnerFuturesNewService.getDailyKLine?symbol=AL0")
    t = requests.get(u, headers=S.SINA_H, timeout=60).text
    d = _j.loads(re.search(r"\((\[.*\])\)", t, re.S).group(1))
    df = pd.DataFrame(d)
    df.index = pd.to_datetime(df.d)
    o, c = df.o.astype(float), df.c.astype(float)
    s = (100 * (c / o - 1))[(o > 0) & (c > 0)]
    return s[s.index >= "2014-01-01"]


def handel(x, y, grense, bare_lange=False):
    d = pd.concat({"x": x, "y": y}, axis=1).dropna()
    s = d[d.x.abs() >= grense]
    if bare_lange:
        s = s[s.x > 0]
    if len(s) < 2:
        return {"handler": int(len(s))}
    br = np.sign(s.x) * s.y
    nt = br - KOST
    sd = float(nt.std(ddof=1))
    t = float(nt.mean() / (sd / math.sqrt(len(nt)))) if sd else 0.0
    k = int((br > 0).sum())
    p = sum(comb(len(s), i) for i in range(k, len(s) + 1)) / 2 ** len(s)
    return {"handler": int(len(s)), "treff": round(100 * k / len(s), 1),
            "netto": round(float(nt.mean()), 3), "median": round(float(nt.median()), 3),
            "sum": round(float(nt.sum()), 1), "t": round(t, 2), "p_binom": round(p, 4),
            "per_aar": round(len(s) / max(1e-9, (d.index[-1] - d.index[0]).days / 365.25), 1)}


def korr_t(x, y):
    d = pd.concat({"x": x, "y": y}, axis=1).dropna()
    r = float(d.x.corr(d.y))
    n = len(d)
    return round(r, 3), round(r * math.sqrt((n - 2) / (1 - r * r)), 2), n


def periode(s, p):
    return s[(s.index >= p[0]) & (s.index <= p[1])]


def vinter(idx):
    """Norsk normaltid: UTC-avstand en time."""
    return np.array([dt.datetime(d.year, d.month, d.day, 9, tzinfo=S.OSLO).utcoffset()
                     == dt.timedelta(hours=1) for d in idx])


if __name__ == "__main__":
    print("=" * 96)
    print("SHANGHAI-ALUMINIUM (SHFE AL) MOT NORSK HYDRO: NIVAA FOR SIGNALET")
    print("=" * 96)
    al = al_serie()
    hy = oekt("NHY")
    kontroll = {k: oekt(k) for k in KONTROLLER}
    print(f"   AL fra {al.index[0]:%d.%m.%Y}, {len(al)} dager. Hydro {len(hy)} dager.")

    # ---------------------------------------------------- valg i funnperioden
    xf, yf = periode(al, FUNN), periode(hy, FUNN)
    r, t, n = korr_t(xf, yf)
    print(f"\n1. FUNNPERIODEN {FUNN[0]} til {FUNN[1]}: korrelasjon {r:+.3f}, t {t:+.2f}, {n} dager")
    print(f"   {'grense':>7} {'handler':>8} {'per aar':>8} {'treff':>7} {'netto':>8} {'median':>8} "
          f"{'t':>6} | {'lange':>6} {'treff':>7} {'netto':>8}")
    kurve = []
    for g in GRENSER:
        h = handel(xf, yf, g)
        hl_ = handel(xf, yf, g, True)
        kurve.append({"grense": g, "alle": h, "lange": hl_})
        print(f"   {g:7.2f} {h['handler']:8} {h.get('per_aar', 0):8.1f} {h.get('treff', 0):6.1f} % "
              f"{h.get('netto', 0):+7.3f}% {h.get('median', 0):+7.3f}% {h.get('t', 0):+6.2f} | "
              f"{hl_['handler']:6} {hl_.get('treff', 0):6.1f} % {hl_.get('netto', 0):+7.3f}%")
    lovlige = [k for k in kurve if k["alle"]["handler"] >= MIN_FUNN]
    valgt = max(lovlige, key=lambda k: k["alle"]["t"])
    G = valgt["grense"]
    kant = G in (GRENSER[0], GRENSER[-1]) or G == max(k["grense"] for k in lovlige)
    print(f"\n   VALGT NIVAA: {G:.2f} prosent (hoeyest t blant grenser med minst {MIN_FUNN} handler)"
          + ("  MERK: paa kanten av det lovlige rutenettet" if kant else ""))

    # ---------------------------------------------------- V1 vinter og sommer
    d = pd.concat({"x": xf, "y": yf}, axis=1).dropna()
    v = vinter(d.index)
    hv = handel(d.x[v], d.y[v], G)
    hs = handel(d.x[~v], d.y[~v], G)
    v1 = hv.get("netto", -1) > 0 and hv.get("treff", 0) >= 55
    print(f"\n2. TIDSPUNKTET paa {G:.2f}: vinter (ferdig 08:00) {hv['handler']} handler, "
          f"{hv.get('treff', 0):.1f} %, {hv.get('netto', 0):+.3f} %; sommer (ferdig 09:00) "
          f"{hs['handler']} handler, {hs.get('treff', 0):.1f} %, {hs.get('netto', 0):+.3f} %"
          f"  ->  V1 {'ja' if v1 else 'NEI'}")

    # ---------------------------------------------------- kontroller
    print(f"\n3. KONTROLLER paa {G:.2f}, funnperioden")
    kres = {}
    for k, s in kontroll.items():
        h = handel(xf, periode(s, FUNN), G)
        kres[k] = h
        print(f"   {k:5} {h['handler']} handler, {h.get('treff', 0):.1f} %, netto {h.get('netto', 0):+.3f} %")
    k_ok = all(valgt["alle"]["netto"] > h.get("netto", 9) for h in kres.values())
    print(f"   Hydro {valgt['alle']['netto']:+.3f} % hoeyere enn begge: {'ja' if k_ok else 'NEI'}")

    # ---------------------------------------------------- holdeperioden
    xh, yh = periode(al, HOLD), periode(hy, HOLD)
    rh, th, nh = korr_t(xh, yh)
    hh = handel(xh, yh, G)
    hhl = handel(xh, yh, G, True)
    h1 = rh > 0 and th >= 2
    h2 = hh["handler"] >= 20 and hh.get("treff", 0) >= 55 and hh.get("netto", -1) > 0
    h3 = hhl.get("netto", -1) > 0
    print(f"\n4. HOLDEPERIODEN {HOLD[0]} til {HOLD[1]}, aldri sett foer")
    print(f"   H1 korrelasjon {rh:+.3f}, t {th:+.2f}, {nh} dager  ->  {'ja' if h1 else 'NEI'}")
    print(f"   H2 paa {G:.2f}: {hh['handler']} handler, {hh.get('treff', 0):.1f} % treff, netto "
          f"{hh.get('netto', 0):+.3f} %, t {hh.get('t', 0):+.2f}  ->  {'ja' if h2 else 'NEI'}")
    print(f"   H3 bare lange: {hhl['handler']} handler, {hhl.get('treff', 0):.1f} % treff, netto "
          f"{hhl.get('netto', 0):+.3f} %  ->  {'ja' if h3 else 'NEI'}")
    hold_kurve = [{"grense": g, "alle": handel(xh, yh, g), "lange": handel(xh, yh, g, True)}
                  for g in GRENSER]
    print("   hele kurven i holdeperioden, til informasjon (valget er gjort):")
    for k in hold_kurve:
        a = k["alle"]
        print(f"   {k['grense']:7.2f} {a['handler']:5} handler {a.get('treff', 0):6.1f} % "
              f"{a.get('netto', 0):+7.3f} %  t {a.get('t', 0):+5.2f}")

    # ---------------------------------------------------- sammenligning
    print("\n5. SAMMENLIGNING med dagens regel (CME-aluminium 17:00 til 09:00, grense 1,6), "
          "rettet tidsstempel")
    cme = pd.Series(D.natt_per_dato(D.yahoo_timer_lang("ALI=F"), 17, 9))
    cme.index = pd.to_datetime(cme.index)
    felles = cme.index.intersection(al.index).intersection(hy.index)
    hc = handel(cme[felles], hy[felles], 1.6)
    ha = handel(al[felles], hy[felles], G)
    rc, tc, _ = korr_t(cme[felles], hy[felles])
    ra, ta, _ = korr_t(al[felles], hy[felles])
    rr, _, _ = korr_t(al[felles], cme[felles])
    print(f"   {len(felles)} felles dager fra {felles[0]:%d.%m.%Y}. AL mot CME: {rr:+.3f}")
    print(f"   CME 1,6:   korr {rc:+.3f} (t {tc:+.2f}), {hc['handler']} handler, "
          f"{hc.get('treff', 0):.1f} %, netto {hc.get('netto', 0):+.3f} %")
    print(f"   SHFE {G:.2f}: korr {ra:+.3f} (t {ta:+.2f}), {ha['handler']} handler, "
          f"{ha.get('treff', 0):.1f} %, netto {ha.get('netto', 0):+.3f} %")

    alt = h1 and h2 and h3 and v1
    print("\n" + "=" * 96)
    print(f"NIVAA {G:.2f} PROSENT: "
          + ("BESTAAR H1, H2, H3 OG V1. Forslag til ny regel; ingenting registrert."
             if alt else "BESTAAR IKKE ALT. Se over."))
    print("=" * 96)

    ut = {"laget": dt.datetime.now(S.OSLO).strftime("%Y-%m-%d %H:%M"),
          "funnperiode": FUNN, "holdeperiode": HOLD, "kost_pst": KOST,
          "funn_korr": {"r": r, "t": t, "n": n}, "kurve_funn": kurve,
          "valgt_grense": G, "kant": bool(kant),
          "v1": {"vinter": hv, "sommer": hs, "bestaatt": bool(v1)},
          "kontroller": kres, "kontroll_ok": bool(k_ok),
          "hold": {"korr": {"r": rh, "t": th, "n": nh}, "alle": hh, "lange": hhl,
                   "h1": bool(h1), "h2": bool(h2), "h3": bool(h3), "kurve": hold_kurve},
          "sammenligning": {"dager": len(felles), "fra": str(felles[0].date()),
                            "al_mot_cme": rr, "cme_16": {"korr": rc, **hc},
                            "shfe": {"korr": ra, **ha}},
          "bestaatt": bool(alt)}
    sti = os.path.join(ROT, "sonder", "shfe_alu_hydro.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
