# ---------------------------------------------------------------------------
# kontekst_tilbudsfrys: hvem staar i samme stilling som toerrbulk i 2020 og
# tank i 2022?
#
# Frodes bestilling 26.12.2026, etter sonde_kjor_taalmodighet: «Legg inn som
# vakt» og «Den sammenhengen du fant her kan faa et eget felt i syklusbordet
# som varsler naar et shipping segment eller annen raavare beveger seg likt med
# moensteret som ga avkastning paa toerrbulk i 21 og tank i 22.»
# KONTEKST, ikke en skaar og ikke et signal, samme status som kontekst_regime.
#
# MOENSTERET HAR TO FOETTER, OG BEGGE MAA STAA.
#   BILLIG  prisen eller raten lavt i sin egen historikk.
#   FRYST   ingen bygger ny kapasitet, saa tilbudet ikke kan svare paa to til
#           tre aar.
# Det er den andre foten som er aarsaken. Billig alene er ikke nok, og det er
# maalt: sonde_kjor_taalmodighet (26.12.2026) fant at tinn laa under
# tiendepersentilen i 182 SAMMENHENGENDE MAANEDER, fra 1987 til 2003, og ga
# minus 9,3 prosent. En billig raavare uten tilbudsfryse kan staa billig i
# femten aar.
#
# HVORFOR BEGGE, maalt: 134 par av forholdstall og rateendring 24 maaneder
# fram, fire skipstyper, 2019 til 2026:
#     brukt/nytt under 0,80   61 par   median +52 % rate 24 mnd fram   95 % opp
#     0,80 til 0,95           59 par   median +40 %                    66 % opp
# MEN: VLCC i april 2020 hadde forholdstall 0,85 mens raten sto i 80 000 dollar
# dagen, fordi skipene ble brukt som flytende lager. Den falt 72 prosent paa to
# aar. Lavt forholdstall mens raten staar i taket er ikke en fryst bransje, det
# er en bransje der ratene snart normaliseres. Derfor kreves begge foetter.
#
# DE TO ANKRENE, altsaa hva moensteret saa ut som da det betalte:
#   Toerrbulk 2020: Kamsarmax brukt femaaring 0,78 av nybygg, ettaars TC 9 800
#     dollar dagen. Toelv maaneder senere 23 000, to aar senere 26 500. SBLK
#     gikk fra 5,09 til 24,04 dollar, altsaa 4,7 ganger.
#   Tank 2022: Suezmax 0,62 av nybygg, ettaars TC 15 200. I dag 132 500, altsaa
#     8,7 ganger, og VLCC fra 21 000 til 170 000.
#
# TRE FAMILIER, SAMME TO FOETTER, ULIK MAALESTOKK.
#   skip     fryst fra brukt femaaring delt paa nybygg (Fearnleys, ukentlig)
#            billig fra ettaars timecharter mot sin egen historikk
#   metall   fryst fra investeringer delt paa avskrivninger, femaarssnitt
#            (b_capex.json, samme tall som bordets B2)
#            billig fra realprisens utvidende persentil (serier/priser_mnd.csv)
#   rigg     fryst fra samme forhold for riggselskapene (b_rigg.json)
#            billig fra oljeservice-prisen
#
# «Billig» her er samme retning som bordets A: HOEYT tall betyr billig. Det er
# med vilje, saa feltet kan leses ved siden av A uten aa snu fortegn i hodet.
#
# HVA FELTET IKKE ER. Ikke testet som flagg. Shipping har sju aars historikk og
# fire skipstyper med forholdstall, som er en observasjon med en mekanisme bak,
# ikke et bevis. Feltet sier at tilbudet ikke KAN svare, ikke at noen kommer
# til aa spoerre. Etterspoerselen staar ikke i noen av tallene.
#
# Bare standardbiblioteket.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import json
import os
import statistics as st
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
OSLO = ZoneInfo("Europe/Oslo")

KREVES = 60.0          # begge foetter maa over dette
MIN_MAAL = 8           # faerre maalinger gir ingen persentil
MIN_HIST = 120         # maaneder foer realprispersentilen regnes
BULK = ("Capesize", "Newcastlemax", "Kamsarmax", "Panamax", "Ultramax",
        "Supramax", "Handysize")

# Skipenes forholdstall: 0,60 er det laveste maalte (Suezmax 2021), 1,10 er
# over nybyggparitet. Skalaen er fast og oppgis sammen med raatallet, saa
# ingenting er skjult i en omregning.
SKIP_FRYST, SKIP_VARM = 0.60, 1.10
# Capex delt paa avskrivninger: samme formel som bordets B2, se rigg_b.py.
CAPEX_FRYST, CAPEX_VARM = 0.60, 1.40

ANKRE = [
    {"navn": "Tørrbulk 2020 (Kamsarmax)", "fryst": 64, "billig": 100,
     "utfall": "Ettårs TC 9 800 dollar dagen, 0,78 av nybygg. To år senere "
               "26 500. SBLK gikk 4,7 ganger."},
    {"navn": "Tank 2022 (Suezmax)", "fryst": 96, "billig": 92,
     "utfall": "Ettårs TC 15 200 dollar dagen, 0,62 av nybygg. I dag 132 500, "
               "altså 8,7 ganger."},
]


def _skala(v, fryst, varm):
    """0 til 100 der 100 er mest fryst. Lineaer mellom de to punktene."""
    if v is None:
        return None
    return round(max(0.0, min(100.0, 100.0 * (varm - v) / (varm - fryst))), 1)


def _persentil(hist, v):
    """Andel UNDER v, i prosent. Snudd, saa hoeyt tall betyr billig."""
    return round(100.0 - 100.0 * sum(1 for x in hist if x < v) / len(hist), 1)


def _tilstand(fryst, billig):
    if fryst is None or billig is None:
        return "ufullstendig"
    if fryst >= KREVES and billig >= KREVES:
        return "begge føtter"
    if fryst >= KREVES:
        return "fryst, men ikke billig"
    if billig >= KREVES:
        return "billig, men tilbudet svarer"
    return "ingen av delene"


# ------------------------------------------------------------------- skip
def _skip():
    with open(os.path.join(ROT, "shipping.json"), encoding="utf-8") as f:
        rader = json.load(f)["rader"]
    mnd = {}
    for x in rader:
        k = x["dato"][:7]
        s = mnd.setdefault(x["skip"], {}).setdefault(k, {"nb": [], "sh": [], "tc": []})
        for felt, noekkel in (("nybygg_musd", "nb"), ("sh5_musd", "sh"),
                              ("tc1y_usd_dag", "tc")):
            if x.get(felt):
                s[noekkel].append(float(x[felt]))
    ut = []
    for skip, serie in sorted(mnd.items()):
        f_ser, t_ser = [], []
        for k in sorted(serie):
            v = serie[k]
            nb = st.median(v["nb"]) if v["nb"] else None
            sh = st.median(v["sh"]) if v["sh"] else None
            if nb and sh:
                f_ser.append((k, sh / nb))
            if v["tc"]:
                t_ser.append((k, st.median(v["tc"])))
        if not f_ser:
            continue
        k_f, forhold = f_ser[-1]
        rad = {"id": "ship_" + skip.lower().replace(" / ", "_").replace(" ", "_"),
               "navn": skip, "familie": "tørrbulk" if skip in BULK else "tank",
               "maaleenhet": "brukt femåring delt på nybygg",
               "raatall": round(forhold, 3), "raatall_maaned": k_f,
               "maalinger": len(f_ser),
               "fryst": _skala(forhold, SKIP_FRYST, SKIP_VARM)}
        if t_ser and len(t_ser) >= MIN_MAAL:
            k_t, rate = t_ser[-1]
            # Raten maa vaere like fersk som forholdstallet, ellers er den
            # ikke et bilde av samme tilstand. Bulkratene slutter i 2023.
            if k_t[:4] >= k_f[:4]:
                rad.update({"pris": rate, "pris_maaned": k_t,
                            "pris_enhet": "ettårs TC, dollar per dag",
                            "billig": _persentil([v for _, v in t_ser], rate)})
            else:
                rad["pris_merknad"] = f"ratene slutter {k_t}, forholdstallet er fra {k_f}"
        rad["tilstand"] = _tilstand(rad.get("fryst"), rad.get("billig"))
        ut.append(rad)
    return ut


# ----------------------------------------------------------------- metall
def _realpris():
    """{segment: [(t, real)]}."""
    ut = {}
    with open(os.path.join(ROT, "serier", "priser_mnd.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                v = float(r["real"])
            except (TypeError, ValueError):
                continue
            if v > 0:
                ut.setdefault(r["segment"], []).append((r["t"], v))
    return {k: sorted(v) for k, v in ut.items()}


# b_capex kaller gull for «gull», bordets serie heter «gold».
SEGMENTNAVN = {"gull": "gold"}


def _metall(priser):
    with open(os.path.join(ROT, "b_capex.json"), encoding="utf-8") as f:
        m = json.load(f)["metaller"]
    ut = []
    for navn, v in sorted(m.items()):
        r = [x for x in (v.get("ratio") or []) if x is not None]
        if not r:
            continue
        snitt5 = sum(r[-5:]) / len(r[-5:])
        rad = {"id": navn, "navn": navn.capitalize(), "familie": "metall",
               "maaleenhet": "investeringer delt på avskrivninger, femårssnitt",
               "raatall": round(snitt5, 3), "raatall_maaned": str(v["aar"][-1]),
               "maalinger": len(r),
               "fryst": _skala(snitt5, CAPEX_FRYST, CAPEX_VARM),
               "selskaper": v.get("selskaper_siste") or v.get("selskaper")}
        seg = priser.get(SEGMENTNAVN.get(navn, navn))
        if seg and len(seg) > MIN_HIST:
            hist = [p for _, p in seg]
            rad.update({"pris": round(hist[-1], 2), "pris_maaned": seg[-1][0],
                        "pris_enhet": "realpris",
                        "billig": _persentil(hist, hist[-1])})
        rad["tilstand"] = _tilstand(rad.get("fryst"), rad.get("billig"))
        ut.append(rad)
    return ut


# ------------------------------------------------------------------- rigg
def _rigg(priser):
    sti = os.path.join(ROT, "b_rigg.json")
    if not os.path.exists(sti):
        return []
    with open(sti, encoding="utf-8") as f:
        d = json.load(f)
    os_ = priser.get("oljeservice") or []
    billig = None
    if len(os_) > MIN_HIST:
        hist = [p for _, p in os_]
        billig = _persentil(hist, hist[-1])
    ut = []
    for sid, v in sorted(d.get("segmenter", {}).items()):
        snitt5 = v.get("snitt5_siste")
        if snitt5 is None:
            continue
        rad = {"id": "rigg_" + sid, "navn": v.get("navn", sid), "familie": "rigg",
               "maaleenhet": "investeringer delt på avskrivninger, femårssnitt",
               "raatall": round(snitt5, 3), "raatall_maaned": str(v.get("aar_siste")),
               "maalinger": len(v.get("aar") or []),
               "fryst": _skala(snitt5, CAPEX_FRYST, CAPEX_VARM),
               "selskaper": v.get("selskaper_siste")}
        if billig is not None:
            rad.update({"pris": round(os_[-1][1], 2), "pris_maaned": os_[-1][0],
                        "pris_enhet": "oljeservice, realpris", "billig": billig})
        rad["tilstand"] = _tilstand(rad.get("fryst"), rad.get("billig"))
        ut.append(rad)
    return ut


def bygg():
    priser = _realpris()
    rader = _skip() + _metall(priser) + _rigg(priser)
    rader.sort(key=lambda r: (-(r.get("fryst") or -1), -(r.get("billig") or -1)))
    traff = [r for r in rader if r["tilstand"] == "begge føtter"]
    naa = dt.datetime.now(OSLO)
    return {
        "id": "tilbudsfrys",
        "navn": "Tilbudsfrys: billig OG ingen bygger nytt",
        "oppdatert": naa.strftime("%Y-%m-%d %H:%M"),
        "oppdatert_tz": "Europe/Oslo",
        "kilder": ("Fearnleys via shipping.json, b_capex.json, b_rigg.json, "
                   "serier/priser_mnd.csv"),
        "kreves": KREVES,
        "rader": rader,
        "traff": [r["navn"] for r in traff],
        "antall_traff": len(traff),
        "ankre": ANKRE,
        "om": ("Mønsteret som ga avkastning på tørrbulk i 2021 og tank i 2022 "
               "har to føtter, og begge må stå. BILLIG: prisen eller raten lavt "
               "i sin egen historikk. FRYST: ingen bygger ny kapasitet, så "
               "tilbudet ikke kan svare på to til tre år. Den andre foten er "
               "årsaken. Billig alene er ikke nok, og det er målt: tinn lå under "
               "tiendepersentilen i 182 sammenhengende måneder, fra 1987 til "
               "2003, og ga minus 9,3 prosent. Begge tall går fra 0 til 100, og "
               "høyt betyr billig eller fryst, samme retning som bordets A. "
               "Kontekst, ikke en skåre og ikke et signal. Feltet sier at "
               "tilbudet ikke KAN svare, ikke at noen kommer til å spørre: "
               "etterspørselen står ikke i noen av tallene."),
    }


def main():
    d = bygg()
    sti = os.path.join(ROT, "marked", "tilbudsfrys.json")
    os.makedirs(os.path.dirname(sti), exist_ok=True)
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("TILBUDSFRYS: hvem staar som toerrbulk i 2020 og tank i 2022?\n")
    print(f"{'navn':<22}{'familie':<10}{'raatall':>9}{'fryst':>7}{'billig':>8}  tilstand")
    for r in d["rader"]:
        print(f"{r['navn'][:21]:<22}{r['familie']:<10}{r['raatall']:>9.2f}"
              f"{(r['fryst'] if r.get('fryst') is not None else float('nan')):>7.0f}"
              f"{(r['billig'] if r.get('billig') is not None else float('nan')):>8.0f}"
              f"  {r['tilstand']}")
    print(f"\nANKRE, slik moensteret saa ut da det betalte:")
    for a in d["ankre"]:
        print(f"   {a['navn']:<28} fryst {a['fryst']:>3}  billig {a['billig']:>3}")
    print(f"\nTreff naa ({d['kreves']:.0f} paa begge): "
          f"{', '.join(d['traff']) if d['traff'] else 'INGEN'}")
    print(f"Skrevet {os.path.relpath(sti, ROT)}")


if __name__ == "__main__":
    main()
