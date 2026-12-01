# ---------------------------------------------------------------------------
# sonde_kjor_leadlag_norden: repriser tynne nordiske aksjer seg langsomt?
#
# Frodes bestilling 01.12.2026, etter at AQ-moensteret dukket opp: AQ gapper
# nesten ikke paa nattnyheten (0,42 % i median) men driver gjennom dagen,
# mens DRAM.DE gjoer det motsatte. Hypotesen er at dette ikke handler om
# minne i det hele tatt, men om hvor godt fulgt et papir er.
#
# TRE VALG SOM SKILLER DENNE SONDEN FRA ALT VI HAR GJORT FOER:
#
# 1. SIGNALET ER IKKE PERPEN. Hyperliquids candles rekker 145 dager, og alt
#    vi har maalt ligger derfor i ETT regime, en minneboom og et krakk. Den
#    egentlige ledende informasjonen er GAARSDAGENS AMERIKANSKE OEKT, som
#    stenger 22:00 norsk tid, lenge foer Norden aapner 09:00. Den har fem aar
#    med historikk. Perpen var en bekvemmelighet, ikke signalet.
#
# 2. TESTEN ER ET TVERRSNITT, ikke en jakt paa det beste navnet. Paastanden
#    er at responsen fordeler seg ulikt mellom GAPET og OEKTEN avhengig av
#    hvor tynt papiret er. Det er en strukturell paastand, og den avhenger
#    ikke av hvilke navn som tilfeldigvis kom med, saa lenge universet
#    spenner over stoerrelsene. Her spenner det fra 234 millioner til 46 000
#    euro i dagsomsetning, altsaa fire stoerrelsesordener.
#
# 3. DEN KAN TESTES I TO PERIODER. Fem aar deles paa midten, og funnet maa
#    holde i begge. Det er innvendingen jeg har hatt mot alt annet paa
#    bordet, og her kan den faktisk besvares.
#
# MAALINGENE, per papir:
#   gap_t   = aapning_t / lukk_{t-1} - 1      (det som er priset inn ved aapning)
#   oekt_t  = lukk_t / aapning_t - 1          (det som kommer gjennom dagen)
#   lead    = gaarsdagens amerikanske oekt
#   b_gap, b_oekt = helning i hver sin regresjon mot lead
#   andel_oekt = b_oekt / (b_gap + b_oekt)
# Andelen er bare meningsfull naar den samlede responsen faktisk finnes, saa
# den regnes BARE for papirer der t-verdien til (b_gap + b_oekt) er over 2.
# De andre rapporteres, men holdes utenfor tverrsnittsregresjonen.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Tverrsnittet: helningen av andel_oekt mot log(omsetning) maa vaere
#       NEGATIV med p under 0,05. Altsaa: jo tynnere papir, jo mer av
#       responsen kommer i oekten i stedet for gapet.
#   K2  Tynneste tredjedel maa ha positiv b_oekt i snitt, og hoeyere enn
#       tykkeste tredjedel.
#   K3  Funnet maa holde i BEGGE halvdeler av femaarsperioden, med samme
#       fortegn paa tverrsnittshelningen.
#   K4  Ikke baaret av faa navn: ta vekk de fem med mest ekstrem andel_oekt,
#       og K1 maa fortsatt holde.
#
# HVA SOM SKJER MED RESULTATET: ingenting registreres. Dette er grunnlag for
# en eventuell ny undersoekelse, ikke en regel. De tre registrerte reglene
# staar uroert.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import time

import numpy as np
import pandas as pd
import requests
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
LEAD_BRED, LEAD_SEMI = "SPY", "SMH"
# Omtrentlige kurser, bare for aa gjoere omsetningen sammenlignbar paa tvers
# av boerser. Presisjonen betyr ingenting for en sortering paa stoerrelse.
VALUTA = {"OL": 10.69, "ST": 10.90, "HE": 1.0, "CO": 7.46}
UNIVERS = """EQNR.OL DNB.OL TEL.OL NHY.OL MOWI.OL YAR.OL ORK.OL AKRBP.OL KOG.OL TOM.OL NOD.OL
SCATC.OL ATEA.OL NEL.OL NAPA.OL ELABS.OL ENSU.OL BOUV.OL KIT.OL AKSO.OL SUBC.OL FRO.OL SALM.OL
ERIC-B.ST VOLV-B.ST HM-B.ST ATCO-A.ST SAND.ST SEB-A.ST INVE-B.ST HEXA-B.ST ASSA-B.ST EVO.ST
SKF-B.ST AQ.ST NOTE.ST HANZA.ST MYCR.ST SIVE.ST TOBII.ST NCAB.ST XANO-B.ST BEIA-B.ST ADDT-B.ST
INSTAL.ST LAGR-B.ST NOKIA.HE NESTE.HE UPM.HE FORTUM.HE KNEBV.HE SAMPO.HE TIETO.HE
NOVO-B.CO DSV.CO VWS.CO CARL-B.CO GN.CO NETC.CO""".split()


def betaer(gap, okt, L, fra=None, til=None):
    """b_gap, b_okt og andelen av responsen som kommer i oekten. Med fra og
    til regnes det paa en delperiode, slik K3 krever. Hver serie filtrerer
    paa SIN EGEN indeks: boerskalendrene er ikke like lange."""
    def snitt(s):
        if fra is not None:
            s = s[s.index >= fra]
        if til is not None:
            s = s[s.index < til]
        return s
    g_, o_, L_ = snitt(gap), snitt(okt), snitt(L)
    g, o = ols(g_, L_), ols(o_, L_)
    if not g or not o:
        return None
    tot = g["b"] + o["b"]
    t_tot = (g["t"] + o["t"]) / 2
    return {"b_gap": round(g["b"], 3), "t_gap": round(g["t"], 2),
            "b_okt": round(o["b"], 3), "t_okt": round(o["t"], 2),
            "b_tot": round(tot, 3),
            "andel_okt": round(o["b"] / tot, 3) if tot > 0.05 and abs(t_tot) > 2 else None}


def hent(sym, aar=5):
    for forsok in range(3):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?range={aar}y&interval=1d", headers=UA, timeout=45).json()
            d = r["chart"]["result"][0]
            q = d["indicators"]["quote"][0]
            df = pd.DataFrame({"open": q["open"], "close": q["close"], "volume": q["volume"]},
                              index=pd.to_datetime(pd.to_datetime(d["timestamp"], unit="s",
                                                                  utc=True).date)).dropna()
            return df[~df.index.duplicated(keep="last")]
        except Exception:
            if forsok == 2:
                return None
            time.sleep(3 * (forsok + 1))


def ols(y, x, minst=100):
    """Helning, t-verdi og antall. Enkel regresjon med konstantledd.
    `minst` er ulik for tidsserier (mange punkter) og tverrsnitt (faa)."""
    d = pd.concat({"y": y, "x": x}, axis=1).dropna()
    n = len(d)
    if n < minst or d.x.std() == 0:
        return None
    b, a = np.polyfit(d.x, d.y, 1)
    rest = d.y - (a + b * d.x)
    se = math.sqrt((rest ** 2).sum() / (n - 2)) / math.sqrt(((d.x - d.x.mean()) ** 2).sum())
    return {"b": float(b), "t": float(b / se) if se else 0.0, "n": int(n)}


def tverrsnitt(rader, merke=""):
    """Helningen av andel_oekt mot log(omsetning), paa tvers av papirer."""
    d = [r for r in rader if r.get("andel_oekt") is not None]
    if len(d) < 10:
        print(f"   {merke}for faa papirer med maalbar respons ({len(d)})")
        return None
    x = pd.Series([math.log10(r["oms_eur"]) for r in d])
    y = pd.Series([r["andel_oekt"] for r in d])
    res = ols(y, x, minst=10)
    if res:
        # p-verdi fra t, normaltilnaerming. Med 30 til 50 punkter er den god nok.
        from math import erfc
        p = erfc(abs(res["t"]) / math.sqrt(2))
        res["p"] = float(p)
        print(f"   {merke}{len(d)} papirer: helning {res['b']:+.3f} per tierpotens "
              f"omsetning, t {res['t']:+.2f}, p {p:.4f}")
    return res


if __name__ == "__main__":
    print("=" * 98)
    print("REPRISER TYNNE NORDISKE AKSJER SEG LANGSOMT? LEAD-LAG PAA 59 PAPIRER")
    print("=" * 98)
    lead = {}
    for s in (LEAD_BRED, LEAD_SEMI):
        df = hent(s)
        if df is None:
            raise SystemExit(f"fikk ikke {s}")
        # Gaarsdagens amerikanske oekt, altsaa lukk mot aapning samme dag.
        lead[s] = (100 * (df.close / df.open - 1)).shift(1)
        print(f"   lead {s}: {len(df)} dager, {df.index[0].date()} til {df.index[-1].date()}")

    rader, mangler = [], []
    for s in UNIVERS:
        df = hent(s)
        if df is None or len(df) < 500:
            mangler.append(s)
            continue
        k = VALUTA[s.split(".")[-1]]
        oms = float((df.volume * df.close).median()) / k
        gap = 100 * (df.open / df.close.shift(1) - 1)
        okt = 100 * (df.close / df.open - 1)
        rad = {"sym": s, "oms_eur": oms, "dager": int(len(df))}
        midt = df.index[len(df) // 2]
        for navn, L in (("bred", lead[LEAD_BRED]), ("semi", lead[LEAD_SEMI])):
            hel = betaer(gap, okt, L)
            if not hel:
                continue
            rad[navn] = hel
            rad[navn]["foerste_halvdel"] = betaer(gap, okt, L, til=midt)
            rad[navn]["andre_halvdel"] = betaer(gap, okt, L, fra=midt)
        rader.append(rad)
    if mangler:
        print(f"   uten data: {', '.join(mangler)}")
    print(f"   {len(rader)} papirer maalt, {len(lead[LEAD_BRED].dropna())} dager\n")

    for navn in ("bred", "semi"):
        merke = "SPY (bredt marked)" if navn == "bred" else "SMH (halvledere)"
        print(f"{merke} som ledende")
        flat = [{"sym": r["sym"], "oms_eur": r["oms_eur"],
                 "andel_oekt": (r.get(navn) or {}).get("andel_okt"),
                 "b_okt": (r.get(navn) or {}).get("b_okt"),
                 "b_gap": (r.get(navn) or {}).get("b_gap")}
                for r in rader if navn in r]
        res = tverrsnitt(flat, "K1  ")
        med = [r for r in flat if r["andel_oekt"] is not None]
        med.sort(key=lambda r: r["oms_eur"])
        k = max(3, len(med) // 3)
        tynn, tykk = med[:k], med[-k:]
        print(f"   K2  tynneste tredjedel: b_okt snitt {np.mean([r['b_okt'] for r in tynn]):+.3f}, "
              f"andel i oekten {np.mean([r['andel_oekt'] for r in tynn]):.2f}")
        print(f"       tykkeste tredjedel: b_okt snitt {np.mean([r['b_okt'] for r in tykk]):+.3f}, "
              f"andel i oekten {np.mean([r['andel_oekt'] for r in tykk]):.2f}")
        for merke2, noekkel in (("foerste halvdel", "foerste_halvdel"),
                                ("andre halvdel", "andre_halvdel")):
            del2 = [{"sym": r["sym"], "oms_eur": r["oms_eur"],
                     "andel_oekt": ((r.get(navn) or {}).get(noekkel) or {}).get("andel_okt"),
                     "b_okt": ((r.get(navn) or {}).get(noekkel) or {}).get("b_okt")}
                    for r in rader if navn in r]
            tverrsnitt(del2, f"K3  {merke2}: ")
        uten = sorted(med, key=lambda r: abs(r["andel_oekt"] - np.median([x["andel_oekt"] for x in med])))[:-5]
        tverrsnitt(uten, "K4  uten de fem mest ekstreme: ")
        print()

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
          "univers": len(rader), "lead": [LEAD_BRED, LEAD_SEMI], "papirer": rader}
    sti = os.path.join(ROT, "sonder", "leadlag_norden.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)
    print(f"Lagret {os.path.relpath(sti, ROT)}")
