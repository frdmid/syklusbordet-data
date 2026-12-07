# ---------------------------------------------------------------------------
# sonde_kjor_defensiv_kurv: faar en kurv av defensive Oslo-aksjer flows naar
# risikoappetitten faller?
#
# Frodes bestilling 07.12.2026: "Kan vi teste en kurv av defensive aksjer som
# Orkla, Kid, Europris etc. Gjensidige". Det er hypotesen hans fra tidligere i
# dag, men med en KURV i stedet for ett papir, og det er en bedre test: ett
# papir er for stoeyete til aa maale en liten felles rotasjon, og hypotesen
# handler om defensive aksjer som GRUPPE.
#
# HVA VI ALT VET, fra `sonde_kjor_leadlag_bredt.py` og
# `sonde_kjor_bredt_oppfolging.py` samme dag:
#   Orkla alene, over natten, relativt til en kurv av ekte Oslo-aksjer:
#     b +0,000 med t 0,01. Ingenting.
#   Orkla alene, 20 dagers blokker, minus OSEBX mot Nasdaq: b -0,400 med
#     t -4,69. Men betaen mot OSEBX er 0,14, og etter betajustering er
#     resten t -0,99. Altsaa: lav beta, ikke flows.
# PREDIKSJONEN FOER KJOERING er derfor at K2a bestaar og K2b faller, akkurat
# som for Orkla. Bestaar K2b med en kurv, er det NY informasjon: kurven
# gjennomsnitter bort stoeyen som kan ha skjult en liten felles effekt i ett
# papir. Faller den, er hypotesen avgjort.
#
# TO FELLER FRA I DAG, som bestemmer hvilke papirer som kan brukes:
#   1) Yahoos AAPNING for tynne Oslo-papirer er ikke til aa stole paa.
#      Bouvet har aapning lik lukk paa 41,1 prosent av dagene, Protector
#      24,5 og Napatech 16,0. De kan ikke brukes til oektmaalinger.
#      Veidekke (13,8 prosent, og 168 "oekter" over 20 prosent fra en
#      usplittjustert aapning) og Kongsberg (17,1) faller ut av
#      kontrollkurven av samme grunn.
#   2) Enkeltdager med |oekt| over 20 prosent er droppet som datafeil, og
#      antallet rapporteres per papir. Mowi har 86 slike fra 2000-tallet.
#   LUKKEKURSER er i orden for alle, saa den langsomme proeven bruker hele
#   den erklaerte listen. Den raske bruker bare de som passerer porten.
#
# KURVENE, ERKLAERT FOER MAALING og valgt paa SEKTOR, ikke paa maalt beta
# (det siste ville vaert sirkulaert naar hypotesen handler om beta):
#   DEFENSIVE: Orkla, Kid, Europris, Gjensidige (Frodes fire), pluss
#     Telenor (telekom), Mowi, Lerøy, SalMar, Austevoll (mat), Storebrand
#     (forsikring og sparing), Protector, Bouvet.
#   SYKLISKE, kontrollkurven: Hydro, Elkem, Equinor, Aker BP, Subsea 7,
#     Norske Skog.
#   Likevektet. Felles periode for alle defensive begynner 02.11.2015, da
#   Kid ble notert. En lengre utgave uten Kid og Europris rapporteres ved
#   siden av.
#
# TIDSREGLENE (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst):
#   Den langsomme proeven bruker BARE lukkekurser, 20 dagers blokker som
#   ikke overlapper. OSEBX.OL brukes bare med lukkekurser, fordi aapningen
#   der er forrige lukk (maalt i dag).
#   Den raske proeven: SPYs oekt er ferdig 22:00 norsk tid (21:00 i ukene med
#   ulik sommertid), brukt paa foerste Oslo-dag etter, funnet med
#   searchsorted. Handelen er Oslo-oekten 09:00 til lukk. Ingen paagaaende
#   oekt, ingen posisjon over natten.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  DATAPORTEN: et papir er med i den RASKE proeven bare hvis aapning
#       lik lukk forekommer paa under 12 prosent av dagene. Utelatelsene
#       listes. Dager med |oekt| over 20 prosent droppes som datafeil.
#   K2  DEN LANGSOMME PROVEN, 20 dagers blokker, bare lukkekurser:
#       a) defensiv kurv MINUS OSEBX mot Nasdaq i SAMME blokk: b negativ
#          med t under -2.
#       b) DET AVGJOERENDE: naar kurvens beta mot OSEBX er regnet bort, maa
#          RESTEN mot Nasdaq fortsatt ha t under -2. Ellers er svaret lav
#          beta, ikke flows, og hypotesen er avgjort for godt.
#       c) DEN BRUKBARE: FORRIGE blokks Nasdaq mot DENNE blokkens relative
#          avkastning. Bare denne kan brukes til noe, fordi a og b er
#          samtidige. b negativ med t under -2.
#   K3  KONTROLLKURVEN: den sykliske kurven maa ha MOTSATT fortegn paa K2a
#       og K2b. Er begge kurvene negative, er maalet i stykker, slik
#       OSEBX-oekten var i dag, og ingenting kan sluttes.
#   K4  DEN RASKE PROVEN: paa dager der forrige SPY-oekt falt mer enn ett
#       standardavvik (av treningsperioden), maa den defensive kurvens oekt
#       MINUS den sykliske kurvens oekt vaere over +0,10 prosent i snitt med
#       treffrate minst 55 prosent. Maalt relativt til den sykliske kurven,
#       ikke til OSEBX, nettopp paa grunn av artefaktet.
#   K5  KOSTNADEN, regnet ut og ikke antatt: Nordnet Gold i Norden er 39
#       kroner per side med 0,035 prosent over minstebeloepet. En kurv paa
#       ti papirer for 10 000 euro betaler minstebeloepet ti ganger. Er
#       kanten i K4 mindre enn den faktiske kostnaden, er den raske utgaven
#       doed uansett hva K4 viser, og kapitalbehovet skal staa i svaret.
#   K6  ALLOKERINGSREGELEN, bare hvis K2c bestaar: hold den defensive kurven
#       naar forrige blokks Nasdaq var negativ, ellers OSEBX. Den maa slaa
#       det aa sitte i OSEBX hele tiden, etter 0,15 prosent kostnad per
#       bytte.
#   K7  Sonden registrerer INGENTING. Champion er fryst fra 07.10.2026.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import time
from math import comb

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
KOST = 0.073
KURT_MIN_NOK, KURT_PST_SIDE, NOK_EUR = 39, 0.035, 11.5
TRENING_SLUTT = pd.Timestamp("2019-12-31")
PORT_AAPN_LIK_LUKK = 12.0
BLOKK = 20
DEFENSIVE = {"ORK.OL": "Orkla", "KID.OL": "Kid", "EPR.OL": "Europris",
             "GJF.OL": "Gjensidige", "TEL.OL": "Telenor", "MOWI.OL": "Mowi",
             "LSG.OL": "Lerøy", "SALM.OL": "SalMar", "AUSS.OL": "Austevoll",
             "STB.OL": "Storebrand", "PROT.OL": "Protector", "BOUV.OL": "Bouvet"}
SYKLISKE = {"NHY.OL": "Norsk Hydro", "ELK.OL": "Elkem", "EQNR.OL": "Equinor",
            "AKRBP.OL": "Aker BP", "SUBC.OL": "Subsea 7", "NSKOG.OL": "Norske Skog"}
LANG_UTEN = ["KID.OL", "EPR.OL"]      # for den lengre utgaven, fra 2010
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def yahoo(sym):
    for i in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={int(time.time())}&interval=1d",
                             headers=UA, timeout=60).json()["chart"]["result"][0]
            break
        except Exception:
            if i == 2:
                raise
            time.sleep(3)
    q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"open": q["open"], "close": q["close"], "v": q["volume"]},
                     index=pd.to_datetime(pd.to_datetime(r["timestamp"], unit="s",
                                                         utc=True).date)).dropna()
    d = d[d.index < pd.Timestamp(dt.datetime.now(OSLO).date())]
    return d[(d.open > 0) & (d.close > 0)]


def ols(y, X):
    X1 = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    s2 = e @ e / (len(y) - X1.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X1.T @ X1)))
    return b[1:], (b / se)[1:], e


def fortegnstest(treff, n):
    return 1.0 if n == 0 else sum(comb(n, k) for k in range(treff, n + 1)) / 2 ** n


def blokker(lukk, steg=BLOKK):
    """Ikke-overlappende avkastning over `steg` boersdager, i prosent."""
    b = lukk.iloc[::steg]
    return 100 * b.pct_change()


if __name__ == "__main__":
    print("=" * 106)
    print("DEFENSIV KURV MOT RISIKOAPPETITT. FRODES HYPOTESE, MAALT PAA EN GRUPPE")
    print("=" * 106)
    alle = {**DEFENSIVE, **SYKLISKE}
    data, port, dropp = {}, {}, {}
    for sym in alle:
        d = yahoo(sym)
        o = 100 * (d.close / d.open - 1)
        andel = 100 * float((o.abs() < 1e-9).mean())
        feil = int((o.abs() > 20).sum())
        d = d[o.abs() <= 20]
        data[sym] = d
        port[sym] = andel < PORT_AAPN_LIK_LUKK
        dropp[sym] = feil
        print(f"   {alle[sym]:13} {sym:10} {len(d):5} dager fra {d.index.min():%Y-%m-%d}, "
              f"aapning=lukk {andel:4.1f} %, {feil:3} dager droppet"
              f"{'' if port[sym] else '   UTE AV DEN RASKE PROVEN'}")
        time.sleep(0.2)
    ose, qqq, spy = yahoo("OSEBX.OL"), yahoo("QQQ"), yahoo("SPY")
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
           "porten": {s: bool(v) for s, v in port.items()},
           "droppede_dager": dropp}

    # ---- Den langsomme proeven -------------------------------------------
    print("\n" + "=" * 106)
    print(f"K2  DEN LANGSOMME PROVEN: {BLOKK} DAGERS IKKE-OVERLAPPENDE BLOKKER, BARE LUKKEKURSER")
    print("=" * 106)

    def langsom(navn, symboler, utelat=()):
        syms = [s for s in symboler if s not in utelat]
        lukk = pd.concat({s: data[s].close for s in syms}, axis=1).dropna()
        felles = pd.concat({"m": ose.close, "q": qqq.close}, axis=1).dropna()
        i = lukk.index.intersection(felles.index)
        r_k = blokker(lukk.loc[i]).mean(axis=1)
        r_m = blokker(felles.loc[i].m)
        r_q = blokker(felles.loc[i].q)
        d = pd.concat({"k": r_k, "m": r_m, "q": r_q}, axis=1).dropna()
        rel = d.k - d.m
        b1, t1, _ = ols(rel.values, d[["q"]].values)
        bb, tb, rest = ols(d.k.values, d[["m"]].values)
        b2, t2, _ = ols(rest, d[["q"]].values)
        lag = pd.concat({"r": rel, "q": d.q.shift(1)}, axis=1).dropna()
        b3, t3, _ = ols(lag.r.values, lag[["q"]].values)
        print(f"   {navn}")
        print(f"      {len(syms)} papirer, {len(d)} blokker fra {d.index.min():%Y-%m}")
        print(f"      a) minus OSEBX mot Nasdaq samme blokk:  b {b1[0]:+.3f}  t {t1[0]:+5.2f}")
        print(f"      b) beta mot OSEBX {bb[0]:+.2f}, RESTEN mot Nasdaq: b {b2[0]:+.3f}  t {t2[0]:+5.2f}")
        print(f"      c) FORRIGE blokks Nasdaq mot denne:     b {b3[0]:+.3f}  t {t3[0]:+5.2f}  ({len(lag)} blokker)")
        return {"papirer": len(syms), "blokker": len(d),
                "fra": f"{d.index.min():%Y-%m}",
                "a_b": round(float(b1[0]), 3), "a_t": round(float(t1[0]), 2),
                "beta": round(float(bb[0]), 3),
                "b_b": round(float(b2[0]), 3), "b_t": round(float(t2[0]), 2),
                "c_b": round(float(b3[0]), 3), "c_t": round(float(t3[0]), 2),
                "_d": d, "_rel": rel}

    res["k2"] = langsom("DEFENSIV KURV (alle tolv)", DEFENSIVE)
    res["k2_lang"] = langsom("DEFENSIV KURV uten Kid og Europris (lengre periode)",
                             DEFENSIVE, utelat=LANG_UTEN)
    res["k3"] = langsom("SYKLISK KONTROLLKURV", SYKLISKE)

    # ---- Den raske proeven -----------------------------------------------
    print("\n" + "=" * 106)
    print("K4  DEN RASKE PROVEN: DAGER DER FORRIGE SPY-OEKT FALT MER ENN ETT STANDARDAVVIK")
    print("=" * 106)
    spy_okt = 100 * (spy.close / spy.open - 1)

    def oekt_kurv(symboler):
        syms = [s for s in symboler if port[s]]
        return pd.concat({s: 100 * (data[s].close / data[s].open - 1)
                          for s in syms}, axis=1).mean(axis=1), syms

    d_okt, d_syms = oekt_kurv(DEFENSIVE)
    s_okt, s_syms = oekt_kurv(SYKLISKE)
    print(f"   defensive i porten: {', '.join(DEFENSIVE[s] for s in d_syms)}")
    print(f"   sykliske i porten:  {', '.join(SYKLISKE[s] for s in s_syms)}")
    datoer = d_okt.dropna().index.intersection(s_okt.dropna().index)
    sig = pd.Series(np.nan, index=datoer)
    so = spy_okt.sort_index()
    j = so.index.searchsorted(pd.DatetimeIndex(datoer), side="left") - 1
    sig[:] = [so.iloc[x] if x >= 0 else np.nan for x in j]
    df = pd.concat({"sig": sig, "d": d_okt, "s": s_okt}, axis=1).dropna()
    sd = float(df[df.index <= TRENING_SLUTT].sig.std())
    print(f"   SPYs standardavvik i treningen: {sd:.3f} %, grensen er fall under "
          f"{-sd:.2f} %")
    ned = df[df.sig <= -sd]
    rel = ned.d - ned.s
    tr = int((rel > 0).sum())
    print(f"   {len(ned)} dager, defensiv minus syklisk: snitt {rel.mean():+.3f} %, "
          f"median {rel.median():+.3f} %, treff {100*tr/len(ned):.1f} %, "
          f"p {fortegnstest(tr, len(ned)):.4f}")
    print(f"   til sammenligning, alle andre dager: snitt "
          f"{(df[df.sig > -sd].d - df[df.sig > -sd].s).mean():+.3f} %")
    res["k4"] = {"dager": len(ned), "snitt": round(float(rel.mean()), 3),
                 "median": round(float(rel.median()), 3),
                 "treffrate": round(100 * tr / len(ned), 1),
                 "p": round(float(fortegnstest(tr, len(ned))), 4),
                 "andre_dager_snitt": round(float((df[df.sig > -sd].d
                                                   - df[df.sig > -sd].s).mean()), 3),
                 "grense_pst": round(-sd, 3), "papirer": len(d_syms)}

    # ---- Kostnaden -------------------------------------------------------
    print("\n" + "=" * 106)
    print("K5  HVA KOSTER DET AA HANDLE EN KURV?")
    print("=" * 106)
    n = len(d_syms)
    for belop in (10000, 30000, 100000, 300000):
        per = belop / n
        nok = per * NOK_EUR
        kurt = max(KURT_MIN_NOK, nok * KURT_PST_SIDE / 100)
        pst = 100 * 2 * kurt / nok
        print(f"   {belop:7,} euro fordelt paa {n} papirer = {per:6,.0f} euro hver: "
              f"{kurt:5.0f} kr per side, altsaa {pst:5.3f} % tur og retur")
    kapital = n * (KURT_MIN_NOK / (KOST / 2 / 100)) / NOK_EUR
    print(f"   For at kostnaden skal komme under {KOST} % tur og retur, trengs")
    print(f"   {kapital:,.0f} euro i kurven, altsaa "
          f"{kapital/n:,.0f} euro per papir.")
    res["k5"] = {"papirer": n, "kapital_for_0073_eur": round(kapital),
                 "kost_10000_eur_pst": round(100 * 2 * max(
                     KURT_MIN_NOK, (10000 / n) * NOK_EUR * KURT_PST_SIDE / 100)
                     / ((10000 / n) * NOK_EUR), 3)}

    # ---- Dommen ----------------------------------------------------------
    print("\n" + "=" * 106)
    print("MOT KRITERIENE")
    print("=" * 106)
    k2, k3 = res["k2"], res["k3"]
    d = {"K2a": k2["a_b"] < 0 and k2["a_t"] < -2,
         "K2b": k2["b_b"] < 0 and k2["b_t"] < -2,
         "K2c": k2["c_b"] < 0 and k2["c_t"] < -2,
         "K3": k3["a_b"] > 0 and k3["b_b"] > 0,
         "K4": res["k4"]["snitt"] > 0.10 and res["k4"]["treffrate"] >= 55,
         "K5": res["k4"]["snitt"] > res["k5"]["kost_10000_eur_pst"]}
    for kk in sorted(d):
        print(f"   {kk}: {'ja' if d[kk] else 'NEI'}")
    print("\n   PREDIKSJONEN FOER KJOERING var at K2a bestaar og K2b faller, som for")
    print("   Orkla alene. Stemmer det, er hypotesen avgjort: lav beta, ikke flows.")
    res["dom"] = {kk: bool(v) for kk, v in d.items()}

    if d["K2c"]:
        print("\nK6  ALLOKERINGSREGELEN (K2c bestod, saa den regnes)")
        dd, rel2 = k2["_d"], k2["_rel"]
        v = pd.concat({"k": dd.k, "m": dd.m, "q": dd.q.shift(1)}, axis=1).dropna()
        velg_kurv = v.q < 0
        avk = np.where(velg_kurv, v.k, v.m) - 0.15 * velg_kurv.astype(float).diff().abs().fillna(0)
        print(f"   regelen: {100*np.prod(1 + avk/100)**(1/(len(v)*BLOKK/252)) - 100:+.2f} % per aar")
        print(f"   OSEBX:   {100*np.prod(1 + v.m/100)**(1/(len(v)*BLOKK/252)) - 100:+.2f} % per aar")
        res["k6"] = {"regel_aar_pst": round(float(100*np.prod(1 + avk/100)**(1/(len(v)*BLOKK/252)) - 100), 2),
                     "osebx_aar_pst": round(float(100*np.prod(1 + v.m/100)**(1/(len(v)*BLOKK/252)) - 100), 2)}
    else:
        print("\nK6 regnes ikke: K2c bestod ikke, saa det finnes ingen brukbar regel.")

    for k in ("k2", "k2_lang", "k3"):
        res[k] = {a: b for a, b in res[k].items() if not a.startswith("_")}
    ut = os.path.join(ROT, "sonder", "defensiv_kurv.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {ut}")
