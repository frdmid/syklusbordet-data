# ---------------------------------------------------------------------------
# sonde_kjor_nattsok_oslo: bredt soek etter nattsignaler for Oslo Boers
#
# Frodes spoersmaal 02.12.2026: «Er det andre aksjer paa Oslo boers som har
# korrelasjoner mot obskure ting som skjer i futures eller perpetuals natten
# foer, og som ikke er fullt tatt ut i aapningskurs, men skjer gjennom dagen?
# Gjoer et stoerre soek.»
#
# DETTE ER DATAGRAVING, og sonden er bygget for det. Med titusener av par vil
# hundrevis se gode ut ved ren tilfeldighet. Det som avgjoer er ikke om noe
# ser bra ut, men om det ser BEDRE ut enn det samme soeket gir naar
# signalene forskyves i tid, slik at enhver ekte sammenheng er brutt.
#
# TIDSSTEMPEL, rettet fra foer (se sonde_kjor_nattvindu_tid.py, samme dag):
# en timesbar merkes her med tidspunktet den SLUTTER. Vinduet slutter med
# siste kurs paa eller foer 09:00 norsk tid, og ingenting fra oekten lekker inn.
#
# UNIVERSET (bestemt foer kjoering):
#   AKSJER: alle papirer paa Euronext-listen for Oslo (Oslo Boers, Expand,
#     Growth) med median dagsomsetning minst 5 millioner kroner siste 250
#     dager. 10 000 euro er da hoeyst rundt 2 prosent av en vanlig dag.
#   FAMILIE 1, Yahoo timesbarer (730 dager): energi, metaller, korn,
#     husdyr, softs, aksjeindekser i USA og Asia, renter, valuta, krypto.
#   FAMILIE 2, Hyperliquid (HIP-3, alle boerser): perper med omsetning minst
#     1 million dollar siste doegn, ett marked per underliggende. Timesbarer
#     rekker bare rundt 208 dager tilbake, saa styrken er lav.
#   FAMILIE 3, kinesiske futures fra Sina (DCE, CZCE, SHFE, INE, GFEX,
#     CFFEX): dagsbarens aapning til lukk, fra 2018. Dagoekten slutter 15:00
#     Beijing, altsaa 08:00 norsk vintertid og 09:00 sommertid. Dagsbaren
#     begynner med nattoekten kvelden foer (21:00 Beijing) der den finnes.
#     Sommertid gjoer at slutten faller i samme sekund som Oslo aapner; det
#     er samme brist som for NOD, og den staar i svaret.
#
# VINDUER for familie 1 og 2 (begge testes, begge teller i nullfordelingen):
#   V17  forrige boersdags 17:00 til 09:00 (etter Oslo-lukk)
#   V22  forrige boersdags 22:00 til 09:00 (etter at USA har stengt, altsaa
#        det som skjer mens hele Vesten sover)
# Familie 3 har ett vindu, den kinesiske dagsbaren.
#
# HVA SOM MAALES per par (signal, aksje, vindu):
#   y = aksjens oekt, aapning til lukk, i prosent. Det er det handelen tar.
#   x = signalets nattbevegelse i prosent.
#   KONTROLL: amerikanske aksjefutures (ES=F) i samme vindu regnes bort fra
#   baade x og y. Lead-lag fra USA er allerede funnet og er ikke «obskurt»;
#   spoersmaalet er hva signalet sier UT OVER det. Familie 3 kontrolleres i
#   stedet for CSI 300-futuren (IF) i samme dagsbar, etter Elkem-funnet om
#   kinesisk risikostemning; ES=F har timesbarer bare 730 dager tilbake og
#   kan ikke brukes over 2018 til 2026. ES=F selv faller ut av familie 1 og
#   IF selv av familie 3 (de kan ikke kontrolleres for seg selv); ES=F
#   rapporteres for seg uten kontroll, som oversikt.
#   Ekstreme dager klippes til 1. og 99. persentil per serie foer maaling.
#   t = partiell korrelasjon omregnet til t-verdi.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K0  SOEKET SOM HELHET: antall par med |t| >= 3 maa ligge over 95.
#       persentil av det samme antallet i 300 forskyvninger av signalene
#       (alle signaler forskjoevet like langt, minst 20 dager, saa
#       sammenhengen mellom signalene og mellom aksjene beholdes). Faller K0,
#       finnes det ikke mer i soeket enn tilfeldigheten gir, uansett hvor
#       pent enkeltparene ser ut. Vurderes per familie.
#   K1  ENKELTPAR: |t| over 95. persentil av den HOEYESTE |t| i hele
#       familien i de samme forskyvningene. Det er testen mot at vi har
#       fisket blant titusener av par.
#   K2  Samme fortegn og |t| >= 1,5 i begge halvdeler av perioden.
#   K3  Overlever at Oslo-markedet regnes bort: aksjens oekt minus beta
#       ganger OSEBX sin oekt maa ha |t| >= 2 med samme fortegn.
#   K4  HANDELBART UTENFOR UTVALGET DER RETNINGEN BLE SATT: grense 1,5
#       standardavvik og retning fra FOERSTE halvdel; i ANDRE halvdel minst
#       10 handler og netto over null etter 0,30 prosent (kurtasje 0,073 og
#       et anslag paa spread). Lange og korte teller begge her; bare lange
#       rapporteres ved siden av.
#   Et par som bestaar K1 til K4 i en familie som bestaar K0, er en KANDIDAT.
#
# HVA SOM SKJER MED RESULTATET: ingenting registreres. En kandidat er en
# hypotese. En regel krever sin egen sonde med egne kriterier, kontroller og
# en mekanisme, og saa 30 nye handler. Mekanisme vurderes ETTER kjoering og
# merkes som det. Et funn uten mekanisme er mer sannsynlig stoey.
# Kjente par rapporteres som positive kontroller uansett utfall:
# aluminium mot Hydro (V17) og DRAM-perpen mot Nordic Semiconductor (V22).
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import re
import sys
import time
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
SINA_H = {"User-Agent": UA["User-Agent"], "Referer": "https://finance.sina.com.cn"}
MIN_OMS_NOK = 5e6
VINDUER = {"V17": 17, "V22": 22}
INN = 9
N_SKIFT, MIN_SKIFT = 300, 20
T_TELL = 3.0
GRENSE_SD, KOST, KOST_KURT, MIN_HANDLER = 1.5, 0.30, 0.073, 10
rng = np.random.default_rng(20261202)

YAHOO_SIGNALER = [
    # energi
    "CL=F", "BZ=F", "NG=F", "HO=F", "RB=F",
    # metaller
    "GC=F", "SI=F", "HG=F", "PL=F", "PA=F", "ALI=F", "HRC=F",
    # korn og oljefroe
    "ZC=F", "ZW=F", "KE=F", "ZS=F", "ZM=F", "ZL=F", "ZO=F", "ZR=F",
    # husdyr og softs
    "LE=F", "HE=F", "GF=F", "KC=F", "SB=F", "CC=F", "CT=F", "OJ=F",
    # aksjeindekser
    "ES=F", "NQ=F", "YM=F", "RTY=F", "NIY=F", "^N225", "^HSI", "^KS11", "^TWII",
    "^AXJO", "000300.SS",
    # renter
    "ZT=F", "ZF=F", "ZN=F", "ZB=F",
    # valuta
    "EURUSD=X", "USDJPY=X", "AUDUSD=X", "USDCNH=X", "NOK=X", "EURNOK=X",
    "DX-Y.NYB",
    # krypto og volatilitet
    "BTC-USD", "ETH-USD", "SOL-USD", "XRP-USD", "^VIX",
    # tynne
    "UX=F",
]
KONTROLL = "ES=F"
SINA_SIGNALER = [
    # DCE
    "I", "J", "JM", "M", "Y", "P", "C", "CS", "A", "PG", "PP", "V", "L", "EG",
    "EB", "LH", "JD",
    # CZCE
    "UR", "MA", "SA", "FG", "TA", "CF", "SR", "AP", "RM", "OI", "SF", "SM", "PF",
    "SH", "PX",
    # SHFE og INE
    "CU", "AL", "ZN", "NI", "SN", "PB", "AU", "AG", "RB", "HC", "SS", "BU", "FU",
    "RU", "SP", "AO", "BR", "SC", "EC", "LU", "NR", "BC",
    # GFEX
    "SI", "LC", "PS",
    # CFFEX
    "IF", "IH", "IC", "IM", "T", "TF", "TS",
]
KJENTE = [("F1", "V17", "ALI=F", "NHY"), ("F2", "V22", "xyz:DRAM", "NOD")]


def hent_json(url, post=None, h=UA, forsoek=4):
    for i in range(forsoek):
        try:
            if post is not None:
                r = requests.post(url, json=post, headers=h, timeout=60)
            else:
                r = requests.get(url, headers=h, timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                raise RuntimeError(r.status_code)
            return r
        except Exception:
            if i == forsoek - 1:
                return None
            time.sleep(3 * (i + 1))


# ------------------------------------------------------------------ data
def oslo_liste():
    r = requests.post("https://live.euronext.com/en/pd_es/data/stocks/download?mics=XOSL%2CMERK%2CXOAS",
                      data={"args[initialLetter]": "", "args[fe_type]": "csv",
                            "args[fe_decimal_separator]": ".", "args[fe_date_format]": "d/m/Y"},
                      headers=UA, timeout=60)
    liste = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig")), sep=";", skiprows=[1, 2, 3])
    return liste[liste["Symbol"].notna()]


def yahoo_dag(sym, omr="10y"):
    r = hent_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={omr}&interval=1d")
    try:
        d = r.json()["chart"]["result"][0]
        q = d["indicators"]["quote"][0]
        df = pd.DataFrame({"open": q["open"], "close": q["close"], "volume": q["volume"]},
                          index=pd.to_datetime(pd.to_datetime(d["timestamp"], unit="s", utc=True)
                                               .tz_convert(OSLO).date)).dropna()
        df = df[(df.open > 0) & (df.close > 0)]
        return df[~df.index.duplicated(keep="last")]
    except Exception:
        return None


def yahoo_timer(sym):
    """Sluttkurs per time, merket med tidspunktet baren SLUTTER (UTC)."""
    r = hent_json(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=730d&interval=60m")
    try:
        d = r.json()["chart"]["result"][0]
        c = d["indicators"]["quote"][0]["close"]
        s = pd.Series(c, index=pd.to_datetime(d["timestamp"], unit="s", utc=True)
                      + pd.Timedelta(hours=1)).dropna()
        s = s[s > 0]
        return s[~s.index.duplicated(keep="last")].sort_index()
    except Exception:
        return None


def hl_markeder():
    beste = {}
    dexer = [x["name"] for x in hent_json("https://api.hyperliquid.xyz/info",
                                          {"type": "perpDexs"}).json() if x]
    for dex in dexer:
        d = hent_json("https://api.hyperliquid.xyz/info", {"type": "metaAndAssetCtxs", "dex": dex}).json()
        for u, c in zip(d[0]["universe"], d[1]):
            v = float(c.get("dayNtlVlm") or 0)
            under = u["name"].split(":")[-1]
            if v >= 1e6 and (under not in beste or (beste[under][0] < v and not
                                                    beste[under][1].startswith("xyz:"))):
                if under in beste and beste[under][1].startswith("xyz:"):
                    continue
                beste[under] = (v, u["name"])
    return sorted(n for v, n in beste.values())


def hl_timer(navn):
    na = int(time.time() * 1000)
    r = hent_json("https://api.hyperliquid.xyz/info",
                  {"type": "candleSnapshot", "req": {"coin": navn, "interval": "1h",
                                                     "startTime": 0, "endTime": na}})
    try:
        d = r.json()
        s = pd.Series({pd.Timestamp(x["t"], unit="ms", tz="UTC") + pd.Timedelta(hours=1):
                       float(x["c"]) for x in d})
        return s.sort_index()
    except Exception:
        return None


def sina_dag(sym):
    u = (f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{sym}0="
         f"/InnerFuturesNewService.getDailyKLine?symbol={sym}0")
    r = hent_json(u, h=SINA_H)
    try:
        d = json.loads(re.search(r"\((\[.*\])\)", r.text, re.S).group(1))
        df = pd.DataFrame(d)
        df.index = pd.to_datetime(df.d)
        o, c = df.o.astype(float), df.c.astype(float)
        s = (100 * (c / o - 1))[(o > 0) & (c > 0)]
        return s[s.index >= "2018-01-01"]
    except Exception:
        return None


def natt(serie, datoer, ut_t):
    """Bevegelsen fra forrige boersdags ut_t til 09:00 paa dagen, norsk tid.
    Kurs = siste sluttkurs paa eller foer klokkeslettet, hoeyst 3 timer foer."""
    if serie is None or len(serie) < 50:
        return None
    idx = serie.index.as_unit("ns").asi8
    v = serie.values
    ut = np.full(len(datoer), np.nan)
    for i in range(1, len(datoer)):
        d0, d1 = datoer[i - 1], datoer[i]
        a = pd.Timestamp(dt.datetime(d0.year, d0.month, d0.day, ut_t, tzinfo=OSLO)).value
        b = pd.Timestamp(dt.datetime(d1.year, d1.month, d1.day, INN, tzinfo=OSLO)).value
        ia = np.searchsorted(idx, a, side="right") - 1
        ib = np.searchsorted(idx, b, side="right") - 1
        if ia < 0 or ib < 0 or ib <= ia:
            continue
        if a - idx[ia] > 3 * 3600e9 or b - idx[ib] > 3 * 3600e9:
            continue
        ut[i] = 100 * (v[ib] / v[ia] - 1)
    return ut


# ------------------------------------------------------------------ statistikk
def klipp(M):
    lo = np.nanpercentile(M, 1, axis=0)
    hi = np.nanpercentile(M, 99, axis=0)
    return np.clip(M, lo, hi)


def resid(M, K):
    """Regner kontrollene i K (T x k) bort fra hver kolonne i M, over de
    radene der baade kolonnen og alle kontrollene finnes."""
    ut = np.full_like(M, np.nan)
    gk = ~np.isnan(K).any(axis=1)
    for j in range(M.shape[1]):
        g = gk & ~np.isnan(M[:, j])
        if g.sum() < 30:
            continue
        A = np.column_stack([np.ones(g.sum()), K[g]])
        b, *_ = np.linalg.lstsq(A, M[g, j], rcond=None)
        ut[g, j] = M[g, j] - A @ b
    return ut


def tmatrise(X, Y, min_n):
    """Parvis korrelasjon over felles rader, som t-verdier. X: T x S, Y: T x J."""
    mx, my = ~np.isnan(X), ~np.isnan(Y)
    X0, Y0 = np.where(mx, X, 0.0), np.where(my, Y, 0.0)
    Mx, My = mx.astype(float), my.astype(float)
    n = Mx.T @ My
    sx, sy = X0.T @ My, Mx.T @ Y0
    sxx, syy = (X0 ** 2).T @ My, Mx.T @ (Y0 ** 2)
    sxy = X0.T @ Y0
    with np.errstate(invalid="ignore", divide="ignore"):
        cov = sxy - sx * sy / n
        vx, vy = sxx - sx ** 2 / n, syy - sy ** 2 / n
        r = cov / np.sqrt(vx * vy)
        t = r * np.sqrt((n - 3) / (1 - r ** 2))
    t[n < min_n] = np.nan
    return t, n


def ols_t(y, X):
    g = ~np.isnan(y) & ~np.isnan(X).any(axis=1)
    if g.sum() < 20:
        return np.nan, np.nan, int(g.sum())
    A = np.column_stack([np.ones(g.sum()), X[g]])
    b, *_ = np.linalg.lstsq(A, y[g], rcond=None)
    e = y[g] - A @ b
    s2 = (e @ e) / (len(e) - A.shape[1])
    se = np.sqrt(s2 * np.linalg.inv(A.T @ A)[1, 1])
    return float(b[1]), float(b[1] / se), int(g.sum())


# ------------------------------------------------------------------ hovedloep
def familie(navn, X_vind, kontroller_vind, Y, Yk, aksjer, signaler, min_n):
    """X_vind: {vindu: T x S}. kontroller_vind: {vindu: T x k}. Y: T x J oekter.
    Returnerer t-tabeller og nullfordelingene for K0 og K1."""
    T = Y.shape[0]
    Xr, Yr = {}, {}
    for v, X in X_vind.items():
        K = kontroller_vind[v]
        Xr[v] = resid(klipp(X), K)
        Yr[v] = resid(klipp(Y), K)
    t_ekte = {v: tmatrise(Xr[v], Yr[v], min_n) for v in Xr}
    teller = sum(int(np.nansum(np.abs(t) >= T_TELL)) for t, _ in t_ekte.values())
    maks = max(float(np.nanmax(np.abs(t))) for t, _ in t_ekte.values())
    null_tell, null_maks = [], []
    for k in rng.integers(MIN_SKIFT, T - MIN_SKIFT, N_SKIFT):
        tt, mm = 0, 0.0
        for v in Xr:
            t, _ = tmatrise(np.roll(Xr[v], int(k), axis=0), Yr[v], min_n)
            tt += int(np.nansum(np.abs(t) >= T_TELL))
            mm = max(mm, float(np.nanmax(np.abs(t))))
        null_tell.append(tt)
        null_maks.append(mm)
    return t_ekte, teller, maks, np.array(null_tell), np.array(null_maks)


def detaljer(x_raa, y_raa, gap, osebx, K, datoer):
    """K2 til K4 for ett par. x_raa og y_raa er uklippede serier (T)."""
    T = len(datoer)
    midt = datoer[0] + (datoer[-1] - datoer[0]) / 2
    h1 = np.array([d <= midt for d in datoer])
    xk, yk = klipp(x_raa[:, None])[:, 0], klipp(y_raa[:, None])[:, 0]
    Xk = np.column_stack([xk, K])
    b, t, n = ols_t(yk, Xk)
    b1, t1, n1 = ols_t(np.where(h1, yk, np.nan), Xk)
    b2, t2, n2 = ols_t(np.where(~h1, yk, np.nan), Xk)
    # K3: Oslo-markedet regnet bort fra oekten
    g = ~np.isnan(y_raa) & ~np.isnan(osebx)
    beta = np.polyfit(osebx[g], y_raa[g], 1)[0] if g.sum() > 30 else 0.0
    rm = klipp((y_raa - beta * osebx)[:, None])[:, 0]
    brm, trm, _ = ols_t(rm, Xk)
    # hvor mye tar aapningsgapet?
    bg, tg, _ = ols_t(klipp(gap[:, None])[:, 0], Xk)
    # K4: grense og retning fra foerste halvdel, handel i andre
    sd1 = np.nanstd(x_raa[h1])
    retn = np.sign(b1) if not np.isnan(b1) else 0
    sig = ~h1 & (np.abs(x_raa) >= GRENSE_SD * sd1) & ~np.isnan(y_raa)
    br = retn * np.sign(x_raa[sig]) * y_raa[sig]
    lange = sig & (retn * np.sign(x_raa) > 0)
    hel = (np.abs(x_raa) >= GRENSE_SD * np.nanstd(x_raa)) & ~np.isnan(y_raa)
    br_hel = np.sign(b) * np.sign(x_raa[hel]) * y_raa[hel]
    return {
        "b": round(b, 4), "t": round(t, 2), "n": n,
        "t_h1": round(t1, 2), "t_h2": round(t2, 2), "n_h1": n1, "n_h2": n2,
        "t_rm": round(trm, 2), "b_gap": round(bg, 4), "t_gap": round(tg, 2),
        "andel_okt": round(b / (b + bg), 2) if abs(b + bg) > 1e-9 and np.sign(b) == np.sign(b + bg) else None,
        "grense_pst": round(GRENSE_SD * sd1, 2),
        "h2_handler": int(sig.sum()),
        "h2_treff": round(100 * float((br > 0).mean()), 1) if sig.sum() else None,
        "h2_netto": round(float(br.mean() - KOST), 3) if sig.sum() else None,
        "h2_lange": int(lange.sum()),
        "h2_lange_netto": round(float(y_raa[lange].mean() * retn - KOST), 3) if lange.sum() else None,
        "hel_handler": int(hel.sum()),
        "hel_treff": round(100 * float((br_hel > 0).mean()), 1) if hel.sum() else None,
        "hel_netto_kurt": round(float(br_hel.mean() - KOST_KURT), 3) if hel.sum() else None,
    }


if __name__ == "__main__":
    t0 = time.time()
    print("=" * 100)
    print("BREDT SOEK: NATTSIGNALER FOR OSLO BOERS")
    print("=" * 100)

    # --- aksjene
    liste = oslo_liste()
    print(f"\n1. AKSJER: {len(liste)} papirer paa Euronext-listen for Oslo")
    kurs, navn = {}, {}
    for _, rad in liste.iterrows():
        sym = str(rad["Symbol"]).strip()
        df = yahoo_dag(sym.replace(" ", "-") + ".OL")
        time.sleep(0.15)
        if df is None or len(df) < 250:
            continue
        siste = df.iloc[-250:]
        fx = {"USD": 11.0, "EUR": 11.7}.get(str(rad.get("Currency")), 1.0)
        oms = float((siste.volume * siste.close).median()) * fx
        if oms >= MIN_OMS_NOK:
            kurs[sym], navn[sym] = df, str(rad["Name"])
    osebx = yahoo_dag("OSEBX.OL")
    idag = pd.Timestamp(dt.datetime.now(OSLO).date())
    kal = osebx.index[osebx.index < idag]
    print(f"   {len(kurs)} papirer med median omsetning minst {MIN_OMS_NOK / 1e6:.0f} mill. kroner")

    def oekt_matrise(datoer):
        okt = pd.DataFrame({s: 100 * (d.close / d.open - 1) for s, d in kurs.items()}).reindex(datoer)
        gap = pd.DataFrame({s: 100 * (d.open / d.close.shift(1) - 1) for s, d in kurs.items()}).reindex(datoer)
        okt = okt.mask(okt.abs() > 40)
        gap = gap.mask(gap.abs() > 40)
        ob = (100 * (osebx.close / osebx.open - 1)).reindex(datoer).values
        return okt, gap, ob

    resultat = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
                "aksjer": len(kurs), "familier": {}}
    alle_par = []

    def kjoer_familie(fnavn, datoer, X_vind, K_vind, signaler, min_n, ekstra_info):
        okt, gap, ob = oekt_matrise(datoer)
        aksjer = list(okt.columns)
        Y = okt.values
        print(f"\n   {len(datoer)} boersdager fra {datoer[0]:%d.%m.%Y}, {len(signaler)} signaler, "
              f"{len(aksjer)} aksjer, vinduer {', '.join(X_vind)}")
        t_ekte, teller, maks, null_tell, null_maks = familie(
            fnavn, X_vind, K_vind, Y, None, aksjer, signaler, min_n)
        n_par = sum(int(np.sum(~np.isnan(t))) for t, _ in t_ekte.values())
        k0_grense = float(np.percentile(null_tell, 95))
        k1_grense = float(np.percentile(null_maks, 95))
        k0 = teller > k0_grense
        print(f"   {n_par} par testet")
        print(f"   K0 par med |t| >= {T_TELL}: {teller}, tilfeldigheten gir {np.mean(null_tell):.1f} "
              f"i snitt og {k0_grense:.0f} i 95. persentil  ->  {'BESTAATT' if k0 else 'FALT'}")
        print(f"   K1 grense for enkeltpar: |t| > {k1_grense:.2f} (hoeyeste i soeket: {maks:.2f})")
        fam = {"dager": len(datoer), "fra": str(datoer[0].date()), "signaler": len(signaler),
               "aksjer": len(aksjer), "par": n_par, "k0_antall": teller,
               "k0_null_snitt": round(float(np.mean(null_tell)), 1),
               "k0_null_95": k0_grense, "k0": bool(k0), "k1_grense": round(k1_grense, 2),
               "maks_t": round(maks, 2), "topp": [], "kandidater": [], "kjente": []}
        # topp 25 og alle over K1 faar detaljer
        rader = []
        for v, (t, n) in t_ekte.items():
            for i, s in enumerate(signaler):
                for j, a in enumerate(aksjer):
                    if not np.isnan(t[i, j]):
                        rader.append((abs(t[i, j]), v, s, a, float(t[i, j]), int(n[i, j])))
        rader.sort(reverse=True)
        for r in rader:
            if r[0] >= 2.5:
                alle_par.append({"familie": fnavn, "vindu": r[1], "signal": r[2], "aksje": r[3],
                                 "t": round(r[4], 2), "n": r[5]})
        hvem = rader[:25] + [r for r in rader if (fnavn, r[1], r[2], r[3]) in
                             {(f, v, s, a) for f, v, s, a in KJENTE}]
        for _, v, s, a, tv, nn in hvem:
            i, j = signaler.index(s), aksjer.index(a)
            det = detaljer(X_vind[v][:, i], Y[:, j], gap[a].values, ob, K_vind[v],
                           list(datoer))
            k1 = abs(tv) > k1_grense
            k2 = (np.sign(det["t_h1"]) == np.sign(tv) == np.sign(det["t_h2"])
                  and abs(det["t_h1"]) >= 1.5 and abs(det["t_h2"]) >= 1.5)
            k3 = abs(det["t_rm"]) >= 2 and np.sign(det["t_rm"]) == np.sign(tv)
            k4 = (det["h2_handler"] >= MIN_HANDLER and det["h2_netto"] is not None
                  and det["h2_netto"] > 0)
            post = {"vindu": v, "signal": s, "aksje": a, "navn": navn.get(a, a),
                    "t_partiell": round(tv, 2), "n": nn, **det,
                    "k1": bool(k1), "k2": bool(k2), "k3": bool(k3), "k4": bool(k4),
                    "kandidat": bool(k0 and k1 and k2 and k3 and k4)}
            if (fnavn, v, s, a) in {(f, vv, ss, aa) for f, vv, ss, aa in KJENTE}:
                post["rang"] = next(k for k, r in enumerate(rader) if r[1:4] == (v, s, a)) + 1
                fam["kjente"].append(post)
            if len(fam["topp"]) < 25 and post not in fam["kjente"]:
                fam["topp"].append(post)
            if post["kandidat"]:
                fam["kandidater"].append(post)
        print(f"\n   {'vindu':5} {'signal':12} {'aksje':8} {'t':>6} {'n':>5} {'t_h1':>6} {'t_h2':>6} "
              f"{'t_rm':>6} {'andel':>6} {'h2 hdl':>6} {'h2 netto':>9}  K1 K2 K3 K4")
        for p in fam["topp"]:
            print(f"   {p['vindu']:5} {p['signal'][:12]:12} {p['aksje'][:8]:8} {p['t_partiell']:+6.2f} "
                  f"{p['n']:5} {p['t_h1']:+6.2f} {p['t_h2']:+6.2f} {p['t_rm']:+6.2f} "
                  f"{(p['andel_okt'] if p['andel_okt'] is not None else float('nan')):6.2f} "
                  f"{p['h2_handler']:6} {(p['h2_netto'] if p['h2_netto'] is not None else float('nan')):+8.3f}%"
                  f"  {'ja' if p['k1'] else '- '} {'ja' if p['k2'] else '- '} "
                  f"{'ja' if p['k3'] else '- '} {'ja' if p['k4'] else '- '}")
        for p in fam["kjente"]:
            print(f"   KJENT PAR {p['signal']} mot {p['aksje']} ({p['vindu']}): t {p['t_partiell']:+.2f}, "
                  f"rang {p['rang']} av {len(rader)}, t_h1 {p['t_h1']:+.2f}, t_h2 {p['t_h2']:+.2f}, "
                  f"andel i oekten {p['andel_okt']}")
        print(f"   KANDIDATER: {len(fam['kandidater'])}")
        fam.update(ekstra_info)
        resultat["familier"][fnavn] = fam

    # --- familie 1
    print("\n2. FAMILIE 1: Yahoo timesbarer")
    kal1 = kal[kal >= idag - pd.Timedelta(days=725)]
    d1 = list(kal1)
    es = yahoo_timer(KONTROLL)
    serier, mangler = {}, []
    for s in YAHOO_SIGNALER:
        ser = es if s == KONTROLL else yahoo_timer(s)
        time.sleep(0.2)
        if ser is None or len(ser) < 500:
            mangler.append(s)
            continue
        serier[s] = ser
    # ES=F er kontrollen og kan ikke kontrolleres for seg selv; den holdes
    # utenfor rutenettet (rettet 02.12.2026 etter foerste kjoering: kolonnen
    # sto igjen, og restleddet ble bare forskjellen mellom klippet og uklippet
    # ES, altsaa stoey fra de ekstreme dagene). Den maales for seg under.
    sig1 = [s for s in serier if s != KONTROLL]
    print(f"   {len(sig1)} signaler med data" + (f"; uten: {', '.join(mangler)}" if mangler else ""))
    X1, K1 = {}, {}
    for v, ut_t in VINDUER.items():
        cols = []
        for s in sig1:
            x = natt(serier[s], d1, ut_t)
            cols.append(x)
        X1[v] = np.column_stack(cols)
        K1[v] = natt(es, d1, ut_t)[:, None]
    kjoer_familie("F1", kal1, X1, K1, sig1, 150, {"uten_data": mangler})
    # ES mot aksjene uten kontroll, for oversikt (lead-lag fra USA er kjent)
    okt1 = pd.DataFrame({s: 100 * (d.close / d.open - 1) for s, d in kurs.items()}).reindex(kal1)
    for v in X1:
        t_es, _ = tmatrise(klipp(K1[v]), klipp(okt1.mask(okt1.abs() > 40).values), 150)
        resultat["familier"]["F1"][f"es_uten_kontroll_{v}"] = {
            "median_t": round(float(np.nanmedian(t_es)), 2),
            "andel_t_over_2": round(float(np.nanmean(t_es > 2)), 3)}
        print(f"   ES=F uten kontroll ({v}): median t {np.nanmedian(t_es):+.2f}, "
              f"andel aksjer med t > 2: {np.nanmean(t_es > 2):.0%}")

    # --- familie 2
    print("\n3. FAMILIE 2: Hyperliquid-perper")
    mk = hl_markeder()
    hls = {}
    for m in mk:
        s = hl_timer(m)
        time.sleep(0.3)
        if s is not None and len(s) >= 24 * 90:
            hls[m] = s
    fra2 = min(min(s.index) for s in hls.values())
    kal2 = kal[(kal >= pd.Timestamp(fra2.tz_convert(OSLO).date()))]
    d2 = list(kal2)
    sig2 = list(hls)
    print(f"   {len(mk)} markeder over 1 mill. dollar, {len(sig2)} med minst 90 dager timesbarer")
    X2, K2 = {}, {}
    for v, ut_t in VINDUER.items():
        X2[v] = np.column_stack([natt(hls[s], d2, ut_t) for s in sig2])
        K2[v] = natt(es, d2, ut_t)[:, None]
    kjoer_familie("F2", kal2, X2, K2, sig2, 80, {"markeder": sig2})

    # --- familie 3
    print("\n4. FAMILIE 3: kinesiske futures (Sina), dagsbarens aapning til lukk")
    kal3 = kal[kal >= "2018-01-02"]
    d3 = list(kal3)
    sina, mangler3 = {}, []
    for s in SINA_SIGNALER:
        x = sina_dag(s)
        time.sleep(0.3)
        if x is None or len(x) < 250:
            mangler3.append(s)
            continue
        sina[s] = x
    sig3 = [s for s in sina if s != "IF"]  # IF er kontrollen, se ES=F over
    print(f"   {len(sig3)} kontrakter med data" + (f"; uten: {', '.join(mangler3)}" if mangler3 else ""))
    X3 = {"KINA": np.column_stack([sina[s].reindex(kal3).values for s in sig3])}
    if_ = sina["IF"].reindex(kal3).values
    K3 = {"KINA": if_[:, None]}
    # IF selv kan ikke kontrolleres for seg selv; den kolonnen blir null og faller ut.
    kjoer_familie("F3", kal3, X3, K3, sig3, 400, {"uten_data": mangler3,
                  "kontroll": "CSI 300-futuren IF i samme dagsbar (ES finnes bare 730 dager)"})

    resultat["sekunder"] = round(time.time() - t0)
    sti = os.path.join(ROT, "sonder", "nattsok_oslo.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(resultat, f, ensure_ascii=False, indent=1, default=str)
    pd.DataFrame(alle_par).to_csv(os.path.join(ROT, "sonder", "nattsok_oslo_par.csv.gz"),
                                  index=False, compression="gzip")
    print(f"\nLagret sonder/nattsok_oslo.json og sonder/nattsok_oslo_par.csv.gz "
          f"({len(alle_par)} par med |t| >= 2,5). {resultat['sekunder']} sekunder.")
