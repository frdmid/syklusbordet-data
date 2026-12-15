# ---------------------------------------------------------------------------
# kontekst_indekser_d: data til challenger_indekser_d_v1 (Frodes bestilling
# 15.12.2026: «Lag en Challenger for D med 24 måneders holdetid»).
#
# Skriver serier/indekser_d.json hver uke. Fila har RÅTALLENE Challengeren
# regner D av, ikke signalet selv: regelen ligger frosset i
# challengers/indekser_d.py, som leser fila gjennom shadow-loggens les(), slik
# at versjonen den brukte står i inndata (git-blob-sha).
#
# Innhold:
#   indekser   per indeks og måned: lukk (siste sluttkurs i måneden, eller
#              siste kjente i inneværende måned) og u200 (andel av siste 52
#              uker under 200-dagers snitt, i prosent), regnet nøyaktig som
#              kapitulasjon_d.ledd. Fallet fra femårstoppen og persentilene
#              regnes i Challengeren.
#                spx   ^GSPC fra 30.12.1927 (Yahoo, period1 før 1970)
#                ndx   ^NDX fra 1985 (Yahoo)
#                oslo  Ødegaards verdivektede Oslo-indeks (ba-odegaard.no,
#                      daglige avkastninger fra 1980) til 04.03.2013, lenket
#                      til OSEBX.OL fra 05.03.2013 (som sonde_kjor_indekser_d)
#   ecy        Shillers Excess CAPE Yield per måned (ie_data.xls). Trenger
#              xlrd, som derfor er lagt i requirements.txt.
#   papirer    siste sluttkurs for SPY og QQQ (utbyttejustert, USD) og
#              OSEBX.OL (NOK), og USD/NOK (NOK=X). Challengeren lagrer dem i
#              sine ukesnapshots, og 24-månedersutfallet regnes av dem.
#
# Feiler én kilde, beholdes den delen fra forrige fil med sin gamle dato, og
# Challengeren ser at den er gammel. Datoer leses i børsens tidssone
# (_dagskurs). Kalles FØR Challengerne i shadow_challenger.kjor, så de leser
# ukens fil og ikke forrige ukes.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import time
import warnings
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from kontekst_miners import UA, _dagskurs

warnings.filterwarnings("ignore", message="Mean of empty slice")
FIL = "serier/indekser_d.json"
OSLO = ZoneInfo("Europe/Oslo")
OEDEGAARD = "https://ba-odegaard.no/financial_data/ose_asset_pricing_data/Norway_market_portfolios_daily.csv"
PAPIRER = {"SPY": "USD", "QQQ": "USD", "OSEBX.OL": "NOK"}


STENGER = {"America/New_York": (16, 0), "Europe/Oslo": (16, 20)}


def ferdige(s, tz):
    """Fjerner dagens bar hvis børsen ikke har stengt ennå (skillen tid-og-tidssoner:
    bare ferdige økter teller). Datoene i s er alt i børsens tidssone."""
    if s.empty or tz not in STENGER:
        return s
    naa = dt.datetime.now(ZoneInfo(tz))
    t, m = STENGER[tz]
    if s.index[-1].date() == naa.date() and (naa.hour, naa.minute) < (t, m):
        return s.iloc[:-1]
    return s


def gspc():
    r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC",
                     params={"period1": -1600000000, "period2": int(time.time()), "interval": "1d"},
                     headers=UA, timeout=60)
    r.raise_for_status()
    res = r.json()["chart"]["result"][0]
    if (res.get("meta") or {}).get("dataGranularity") != "1d":
        raise ValueError("ikke dagskurser")
    tz = res["meta"].get("exchangeTimezoneName") or "America/New_York"
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(tz).normalize().tz_localize(None)
    s = pd.Series(res["indicators"]["quote"][0]["close"], index=idx, dtype=float).dropna()
    return ferdige(s[~s.index.duplicated(keep="last")], "America/New_York")


def oslo():
    r = requests.get(OEDEGAARD, headers=UA, timeout=60)
    r.raise_for_status()
    o = pd.read_csv(io.StringIO(r.text))
    o.index = pd.to_datetime(o["date"].astype(str), format="%Y%m%d")
    b = ferdige(_dagskurs("OSEBX.OL"), "Europe/Oslo")
    start = b.index[0]
    vw = (1 + o["VW"][o.index <= start]).cumprod()
    vw = vw / vw.iloc[-1] * b.iloc[0]
    return pd.concat([vw[vw.index < start], b])


def ingredienser(daglig):
    """Månedsslutt og u200, som kapitulasjon_d.ledd."""
    m = daglig.resample("ME").last().dropna()
    m.index = m.index.to_period("M")
    ma = daglig.rolling(200, min_periods=120).mean()
    uke = (daglig < ma).resample("W").last().dropna().astype(float)
    a = (uke.rolling(52, min_periods=26).mean() * 100).resample("ME").last()
    a.index = a.index.to_period("M")
    a = a.reindex(m.index)
    return [{"t": str(p), "lukk": round(float(v), 6),
             "u200": None if pd.isna(x) else round(float(x), 6)}
            for p, v, x in zip(m.index, m.values, a.values)]


def ecy():
    from kontekst_indekser import hent_shiller
    innhold, url = hent_shiller()
    d = pd.read_excel(io.BytesIO(innhold), sheet_name="Data", header=None, skiprows=8).iloc[:, [0, 16]]
    d.columns = ["dato", "ECY"]
    d = d[pd.to_numeric(d["dato"], errors="coerce").notna()].apply(pd.to_numeric, errors="coerce").dropna()
    aar = np.floor(d["dato"]).astype(int)
    mnd = np.rint((d["dato"] - aar) * 100).astype(int)
    return [{"t": f"{a}-{m:02d}", "ecy": round(float(v), 8)} for a, m, v in zip(aar, mnd, d["ECY"])], url


def bygg(forrige=None, note=print):
    naa = dt.datetime.now(OSLO)
    idag = naa.date().isoformat()
    forrige = forrige or {}
    ut = {"laget": naa.strftime("%Y-%m-%d %H:%M"), "indekser": {}, "ecy": None, "papirer": {}}
    for nokkel, kilde, hent in (("spx", "^GSPC fra 1927, Yahoo", gspc),
                                ("ndx", "^NDX fra 1985, Yahoo",
                                 lambda: ferdige(_dagskurs("^NDX"), "America/New_York")),
                                ("oslo", "Ødegaard VW fra 1980 lenket til OSEBX.OL fra 05.03.2013", oslo)):
        try:
            s = hent()
            ut["indekser"][nokkel] = {"kilde": kilde, "hentet": idag, "siste_kursdato": str(s.index[-1].date()),
                                      "mnd": ingredienser(s)}
        except Exception as e:
            note(f"   indekser_d: {nokkel} feilet ({type(e).__name__}), beholder forrige")
            if (forrige.get("indekser") or {}).get(nokkel):
                ut["indekser"][nokkel] = forrige["indekser"][nokkel]
    try:
        rader, url = ecy()
        ut["ecy"] = {"kilde": url, "hentet": idag, "mnd": rader}
    except Exception as e:
        note(f"   indekser_d: ECY feilet ({type(e).__name__}), beholder forrige")
        ut["ecy"] = forrige.get("ecy")
    for tk, val in list(PAPIRER.items()) + [("NOK=X", "NOK")]:
        try:
            s = _dagskurs(tk)
            if tk != "NOK=X":   # valuta handles hele døgnet
                s = ferdige(s, "Europe/Oslo" if tk.endswith(".OL") else "America/New_York")
            ut["papirer"][tk] = {"kurs": round(float(s.iloc[-1]), 6), "kursdato": str(s.index[-1].date()),
                                 "valuta": val, "hentet": idag}
        except Exception as e:
            note(f"   indekser_d: {tk} feilet ({type(e).__name__}), beholder forrige")
            if (forrige.get("papirer") or {}).get(tk):
                ut["papirer"][tk] = forrige["papirer"][tk]
    return ut


DASH_FIL = "indekser_d.json"
DASH_FRA = "1990-01"
NAVN = {"spx": "S&P 500", "ndx": "Nasdaq-100", "oslo": "Oslo (OSEBX)"}


def dashbord(data):
    """Dokumentet marked/indekser_d til dashbordet (Frodes bestilling 15.12.2026:
    «Lag en egen graf for indeksenes D i dashbordet. Historikk fra 1990»). D
    regnes med Challengerens egen funksjon, saa grafen viser det samme tallet
    som challenger_indekser_d_v1 bruker."""
    import importlib.util
    import os
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "challengers", "indekser_d.py")
    spes = importlib.util.spec_from_file_location("challenger_indekser_d", p)
    ch = importlib.util.module_from_spec(spes)
    spes.loader.exec_module(ch)
    ecy_ok, ecy_mnd = (ch.ecy_ikke_dyrt(data["ecy"]["mnd"]) if data.get("ecy") else (None, None))
    ut = {"id": "indekser_d", "laget": data["laget"], "nivaa": ch.NIVAA, "fra": DASH_FRA,
          "challenger": ch.CID, "ecy_ikke_dyrt": ecy_ok, "ecy_mnd": ecy_mnd, "indekser": []}
    for k in ("spx", "ndx", "oslo"):
        ind = (data.get("indekser") or {}).get(k)
        if not ind:
            continue
        d, fall = ch.d_serie(ind["mnd"])
        serie = [{"t": str(p), "D": None if np.isnan(v) else round(float(v), 1)}
                 for p, v in d.items() if str(p) >= DASH_FRA]
        ut["indekser"].append({"id": k, "navn": NAVN[k], "kilde": ind["kilde"], "hentet": ind["hentet"],
                               "siste_kursdato": ind["siste_kursdato"], "mnd": str(d.index[-1]),
                               "D_naa": None if np.isnan(d.iloc[-1]) else round(float(d.iloc[-1]), 1),
                               "fall_naa": None if np.isnan(fall.iloc[-1]) else round(float(fall.iloc[-1]), 1),
                               "serie": serie})
    return ut


def _skriv(lager, sti, tekst):
    t, sha = lager.les(sti)
    if t is None:
        lager.opprett(sti, tekst)
    elif t != tekst:
        lager.erstatt(sti, tekst, sha)


def kjor(lager, note=print):
    try:
        t, _ = lager.les(FIL)
        forrige = json.loads(t) if t else None
        data = bygg(forrige, note)
        _skriv(lager, FIL, json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
        note(f"   kontekst {FIL}: skrevet")
        _skriv(lager, DASH_FIL, json.dumps(dashbord(data), ensure_ascii=False, separators=(",", ":")) + "\n")
        note(f"   kontekst {DASH_FIL}: skrevet")
    except Exception as e:
        note(f"   kontekst indekser_d feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    import os
    forrige = json.load(open(FIL, encoding="utf-8")) if os.path.exists(FIL) else None
    ut = bygg(forrige)
    with open(FIL, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ut, ensure_ascii=False, separators=(",", ":")) + "\n")
    for k, v in ut["indekser"].items():
        print(k, v["mnd"][0]["t"], "til", v["mnd"][-1]["t"], len(v["mnd"]), "mnd, siste kurs", v["siste_kursdato"])
    print("ecy", ut["ecy"]["mnd"][-1] if ut["ecy"] else None)
    print("papirer", ut["papirer"])
    print("skrevet", FIL, os.path.getsize(FIL), "byte")
    dsh = dashbord(ut)
    with open(DASH_FIL, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dsh, ensure_ascii=False, separators=(",", ":")) + "\n")
    for x in dsh["indekser"]:
        print(x["id"], x["mnd"], "D", x["D_naa"], "fall", x["fall_naa"], len(x["serie"]), "mnd fra", x["serie"][0])
    print("skrevet", DASH_FIL, os.path.getsize(DASH_FIL), "byte, ECY ikke dyrt:", dsh["ecy_ikke_dyrt"])
