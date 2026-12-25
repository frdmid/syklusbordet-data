# ---------------------------------------------------------------------------
# kontekst_volpersentil: volatilitetspersentilen per raavare (Frodes bestilling
# 25.12.2026 «Legg volatilitetspersentilen inn som kontekstfelt i dashbordet»).
#
# KONTEKST, ikke en skaar, ikke et signal, ikke i flagget, ikke shadow-data.
# Samme status som kontekst_regime og kontekst_tilstand. Championens frosne
# filer er uroert: priser.py staar i KODEFILER, saa feltet bygges her.
#
# HVA DET SVARER PAA. Naar bordet flagger en bunn, har de signalene som kommer
# etter en urolig periode betalt bedre enn de som kommer i stille farvann.
# Feltet sier hvor urolig hver raavare er NAA, maalt mot sin egen historikk.
# Det sier ingenting om retning, og det endrer ingen skaar.
#
# HVOR TALLENE KOMMER FRA, maalt 25.12.2026:
#   sonde_kjor_volregime_storrelse  Bordets bunnsignaler delt etter volatilitet
#                                   ved inngang ga +32,1 % mot -3,3 % realt over
#                                   24 mnd, monotont. Innad i hver raavare
#                                   krympet det til +22,6 mot +5,1 %, altsaa
#                                   rundt +5,5 prosentpoeng paa medianen.
#   sonde_kjor_volinngang           Forhaandsregistrert. Raavarene besto ikke,
#                                   men sonden var for svak: effekten laa rundt
#                                   rho 0,13 og terskelen var 0,19 til 0,27.
#   sonde_kjor_volinngang2          Utvidet aksjeunivers, 33 serier. rho +0,168
#                                   mot terskel +0,119. Bestod.
#
# HVOR STERKT DETTE ER, og det maa staa her fordi et tall paa et dashbord blir
# brukt:
#   FOR   Fem uavhengige kutt peker samme vei, alle mellom rho +0,08 og +0,17:
#         raavarer hele panelet +0,127, foer 1994 +0,084, fra 1994 +0,163,
#         aksjer gamle +0,115, aksjer nye +0,168. Raavarer kan ikke gaa
#         konkurs, saa overlevelsesskjevhet forklarer ikke at de gir samme tall
#         som aksjene.
#   MOT   Effekten er ikke BRED. Bare 18 av 33 aksjeserier har positiv rho,
#         tegntest p = 0,36. Det samlede tallet lener seg paa faa serier med
#         mange signaler.
#   Derfor: feltet er en RANGERING og et VEKTSKIFT, aldri et filter. Et filter
#   koster halvparten av handlene for rundt 5 prosentpoeng paa medianen.
#
# HORISONT, maalt 25.12.2026 paa Frodes spoersmaal «sier den noe om avkastning
# paa andre horisonter». Sju horisonter, raavarer, rangert innad:
#    6 mnd  rho 0,049   forskjell  +0,4 pp
#   12 mnd  rho 0,072   forskjell  +1,5 pp
#   18 mnd  rho 0,106   forskjell  +3,5 pp
#   24 mnd  rho 0,127   forskjell +10,5 pp   <- topp, og bordets egen horisont
#   36 mnd  rho 0,078   forskjell  +7,2 pp
#   48 mnd  rho 0,056   forskjell +10,1 pp
#   60 mnd  rho 0,032   forskjell  -1,4 pp   <- borte: 19,8 mot 18,4 %
# INGEN av horisontene slaar sin egen nullterskel, 24 mnd inkludert (0,127 mot
# 0,173). Men FORMEN betyr noe: en jevn pukkel med topp paa to aar og null paa
# fem er det en ekte syklisk gjeninnhenting ville sett ut som, og den sier at
# forskjellen er TEMPO og ikke total avkastning. En rolig bunn er en LANGSOM
# bunn, ikke en daarlig. At toppen ligger paa nettopp 24 maaneder, som var
# horisonten maalt foerst, er ogsaa grunn til forsiktighet.
#
# INGEN ANBEFALT VEKT STAAR HER, av samme grunn som i kontekst_tilstand: et
# raad paa et dashbord ser ut som belegg. Feltet beskriver uroen, og lar Frode
# bestemme.
#
# PAALITELIGHET PER RAAVARE, og dette er feltets viktigste egenskap.
# Persentilen har bare prognoseinnhold der volatiliteten faktisk er VEDVARENDE.
# sonde_kjor_volregime_storrelse maalte det (V2, ikke-overlappende 12 mnd).
#
# TRE TILSTANDER, ikke to, etter Frodes spoersmaal 25.12.2026 «forklar meg
# enkelt hvorfor feks jernmalm har stjerne». Et avkrysset «feilet» blandet to
# helt ulike ting: at vi har MAALT at volatiliteten ikke henger sammen fra aar
# til aar, og at vi har for lite data til aa si noe. Med N ikke-overlappende
# vinduer er usikkerheten rundt null omtrent 1,96 / sqrt(N - 1), og en raavare
# med faa vinduer kan ikke skille 0,04 fra 0,42.
#   VEDVARENDE   korrelasjonen er stoerre enn raavarens egen usikkerhet:
#                gull 0,42 (54 par), bly 0,47 (65), ttf 0,75 (25), kull 0,44
#                (25), uran, oljeservice, kobber, nikkel, aluminium, sink, tinn,
#                palmeolje
#   IKKE VEDV.   korrelasjonen er naer null OG usikkerheten er liten nok til aa
#                si det (baand 0,45 eller mindre): brent 0,04 (38 par, +/-0,32),
#                wti 0,04 (39, +/-0,32), henryhub -0,04 (28, +/-0,38),
#                kakao 0,16 (45, +/-0,30)
#   UKJENT       for kort serie til aa avgjoere: jernmalm 0,04 (15 par,
#                +/-0,52) og laks 0,08 (19, +/-0,46). Her betyr merket «vi vet
#                ikke», ikke «det virker ikke».
# I de to siste gruppene skal tallet LESES, men ikke handles paa. Forskjellen
# er at «ukjent» kan bli «vedvarende» naar serien blir lengre, mens «ikke
# vedvarende» er maalt og blir staaende.
#
# KAUSALT. Volatiliteten ved maaned t bruker bare de 12 maanedene FOER t.
# Persentilen maales mot raavarens egen historikk til og med t. Ingen fasit
# bakover.
#
# DATA. serier/priser_mnd.csv, kolonnen real, bordets egen serie. Ingen nye
# kilder, ingen nye nettkall, saa feltet kan ikke feile paa henting.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import io
import json
from collections import defaultdict
from zoneinfo import ZoneInfo

# I ROTA, ikke under serier/: dashbord/bygg.py leser kontekstfilene derfra.
FIL = "volpersentil.json"
OSLO = ZoneInfo("Europe/Oslo")
VOL_VINDU = 12
MIN_HIST = 60

# V2 i sonde_kjor_volregime_storrelse, 25.12.2026, og presiseringen samme dag:
# "ja"      vedvarende, maalt
# "nei"     ikke vedvarende, maalt med nok data til aa si det
# "ukjent"  for kort serie til aa avgjoere, se filhodet
VEDVARENDE = {
    "gold": "ja", "uran": "ja", "oljeservice": "ja", "kobber": "ja",
    "nikkel": "ja", "aluminium": "ja", "sink": "ja", "bly": "ja",
    "tinn": "ja", "kull": "ja", "ttf": "ja", "palmeolje": "ja",
    "brent": "nei", "wti": "nei", "henryhub": "nei", "kakao": "nei",
    "jernmalm": "ukjent", "laks": "ukjent",
}
NAVN = {
    "brent": "Brent", "wti": "WTI", "henryhub": "Henry Hub", "gold": "Gull",
    "uran": "Uran", "laks": "Laks", "oljeservice": "Oljeservice",
    "kobber": "Kobber", "nikkel": "Nikkel", "aluminium": "Aluminium",
    "sink": "Sink", "bly": "Bly", "tinn": "Tinn", "jernmalm": "Jernmalm",
    "kull": "Kull", "ttf": "TTF", "kakao": "Kakao", "palmeolje": "Palmeolje",
}


def _ord(p):
    if p is None:
        return "ukjent"
    # Grensene er satt slik at «uvanlig» betyr omtrent en av ti maaneder, ikke
    # en av fire: 78. persentil er ikke uvanlig urolig.
    if p < 10:
        return "uvanlig rolig"
    if p < 40:
        return "roligere enn vanlig"
    if p <= 60:
        return "normal uro"
    if p <= 90:
        return "mer urolig enn vanlig"
    return "uvanlig urolig"


def beregn(priser_csv, note=print):
    """priser_csv: innholdet i serier/priser_mnd.csv som tekst."""
    raa = defaultdict(list)
    for rad in csv.DictReader(io.StringIO(priser_csv)):
        try:
            raa[rad["segment"]].append((rad["t"], float(rad["real"])))
        except (KeyError, TypeError, ValueError):
            continue

    rader, siste_mnd = [], ""
    for seg, rows in raa.items():
        rows.sort()
        if len(rows) < MIN_HIST + VOL_VINDU + 2:
            continue
        t = [x[0] for x in rows]
        p = [x[1] for x in rows]
        if min(p) <= 0:
            continue
        import math
        lr = [math.log(x) for x in p]
        r = [lr[i] - lr[i - 1] for i in range(1, len(lr))]

        def sd(xs):
            if len(xs) < 2:
                return None
            m = sum(xs) / len(xs)
            return math.sqrt(sum((x - m) ** 2 for x in xs) / len(xs))

        # KAUSALT: vol ved maaned i bruker bare de 12 maanedene FOER i
        vol = [None] * len(p)
        for i in range(VOL_VINDU + 1, len(p)):
            vol[i] = sd(r[i - VOL_VINDU - 1: i - 1])
        kjent = [v for v in vol if v is not None]
        if len(kjent) < MIN_HIST or vol[-1] is None:
            continue
        pers = 100.0 * sum(1 for v in kjent if v <= vol[-1]) / len(kjent)
        rader.append({
            "segment": seg,
            "navn": NAVN.get(seg, seg),
            "persentil": round(pers, 0),
            "vol_12m": round(100 * vol[-1], 2),
            "ord": _ord(pers),
            "vedvarende": VEDVARENDE.get(seg, "ukjent"),
            "paalitelig": VEDVARENDE.get(seg, "ukjent") == "ja",
            "siste": t[-1],
            "maaneder": len(kjent),
        })
        siste_mnd = max(siste_mnd, t[-1])

    rader.sort(key=lambda x: -x["persentil"])
    if not rader:
        note("   kontekst volpersentil: ingen raavarer regnet")

    ikke_vedv = [x["navn"] for x in rader if x["vedvarende"] == "nei"]
    ukjent = [x["navn"] for x in rader if x["vedvarende"] == "ukjent"]
    upaa = ikke_vedv + ukjent
    return {
        "oppdatert": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
        "siste_maaned": siste_mnd,
        "vindu_mnd": VOL_VINDU,
        "hva": "Hvor urolig hver råvare er nå, målt mot sin egen historikk. "
               "Sier ingenting om retning og endrer ingen skår.",
        "bruk": "Bruk feltet til REKKEFØLGE når flere signaler konkurrerer om "
                "samme kapital, og til et lite vektskift innenfor vekten du "
                "likevel hadde tenkt. Ikke som filter: å droppe de rolige "
                "inngangene koster halvparten av handlene for rundt 5 "
                "prosentpoeng på medianen.",
        "horisont": "Forskjellen handler om TEMPO, ikke om total avkastning. Målt "
                    "25.12.2026 på sju horisonter: nesten ingenting på 6 og 12 "
                    "måneder (+0,4 og +1,5 prosentpoeng), topp på 24 måneder "
                    "(+10,5), fortsatt der på 36 og 48, og BORTE på 60 "
                    "måneder, der rolige gir +19,8 % og urolige +18,4 %. De "
                    "møtes altså. En rolig bunn er ikke en dårlig bunn, den er "
                    "en LANGSOM bunn. Har du fem år, spiller uroen liten rolle; "
                    "har du to til fire, spiller den en rolle.",
        "styrke": "Fem uavhengige kutt peker samme vei, alle mellom rho +0,08 og "
                  "+0,17. Men effekten er ikke bred: bare 18 av 33 aksjeserier "
                  "har positiv sammenheng, tegntest p = 0,36. Liten og ekte nok "
                  "til å rangere etter, for liten til å styre på.",
        "upaalitelige": upaa,
        "ikke_vedvarende": ikke_vedv,
        "ukjent": ukjent,
        "merknad": "Volatiliteten ved en måned bruker bare de 12 månedene FØR, "
                   "og persentilen måles mot råvarens egen historikk. "
                   "Persentilen har bare prognoseinnhold der volatiliteten er "
                   "VEDVARENDE, og der skilles det mellom to ting. I " +
                   (", ".join(ikke_vedv) if ikke_vedv else "ingen") +
                   " er det MÅLT at uroen ikke henger sammen fra år til år, med "
                   "nok data til å si det. I " +
                   (", ".join(ukjent) if ukjent else "ingen") +
                   " er serien for kort til å avgjøre: der betyr merket «vi vet "
                   "ikke», ikke «det virker ikke». Jernmalm har bare 16 "
                   "tolvmånedersvinduer, og da kan ikke målingen skille 0,04 "
                   "fra gullets 0,42. I begge gruppene skal tallet leses, men "
                   "ikke handles på. Forskjellen er at «ukjent» kan bli "
                   "«vedvarende» når serien blir lengre. "
                   "Ingen anbefalt vekt står her, av samme grunn som i "
                   "tilstandsfeltet: et råd på et dashbord ser ut som belegg. "
                   "Kilde: bordets egen serie priser_mnd.csv, ingen nye kilder.",
        "raavarer": rader,
    }


def kjor(lager, note=print):
    try:
        priser = lager.les("serier/priser_mnd.csv")[0]
        if not priser:
            note(f"   kontekst {FIL}: priser_mnd.csv mangler, ikke skrevet")
            return
        ut = beregn(priser, note)
        if not ut["raavarer"]:
            note(f"   kontekst {FIL}: ingen raavarer regnet, ikke skrevet")
            return
        tekst = json.dumps(ut, ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(FIL)
        if t is None:
            lager.opprett(FIL, tekst)
        elif t != tekst:
            lager.erstatt(FIL, tekst, sha)
        note(f"   kontekst {FIL}: skrevet, {len(ut['raavarer'])} raavarer")
    except Exception as e:                                        # noqa: BLE001
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    import os
    rot = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(rot, "serier/priser_mnd.csv"), encoding="utf-8") as f:
        print(json.dumps(beregn(f.read()), ensure_ascii=False, indent=1))
