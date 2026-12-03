# ---------------------------------------------------------------------------
# sonde_kjor_shfe_foer_natt: Shanghai-aluminium mot Hydro før nattøkten,
# 2005 til 2013
#
# Frodes bestilling 02.12.2026: «Test shanghai mot perioden før nattsignalet.
# Fra 2005.»
#
# HVORFOR DETTE ER EN EGEN PRØVE: før nattøkten for aluminium kom på
# Shanghai-børsen i desember 2013, hadde dagsbaren bare dagøkten. Den gikk
# fra 02:00 til 08:00 norsk tid om vinteren og 03:00 til 09:00 om sommeren,
# altså helt inne i den norske natten, uten noe av Vestens ettermiddag eller
# amerikansk økt. Virker signalet da, er det Shanghai selv som bærer
# informasjonen, ikke et ekko av vestlige priser. Perioden er heller aldri sett
# av noen sonde.
#
# TID (skrevet før kjøring, etter skillen tid-i-finans):
#   Shanghai: Sina dagsbarer for AL0, åpning til lukk. Merket med
#     handelsdagen. Dagøkten sluttet 08:00 norsk tid om vinteren og 09:00 om
#     sommeren; Kina stiller ikke klokka. Datoen er den samme som Oslo-dagen.
#   Hydro: Yahoo dagsbarer, åpning til lukk, datoen lest i norsk tid. Oslo
#     Børs åpnet ikke før 09:00 i perioden, så signalet var ferdig før
#     handelen kunne begynne.
#   SLUTTDATO: 29.11.2013. Nattøkten kom i desember 2013. Datoen er ikke målt
#     i dataene (dagsbarene viser ikke hvilke økter de har), så det er lagt
#     inn et sikkerhetsrom på noen uker.
#   Bare ferdige dager.
#
# DATAKVALITET (målt før kjøring): åpning lik forrige lukk hos Yahoo i 4 til
# 7 prosent av dagene per år, altså ekte åpningskurser. Shanghai-volumet var
# lavere enn i dag (median 4 000 til 90 000 kontrakter per dag), og
# svingningene var små i 2012 og 2013 (standardavvik 0,3 til 0,4 prosent).
#
# KRITERIENE, SKREVET FØR KJØRING (flyttes ikke etterpå):
#   Nivået er det registrerte, 1,00 prosent. Det velges ikke på nytt.
#   F1  Korrelasjonen mellom Shanghais dagøkt og Hydros økt over hele
#       perioden er positiv med t >= 2.
#   F2  På 1,00: minst 20 handler, treffrate minst 55 prosent og netto snitt
#       over null etter 0,073 prosent.
#   F3  Bare lange handler på 1,00: netto snitt over null.
#   F4  Netto over null på 1,00 i begge delperioder: 04.01.2005 til
#       30.09.2007 (Hydro med olje og gass) og 01.10.2007 til 29.11.2013
#       (Hydro etter fusjonen med Statoil, rent aluminium og energi).
#   KONTROLL: samme regel mot DNB og Telenor; netto per handel på Hydro skal
#   være høyere enn på begge.
#   Til informasjon, ikke kriterier: hele kurven av grenser, vinter mot
#   sommer, og en grense i standardavvik (1,0 sd per år), fordi
#   svingningene var så ulike fra år til år.
#   Kostnaden er dagens (0,073 %); i 2005 til 2013 var kurtasjen høyere.
#
# HVA SOM SKJER MED RESULTATET: ingenting endres. Regelen Hydro-Shanghai er
# registrert og teller nye handler. Dette sier om sammenhengen også fantes
# før nattøkten.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys
import warnings

import numpy as np
import pandas as pd
import requests

warnings.filterwarnings("ignore")
ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import sonde_kjor_shfe_alu_hydro as F  # noqa: E402  (handel, korr_t, vinter)
import sonde_kjor_nattsok_oslo as S  # noqa: E402

PERIODE = ("2005-01-04", "2013-11-29")
DEL = [("2005-01-04", "2007-09-30", "Hydro med olje og gass"),
       ("2007-10-01", "2013-11-29", "Hydro etter fusjonen")]
GRENSE = 1.0
GRENSER = [0.50, 0.75, 1.00, 1.25, 1.50, 2.00]
KONTROLLER = ["DNB", "TEL"]


def oekt(sym):
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.OL"
                     f"?period1=1101859200&period2=1391212800&interval=1d",
                     headers=S.UA, timeout=60).json()["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    df = pd.DataFrame({"open": q["open"], "close": q["close"]},
                      index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s", utc=True)
                                           .tz_convert(S.OSLO).date)).dropna()
    df = df[(df.open > 0) & (df.close > 0)]
    df = df[~df.index.duplicated(keep="last")]
    s = 100 * (df.close / df.open - 1)
    return s[s.abs() <= 40]


def al_serie():
    u = ("https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_AL0="
         "/InnerFuturesNewService.getDailyKLine?symbol=AL0")
    t = requests.get(u, headers=S.SINA_H, timeout=60).text
    d = json.loads(t[t.find("(") + 1:t.rfind(")")])
    df = pd.DataFrame(d)
    df.index = pd.to_datetime(df.d)
    o, c = df.o.astype(float), df.c.astype(float)
    return (100 * (c / o - 1))[(o > 0) & (c > 0)]


def per(s, a, b):
    return s[(s.index >= a) & (s.index <= b)]


if __name__ == "__main__":
    print("=" * 96)
    print("SHANGHAI-ALUMINIUM MOT HYDRO FØR NATTØKTEN, 2005 TIL 2013")
    print("=" * 96)
    al = per(al_serie(), *PERIODE)
    hy = per(oekt("NHY"), *PERIODE)
    r, t, n = F.korr_t(al, hy)
    f1 = r > 0 and t >= 2
    print(f"   {n} felles dager. Dagøkten 02:00 til 08:00 norsk tid om vinteren, 03:00 til 09:00 om sommeren.")
    print(f"\n   F1 korrelasjon {r:+.3f}, t {t:+.2f}  ->  {'ja' if f1 else 'NEI'}")

    h = F.handel(al, hy, GRENSE)
    hl = F.handel(al, hy, GRENSE, True)
    f2 = h["handler"] >= 20 and h.get("treff", 0) >= 55 and h.get("netto", -1) > 0
    f3 = hl.get("netto", -1) > 0
    print(f"   F2 på {GRENSE:.2f}: {h['handler']} handler ({h.get('per_aar', 0)}/år), "
          f"treff {h.get('treff', 0)} %, netto {h.get('netto', 0):+.3f} %, median "
          f"{h.get('median', 0):+.3f} %, t {h.get('t', 0):+.2f}  ->  {'ja' if f2 else 'NEI'}")
    print(f"   F3 bare lange: {hl['handler']} handler, treff {hl.get('treff', 0)} %, "
          f"netto {hl.get('netto', 0):+.3f} %  ->  {'ja' if f3 else 'NEI'}")

    f4, deler = True, []
    for a, b, navn in DEL:
        x, y = per(al, a, b), per(hy, a, b)
        hd = F.handel(x, y, GRENSE)
        rd, td, nd = F.korr_t(x, y)
        ok = hd.get("netto", -1) > 0
        f4 = f4 and ok
        deler.append({"periode": f"{a} til {b}", "navn": navn, "korr": rd, "t_korr": td,
                      "dager": nd, **hd})
        print(f"   F4 {navn:24} {a} til {b}: korr {rd:+.3f} (t {td:+.2f}), "
              f"{hd['handler']} handler, treff {hd.get('treff', 0)} %, netto "
              f"{hd.get('netto', 0):+.3f} %  ->  {'ja' if ok else 'NEI'}")

    print(f"\n   KONTROLL på {GRENSE:.2f}:")
    kres = {}
    for k in KONTROLLER:
        hk = F.handel(al, oekt(k), GRENSE)
        kres[k] = hk
        print(f"   {k:5} {hk['handler']} handler, treff {hk.get('treff', 0)} %, "
              f"netto {hk.get('netto', 0):+.3f} %")
    k_ok = all(h.get("netto", -9) > v.get("netto", 9) for v in kres.values())
    print(f"   Hydro høyere enn begge: {'ja' if k_ok else 'NEI'}")

    print("\n   TIL INFORMASJON, hele kurven:")
    kurve = []
    for g in GRENSER:
        hg, hgl = F.handel(al, hy, g), F.handel(al, hy, g, True)
        kurve.append({"grense": g, "alle": hg, "lange": hgl})
        print(f"   {g:5.2f}  {hg['handler']:4} handler  treff {hg.get('treff', 0):5.1f} %  "
              f"netto {hg.get('netto', 0):+6.3f} %  t {hg.get('t', 0):+5.2f} | lange "
              f"{hgl['handler']:4}  {hgl.get('netto', 0):+6.3f} %")
    d = pd.concat({"x": al, "y": hy}, axis=1).dropna()
    v = F.vinter(d.index)
    hv, hs = F.handel(d.x[v], d.y[v], GRENSE), F.handel(d.x[~v], d.y[~v], GRENSE)
    print(f"   Vinter (ferdig 08:00): {hv['handler']} handler, treff {hv.get('treff', 0)} %, "
          f"netto {hv.get('netto', 0):+.3f} %; sommer (ferdig 09:00): {hs['handler']} handler, "
          f"treff {hs.get('treff', 0)} %, netto {hs.get('netto', 0):+.3f} %")
    # Grense i standardavvik: 1,0 sd av Shanghai-bevegelsen i ÅRET FØR, så
    # grensen er kjent på forhånd og ikke hentet fra samme år.
    sd_aar = al.groupby(al.index.year).std()
    gr = pd.Series([sd_aar.get(i.year - 1, np.nan) for i in d.index], index=d.index)
    sig = d[(d.x.abs() >= gr) & gr.notna()]
    br = np.sign(sig.x) * sig.y
    print(f"   Grense 1,0 sd av året før: {len(sig)} handler, treff {100 * (br > 0).mean():.1f} %, "
          f"netto {(br - F.KOST).mean():+.3f} %")
    print("   Standardavvik per år: " + ", ".join(f"{y} {s:.2f}" for y, s in sd_aar.items()))

    alt = f1 and f2 and f3 and f4
    print("\n" + "=" * 96)
    print("BESTÅR F1 TIL F4." if alt else "BESTÅR IKKE ALT. Se over.")
    print("=" * 96)
    ut = {"laget": dt.datetime.now(S.OSLO).strftime("%Y-%m-%d %H:%M"), "periode": PERIODE,
          "korr": {"r": r, "t": t, "n": n}, "niva": GRENSE, "alle": h, "lange": hl,
          "delperioder": deler, "kontroller": kres, "kontroll_ok": bool(k_ok),
          "kurve": kurve, "vinter": hv, "sommer": hs,
          "f1": bool(f1), "f2": bool(f2), "f3": bool(f3), "f4": bool(f4), "bestaatt": bool(alt)}
    sti = os.path.join(ROT, "sonder", "shfe_foer_natt.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
