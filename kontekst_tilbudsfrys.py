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
#
# PRISFOTEN MAALES PAA TO MAATER, etter Frodes beslutning 26.12.2026 («Legg inn
# detrendert»): raa persentil som bordets A, og detrendert som bordets Ad.
# Tilstanden avgjoeres av den HOEYESTE, og billig_kilde sier hvilken som baerer.
# Det er loesere enn bordets bunnsone, som krever at BEGGE er over 80, og det er
# med vilje: her er prisfoten bare «staar prisen lavt», mens tilbudsfoten gjoer
# jobben med aa skille en syklisk bunn fra en varig billig raavare.
# Hvorfor det betyr noe: oljeservice staar 46,3 raa, men 98,4 detrendert, fordi
# realprisen har steget 2,2 prosent i aaret siden 1985. Uten den detrenderte
# foten ville de tre riggsegmentene, som har den dypeste tilbudsfrysen i hele
# utvalget, ikke blitt varslet i det hele tatt.
# Begge er kontrollert mot bordet 26.12.2026 og stemmer paa desimalen for alle
# sju segmenter som har begge tall: uran, aluminium, kull, gull, jernmalm,
# kobber og oljeservice. Det var ikke gratis: bordet teller med punktet selv
# (<=, ikke <), og med streng < laa feltet 0,2 poeng feil.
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
import math
import os
import statistics as st
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
OSLO = ZoneInfo("Europe/Oslo")

KREVES = 60.0          # begge foetter maa over dette
MIN_MAAL = 8           # faerre maalinger gir ingen persentil
MIN_HIST = 60          # som MIN_HIST i priser.py, saa tallet kan leses ved
                       # siden av bordets A og Ad uten forbehold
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
    """Andel paa eller under v, i prosent. Snudd, saa hoeyt tall betyr billig.

    Teller med punktet selv, altsaa <= og ikke <, fordi expanding_pct i
    priser.py gjoer det. Kontrollert 26.12.2026: oljeservice gir da 46,3 raa
    og 98,4 detrendert, som er noeyaktig bordets A og Ad. Med streng < ble
    tallene 0,2 poeng hoeyere, og feltet kunne ikke leses ved siden av A."""
    return round(100.0 - 100.0 * sum(1 for x in hist if x <= v) / len(hist), 1)


def _detrendert(hist):
    """Siste punkts detrenderte persentil, samme formel som
    expanding_pct_detrend i priser.py: punkt-i-tid lineaer trend paa LOG av
    serien, persentil paa residualet, snudd saa hoeyt betyr billig.

    Trenden tilpasses bare paa det som var kjent ved siste punkt, altsaa hele
    serien fram til naa, som er riktig for et felt som bare viser naa-verdien.
    Loggen er med vilje: aa trekke en rett linje fra realprisen selv straffer
    en serie som har vokst eksponentielt. Retter samme feil som i bordet, der
    Henry Hub laa over 80 i 66 prosent av tiden fordi realprisen falt 2,8
    prosent i aaret, ikke fordi noe syklisk skjedde.

    Rent standardbibliotek, saa minste kvadraters metode staar her i klartekst
    i stedet for numpy.polyfit."""
    n = len(hist)
    if n < MIN_HIST or any(x <= 0 for x in hist):
        return None
    y = [math.log(x) for x in hist]
    sx = (n - 1) / 2.0                        # snitt av 0, 1, ... n-1
    sy = sum(y) / n
    tss = sum((i - sx) ** 2 for i in range(n))
    if tss == 0:
        return None
    b = sum((i - sx) * (y[i] - sy) for i in range(n)) / tss
    a = sy - b * sx
    r = [y[i] - (a + b * i) for i in range(n)]
    return round(100.0 - 100.0 * sum(1 for x in r if x <= r[-1]) / n, 1)


def _billig(hist):
    """De to prisfoettene: raa persentil som bordets A, og detrendert som Ad.
    Tilstanden avgjoeres av den HOEYESTE av dem, og billig_kilde sier hvilken
    som baerer. Det er loesere enn bordets bunnsone, som krever at BEGGE er
    over 80, og det er et bevisst valg etter Frodes beslutning 26.12.2026: her
    er prisfoten bare «staar prisen lavt», mens tilbudsfoten gjoer jobben med
    aa skille en syklisk bunn fra en varig billig raavare."""
    raa = _persentil(hist, hist[-1])
    det = _detrendert(hist)
    if det is None:
        return raa, None, raa, "rå (for kort historikk til detrendering)"
    if raa >= KREVES and det >= KREVES:
        kilde = "begge"
    elif det > raa:
        kilde = "detrendert"
    elif raa > det:
        kilde = "rå"
    else:
        kilde = "begge"
    return raa, det, max(raa, det), kilde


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
# ---------------------------------------------------------------------------
# TREDJE FOT: ETTERSPOERSELEN. Bygget 26.12.2026 paa Frodes «bygg lagersjekken».
#
# HVORFOR DEN TRENGS. Bly bestod begge foetter og var likevel et daarlig kjoep:
# gruveproduksjonen laa flat i fem aar (frysskaar 95,5) og prisen var billig
# (66,4), men etterspoerselen laa like flat, lageret steg 39 prosent og prisen
# falt 5,3 prosent. De to foettene maaler TILBUD og PRIS. Ingen av dem ser paa
# om noen vil ha varen. Et laast tilbud betaler bare naar etterspoerselen vokser
# forbi det, slik den gjorde i toerrbulk 2021.
#
# HVA SOM MAALES. Ikke lagerNIVAAET, men GAPET mellom etterspoerselsvekst og
# tilbudsvekst, i prosentpoeng per aar. Det foelger regelen laksen ga: maal en
# stroem, ikke en beholdning. Et lagernivaa er en beholdning; endringen i det er
# en stroem, og gapet er det samme uttrykt i vekst.
#
#   gap = etterspoerselsvekst - tilbudsvekst, i prosentpoeng per aar
#   0 prosentpoeng eller lavere -> skaar 0   (markedet strammes ikke)
#   2 prosentpoeng eller hoeyere -> skaar 100
#
# To prosentpoeng er valgt fordi toerrbulk 2021, som faktisk betalte, hadde et
# langt stoerre gap: flaaten vokste rundt én prosent mens tonnkilometer steg
# godt over fem. To er altsaa en LAV terskel, satt slik at foten ikke avviser
# noe den ikke maa.
#
# KILDER, og de daekker ikke alt:
#   etterspoersel.json  verdensforbruk av olje, gass, kull og kjernekraft,
#                       1965 til 2024, TWh primaerenergi. Filen advarer selv om
#                       at forbruk er lik produksjon per definisjon, saa dette
#                       er etterspoerselsTRENDEN alene, ikke et gap mot tilbud.
#                       Det er nettopp det som trengs her: tilbudsbenet hentes
#                       fra frysmaalingen.
#   kurve_hist.json     terminkurvens helning for brent, wti, henryhub, gull,
#                       kobber og kakao. BACKWARDATION, altsaa negativ helning,
#                       betyr at markedet betaler ekstra for levering naa, og
#                       det skjer bare naar lageret er stramt. Contango betyr
#                       det motsatte: noen maa betales for aa lagre overskuddet.
#                       Dette er en PRIS, ikke en statistikk, saa den er fersk og
#                       revideres ikke.
#
# FORBEHOLD SOM MAA STAA:
#   1. Kurven finnes bare for seks segmenter og bare fire maaneder tilbake. Den
#      leses derfor som et fortegn, ikke som en persentil.
#   2. Forbrukstallene stopper i 2024 og daekker bare energi. For metaller og
#      skip finnes ingen etterspoerselsserie i repoet.
#   3. Der ingen av kildene naar fram, svarer foten UKJENT. Den later ikke som
#      den vet. Et treff med ukjent tredje fot er svakere enn et med groenn.
ETTERSP_GAP_LAV, ETTERSP_GAP_HOEY = 0.0, 2.0

# Tilbudsvekst per segment, i prosent per aar, der den ER maalt. Hentet for haand
# og datert, som TRANSAKSJONER i aksjefeltet. Bly er fra ILZSGs femaarstabell,
# de andre fra maalingene 26.12.2026.
# Bare id-er som FINNES i feltet staar her. Bly og nikkel er maalt (se
# BLY_PROEVD og loggen), men de er ikke segmenter i bordet, saa en oppfoering
# for dem ville vaert en doed noekkel.
TILBUDSVEKST = {
    "kull": {"vekst": 1.01, "hentet": "2026-12-26",
             "kilde": "b_capex, capex mot avskrivninger, som forholdstall"},
}

# RIGGENE HAR INGEN FORBRUKSSERIE, men de har noe bedre: selskapenes egen
# omsetning. For en rigg er omsetning = dagrate ganger utnyttelse ganger
# flaate, saa omsetning per rigg ER etterspoerselen, maalt i kroner.
# Hentet for haand fra SEC 26.12.2026, musd per enhet per aar.
RIGG_OMSETNING = {
    "per_rigg": {"RIG": [38, 42, 52, 58], "NE": [47, 86, 102, 110],
                 "SDRL": [77, 67, 73], "BORR": [14, 25, 33, 33]},
    "aar": "2022 til 2025",
    # Ni foerste maaneder 2026 mot samme periode 2025, musd samlet.
    "ni_mnd": {"2025": 6259, "2026": 6179},
    "hentet": "2026-12-26",
    "kilde": "SEC, kvartals- og aarsrapporter for Transocean, Noble og Seadrill",
    # Flaaten vokser ikke: ingen nye boreskip er bestilt siden 2014, og Noble
    # resirkulerte to i 2024. Tilbudsveksten settes derfor til null for dypt
    # vann, som er et FORSIKTIG anslag: den er trolig svakt negativ.
    "tilbudsvekst": {"rigg_dyp": 0.0, "rigg_grunt": 2.0, "rigg_land": 0.0},
}


def _rigg_ettersp(seg_id):
    """Etterspoerselen i riggsegmentene, maalt som omsetning."""
    if seg_id not in RIGG_OMSETNING["tilbudsvekst"]:
        return None
    n = RIGG_OMSETNING["ni_mnd"]
    siste = 100 * (n["2026"] / n["2025"] - 1)
    return {"vekst": siste, "fra": 2025, "til": 2026,
            "baerer": "omsetning for Transocean, Noble og Seadrill",
            "enhet": "musd, ni foerste maaneder mot samme periode i fjor",
            "merknad": ("Omsetning per rigg STEG kraftig fra 2022 til 2025, "
                        "Transocean fra 38 til 58 og Noble fra 47 til 110 musd, "
                        "men veksten stoppet i 2026. Det siste aaret baerer, "
                        "fordi det er det som gjelder naa.")}

# Etterspoerselsvekst der forbrukstallene naar fram. Segment-id mot baerer.
BAERER = {"brent": "Olje", "wti": "Olje", "henryhub": "Gass", "ttf": "Gass",
          "kull": "Kull", "uran": "Kjernekraft"}


def _ettersp_vekst(seg_id, aar=5):
    """Verdensforbrukets vekst i prosent per aar, eller None."""
    baerer = BAERER.get(seg_id)
    if not baerer:
        return None
    try:
        with open(os.path.join(ROT, "etterspørsel.json"), encoding="utf-8") as f:
            b = json.load(f)["baerere"][baerer]
    except Exception:                                             # noqa: BLE001
        return None
    par = [(b["aar"][i], b["verdi"][i])
           for i in range(min(len(b["aar"]), len(b["verdi"])))
           if b["verdi"][i]]
    if len(par) <= aar:
        return None
    d = par[-1 - aar:]
    return {"vekst": 100 * ((d[-1][1] / d[0][1]) ** (1 / aar) - 1),
            "fra": d[0][0], "til": d[-1][0], "baerer": baerer,
            "enhet": b.get("enhet")}


def _kurve(seg_id):
    """Terminkurvens helning i prosent. Negativ er backwardation, altsaa stramt."""
    try:
        with open(os.path.join(ROT, "kurve_hist.json"), encoding="utf-8") as f:
            k = json.load(f)
    except Exception:                                             # noqa: BLE001
        return None
    v = k.get(seg_id)
    if not isinstance(v, dict) or not v:
        return None
    mnd = max(v)
    return {"helning": v[mnd], "maaned": mnd,
            "lesning": "backwardation, stramt lager" if v[mnd] < 0
                       else "contango, rikelig lager"}


def _etterspoerselsfot(seg_id):
    """Tredje fot: strammes markedet, eller staar etterspoerselen stille?"""
    ut = {"id": seg_id}
    e = _rigg_ettersp(seg_id) or _ettersp_vekst(seg_id)
    t = TILBUDSVEKST.get(seg_id)
    if e and seg_id in RIGG_OMSETNING["tilbudsvekst"]:
        t = {"vekst": RIGG_OMSETNING["tilbudsvekst"][seg_id],
             "kilde": "ingen nye boreskip bestilt siden 2014"}
    k = _kurve(seg_id)
    if k:
        ut["kurve_pst"] = k["helning"]
        ut["kurve_maaned"] = k["maaned"]
        ut["kurve_lesning"] = k["lesning"]
    if e:
        ut["etterspoerselsvekst_pst_aar"] = round(e["vekst"], 2)
        ut["etterspoersel_periode"] = f"{e['fra']} til {e['til']}"
        ut["etterspoersel_kilde"] = (e["baerer"] if "omsetning" in e["baerer"]
                                     else f"verdensforbruk av {e['baerer'].lower()}")
        if e.get("merknad"):
            ut["etterspoersel_merknad"] = e["merknad"]
    if e and t:
        gap = e["vekst"] - t["vekst"]
        ut["tilbudsvekst_pst_aar"] = t["vekst"]
        ut["gap_prosentpoeng"] = round(gap, 2)
        ut["ettersp"] = round(_skala(-gap, -ETTERSP_GAP_HOEY, -ETTERSP_GAP_LAV), 1)
        ut["dom"] = ("markedet strammes" if gap > 0.5 else
                     "etterspoerselen staar stille" if gap > -0.5 else
                     "etterspoerselen faller bak tilbudet")
    elif k:
        # Uten vekstall leses kurven alene, som et fortegn og ikke en skaar.
        ut["ettersp"] = None
        ut["dom"] = k["lesning"]
    else:
        ut["ettersp"] = None
        ut["dom"] = "UKJENT: ingen etterspoerselsserie og ingen terminkurve"
    return ut


# ---------------------------------------------------------------------------
# BLY ER PROEVD OG STRYKER, OG FUNNET AVSLOERER EN MANGEL I SELVE TESTEN.
# Dokumentert 26.12.2026.
#
# Bly BESTOD den mekaniske toforstesten. ILZSGs egen femaarstabell,
# pressemelding 24.02.2026, i tusen tonn:
#
#   gruve          4 542  4 453  4 470  4 541  4 575   +0,18 % i aaret
#   raffinert     13 367 13 162 13 590 13 416 13 633   +0,49 % i aaret
#   etterspoersel 13 322 13 327 13 430 13 355 13 563   +0,45 % i aaret
#   lager            398    324    445    549    555   +39 % samlet
#
# Gruveproduksjonen er altsaa SO GODT SOM FLAT i fem aar, frysskaar 95,5, og
# prisfoten er 66,4. Begge foetter.
#
# MEN DEN STRYKER LIKEVEL, av tre grunner som alle staar i ILZSGs egen tekst:
#   1. ETTERSPOERSELEN ER LIKE FLAT. Tilbudet vokste 0,49 prosent i aaret,
#      etterspoerselen 0,45. Tilbudet vokste RASKEST. En frys betaler bare naar
#      etterspoerselen vokser forbi et laast tilbud, slik den gjorde i toerrbulk
#      2021. Her vokser ingen av dem.
#   2. LAGERET STEG 39 PROSENT, fra 398 til 555 kt, og ILZSG melder overskudd
#      paa 70 kt i 2025. LME-prisen falt 5,3 prosent samme aar. Et marked med
#      voksende lager og fallende pris er ikke stramt, uansett hva
#      tilbudsveksten sier.
#   3. SKRANKEN ER IKKE HARD. 67,4 prosent av raffinert bly er GJENVUNNET, og
#      ILZSG skriver rett ut at «new secondary capacity was commissioned in
#      2025» i Canada, Kina, India, Mexico og Brasil. Et sekundaersmelteverk
#      bygges paa maaneder, ikke fem aar. Gruvetallet maaler da feil del av
#      systemet, akkurat som biomasse gjorde for laks.
#
# MANGELEN I TESTEN, som dette avdekker: DE TO FOETTENE MAALER BARE TILBUD OG
# PRIS. Ingen av dem ser paa ETTERSPOERSELEN eller paa LAGERET. Et segment kan
# derfor bestaa begge foetter og likevel vaere et daarlig kjoep, fordi tilbudet
# staar stille i et marked der ingen vil ha varen.
#
# BILLIGSTE RETTELSE er en LAGERSJEKK: stigende lager betyr at tilbudet er
# stoerre enn etterspoerselen, uansett hva capex sier. Den er ikke bygget inn
# her, fordi lagertall ikke finnes for de fleste segmentene i bordet. Men den
# boer bygges, og inntil da skal et treff leses med dette forbeholdet.
#
# OG DEN RAMMER DYPT VANN OGSAA. Omsetning per rigg steg 2022 til 2025, men
# aggregatet for Transocean, Noble og Seadrill FALT 1,28 prosent de foerste ni
# maanedene av 2026. Etterspoerselssiden har altsaa sluttet aa vokse ogsaa der.
# Frysen i dypt vann er ekte og lang, men den betaler ikke av seg selv.
BLY_PROEVD = {
    "proevd": "2026-12-26",
    "kilde": "ILZSG pressemelding 24.02.2026, tabellen «Annual data»",
    "frys_paa_gruve": 95.5,
    "frys_paa_raffinert": 87.7,
    "prisfot": 66.4,
    "tilbudsvekst_pst_aar": 0.49,
    "etterspoerselsvekst_pst_aar": 0.45,
    "lagerendring_pst": 39,
    "dom": ("stryker trass i begge foetter: etterspoerselen er like flat som "
            "tilbudet, lageret steg 39 prosent, og to tredjedeler er gjenvunnet "
            "med ny sekundaerkapasitet satt i drift i 2025"),
}


# ---------------------------------------------------------------------------
# LAKS ER PROEVD OG STRYKER. Dokumentert 26.12.2026 saa maalingen ikke gjentas.
#
# Laks saa ut som den beste kandidaten utenfor rigg: tilbudet er begrenset av
# NORSKE KONSESJONER, maksimalt tillatt biomasse, som staten setter og som bare
# vokser gjennom trafikklyssystemet med inntil seks prosent annethvert aar i
# groenne omraader. Det er en hardere skranke enn et verft, fordi penger ikke
# kan loese den. Prisfoten passerer ogsaa: A 50,2 og detrendert 64,5.
#
# MAALT PAA STAAENDE BIOMASSE PASSERTE DEN. laks_biomasse.json, Fiskeri-
# direktoratet: 870 605 tonn i desember 2021 mot 895 014 i november 2026, altsaa
# +0,56 prosent i aaret sammensatt. Omregnet paa skalaen null prosent fryst og
# fem prosent varmt, der fem er segmentets eget tempo foer trafikklyssystemet kom
# i 2017, gir det frysskaar 88,7. Begge foetter, tilsynelatende.
#
# MAALT PAA SLAKTEVOLUM STRYKER DEN HELT. Norske anlegg slaktet rundt 1,4
# millioner tonn de foerste ni maanedene av 2026, hoeyeste siden statistikken
# startet i 2018, OPP ELLEVE PROSENT fra samme periode i 2025 og tretti prosent
# over 2024 (Mattilsynet, gjengitt av Salmonbusiness og Intrafish). Mowis egen
# Norge-serie viser 1 334, 1 365, 1 534 og 1 585 tusen tonn for 2023 til 2026E,
# altsaa +5,9 prosent i aaret. Frysskaaren blir 0,0.
#
# HVORFOR DE TO ER UENIGE, og det er poenget: BIOMASSE ER EN BEHOLDNING,
# PRODUKSJON ER EN STROEM. En flat beholdning med raskere omloep gir voksende
# tilbud. Fisken doer mindre og vokser bedre: andelen produksjonsfisk, altsaa
# skadet fisk, falt fra 20,4 prosent i 2024 til 8,5 i 2026. Samme staaende
# biomasse leverer da langt flere kilo i aaret.
#
# REGELEN SOM FOELGER: en frysmaaling skal maale en STROEM, ikke en beholdning.
# capex delt paa avskrivninger er to stroemmer og er derfor riktig bygget. Brukt
# mot nybygg er en pris, som baerer markedets forventning om leveringsplass, og
# er ogsaa greit. Staaende biomasse, lagerbeholdning, installert kapasitet og
# reserver i bakken er BEHOLDNINGER, og de maa aldri brukes alene.
LAKS_PROEVD = {
    "proevd": "2026-12-26",
    "frys_paa_biomasse": 88.7,
    "frys_paa_slaktevolum": 0.0,
    "prisfot": 64.5,
    "dom": "stryker: biomassen staar stille, men slaktevolumet vokser elleve prosent",
}


# ---------------------------------------------------------------- BDI-foten
# Lagt til 26.12.2026 paa Frodes «let videre». PROBLEMET den loeser: toerrbulk
# har frys-foten fersk til 2026-12, men TC-ratene i shipping.json STOPPER
# 2023-04. Kamsarmax og Ultramax sto derfor som «ufullstendig» og ble aldri
# vurdert, nettopp de segmentene Frode tjente pengene paa i 2021.
#
# BDI ligger i repoet med 501 maanedsobservasjoner fra 1985-01. Den er NOMINELL,
# og det er ingen liten sak: nominelt gir dagens niva raa persentil 10,2, mens
# deflatert gir 30,3. Forskjellen er 20 persentilpoeng, altsaa forskjellen
# mellom «svaert dyrt» og «oevre middel». Serien MAA deflateres.
#
# DEFLATOREN er bordets egen, utledet av serier/priser_mnd.csv som real delt paa
# nominell. Den er kontrollert til aa vaere IDENTISK paa tvers av kobber,
# aluminium, tinn og gull til seks desimaler, altsaa én felles KPI-serie, 803
# punkter fra 1960-01. Ingen ny kilde innfoeres.
#
# FORBEHOLD SOM MAA STAA: BDI er en INDEKS for toerrbulk som helhet, ikke raten
# for det enkelte skipet. Den er en stedfortreder. For juli 2020 gir BDI raa
# persentil 71,7, mens Kamsarmax sin egen ettaars-TC ga 100. De to maalene er
# altsaa uenige om hvor billig 2020 var, og BDI er det mildeste av dem. Begge
# passerer likevel terskelen paa 60, saa foten virker, men tallet er ikke
# skipets eget.
def _bdi_fot():
    """(raa, detrendert, billig, kilde) for toerrbulk, fra deflatert BDI."""
    try:
        with open(os.path.join(ROT, "bdi.json"), encoding="utf-8") as f:
            b = json.load(f)
        defl = {}
        with open(os.path.join(ROT, "serier", "priser_mnd.csv"),
                  encoding="utf-8") as f:
            for r in csv.DictReader(f):
                try:
                    n, re_ = float(r["nom"]), float(r["real"])
                except (TypeError, ValueError):
                    continue
                if n > 0:
                    defl[r["t"]] = re_ / n
        par = [(k, v * defl[k]) for k, v in zip(b["t"], b["nom"]) if k in defl]
        if len(par) < MIN_HIST:
            return None
        raa, det, bil, kilde = _billig([v for _, v in par])
        return {"billig_raa": raa, "billig_detrendert": det, "billig": bil,
                "billig_kilde": kilde, "pris": round(par[-1][1], 1),
                "pris_maaned": par[-1][0],
                "pris_enhet": "BDI, realindeks (stedfortreder, ikke skipets egen rate)"}
    except Exception:                                             # noqa: BLE001
        return None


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
                raa, det, b, kilde = _billig([v for _, v in t_ser])
                rad.update({"pris": rate, "pris_maaned": k_t,
                            "pris_enhet": "ettårs TC, dollar per dag",
                            "billig_raa": raa, "billig_detrendert": det,
                            "billig": b, "billig_kilde": kilde})
            else:
                rad["pris_merknad"] = (f"ratene slutter {k_t}, forholdstallet er "
                                       f"fra {k_f}")
                # BDI tar over for toerrbulk, der TC-ratene stopper 2023-04.
                # IKKE for tank: VLCC og Suezmax har ferske egne rater, og en
                # toerrbulkindeks sier ingenting om tankrater.
                if rad["familie"] == "tørrbulk":
                    bdi = _bdi_fot()
                    if bdi:
                        rad.update(bdi)
                        rad["pris_stedfortreder"] = True
        elif rad["familie"] == "tørrbulk":
            bdi = _bdi_fot()
            if bdi:
                rad.update(bdi)
                rad["pris_stedfortreder"] = True
                rad["pris_merknad"] = "ingen egen rateserie, BDI brukt"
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
        if seg and len(seg) >= MIN_HIST:
            hist = [p for _, p in seg]
            raa, det, b, kilde = _billig(hist)
            rad.update({"pris": round(hist[-1], 2), "pris_maaned": seg[-1][0],
                        "pris_enhet": "realpris",
                        "billig_raa": raa, "billig_detrendert": det,
                        "billig": b, "billig_kilde": kilde})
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
    billig = raa = det = kilde = None
    if len(os_) >= MIN_HIST:
        hist = [p for _, p in os_]
        raa, det, billig, kilde = _billig(hist)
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
                        "pris_enhet": "oljeservice, realpris",
                        "billig_raa": raa, "billig_detrendert": det,
                        "billig": billig, "billig_kilde": kilde})
        rad["tilstand"] = _tilstand(rad.get("fryst"), rad.get("billig"))
        ut.append(rad)
    return ut


def bygg():
    priser = _realpris()
    rader = _skip() + _metall(priser) + _rigg(priser)
    # TREDJE FOT paa hver rad. Den kan svare UKJENT, og da staar det.
    for r in rader:
        r["etterspoerselsfot"] = _etterspoerselsfot(r.get("id", ""))
    rader.sort(key=lambda r: (-(r.get("fryst") or -1), -(r.get("billig") or -1)))
    traff = [r for r in rader if r["tilstand"] == "begge føtter"]
    # Et treff deles i to: de der tredje fot BEKREFTER, og de der den ikke gjoer
    # det eller ikke vet. Treffet fjernes ikke, fordi de to foerste foettene
    # fortsatt er maalt; det graderes.
    for r in traff:
        e = r["etterspoerselsfot"]
        sk = e.get("ettersp")
        r["tredje_fot"] = ("bekrefter" if isinstance(sk, (int, float)) and sk >= 60
                           else "avkrefter" if isinstance(sk, (int, float))
                           else "ukjent")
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
        "traff_med_tredje_fot": [r["navn"] for r in traff
                                 if r.get("tredje_fot") == "bekrefter"],
        "traff_uten_tredje_fot": {r["navn"]: r.get("tredje_fot") for r in traff},
        "ankre": ANKRE,
        "om": ("Mønsteret som ga avkastning på tørrbulk i 2021 og tank i 2022 "
               "har to føtter, og begge må stå. BILLIG: prisen eller raten lavt "
               "i sin egen historikk. FRYST: ingen bygger ny kapasitet, så "
               "tilbudet ikke kan svare på to til tre år. Den andre foten er "
               "årsaken. Billig alene er ikke nok, og det er målt: tinn lå under "
               "tiendepersentilen i 182 sammenhengende måneder, fra 1987 til "
               "2003, og ga minus 9,3 prosent. Begge tall går fra 0 til 100, og "
               "høyt betyr billig eller fryst, samme retning som bordets A. "
               "Prisen måles både rått og detrendert, nøyaktig som bordets A og "
               "Ad, og den høyeste av de to bærer. Det betyr noe: oljeservice "
               "står 46 rått, men 98 detrendert, fordi realprisen har steget 2,2 "
               "prosent i året siden 1985. "
               "TREDJE FOT lagt til 26.12.2026. Feltet sa tidligere selv at "
               "etterspørselen ikke sto i noen av tallene, og bly viste hva det "
               "koster: gruveproduksjonen lå flat i fem år og prisen var billig, "
               "men etterspørselen lå like flat, lageret steg 39 prosent og "
               "prisen falt 5,3 prosent. Tredje fot måler derfor GAPET mellom "
               "etterspørselsvekst og tilbudsvekst i prosentpoeng per år, ikke "
               "lagernivået, fordi et nivå er en beholdning og et gap er en "
               "strøm. Der ingen etterspørselsserie og ingen terminkurve når "
               "fram, svarer den UKJENT, og da står det. Et treff med ukjent "
               "tredje fot er svakere enn et der den bekrefter. "
               "Kontekst, ikke en skåre og ikke et signal."),
    }


def main():
    d = bygg()
    sti = os.path.join(ROT, "marked", "tilbudsfrys.json")
    os.makedirs(os.path.dirname(sti), exist_ok=True)
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("TILBUDSFRYS: hvem staar som toerrbulk i 2020 og tank i 2022?\n")
    print(f"{'navn':<22}{'familie':<10}{'raatall':>9}{'fryst':>7}"
          f"{'raa':>6}{'detr':>6}{'billig':>8}  tilstand")
    for r in d["rader"]:
        nan = float("nan")
        print(f"{r['navn'][:21]:<22}{r['familie']:<10}{r['raatall']:>9.2f}"
              f"{(r['fryst'] if r.get('fryst') is not None else nan):>7.0f}"
              f"{(r['billig_raa'] if r.get('billig_raa') is not None else nan):>6.0f}"
              f"{(r['billig_detrendert'] if r.get('billig_detrendert') is not None else nan):>6.0f}"
              f"{(r['billig'] if r.get('billig') is not None else nan):>8.0f}"
              f"  {r['tilstand']}")
    print(f"\nANKRE, slik moensteret saa ut da det betalte:")
    for a in d["ankre"]:
        print(f"   {a['navn']:<28} fryst {a['fryst']:>3}  billig {a['billig']:>3}")
    print(f"\nTreff naa ({d['kreves']:.0f} paa begge): "
          f"{', '.join(d['traff']) if d['traff'] else 'INGEN'}")
    print(f"Skrevet {os.path.relpath(sti, ROT)}")


if __name__ == "__main__":
    main()


def kjor(lager, note=print):
    """Kalt fra kjeden i shadow_challenger. MAA gaa FOER kontekst_aksjefrys,
    som leser denne filen, og foer dashbord/bygg."""
    try:
        d = bygg()
        if not d.get("rader"):
            note("   kontekst tilbudsfrys.json: ingen rader, ikke skrevet")
            return
        tekst = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les("tilbudsfrys.json")
        if t is None:
            lager.opprett("tilbudsfrys.json", tekst)
        elif t != tekst:
            lager.erstatt("tilbudsfrys.json", tekst, sha)
        note(f"   kontekst tilbudsfrys.json: skrevet, {len(d['rader'])} segmenter, "
             f"{d.get('antall_traff')} med begge foetter")
    except Exception as e:                                        # noqa: BLE001
        note(f"   kontekst tilbudsfrys.json feilet: {type(e).__name__}: {str(e)[:80]}")
