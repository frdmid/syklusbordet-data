# ---------------------------------------------------------------------------
# shadow_protokoll: leser utfallene og sier hvor evalueringsprotokollen staar
# (notater/champion_evaluering.md). Skrevet 02.12.2026.
#
# HVORFOR DEN FINNES. Protokollen fra 12.11.2026 har tallene og grensene, og
# shadow_utfall.py regner avkastningene, men avsnitt 5 var et loefte om at en
# oekt skulle regne klyngene i hodet og si fra. Med 24 maaneders modning
# betyr det at loeftet maa holdes av oekter som ikke finnes ennaa. Denne
# modulen gjoer regnestykket i avsnitt 5 kjoerbart, slik at svaret blir det
# samme uansett hvem som spoer.
#
# DEN AVGJOER INGENTING. Den regner og rapporterer. Frode avgjoer, i
# prosjektchatten, og avgjoerelsen foeres i loggen (protokollens avsnitt 8).
#
# KJOERES FOR HAAND:  python3 shadow_protokoll.py
# Den er med vilje IKKE koblet til ukekjoeringen: onsdagsrutinen skal ikke
# vise shadow-status (Frodes regel 05.10.2026). Varsel gaar i prosjektchatten.
#
# IKKE HASHET AV CHAMPIONEN, av samme grunn som shadow_utfall.py: en feil her
# skal kunne rettes uten aa gjoere Championen ugyldig. Modulen SKRIVER
# INGENTING, verken til repoet eller til nett. Den bare leser
# shadow/shadow_outcomes.csv, shadow/shadow_events.csv og snapshotene.
#
# EN PRESISERING, REGISTRERT FOER FOERSTE INNGANG. Protokollen sier «etter tre
# modne klynger», «etter fem» og «etter seks». Naar klynge nummer seks modnes,
# finnes det da flere maater aa lese femklyngeregelen paa. Modulen leser den
# slik: regelen for N klynger brukes paa de FOERSTE N modne klyngene, i
# rekkefoelge etter modningsdato. Det foelger av ordet «etter», og det er den
# eneste lesningen som ikke lar utfallet henge av hvor mange klynger som har
# kommet senere. Tallene for alle modne klynger rapporteres ved siden av, men
# avgjoer ikke. Presiseringen er gjort 02.12.2026, da
# shadow/shadow_events.csv fortsatt hadde null innganger og
# shadow/shadow_outcomes.csv bare overskriften, altsaa uten at noe utfall er
# kjent, og den er foert i loggen.
#
# D95 ER UTENFOR. Protokollens avsnitt 1: det parallelle d95-signalet er
# Frodes valg, ikke testet, og logges for seg. Bare innganger av typen
# hypothetical_entry teller, ikke hypothetical_entry_d95.
# ---------------------------------------------------------------------------

import datetime as dt
from zoneinfo import ZoneInfo

import shadow_oos as so

OSLO = ZoneInfo("Europe/Oslo")
PROTOKOLL = "notater/champion_evaluering.md"
PRIMAER = 24                       # maaneder, protokollens avsnitt 3
SEKUNDAERE = (3, 6, 12)            # avsnitt 7, avgjoer ingenting
INNGANG = "hypothetical_entry"     # avsnitt 1, d95 utenfor
BESTAATT_KRAV = 0.10               # 10 prosentpoeng, avsnitt 5c

# Grensene i avsnitt 5. Staar her som tall for at de skal kunne leses av en
# test, ikke for at de skal kunne endres: en endring krever en ny protokoll
# med egen dato, og den gamle staar (protokollens topp).
VARSEL_N = 3
FORKASTET_N = 5
FORKASTET_MAKS_SLO = 1
BESTAATT_N = 6
BESTAATT_MIN_SLO = 5

# Falsk godkjenning, fra protokollens tabell i avsnitt 4. Skal staa i hver
# rapport, slik protokollen krever.
FALSK = {VARSEL_N: 0.22, FORKASTET_N: 0.188, BESTAATT_N: 0.109}


def _t(x):
    try:
        return float(x) if x not in (None, "") else None
    except (TypeError, ValueError):
        return None


def _d(x):
    try:
        return dt.date.fromisoformat(str(x)[:10])
    except (TypeError, ValueError):
        return None


def _n(x, des=1, fortegn=False):
    """Tall med norsk desimalkomma."""
    s = f"{x:+.{des}f}" if fortegn else f"{x:.{des}f}"
    return s.replace(".", ",")


def median(xs):
    """Medianen av en liste tall. Tom liste gir None."""
    v = sorted(x for x in xs if x is not None)
    if not v:
        return None
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def er_champion_inngang(event_id):
    """Sann bare for hypothetical_entry, ikke for hypothetical_entry_d95."""
    return str(event_id).split("|")[-1] == INNGANG


def klynger(rader, modell=None, horisont=PRIMAER):
    """Samler segmentradene til klynger, slik protokollens avsnitt 2 og 3 sier.

    En observasjon er en makroklynge. Klyngens meravkastning er det likt
    vektede snittet av segmentenes meravkastninger, der hvert segment er maalt
    mot MSCI World over sitt EGET vindu. Tallet lagres ikke noe sted; det
    regnes her, hver gang.

    Returnerer klyngene sortert etter modningsdato, eldste foerst.
    """
    modell = modell or so.MODELL
    samlet = {}
    for r in rader:
        if r.get("model_version") != modell:
            continue
        if str(r.get("horizon")) != str(horisont):
            continue
        if r.get("instrument"):                       # bare segmentrader
            continue
        if not er_champion_inngang(r.get("event_id")):
            continue
        kid = r.get("portfolio_id") or f"uten_klynge:{r.get('event_id')}"
        k = samlet.setdefault(kid, {"id": kid, "segmenter": [], "uten_klyngeid": not r.get("portfolio_id")})
        k["segmenter"].append(r)

    ut = []
    for k in samlet.values():
        segs = k["segmenter"]
        mer = [_t(s.get("excess_return")) for s in segs]
        mer = [m for m in mer if m is not None]
        uten_kjopbart = sum(1 for s in segs if s.get("outcome_status") == "ingen_kjopbare")
        modning = [_d(s.get("maturity_date")) for s in segs]
        modning = [m for m in modning if m]
        signal = [_d(s.get("signal_date")) for s in segs]
        signal = [s for s in signal if s]
        snitt = sum(mer) / len(mer) if mer else None
        ut.append({
            "id": k["id"],
            "uten_klyngeid": k["uten_klyngeid"],
            "segmenter": sorted({s.get("segment") for s in segs}),
            "n_segmenter": len(segs),
            "n_med_tall": len(mer),
            "uten_kjopbart": uten_kjopbart,
            "meravkastning": snitt,
            "slo_referanse": None if snitt is None else snitt > 0,
            "signal_foerste": min(signal) if signal else None,
            "modnet": max(modning) if modning else None,
            "statuser": sorted({s.get("outcome_status") or "" for s in segs}),
            "merket": sorted({s.get("outcome_status") for s in segs}
                             & {"delvis", "avnotert", "mangler_kurs", "mangler_referanse"}),
        })
    ut.sort(key=lambda k: (k["modnet"] or dt.date.max, k["id"]))
    return ut


def dom(klyngene):
    """Bruker avgjoerelsesreglene i protokollens avsnitt 5. Avgjoer ingenting,
    den sier bare hvilken av de fire tilstandene tallene svarer til.

    Reglene brukes paa de foerste N modne klyngene (se presiseringen i toppen
    av filen). Bare klynger med et tall teller i median og fortegnstelling;
    klynger uten kjoepbart papir staar i nevneren for «hvor ofte ga regelen
    noe handlbart» og rapporteres, men har ingen avkastning.
    """
    med_tall = [k for k in klyngene if k["meravkastning"] is not None]
    n = len(med_tall)

    def utsnitt(m):
        d = med_tall[:m]
        v = [k["meravkastning"] for k in d]
        return d, median(v), sum(1 for x in v if x > 0)

    svar = {"n_modne": len(klyngene), "n_med_tall": n,
            "n_uten_kjopbart": sum(1 for k in klyngene if k["meravkastning"] is None),
            "median_alle": median([k["meravkastning"] for k in med_tall]),
            "slo_alle": sum(1 for k in med_tall if k["meravkastning"] > 0),
            "varsel": False, "status": "ikke avgjort", "begrunnelse": [], "kontroll_skal_gjoeres": n >= 1}

    if n >= VARSEL_N:
        _, med3, _slo3 = utsnitt(VARSEL_N)
        svar["median_tre"] = med3
        if med3 is not None and med3 < 0:
            svar["varsel"] = True
            svar["begrunnelse"].append(
                f"Varsel (avsnitt 5a): medianen av de {VARSEL_N} foerste klyngene er "
                f"{_n(med3 * 100, 1, True)} prosentpoeng, altsaa negativ. Dette forkaster ingenting. "
                f"En god regel utloeser varselet i {_n(FALSK[VARSEL_N] * 100, 0)} % av tilfellene.")

    if n >= FORKASTET_N:
        _, med5, slo5 = utsnitt(FORKASTET_N)
        svar["median_fem"], svar["slo_fem"] = med5, slo5
        if med5 is not None and med5 < 0 and slo5 <= FORKASTET_MAKS_SLO:
            svar["status"] = "forkastet"
            svar["begrunnelse"].append(
                f"Forkastet (avsnitt 5b): medianen av de {FORKASTET_N} foerste klyngene er "
                f"{_n(med5 * 100, 1, True)} prosentpoeng, og {slo5} av {FORKASTET_N} slo MSCI World. "
                f"Begge kravene holder. Falsk forkasting av en god regel: 3,1 %.")

    if n >= BESTAATT_N:
        _, med6, slo6 = utsnitt(BESTAATT_N)
        svar["median_seks"], svar["slo_seks"] = med6, slo6
        if (med6 is not None and med6 >= BESTAATT_KRAV and slo6 >= BESTAATT_MIN_SLO
                and svar["status"] != "forkastet"):
            svar["status"] = "bestaatt"
            svar["begrunnelse"].append(
                f"Forenlig med at regelen virker (avsnitt 5c): {slo6} av {BESTAATT_N} av de foerste "
                f"klyngene slo MSCI World, og medianen er {_n(med6 * 100, 1, True)} prosentpoeng. "
                f"Ikke «bevist»: falsk godkjenning er {_n(FALSK[BESTAATT_N] * 100)} % med seks "
                f"observasjoner.")

    if svar["status"] == "ikke avgjort" and not svar["begrunnelse"]:
        mangler = max(0, VARSEL_N - n)
        svar["begrunnelse"].append(
            f"Ikke avgjort (avsnitt 5d). {n} modne klynger med tall; foerste grense i protokollen "
            f"er {VARSEL_N}" + (f", altsaa {mangler} igjen." if mangler else ".")
            + " Ikke forkastet er ikke det samme som bekreftet: statusen er fortsatt "
              "in-sample-evidens, evidensgrad middels.")
    return svar


def sekundaert(rader, modell=None):
    """3, 6 og 12 maaneder, som avsnitt 7 krever. Avgjoer ingenting."""
    ut = {}
    for h in SEKUNDAERE:
        ks = klynger(rader, modell, h)
        med = median([k["meravkastning"] for k in ks if k["meravkastning"] is not None])
        ut[h] = {"n": len(ks), "median": med,
                 "slo": sum(1 for k in ks if k["meravkastning"] is not None and k["meravkastning"] > 0)}
    return ut


def papirnivaa(rader, modell=None, horisont=PRIMAER):
    """Papirtallene, beskrivende. Protokollen krever den faste setningen om at
    de ikke er uavhengige observasjoner, og den staar i rapporten."""
    modell = modell or so.MODELL
    pr = [r for r in rader
          if r.get("model_version") == modell and str(r.get("horizon")) == str(horisont)
          and r.get("instrument") and er_champion_inngang(r.get("event_id"))]
    tall = [_t(r.get("instrument_return")) for r in pr]
    tall = [t for t in tall if t is not None]
    return {"n": len(pr), "n_med_tall": len(tall), "median": median(tall),
            "avnotert": sum(1 for r in pr if r.get("delisting") == "true")}


def _pp(x):
    return "tom" if x is None else f"{_n(x * 100, 1, True)} pp"


def rapport(utfallsrader, hendelsesrader=(), modell=None, naa=None):
    """Hele rapporten som tekst, slik protokollen skal leses."""
    modell = modell or so.MODELL
    naa = naa or dt.datetime.now(OSLO)
    ks = klynger(utfallsrader, modell)
    d = dom(ks)
    hend = [h for h in hendelsesrader if h.get("model_version") == modell]
    innganger = [h for h in hend if h.get("event") == INNGANG]
    c_exit = [h for h in hend if h.get("event") == "C_forced_exit"]

    L = [f"EVALUERINGSPROTOKOLLEN FOR {modell.upper()}, lest {naa:%d.%m.%Y %H:%M} norsk tid",
         f"Protokollen: {PROTOKOLL}, forhaandsregistrert 12.11.2026. Modulen regner, den avgjoer ikke.",
         ""]

    if not innganger:
        L += ["INGEN INNGANGER ENNAA. shadow/shadow_events.csv har ingen hendelse av typen",
              f"{INNGANG}, saa klokken har ikke begynt aa gaa og protokollen kan ikke utfoeres.",
              "Grensene staar, og foerste inngang kan komme naar som helst.", ""]

    L += [f"Innganger: {len(innganger)}. Modne klynger paa {PRIMAER} maaneder: {d['n_modne']}, "
          f"av dem {d['n_med_tall']} med tall og {d['n_uten_kjopbart']} uten kjoepbart papir.",
          f"Median meravkastning mot MSCI World, alle modne: {_pp(d['median_alle'])}. "
          f"Slo referansen: {d['slo_alle']} av {d['n_med_tall']}.",
          ""]

    if ks:
        L.append("KLYNGENE, eldste foerst:")
        for k in ks:
            flagg = []
            if k["uten_kjopbart"]:
                flagg.append(f"{k['uten_kjopbart']} segment uten kjoepbart papir")
            if k["merket"]:
                flagg.append("merket: " + ", ".join(k["merket"]))
            if k["uten_klyngeid"]:
                flagg.append("MANGLER klynge-id i hendelsen")
            L.append(f"  {k['id']}: {k['n_segmenter']} segment ({', '.join(k['segmenter'])}), "
                     f"modnet {k['modnet']}, meravkastning {_pp(k['meravkastning'])}"
                     + (", " + "; ".join(flagg) if flagg else ""))
        L.append("")

    L.append(f"STATUS: {d['status'].upper()}" + ("  (VARSEL UTLOEST)" if d["varsel"] else ""))
    L += ["  " + b for b in d["begrunnelse"]]
    L.append("")

    if d["kontroll_skal_gjoeres"]:
        L += ["MASKINERIKONTROLLEN (avsnitt 6) skal gjoeres ved foerste modne klynge:",
              "  avkastningen regnes paa nytt uavhengig av shadow_utfall, papirene kontrolleres mot",
              "  snapshotet paa signaldatoen, valutaen mot kursene i snapshotet, referansene mot samme",
              "  vindu, og resultatet foeres i loggen. Denne modulen gjoer den ikke.", ""]

    sek = sekundaert(utfallsrader, modell)
    L.append("SEKUNDAERE LESNINGER (avsnitt 7, avgjoer ingenting):")
    for h in SEKUNDAERE:
        s = sek[h]
        L.append(f"  {h} mnd: {s['n']} klynger, median {_pp(s['median'])}, slo referansen {s['slo']}")
    p = papirnivaa(utfallsrader, modell)
    L.append(f"  papirnivaa: {p['n']} rader, {p['n_med_tall']} med tall, median {_pp(p['median'])}, "
             f"{p['avnotert']} avnotert")
    if c_exit:
        L.append(f"  C stengte etter inngang (C_forced_exit): {len(c_exit)} "
                 f"{'hendelse' if len(c_exit) == 1 else 'hendelser'}. "
                 f"Primaerutfallet er de {PRIMAER} maanedene uansett.")
    L += ["",
          "FASTE FORBEHOLD, som protokollen krever i hver rapport:",
          "  Papirnivaa, segmentnivaa og d95 er beskrivende. De er IKKE uavhengige observasjoner;",
          "  raavarene flagger sammen, og en observasjon er en makroklynge.",
          "  MSCI World er ikke risikojustert. Papirene er mer volatile enn verdensindeksen, saa et",
          "  positivt resultat er ikke uten videre en god byttehandel.",
          f"  Falsk godkjenning: {_n(FALSK[BESTAATT_N] * 100)} % ved seks klynger. En levende test som",
          "  BEKREFTER regelen er flere tiaar unna; protokollen er i hovedsak et",
          "  falsifiseringsinstrument."]
    return "\n".join(L)


def kjor(lager, note=print, naa=None, modell=None):
    """Skriver rapporten med note. Skriver ingen filer. En feil stopper ingenting."""
    try:
        utf = so.fra_csv(lager.les(so.UTFALL)[0])
        try:
            hend = so.fra_csv(lager.les(so.HENDELSER)[0])
        except Exception:
            hend = []
        for linje in rapport(utf, hend, modell, naa).split("\n"):
            note(linje)
    except Exception as e:
        note(f"   protokollen kunne ikke leses: {type(e).__name__}: {str(e)[:100]}")


if __name__ == "__main__":
    import os

    rot = os.path.dirname(os.path.abspath(__file__))
    kjor(so.LokalLager(rot, rot))
