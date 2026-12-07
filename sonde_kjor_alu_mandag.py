# ---------------------------------------------------------------------------
# sonde_kjor_alu_mandag: har mandagen et eget aluminiumssignal, maalt fra
# fredag 23:00, og er det i saa fall verdt en egen regel?
#
# Frodes bestilling 07.12.2026, etter at CME-signalet manglet paa bordet den
# morgenen. Bakgrunnen: alu-signalet maaler 17:00 til 09:00. Paa en mandag
# ligger 17:00 paa soendagen, og da har ALI=F vaert stengt siden fredag
# 23:00 norsk tid. Maalt samme dag paa alle 10 091 timesbarene Yahoo har:
# 0 av 122 mandager hadde en startkurs, mot 102 til 108 av 124 paa de andre
# ukedagene. Regelen handler altsaa fire dager i uken, og har alltid gjort
# det, ogsaa i funnperioden.
#
# SPOERSMAALET HER: hvis vi i stedet maaler mandagsvinduet fra siste kurs
# foer helgen, fredag 23:00, til mandag 09:00, finnes det da et signal mot
# Norsk Hydro som er verdt aa registrere som en EGEN regel?
#
# DETTE ER EN UNDERSOEKELSE SOM SKAL KUNNE AVLIVE FUNNET. Tre grunner til
# aa vente at svaret er nei, skrevet foer kjoeringen:
#   1) Vinduet blir 58 timer i stedet for 16. Helgesonden 30.11.2026 paa
#      DRAM maalte nettopp dette og fant at det LENGRE vinduet var daarligere
#      (korrelasjon +0,181 mot +0,287), fordi den amerikanske oekten alt er
#      priset inn i aapningskursen.
#   2) Shanghai-signalet dekker mandager allerede, med vilje: sina_vindu()
#      bruker fredag for mandag, og hydro_shfe-regelen staar registrert fra
#      02.12.2026. En ny CME-mandagsregel maa vise at den tilfoerer noe ut
#      over den.
#   3) Utvalget kan ikke bli stoerre enn rundt 120 mandager, fordi Yahoo bare
#      gir timesbarer 730 dager tilbake. Kravet om 30 nye handler ville
#      dessuten tatt fire ganger saa lang tid som for en firedagersregel.
#
# TIDSSTEMPEL, TIDSSONER OG VINDUER (skillen tid-og-tidssoner):
#   * Yahoo merker timesbaren med STARTEN. Her merkes hver bar med
#     tidspunktet sluttkursen er kjent, altsaa start + 1 time. Den
#     registrerte sonden sonde_kjor_hydro_alu.py merker dem med starten og
#     har ikke faatt rettelsen fra 02.12.2026; tallene i REGLER kommer fra
#     sonde_kjor_nattvindu_tid.py, som er rettet. Denne sonden er rettet.
#   * Alle vinduer er norsk VEGGKLOKKE via zoneinfo, aldri faste UTC-timer,
#     saa de foelger sommertid som boersene gjoer.
#   * Startkursen er siste kurs PAA eller FOER vinduets start, hoeyst fire
#     timer foer, som i de andre sondene. Aldri etter: det ville vaert aa se
#     framover.
#   * Ingenting fra fasiten: begge maalepunktene ligger utenfor Oslo-oekten,
#     som aapner 09:00 og stenger 16:25.
#
# VINDUENE SOM SAMMENLIGNES, alle bare paa MANDAGER:
#   M  helgevinduet:  fredag 23:00  ->  mandag 09:00   (det Frode ber om)
#   N  ferskvinduet:  mandag 00:00  ->  mandag 09:00   (bare handelen etter
#      at CME aapnet natt til mandag, krysser ikke helgen)
#   S  Shanghai:      dagsbaren for mandag hos SHFE, aapning til lukk, som
#      hydro_shfe-regelen bruker. Den dekker fredag kveld og helgen for Kina.
#
# TERSKELEN VELGES IKKE ETTER HVA SOM SER BEST UT. Regelen maa virke paa
# HELE spennet 1,5 / 2,0 / 3,0 / 4,0 prosent, og vi registrerer 3,0 med
# mindre den faller der. 3,0 fordi vinduet er 3,6 ganger saa langt som det
# registrerte, altsaa rundt 1,9 ganger saa store utslag, og 1,6 * 1,9 er 3,0.
# Spennet er skrevet foer et eneste tall er sett.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Minst 25 handler paa terskelen 3,0, og netto over null etter 0,073
#       prosent kostnad paa HVER av terskelene 1,5 / 2,0 / 3,0 / 4,0.
#   K2  Paa terskelen 3,0: treffrate minst 60 prosent og netto snitt minst
#       +0,35 prosent, altsaa minst like godt som den registrerte
#       firedagersregelen i sitt eget utvalg (61,3 prosent og +0,35).
#   K3  Positiv netto i BEGGE halvdeler av perioden, paa terskelen 3,0.
#   K4  Uten de to beste handlene maa netto fortsatt vaere over null.
#   K5  KONTROLLEN: M maa gi hoeyere netto snitt enn BAADE N og S paa de
#       SAMME mandagene. Slaar N, tilfoerer helgen ingenting ut over den
#       ferske handelen. Slaar S, tilfoerer en ny regel ingenting ut over
#       Shanghai, som alt er registrert.
#   K6  Oslo-oekten regressert paa M, etter at aluminiumsbevegelsen i
#       Oslo-aapningstiden (09:00 til 16:00 mandag) er regnet bort, maa ha
#       t-verdi over 2. Ellers maaler vi samtidig bevegelse, ikke et varsel.
#
# HVA SOM SKJER MED RESULTATET: ingenting automatisk. Den registrerte
# alu-regelen fra 01.12.2026 staar laast og handler fire dager i uken uansett
# hva denne sonden viser. Bestaar mandagsvinduet alle seks kriteriene, er det
# en KANDIDAT til en EGEN, NY regel med egen startdato og krav om 30 nye
# handler, ikke en utvidelse av den gamle. Faller den, skal bordet bare slutte
# aa be Frode kjoere samleren paa nytt paa mandager.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dram_dashbord import sina_natt                                  # noqa: E402

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
ALU, HYDRO, SHFE = "ALI=F", "NHY.OL", "AL0"
KOST = 0.073
TERSKLER = [1.5, 2.0, 3.0, 4.0]
REGISTRER_PAA = 3.0
TOL_TIMER = 4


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
    """Timesbarer merket med tidspunktet SLUTTKURSEN er kjent, i norsk tid."""
    d = hent(sym, "60m", "730d")
    if not d:
        sys.exit(f"fikk ingen timesbarer for {sym}")
    q = d["indicators"]["quote"][0]
    rader = {}
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None:
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc) + dt.timedelta(hours=1)
        rader[t.astimezone(OSLO)] = float(q["close"][i])
    return pd.Series(rader).sort_index()


def aksje(sym):
    d = hent(sym, "1d", "730d")
    if not d:
        sys.exit(f"fikk ingen dagsbarer for {sym}")
    q = d["indicators"]["quote"][0]
    df = pd.DataFrame({"open": q["open"], "close": q["close"]},
                      index=pd.to_datetime(pd.to_datetime(d["timestamp"], unit="s",
                                                          utc=True).date)).dropna()
    df = df[~df.index.duplicated(keep="last")]
    # Dagens uferdige oekt ut: bare ferdige oekter teller.
    return df[df.index < pd.Timestamp(dt.datetime.now(OSLO).date())]


def pris(serie, d0, time_t, minutt=0):
    """Siste kurs paa eller foer d0 klokka time_t norsk tid, hoeyst fire
    timer foer. Aldri etter maalet."""
    b = pd.Timestamp(dt.datetime(d0.year, d0.month, d0.day, time_t, minutt, tzinfo=OSLO))
    f = serie[(serie.index >= b - pd.Timedelta(hours=TOL_TIMER)) & (serie.index <= b)]
    return float(f.iloc[-1]) if len(f) else None


def mandager(df):
    """Mandagene i Hydros dagsserie, som pd.Timestamp."""
    return [d for d in df.index if d.weekday() == 0]


def vindu_m(serie, man):
    """Helgevinduet: fredag 23:00 til mandag 09:00."""
    ut = {}
    for d0 in man:
        fre = (d0 - pd.Timedelta(days=3)).date()
        a, b = pris(serie, fre, 23), pris(serie, d0.date(), 9)
        if a and b:
            ut[d0] = 100 * (b / a - 1)
    return pd.Series(ut, dtype=float)


def vindu_n(serie, man):
    """Ferskvinduet: mandag 00:00 til 09:00, altsaa bare det CME har handlet
    etter at kontrakten aapnet natt til mandag."""
    ut = {}
    for d0 in man:
        a, b = pris(serie, d0.date(), 0), pris(serie, d0.date(), 9)
        if a and b:
            ut[d0] = 100 * (b / a - 1)
    return pd.Series(ut, dtype=float)


def dagtid(serie, man):
    """09:00 til 16:00 mandag, mens Oslo er aapen. Brukes i K6."""
    ut = {}
    for d0 in man:
        a, b = pris(serie, d0.date(), 9), pris(serie, d0.date(), 16)
        if a and b:
            ut[d0] = 100 * (b / a - 1)
    return pd.Series(ut, dtype=float)


def ols(y, x, minst=20):
    d = pd.concat({"y": y, "x": x}, axis=1).dropna()
    n = len(d)
    if n < minst or d.x.std() == 0:
        return None
    b, a = np.polyfit(d.x, d.y, 1)
    rest = d.y - (a + b * d.x)
    se = math.sqrt((rest ** 2).sum() / (n - 2)) / math.sqrt(((d.x - d.x.mean()) ** 2).sum())
    return {"b": round(float(b), 4), "t": round(float(b / se), 2) if se else 0.0, "n": int(n)}


def fortegnstest(treff, n):
    return (sum(math.comb(n, k) for k in range(treff, n + 1)) / 2 ** n) if n else 1.0


def handel(L, okt, grense, uten_beste=0):
    d = pd.concat({"n": L, "o": okt}, axis=1).dropna()
    s = d[d.n.abs() >= grense]
    if len(s) < 3:
        return {"handler": int(len(s))}
    netto = (np.sign(s.n) * s.o) - KOST
    if uten_beste:
        netto = netto.sort_values()[:-uten_beste]
    tr = int(((netto + KOST) > 0).sum())
    return {"handler": int(len(netto)), "treff": tr,
            "treffrate": round(float(100 * tr / len(netto)), 1),
            "netto_snitt": round(float(netto.mean()), 3),
            "netto_median": round(float(netto.median()), 3),
            "netto_sum": round(float(netto.sum()), 1),
            "p": round(float(fortegnstest(tr, len(netto))), 4),
            "verste": round(float(netto.min()), 2),
            "beste": round(float(netto.max()), 2),
            "grense": grense}


def linje(navn, m):
    if not m.get("handler") or "treffrate" not in m:
        print(f"   {navn:34} {m.get('handler', 0)} handler, for faa til aa maale")
        return
    print(f"   {navn:34} {m['handler']:3} handler, treff {m['treffrate']:5.1f} %, "
          f"netto snitt {m['netto_snitt']:+.3f} %, median {m['netto_median']:+.3f} %, "
          f"p {m['p']:.4f}")


if __name__ == "__main__":
    print("=" * 78)
    print("MANDAGSSIGNAL FOR ALUMINIUM MOT HYDRO, VINDUET FRA FREDAG 23:00")
    print("=" * 78)
    alu, hyd = timer(ALU), aksje(HYDRO)
    man = mandager(hyd)
    print(f"   {len(alu)} timesbarer for {ALU}, "
          f"{alu.index[0]:%Y-%m-%d %H:%M} til {alu.index[-1]:%Y-%m-%d %H:%M} norsk tid")
    print(f"   {len(hyd)} dagsbarer for {HYDRO}, {len(man)} mandager")

    # Oekten regelen ville handlet: aapning til lukk paa Oslo Boers samme dag.
    okt = pd.Series({d0: 100 * (hyd.close[d0] / hyd.open[d0] - 1)
                     for d0 in man if hyd.open[d0]}, dtype=float)
    M, N, D = vindu_m(alu, man), vindu_n(alu, man), dagtid(alu, man)
    print(f"   vindu M (fredag 23:00): {M.notna().sum()} mandager med maaling")
    print(f"   vindu N (mandag 00:00): {N.notna().sum()} mandager med maaling")

    # Shanghai paa de samme mandagene, fra samleren.
    try:
        per, *_ = sina_natt(SHFE, dt.datetime.now(OSLO), "2024-07-01")
        S = pd.Series({pd.Timestamp(k): v for k, v in per.items()}, dtype=float)
        S = S[S.index.isin(man)]
    except Exception as e:
        print(f"   Shanghai: {type(e).__name__} {e}", file=sys.stderr)
        S = pd.Series(dtype=float)
    print(f"   vindu S (Shanghai):     {len(S)} mandager med maaling")
    felles = sorted(set(M.dropna().index) & set(okt.dropna().index))
    print(f"   {len(felles)} mandager med baade signal og oekt\n")

    print(f"SPENNET AV TERSKLER, VINDU M (registreres paa {REGISTRER_PAA})")
    rader = {}
    for g in TERSKLER:
        rader[g] = handel(M, okt, g)
        linje(f"M ved {g} %", rader[g])
    print()

    hoved = rader[REGISTRER_PAA]
    print(f"KONTROLLEN K5, PAA TERSKELEN {REGISTRER_PAA} FOR M OG N, GRENSEN 1,0 FOR S")
    n_m = handel(N, okt, REGISTRER_PAA)
    s_m = handel(S, okt, 1.0)
    linje("M helgevinduet", hoved)
    linje("N ferskvinduet", n_m)
    linje("S Shanghai (grense 1,0)", s_m)
    print()

    print("K3, HALVDELENE AV PERIODEN")
    halv = len(felles) // 2
    h1, h2 = felles[:halv], felles[halv:]
    a1 = handel(M[M.index.isin(h1)], okt, REGISTRER_PAA)
    a2 = handel(M[M.index.isin(h2)], okt, REGISTRER_PAA)
    if h1:
        print(f"   foerste halvdel {h1[0]:%Y-%m-%d} til {h1[-1]:%Y-%m-%d}")
    linje("   M, foerste halvdel", a1)
    if h2:
        print(f"   andre halvdel   {h2[0]:%Y-%m-%d} til {h2[-1]:%Y-%m-%d}")
    linje("   M, andre halvdel", a2)
    print()

    print("K4, UTEN DE TO BESTE HANDLENE")
    u2 = handel(M, okt, REGISTRER_PAA, uten_beste=2)
    linje("M uten de to beste", u2)
    print()

    print("K6, ER DET VARSEL ELLER SAMTIDIG BEVEGELSE?")
    raa = ols(okt, M)
    rest = None
    d6 = pd.concat({"o": okt, "m": M, "d": D}, axis=1).dropna()
    if len(d6) >= 20 and d6.d.std():
        b, a = np.polyfit(d6.d, d6.o, 1)
        rest = ols(d6.o - (a + b * d6.d), d6.m)
    print(f"   raa:            {raa}")
    print(f"   etter dagtid:   {rest}")
    print()

    print("=" * 78)
    print("MOT KRITERIENE")
    print("=" * 78)
    k1 = (hoved.get("handler", 0) >= 25
          and all(rader[g].get("netto_snitt", -9) > 0 for g in TERSKLER))
    k2 = (hoved.get("treffrate", 0) >= 60 and hoved.get("netto_snitt", -9) >= 0.35)
    k3 = (a1.get("netto_snitt", -9) > 0 and a2.get("netto_snitt", -9) > 0)
    k4 = u2.get("netto_snitt", -9) > 0
    k5 = (hoved.get("netto_snitt", -9) > n_m.get("netto_snitt", 9)
          and hoved.get("netto_snitt", -9) > s_m.get("netto_snitt", 9))
    k6 = bool(rest and rest["t"] > 2)
    dom = {"K1": bool(k1), "K2": bool(k2), "K3": bool(k3),
           "K4": bool(k4), "K5": bool(k5), "K6": bool(k6)}
    for k, v in dom.items():
        print(f"   {k}: {'ja' if v else 'NEI'}")
    bestaatt = all(dom.values())
    print(f"\n   -> {'KANDIDAT til en egen mandagsregel' if bestaatt else 'IKKE BESTAATT'}")
    print("\n   Uansett utfall: den registrerte alu-regelen fra 01.12.2026 staar")
    print("   laast og handler fire dager i uken. Et mandagsvindu som bestaar her")
    print("   er en NY regel med egen startdato og krav om 30 nye handler.")

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "laget_tz": "Europe/Oslo",
          "mandager": len(man), "mandager_med_maaling": len(felles),
          "registrer_paa": REGISTRER_PAA, "kost_pst": KOST,
          "spenn": {str(g): rader[g] for g in TERSKLER},
          "kontroll": {"M": hoved, "N": n_m, "S": s_m},
          "halvdeler": {"foerste": a1, "andre": a2},
          "uten_to_beste": u2,
          "regresjon": {"raa": raa, "etter_dagtid": rest},
          "dom": dom, "bestaatt": bool(bestaatt)}
    sti = os.path.join(ROT, "sonder", "alu_mandag.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
