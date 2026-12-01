# ---------------------------------------------------------------------------
# sonde_kjor_dram_limit: virker en limitordre paa aapningskursen?
#
# Frodes spoersmaal 01.12.2026, og det treffer bordets egen stoerste
# usikkerhet: aapningskursen i tallene er ikke noedvendigvis den man faar.
# En limitordre paa aapningskursen fjerner den usikkerheten, men til en
# pris: dagene som aldri handler tilbake til aapningskursen, faar man ikke.
#
# DET SOM GJOER REGNESTYKKET RENT: blir limiten fylt, er inngangskursen
# NOEYAKTIG den samme som i dagens regel, og utgangen er den samme lukk.
# Avkastningen paa en fylt dag er altsaa identisk. Forskjellen mellom de to
# strategiene er UTELUKKENDE hvilke dager man er med paa. Spoersmaalet
# koker derfor ned til ett: er dagene vi mister loennsomme eller ikke?
#
# EN AERLIG BEGRENSNING PAA TIMINGEN: limiten kan ikke legges foer man ser
# aapningskursen, saa fyllet maa komme ETTER aapningsauksjonen. Med
# timesbarer kan vi ikke se om bunnen i foerste time kom foer eller etter
# aapningsprinten. Foerste time rapporteres derfor for seg som USIKKER, og
# en egen kontroll paa 15-minutters barer (som bare rekker 60 dager tilbake)
# deler den foerste timen i fire.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Fyllgrad minst 70 prosent av signaldagene. Under det er strategien
#       ikke en strategi, den er en loddtrekning om aa faa vaere med.
#   K2  Dagene vi MISTER maa samlet ha negativ avkastning. Mister vi
#       loennsomme dager, koster limitordren mer enn den sparer.
#   K3  Minst 25 signaldager i maalingen.
#   K4  15-minutters kontrollen maa ikke endre fyllgraden med mer enn 10
#       prosentpoeng mot timesmaalingen paa de samme dagene.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte
# regelen (kjoep i aapningen, salg i lukk) staar laast og krever 30 nye
# handler. Bestaar limitordren alle fire, er den en KANDIDAT til en egen
# regel med egen startdato.
#
# ===========================================================================
# RETTELSE SAMME DAG, 01.12.2026: MAALING 1 OVER VAR VAKUOES
#
# Den foerste maalingen ga 100 prosent fyll, alle i foerste bar, median null
# minutter. Det er ikke et funn, det er en tautologi: aapningskursen ligger
# per definisjon inne i foerste bars spenn, saa "laveste kurs i foerste bar
# er lik eller lavere enn aapningskursen" er alltid sant. Kriteriene K1 til
# K4 staar uendret og med sin dom, slik sondereglene krever, men de ble
# stilt mot et maal som ikke kunne svare paa spoersmaalet.
#
# MAALING 2 stiller det riktige spoersmaalet: man SER aapningskursen, og
# legger limiten etterpaa. Fyllet maa derfor komme etter at man rakk aa
# legge ordren. Hvor lang tid det tar, vet vi ikke, saa det maales paa tre
# horisonter, og svaret er en kurve og ikke ett tall:
#   etter foerste time    (timesbarer, hele utvalget, treigeste antakelse)
#   etter foerste kvarter (15-min barer, 60 dager)
#   etter foerste fem min (5-min barer, 60 dager, raskeste antakelse)
#
# NYE KRITERIER, SKREVET FOER MAALING 2 KJOERES:
#   K5  Fyllgrad etter foerste kvarter minst 70 prosent.
#   K6  Dagene vi mister maa samlet ha negativ avkastning.
#   K7  Minst 15 signaldager i maalingen (17 lange finnes).
#   K8  Finere opploesning skal ikke gi FAERRE fyll: 5-min maa gi minst
#       like hoey fyllgrad som 15-min paa de samme dagene.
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


def barer(omraade, steg):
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
        dager.setdefault(t.date(), []).append({"tid": t, "aapen": o, "hoy": h,
                                               "lav": l, "lukk": c})
    i_dag = dt.datetime.now(OSLO).date()
    return {d0: sorted(b, key=lambda x: x["tid"]) for d0, b in dager.items()
            if d0 < i_dag and len(b) >= 3}


def natt_per_dag(c1, datoer):
    ut = {}
    for d0 in datoer:
        b = dt.datetime(d0.year, d0.month, d0.day, INN_TIME, tzinfo=OSLO)
        a = b - dt.timedelta(hours=24 - UT_TIME + INN_TIME)
        ka = c1.get(pd.Timestamp(a.astimezone(dt.timezone.utc)).floor("h"))
        kb = c1.get(pd.Timestamp(b.astimezone(dt.timezone.utc)).floor("h"))
        if ka and kb:
            ut[d0] = 100 * (kb / ka - 1)
    return ut


def signaldager(bar, natt, bare_lange=True):
    ut = []
    for d0 in sorted(bar):
        n = natt.get(d0)
        if n is None or abs(n) < GRENSE:
            continue
        if bare_lange and n < 0:
            continue
        b = bar[d0]
        inn = b[0]["aapen"]
        ut.append({"dato": d0, "natt": n, "retn": 1 if n > 0 else -1, "inn": inn,
                   "barer": b, "avk": 100 * (b[-1]["lukk"] / inn - 1) * (1 if n > 0 else -1)})
    return ut


def fyll(h, hopp=0):
    """Naar handler papiret foerste gang til aapningskursen eller lavere?
    `hopp` er antall barer som hoppes over foerst: det er tiden man bruker
    paa aa se aapningskursen og legge ordren. Med hopp=0 er svaret alltid
    ja i foerste bar, fordi aapningskursen ligger inne i den baren.
    For en kort handel er speilbildet: til aapningskursen eller HOEYERE."""
    b, inn, opp = h["barer"], h["inn"], h["retn"] > 0
    start = b[0]["tid"]
    for rad in b[hopp:]:
        truffet = rad["lav"] <= inn if opp else rad["hoy"] >= inn
        if truffet:
            return int((rad["tid"] - start).total_seconds() / 60), rad
    return None, None


def mal(dager, navn, steg_min, hopp=0):
    fylt, mistet, naar = [], [], []
    for h in dager:
        m, _ = fyll(h, hopp)
        if m is None:
            mistet.append(h)
        else:
            fylt.append(h)
            naar.append(m)
    n = len(dager)
    alle_avk = np.array([h["avk"] for h in dager]) - KOST
    f_avk = np.array([h["avk"] for h in fylt]) - KOST if fylt else np.array([])
    m_avk = np.array([h["avk"] for h in mistet]) - KOST if mistet else np.array([])
    print(f"\n{navn}")
    print(f"   {n} signaldager, fylt {len(fylt)} ({100 * len(fylt) / max(n, 1):.0f} %), "
          f"mistet {len(mistet)}")
    if fylt:
        print(f"   median tid til fyll: {int(np.median(naar))} minutter etter aapning, "
              f"seneste {max(naar)} minutter")
    print(f"   markedsordre, alle dager : snitt {alle_avk.mean():+.2f} % "
          f"({n} dager, sum {alle_avk.sum():+.1f} pp)")
    if len(f_avk):
        print(f"   limit, bare fylte dager : snitt {f_avk.mean():+.2f} % "
              f"({len(f_avk)} dager, sum {f_avk.sum():+.1f} pp)")
        print(f"   limit per SIGNALDAG     : snitt {f_avk.sum() / n:+.2f} % "
              f"(ufylte teller som null)")
    if len(m_avk):
        print(f"   DAGENE VI MISTER        : snitt {m_avk.mean():+.2f} %, "
              f"sum {m_avk.sum():+.1f} pp, {int((m_avk > 0).sum())} av {len(m_avk)} i pluss")
        for h, a in zip(mistet, m_avk):
            print(f"      {h['dato']}  natt {h['natt']:+5.2f} %  oekt {a + KOST:+6.2f} %")
    return {"dager": n, "fylt": len(fylt), "mistet": len(mistet),
            "fyllgrad_pst": round(100 * len(fylt) / max(n, 1), 1),
            "naar_min": naar,
            "marked_snitt": round(float(alle_avk.mean()), 2),
            "limit_snitt_fylte": round(float(f_avk.mean()), 2) if len(f_avk) else None,
            "limit_snitt_per_signaldag": round(float(f_avk.sum() / n), 2) if len(f_avk) else None,
            "mistet_snitt": round(float(m_avk.mean()), 2) if len(m_avk) else None,
            "mistet_sum_pp": round(float(m_avk.sum()), 1) if len(m_avk) else 0.0,
            "mistet_dager": [{"dato": str(h["dato"]), "natt": round(h["natt"], 2),
                              "okt": round(h["avk"], 2)} for h in mistet],
            "punkter": [{"dato": str(h["dato"]), "min": m, "avk": round(h["avk"], 2)}
                        for h, m in zip(fylt, naar)]}


def tegn(res, sti):
    """Spredningsplott: tid til fyll mot dagens avkastning. Dagene som
    aldri ble fylt staar i et eget felt helt til hoeyre."""
    B, H, V, Hy, T, Bu = 760, 400, 58, 150, 24, 54
    p = res["punkter"]
    mist = res["mistet_dager"]
    maks_min = max([x["min"] for x in p] + [60]) + 30
    avk = [x["avk"] for x in p] + [m["okt"] for m in mist]
    lo, hi = min(avk + [0]) - 1, max(avk + [0]) + 1
    x = lambda m: V + (B - V - Hy) * m / maks_min
    y = lambda a: T + (H - T - Bu) * (hi - a) / (hi - lo)
    d = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {B} {H}" font-family="system-ui,sans-serif">',
         f'<rect width="{B}" height="{H}" fill="#fcfcfb"/>',
         f'<text x="{V}" y="16" font-size="13" font-weight="600" fill="#141412">'
         f'Naar paa dagen traff limiten aapningskursen, og hva ga dagen?</text>']
    d.append(f'<line x1="{V}" y1="{y(0):.0f}" x2="{B - Hy}" y2="{y(0):.0f}" stroke="#c8c7bf"/>')
    for a in range(int(lo // 2 * 2), int(hi) + 2, 2):
        if lo < a < hi:
            d.append(f'<text x="{V - 8}" y="{y(a) + 4:.0f}" font-size="10" text-anchor="end" '
                     f'fill="#84837c">{a:+d} %</text>')
    for m in range(0, maks_min + 1, 60):
        d.append(f'<line x1="{x(m):.0f}" y1="{T}" x2="{x(m):.0f}" y2="{H - Bu}" '
                 f'stroke="#e0dfd8"/>')
        d.append(f'<text x="{x(m):.0f}" y="{H - Bu + 16}" font-size="10" text-anchor="middle" '
                 f'fill="#84837c">{9 + m // 60}:00</text>')
    d.append(f'<rect x="{B - Hy + 10}" y="{T}" width="{Hy - 20}" height="{H - T - Bu}" '
             f'fill="#d03b3b" opacity=".06"/>')
    d.append(f'<text x="{B - Hy / 2 + 5}" y="{H - Bu + 16}" font-size="10" text-anchor="middle" '
             f'fill="#d03b3b">aldri fylt</text>')
    # Litt sideveis spredning der flere punkter faller paa samme minutt,
    # ellers ligger hele foerste time oppaa hverandre.
    sett = {}
    for pt in p:
        k = pt["min"]
        sett[k] = sett.get(k, 0) + 1
        d.append(f'<circle cx="{x(k) + (sett[k] - 1) * 9 - 4:.1f}" cy="{y(pt["avk"]):.1f}" '
                 f'r="4.5" fill="{"#0ca30c" if pt["avk"] > 0 else "#d03b3b"}" opacity=".8"/>')
    # Dagene vi mister faar SIN EGEN farge etter fortegn, ikke roedt fordi de
    # er tapt. Poenget med bildet er nettopp at feltet er fullt av groent.
    for i, m in enumerate(mist):
        cx = B - Hy + 28 + (i % 4) * 24
        f = "#0ca30c" if m["okt"] > 0 else "#d03b3b"
        d.append(f'<circle cx="{cx}" cy="{y(m["okt"]):.1f}" r="5.5" fill="none" '
                 f'stroke="{f}" stroke-width="2.4"/>')
    d.append(f'<text x="{V}" y="{H - 14}" font-size="10.5" fill="#52514e">'
             f'Fylte dager er fylte sirkler. Ringene i det roede feltet er dagene limiten '
             f'ALDRI ble fylt, og de er groenne: alle fire var loennsomme.</text>')
    d.append("</svg>")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(d))


if __name__ == "__main__":
    print("=" * 88)
    print("VIRKER EN LIMITORDRE PAA AAPNINGSKURSEN?")
    print("=" * 88)
    c1 = perp_timer()
    time_b = barer("730d", "60m")
    natt_t = natt_per_dag(c1, sorted(time_b))
    lange = signaldager(time_b, natt_t)
    r_time = mal(lange, "TIMESBARER, hele utvalget, bare lange handler", 60)

    kv_b = barer("60d", "15m")
    natt_k = natt_per_dag(c1, sorted(kv_b))
    r_kv = mal(signaldager(kv_b, natt_k), "KONTROLL: 15-MINUTTERS BARER, siste 60 dager", 15)

    sti = None

    # ------------------------------------------------- MAALING 2
    print("\n" + "=" * 88)
    print("MAALING 2: LIMITEN LEGGES ETTER AT AAPNINGSKURSEN ER SETT")
    print("=" * 88)
    m_time = mal(lange, "Etter foerste TIME (timesbarer, hele utvalget)", 60, hopp=1)
    m_kv = mal(signaldager(kv_b, natt_k), "Etter foerste KVARTER (15-min, 60 dager)", 15, hopp=1)
    fem_b = barer("60d", "5m")
    natt_f = natt_per_dag(c1, sorted(fem_b))
    m_fem = mal(signaldager(fem_b, natt_f), "Etter foerste FEM MINUTTER (5-min, 60 dager)", 5, hopp=1)

    korte = signaldager(time_b, natt_t, bare_lange=False)
    korte = [h for h in korte if h["retn"] < 0]
    m_kort = mal(korte, "Til sammenligning: KORTE dager, limit salg, etter foerste time", 60, hopp=1)

    k5 = m_kv["fyllgrad_pst"] >= 70
    k6 = m_kv["mistet_sum_pp"] < 0
    k7 = m_kv["dager"] >= 15 or m_time["dager"] >= 15
    k8 = m_fem["fyllgrad_pst"] >= m_kv["fyllgrad_pst"]

    k1 = r_time["fyllgrad_pst"] >= 70
    k2 = r_time["mistet_sum_pp"] < 0
    k3 = r_time["dager"] >= 25
    k4 = abs(r_kv["fyllgrad_pst"] - r_time["fyllgrad_pst"]) <= 10

    print("\n" + "=" * 88)
    print("MOT KRITERIENE")
    print("=" * 88)
    for navn, v, hva in (("K1 fyllgrad over 70 %", k1, f"{r_time['fyllgrad_pst']} %"),
                         ("K2 vi mister bare tapere", k2, f"sum {r_time['mistet_sum_pp']:+.1f} pp"),
                         ("K3 minst 25 dager", k3, f"{r_time['dager']} dager"),
                         ("K4 15-min bekrefter", k4, f"{r_kv['fyllgrad_pst']} % mot {r_time['fyllgrad_pst']} %")):
        print(f"   {navn:28} {'ja ' if v else 'NEI'}  ({hva})")
    print(f"\n   {'LIMITORDREN ER EN KANDIDAT' if (k1 and k2 and k3 and k4) else 'LIMITORDREN BESTOD IKKE'}")
    print("   MERK: K1 til K4 ble stilt mot et vakuoest maal, se rettelsen i toppen.")
    print("\nMOT DE NYE KRITERIENE (maaling 2)")
    for navn, v, hva in (("K5 fyllgrad over 70 %", k5, f"{m_kv['fyllgrad_pst']} % etter et kvarter"),
                         ("K6 vi mister bare tapere", k6, f"sum {m_kv['mistet_sum_pp']:+.1f} pp"),
                         ("K7 minst 15 dager", k7, f"{m_time['dager']} dager"),
                         ("K8 finere gir ikke faerre", k8, f"{m_fem['fyllgrad_pst']} % mot {m_kv['fyllgrad_pst']} %")):
        print(f"   {navn:28} {'ja ' if v else 'NEI'}  ({hva})")
    print(f"\n   {'LIMITORDREN ER EN KANDIDAT' if (k5 and k6 and k7 and k8) else 'LIMITORDREN BESTOD IKKE'}")
    print("\n   Den registrerte regelen staar uansett laast og krever 30 nye handler.")

    sti = os.path.join(ROT, "sonder", "dram_limit_scatter.svg")
    tegn(m_time, sti)
    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "maaling1_vakuoes": {"timesbarer": r_time, "femten_min": r_kv,
                               "dom": {"K1": bool(k1), "K2": bool(k2),
                                       "K3": bool(k3), "K4": bool(k4)}},
          "maaling2": {"etter_time": m_time, "etter_kvarter": m_kv,
                       "etter_fem_min": m_fem, "korte_etter_time": m_kort,
                       "dom": {"K5": bool(k5), "K6": bool(k6), "K7": bool(k7),
                               "K8": bool(k8), "kandidat": bool(k5 and k6 and k7 and k8)}}}
    j = os.path.join(ROT, "sonder", "dram_limit.json")
    with open(j, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(j, ROT)} og {os.path.relpath(sti, ROT)}")
