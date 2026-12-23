# ---------------------------------------------------------------------------
# kontekst_tilstand: tilstandsfeltet oeverst paa dashbordet (Frodes bestilling
# 23.12.2026). KONTEKST, ikke en skaar, ikke testet som signal, og ikke
# shadow-data. Samme status som kontekst_regime.
#
# HVA DET SVARER PAA. Bordet leter etter bunner i raavarer med 24 maaneders
# horisont. Da er det nyttig aa vite hvilket bein de store markedene staar i:
# et modent oksemarked i aksjer er en annen bakgrunn for en raavarebunn enn et
# friskt. Feltet sier hvilket bein, og hvor gammelt det er. Ikke mer.
#
# TO SKALAER, og det er med vilje. sonde_kjor_rytme_terskel (23.12.2026) viste
# at sikksakkterskelen bestemmer hva man maaler:
#   0,08 logpoeng gir puls 9 mnd  -> kortsiktig svingning, det taktiske bildet
#   0,30 logpoeng gir puls 31 mnd -> vendepunktene blir 1987, dotcom og
#                                    finanskrisen, altsaa de ekte syklusene
# Feltet viser SYKLUS (0,30) foerst, fordi bordets horisont er 24 maaneder, og
# KORT (0,08) som tilleggstall. Ett tall alene ville vaert misvisende.
#
# INGEN VEKTER, HELLER IKKE FOR S&P. tilstand.py regner ogsaa ut en
# allokeringsvekt. Den staar IKKE her, og det er maalt, ikke antatt.
#   1) sonde_kjor_varighet_marked (23.12.2026): moensteret bak vektene bestod
#      bare for S&P av ni markeder i fire aktivaklasser. For raavarer er
#      fortegnet MOTSATT, olje gir +41 % etter et langt fall.
#   2) Og S&P bestaar ikke den kontrollen som teller. Vektregelen ser ut til aa
#      kutte stoerste fall fra 53 % til 41 %. Men trekker man vektene om paa
#      slump, saa eksponeringen er den samme og bare TIMINGEN oedelegges, gir
#      2000 trekk median 41... 44 % med baand 36 til 54. De ekte 41 % ligger
#      INNENFOR. Fallet blir mindre fordi regelen holder mindre aksjer, ikke
#      fordi den treffer: full vekt bare 54 % av maanedene, halv vekt 42 %.
#      Den er ogsaa ustabil: 1985-2005 gir 41 % mot 46 % og KOSTER avkastning
#      (8,1 mot 9,7 % i aaret), mens 2006-2026 gir 28 % mot 53 %.
# Et tall paa et dashbord blir brukt. Derfor staar det ingen vekt her for noe
# marked. Feltet beskriver hvor vi staar, det gir ikke et raad.
#
# GULL leses fra bordets egen serie (serier/priser_mnd.csv), ikke fra Yahoo:
# GC=F har 44 hull, og hullene snudde gulltilstanden fra frisk nedtur til
# malende bjoern da de ble fjernet. Se LOGG 23.12.2026 16:01.
#
# KAUSALT. Tilstanden ved t bruker bare data til og med t. Et bein snur foerst
# naar kursen har beveget seg terskelen mot loepende ytterpunkt, saa feltet kan
# ikke lese et vendepunkt i ettertid slik en klassisk sikksakk gjoer.
#
# ALDEREN regnes i KALENDERMAANEDER, ikke i barer: en serie med hull ville
# ellers lese et to maaneder gammelt bein som ett.
#
# TIDSFORUTSETNINGER (skillen tid-i-finans): Yahoo interval=1mo med
# period1/period2. range=max er IKKE brukt: det gir kvartalsbarer, maalt
# 23.12.2026. Dato leses i boersens egen tidssone. Yahoo serverer ^GSPC bare
# fra 1985-01 gjennom denne inngangen. ^OSEBX og ^OSEAX gir HTTP 404; OBX.OL
# virker og har lengst historikk.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import time
from zoneinfo import ZoneInfo

# I ROTA, ikke under serier/: dashbord/bygg.py leser kontekstfilene derfra
# (regime.json, handel.json, laks_biomasse.json ligger alle der).
FIL = "tilstand.json"
NY = ZoneInfo("America/New_York")
OSLO = ZoneInfo("Europe/Oslo")
SYKLUS, KORT = 0.30, 0.08
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

MARKEDER = [
    ("^GSPC", "S&P 500", "America/New_York"),
    ("OBX.OL", "Oslo OBX", "Europe/Oslo"),
    ("GULL", "Gull", "America/New_York"),
]


def _mnr(aar, mnd):
    return aar * 12 + mnd


def _yahoo(sym, tz, note):
    import requests
    boers = ZoneInfo(tz)
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    feil = None
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={p2}&interval=1mo", headers=UA, timeout=60)
            if r.status_code == 200:
                d = r.json()["chart"]["result"][0]
                ut = {}
                for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]):
                    if c is None:
                        continue
                    da = dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(boers).date()
                    ut[_mnr(da.year, da.month)] = float(c)
                return ut
            feil = f"HTTP {r.status_code}"
        except Exception as e:                                    # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    note(f"   tilstand: {sym} ikke hentet ({feil})")
    return None


def _gull(priser_tekst):
    """Bordets egen gullserie. Nominell pris, hele maaneder, null hull."""
    linjer = priser_tekst.strip().split("\n")
    h = linjer[0].split(",")
    i_seg, i_t, i_nom = h.index("segment"), h.index("t"), h.index("nom")
    ut = {}
    for rad in linjer[1:]:
        f = rad.split(",")
        if len(f) <= max(i_seg, i_t, i_nom) or f[i_seg] != "gold":
            continue
        try:
            ut[_mnr(int(f[i_t][:4]), int(f[i_t][5:7]))] = float(f[i_nom])
        except ValueError:
            continue
    return ut or None


def _mnd_tekst(n):
    return f"{n // 12}-{n % 12:02d}" if n % 12 else f"{(n - 1) // 12}-12"


def tilstand(serie, terskel):
    """KAUSAL. serie er {maanedsnummer: pris}. Returnerer dict eller None.

    ALDEREN MAALES MOT SERIENS EGEN MEDIANBEINLENGDE paa denne terskelen, ikke
    mot faste grenser. Faste grenser paa 3 og 12 maaneder er laget for 8
    logpoeng, der medianbeinet er rundt 9 maaneder. Paa 30 logpoeng er
    medianbeinet rundt 31, og da ville ALT lest «moden». Et selvkalibrerende
    maal virker paa begge skalaer, og «moden» betyr det samme begge steder:
    eldre enn seriens egne bein pleier aa bli.

    BEKREFTET, ikke startet: et bein regnes fra maaneden vendingen ble
    BEKREFTET, altsaa da kursen hadde beveget seg terskelen fra ytterpunktet.
    Det er det et kausalt maal kan vite. Ytterpunktet selv laa foer, og paa 30
    logpoeng kan det ligge et halvt aar foer: bunnen i februar 2009 ble foerst
    bekreftet i august. Derfor heter feltet bekreftet og ikke fra.
    """
    import math
    if not serie or len(serie) < 24:
        return None
    nr = sorted(serie)
    lp = [math.log(serie[m]) for m in nr]
    r, ytter, start = 0, lp[0], 0
    skifter = []
    for i in range(1, len(lp)):
        if r >= 0 and lp[i] <= ytter - terskel:
            if r != 0:
                skifter.append(nr[i] - nr[start])
            r, ytter, start = -1, lp[i], i
        elif r <= 0 and lp[i] >= ytter + terskel:
            if r != 0:
                skifter.append(nr[i] - nr[start])
            r, ytter, start = 1, lp[i], i
        elif r > 0:
            ytter = max(ytter, lp[i])
        elif r < 0:
            ytter = min(ytter, lp[i])
    if r == 0:
        return {"retning": "ukjent", "ord": "for kort serie til et bein",
                "alder": None, "bekreftet": None, "endring": None,
                "skifte": None, "median_bein": None}
    alder = nr[-1] - nr[start]
    med = sorted(skifter)[len(skifter) // 2] if skifter else None
    if med and med > 0:
        f = alder / med
        trinn = ("frisk" if f < 0.33 else "ung" if f < 1.0
                 else "moden" if f < 2.0 else "langvarig")
    else:
        trinn = "ukjent lengde"
    ord_ = {"frisk": "friskt fall", "ung": "ung nedtur", "moden": "moden nedtur",
            "langvarig": "langvarig fall"}[trinn] if r < 0 and trinn in (
        "frisk", "ung", "moden", "langvarig") else (
        {"frisk": "frisk vending", "ung": "ung opptur", "moden": "moden opptur",
         "langvarig": "langvarig opptur"}[trinn] if trinn in (
            "frisk", "ung", "moden", "langvarig") else trinn)
    return {"retning": "NED" if r < 0 else "OPP", "ord": ord_, "alder": alder,
            "bekreftet": _mnd_tekst(nr[start]),
            "endring": round(100 * (serie[nr[-1]] / serie[nr[start]] - 1), 1),
            "skifte": round(math.exp(ytter + (terskel if r < 0 else -terskel)), 2),
            "median_bein": med}


def beregn(priser_tekst, note=print):
    rader = []
    for sym, navn, tz in MARKEDER:
        serie = _gull(priser_tekst) if sym == "GULL" else _yahoo(sym, tz, note)
        if not serie:
            continue
        s, k = tilstand(serie, SYKLUS), tilstand(serie, KORT)
        if not s:
            continue
        nr = sorted(serie)
        rader.append({"marked": navn, "symbol": sym,
                      "kurs": round(serie[nr[-1]], 2),
                      "siste": _mnd_tekst(nr[-1]), "syklus": s, "kort": k})
    # TO TIDSSTEMPLER, og det er noedvendig.
    #   oppdatert       UTC. dashbord/bygg.py sammenligner dette feltet med
    #                   datoen i index.json, og priser.py stempler index.json
    #                   med pd.Timestamp.utcnow(). Den foerste ukentlige
    #                   kjoeringen gaar 00:48 UTC, altsaa 01:48 norsk vintertid:
    #                   et NORSK stempel ville lest en dag fram og blitt avvist
    #                   nettopp i den kjoeringen som oftest kommer igjennom.
    #   oppdatert_norsk Norsk tid, til visning. Prosjektets regel er at alt
    #                   Frode ser staar i norsk tid.
    # Begge kommer fra samme oeyeblikk, saa de kan ikke komme i utakt.
    naa_utc = dt.datetime.now(dt.timezone.utc)
    return {
        "id": "tilstand",
        "oppdatert": naa_utc.strftime("%Y-%m-%d %H:%M"),
        "oppdatert_norsk": naa_utc.astimezone(OSLO).strftime("%Y-%m-%d %H:%M"),
        "terskel_syklus": SYKLUS, "terskel_kort": KORT,
        "markeder": rader,
        "hva": "Hvilket bein de store markedene står i, og hvor gammelt det er. "
               "Bakgrunn for å lese bordet, ikke et signal.",
        "merknad": "Syklus bruker 30 logpoeng, som gir vendepunkter på 1987, "
                   "dotcom og finanskrisen. Kort bruker 8 logpoeng og fanger "
                   "svingninger innenfor syklusen. Alderen måles mot seriens "
                   "egen medianbeinlengde på samme terskel, så «moden» betyr "
                   "det samme på begge skalaer. Beinet regnes fra måneden "
                   "vendingen ble bekreftet, ikke fra ytterpunktet selv: det "
                   "er det et kausalt mål kan vite.",
        "ingen_vekt": "Det er målt, ikke antatt. "
                      "Mønsteret bak en vektregel besto bare for S&P av ni "
                      "markeder i fire aktivaklasser; for råvarer er fortegnet "
                      "motsatt, olje gir +41 % etter et langt fall. Og S&P "
                      "består ikke den avgjørende kontrollen: trekker man "
                      "vektene om på slump, så eksponeringen er den samme og "
                      "bare timingen ødelegges, ligger det ekte største fallet "
                      "på 41 % inne i slumpens eget bånd på 36 til 54 %. "
                      "Fallet blir mindre fordi regelen holder mindre aksjer, "
                      "ikke fordi den treffer.",
        "kilder": "S&P 500 og Oslo OBX: Yahoo. Gull: bordets egen serie "
                  "priser_mnd.csv, fordi GC=F har 44 hull.",
    }


def kjor(lager, note=print):
    try:
        priser = lager.les("serier/priser_mnd.csv")[0]
        ut = beregn(priser, note)
        if not ut["markeder"]:
            note(f"   kontekst {FIL}: ingen markeder hentet, ikke skrevet")
            return
        tekst = json.dumps(ut, ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les(FIL)
        if t is None:
            lager.opprett(FIL, tekst)
        elif t != tekst:
            lager.erstatt(FIL, tekst, sha)
        note(f"   kontekst {FIL}: skrevet, {len(ut['markeder'])} markeder")
    except Exception as e:                                        # noqa: BLE001
        note(f"   kontekst {FIL} feilet: {type(e).__name__}: {str(e)[:80]}")


if __name__ == "__main__":
    import os
    rot = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(rot, "serier/priser_mnd.csv"), encoding="utf-8") as f:
        print(json.dumps(beregn(f.read()), ensure_ascii=False, indent=1))
