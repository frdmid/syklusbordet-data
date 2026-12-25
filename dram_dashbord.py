# ---------------------------------------------------------------------------
# dram_dashbord: tallene til Nattsignaler (Frodes bestilling 30.11.2026,
#                navnet endret 01.12.2026 da bordet fikk flere signaler)
#
# Dashbordet skal hjelpe med KORTE handler, og Frode sier selv at han ikke er
# ekspert paa det. Derfor foelger forklaringen tallet: hva det er, hva man
# eventuelt gjoer, hva det koster, hva som kan gaa galt. Teksten staar paa
# siden, tallene her.
#
# EU-VARIANTEN ER DEN SOM GJELDER (Frodes valg 30.11.2026). To grunner:
#   1. Den amerikanske ETFen (Roundhill, ticker DRAM) er i praksis utilgjengelig
#      for en norsk privatkunde: EU krever noekkelinformasjonsdokument, og
#      amerikanske fond lager det ikke.
#   2. Informasjonen i nattbevegelsen spises opp av den europeiske formiddagen.
#      Maalt 30.11.2026 over 111 dager: vinduet 22:00 til 09:00 norsk tid
#      korrelerer +0,285 med den EUROPEISKE oekten og +0,022 med den
#      amerikanske. Naar New York aapner 15:30 er signalet borte.
# Instrumentet er derfor Defiance Memory UCITS ETF, ISIN IE000CEUZ052,
# Xetra-ticker DRAM.DE, og vinduet slutter naar Xetra aapner.
#
# TIDENE ER I NORSK TID, ikke UTC, fordi boersene flytter seg med sommertid.
# Vinduet er 22:00 (amerikansk stengning) til 09:00 (Xetra aapner).
#
# INGEN AVHENGIGHETER UTENOM STANDARDBIBLIOTEKET, med vilje: skriptet skal
# kunne kjoeres av en skyrutine som ikke har pandas installert.
#
# HVORFOR ET SKRIPT OG IKKE HENTING I SIDEN: en publisert artifact faar ikke
# hente fra noe eksternt nettsted (maalt 18.11.2026). Siden leser sin egen
# database, og dette skriptet fyller den.
#
# Kilder, begge offentlige: Hyperliquid (xyz:DRAM, timescandles, mark, orakel,
# funding) og Yahoo (DRAM.DE og DRAM).
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

# Utbyttefanen, 25.12.2026. Egen modul fordi den har sin egen kilde og sin
# egen handel: kjoep i sluttauksjonen 16:20 siste handelsdag FOER ex-dato og
# salg i aapningsauksjonen paa ex-dato, altsaa motsatt vei av de andre
# reglene, som kjoeper i aapningen og selger i lukk. Importen er pakket inn
# fordi en feil i vakten aldri skal kunne hindre at nattsignalene skrives.
try:
    import utbyttevakt
except Exception as _e:                      # pragma: no cover
    utbyttevakt = None
    print(f"  utbyttevakt utilgjengelig: {type(_e).__name__} {_e}", file=sys.stderr)

PERP, DEX = "xyz:DRAM", "xyz"
ETF_EU, ETF_US = "DRAM.DE", "DRAM"
# De to registrerte reglene, med hver sin startdato og kostnad. Telleverket
# under foelger dem begge framover. Dette er hele poenget med bordet: uten
# en teller forblir "0 av 30" en paastand ingen kontrollerer.
# TO SIGNALER fra 01.12.2026. Foer det var perpens nattbevegelse det eneste,
# og "signalet" og "bordet" var samme sak. Naa er signalene en egen ting som
# flere regler kan henge paa, og startsiden viser dem for seg. Flere kan
# komme til: et signal trenger bare en doegnaapen kilde, et vindu der Oslo
# eller Xetra er stengt, og en grense.
SIGNALER = [
    {"id": "perp", "navn": "DRAM-perpen", "marked": PERP, "kilde": "Hyperliquid",
     "ut_t": 22, "inn_t": 9, "grense_pst": 3.0, "kilde_type": "hl",
     "om": ("Perpen handles doegnet rundt, men orakelet den prises mot er "
            "Roundhill Memory ETF, altsaa en kurv av minneaksjer. Vinduet "
            "gaar fra amerikansk stengning til Europa aapner.")},
    {"id": "alu", "navn": "Aluminium", "marked": "ALI=F", "kilde": "CME via Yahoo",
     "ut_t": 17, "inn_t": 9, "grense_pst": 1.6, "kilde_type": "yahoo",
     "om": ("Aluminium handles mens Oslo er stengt. Merk at ALI=F er "
            "CME-kontrakten; LME er den egentlige referansen og finnes ikke "
            "gratis, saa signalet er en stoeyete utgave av det ekte."),
     # Maalt 07.12.2026 paa alle 10 092 timesbarene Yahoo har: 0 av 122
     # mandager har hatt startkurs, mot 102 til 108 av 124 paa de andre
     # dagene. Vinduet begynner 17:00, og paa en mandag ligger det paa
     # soendagen, da CME har vaert stengt siden fredag 23:00 norsk tid.
     # Signalet FINNES ikke paa mandager; det er ikke en feil i samleren.
     # sonde_kjor_alu_mandag.py maalte det utvidede vinduet fra fredag
     # 23:00 og det bestod ikke, saa vinduet utvides ikke.
     "ingen_dag": {0: ("CME-aluminium har vært stengt siden fredag 23:00 norsk "
                       "tid, så vinduet som begynner 17:00 har ingen startkurs "
                       "på en mandag. Det gjelder hver eneste mandag Yahoo har "
                       "kurser for. Regelen handler fire dager i uken, og mandag "
                       "er ikke en av dem. Samleren skal IKKE kjøres på nytt.")}},
    # Shanghai-aluminium, Frodes beslutning 02.12.2026 etter
    # sonde_kjor_shfe_alu_hydro.py: grensen 1,00 ble valgt paa 2018 til 2026 og
    # bestod uendret paa 2014 til 2017, som aldri var sett. Signalet er
    # dagsbarens aapning til lukk paa SHFE, altsaa 21:00 Beijing kvelden foer
    # til 15:00 Beijing. Det er 14:00 til 08:00 norsk vintertid og 15:00 til
    # 09:00 sommertid, saa ut_t og inn_t regnes ut per dag (sina_vindu()).
    {"id": "shfe", "navn": "Shanghai-aluminium", "marked": "SHFE AL",
     "kilde": "Shanghai Futures Exchange via Sina",
     "ut_t": None, "inn_t": None, "grense_pst": 1.0, "kilde_type": "sina", "sina": "AL0",
     # Samme periode som i_utvalget for regelen, slik at simuleringen og
     # renters rente maales paa de dagene grensen ble valgt paa. Sina har
     # dagsbarer fra 2005, men nattoekten kom foerst i desember 2013.
     "fra": "2018-01-02",
     # Teksten under vises paa bordet, og der skal bare norsk tid staa
     # (Frodes beslutning 02.12.2026). Beijing-tid hoerer bare hjemme i koden.
     "om": ("Aluminium paa Shanghai-boersen, hovedkontrakten. Vinduet er 14:00 til "
            "08:00 norsk tid om vinteren og 15:00 til 09:00 om sommeren: Kina "
            "stiller ikke klokka, saa vinduet flytter seg en time naar vi gjoer det. "
            "Signalet er aapning til lukk i dagsbaren paa Shanghai-boersen. Maalt mot "
            "Hydro var den sterkere enn CME-aluminium, ogsaa etter at CME var regnet bort.")},
    # Brent-perpen, Frodes bestilling 15.12.2026 etter sonde_kjor_23x5.py:
    # "Legg inn TGS mot Brent i varselet og legg inn egen fane for TGS".
    # Eneste kandidat som bestod alt i 23/5-sonden. Vinduet er det samme som
    # sonden maalte og som aluminium bruker, 17:00 til 09:00, altsaa etter
    # Oslo-stengning. Perpen handles ogsaa i helgene (1441 av 5000 timesbarer
    # 15.12.2026), saa mandagen har startkurs soendag 17:00.
    # GRENSEN 0,5 er valgt 15.12.2026 paa perpens hele historikk (fra
    # 21.05.2026, 5000 timesbarer): 0,0 og 0,5 ga omtrent samme snitt, 0,5
    # siler bort smaabevegelser som bare koster kurtasje, og 1,5 og hoeyere
    # var negative foer 23/5. Grensen er IKKE proevd utenfor utvalget.
    {"id": "brent", "navn": "Brent-perpen", "marked": "xyz:BRENTOIL", "kilde": "Hyperliquid",
     "ut_t": 17, "inn_t": 9, "grense_pst": 0.5, "kilde_type": "hl",
     "om": ("Brent-olje som perp paa Hyperliquid, handlet doegnet rundt. Vinduet gaar fra "
            "17:00, etter Oslo-stengning, til 09:00. Signalet ble funnet i sonden paa de "
            "seks foerste dagene etter at amerikanske boerser gikk til 23/5-handel "
            "(07.12.2026), og bygger paa svaert faa handler. Foer 23/5 var sammenhengen "
            "med TGS svak.")},
]

# De registrerte reglene. Hver henger paa ETT signal. Bordet viser en fane
# per regel med de samme elementene, og gevinst og tap regnes med de samme
# forutsetningene: 10 000 euro, bare lange handler, kjoep i aapningen og
# salg i lukk. Det eneste som varierer er kurtasjen, som faktisk er ulik.
REGLER = [
    {"id": "dram", "signal": "perp", "papir": "DRAM.DE", "navn": "Defiance Memory UCITS ETF",
     "boers": "Xetra", "valuta": "EUR", "isin": "IE000CEUZ052",
     "start": "2026-11-30", "maalt_med_kost_pst": 0.25, "krav": 30,
     "kost_kilde": "Nordnet Gold utenfor Norden, 0,075 % hver vei, med valutakonto",
     "kurt_pst_side": 0.075, "kurt_min_nok": 69,
     "aapner": "09:00", "lukker": "17:30",
     "i_utvalget": {"handler": 39, "treffrate": 64.1, "netto_snitt": 0.75, "p": 0.054,
                    "korr": 0.158}},
    {"id": "nod", "signal": "perp", "papir": "NOD.OL", "navn": "Nordic Semiconductor",
     "boers": "Oslo Børs", "valuta": "NOK", "isin": None,
     "start": "2026-12-01", "maalt_med_kost_pst": 0.073, "krav": 30,
     "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei",
     "kurt_pst_side": 0.035, "kurt_min_nok": 39,
     "aapner": "09:00", "lukker": "16:25",
     "i_utvalget": {"handler": 50, "treffrate": 52.0, "netto_snitt": 0.34, "p": 0.444,
                    "korr": 0.156}},
    {"id": "aq", "signal": "perp", "papir": "AQ.ST", "navn": "AQ Group",
     "boers": "Nasdaq Stockholm", "valuta": "SEK", "isin": None,
     "start": "2026-12-01", "maalt_med_kost_pst": 0.073, "krav": 30,
     "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei, krever SEK paa valutakonto",
     "kurt_pst_side": 0.035, "kurt_min_nok": 39,
     "aapner": "09:00", "lukker": "17:25",
     "i_utvalget": {"handler": 50, "treffrate": 74.0, "netto_snitt": 0.75, "p": 0.0005,
                    "korr": 0.303}},
    # Norsk Hydro mot aluminium, Frodes valg 01.12.2026. Grensen er 1,6 og
    # ikke 1,9: 1,9 ga stoerre gevinst per handel, men bare ti lange handler
    # paa 2,3 aar, altsaa sju aar foer kravet om 30 kunne vaert innfridd.
    # 1,6 gir 38 handler og beholder det meste av effekten.
    {"id": "hydro", "signal": "alu", "papir": "NHY.OL", "navn": "Norsk Hydro",
     "boers": "Oslo Børs", "valuta": "NOK", "isin": None,
     "start": "2026-12-01", "maalt_med_kost_pst": 0.073, "krav": 30,
     "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei",
     "kurt_pst_side": 0.035, "kurt_min_nok": 39,
     "aapner": "09:00", "lukker": "16:25",
     "i_utvalget": {"handler": 31, "treffrate": 61.3, "netto_snitt": 0.35, "p": 0.141,
                    "korr": 0.179},
     "fane": "NHY.OL", "fane_under": "CME-aluminium"},
    # Norsk Hydro mot Shanghai-aluminium, Frodes beslutning 02.12.2026.
    # Grense 1,00 prosent. i_utvalget er funnperioden 2018 til 2026 i
    # sonde_kjor_shfe_alu_hydro.py; holdeperioden 2014 til 2017 ga 200
    # handler, 60,5 % treff og +0,31 % netto.
    {"id": "hydro_shfe", "signal": "shfe", "papir": "NHY.OL", "navn": "Norsk Hydro",
     "boers": "Oslo Børs", "valuta": "NOK", "isin": None,
     "start": "2026-12-02", "maalt_med_kost_pst": 0.073, "krav": 30,
     "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei",
     "kurt_pst_side": 0.035, "kurt_min_nok": 39,
     "aapner": "09:00", "lukker": "16:25",
     "i_utvalget": {"handler": 474, "treffrate": 63.3, "netto_snitt": 0.56, "p": 0.0000,
                    "korr": 0.165},
     "fane": "Hydro-Shanghai", "fane_under": "NHY.OL"},
    # TGS mot Brent-natten, Frodes bestilling 15.12.2026. i_utvalget er hele
    # perphistorikken 22.05 til 14.12.2026 med grensen 0,5 (146 Oslo-dager),
    # p ensidig binomisk paa treffraten. I sonden: r +0,96 paa de seks dagene
    # etter 23/5, og +0,04 foer. Telleverket starter 16.12.2026.
    {"id": "tgs", "signal": "brent", "papir": "TGS.OL", "navn": "TGS",
     "boers": "Oslo Børs", "valuta": "NOK", "isin": None,
     "start": "2026-12-15", "maalt_med_kost_pst": 0.073, "krav": 30,
     "kost_kilde": "Nordnet Gold i Norden, 39 kroner hver vei",
     "kurt_pst_side": 0.035, "kurt_min_nok": 39,
     "aapner": "09:00", "lukker": "16:25",
     "i_utvalget": {"handler": 53, "treffrate": 60.4, "netto_snitt": 0.44, "p": 0.084,
                    "korr": 0.12},
     "fane": "TGS", "fane_under": "Brent-natten"},
]

# REKKEFØLGEN på bordet, i varselet 07:30 og i rutinene (Frodes beslutning
# 02.12.2026): Shanghai først. Det er det eneste signalet som er prøvd
# utenfor perioden det ble funnet i (2014 til 2017, og før nattøkten), det
# gir flest handler, og det blir ferdig først (08:00 norsk tid om vinteren).
REKKEFOLGE_SIGNAL = ["shfe", "perp", "alu", "brent"]
REKKEFOLGE_REGEL = ["hydro_shfe", "dram", "nod", "aq", "hydro", "tgs"]
SIGNALER.sort(key=lambda s: REKKEFOLGE_SIGNAL.index(s["id"]))
REGLER.sort(key=lambda r: REKKEFOLGE_REGEL.index(r["id"]))

# TIDFESTING, maalt 25.12.2026 av sonde_kjor_datokontroll_regler.py, etter
# Frodes bestilling da utbyttefangsten viste seg aa vaere feildatert. Tallene
# regnes IKKE paa nytt i hver kjoering, like lite som i_utvalget: en frossen
# maaling med dato er etterproevbar, en som drifter er det ikke. Skal de
# oppdateres, kjoeres sonden paa nytt og tallene settes inn her for haand.
#
#   korr_gap  signalets samvariasjon med GAPET, lukk til aapning. Det er
#             bevegelsen regelen IKKE faar: kjoepet skjer i aapningen.
#   korr_okt  samvariasjonen med OEKTEN regelen handler, aapning til lukk.
#   korr_m1   forrige dags oekt. Den ligger foer signalvinduet aapner, saa
#             signalet kan ikke forklare den. Er den stoerst, er regelen
#             feildatert. Det var ingen av de seks.
#   korr_p1   dagen etter.
#   netto_m1  regelen i sin helhet, men handelsdagen flyttet en boersdag bak.
#             Den handelen er umulig: der handles det foer signalet finnes.
#   netto_p1  samme, en dag fram.
#
# Er korr_gap stoerre enn korr_okt, er signalet stort sett priset inn naar
# boersen aapner, og regelen hoester en rest. Det gjelder fem av seks. AQ.ST
# er unntaket, og det henger sammen med at papiret er en svensk mellomstor
# aksje der aapningsauksjonen ikke priser natten fullt ut.
TIDFESTING_MAALT = "2026-12-25"
TIDFESTING = {
    "hydro_shfe": {"korr_gap": 0.306, "korr_okt": 0.165, "korr_m1": 0.067, "korr_p1": 0.015,
                       "handler": 482, "treff_0": 61.4, "netto_0": 0.551,
                       "netto_m1": 0.152, "netto_p1": -0.003},
    "dram": {"korr_gap": 0.755, "korr_okt": 0.148, "korr_m1": -0.121, "korr_p1": -0.012,
                 "handler": 43, "treff_0": 55.8, "netto_0": 0.713,
                 "netto_m1": -0.318, "netto_p1": 0.268},
    "nod": {"korr_gap": 0.405, "korr_okt": 0.104, "korr_m1": 0.005, "korr_p1": -0.136,
                "handler": 51, "treff_0": 47.1, "netto_0": 0.153,
                "netto_m1": 0.058, "netto_p1": -0.328},
    "aq": {"korr_gap": 0.152, "korr_okt": 0.322, "korr_m1": 0.006, "korr_p1": -0.006,
               "handler": 51, "treff_0": 72.5, "netto_0": 0.811,
               "netto_m1": 0.134, "netto_p1": -0.086},
    "hydro": {"korr_gap": 0.464, "korr_okt": 0.173, "korr_m1": 0.14, "korr_p1": -0.094,
                  "handler": 30, "treff_0": 53.3, "netto_0": 0.326,
                  "netto_m1": 0.52, "netto_p1": -0.574},
    "tgs": {"korr_gap": 0.152, "korr_okt": 0.04, "korr_m1": 0.164, "korr_p1": 0.007,
                "handler": 134, "treff_0": 51.5, "netto_0": 0.023,
                "netto_m1": 0.147, "netto_p1": -0.07},
}
for _r in REGLER:
    _r["tidfesting"] = dict(TIDFESTING.get(_r["id"], {}),
                            maalt=TIDFESTING_MAALT)

# i_utvalget ble RETTET 02.12.2026 (sonde_kjor_nattvindu_tid.py): tallene
# fra registreringen var maalt med vinduet til 10:00, fordi timesbarene var
# merket med starttid. De rettede tallene er maalt paa de samme dagene med
# vinduet til 09:00. De gamle er fjernet fra bordet etter Frodes beslutning
# («de var feil uansett»); de staar i loggen og i sonder/nattvindu_tid.json.
# p er ensidig binomisk paa treffraten. Hydro (CME) er maalt paa 403 dager
# mot 558 ved registreringen, fordi Yahoos timesbarer naa begynner 12.07.2024.
# Reglene, grensene og startdatoene er ikke endret av rettelsen.
UT_TIME, INN_TIME = 22, 9            # norsk tid: amerikansk lukk, Xetra aapner
GRENSE_PST, KOST_PST = 3.0, 0.25
# Simuleringen nederst paa bordet. Beloepet er Frodes (10 000 euro per
# handel). Kostnaden var foerst et anslag paa 60 euro, men ble erstattet med
# den FAKTISKE 01.12.2026, da Frode oppga megler og status:
#   Nordnet Gold, kurtasje utenfor Norden 0,075 %, minimum 69 NOK.
#   0,075 % av 10 000 euro er 7,50 euro hver vei, altsaa 15 euro tur og retur.
#   Valutakonto paa Investeringskonto Zero (kun for Private Banking og Active
#   Trader) gjoer at han holder euro og slipper vekslingen paa 0,25 % hver
#   vei, som alene ville vaert 50 euro per handel.
# DETTE ER KURTASJE, IKKE HELE KOSTNADEN. Spreaden i papiret kommer i
# tillegg og er ikke maalt; dagsspennet er 4,25 % i median, saa den kan vaere
# betydelig. Derfor regnes ogsaa en variant med SIM_SPREAD_PST paa toppen,
# slik at bordet viser begge.
SIM_BELOP, SIM_KOST = 10000.0, 15.0
SIM_SPREAD_PST = 0.25
# Xetra lukker 17:30 norsk tid. Yahoo gir dagens bar FOER oekten er over,
# med "lukk" = kursen akkurat naa, og en slik dag er ikke en ferdig handel.
# Frode fant det 30.11.2026: simuleringen hadde regnet dagens aapne oekt
# som avsluttet. Alt som regnes, bruker derfor bare ferdige oekter.
STENGER = (17, 35)
OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


# Tre rutiner treffer de samme kildene hver dag, og 30.11.2026 svarte Yahoo
# 429 paa kveldsrutinens foerste forsoek. Uten gjentakelse faller hele
# kjoeringen da, og bordet staar paa gaarsdagens tall. Derfor tre forsoek
# med voksende pause. Vi gjentar bare paa det som gaar over av seg selv:
# 429, 5xx og nettverksfeil. En 404 er en feil i koden og skal falle straks.
FORSOEK, PAUSE = 3, (3, 9)


def _hent(url, kropp=None):
    data = json.dumps(kropp).encode() if kropp is not None else None
    hd = {"User-Agent": UA}
    if data:
        hd["Content-Type"] = "application/json"
    siste = None
    for i in range(FORSOEK):
        try:
            req = urllib.request.Request(url, data=data, headers=hd)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            siste = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError) as e:
            siste = e
        if i < FORSOEK - 1:
            print(f"  {type(siste).__name__} fra {url.split('/')[2]}, "
                  f"nytt forsoek om {PAUSE[i]} s", file=sys.stderr)
            time.sleep(PAUSE[i])
    raise siste


def hl(kropp):
    return _hent("https://api.hyperliquid.xyz/info", kropp)


def _slutt(start_utc, steg, naa_utc):
    """Tidspunktet en bar SLUTTER, og dermed naar sluttkursen er kjent.
    RETTET 02.12.2026: baade Hyperliquid og Yahoo merker baren med tidspunktet
    den STARTER. Foer rettelsen ble baren som starter 09:00 brukt som "kursen
    09:00", men sluttkursen dens er fra 10:00, altsaa en time inn i oekten som
    handelen gjoer (se sonde_kjor_nattvindu_tid.py). Naa merkes hver bar med
    slutten sin. Baren som paagaar, merkes med naa, for sluttkursen dens er
    kursen akkurat naa."""
    return min(start_utc + steg, naa_utc)


UTC = dt.timezone.utc


def timer_mellom(a, b):
    """Medgaatt tid fra a til b, i timer. ALLTID regnet i UTC.
    FELLEN (funnet 02.12.2026): trekker man fra to tidspunkter med SAMME
    tidssone i Python, faar man forskjellen paa veggklokka, ikke tiden som
    faktisk gikk. Over en natt med overgang til eller fra sommertid blir det
    en time feil. Det samme gjelder t + timedelta: det er veggklokke-aritmetikk
    naar t har tidssone. Medgaatt tid regnes derfor bare i UTC."""
    return (b.astimezone(UTC) - a.astimezone(UTC)).total_seconds() / 3600


def legg_til_timer(t, timer):
    """t pluss et antall MEDGAATTE timer, i t sin tidssone. Se timer_mellom()."""
    return (t.astimezone(UTC) + dt.timedelta(hours=timer)).astimezone(t.tzinfo)


def nattvindu(dag, ut_t, inn_t):
    """Vinduet som slutter paa morgenen `dag`, i norsk VEGGKLOKKE: fra ut_t
    dagen foer til inn_t paa dagen. Over en overgang til sommertid er vinduet
    en time kortere, og over overgangen til vintertid en time lengre. Det er
    riktig: boersene aapner paa veggklokka."""
    slutt = dt.datetime.combine(dag, dt.time(inn_t), OSLO)
    start = dt.datetime.combine(dag - dt.timedelta(days=1) if ut_t > inn_t else dag,
                                dt.time(ut_t), OSLO)
    return start, slutt


def nattvinduer(start, slutt, ut_t, inn_t, vindu_fn=None):
    """Nattvinduene som begynner mellom start og slutt, som [[a, b]] i
    MEDGAATTE timer fra start: samme akse som kursene i grafen."""
    ut, dag = [], start.astimezone(OSLO).date()
    while dag <= slutt.astimezone(OSLO).date() + dt.timedelta(days=1):
        if vindu_fn is None:
            s0, e0 = nattvindu(dag, ut_t, inn_t)
        elif dag.weekday() < 5:
            s0, e0 = vindu_fn(dag)
        else:
            dag += dt.timedelta(days=1)
            continue
        if start <= s0 <= slutt:
            ut.append([round(timer_mellom(start, s0), 2), round(timer_mellom(start, e0), 2)])
        dag += dt.timedelta(days=1)
    return ut


def candles(interval, coin=PERP):
    """Timescandles fra Hyperliquid. coin er DRAM-perpen hvis ikke annet er
    oppgitt; Brent-perpen (fra 15.12.2026) bruker samme kilde."""
    naa = dt.datetime.now(dt.timezone.utc)
    na = int(naa.timestamp() * 1000)
    d = hl({"type": "candleSnapshot",
            "req": {"coin": coin, "interval": interval, "startTime": 0, "endTime": na}})
    steg = dt.timedelta(hours=1) if interval == "1h" else dt.timedelta(
        minutes=int(interval[:-1]) if interval.endswith("m") else 60 * int(interval[:-1]))
    return {_slutt(dt.datetime.fromtimestamp(x["t"] / 1000, dt.timezone.utc), steg, naa):
            float(x["c"]) for x in d}


def yahoo(sym):
    na = int(dt.datetime.now(dt.timezone.utc).timestamp())
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?period1=0&period2={na}&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None or q["open"][i] is None:
            continue
        # Datoen i norsk tid, ikke UTC: alle papirene handles i Europa, og
        # en dato skal alltid leses i boersens egen tidssone.
        ut.append({"dato": dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(OSLO)
                   .date().isoformat(),
                   "aapen": q["open"][i], "lukk": q["close"][i]})
    return ut


def ctx():
    d = hl({"type": "metaAndAssetCtxs", "dex": DEX})
    for i, x in enumerate(d[0].get("universe") or []):
        if x.get("name") == PERP:
            c = d[1][i]
            return {k: (float(c[k]) if c.get(k) is not None else None)
                    for k in ("markPx", "oraclePx", "dayNtlVlm", "openInterest", "funding")}
    raise RuntimeError(f"fant ikke {PERP}")


# ------------------------------------------------------------------ Shanghai
# Shanghai-aluminium (fra 02.12.2026) har ingen doegnaapen timesserie som de
# to andre. Signalet er SHFE-dagsbaren, aapning til lukk, og den hentes fra
# Sina paa tre maater: dagsbarer for historikken, sanntidskursen for dagens
# bar, og kvartersbarer for grafen.
#
# HANDELSDAGEN: baren for dag D begynner med nattoekten 21:00 Beijing kvelden
# foer (fredag kveld for en mandag) og slutter 15:00 Beijing paa dag D. En bar
# regnes bare med naar den er ferdig, eller naar dagoekten D er i gang (09:00
# til 15:00 Beijing, altsaa 02:00 til 08:00 norsk vintertid). Da staar dagens
# tall som "saa langt", som perpen gjoer foer 09:00. Under nattoekten tilhoerer
# kursen NESTE handelsdag og skal ikke regnes som dagens.
BJ = ZoneInfo("Asia/Shanghai")
SINA_REF = "https://finance.sina.com.cn"


def _hent_tekst(url, koding="utf-8"):
    siste = None
    for i in range(FORSOEK):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Referer": SINA_REF})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode(koding, errors="replace")
        except urllib.error.HTTPError as e:
            siste = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError) as e:
            siste = e
        if i < FORSOEK - 1:
            time.sleep(PAUSE[i])
    raise siste


def _jsonp(tekst):
    a, b = tekst.find("("), tekst.rfind(")")
    return json.loads(tekst[a + 1:b])


def _neste_handelsdag(d):
    d += dt.timedelta(days=1)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def _forrige_handelsdag(d):
    d -= dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def sina_vindu(dag):
    """Start og slutt for baren til handelsdagen `dag`, i norsk tid."""
    start = dt.datetime.combine(_forrige_handelsdag(dag), dt.time(21), BJ)
    slutt = dt.datetime.combine(dag, dt.time(15), BJ)
    return start.astimezone(OSLO), slutt.astimezone(OSLO)


def sina_sanntid(kode):
    """Sanntidskursen for hovedkontrakten: (aapning, siste, dato, klokkeslett)
    eller None. Feltene i hq.sinajs.cn: [1] klokkeslett (hhmmss, kinesisk
    tid; 150000 betyr at dagoekten er stengt), [2] aapning, [8] siste,
    [17] handelsdag."""
    t = _hent_tekst(f"https://hq.sinajs.cn/list=nf_{kode}", "gbk")
    a, b = t.find('"'), t.rfind('"')
    f = t[a + 1:b].split(",")
    try:
        aapen, siste = float(f[2]), float(f[8])
    except (IndexError, ValueError):
        return None
    return ((aapen, siste, f[17] if len(f) > 17 else None, f[1])
            if aapen > 0 and siste > 0 else None)


def sina_natt(kode, naa, fra="2014-01-01"):
    """Signalet per handelsdag, {dato: prosent}, og dagens tall saa langt.
    Returnerer (per_dato, saa_langt, start, slutt, ferdig)."""
    d = _jsonp(_hent_tekst(
        f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{kode}="
        f"/InnerFuturesNewService.getDailyKLine?symbol={kode}"))
    per = {}
    for x in d:
        try:
            dag = dt.date.fromisoformat(x["d"][:10])
            o, c = float(x["o"]), float(x["c"])
        except (KeyError, ValueError):
            continue
        if o > 0 and c > 0 and x["d"][:10] >= fra and sina_vindu(dag)[1] <= naa:
            per[dag.isoformat()] = 100 * (c / o - 1)
    # Hvilken handelsdag gaar akkurat naa, eller ble sist ferdig?
    bj = naa.astimezone(BJ)
    if bj.weekday() < 5 and dt.time(9) <= bj.time() < dt.time(15):
        dag, gaar = bj.date(), True                      # dagoekten
    elif (bj.weekday() < 5 and bj.time() >= dt.time(21)) or \
            (bj.weekday() == 5 and bj.time() < dt.time(9)):
        dag, gaar = _neste_handelsdag(bj.date() if bj.weekday() < 5
                                      else bj.date() - dt.timedelta(days=1)), True
    elif bj.weekday() < 5 and bj.time() < dt.time(9):
        dag, gaar = bj.date(), True                      # etter nattoekten, foer dagoekten
    else:
        dag, gaar = None, False                          # mellom oektene
    # RETTET 03.12.2026: Sina legger ut dagens dagsbar sent, lenge etter at
    # dagoekten stengte 08:00 norsk tid (09:00 om sommeren). Kl. 08:48 manglet
    # den, og bordet viste gaarsdagens signal og ingen ordre. Sanntidskursen
    # har baren saa snart oekten er stengt: klokkeslett 150000 og dagens
    # handelsdag. Den brukes da, men bare hvis dagsbaren mangler.
    try:
        rt_alle = sina_sanntid(kode)
    except Exception:
        rt_alle = None
    if rt_alle and rt_alle[2] and rt_alle[3] == "150000":
        try:
            d_rt = dt.date.fromisoformat(rt_alle[2])
            if sina_vindu(d_rt)[1] <= naa and d_rt.isoformat() >= fra:
                per.setdefault(d_rt.isoformat(), 100 * (rt_alle[1] / rt_alle[0] - 1))
        except ValueError:
            pass
    saa_langt = None
    if gaar:
        rt = rt_alle
        if rt:
            saa_langt = 100 * (rt[1] / rt[0] - 1)
            if bj.time() >= dt.time(9) and bj.time() < dt.time(15):
                per[dag.isoformat()] = saa_langt
    if dag is None:
        siste = max(per) if per else None
        dag = dt.date.fromisoformat(siste) if siste else bj.date()
        saa_langt = per.get(dag.isoformat())
    start, slutt = sina_vindu(dag)
    return per, saa_langt, start, slutt, bool(naa >= slutt)


def sina_kvarter(kode):
    """Kvartersbarer for grafen, {utc: sluttkurs}. Sina merker dem med
    slutten, i Beijing-tid."""
    d = _jsonp(_hent_tekst(
        f"https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_{kode}_15="
        f"/InnerFuturesNewService.getFewMinLine?symbol={kode}&type=15"))
    ut = {}
    for x in d:
        try:
            t = dt.datetime.fromisoformat(x["d"]).replace(tzinfo=BJ)
            ut[t.astimezone(dt.timezone.utc)] = float(x["c"])
        except (KeyError, ValueError):
            continue
    return ut


def natt_saa_langt(c1, naa, ut_t=None, inn_t=None):
    """Bevegelsen fra siste ut_t norsk til siste hele time, i prosent."""
    ut_t = UT_TIME if ut_t is None else ut_t
    inn_t = INN_TIME if inn_t is None else inn_t
    start = naa.replace(hour=ut_t, minute=0, second=0, microsecond=0)
    if naa.hour < ut_t:
        start -= dt.timedelta(days=1)
    slutt = naa.replace(hour=inn_t, minute=0, second=0, microsecond=0)
    if slutt <= start:
        slutt += dt.timedelta(days=1)
    s_utc = start.astimezone(dt.timezone.utc)
    etter = sorted(t for t in c1 if t > s_utc and t <= min(naa, slutt).astimezone(dt.timezone.utc))
    # Startkursen er siste sluttkurs paa eller foer start, som i
    # natt_per_dato(). Slik maales samme vindu morgen og kveld, ogsaa for
    # aluminium, der en time kan mangle.
    a = _naermeste(sorted(c1.items()), s_utc)
    if a is None or not etter:
        return None, start, slutt
    return 100 * (c1[etter[-1]] / a - 1), start, slutt


def yahoo_timer_lang(sym, omraade="730d"):
    """Timeskurser langt tilbake, som ordbok paa samme form som candles().
    Brukes til aluminiumssignalet, der vinduet er 17:00 til 09:00."""
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?range={omraade}&interval=60m")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    naa = dt.datetime.now(dt.timezone.utc)
    ut = {}
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None:
            continue
        t = dt.datetime.fromtimestamp(ts, dt.timezone.utc)
        ut[_slutt(t, dt.timedelta(hours=1), naa)] = float(q["close"][i])
    return ut


def yahoo_timer(sym, dager=5):
    """Timeskurser for de siste dagene. Yahoo gir dem bare for et kort
    vindu tilbake, derfor range og ikke period1."""
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?range={dager}d&interval=1h")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    naa = dt.datetime.now(dt.timezone.utc)
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        c = q["close"][i]
        if c is None:
            continue
        # Merket med slutten, som perpen, saa de to linjene i grafen
        # staar paa samme klokke.
        ut.append((_slutt(dt.datetime.fromtimestamp(ts, dt.timezone.utc),
                          dt.timedelta(hours=1), naa), float(c)))
    return ut


def graf(c1, sym=None, dager=5, ut_t=None, inn_t=None, lead_navn="Perp", vindu_fn=None):
    """Perp og ETF i samme bilde, begge indeksert til 100 ved start, slik at
    40 dollar og 3,70 euro kan sammenlignes. x er timer fra start, saa
    hullene der Xetra er stengt blir staaende som hull og ikke strekkes ut.
    Nattvinduene foelger med, slik at siden kan skyggelegge dem: det er
    nettopp der perpen beveger seg alene."""
    etf = yahoo_timer(sym or ETF_EU, dager)
    if not etf or not c1:
        return None
    start = etf[0][0]
    perp = [(t_utc, v) for t_utc, v in sorted(c1.items()) if t_utc >= start]
    if len(perp) < 2:
        return None
    b_etf, b_perp = etf[0][1], perp[0][1]
    slutt = max(etf[-1][0], perp[-1][0])

    def rader(serie, basis):
        return [[round((t_utc - start).total_seconds() / 3600, 2),
                 round(100 * v / basis, 2)] for t_utc, v in serie]

    # Nattvinduene i perioden, i timer fra start, samme akse som seriene.
    ut_t2 = UT_TIME if ut_t is None else ut_t
    inn_t2 = INN_TIME if inn_t is None else inn_t
    # Medgaatt tid regnes i UTC (timer_mellom), og vinduene i norsk
    # veggklokke (nattvindu). Foer 02.12.2026 ble begge regnet som
    # veggklokke-forskjeller, og skyggen sto en time feil natten klokka ble
    # stilt.
    d_no = start.astimezone(OSLO)
    netter = nattvinduer(start, slutt, ut_t2, inn_t2, vindu_fn)
    # Dagskiftene, ferdig merket, slik at siden ikke maa regne om tidssoner:
    # en leser i en annen sone skal se de norske datoene.
    navn = ["man", "tir", "ons", "tor", "fre", "lør", "søn"]
    dager_merke, m = [], d_no.replace(hour=0, minute=0, second=0, microsecond=0)
    while m <= slutt.astimezone(OSLO):
        timer = timer_mellom(start, m)
        if 0 <= timer <= timer_mellom(start, slutt):
            dager_merke.append([round(timer, 2),
                                f"{navn[m.weekday()]} {m.day}.{m.month}."])
        m += dt.timedelta(days=1)
    # Signalene: ett per nattvindu. Bevegelsen regnes paa den INDEKSERTE
    # perpen, som gir samme prosent som paa raa pris. Merket settes ved
    # vinduets slutt, altsaa naar Xetra aapner og handelen ville skjedd.
    pverdi = {round(r[0]): r[1] for r in rader(perp, b_perp)}
    etf_t = [r[0] for r in rader(etf, b_etf)]
    signaler = []
    for a, b2 in netter:
        va, vb = pverdi.get(round(a)), pverdi.get(round(b2))
        if va is None or vb is None:
            continue
        # Bare netter som faktisk foelges av en oekt. Helgenetter kan ogsaa
        # bevege seg over grensen, men da finnes det ingen aapning aa kjoepe i,
        # og et merke der ville vaere en handel som aldri kunne gjoeres.
        if not any(b2 - 0.5 <= x <= b2 + 2 for x in etf_t):
            continue
        pst = 100 * (vb / va - 1)
        signaler.append({"t": b2, "pst": round(pst, 2),
                         "utloest": bool(abs(pst) >= GRENSE_PST),
                         "retning": "opp" if pst > 0 else "ned"})
    return {"start": start.astimezone(OSLO).strftime("%Y-%m-%d %H:%M"),
            "start_utc": start.astimezone(UTC).isoformat(),
            "signaler": signaler,
            "lead_navn": lead_navn, "dagmerker": dager_merke,
            "timer": round((slutt - start).total_seconds() / 3600, 2),
            "dager": dager, "perp_basis": round(b_perp, 2), "etf_basis": round(b_etf, 2),
            "perp": rader(perp, b_perp), "etf": rader(etf, b_etf), "natt": netter}


def trendregime(eu, dager=20):
    """Hvor ETFen staar mot sitt eget snitt for de foregaaende dagene.
    SAMME definisjon som i simuleringen, og punkt-i-tid: snittet regnes av
    dagene FOER den siste ferdige oekten, aldri med den selv."""
    lukk = [r["lukk"] for r in eu if r.get("lukk")]
    if len(lukk) < dager + 1:
        return None
    snitt = sum(lukk[-dager - 1:-1]) / dager
    sist = lukk[-1]
    return {"regime": "opp" if sist > snitt else "ned", "dager": dager,
            "snitt": round(snitt, 2), "sist": round(sist, 2),
            "avstand_pst": round(100 * (sist / snitt - 1), 1)}


def les_forrige():
    """Forrige utgave av dokumentet, som hukommelse. Rekkefoelgen er:
    en sti gitt paa kommandolinjen (rutinene gir dokumentet fra databasen,
    som er den eneste virkelig ferske kopien), ellers filen i repoet."""
    stier = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not stier:
        stier = [os.path.join(ROT, "dashbord", "dram_data.json")]
    for sti in stier:
        try:
            with open(sti, encoding="utf-8") as f:
                d = json.load(f)
            # Dokumentet fra databasen kan ligge pakket som {"data": {...}}.
            return d.get("data", d) if isinstance(d, dict) else {}
        except (OSError, ValueError):
            continue
    return {}


def husk(eu_hele, forrige):
    """Yahoo REVIDERER dagsbarene. Maalt 01.12.2026: mandagens bar var
    ferdig kl. 17:46, borte kl. 08:46 og tilbake kl. 15:00. Uten hukommelse
    gikk bordet fra 17 handler til 16 og tilbake. En dag som EN GANG er sett
    som ferdig, skal derfor aldri falle ut igjen.

    Ferske tall vinner alltid for en dag som finnes begge steder: en
    revisjon vi faktisk ser, er en rettelse vi skal ta imot. Det er bare
    dager som er BORTE vi holder paa."""
    gamle = {r["dato"]: r for r in (forrige or [])
             if isinstance(r, dict) and r.get("dato")}
    nye = {r["dato"]: r for r in eu_hele}
    hentet = [d for d in gamle if d not in nye]
    slaatt = {**gamle, **nye}
    ut = [slaatt[d] for d in sorted(slaatt)]
    return ut, hentet


def _naermeste(sortert, maal, timer=3):
    """Siste kurs paa eller FOER maaltidspunktet, hoeyst `timer` foer.
    Perpen har en bar hver eneste time, men aluminium er en tynn kontrakt
    med hull. Krever man eksakt treff paa klokkeslettet, forsvinner netter
    som finnes. Aldri etter maalet: det ville vaert aa se framover."""
    beste = None
    for t_utc, v in sortert:
        if t_utc > maal:
            break
        if (maal - t_utc).total_seconds() <= timer * 3600:
            beste = v
    return beste


def natt_per_dato(c1, ut_t=None, inn_t=None):
    """Nattbevegelsen per boersdag. Samme utregning som i simuleringen, men
    brukt av telleverket ogsaa. Vinduet er ulikt per signal: perpen maales
    22:00 til 09:00, aluminium 17:00 til 09:00."""
    ut_t = UT_TIME if ut_t is None else ut_t
    inn_t = INN_TIME if inn_t is None else inn_t
    sortert = sorted(c1.items())
    if not sortert:
        return {}
    datoer = sorted({t_utc.astimezone(OSLO).date() for t_utc, _ in sortert})
    ut = {}
    for d0 in datoer:
        start, slutt = nattvindu(d0, ut_t, inn_t)
        a = _naermeste(sortert, start.astimezone(dt.timezone.utc))
        b2 = _naermeste(sortert, slutt.astimezone(dt.timezone.utc))
        if a and b2:
            ut[d0.isoformat()] = 100 * (b2 / a - 1)
    return ut


def teller(natt, dager, regel, naa):
    """Handlene regelen har utloest ETTER startdatoen sin. Dette er det
    eneste som teller mot kravet paa 30. In-sample-tallene gjoer ikke det,
    uansett hvor pene de er."""
    kost = regel["maalt_med_kost_pst"]
    grense = regel.get("grense_pst", GRENSE_PST)
    liste = []
    for rad in dager:
        if rad["dato"] <= regel["start"]:
            continue
        n = natt.get(rad["dato"])
        if n is None or abs(n) < grense or not rad["aapen"] or not rad["lukk"]:
            continue
        retn = 1 if n > 0 else -1
        brutto = 100 * (rad["lukk"] / rad["aapen"] - 1) * retn
        liste.append({"dato": rad["dato"], "natt_pst": round(n, 2),
                      "retning": "opp" if retn > 0 else "ned",
                      "okt_pst": round(100 * (rad["lukk"] / rad["aapen"] - 1), 2),
                      "netto_pst": round(brutto - kost, 2),
                      "riktig": bool(brutto > 0)})
    n_h = len(liste)
    treff = sum(1 for x in liste if x["riktig"])
    netto = [x["netto_pst"] for x in liste]
    return {**{k: regel[k] for k in ("id", "papir", "navn", "boers", "start",
                                     "maalt_med_kost_pst", "krav", "i_utvalget")},
            "fane": regel.get("fane", regel["papir"]),
            "handler": n_h, "igjen": max(0, regel["krav"] - n_h),
            "treff": treff,
            "treffrate": round(100 * treff / n_h, 1) if n_h else None,
            "netto_snitt": round(sum(netto) / n_h, 2) if n_h else None,
            "netto_sum": round(sum(netto), 2) if n_h else 0.0,
            "handler_liste": liste[-10:]}


def ferdige(eu, naa):
    """Deler dagsserien i ferdige oekter og dagens, hvis den fortsatt gaar.
    Returnerer (ferdige, dagens eller None)."""
    if not eu:
        return eu, None
    if eu[-1]["dato"] == naa.date().isoformat() and (naa.hour, naa.minute) < STENGER:
        return eu[:-1], eu[-1]
    return eu, None


def simuler(natt, eu, dagens=None, kost=None, grense=None):
    """Bare lange handler: natten over grensen og opp, kjoep paa aapning,
    salg paa lukk samme dag. Dette er de SAMME dagene regelen ble funnet i,
    altsaa i utvalget. Det er ingen prognose. `natt` er {dato: prosent},
    det samme som telleverket bruker."""
    grense = GRENSE_PST if grense is None else grense
    # Trenden ved inngang: lukk i gaar mot snittet av de 20 foregaaende
    # dagene. Punkt-i-tid, altsaa bare dager FOER handelen, ellers maaler vi
    # med fasit i haanden.
    kost = SIM_KOST if kost is None else kost
    lukk = [r["lukk"] for r in eu]
    handler, sum_netto = [], 0.0
    for i, rad in enumerate(eu):
        n = natt.get(rad["dato"])
        if n is None or n < grense:              # bare lange
            continue
        if not rad["aapen"] or not rad["lukk"]:
            continue
        trend = None
        if i >= 21:
            snitt = sum(lukk[i - 21:i - 1]) / 20.0
            trend = "opp" if lukk[i - 1] > snitt else "ned"
        avk = rad["lukk"] / rad["aapen"] - 1
        brutto = SIM_BELOP * avk
        netto = brutto - kost
        sum_netto += netto
        handler.append({"dato": rad["dato"], "natt_pst": round(n, 2), "trend": trend,
                        "okt_pst": round(100 * avk, 2), "brutto_eur": round(brutto),
                        "netto_eur": round(netto), "sum_eur": round(sum_netto)})
    # Dagens oekt, hvis den gaar enda: vist for seg og holdt UTENFOR alle
    # tallene under, fordi utfallet ikke finnes enda.
    aapen = None
    if dagens:
        n = natt.get(dagens["dato"])
        if n is not None and n >= grense and dagens["aapen"] and dagens["lukk"]:
            avk = dagens["lukk"] / dagens["aapen"] - 1
            aapen = {"dato": dagens["dato"], "natt_pst": round(n, 2),
                     "saa_langt_pst": round(100 * avk, 2),
                     "netto_eur": round(SIM_BELOP * avk - kost)}
    if not handler:
        return {"antall": 0, "aapen": aapen}
    netto = [h["netto_eur"] for h in handler]
    treff = sum(1 for x in netto if x > 0)
    # Hvor mange er i pluss FOER kostnad, og hva blir summen hvis spreaden
    # koster like mye til. Begge staar paa bordet, saa kurtasjen alene ikke
    # leses som hele regningen.
    brutto = [h["brutto_eur"] for h in handler]
    sum_spread = sum(brutto) - len(handler) * (kost + SIM_BELOP * SIM_SPREAD_PST / 100)
    # Uten den beste handelen. Samme kontroll som papirportefoeljen fikk med
    # «uten 2020» 16.11.2026: baeres summen av ett enkelt utfall, skal det
    # staa paa bordet og ikke i en fotnote.
    uten = sorted(netto)[:-1]
    return {"antall": len(handler), "treff": treff,
            "uten_beste_sum_eur": round(sum(uten)) if uten else 0,
            "uten_beste_snitt_eur": round(sum(uten) / len(uten)) if uten else 0,
            "belop_eur": SIM_BELOP, "kost_eur": round(kost, 1),
            "sum_eur": round(sum_netto), "snitt_eur": round(sum_netto / len(handler)),
            "median_eur": round(sorted(netto)[len(netto) // 2]),
            "beste_eur": max(netto), "verste_eur": min(netto),
            "treff_uten_kost": sum(1 for x in brutto if x > 0),
            "med_spread_sum_eur": round(sum_spread),
            "med_spread_kost_eur": round(kost + SIM_BELOP * SIM_SPREAD_PST / 100),
            "spread_pst": SIM_SPREAD_PST,
            "trend": {k: {"antall": len(v), "treff": sum(1 for x in v if x > 0),
                          "sum_eur": round(sum(v)), "snitt_eur": round(sum(v) / len(v)),
                          "median_eur": round(sorted(v)[len(v) // 2])}
                      for k in ("opp", "ned")
                      for v in [[h["netto_eur"] for h in handler if h["trend"] == k]] if v},
            "fra": handler[0]["dato"], "til": handler[-1]["dato"],
            "handler": handler[-12:], "aapen": aapen,
            "kost_pst": round(100 * kost / SIM_BELOP, 3)}


def _n(x, d=2):
    """Norsk tallformat i teksten. Uten dette sto det "0.63 prosent" og,
    verre, "grensen paa 2" der grensen er 1,6."""
    s = f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}"
    return s.replace(".", ",")


def kommando(natt, regel=None, grense=None, sig=None, naa=None, kort_pst=None):
    """Frodes bestilling 30.11.2026: en skriftlig ordre, ikke bare et tall.
    Bare den LANGE halvdelen er en kjoepsordre. Et signal NED er ikke et
    kjoep: der sier regelen shorting, som krever marginkonto og laan, og
    for Frode er svaret da at han ikke kjoeper."""
    r = regel or next(x for x in REGLER if x["id"] == "dram")
    grense = (r.get("grense_pst") or GRENSE_PST) if grense is None else grense
    papir, boers = r["papir"], r["boers"]
    if natt is None:
        # Et signal kan MANGLE en ukedag fordi markedet var stengt da
        # vinduet begynte. Da er "kjoer samleren paa nytt" feil raad, og
        # sto feil paa Hydro-fanen hver mandag til 07.12.2026.
        fast = ((sig or {}).get("ingen_dag") or {}).get(naa.weekday()) if naa else None
        if fast:
            return {"farge": "grå", "ordre": "Ingen ordre i dag", "hvorfor": fast}
        # Tynn nattehandel, funnet 15.12.2026: signalkortet har et tall (siste
        # kurs i vinduet), men regelen krever en sluttkurs hoeyst tre timer
        # foer 09:00 og fant ingen. Det er ikke en feil i samleren, og en ny
        # kjoering hjelper ikke. sonde_kjor_alu_hverdag.py viste at aa godta
        # eldre kurser svekker regelen, saa Frode valgte aa rette bare teksten.
        if kort_pst is not None:
            return {"farge": "grå", "ordre": "Ingen ordre i dag",
                    "hvorfor": (f"{(sig or {}).get('navn', 'Signalet')} ({(sig or {}).get('marked', '')}) ble ikke handlet nær "
                                f"{r['aapner']}, så regelen har ingen gyldig sluttkurs i dag. "
                                f"Signalkortet viser {'+' if kort_pst > 0 else ''}{_n(kort_pst)} "
                                "prosent, men det tallet bygger på en eldre kurs, og regelen "
                                "handler bare når siste kurs er fra de tre siste timene før "
                                "åpning. Det skjer når handelen er tynn om natten. Det er ikke en "
                                "feil, og samleren skal IKKE kjøres på nytt.")}
        return {"farge": "grå", "ordre": "Ingen ordre",
                "hvorfor": "Nattbevegelsen mangler. Kjør samleren på nytt."}
    if abs(natt) < grense:
        return {"farge": "rød", "ordre": f"Ikke kjøp {papir} på åpning",
                "hvorfor": (f"Bevegelsen er {_n(abs(natt))} prosent, under grensen på "
                            f"{f'{grense:.1f}'.replace('.', ',')}. Regelen handler ikke i dag.")}
    if natt > 0:
        return {"farge": "grønn", "ordre": f"Kjøp {papir} på åpning",
                "hvorfor": (f"Natten er +{_n(natt)} prosent, over grensen på {f'{grense:.1f}'.replace('.', ',')}. "
                            f"Kjøp {papir} i åpningsauksjonen {r['aapner']} på {boers} "
                            f"og selg i lukk {r['lukker']}. Ingen posisjon over natten.")}
    return {"farge": "rød", "ordre": f"Ikke kjøp {papir} på åpning",
            "hvorfor": (f"Natten er {_n(natt)} prosent, altså over grensen, men NED. "
                        "Regelen vil da være kort, ikke lang. Shorting krever marginkonto "
                        "og at papiret kan lånes; uten det gjør du ingenting i dag.")}


def eurokurs(valuta):
    """Kurtasjen betales i kroner, simuleringen regnes i euro. En kurs er
    nok: handelen varer en dag, saa valutabevegelsen innenfor dagen er
    stoey mot kurtasjen."""
    if valuta == "EUR":
        return 1.0
    try:
        d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/EUR{valuta}=X"
                  f"?range=5d&interval=1d")["chart"]["result"][0]
        return float(d["meta"]["regularMarketPrice"])
    except Exception:
        return 10.7 if valuta == "NOK" else 11.0


def med_grense(regel):
    """Regelen med signalets grense lagt inn, slik at telleverk, renters
    rente og kommando bruker RIKTIG grense. Perpen har 3,0 og aluminium 1,6."""
    sig = next(s for s in SIGNALER if s["id"] == regel["signal"])
    return {**regel, "grense_pst": sig["grense_pst"]}


def kurtasje(regel, kapital, kurs_nok):
    """Nordnet Gold, tur og retur, paa en gitt kapital. Prosentsatsen gjelder
    over minstebeloepet, og minstebeloepet er i kroner. Det betyr at
    kurtasjen i prosent SYNKER naar kapitalen vokser forbi minstebeloepet,
    og det maa med naar gevinsten reinvesteres."""
    side = max(regel["kurt_min_nok"] / kurs_nok, kapital * regel["kurt_pst_side"] / 100)
    return 2 * side


def renter(n_dato, eu, regel, kurs_nok, start=None):
    """Frodes spoersmaal 01.12.2026: hva hadde kapitalen blitt hvis ALLE
    signaler ble fulgt og hele gevinsten reinvestert i neste handel?

    To tall, fordi spoersmaalet kan leses to veier: bare de lange handlene
    (det Frode kan gjoere uten marginkonto) og alle signaler, der et signal
    ned betyr shorting. Begge fra samme startkapital.

    Dette er in-sample, altsaa de samme dagene regelen ble funnet i. Renters
    rente gjoer en enkelt god dag mye stoerre enn den var, saa tallet skal
    leses sammen med det som staar om den beste handelen."""
    start = SIM_BELOP if start is None else start
    ut = {}
    for merke, bare_lange in (("lange", True), ("alle", False)):
        kap, topp, mdd, n, treff = start, start, 0.0, 0, 0
        foerste = siste = None
        for rad in eu:
            nat = n_dato.get(rad["dato"])
            if nat is None or abs(nat) < regel.get("grense_pst", GRENSE_PST):
                continue
            if bare_lange and nat < 0:
                continue
            if not rad["aapen"] or not rad["lukk"]:
                continue
            retn = 1 if nat > 0 else -1
            avk = (rad["lukk"] / rad["aapen"] - 1) * retn
            kap = kap + kap * avk - kurtasje(regel, kap, kurs_nok)
            topp = max(topp, kap)
            mdd = min(mdd, 100 * (kap / topp - 1))
            n += 1
            treff += 1 if avk > 0 else 0
            foerste = foerste or rad["dato"]
            siste = rad["dato"]
        ut[merke] = {"start_eur": round(start), "slutt_eur": round(kap),
                     "avkastning_pst": round(100 * (kap / start - 1), 1),
                     "handler": n, "treff": treff,
                     "verste_fall_pst": round(mdd, 1),
                     "fra": foerste, "til": siste}
    return ut


def graf_med_signal(kilde, papir, ut_t, inn_t, sig, n_dato):
    """Grafen. For Shanghai er kilden kvartersbarer med hull mellom oektene,
    saa signalmerkene regnes ikke ut av grafen, men hentes fra dagsbarene,
    som er det regelen faktisk bruker."""
    sina = sig["kilde_type"] == "sina"
    g = graf(kilde, papir, 5, ut_t, inn_t, sig["navn"],
             (lambda dag: sina_vindu(dag)) if sina else None)
    if not g or not sina:
        return g
    start = dt.datetime.fromisoformat(g["start_utc"])
    nye = []
    for a, b2 in g["natt"]:
        dag = legg_til_timer(start, b2).astimezone(OSLO).date().isoformat()
        pst = n_dato.get(dag)
        if pst is None:
            continue
        nye.append({"t": b2, "pst": round(pst, 2), "utloest": bool(abs(pst) >= sig["grense_pst"]),
                    "retning": "opp" if pst > 0 else "ned"})
    g["signaler"] = nye
    return g


def instrument(regel, sig, kilde, naa, n_dato, forrige, kurs_nok):
    """En hel blokk for ett papir: kurs, ordre, trend, graf, simulering og
    telleverk. De tre blokkene er bygget likt med vilje, slik at fanene paa
    bordet kan vise det samme og tallene kan sammenlignes."""
    serie = yahoo(regel["papir"])
    hele, dagens = ferdige(serie, naa)
    hele, hentet = husk(hele, (forrige.get("dager") or {}).get(regel["papir"])
                        if isinstance(forrige.get("dager"), dict) else
                        (forrige.get("dager") if regel["papir"] == ETF_EU else None))
    if hentet:
        print(f"  {regel['papir']}: hukommelsen holdt paa {len(hentet)} dag(er): "
              f"{', '.join(hentet)}", file=sys.stderr)
    # Kurtasjen i euro paa en handel av fast stoerrelse, altsaa den
    # simuleringen under bruker. Samme regnestykke som i kurtasje().
    kost_eur = round(kurtasje(regel, SIM_BELOP, kurs_nok), 1)
    natt_n = n_dato.get(naa.date().isoformat())
    ut_t, inn_t, grense = sig["ut_t"], sig["inn_t"], sig["grense_pst"]
    # Tallet paa signalkortet, brukt bare for aa forklare en dag uten ordre.
    kort_pst = None
    if natt_n is None and sig["kilde_type"] != "sina":
        # Dagens vindu, ogsaa naar kveldsrutinen kjoerer 17:45. Startkursen som
        # i natt_per_dato(), sluttkursen er siste kurs i vinduet uansett alder,
        # som paa signalkortet. Bare naar vinduet er ferdig.
        k_start, k_slutt = nattvindu(naa.date(), ut_t, inn_t)
        if naa >= k_slutt:
            sortert = sorted(kilde.items())
            a0 = _naermeste(sortert, k_start.astimezone(dt.timezone.utc))
            inne = [v for t_utc, v in sortert
                    if k_start.astimezone(dt.timezone.utc) < t_utc <= k_slutt.astimezone(dt.timezone.utc)]
            if a0 and inne:
                kort_pst = 100 * (inne[-1] / a0 - 1)
    return {
        **{k: regel[k] for k in ("id", "papir", "navn", "boers", "valuta", "isin",
                                 "start", "maalt_med_kost_pst", "krav", "kost_kilde",
                                 "aapner", "lukker", "i_utvalget")},
        "fane": regel.get("fane", regel["papir"]),
        "fane_under": regel.get("fane_under", regel["boers"]),
        # Frodes faktiske kurtasje, Nordnet Gold, paa 10 000 euro per handel.
        # maalt_med_kost_pst er noe annet: forutsetningen regelen ble MAALT
        # med. De to er blitt forvekslet paa siden, og skilles naa.
        "kost_eur": kost_eur,
        "kost_pst": round(100 * kost_eur / SIM_BELOP, 3),
        "kurs": {"siste": round(hele[-1]["lukk"], 3) if hele else None,
                 "dato": hele[-1]["dato"] if hele else None,
                 "endr_dag_pst": (round(100 * (hele[-1]["lukk"] / hele[-2]["lukk"] - 1), 2)
                                  if len(hele) > 1 else None),
                 "paagaar": (None if not dagens else
                             {"dato": dagens["dato"], "kurs": round(dagens["lukk"], 3),
                              "fra_aapning_pst": (round(100 * (dagens["lukk"] / dagens["aapen"] - 1), 2)
                                                  if dagens["aapen"] else None),
                              "lukker": regel["lukker"] + " norsk tid"})},
        "signal": sig["id"], "signal_navn": sig["navn"], "grense_pst": grense,
        # Frossen maaling, se TIDFESTING oeverst. Ligger i blokken fordi
        # fanen viser den ved siden av i_utvalget.
        "tidfesting": regel.get("tidfesting"),
        "kommando": kommando(natt_n, regel, grense, sig, naa, kort_pst),
        "trend": trendregime(hele),
        "graf": graf_med_signal(kilde, regel["papir"], ut_t, inn_t, sig, n_dato),
        "simulering": simuler(n_dato, hele, dagens, kost_eur, grense),
        "teller": teller(n_dato, hele, regel, naa),
        "renters_rente": renter(n_dato, hele, regel, kurs_nok),
        # Bare de siste 400 dagene lagres som hukommelse. NOD og AQ har
        # kurshistorikk tilbake til nittitallet, og uten denne kappingen ble
        # dokumentet 952 kB. Perpens timescandles rekker rundt 145 dager, saa
        # ingenting eldre kan brukes til noe uansett.
        # Avrundet til fire desimaler 15.12.2026: Yahoo leverer kurser som
        # 3.635999917984009, og med seks papirer x 400 dager var desimalene
        # alene titalls kB. Fire desimaler er langt under kursenes tick.
        # Feltet flyttes til toppnivaaet i bygg() og ligger IKKE i blokken.
        "dager": [{"dato": r["dato"], "aapen": round(r["aapen"], 4), "lukk": round(r["lukk"], 4)}
                  for r in hele[-400:]],
        "dager_fra_hukommelsen": hentet,
    }


def bygg():
    naa = dt.datetime.now(OSLO)
    k = ctx()
    forrige = les_forrige()
    kurs_nok = eurokurs("NOK")
    fund = k.get("funding")

    # Hvert signal har sin egen kilde, sitt eget vindu og sin egen grense.
    serier, signaler, per_dato, sig_naa = {}, [], {}, {}
    for sig in SIGNALER:
        try:
            if sig["kilde_type"] == "sina":
                per, n, st, sl, _ = sina_natt(sig["sina"], naa, sig.get("fra", "2014-01-01"))
                serier[sig["id"]] = sina_kvarter(sig["sina"])
                per_dato[sig["id"]] = per
                # Vinduet i norsk tid flytter seg med sommertid; grafen
                # trenger klokkeslettene for i dag.
                sig = {**sig, "ut_t": st.hour, "inn_t": sl.hour}
                vindu = f"{st:%H:%M} til {sl:%H:%M} norsk tid"
            else:
                serier[sig["id"]] = (candles("1h", sig["marked"]) if sig["kilde_type"] == "hl"
                                     else yahoo_timer_lang(sig["marked"]))
                n, st, sl = natt_saa_langt(serier[sig["id"]], naa, sig["ut_t"], sig["inn_t"])
                vindu = f"{sig['ut_t']}:00 til {sig['inn_t']:02d}:00 norsk tid"
        except Exception as e:
            print(f"  signal {sig['id']}: {type(e).__name__} {e}", file=sys.stderr)
            continue
        sig_naa[sig["id"]] = sig
        signaler.append({
            **{x: sig[x] for x in ("id", "navn", "marked", "kilde", "grense_pst", "om")},
            "vindu": vindu,
            "fra": st.strftime("%Y-%m-%d %H:%M"), "til": sl.strftime("%Y-%m-%d %H:%M"),
            "saa_langt_pst": None if n is None else round(n, 2),
            "ferdig": bool(naa >= sl),
            "utloest": None if n is None else bool(abs(n) >= sig["grense_pst"]),
            "retning": None if n is None else ("opp" if n > 0 else "ned"),
            "papirer": [r["papir"] for r in REGLER if r["signal"] == sig["id"]],
        })

    blokker = []
    for regel0 in REGLER:
        regel = med_grense(regel0)
        sig = sig_naa.get(regel["signal"]) or next(s for s in SIGNALER
                                                     if s["id"] == regel["signal"])
        try:
            serie = serier[sig["id"]]
            n_dato = (per_dato[sig["id"]] if sig["kilde_type"] == "sina"
                      else natt_per_dato(serie, sig["ut_t"], sig["inn_t"]))
            blokker.append(instrument(regel, sig, serie, naa, n_dato, forrige, kurs_nok))
        except Exception as e:
            print(f"  {regel['papir']}: {type(e).__name__} {e}", file=sys.stderr)
            blokker.append({**{x: regel[x] for x in ("id", "papir", "navn", "boers",
                                                     "start", "krav", "i_utvalget")},
                            "feil": type(e).__name__})
    # UTBYTTEFANEN, 25.12.2026. Den staar sist og er den sjuende blokken.
    # Den henter selv, saa den faar forrige utgave av seg selv som hukommelse:
    # ex-datoer endrer seg ikke i loepet av en dag, og de tre morgenrutinene
    # skal ikke hente 37 papirer hver. Alt er pakket inn: feiler vakten, staar
    # resten av dokumentet som det skal, og blokken faar feltet feil. Det er
    # motsatt av de andre blokkene, med vilje, fordi vakten er en KALENDER og
    # ikke en maaling simuleringene henger paa.
    if utbyttevakt is not None:
        try:
            f_vakt = next((x.get("vakt") for x in (forrige.get("instrumenter") or [])
                           if isinstance(x, dict) and x.get("id") == "utbytte"), None)
            blokker.append(utbyttevakt.blokk(f_vakt))
        except Exception as e:
            print(f"  utbytte: {type(e).__name__} {e}", file=sys.stderr)

    # DAGRADENE LAGRES EN GANG, 15.12.2026. Foer sto de baade i hver blokk og
    # i dager paa toppnivaaet, og dokumentet var 461 kB mot databasens grense
    # paa 256 KiB per dokument. Siden bruker ikke radene i blokkene, bare
    # tallene som er regnet ut av dem. Hukommelsen (les_forrige og husk) og
    # rutinenes sjekk bruker toppnivaaet. NHY.OL har to blokker, men samme rader.
    dager = {}
    for x in blokker:
        rader = x.pop("dager", None)
        if rader is not None:
            dager[x["papir"]] = rader
    return {
        "id": "dram",
        "laget": naa.strftime("%Y-%m-%d %H:%M"),
        "laget_tz": "Europe/Oslo",
        "om": ("Tallene til Nattsignaler. Sju registrerte regler paa fire signaler, "
               "der utbyttefanen staar for seg og har sin egen kalenderkilde. "
               "Fylt av dram_dashbord.py. En publisert artifact faar ikke hente selv, "
               "saa alderen er alt siden er."),
        "eurnok": round(kurs_nok, 3),
        "perp": {"marked": PERP, "mark": k["markPx"], "orakel": k["oraclePx"],
                 "premie_pst": (None if not k.get("oraclePx") else
                                round(100 * (k["markPx"] / k["oraclePx"] - 1), 3)),
                 "doegnvolum_usd": k.get("dayNtlVlm"), "aapen_balanse": k.get("openInterest"),
                 "funding_time_pst": None if fund is None else round(100 * fund, 5),
                 "funding_aar_pst": None if fund is None else round(100 * fund * 24 * 365, 1)},
        "signaler": signaler,
        # natt staar igjen for bakoverkompatibilitet: det er perpsignalet.
        "natt": next(({"vindu": s["vindu"], "fra": s["fra"], "til": s["til"],
                       "saa_langt_pst": s["saa_langt_pst"], "ferdig": s["ferdig"],
                       "grense_pst": s["grense_pst"], "utloest": s["utloest"],
                       "retning": s["retning"]} for s in signaler if s["id"] == "perp"), {}),
        "instrumenter": blokker,
        "nye_handler": [x.get("teller") or {**x, "handler": 0} for x in blokker],
        "dager": dager,
        "sim_forutsetninger": {
            "belop_eur": SIM_BELOP, "spread_pst": SIM_SPREAD_PST,
            "om": ("Like for alle: 10 000 euro, bare lange handler, kjoep i "
                   "aapningen og salg i lukk, bare ferdige oekter. Bare kurtasjen "
                   "varierer, fordi den faktisk er ulik."),
        },
    }


if __name__ == "__main__":
    d = bygg()
    ut = os.path.join(ROT, "dashbord", "dram_data.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d["natt"], ensure_ascii=False))
    print(f"Skrevet {ut}")
