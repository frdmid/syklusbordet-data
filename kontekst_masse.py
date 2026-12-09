# ---------------------------------------------------------------------------
# kontekst_masse: feltet «Tremasse» på dashbordet (Frodes bestilling
# 09.12.2026, «Bygg masse som kontekstmodul»). Observasjon, ikke flagg, og
# ikke shadow-data.
#
# HVORFOR EN KONTEKSTMODUL: masse ble først bygget i bordets prisskript,
# instrumentlista og kapitulasjon D den 08.12.2026, og alle tre er blant
# Championens 16 frosne kodefiler. Det ble tilbakestilt samme dag. Denne
# modulen er bygget som gullgruvene: den skriver masse.json i ROTEN og ikke i
# segments/, så Championens skript (shadow_oos, endringer, helse, flagglogg)
# aldri ser den, og den er ikke med i noen frossen fil.
#
# Skriver masse.json i samme format som et segment, slik at dashbordet viser
# det som et vanlig panel (samlingen segments, dokument «masse»).
# dashbord/bygg.py tar den med i data.json, og onsdagsrutinen kopierer den
# derfra som alle andre segmenter.
#
# Innhold:
#   SERIEN    produsentprisen for tremasse, BLS WPU0911 via FRED, månedlig
#             fra 1926, deflatert med bordets KPI-kopi (cpi_kopi.csv i repoet),
#             altså samme deflator som resten av bordet. FRED henger på
#             nettleseragenter og på egne agentnavn, men svarer på standard-
#             agenten til requests (målt 08.12.2026). Ingen kontaktadresse
#             sendes.
#   A, Ad, Ar samme formler som bordet, på log(realpris). Importert fra
#             kontekst_miners, som har dem kopiert fra prisskriptet, slik at
#             det finnes én kopi og ikke to.
#   FLAGG     ingen. Bunnregelen (rå og detrendet A over 80) er testet på
#             spotpriser, ikke på en produsentpris som kommer rundt tre
#             måneder etter markedet, og Championen er fryst fra 07.10.2026.
#             Sonden sonde_kjor_masse_signal (08.12.2026) fant at bordets
#             standardregel så best ut beskrivende, men anbefalte ingen nivå
#             etter kriteriene. Et flagg må eventuelt inn som Challenger.
#   PAPIRENE  Suzano, UPM og Stora Enso, valgt mot SHFE-cellulose i Shanghai
#             (r 0,40 til 0,41, rm 0,37 til 0,40, 96 måneder; sonde_kjor_
#             nye_segmenter_diagnose). Mot produsentprisen lå de på null, fordi
#             den kommer etter markedet. SCA (rm 0,27) og Norske Skog (0,04)
#             er utenfor.
#   D         samme formel som kapitulasjon D (importert fra kontekst_miners):
#             to deler medianen av papirene og én del skogfondet WOOD.
#   C         ukjent. UPM og Stora Enso er ikke hos SEC, og Suzano leverer
#             20-F etter IFRS. Porten må leses manuelt av Cowork.
#
# Kalles hver uke fra shadow_challenger.kjor, etter kontekst_miners og før
# dashbord/bygg. Feiler den, står forrige masse.json urørt, og bygg-steget
# bærer forrige ukes dokument videre.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json

import numpy as np
import pandas as pd
import requests

from signaler import trend
from kontekst_miners import _expanding_pct, _detrend, _rolling, _bands, _dagskurs, _d, _r

FIL = "masse.json"
FRED_SERIE = "WPU0911"
VIS_MND = 180
TEMA = ("WOOD", "iShares Global Timber & Forestry")
PAPIRER = [
    ("SUZ", "NYSE", "Suzano",
     "r 0,40  rm 0,37 mot SHFE-cellulose. Verdens største produsent av salgsmasse, eukalyptus fra Brasil. Renest i segmentet."),
    ("UPM.HE", "Helsinki", "UPM-Kymmene",
     "r 0,41  rm 0,38 mot SHFE-cellulose. Masse, papir, energi og etiketter, men følger massen like godt som Suzano."),
    ("STERV.HE", "Helsinki", "Stora Enso",
     "r 0,41  rm 0,40 mot SHFE-cellulose. Masse, emballasje og trelast. Høyest rm i segmentet til tross for blandet drift."),
]
MERKNAD = (
    "Observasjon, ikke flagg. Verdien er den amerikanske produsentprisen for tremasse (BLS), "
    "deflatert slik som resten av bordet. Det er kontraktspriser som kommer rundt tre måneder etter "
    "markedet, så A viser nivået med etterslep. Papirene er valgt mot SHFE-cellulose i Shanghai, "
    "som er en markedspris: mot den har Suzano, UPM og Stora Enso korrelasjon rundt 0,40, mot "
    "produsentprisen nesten null.")
OBS_GRUNN = (
    "Masse har ikke flagg. Bunnregelen er testet på spotpriser, ikke på en produsentpris som kommer "
    "tre måneder etter markedet, og Championen er fryst fra 07.10.2026. Sonden 08.12.2026 fant at "
    "bordets standardregel (A og Ad over 80, 24 måneder) så best ut, men anbefalte ingen nivå. A "
    "vises som informasjon.")


def hent_fred(sid):
    """Månedlig serie fra FRED. Standardagenten til requests, ingen kontaktadresse."""
    r = requests.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", timeout=60)
    r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text))
    d.columns = ["t", "v"]
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d = d.dropna()
    return pd.Series(d["v"].values, index=pd.PeriodIndex(d["t"].astype(str).str[:7], freq="M"))


def les_kpi(tekst):
    k = pd.read_csv(io.StringIO(tekst))
    return pd.Series(pd.to_numeric(k["kpi"], errors="coerce").values,
                     index=pd.PeriodIndex(k["mnd"].astype(str), freq="M")).dropna()


def beregn(nom, kpi, idag=None, note=print):
    nom = nom.dropna().sort_index()
    real = (nom * (kpi.iloc[-1] / kpi.reindex(nom.index).ffill())).dropna()
    nom = nom.reindex(real.index)
    lv = np.log(real.values)
    A = (1 - _expanding_pct(lv)) * 100
    Ad, Ar = _detrend(lv), _rolling(lv)
    bands = _bands(real.values)
    serie_ut = []
    for i in range(max(0, len(real) - VIS_MND), len(real)):
        serie_ut.append({"t": str(real.index[i]), "nom": round(float(nom.iloc[i]), 4),
                         "real": round(float(real.iloc[i]), 4),
                         **{f"p{q}": _r(bands[q][i], 4) for q in bands},
                         "A": _r(A[i]), "Ad": _r(Ad[i]), "Ar": _r(Ar[i]),
                         "flagg": False, "oppsikt": False})
    tr = trend(serie_ut)
    b, _ = np.polyfit(np.arange(len(lv)), lv, 1)

    instr, dverdier = [], []
    for tk, bors, navn, kom in PAPIRER:
        rad = {"ticker": tk, "bors": bors, "navn": navn, "type": "aksje", "kommentar": kom,
               "omvendt": False, "handlbar": True, "D": None, "fall_pst": None}
        try:
            r = _d(_dagskurs(tk))
            if r:
                rad["D"], rad["fall_pst"] = r
                dverdier.append(r[0])
        except Exception as e:
            note(f"   masse: {tk} uten D ({type(e).__name__})")
        instr.append(rad)
    tema_d = None
    try:
        r = _d(_dagskurs(TEMA[0]))
        tema_d = r[0] if r else None
    except Exception as e:
        note(f"   masse: {TEMA[0]} uten D ({type(e).__name__})")
    med = float(np.median(dverdier)) if dverdier else None
    if med is None:
        Dseg = tema_d
    else:
        Dseg = round(med, 1) if tema_d is None else round((med * 2 + tema_d) / 3, 1)

    siste = serie_ut[-1]
    return {
        "id": "masse", "name": "Tremasse", "group": "Skog", "unit": "indeks 1982=100",
        "status": "live", "laget": str(idag or dt.datetime.now(dt.timezone.utc).date()),
        "note": MERKNAD,
        "source": f"BLS produsentprisindeks {FRED_SERIE} via FRED",
        "source_url": f"https://fred.stlouisfed.org/series/{FRED_SERIE}",
        "hist_start": str(real.index[0]), "last_obs": siste["t"],
        "last_nom": siste["nom"], "last_real": siste["real"],
        "trend_pst_aar": _r(100 * (np.exp(b * 12) - 1), 2),
        "scores": {"A": siste["A"], "Ad": siste["Ad"], "Ar": siste["Ar"], "flagg": False, "oppsikt": False,
                   "A2": None, "B": None, "D": Dseg, "S": None, "gate": "ukjent", "months_in_zone": 0,
                   "observasjon": True, "observasjon_grunn": OBS_GRUNN},
        "observasjon_grunn": OBS_GRUNN,
        "series": serie_ut, "trend": tr,
        "instrumenter": instr,
        "d_detalj": {"D_aksjer": _r(med) if med is not None else None, "tema": TEMA[0],
                     "tema_D": tema_d, "tema_navn": TEMA[1], "n": len(dverdier),
                     "spredning": [min(dverdier), max(dverdier)] if dverdier else None},
        "gate_detalj": {"aapne": 0, "malte": 0,
                        "merknad": "Porten C er ikke målt: papirene må leses manuelt (Cowork)."},
    }


def kjor(lager, note=print):
    try:
        kpi = les_kpi(lager.les("cpi_kopi.csv")[0])
        tekst = json.dumps(beregn(hent_fred(FRED_SERIE), kpi, note=note),
                           ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(FIL)
        if t is None:
            lager.opprett(FIL, tekst)
        elif t != tekst:
            lager.erstatt(FIL, tekst, sha)
        note(f"   kontekst {FIL}: skrevet")
    except Exception as e:
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    ut = beregn(hent_fred(FRED_SERIE), les_kpi(open("cpi_kopi.csv", encoding="utf-8").read()))
    print(json.dumps({k: v for k, v in ut.items() if k != "series"}, ensure_ascii=False, indent=1)[:3000])
