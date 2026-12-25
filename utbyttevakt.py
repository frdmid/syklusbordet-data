# ---------------------------------------------------------------------------
# utbyttevakt: kommende ex-datoer paa Oslo Boers med store utbytter.
#
# Brukes to steder:
#   - som signalet «utbytte» i Nattsignaler, via bygg_liste() som kalles fra
#     dram_dashbord.py
#   - som egen liste:  py -X utf8 utbyttevakt.py   skriver
#     notater/vaktliste_utbytte.md
#
# HVA DEN BYGGER PAA. sonde_kjor_utbyttefangst4 (25.12.2026) maalte kjoep i
# sluttauksjonen dagen foer ex-dato og salg i aapningsauksjonen paa ex-dato,
# 1056 hendelser over 27 aar. Alle seks kriterier bestod, stabilitetskravet
# inkludert, og effekten skalerer monotont med utbyttets stoerrelse. Men den
# har krympet:
#     2000 til 2020   +1,12 %   (155 hendelser)
#     2021 til 2024   TATT UT, utbyttedatoen er en dag for sein, se under
#     2025 og 2026    +0,86 %   (58)
# I snittflaten under, utbytte over 3 % i den likvide halvparten, ga 2025 og
# 2026 +0,86 % per handel etter 0,073 % i kostnader. Det er tallet vakten
# oppgir, ikke det historiske. Ved 0,60 % i kostnader er de to siste aarene
# negative.
#
# DETTE ER EN VAKT, IKKE EN ANBEFALING. Den sier hvor hendelsene er, ikke at de
# boer handles. Ingen av Nattsignalers regler er bevist.
#
# FILTRENE, OG HVORFOR:
#   MIN_Y 3 %    under det er maalt netto for liten til aa baere kostnadene:
#                1-2 % gir 0,60 % og 2-3 % gir 0,78 % i hele materialet
#   MAKS_Y 15 %  Frodes filter 25.12.2026: over det er det kapitalnedsettelser
#                og likvidasjonsutbytter, ikke vanlig utbytte
#   MAKS_SPENN   bare den likvide halvparten, median daglig spenn under
#                3,05 %. Effekten er stoerre i illikvide papirer (1,64 % mot
#                1,21 %), men der er 0,073 % i kostnad urealistisk lavt og
#                auksjonen tynn.
#
# LISTEN ER TOM MESTEPARTEN AV AARET, OG DET ER NORMALT. Paa Oslo Boers
# annonseres de store aarlige utbyttene i februar og mars, etter
# aarsresultatene, med ex-dato i april og mai. 25.12.2026 fantes bare tre
# annonserte ex-datoer i hele det likvide universet, og ingen over 3 %.
# Tom liste er altsaa ikke en feil og skal aldri meldes som en.
#
# KILDER. Ex-datoer fra stockanalysis.com, som oppgir ex-dato,
# registreringsdato og betalingsdato hver for seg. Kontrollert 25.12.2026 mot
# Yahoo paa 30 papirer og 420 ex-datoer: 419 stemte med null dagers avvik.
# Kurser fra Yahoo. Likviditet fra sondens mellomlager, med LIKVIDE som fast
# liste saa vakten ikke trenger mellomlageret for aa virke.
#
# TID (skillen tid-i-finans). «I dag» er datoen i Europe/Oslo fra zoneinfo.
# Ex-datoene er kalenderdatoer for Oslo Boers. Boersen har sluttauksjon 16:20
# og aapningsauksjon 09:00 norsk tid, saa begge kursene i handelen er
# auksjonskurser en ordre faktisk kan treffe. KJOEPSDAGEN er siste handelsdag
# FOER ex-dato, og den regnes med boerskalenderen under, ikke bare ved aa
# hoppe over helg: rundt paaske og 17. mai ville det gitt feil dag.
#
# BOERSKALENDEREN ER TESTET MOT FASIT. 25.12.2026 ble den kjoert mot 6841
# faktiske handelsdager fra 2000 til 2026, hentet fra kursene selv:
#     kalenderen sa stengt, boersen var aapen:  15
#     kalenderen sa aapen, boersen var stengt:   0
# Null i den retningen som betyr noe for kjoepsdagen. De 15 ligger i 2005,
# 2006 og skjaertorsdag 2017, og er utfyllingsrader hos Yahoo, ikke handel:
# skjaertorsdag 2017 hadde 120 papirer med aapning = slutt = forrige slutt og
# null med ekte bevegelse. Langfredag 2026 har ingen rader i det hele tatt,
# som er riktig.
#
# UTESTET FORUTSETNING. At Yahoos aapningskurs kan treffes i auksjonen.
# Kontrollert er bare at aapningen avviker fra forrige slutt paa minst 80 % av
# dagene. Dybden i auksjonen maa sjekkes manuelt foer en ordre.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import re
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

UA = {"User-Agent": "Mozilla/5.0 (research script)"}
OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UT = os.path.join(ROT, "notater", "vaktliste_utbytte.md")
MIN_Y, MAKS_Y = 0.03, 0.15
MAKS_SPENN = 0.0305
FRAM_DAGER = 120
NETTO_ANSLAG_PST = 0.86
# Vakten hentes paa nytt naar listen er eldre enn dette. 8 timer er valgt
# slik at 07:30 henter, 08:45 og 08:55 gjenbruker, og 17:45 henter paa nytt.
# Den siste hentingen er poenget: en handel gjort i gaar 16:20 og lukket i
# dag 09:00 blir foerst gjennomfoert naar Yahoo har dagens aapning, og da
# skal den inn i telleverket samme kveld og ikke foerst dagen etter.
MAKS_ALDER_TIMER = 8

# Tak paa plassen i dokumentet, som har 256 KiB og var 92 % fullt 25.12.2026.
MAKS_KOMMENDE, MAKS_OEVRIGE, MAKS_HANDLER = 25, 5, 60

# Registreringen, som de andre reglene i Nattsignaler.
START = "2026-12-25"
KRAV = 30
PAPIR = "Flere"
NAVN = "Utbyttefangst Oslo Børs"
FANE = "Utbytte"
# Samme kostnad som de andre Oslo-reglene: Nordnet Gold i Norden, 39 kroner
# hver vei, som paa 10 000 euro er 0,073 % tur-retur. Spreaden kommer i
# tillegg og staar for seg paa bordet, slik den gjoer for de andre.
KOST_PST = 0.073

# Fra sonde_kjor_utbyttefangst4, rettet 25.12.2026 etter kontrollen under.
# Snittflaten: utbytte 3 til 15 % av kursen, den likvide halvparten, 0,073 %.
# handler/treffrate/netto_snitt maaler handelen slik den faktisk gjoeres, uten
# fratrekk for papirets vanlige nattbevegelse, slik de andre fanene ogsaa gjoer.
# netto_snitt_kontroll er det samme MED fratrekk.
#
# AARENE 2021 TIL 2024 ER TATT UT, OG SKAL IKKE LEGGES INN IGJEN.
# Kontroll 25.12.2026: for hver hendelse ble det maalt hvor mye av utbyttet som
# faktisk trekkes fra kursen, og paa hvilken dag. Median rho:
#               cum-dagen   natten inn i ex-dato   ex-dagen   de tre til sammen
#   2000-2020      -0,01            0,82             0,07           0,93
#   2021-2024       0,84           -0,06             0,16           0,98
#   2025-2026      -0,03            0,87             0,17           1,01
# I 2021-2024 ligger hele fallet paa CUM-DAGEN: utbyttedatoen er systematisk
# EN DAG FOR SEIN i de aarene, hos Yahoo og hos stockanalysis. Kjoepet skjedde
# da etter at fallet alt var tatt, og utbyttet ble kreditert likevel. De 77
# hendelsene ga tilsynelatende +4,79 % hver og var ren bokfoeringsfeil.
# Rundene en til fire maalte alle dette uten aa se det: runde fire verifiserte
# at de to kildene er ENIGE om datoen, ikke at kursen faller paa den dagen.
# De to rene blokkene er uavhengige og stemmer: +1,12 % over 21 aar, saa
# +0,86 % naa. Det er funnet.
I_UTVALGET = {
    "handler": 213, "treffrate": 75.6, "netto_snitt": 1.05, "median_pst": 0.60,
    "netto_snitt_kontroll": 1.01, "uten_beste_pst": 1.02,
    "p": 1.56e-16, "korr": 0.198,
    "fra": "2000", "til": "2026", "papirer": 30,
    "per_periode": [
        {"periode": "2000-2020", "handler": 155, "netto_pst": 1.12, "treffrate": 74.8},
        {"periode": "2025-2026", "handler": 58, "netto_pst": 0.86, "treffrate": 77.6},
    ],
}
IUTVALGET_OM = (
    "213 hendelser, 30 papirer. Årene 2021 til 2024 er tatt ut: der ligger "
    "hele kursfallet på cum-dagen, fordi utbyttedatoen er en dag for sein i "
    "begge kildene, og de 77 hendelsene var bokføringsfeil, ikke avkastning. "
    "Det som står igjen, er to uavhengige blokker som stemmer med hverandre: "
    "+1,12 % over 21 år, så +0,86 % nå. Fratrekk for papirets vanlige natt "
    "endrer lite, +1,01 %, og uten den beste handelen står +1,02 %. Snittet "
    "har en høyre hale, så medianen på 0,60 % er det realistiske tallet. "
    "Mekanismen er at kursen bare faller rundt 85 % av utbyttet, ikke hele. "
    "Regelen er ikke bevist og krever 30 nye handler, som ved rundt 29 "
    "kvalifiserende hendelser i året tar om lag et år.")

# Den likvide halvparten, median daglig spenn under 3,05 %, maalt 25.12.2026
# paa hele kurshistorikken. Fast liste, saa vakten virker uten mellomlageret.
LIKVIDE = [
    "AKER.OL", "AKRBP.OL", "AUSS.OL", "BAKKA.OL", "BONHR.OL", "BOUV.OL",
    "DNB.OL", "DOFG.OL", "EQNR.OL", "GJF.OL", "GSF.OL", "HAFNI.OL",
    "KIT.OL", "KOG.OL", "LSG.OL", "MOWI.OL", "MPCC.OL", "NHY.OL",
    "NORBT.OL", "NORCO.OL", "NSKOG.OL", "ORK.OL", "PLSV.OL", "PROT.OL",
    "PUBLI.OL", "SALM.OL", "SATS.OL", "SCHA.OL", "SNTIA.OL", "SOFF.OL",
    "SRBNK.OL", "STB.OL", "SUBC.OL", "TEL.OL", "VAR.OL", "WAWI.OL",
    "YAR.OL",
]


# ------------------------------------------------------------ boerskalender
def paaskedag(aar):
    """Anonym gregoriansk algoritme."""
    a = aar % 19
    b, c = divmod(aar, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    el = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * el) // 451
    md, dag = divmod(h + el - 7 * m + 114, 31)
    return dt.date(aar, md, dag + 1)


def stengte_dager(aar):
    """Dagene Oslo Boers holder stengt. Testet mot fasit, se filhodet."""
    p = paaskedag(aar)
    s = {dt.date(aar, 1, 1), dt.date(aar, 5, 1), dt.date(aar, 5, 17),
         dt.date(aar, 12, 24), dt.date(aar, 12, 25), dt.date(aar, 12, 26),
         dt.date(aar, 12, 31)}
    # skjaertorsdag, langfredag, 2. paaskedag, Kristi himmelfart, 2. pinsedag
    s.update(p + dt.timedelta(days=k) for k in (-3, -2, 1, 39, 50))
    return s


def handelsdag(d):
    return d.weekday() < 5 and d not in stengte_dager(d.year)


def forrige_handelsdag(d):
    d -= dt.timedelta(days=1)
    while not handelsdag(d):
        d -= dt.timedelta(days=1)
    return d


# ------------------------------------------------------------ kilder
def _hent(u, forsok=3):
    for i in range(forsok):
        try:
            return urllib.request.urlopen(
                urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception:
            if i < forsok - 1:
                time.sleep(1.5 * (i + 1))
    return None


def ex_datoer(tick):
    h = _hent(f"https://stockanalysis.com/quote/osl/{tick}/dividend/")
    if h is None:
        return None
    h = h.decode("utf-8", "replace")
    i = h.find("<table")
    if i < 0:
        return []
    t = h[i:]
    t = t[:t.find("</table>")]
    ut = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        c = [re.sub(r"<[^>]+>", "", x).strip()
             for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(c) < 2:
            continue
        try:
            d = dt.datetime.strptime(c[0], "%b %d, %Y").date()
        except ValueError:
            continue
        m = re.match(r"([\d.]+)\s*([A-Z]{3})?", c[1])
        if m:
            ut.append({"ex": d, "belop": float(m.group(1)),
                       "valuta": m.group(2) or ""})
    return ut


def dagsbarer(sym, dager=400):
    """{dato: (aapning, slutt)} i raa kurser, datoen lest i Europe/Oslo.
    RAA, aldri adjclose: adjclose har alt trukket ut utbyttet, saa fallet
    ville vaert null per konstruksjon."""
    j = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?period1={int(time.time()) - dager * 86400}"
              f"&period2={int(time.time())}&interval=1d")
    if j is None:
        return None
    try:
        res = json.loads(j)["chart"]["result"][0]
        q = res["indicators"]["quote"][0]
        ut = {}
        for t, a, c in zip(res["timestamp"], q["open"], q["close"]):
            if not a or not c:
                continue
            d = dt.datetime.fromtimestamp(t, dt.timezone.utc).astimezone(OSLO).date()
            ut[d.isoformat()] = (float(a), float(c))
        return ut
    except Exception:
        return None


def siste_kurs(barer):
    if not barer:
        return None
    return barer[max(barer)][1]


# ------------------------------------------------------------ selve vakten
OM = ("Kommende ex-datoer med store utbytter. Kjøp i sluttauksjonen 16:20 "
      "siste handelsdag før ex-dato, salg i åpningsauksjonen 09:00 på "
      "ex-dato. Målt 2025 og 2026 i denne snittflaten: +"
      + f"{NETTO_ANSLAG_PST:.2f}".replace(".", ",")
      + " prosent per handel etter 0,073 prosent i kostnader. Vakt, ikke "
      "anbefaling. Tom liste er normalt: de store årlige utbyttene på Oslo "
      "Børs annonseres i februar og mars, med ex-dato i april og mai.")


def _fersk(forrige, naa):
    """Forrige dokuments liste, hvis den er fra i dag. Ex-datoer endrer seg
    ikke i loepet av en dag, og tre morgenrutiner skal ikke hente tre ganger."""
    if not isinstance(forrige, dict):
        return None
    o = forrige.get("oppdatert")
    if not isinstance(o, str):
        return None
    try:
        t = dt.datetime.strptime(o, "%Y-%m-%d %H:%M").replace(tzinfo=OSLO)
    except ValueError:
        return None
    if (naa - t).total_seconds() > MAKS_ALDER_TIMER * 3600:
        return None
    h = forrige.get("hendelser")
    return h if isinstance(h, list) else None


def bygg_liste(forrige=None, papirer=None, logg=False, start=None):
    """Vakten som dict, klar til Nattsignalers dokument.

    Henter ex-datoer fra START (regelens startdato) og 120 dager fram, saa den
    samme hentingen baade fyller vaktlisten og gir telleverket de hendelsene
    som alt er gjennomfoert. Hendelser som ligger bak i tid faar netto_pst
    regnet fra faktiske kurser: kjoep i sluttauksjonen siste handelsdag foer
    ex-dato, salg i aapningsauksjonen paa ex-dato."""
    naa = dt.datetime.now(OSLO)
    idag = naa.date()
    start = start or START
    fra = dt.date.fromisoformat(start)
    grunn = {"id": "utbytte", "oppdatert": naa.strftime("%Y-%m-%d %H:%M"),
             "om": OM, "netto_anslag_pst": NETTO_ANSLAG_PST,
             "min_y_pst": 100 * MIN_Y, "maks_y_pst": 100 * MAKS_Y,
             "start": start, "kost_pst": KOST_PST,
             "kilde": "stockanalysis.com, ex-datoer; Yahoo, kurser"}

    hendelser = _fersk(forrige, naa)
    if hendelser is not None:
        grunn["oppdatert"] = forrige["oppdatert"]
        grunn["gjenbrukt"] = True
    else:
        hendelser, feilet = [], 0
        liste = papirer if papirer is not None else LIKVIDE
        for k, sym in enumerate(liste, 1):
            rader = ex_datoer(sym.replace(".OL", ""))
            if rader is None:
                feilet += 1
                continue
            aktuelle = [h for h in rader
                        if fra <= h["ex"] <= idag + dt.timedelta(days=FRAM_DAGER)]
            if not aktuelle:
                time.sleep(0.25)
                continue
            barer = dagsbarer(sym)
            time.sleep(0.2)
            kurs = siste_kurs(barer)
            if not kurs:
                feilet += 1
                time.sleep(0.25)
                continue
            for h in aktuelle:
                kjop = forrige_handelsdag(h["ex"])
                rad = {"papir": sym.replace(".OL", ""), "sym": sym,
                       "ex_dato": h["ex"].isoformat(),
                       "kjop_dato": kjop.isoformat(),
                       "belop": round(h["belop"], 4), "valuta": h["valuta"]}
                # Er hendelsen gjennomfoert, regnes den paa de FAKTISKE
                # kursene: cum-slutt paa kjoepsdagen og aapning paa ex-dato.
                b_kjop = (barer or {}).get(kjop.isoformat())
                b_ex = (barer or {}).get(h["ex"].isoformat())
                if b_kjop and b_ex:
                    cum, ope = b_kjop[1], b_ex[0]
                    y = h["belop"] / cum
                    rad.update({"kurs": round(cum, 2), "y_pst": round(100 * y, 2),
                                "gjennomfoert": True,
                                "ex_aapning": round(ope, 2),
                                "gap_pst": round(100 * (ope / cum - 1), 2),
                                "netto_pst": round(100 * (ope / cum - 1 + y)
                                                   - KOST_PST, 2)})
                    # DATOVAKT. Feilen som oedela aarene 2021 til 2024 var at
                    # utbyttedatoen laa EN DAG FOR SEIN i kildene: hele fallet
                    # kom paa cum-dagen, og kjoepet skjedde etter det. Den kan
                    # komme tilbake, saa hver gjennomfoert handel maaler selv
                    # hvor fallet laa. rho er andelen av utbyttet natten tok,
                    # rho_cum andelen cum-dagen tok. Ligger fallet paa
                    # cum-dagen og ikke om natten, er datoen mistenkt.
                    b_for = (barer or {}).get(forrige_handelsdag(kjop).isoformat())
                    rho = -(ope / cum - 1) / y if y else None
                    rad["rho"] = round(rho, 2) if rho is not None else None
                    if b_for and b_for[1] > 0 and y:
                        rho_cum = -(cum / b_for[1] - 1) / y
                        rad["rho_cum"] = round(rho_cum, 2)
                        rad["dato_mistenkt"] = bool(rho_cum > 0.5 and rho < 0.3)
                else:
                    y = h["belop"] / kurs
                    rad.update({"kurs": round(kurs, 2), "y_pst": round(100 * y, 2),
                                "gjennomfoert": False})
                rad["passerer"] = bool(MIN_Y <= y <= MAKS_Y)
                hendelser.append(rad)
            time.sleep(0.25)
            if logg and k % 10 == 0:
                print(f"   {k} av {len(liste)} ... {len(hendelser)} treff",
                      file=sys.stderr)
        hendelser.sort(key=lambda x: (x["ex_dato"], x["papir"]))
        grunn["papirer_sjekket"] = len(liste)
        if feilet:
            grunn["kilder_uten_svar"] = feilet

    for h in hendelser:
        h["dager_til_kjop"] = (dt.date.fromisoformat(h["kjop_dato"]) - idag).days

    # GJENNOMFOERTE HANDLER HUSKES, av samme grunn som husk() i
    # dram_dashbord.py finnes, men her er grunnen enda sterkere:
    # stockanalysis gir bare de 20 siste utbyttene per papir, saa en handel
    # som en gang er gjennomfoert, FALLER UT AV KILDEN etter hvert. Uten
    # hukommelse ville telleverket gaa bakover av seg selv. Noekkelen er
    # papir og ex-dato, og en husket handel skrives aldri om.
    husket = {}
    for h in ((forrige or {}).get("handler") or []):
        if isinstance(h, dict) and h.get("papir") and h.get("ex_dato"):
            husket[(h["papir"], h["ex_dato"])] = h
    for h in hendelser:
        if not (h.get("gjennomfoert") and h.get("passerer")):
            continue
        if h["ex_dato"] <= start:
            continue
        husket.setdefault((h["papir"], h["ex_dato"]), {
            "papir": h["papir"], "ex_dato": h["ex_dato"],
            "y_pst": h["y_pst"], "gap_pst": h["gap_pst"],
            "netto_pst": h["netto_pst"], "riktig": bool(h["netto_pst"] > 0)})
    handler = sorted(husket.values(), key=lambda x: (x["ex_dato"], x["papir"]))

    # TAK PAA PLASSEN. Dokumentet har 256 KiB, og det var 92 % fullt da fanen
    # kom til 25.12.2026. Vakten lagrer derfor bare hendelser som ligger
    # FRAMOVER: de gjennomfoerte er alt tatt vare paa i handler, i kortere
    # form. Takene er satt saa de ikke kan bites av telleverket: 60 handler
    # holder til kravet paa 30 med god margin.
    kommende = [h for h in hendelser if h["dager_til_kjop"] >= 0]
    kommende = ([h for h in kommende if h["passerer"]][:MAKS_KOMMENDE]
                + [h for h in kommende if not h["passerer"]][:MAKS_OEVRIGE])
    kommende.sort(key=lambda x: (x["ex_dato"], x["papir"]))
    for h in kommende:
        h.pop("sym", None)
        h.pop("gjennomfoert", None)
    grunn["hendelser"] = kommende
    grunn["handler"] = handler[-MAKS_HANDLER:]
    grunn["kjop_i_dag"] = [h for h in kommende
                           if h["dager_til_kjop"] == 0 and h["passerer"]]
    grunn["kjop_i_morgen"] = [h for h in kommende
                              if h["dager_til_kjop"] == 1 and h["passerer"]]
    grunn["antall_passerer"] = sum(1 for h in kommende if h["passerer"])
    grunn["utloest"] = bool(grunn["kjop_i_dag"])
    return grunn


def teller_utbytte(vakt):
    """Handlene regelen har gitt ETTER startdatoen. Samme form som teller() i
    dram_dashbord.py. Bare gjennomfoerte hendelser som passerte filtrene
    teller, og in-sample-tallene teller ikke, uansett hvor pene de er."""
    liste = [h for h in (vakt.get("handler") or [])
             if h.get("ex_dato", "") > vakt.get("start", START)]
    n = len(liste)
    treff = sum(1 for x in liste if x["riktig"])
    netto = [x["netto_pst"] for x in liste]
    return {"id": "utbytte", "papir": PAPIR, "navn": NAVN, "boers": "Oslo Børs",
            "start": vakt.get("start", START), "maalt_med_kost_pst": KOST_PST,
            "krav": KRAV, "i_utvalget": I_UTVALGET, "fane": FANE,
            "handler": n, "igjen": max(0, KRAV - n), "treff": treff,
            "treffrate": round(100 * treff / n, 1) if n else None,
            "netto_snitt": round(sum(netto) / n, 2) if n else None,
            "netto_sum": round(sum(netto), 2) if n else 0.0,
            # Hvor mange av handlene datovakten mistenker, se bygg_liste.
            # Er dette tallet ikke null, er regelen ikke maalt, den er feil
            # bokfoert, og tallene over skal ikke brukes.
            "dato_mistenkt": sum(1 for x in liste if x.get("dato_mistenkt")),
            "handler_liste": liste[-10:]}


def simulering_utbytte(belop_eur=10000.0, spread_pst=0.25):
    """In-sample-tallene fra sonde_kjor_utbyttefangst4, 25.12.2026. De regnes
    IKKE paa nytt i samleren: 290 hendelser over 27 aar ville krevd henting av
    hele universet hver morgen, og tallene staar fast naar sonden staar fast.
    Formen foelger simuler() i dram_dashbord.py saa fanen kan vise det samme."""
    s = dict(I_UTVALGET)
    kost_eur = belop_eur * KOST_PST / 100
    return {
        "antall": s["handler"], "treff": int(round(s["handler"] * s["treffrate"] / 100)),
        "belop_eur": belop_eur, "kost_eur": round(kost_eur, 1),
        "kost_pst": KOST_PST,
        "snitt_eur": round(belop_eur * s["netto_snitt"] / 100),
        "median_eur": round(belop_eur * s["median_pst"] / 100),
        "sum_eur": round(belop_eur * s["netto_snitt"] / 100 * s["handler"]),
        "med_spread_kost_eur": round(kost_eur + belop_eur * spread_pst / 100),
        "med_spread_sum_eur": round(belop_eur * s["handler"]
                                    * (s["netto_snitt"] - spread_pst) / 100),
        "spread_pst": spread_pst,
        "fra": s["fra"], "til": s["til"], "papirer": s["papirer"],
        "per_periode": s["per_periode"],
        "om": ("I utvalget: de samme hendelsene regelen ble funnet i. Ingen "
               "prognose. Tallene er fra sonden 25.12.2026 og regnes ikke om "
               "i samleren. Snittet bæres av en høyre hale, så medianen på "
               + f"{s['median_pst']:.2f}".replace(".", ",") + " prosent er det "
               "mer realistiske tallet, og «etter kontroll» er det strengeste: "
               "der er papirets egen vanlige nattbevegelse trukket fra, og den "
               "ville kommet uansett."),
    }


def blokk(forrige=None):
    """Hele fanen, klar til listen instrumenter i Nattsignalers dokument.
    Feiler aldri hardt: ved problemer med kilden kommer feltet feil, og resten
    av dokumentet skal skrives som vanlig. Det er motsatt av de andre
    blokkene, og det er med vilje: vakten er en kalender, ikke en maaling
    simuleringene henger paa."""
    try:
        v = bygg_liste(forrige)
    except Exception as e:
        v = {"id": "utbytte", "om": OM, "start": START,
             "oppdatert": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
             "hendelser": [], "kjop_i_dag": [], "kjop_i_morgen": [],
             "kommende": [], "antall_passerer": 0, "utloest": False,
             "feil": f"{type(e).__name__}: {e}"}
    t = teller_utbytte(v)
    return {"id": "utbytte", "papir": PAPIR, "navn": NAVN, "boers": "Oslo Børs",
            "valuta": "NOK", "isin": None, "start": v.get("start", START),
            "krav": KRAV, "i_utvalget": I_UTVALGET, "fane": FANE,
            "maalt_med_kost_pst": KOST_PST,
            "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei",
            "kjoeper": "16:20, sluttauksjonen siste handelsdag før ex-dato",
            "selger": "09:00, åpningsauksjonen på ex-dato",
            "i_utvalget_om": IUTVALGET_OM,
            "vakt": v, "teller": t, "simulering": simulering_utbytte(),
            **({"feil": v["feil"]} if v.get("feil") else {})}


# ------------------------------------------------------------ egen liste
def skriv_markdown(v):
    L = [
        "# Vaktliste: kommende ex-datoer med store utbytter",
        "",
        f"Laget {v['oppdatert']} norsk tid av `utbyttevakt.py`. Kjør skriptet",
        "på nytt for en fersk liste.",
        "",
        "**Dette er en vaktliste, ikke en anbefaling.** Grunnlaget står i",
        "`notater/LOGG.md`, innslaget 25.12.2026 19:10, og i",
        "`sonder/utbyttefangst4.txt`.",
        "",
        "## Handelen",
        "",
        "Kjøp i sluttauksjonen 16:20 siste handelsdag før ex-dato, salg i",
        "åpningsauksjonen 09:00 på ex-dato. Begge er auksjonskurser en ordre",
        "faktisk kan treffe.",
        "",
        "| Periode | Antall | Netto per handel |",
        "| --- | --- | --- |",
        "| 2000 til 2020 | 155 | +1,12 % |",
        "| 2021 til 2024 | 77 | tatt ut, feil dato |",
        "| **2025 og 2026** | **58** | **+0,86 %** |",
        "",
        f"I denne snittflaten, utbytte over {100 * MIN_Y:.0f} % i den likvide",
        f"halvparten, ga 2025 og 2026 **+{NETTO_ANSLAG_PST:.2f} %** per handel",
        "etter 0,073 % i kostnader. Ved 0,60 % i kostnader er de to siste",
        "årene negative.",
        "",
        "## Listen",
        "",
    ]
    h = v.get("hendelser") or []
    if v.get("feil"):
        L += [f"Kilden svarte ikke: {v['feil']}", ""]
    elif not h:
        L += ["Ingen annonserte ex-datoer i vinduet. **Det er normalt.** De",
              "store årlige utbyttene annonseres i februar og mars, etter",
              "årsresultatene, med ex-dato i april og mai.", ""]
    else:
        L += ["| Ex-dato | Kjøp 16:20 | Om | Papir | Utbytte | Kurs | I % | Passerer |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for x in h:
            ex = dt.date.fromisoformat(x["ex_dato"])
            kj = dt.date.fromisoformat(x["kjop_dato"])
            L.append(f"| {ex:%d.%m.%Y} | {kj:%d.%m.%Y} | {x['dager_til_kjop']} d "
                     f"| {x['papir']} | {x['belop']:.4g} {x['valuta']} "
                     f"| {x['kurs']:.2f} | **{x['y_pst']:.2f} %** "
                     f"| {'ja' if x['passerer'] else 'nei'} |")
        L += ["", f"{v['antall_passerer']} av {len(h)} annonserte hendelser "
                  f"passerer filtrene.", ""]
    L += [
        "## Før en ordre legges inn",
        "",
        "- **Kontroller ex-datoen mot selskapets egen melding på NewsWeb.**",
        "  Listen bygger på stockanalysis.com, som stemte med Yahoo på 419 av",
        "  420 historiske datoer, men en endret dato er ikke fanget opp.",
        "- **Se på dybden i åpningsauksjonen.** At åpningskursen kan treffes er",
        "  den ene utestede forutsetningen i hele målingen.",
        "- Utbytteprosenten er regnet mot siste sluttkurs, ikke mot kursen",
        "  dagen før ex-dato, som ikke finnes ennå. Den endrer seg fram til",
        "  handelsdagen.",
        "- Skatt er omtrent nøytral for privatperson utenfor ASK: utbytte og",
        "  aksjegevinst har samme effektive sats. Under fritaksmetoden i et AS",
        "  er handelen skattemessig ugunstig, fordi utbyttet er nesten",
        "  skattefritt mens kurstapet ikke er fradragsberettiget. Satsene bør",
        "  kontrolleres.",
        "",
    ]
    return "\n".join(L)


if __name__ == "__main__":
    v = bygg_liste(logg=True)
    tekst = skriv_markdown(v)
    os.makedirs(os.path.dirname(UT), exist_ok=True)
    with open(UT, "w", encoding="utf-8", newline="\n") as f:
        f.write(tekst)
    print(tekst[tekst.index("## Listen"):])
    print(f"Skrevet {UT}")
