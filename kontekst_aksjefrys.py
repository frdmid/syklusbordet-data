# ---------------------------------------------------------------------------
# kontekst_aksjefrys: aksjebeinet i tilbudsfrysen. Hvilke selskaper staar i et
# fryst segment OG prises under sine egne eiendeler?
#
# Frodes bestilling 26.12.2026: «Bygg aksjefeltet.» KONTEKST, ikke en skaar og
# ikke et signal, samme status som kontekst_tilbudsfrys og kontekst_regime.
#
# HVORFOR DETTE FELTET FINNES. kontekst_tilbudsfrys maaler tilbudsfrysen per
# SEGMENT. Men Frode handlet aldri raavaren, han handlet aksjene: Star Bulk gikk
# 4,7 ganger mens Kamsarmax-raten gikk 2,9. Driftsgearingen forsterket
# rateutslaget rundt halvannen gang. Feltet finner selskapene som sitter i de
# fryste segmentene, og maaler hvor billig hvert av dem er mot sine egne
# eiendeler.
#
# TRE MAAL PER SELSKAP, og det tredje er det som skiller feltet fra en vanlig
# screen:
#   1 FRYST     segmentets tilbudsfryse, arvet fra kontekst_tilbudsfrys.
#   2 DEKNING   markedsverdi delt paa (driftsmidler minus nettogjeld). Under 1,0
#               betyr at boersen priser egenkapitalen lavere enn de bokfoerte
#               eiendelene minus gjelden.
#   3 GEARING   nettogjeld delt paa driftsmidler. Hoeyt tall er BAADE oppsiden
#               og det som tar deg til null. Det er her Frodes edge ligger, og
#               det er derfor tallet staar her i stedet for aa vaere gjemt.
#
# HVORFOR IKKE PRIS MOT BOK ALENE. Kontroll 26.12.2026: Nabors staar P/B 2,29,
# som ser dyrt ut, men markedsverdi mot netto eiendeler er 0,97, altsaa det
# billigste i hele utvalget. Forskjellen er at egenkapitalen er skrevet ned av
# tidligere tap. For sykliske selskaper som har vaert gjennom en nedtur er P/B
# derfor misvisende, og EV mot driftsmidler er det riktige. Begge staar i
# feltet, med PPE-andelen, saa aktivalette selskaper kan skilles ut.
#
# HVORFOR IKKE KURSPERSENTIL. Foerste forsoek brukte persentil paa kursen, som
# i bordets A. Den maa ALDRI brukes paa aksjer: Transocean og Nabors sto begge
# «97 prosent under topp», men det er omvendte splitter og utvanning, ikke
# billighet. Tidewater sto «96 prosent under topp» samtidig som den hadde steget
# 15 ganger fra 2016. Feltet maaler derfor verdsettelse, ikke kurshistorikk.
#
# BOKFOERT VERDI ER IKKE GJENANSKAFFELSE, og det er feltets stoerste svakhet.
# En rigg som ble skrevet ned i en konkurs staar for lavt i boeker. Derfor staar
# TRANSAKSJONER oeverst i feltet, som dateringer med kilde, hentet for haand:
# de er det eneste direkte maalet paa brukt mot ny kapasitet, altsaa samme tall
# som 0,78 var for Kamsarmax i 2020. De oppdateres ikke av seg selv.
#
# KILDER: SEC XBRL companyconcept for regnskapstallene, Yahoo for kurs.
# Kontaktadressen til SEC leses fra SEC_KONTAKT i miljoeet, ellers fra SEC_UA i
# tilbud_b.py, som er prosjektets egen. Den skrives ikke inn her.
#
# Bare standardbiblioteket.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import re
import time
import urllib.request
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
OSLO = ZoneInfo("Europe/Oslo")

EV_PPE_BILLIG = 1.00       # hele kapitalen priset under driftsmidlene
FRYST_KREVES = 60.0        # segmentet maa vaere fryst saa mye
MAKS_ALDER_DAGER = 400     # regnskapstall eldre enn dette merkes som gamle

# Selskapene, og hvilket segment i kontekst_tilbudsfrys de hoerer til.
# Segmentnoeklene er id-ene det feltet skriver.
SELSKAP = [
    ("RIG",  "Transocean",      "rigg_dyp",   "Flytere, dypt vann"),
    ("NE",   "Noble",           "rigg_dyp",   "Flytere og jackups"),
    ("SDRL", "Seadrill",        "rigg_dyp",   "Flytere, dypt vann"),
    # Valaris lagt til 26.12.2026: de fire store flyterborerne er Transocean,
    # Valaris, Noble og Seadrill, og uten Valaris var sammenligningen ufullstendig.
    ("VAL",  "Valaris",         "rigg_dyp",   "Flytere og jackups"),
    ("BORR", "Borr Drilling",   "rigg_grunt", "Jackups"),
    ("HP",   "Helmerich & Payne", "rigg_land", "Landrigg"),
    ("NBR",  "Nabors",          "rigg_land",  "Landrigg"),
    ("PTEN", "Patterson-UTI",   "rigg_land",  "Landrigg"),
    ("TDW",  "Tidewater",       "rigg_dyp",   "Forsyningsskip"),
    ("OII",  "Oceaneering",     "rigg_dyp",   "Undervannstjenester"),
    ("WFRD", "Weatherford",     "rigg_land",  "Broenntjenester"),
    ("AA",   "Alcoa",           "aluminium",  "Aluminium"),
    ("CENX", "Century Aluminum", "aluminium", "Aluminium"),
    # RAAVAREGRUVER, lagt til 26.12.2026 paa Frodes «test andre raavareaksjer i
    # kapitulasjon som feks btu, labrador, champion». Bordet selv pekte paa
    # jernmalm (A 84,2, D 78,3, D_aksjer 87,6) og kull.
    #
    # ADVARSEL OM MAALET: EV mot driftsmidler betyr IKKE det samme for en gruve
    # som for en rigg. En rigg staar i boeker naer det den omsettes for. En
    # gruves RESERVER staar ikke i balansen i det hele tatt: malmen under
    # bakken er ikke en balansepost. Driftsmidler UNDERVURDERER derfor en
    # gruves eiendeler, mens de for en rigg traff godt. Et tall over 1,0 for en
    # gruve betyr altsaa ikke dyrt paa samme maate. Flagget staar i raden.
    ("BTU",  "Peabody Energy",   "kull",      "Kull"),
    ("ARLP", "Alliance Resource", "kull",     "Kull"),
    ("HCC",  "Warrior Met Coal", "kull",      "Kull, metallurgisk"),
    ("AMR",  "Alpha Metallurgical", "kull",   "Kull, metallurgisk"),
    ("VALE", "Vale",             "jernmalm",  "Jernmalm"),
    ("RIO",  "Rio Tinto",        "jernmalm",  "Jernmalm"),
    ("BHP",  "BHP Group",        "jernmalm",  "Jernmalm"),
]

# Selskaper der driftsmidler undervurderer eiendelene fordi reservene ikke
# staar i balansen. EV/PPE leses ikke som «dyrt» for disse.
GRUVER = {"BTU", "ARLP", "HCC", "AMR", "VALE", "RIO", "BHP"}

# IKKE MAALBARE HERFRA, og det skal staa: Labrador Iron Ore Royalty (LIF.TO) og
# Champion Iron (CIA.TO) rapporterer ikke til SEC. Tickerne CIA og LIF der er
# Citizens Inc og Life360, altsaa helt andre selskaper, saa et oppslag paa dem
# ville gitt tall fra feil foretak. Bordets egen tilbudsfrys har likevel
# Champions investeringer gjennom en annen kilde, saa segmentet er daekket selv
# om aksjen ikke er det. LIF.TO er dessuten et ROYALTY-selskap: eiendelene er en
# eierandel i IOC og en bruttoroyalty, ikke fysiske anlegg, saa EV mot
# driftsmidler ville vaert meningsloest for den uansett.

# ---------------------------------------------------------------------------
# TRANSAKSJONER: brukt mot ny kapasitet, det direkte maalet. Hentet for haand
# 26.12.2026 og oppdateres IKKE av seg selv. Datoen staar paa hver linje.
# Dette er parallellen til at en fem aar gammel Kamsarmax kostet 0,78 av en
# nybygg i 2020, altsaa den konfigurasjonen som ga 4,7 ganger i Star Bulk.
TRANSAKSJONER = {
    "hentet": "2026-12-25",
    "rigg_dyp": {
        # TRE transaksjoner, ikke én, etter Frodes «hent flere salg» 26.12.2026.
        # De spenner hele skalaen fra skrap til arbeidsklart skip, og de peker
        # samme vei. Laveste og hoeyeste brukte pris staar hver for seg.
        "brukt_musd": 169,
        "brukt_musd_hoy": 300,
        "brukt_hva": (
            "1) Deep Value Driller, syvendegenerasjons boreskip fra 2014, solgt "
            "til Eldorado Drilling for 300 millioner dollar, 70 ved signering og "
            "230 i tredje kvartal 2026. Saipem hadde foerst avtalt 272,5, og den "
            "avtalen falt. Dette er et arbeidsklart skip, altsaa oevre ende. "
            "2) Valaris DS-13 og DS-14 kjoept for 337 millioner samlet, altsaa "
            "168,5 per skip, men kaldstablet: reaktivering anslaas til 40 til 50 "
            "millioner i én kilde og 100 til 150 i en annen, saa alt inkludert "
            "blir 210 til 290 per skip. Det treffer det samme spennet. "
            "3) Gulvet: Noble resirkulerte to boreskip for 41 millioner samlet, "
            "altsaa 20,5 per skip, og Transocean solgte Discoverer Luanda til "
            "resirkulering. Et skip som ikke skal arbeide igjen er verdt "
            "skrapstaalet, og det er grunnen til at flaaten krymper."),
        "ny_musd_lav": 600, "ny_musd_hoy": 1000,
        "ny_hva": ("Anslag, ikke transaksjon: 600 til 750 millioner historisk, "
                   "850 millioner til over 1 milliard for syvende generasjon i "
                   "dag. Transocean oppgir over 1 milliard og fem aars "
                   "leveringstid. At det ikke finnes ferske nybyggpriser er "
                   "selve poenget: ingen bestiller."),
        "kilde": ("Oslo Boers NewsWeb og offshore-energy.biz 17.02.2026 om Deep "
                  "Value Driller; Esgian-analyse om DS-13, DS-14 og DS-11; "
                  "offshore-mag.com om resirkuleringene"),
        # Motstykket til jackups: her svarer tilbudet IKKE.
        "tilbudet_svarer": False,
        "svarer_hvorfor": (
            "Ingen nye boreskip er bestilt siden 2014, og ingen stor aktoer har "
            "lagt inn en spekulativ nybyggordre i denne syklusen. Ordreboken fra "
            "2015 og 2016 var levert innen 2018 og 2019. Leveringstiden er minst "
            "fem aar, saa selv om noen bestilte i dag, kommer ikke ny kapasitet "
            "foer 2029 eller 2030. Regnestykket forklarer hvorfor: et nybygg "
            "krever dagrater over 720 000 dollar med femaarskontrakt for aa "
            "forsvare seg, mens ultradypt vann i dag ligger paa 480 000 til "
            "550 000. Tilbudet kan altsaa ikke svare foer ratene stiger rundt 40 "
            "prosent til, og da tar det fem aar. Det er den lengste frysen i "
            "materialet, lengre enn toerrbulk i 2020."),
    },
    "rigg_grunt": {
        # RETTET 26.12.2026. Foerste versjon satte nybygg til 200 til 250
        # millioner fra sekundaerkilder uten datering, og fikk forholdet 0,29
        # til 0,36. Det var for hoeyt. Dalian Shipbuilding Offshore fikk i
        # september tildelt to 400-fots jackups til 1,7722 milliarder yuan
        # samlet, altsaa i stoerrelsesorden 125 millioner dollar per rigg med
        # kurs rundt 7,1. Da blir forholdet 0,46 til 0,58, ikke 0,29 til 0,36.
        "brukt_musd": 57.4,
        "brukt_hva": ("TO transaksjoner, begge fra Borrs egne 6-K til SEC, som "
                      "er primaerkilde: fem premium jackups fra Noble for 360,0 "
                      "millioner dollar samlet, avtalt desember 2025 og "
                      "gjennomfoert januar 2026, altsaa 72,0 per rigg, alle "
                      "levert 2008 eller senere; og fem singaporske "
                      "jackup-selskaper til felleskontrollert BC Ventures for "
                      "287,0 millioner samlet, avtalt 23.03.2026 og gjennomfoert "
                      "29.07.2026, altsaa 57,4 per rigg. Spennet brukt er "
                      "57,4 til 72,0."),
        "brukt_musd_hoy": 72.0,
        "ny_musd_lav": 120, "ny_musd_hoy": 130,
        "ny_hva": ("Dalian Shipbuilding Offshore, to 400-fots jackups til "
                   "1,7722 milliarder yuan samlet for CNPC Offshore "
                   "Engineering, levering desember 2026 og mai 2027. Dette er "
                   "en FAKTISK tildeling, ikke et anslag, i motsetning til "
                   "nybyggtallet for dypt vann."),
        "kilde": ("Borr Drilling, Form 6-K Q1 og Q3 2026, sec.gov; "
                  "oceanwideinsight.com om Dalian-tildelingen"),
        # DETTE ER DET VIKTIGSTE FUNNET, og det gaar IMOT tesen.
        "tilbudet_svarer": True,
        "svarer_hvorfor": (
            "Jackup-ordreboken er IKKE tom. Dalian bygger to 400-fots jackups "
            "med levering desember 2026 og mai 2027. ARO Drilling bygger "
            "Kingdom 3 og Kingdom 4 ved IMI i Saudi-Arabia, og det er kuttet "
            "staal i Kingdom 4. Markedsoversikter anslaar 8 til 12 "
            "jackup-leveranser i aaret i 2026 og 2027, i hovedsak fra kinesiske "
            "og midtoestlige verft. Leveringstiden er to til tre aar, ikke fem. "
            "Det er nettopp DETTE toerrbulk i 2020 ikke hadde, og grunnen til "
            "at frysen der holdt lenge nok til aa gi 4,7 ganger. Et lavt "
            "forholdstall uten fryst tilbud er VLCC i april 2020: forholdet var "
            "0,85, raten 80 000 dollar dagen, og to aar senere var den ned 72 "
            "prosent. Grunt vann skal derfor ikke leses som dypt vann."),
    },
}
# Der SEC lister selskapet under en annen ticker enn boersen. Valaris handles
# som VAL paa NYSE, men SEC fant det 26.12.2026 bare under OTC-tickeren VALWF.
# Kursen hentes fortsatt paa boerstickeren; dette gjelder bare regnskapstallene.
CIK_OVERSTYRING = {"VAL": "0000314808"}

# LEVERINGSTID paa NY kapasitet, i maaneder. Dette er det som avgjoer om
# taalmodighet betaler seg: ventetiden maa vaere begrenset av noe fysisk, ikke
# av stemning. Tallene er hentet for haand 26.12.2026, samme dag som
# transaksjonene, og oppdateres ikke av seg selv.
LEVERINGSTID_MND = {
    "rigg_dyp": 60,    # Transocean oppgir selv fem aar for nytt boreskip.
    "rigg_grunt": 30,  # To til tre aar; Dalian leverer des. 2026 og mai 2027.
    "rigg_land": 6,    # Landrigg bygges og reaktiveres paa maaneder, ikke aar.
    "aluminium": 36,   # Nytt verk, men hvilende kapasitet startes paa maaneder.
}
# Over denne grensen regnes frysen som fysisk, altsaa lang nok til at
# taalmodighet er en edge og ikke bare venting. Satt til fire aar fordi
# toerrbulk 2020, som faktisk ga 4,7 ganger, hadde to til tre aar, mens dypt
# vann i dag har fem. Grensen skiller dem.
LANG_FRYS_MND = 48
# Sykluslav regnes fra dette aaret, ikke fra finanskrisen.
BUNN_FRA_AAR = 2018

ANKER_TOERRBULK = {
    "hva": "Kamsarmax, fem aar gammel mot nybygg, 2020",
    "forhold": 0.78,
    "utfall": ("Raten gikk fra 9 800 til 26 500 dollar dagen paa to aar. "
               "Star Bulk gikk fra 5,09 til 24,04 dollar, altsaa 4,7 ganger."),
}

# IFRS-navn for de samme begrepene. Vale, Rio Tinto og BHP tagger her.
# «Equity» i IFRS inkluderer minoritetsinteresser, som us-gaap sin
# StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest, mens
# EquityAttributableToOwnersOfParent svarer til StockholdersEquity. Paret er
# satt opp slik at de to begrepene holdes fra hverandre ogsaa her, av samme
# grunn som for Nabors: blandes de, teller minoritetsinteresser som gjeld.
IFRS_NAVN = {
    "StockholdersEquity": "EquityAttributableToOwnersOfParent",
    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest": "Equity",
    "PropertyPlantAndEquipmentNet": "PropertyPlantAndEquipment",
    "PropertyPlantAndEquipmentGross": "PropertyPlantAndEquipment",
    "Liabilities": "Liabilities",
    "CashAndCashEquivalentsAtCarryingValue": "CashAndCashEquivalents",
    "Assets": "Assets",
    "AssetsNoncurrent": "NoncurrentAssets",
}

SEC_TAGS = {
    # TO egenkapitalbegreper, med vilje, fordi de svarer paa hver sin ting.
    # «egenkapital» er aksjonaerenes del og brukes til pris mot bok.
    # «egenkapital_totalt» inkluderer minoritetsinteresser og brukes til aa
    # regne forpliktelser som eiendeler minus egenkapital. Maalt 26.12.2026:
    # med bare aksjonaerenes del ble Nabors sine forpliktelser 3 877 mot
    # 2 948 tagget, altsaa 31,5 prosent for hoeyt, fordi minoritetene i
    # samarbeidet med Saudi Aramco da ble talt som gjeld.
    # Pris mot bok tar helst aksjonaerenes del, men godtar varianten med
    # minoritetsinteresser naar den er ferskere, ellers mistet Helmerich og
    # Alcoa tallet helt. Da settes pb_inkluderer_minoritet, saa det er synlig.
    "egenkapital": ["StockholdersEquity",
                    "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"],
    "egenkapital_totalt": [
        "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",
        "StockholdersEquity"],
    "driftsmidler": ["PropertyPlantAndEquipmentNet", "PropertyPlantAndEquipmentGross"],
    # Forpliktelser hentes helst direkte, men REGNES om tagen mangler, se
    # nedenfor. Foerste versjon proevde seks gjeldstagger etter tur, og da
    # valgte selskapene hver sin: Transocean fikk
    # LongTermDebtAndCapitalLeaseObligations, Nabors LongTermDebtNoncurrent og
    # Century DebtLongtermAndShorttermCombinedAmount. De betyr ikke det samme.
    # Weatherford kom ut med nettogjeld 55 millioner dollar og gearing 0,05,
    # altsaa tilsynelatende gjeldfritt, fordi tagen utelot kortsiktig gjeld.
    # Tall som ikke er sammenlignbare paa tvers av selskaper er verre enn ingen
    # tall. Liabilities er totale forpliktelser, konservativt definert: den tar
    # med leverandoergjeld og pensjoner ogsaa.
    "forpliktelser": ["Liabilities"],
    "kontanter": ["CashAndCashEquivalentsAtCarryingValue"],
    "eiendeler": ["Assets"],
    # Reserve for driftsmidlene. Borr Drilling og Seadrill foerer riggene slik
    # at den udimensjonerte PropertyPlantAndEquipmentNet bare er et fragment:
    # Borr fikk 2 millioner dollar mot en balanse paa 3 700. Begge bruker
    # us-gaap, ikke IFRS, saa navnerommet var ikke aarsaken. Anleggsmidler er
    # ikke det samme som riggene, men for et riggselskap er det naer nok til aa
    # vaere et maal, og feltet sier hvilken tag som er brukt.
    "anleggsmidler": ["AssetsNoncurrent"],
}

# To vakter, begge satt etter at feltet produserte tull 26.12.2026.
#
# 1 SAMME PERIODE. Transocean fikk foerst dekning 1,07 av driftsmidler per
#   30.09.2026 og nettogjeld per 31.12.2016, fordi koden tok siste verdi per
#   felt uten aa kreve at de var fra samme regnskap. Et forholdstall av tall fra
#   to tiaar er ikke et forholdstall. Naa regnes dekning og gearing bare naar
#   tallene som inngaar er fra samme periode, innenfor dette spennet.
MAKS_SPREK_DAGER = 120
# 2 RIKTIG TAG. Borr Drilling fikk driftsmidler 2 millioner dollar og Seadrill
#   27, mot en markedsverdi paa 1 478 og 2 794. Begge foerer riggene under egne
#   tagger, saa PropertyPlantAndEquipmentNet fanget opp kontorutstyr, og
#   gearingen ble 1 256. For et riggselskap maa driftsmidlene vaere en vesentlig
#   del av balansen. Er de under dette, er tagen feil, og feltet sier det i
#   stedet for aa regne.
MIN_PPE_AV_EIENDELER = 0.15
# Avvik mellom tagget og avledet forpliktelse over dette merkes som usikkert.
MAKS_AVVIK = 0.10
# Under denne andelen driftsmidler av balansen er selskapet aktivalett, og
# EV mot driftsmidler kan ikke sammenlignes med et riggselskaps.
MIN_AKTIVATUNG = 0.40


def _kontakt():
    """SEC krever en kontakt i User-Agent. Den leses, aldri skrives inn her."""
    v = os.environ.get("SEC_KONTAKT")
    if v:
        return v
    sti = os.path.join(ROT, "tilbud_b.py")
    if os.path.exists(sti):
        with open(sti, encoding="utf-8") as f:
            m = re.search(r'SEC_UA\s*=\s*\{"User-Agent":\s*"([^"]+)"', f.read())
        if m:
            return m.group(1)
    raise SystemExit("SEC_KONTAKT er ikke satt, og SEC_UA finnes ikke i tilbud_b.py")


def _hent(u, ua, t=40):
    r = urllib.request.Request(u, headers={"User-Agent": ua})
    with urllib.request.urlopen(r, timeout=t) as sv:
        return json.load(sv)


# Felt der REKKEFOELGEN paa taggene bestemmer, ikke hvilken som er ferskest.
# egenkapital_totalt MAA vaere varianten med minoritetsinteresser naar den
# finnes, ellers blir forpliktelsene feil. For de andre feltene vinner
# ferskeste tag, som var noedvendig for Alcoa og Helmerich.
REKKEFOELGE_STYRER = ("egenkapital_totalt",)


def _sec_serie(cik, tags, ua, foerste_vinner=False):
    """Hele serien som {sluttdato: verdi}, ikke bare siste.

    Siste verdi per felt var feil, og vakten avdekket det: for Transocean
    rapporteres LongTermDebtNoncurrent sist i 2016, mens balansen ellers er fra
    2026, og for Alcoa og Century staar gjelden bare i aarsrapporten. Koden
    sammenlignet da et kvartal med et annet aar. Naa hentes hele serien, saa
    hvert tall kan velges fra SAMME periode som driftsmidlene."""
    # Alle taggene proeves, og den med FERSKEST data vinner. Aa ta den foerste
    # som hadde noe data var feil: Alcoa og Helmerich foerer StockholdersEquity
    # bare aarlig, mens kvartalstallet staar under varianten med
    # minoritetsinteresser. Da sto begge uten pris mot bok selv om tallet fantes.
    # TO NAVNEROM, lagt til 26.12.2026. Vale, Rio Tinto og BHP foerer regnskap
    # etter IFRS og tagger under «ifrs-full», ikke «us-gaap». Foerste kjoering
    # med gruvene ga nan for alle tre. Aarsaken var IKKE at tallene manglet:
    # Vale har ogsaa us-gaap-tagger, men serien STOPPER i 2012, fra den gang
    # selskapet avstemte mot us-gaap. Modulen hentet altsaa en fjorten aar
    # gammel balanse, og MAKS_ALDER_DAGER kastet den. Vakten gjorde jobben sin
    # og hindret at et 2012-tall ble presentert som dagens. Loesningen er aa
    # proeve begge navnerom og la ferskeste data vinne, ikke aa myke opp vakten.
    # TO NAVNEROM. Vale, Rio Tinto og BHP foerer regnskap etter IFRS og tagger
    # under «ifrs-full», ikke «us-gaap». Foerste kjoering med gruvene ga nan for
    # alle tre. Aarsaken var IKKE at tallene manglet: Vale HAR us-gaap-tagger,
    # men serien STOPPER i 2012, fra den gang selskapet avstemte mot us-gaap.
    # Modulen hentet altsaa en fjorten aar gammel balanse, og MAKS_ALDER_DAGER
    # kastet den. Vakten gjorde jobben sin; loesningen er aa hente IFRS i
    # tillegg, ikke aa myke opp vakten.
    #
    # FOERSTE FORSOEK PAA DETTE VAR EN REGRESJON, og den er verdt aa huske:
    # datoene ble sammenlignet FOER skjemafilteret. En serie med en fersk
    # dato fra et skjema som ikke godtas kunne da vinne, og etter filtrering sto
    # den tom. Transocean og Alcoa mistet alle tall, og utvalget endret seg uten
    # at noe var galt med selskapene. Nu filtreres hver serie FOERST, og bare
    # filtrerte serier sammenlignes.
    SKJEMA = ("10-K", "10-Q", "20-F", "6-K", "40-F")
    beste, beste_tag = {}, None
    for tag in tags:
        kandidater = []
        for rom in ("us-gaap", "ifrs-full"):
            navn = IFRS_NAVN.get(tag) if rom == "ifrs-full" else tag
            if not navn:
                continue
            try:
                d = _hent(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}"
                          f"/{rom}/{navn}.json", ua, 30)
            except Exception:
                continue
            # 20-F, 6-K og 40-F maa vaere med: Seadrill og Borr Drilling er
            # utenlandske utstedere og leverer ikke 10-K.
            f = {x["end"]: x["val"] for x in d.get("units", {}).get("USD", [])
                 if x.get("form") in SKJEMA}
            if f:
                kandidater.append(f)
        if not kandidater:
            continue
        # Ferskeste FILTRERTE serie vinner, ogsaa mellom navnerommene.
        ut = max(kandidater, key=max)
        if not ut:
            continue
        if foerste_vinner:
            return ut, tag
        if not beste or max(ut) > max(beste):
            beste, beste_tag = ut, tag
    return beste, beste_tag


def _paa_dato(serie, dato, maks_dager=MAKS_SPREK_DAGER):
    """Verdien naermest dato, men bare innenfor maks_dager. Ellers ingenting,
    saa et forholdstall aldri blander to regnskap."""
    if not serie or not dato:
        return None, None
    d0 = dt.date.fromisoformat(dato)
    beste, bd = None, None
    for k, v in serie.items():
        try:
            avst = abs((dt.date.fromisoformat(k) - d0).days)
        except ValueError:
            continue
        if avst <= maks_dager and (bd is None or avst < bd):
            beste, bd = (v, k), avst
    return (beste if beste else (None, None))


# En kurs eldre enn dette er ikke dagens kurs. Vakt satt 26.12.2026, etter at
# Valaris sto med 78,14 dollar i feltet 24 dager etter at papiret sluttet aa
# handles: Transocean fullfoerte oppkjoepet 1. desember, og Valaris leverte Form
# 15-12G den 11. Feltet leste en frossen sluttkurs som om den var dagens, og
# rangerte selskapet paa fjerdeplass. Samme feilklasse som de blandede
# regnskapsperiodene: et tall som ser ferskt ut uten aa vaere det.
MAKS_KURSALDER_DAGER = 5

# Kjente forbehold per selskap, med dato. Hentet for haand, oppdateres ikke selv.
# Dette fanger det vakten ikke kan: en selskapshendelse mellom balansedagen og i
# dag gjoer teller og nevner til to forskjellige selskaper, og ingen enkelttag
# hos SEC roeper det.
MERKNADER = {
    "RIG": {
        "satt": "2026-12-26",
        "tekst": (
            "MIDT I EN FUSJON. Transocean fullfoerte oppkjoepet av Valaris 1. "
            "desember 2026, byttforhold 15,235 Transocean-aksjer per "
            "Valaris-aksje, og Valaris-eierne fikk 47 prosent av det samlede "
            "selskapet. Balansen i feltet er per 30.09.2026 og er Transocean "
            "ALENE: den mangler Valaris sine rigger. Aksjetallet 1 116 921 983 "
            "er fra forsiden av tredjekvartalsrapporten levert 03.11.2026, "
            "altsaa ogsaa foer closing, mens kursen er etter. Teller og nevner "
            "er derfor to forskjellige selskaper, og EV mot driftsmidler paa "
            "0,94 kan ikke etterproeves foer selskapet leverer en balanse etter "
            "fusjonen, ventelig aarsrapporten i februar 2027."),
        "ekstern_kontroll": (
            "Evercore regnet i fusjonsdokumentet implisitt egenkapitalverdi per "
            "Transocean-aksje til 4,25 til 5,39 dollar paa EV mot 2026-EBITDA og "
            "3,18 til 4,21 paa 2027. Kursen 4,78 ligger INNE i det foerste "
            "spennet og OVER det andre. Paa inntjening er aksjen altsaa ikke "
            "billig, selv om den er billig mot bokfoerte driftsmidler. De to "
            "maalene er uenige, og det skal staa."),
    },
}


def _kurs(sym, idag):
    u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
         f"?range=5d&interval=1d")
    d = _hent(u, "Mozilla/5.0", 25)
    m = d["chart"]["result"][0]["meta"]
    alder = None
    t = m.get("regularMarketTime")
    if t:
        sist = dt.datetime.fromtimestamp(t, dt.timezone.utc)
        alder = (dt.datetime.now(dt.timezone.utc) - sist).days
    return m.get("regularMarketPrice"), m.get("currency"), alder


# NIVAAENE. Reglene staar her, og rekkefoelgen UTLEDES av maalte tall, saa
# feltet ikke bare lagrer en mening. Frodes egen edge, hans ord 26.12.2026:
# «tålmodighet og risktoleranse når aksjen er syklisk». Da er det ventetidens
# lengde som avgjoer, ikke hvor billig aksjen ser ut.
NIVAA_TEKST = {
    1: ("frysen er fysisk: segmentet er fryst, ingen ny kapasitet bestilles, og "
        "leveringstiden er lengre enn fire år"),
    2: ("samme segment, men selskapet eier knapt driftsmidler, så EV mot "
        "driftsmidler måler noe annet enn riggverdi"),
    3: ("fryst på capex, men syklusen er kortere enn fire år, så ny kapasitet "
        "kan rekke fram mens du venter. Se leveringstid_mnd for hvor kort"),
    4: "tilbudet svarer allerede: verftene leverer, så frysen er i ferd med å tine",
    9: "ufullstendige tall, ikke rangert",
}


def _nivaa(rad, forhold):
    """Hvilket nivaa raden hoerer til. Bare maalte verdier avgjoer."""
    if rad.get("tilstand") == "ufullstendig" or rad.get("ev_ppe") is None:
        return 9
    f = forhold.get(rad["segment"]) or {}
    if f.get("tilbudet_svarer") is True:
        return 4
    fryst = rad.get("fryst")
    if not isinstance(fryst, (int, float)) or fryst < FRYST_KREVES:
        return 9
    if (LEVERINGSTID_MND.get(rad["segment"]) or 0) < LANG_FRYS_MND:
        return 3
    return 2 if rad.get("aktivalett") else 1


def _rangering(rader):
    """Innen hvert nivaa: lav gjeld foerst, saa minst alt gaatt.

    De to tallene er de eneste som svarer paa «taaler jeg ventetiden» og «er
    det noe igjen aa hente». Begge er maalt.

    MAALT, IKKE RANGERT, og det er en rettelse. Foerste versjon summerte
    PLASSERINGER, og da havnet Tidewater paa tredjeplass fordi 0,02 lavere
    gjeldsandel enn Noble veide like tungt som at aksjen alt hadde gaatt 15
    ganger mot Nobles 1,9. En plassering kjenner ikke forskjell paa stort og
    smaatt. Naa skaleres hver stoerrelse til 0 til 1 innen nivaaet, saa avstand
    teller.

    Oppgangen maales i LOGARITME, fordi 2 til 4 ganger bruker opp like mye av
    potensialet som 4 til 8. Uten log ville alt under ti ganger sett likt ut
    ved siden av Tidewaters femten.
    """
    for niv in sorted({r["nivaa"] for r in rader}):
        gr = [r for r in rader if r["nivaa"] == niv]
        for noekkel, navn, logg in (("gjeldsandel", "s_gjeld", False),
                                    ("x_fra_bunn", "s_gaatt", True)):
            verdier = {}
            for r in gr:
                v = r.get(noekkel)
                if isinstance(v, (int, float)) and (v > 0 if logg else True):
                    verdier[id(r)] = math.log(v) if logg else v
            if verdier:
                lo, hi = min(verdier.values()), max(verdier.values())
                for r in gr:
                    v = verdier.get(id(r))
                    # Ukjent faar 1,0, altsaa bakerst, ikke midt paa.
                    r[navn] = (1.0 if v is None else
                               0.0 if hi == lo else round((v - lo) / (hi - lo), 3))
            else:
                for r in gr:
                    r[navn] = 1.0
        for r in gr:
            r["skaar"] = round(r["s_gjeld"] + r["s_gaatt"], 3)
    rader.sort(key=lambda r: (r["nivaa"], r["skaar"], r.get("ev_ppe") or 99))
    for i, r in enumerate(rader, 1):
        r["plass"] = i
    return rader


def _rerating(sym):
    """Hvor mange ganger aksjen alt har gaatt fra sykluslaven.

    TID: Yahoo maanedsbarer, merket med maanedens AAPNING. period1 brukes, ikke
    range=max, som gir maanedsbarer uansett intervall. Datoene leses i UTC, men
    bare for aa gruppere maaneder, og ingen beslutning henger paa timen.

    HVORFOR IKKE «under egen topp»: det tallet er oedelagt av omvendte splitter.
    Maalt 26.12.2026 sto Tidewater 97 prosent under en topp paa 2 286 dollar og
    Nabors 97 prosent under 2 461, begge rene splitteartefakter, mens Tidewater
    samtidig hadde gaatt 15 ganger fra bunnen. Ganger fra sykluslaven er det
    eneste av de to som taaler aa bli brukt.
    """
    n = int(dt.datetime(BUNN_FRA_AAR - 2, 1, 1, tzinfo=dt.timezone.utc).timestamp())
    na = int(dt.datetime.now(dt.timezone.utc).timestamp())
    try:
        d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                  f"?period1={n}&period2={na}&interval=1mo", "Mozilla/5.0", 30)
        r = d["chart"]["result"][0]
        par = [(a, b) for a, b in zip(r["timestamp"],
                                      r["indicators"]["quote"][0]["close"]) if b]
    except Exception:
        return None
    etter = [(a, b) for a, b in par
             if dt.datetime.fromtimestamp(a, dt.timezone.utc).year >= BUNN_FRA_AAR]
    if len(etter) < 24:
        # Valaris har bare seks maaneder hos Yahoo, trolig fordi papiret ble
        # byttet ved reorganiseringen. Da sies det, i stedet for aa regne.
        # EGEN noekkel, ikke «mangler». Foerste versjon brukte «mangler», og
        # rad.update overskrev da avnoteringsmeldingen for Valaris, saa feltet
        # sa «bare 6 maanedsbarer» i stedet for «kursen er 24 dager gammel».
        # Den viktigste beskjeden forsvant bak den minst viktige.
        return {"rerating_mangler": f"bare {len(etter)} maanedsbarer siden {BUNN_FRA_AAR}"}
    bts, bunn = min(etter, key=lambda x: x[1])
    kurs = etter[-1][1]
    return {"bunn": round(bunn, 2),
            "bunn_mnd": dt.datetime.fromtimestamp(bts, dt.timezone.utc).strftime("%Y-%m"),
            "x_fra_bunn": round(kurs / bunn, 1) if bunn else None}


def _forhold(seg):
    """brukt delt paa ny, som et baand fordi nybyggprisen er et anslag."""
    t = TRANSAKSJONER.get(seg)
    if not t:
        return None
    # Baandet spenner nå fra LAVESTE brukte mot HOEYESTE nybygg til hoeyeste
    # brukte mot laveste nybygg, saa flere salg per segment gjoer baandet
    # bredere og aerligere, ikke smalere. Ett salg ga et falskt presist tall.
    bh = t.get("brukt_musd_hoy", t["brukt_musd"])
    return {"lav": round(t["brukt_musd"] / t["ny_musd_hoy"], 2),
            "hoy": round(bh / t["ny_musd_lav"], 2),
            "brukt_musd": t["brukt_musd"], "brukt_musd_hoy": bh,
            "brukt_hva": t["brukt_hva"],
            "ny_musd_lav": t["ny_musd_lav"], "ny_musd_hoy": t["ny_musd_hoy"],
            "ny_hva": t["ny_hva"], "kilde": t["kilde"],
            # Et lavt forholdstall betyr ingenting hvis verftene leverer.
            # Se VLCC april 2020 i svarer_hvorfor for grunt vann.
            "tilbudet_svarer": t.get("tilbudet_svarer"),
            "svarer_hvorfor": t.get("svarer_hvorfor"),
            "hentet": TRANSAKSJONER["hentet"]}


def _segfrys(raa, note):
    """Segmentenes tilbudsfryse, fra det feltet som alt maaler den."""
    segfrys = {}
    if not raa:
        note("ADVARSEL: tilbudsfrys mangler, segmentfrysen blir tom. "
             "kontekst_tilbudsfrys MAA kjoere foer denne.")
        return segfrys
    for r in raa.get("rader", []):
        segfrys[r["id"]] = {"fryst": r.get("fryst"), "billig": r.get("billig"),
                            "tilstand": r.get("tilstand"), "navn": r.get("navn")}
    return segfrys


def bygg(note=print, frys_raa=None, tillat_lokal=True):
    ua = _kontakt()
    note(f"SEC-klient: {ua.split()[0]} (kontakt lest, ikke skrevet inn)")
    idag = dt.datetime.now(OSLO).date()

    # Kjeden sender frysen inn fra lageret; kjoeres filen for haand, leses den
    # lokalt. Begge veier maa virke, ellers kan feltet ikke proeves utenfor
    # kjeden, og det var slik begge feilene i dag ble funnet.
    # tillat_lokal er False naar kjeden kaller. Uten den falt feltet tilbake paa
    # den lokale marked/tilbudsfrys.json da lageret ikke hadde filen, og leste da
    # en kanskje gammel frys som om den var ukens. Motproeven 26.12.2026 viste
    # nettopp det: frysen sto full selv med tomt lager. Samme feilklasse som de
    # blandede regnskapsperiodene, saa fallbacket er stengt i kjeden.
    if frys_raa is None and tillat_lokal:
        frys_sti = os.path.join(ROT, "marked", "tilbudsfrys.json")
        if os.path.exists(frys_sti):
            with open(frys_sti, encoding="utf-8") as f:
                frys_raa = json.load(f)
    segfrys = _segfrys(frys_raa, note)

    # CIK-oppslaget. www.sec.gov godtar bare prosjektets egen kontakt.
    try:
        tick = _hent("https://www.sec.gov/files/company_tickers.json", ua, 60)
        cikkart = {v["ticker"].upper(): str(v["cik_str"]).zfill(10)
                   for v in tick.values()}
    except Exception as e:
        raise SystemExit(f"fikk ikke CIK-listen fra SEC: {type(e).__name__}")

    rader = []
    for tic, navn, seg, hva in SELSKAP:
        rad = {"ticker": tic, "navn": navn, "segment": seg, "virksomhet": hva,
               "segment_navn": (segfrys.get(seg) or {}).get("navn"),
               "fryst": (segfrys.get(seg) or {}).get("fryst"),
               "segment_tilstand": (segfrys.get(seg) or {}).get("tilstand")}
        cik = CIK_OVERSTYRING.get(tic) or cikkart.get(tic)
        if not cik:
            # tilstand MAA settes her. Uten den krasjet feltet da Valaris ble
            # lagt til 26.12.2026, fordi utvelgelsen nedenfor leser r["tilstand"]
            # paa hver rad. En ticker SEC ikke kjenner skal gi en ufullstendig
            # linje, ikke stanse hele feltet.
            rad["mangler"] = "ingen CIK hos SEC under denne tickeren"
            rad["tilstand"] = "ufullstendig"
            rader.append(rad)
            continue
        serier, tagger = {}, {}
        for felt, tags in SEC_TAGS.items():
            serier[felt], tagger[felt] = _sec_serie(
                cik, tags, ua, foerste_vinner=(felt in REKKEFOELGE_STYRER))
            time.sleep(0.12)
        # Alle taggene lagres, ikke bare driftsmidlenes: gjeldstagen avgjoer
        # gearingen, og uten den i filen kan ikke et tall ettergaas.
        rad["tagger"] = {k: v for k, v in tagger.items() if v}
        rad["driftsmidler_tag"] = tagger.get("driftsmidler")
        # Alt forankres paa den SISTE datoen der baade driftsmidler og gjeld
        # finnes, ikke paa siste kvartal. Grunnen er at flere selskaper bare
        # oppgir gjelden i aarsrapporten: forankret paa siste kvartal fantes
        # det da ingen gjeld innenfor vinduet, og Alcoa, Helmerich og Century
        # falt ut selv om tallene finnes. Et aarsregnskap som er konsistent er
        # bedre enn et kvartal som mangler halve forholdstallet.
        # Forankringen maa vaere BAADE konsistent og fersk. Forankret paa siste
        # felles dato uten alderskrav havnet Transocean paa 31.12.2016, saa en
        # ti aar gammel balanse moette dagens kurs og ga dekning 0,33. Derfor
        # velges den nyeste felles datoen som ogsaa er fersk nok.
        # Forpliktelser REGNES der tagen mangler: eiendeler minus egenkapital.
        # Liabilities tagges ikke kvartalsvis av alle, og uten dette falt
        # Transocean, Helmerich, Tidewater, Oceaneering og Century ut selv om
        # balansen finnes. Differansen er per definisjon konsistent, og
        # kontrolleres mot tagen der begge finnes (se avvik_forpliktelser).
        avledet = {}
        for k, a in (serier.get("eiendeler") or {}).items():
            e = (serier.get("egenkapital_totalt") or {}).get(k)
            if e is not None and a is not None:
                avledet[k] = a - e
        # Den AVLEDEDE verdien brukes for alle, ikke bare der tagen mangler.
        # Grunnen er maalt: blandet bruk ga 196 prosent avvik mellom tag og
        # differanse for Weatherford og 42 for Nabors, saa selskapene var ikke
        # sammenlignbare med hverandre. Eiendeler minus egenkapital er en
        # regnskapsidentitet og alltid konsistent. Tagen beholdes bare som
        # kontroll, maalt paa forankringsdatoen, se avvik_forpliktelser.
        tagget = dict(serier["forpliktelser"])
        if avledet:
            serier["forpliktelser"] = avledet
            rad["forpliktelser_avledet"] = True
        # Anleggsmidler teller ogsaa som aktivaside i forankringen: Seadrill
        # oppgir ingen fersk PropertyPlantAndEquipmentNet i det hele tatt, og
        # uten dette fikk selskapet ingen dato aa forankre paa.
        aktiva = set(serier["driftsmidler"]) | set(serier.get("anleggsmidler") or {})
        felles = sorted(aktiva & set(serier["forpliktelser"]), reverse=True)
        ppe_dato = None
        for k in felles:
            try:
                if (idag - dt.date.fromisoformat(k)).days <= MAKS_ALDER_DAGER:
                    ppe_dato = k
                    break
            except ValueError:
                continue
        rad["forankring_felles"] = bool(felles)
        rad["forankret_paa"] = ppe_dato
        # Kontrollen maales PAA forankringsdatoen. Foerste versjon tok stoerste
        # avvik over hele historikken, og rapporterte da 196 prosent for
        # Weatherford fra et gammelt aar der selskapet restrukturerte, selv om
        # dagens tall stemmer. Et kontrolltall som maaler feil sted er verre enn
        # ingen kontroll, fordi det saar tvil om riktige tall.
        if ppe_dato and ppe_dato in tagget and ppe_dato in avledet and tagget[ppe_dato]:
            rad["avvik_forpliktelser"] = round(
                abs(tagget[ppe_dato] - avledet[ppe_dato]) / tagget[ppe_dato], 4)
            rad["forpliktelser_tagget_musd"] = round(tagget[ppe_dato] / 1e6)
            if rad["avvik_forpliktelser"] > MAKS_AVVIK:
                # Nabors staar 17 prosent etter at minoritetene er tatt med.
                # Rest-avviket ligger trolig i innloesbare minoriteter, som
                # regnskapsmessig staar mellom gjeld og egenkapital. Tallet
                # blir staaende, men merket, for det er en reell usikkerhet.
                rad["forpliktelser_usikre"] = True
        if felles and not ppe_dato:
            rad["forankring_for_gammel"] = felles[0]
        tall, datoer = {}, {}
        for felt in SEC_TAGS:
            tall[felt], datoer[felt] = _paa_dato(serier[felt], ppe_dato)
        rad["datoer"] = {k: v for k, v in datoer.items() if v}
        # Egenkapitalen til pris mot bok tas ALLTID fra siste regnskap, ikke fra
        # forankringen: P/B skal maale dagens kurs mot dagens bok. Dekning og
        # gearing bruker derimot den forankrede, konsistente balansen.
        ek_serie = serier.get("egenkapital") or {}
        ek_dato = max(ek_serie) if ek_serie else None
        rad["egenkapital_per"] = ek_dato
        eldste = ppe_dato or ek_dato
        try:
            d = _hent(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}"
                      f"/dei/EntityCommonStockSharesOutstanding.json", ua, 30)
            ak = sorted(d.get("units", {}).get("shares", []), key=lambda x: x["end"])
            tall["aksjer"] = ak[-1]["val"] if ak else None
        except Exception:
            tall["aksjer"] = None

        try:
            kurs, valuta, kursalder = _kurs(tic, idag)
        except Exception:
            kurs, valuta, kursalder = None, None, None
        rad["kursalder_dager"] = kursalder
        if tic in GRUVER:
            rad["gruve"] = True
            rad["ev_ppe_advarsel"] = (
                "reservene staar ikke i balansen, saa driftsmidler "
                "undervurderer eiendelene. EV/PPE over 1,0 betyr ikke dyrt her")
        if tic in MERKNADER:
            rad["merknad"] = MERKNADER[tic]
        if kursalder is not None and kursalder > MAKS_KURSALDER_DAGER:
            # Papiret handles ikke lenger. Se MAKS_KURSALDER_DAGER: dette er
            # vakten som fanger et avnotert selskap, som Valaris etter at
            # Transocean fullfoerte oppkjoepet 1. desember 2026. Tallene regnes
            # ikke, for en frossen sluttkurs mot dagens balanse er meningsloest.
            rad["kurs"] = kurs
            rad["valuta"] = valuta
            rad["regnskap_per"] = eldste
            rad["mangler"] = (f"kursen er {kursalder} dager gammel, så papiret "
                              f"handles trolig ikke lenger. Selskapet kan være "
                              f"avnotert eller kjøpt opp")
            rad["kurs_for_gammel"] = True
            rad["tilstand"] = "ufullstendig"
            rader.append(rad)
            note(f"   {tic:<5} HOPPET OVER: kurs {kursalder} dager gammel")
            continue
        rad.update({"kurs": kurs, "valuta": valuta, "regnskap_per": eldste})
        if eldste:
            alder = (idag - dt.date.fromisoformat(eldste)).days
            rad["regnskap_alder_dager"] = alder
            if alder > MAKS_ALDER_DAGER:
                rad["gammelt_regnskap"] = True

        # FRISKSTART. Maalt 26.12.2026, og det er den groveste fellen i feltet.
        # Valaris skrev driftsmidlene ned fra 10 960 til 891 millioner dollar paa
        # ett aar, fra 2020 til 2021. Det er ikke avskrivning, det er
        # friskstart-regnskap etter chapter 11, som setter eiendelene til
        # markedsverdi paa bunnen av syklusen. Nobles serie begynner i 2021 og
        # har ingen historikk foer. Transocean har ingen slike tagger og en jevn
        # kurve fra 17 402 til 12 577 over ni aar: selskapet er det ENESTE av de
        # store flyterborerne som aldri gikk konkurs.
        #
        # Foelgen: EV mot driftsmidler kan IKKE sammenlignes over den grensen.
        # Transoceans nevner er historisk kost gjennom tiaar, Valaris sin er et
        # bunnmaal fra 2021. Det gjoer Transocean kunstig billig og Valaris
        # kunstig dyr, bare av regnskapshistorie. Derfor veier transaksjonene
        # tyngre enn bokfoert verdi, og derfor staar dette som et merke.
        # MERK hva merket IKKE fanger: et selskap hvis serie BEGYNNER ved
        # friskstarten viser ikke noe fall, fordi det ikke finnes et tall foer.
        # Noble er akkurat slik, serien starter i 2021 paa 1 479 millioner mot
        # 5 403 i dag, uten historikk foer reorganiseringen. Fravaer av merket
        # beviser altsaa ikke at boken staar urort.
        aarlig = sorted((k, v) for k, v in (serier.get("driftsmidler") or {}).items()
                        if k.endswith(("-12-31", "-06-30")) and v)
        for i in range(1, len(aarlig)):
            if aarlig[i][1] < 0.5 * aarlig[i - 1][1]:
                rad["bok_nullstilt"] = aarlig[i][0]
                rad["bok_nullstilt_fra_til"] = [round(aarlig[i - 1][1] / 1e6),
                                                round(aarlig[i][1] / 1e6)]

        ak_, ppe = tall.get("aksjer"), tall.get("driftsmidler")
        if ppe is None and tall.get("anleggsmidler"):
            ppe = tall["anleggsmidler"]
            rad["driftsmidler_tag"] = "AssetsNoncurrent"
            rad["driftsmidler_erstattet"] = ("SEC oppgir ingen driftsmidler på "
                                             "denne datoen, så anleggsmidler "
                                             "brukes i stedet")
        gj, ka = tall.get("forpliktelser"), tall.get("kontanter") or 0
        # P/B paa ferskeste egenkapital, og bare hvis den er fersk nok.
        ek = ek_serie.get(ek_dato) if ek_dato else None
        if ek_dato:
            rad["egenkapital_alder_dager"] = (idag - dt.date.fromisoformat(ek_dato)).days
        if ek and ak_ and kurs and rad.get("egenkapital_alder_dager", 9999) <= MAKS_ALDER_DAGER:
            rad["bok_per_aksje"] = round(ek / ak_, 2)
            rad["pb"] = round(kurs / (ek / ak_), 2)
            if tagger.get("egenkapital", "").endswith("NoncontrollingInterest"):
                rad["pb_inkluderer_minoritet"] = True
        elif ek_dato:
            rad["pb_utelatt"] = f"ferskeste egenkapital er fra {ek_dato}"
        if ak_ and kurs:
            rad["markedsverdi_musd"] = round(kurs * ak_ / 1e6)
        if ppe and gj is None:
            # Manglende forpliktelser maa ALDRI leses som null: da ser et
            # belaant selskap ubelaant ut, og det er den farligste feilen
            # dette feltet kan gjoere.
            rad["driftsmidler_musd"] = round(ppe / 1e6)
            rad["mangler"] = ("SEC oppgir ingen forpliktelser innenfor samme "
                              "periode som driftsmidlene, og manglende "
                              "forpliktelser regnes aldri som null")
        elif ppe:
            rad["driftsmidler_musd"] = round(ppe / 1e6)
            rad["forpliktelser_musd"] = round(gj / 1e6)
            rad["kontanter_musd"] = round(ka / 1e6)
            # VAKT 2: er tagen i det hele tatt riktig? Se MIN_PPE_AV_EIENDELER.
            eiend = tall.get("eiendeler")
            anl = tall.get("anleggsmidler")
            if eiend and ppe / eiend < MIN_PPE_AV_EIENDELER and anl and \
                    anl / eiend >= MIN_PPE_AV_EIENDELER:
                # Reserveloesningen, se «anleggsmidler» i SEC_TAGS.
                rad["driftsmidler_erstattet"] = (
                    f"{rad.get('driftsmidler_tag')} ga bare "
                    f"{100 * ppe / eiend:.1f} prosent av balansen, så "
                    f"anleggsmidler brukes i stedet")
                ppe = anl
                rad["driftsmidler_musd"] = round(ppe / 1e6)
                rad["driftsmidler_tag"] = "AssetsNoncurrent"
            if eiend and ppe / eiend < MIN_PPE_AV_EIENDELER:
                rad["mangler"] = (
                    f"driftsmidlene er bare {100 * ppe / eiend:.1f} prosent av "
                    f"balansen, så {rad.get('driftsmidler_tag')} fanger ikke "
                    f"riggene, og anleggsmidler hjelper ikke")
                rad["tag_feil"] = True
            else:
                # VAKT 1: er tallene fra samme regnskap? Se MAKS_SPREK_DAGER.
                brukt = [datoer[f] for f in ("driftsmidler", "forpliktelser",
                                             "kontanter") if datoer.get(f)]
                sprek = None
                if len(brukt) >= 2:
                    d0 = [dt.date.fromisoformat(x) for x in brukt]
                    sprek = (max(d0) - min(d0)).days
                rad["sprek_dager"] = sprek
                if sprek is not None and sprek > MAKS_SPREK_DAGER:
                    rad["mangler"] = (
                        f"tallene er fra ulike regnskap, {sprek} dager fra "
                        f"eldste til nyeste ({', '.join(sorted(set(brukt)))}), "
                        f"så tallene ville blandet perioder")
                    rad["blandede_perioder"] = True
                elif rad.get("markedsverdi_musd"):
                    # EV mot driftsmidler, ett tall med samme definisjon for
                    # alle: hva markedet OG kreditorene til sammen betaler per
                    # krone bokfoerte driftsmidler, med kontanter trukket fra.
                    # Under 1,0 betyr at hele kapitalen prises lavere enn
                    # eiendelene staar i boekene.
                    ev = kurs * ak_ + gj - ka
                    rad["ev_musd"] = round(ev / 1e6)
                    rad["ev_ppe"] = round(ev / ppe, 2)
                    if eiend:
                        rad["eiendeler_musd"] = round(eiend / 1e6)
                        rad["ppe_andel"] = round(ppe / eiend, 2)
                        if ppe / eiend < MIN_AKTIVATUNG:
                            # EV mot driftsmidler er IKKE sammenlignbart naar
                            # selskapet knapt eier noe. Oceaneering kom ut paa
                            # 9,41 og Weatherford 7,21, men de er ikke dyre, de
                            # eier bare faa eiendeler. Uten dette merket ville
                            # rangeringen lest som om tjenesteselskaper var
                            # dyrest, naar den bare maaler en annen type drift.
                            rad["aktivalett"] = True
                    # Hvor stor del av kapitalen som er forpliktelser. Hoeyt
                    # tall er baade oppsiden og det som tar deg til null.
                    rad["gjeldsandel"] = round(gj / (gj + kurs * ak_), 2)
        else:
            rad["mangler"] = ("SEC oppgir ingen driftsmidler under de tagene "
                              "feltet kjenner, så tallet kan ikke regnes")

        f_ = rad.get("fryst")
        d_ = rad.get("ev_ppe")
        if f_ is None or d_ is None:
            rad["tilstand"] = "ufullstendig"
        elif f_ >= FRYST_KREVES and d_ < EV_PPE_BILLIG:
            rad["tilstand"] = "fryst segment, priset under eiendelene"
        elif f_ >= FRYST_KREVES:
            rad["tilstand"] = "fryst segment, men ikke billig"
        elif d_ < EV_PPE_BILLIG:
            rad["tilstand"] = "billig, men segmentet er ikke fryst"
        else:
            rad["tilstand"] = "ingen av delene"
        rader.append(rad)
        note(f"   {tic:<5} {rad.get('tilstand')}")

    # Hvor mye hver alt har gaatt. Hentes til slutt, saa en feil mot Yahoo ikke
    # velter regnskapstallene, som er de dyre aa hente.
    for rad in rader:
        rr = _rerating(rad["ticker"])
        if rr:
            rad.update(rr)
        time.sleep(0.1)

    forhold = {k: _forhold(k) for k in TRANSAKSJONER if k != "hentet"}
    for rad in rader:
        rad["nivaa"] = _nivaa(rad, forhold)
        rad["nivaa_hvorfor"] = NIVAA_TEKST[rad["nivaa"]]
        rad["leveringstid_mnd"] = LEVERINGSTID_MND.get(rad["segment"])
    _rangering(rader)
    traff = [r for r in rader
             if r["tilstand"] == "fryst segment, priset under eiendelene"]
    naa = dt.datetime.now(OSLO)
    return {
        "id": "aksjefrys",
        "navn": "Aksjer i fryste segmenter, priset mot egne eiendeler",
        "oppdatert": naa.strftime("%Y-%m-%d %H:%M"),
        "oppdatert_tz": "Europe/Oslo",
        "kilder": "SEC XBRL companyconcept, Yahoo for kurs",
        "rader": rader,
        "traff": [r["ticker"] for r in traff],
        "antall_traff": len(traff),
        "transaksjoner": forhold,
        # De ti oeverst, altsaa feltets eget utvalg. Rekkefoelgen er utledet,
        # ikke valgt: nivaa foerst, saa lav gjeld og minst alt gaatt.
        # SKAAR SAMMENLIGNES BARE INNEN ETT NIVAA. Den skaleres per nivaa, saa
        # et nivaa med bare ett selskap gir det 0,00 uten at det betyr noe.
        # Oceaneering staar alene paa nivaa 2 og er et slikt tilfelle.
        "utvalg": [{k: r.get(k) for k in
                    ("plass", "ticker", "navn", "virksomhet", "nivaa",
                     "nivaa_hvorfor", "ev_ppe", "pb", "gjeldsandel",
                     "x_fra_bunn", "bunn_mnd", "leveringstid_mnd", "skaar",
                     "aktivalett", "bok_nullstilt", "forpliktelser_usikre",
                     "merknad", "gruve", "ev_ppe_advarsel")}
                   for r in rader[:10]],
        "anker_toerrbulk": ANKER_TOERRBULK,
        "om": ("Feltet finner selskapene som sitter i segmentene "
               "kontekst_tilbudsfrys har merket som fryste, og måler hvor "
               "billig hvert av dem er mot sine egne eiendeler. Dekning under "
               "1,0 betyr at børsen priser egenkapitalen lavere enn de bokførte "
               "driftsmidlene. Pris mot bok står ved siden av, men er "
               "misvisende alene for selskaper som har skrevet ned i en "
               "nedtur. Tallet kan bare sammenlignes mellom aktivatunge "
               "selskaper: Oceaneering eier bare 16 prosent av balansen i "
               "driftsmidler mot borernes 77 til 81, og er merket aktivalett. "
               "Kurspersentil er bevisst utelatt, fordi omvendte splitter gjør "
               "at Transocean og Nabors begge ser ut som «97 prosent under "
               "topp» uten at det betyr noe. Gearing står synlig fordi den er "
               "både oppsiden og det som tar deg til null. Bokført verdi er "
               "ikke gjenanskaffelse, så transaksjonene øverst er det eneste "
               "direkte målet på brukt mot ny kapasitet, og de er hentet for "
               "hånd og oppdateres ikke av seg selv. Kontekst, ikke en skåre "
               "og ikke et signal."),
    }


def main():
    d = bygg()
    sti = os.path.join(ROT, "marked", "aksjefrys.json")
    os.makedirs(os.path.dirname(sti), exist_ok=True)
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    nan = float("nan")
    print("\nAKSJEFRYS\n")
    print(f"{'tick':<6}{'navn':<20}{'segm':>6}{'kurs':>9}{'P/B':>6}"
          f"{'EV/PPE':>8}{'PPE-del':>9}{'gjeldsdel':>11}  tilstand")
    for r in d["rader"]:
        print(f"{r['ticker']:<6}{r['navn'][:19]:<20}"
              f"{(r['fryst'] if r.get('fryst') is not None else nan):>6.0f}"
              f"{(r.get('kurs') or nan):>9.2f}{(r.get('pb') or nan):>6.2f}"
              f"{(r.get('ev_ppe') or nan):>8.2f}{(r.get('ppe_andel') or nan):>9.2f}"
              f"{(r.get('gjeldsandel') or nan):>11.2f}"
              f"  {'AKTIVALETT, EV/PPE ikke sammenlignbar' if r.get('aktivalett') else r['tilstand']}"
              f"{'  [BOK NULLSTILT ' + str(r['bok_nullstilt'])[:4] + ']' if r.get('bok_nullstilt') else ''}")
    print("\nUTVALGET, utledet av nivaa og maalte stoerrelser:")
    for r in d["utvalg"]:
        xb = r.get("x_fra_bunn")
        print(f"   {r['plass']:>2}. {r['ticker']:<5} nivaa {r['nivaa']}  "
              f"skaar {r.get('skaar'):.2f}  gjeld {r.get('gjeldsandel')}  "
              f"gaatt {f'{xb:.1f}x' if xb else 'ukjent'}  "
              f"lev. {r.get('leveringstid_mnd')} mnd")

    print("\nBRUKT MOT NY KAPASITET, det direkte maalet:")
    for seg, t in d["transaksjoner"].items():
        if t:
            sv = t.get("tilbudet_svarer")
            merke = ("  TILBUDET SVARER, verftene leverer" if sv
                     else "  ingen nye bestilt" if sv is False else "")
            bl, bh = t["brukt_musd"], t.get("brukt_musd_hoy", t["brukt_musd"])
            spenn = f"{bl:g}" if bl == bh else f"{bl:g} til {bh:g}"
            print(f"   {seg:<12} {t['lav']:.2f} til {t['hoy']:.2f}  "
                  f"(brukt {spenn} musd mot ny "
                  f"{t['ny_musd_lav']} til {t['ny_musd_hoy']}){merke}")
    a = d["anker_toerrbulk"]
    print(f"   {'toerrbulk 2020':<12} {a['forhold']:.2f}            {a['hva']}")
    print(f"\nTreff: {', '.join(d['traff']) if d['traff'] else 'INGEN'}")
    print(f"Skrevet {os.path.relpath(sti, ROT)}")


if __name__ == "__main__":
    main()


def kjor(lager, note=print):
    """Kalt fra kjeden i shadow_challenger. MAA gaa etter kontekst_tilbudsfrys
    og FOER dashbord/bygg, som tar aksjefrys.json med i data.json."""
    try:
        raa, _ = lager.les("tilbudsfrys.json")
        d = bygg(note, frys_raa=json.loads(raa) if raa else None,
                 tillat_lokal=False)
        if not d.get("rader"):
            note("   kontekst aksjefrys.json: ingen rader, ikke skrevet")
            return
        tekst = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les("aksjefrys.json")
        if t is None:
            lager.opprett("aksjefrys.json", tekst)
        elif t != tekst:
            lager.erstatt("aksjefrys.json", tekst, sha)
        note(f"   kontekst aksjefrys.json: skrevet, {len(d['rader'])} selskaper, "
             f"{len(d.get('utvalg') or [])} i utvalget")
    except Exception as e:                                        # noqa: BLE001
        note(f"   kontekst aksjefrys.json feilet: {type(e).__name__}: {str(e)[:80]}")


# ---------------------------------------------------------------------------
# SAMMENSLAATT TRANSOCEAN, bygget 26.12.2026 paa Frodes bestilling: «Bygg
# sammenslaatt estimat. Jeg er interessert i hva som reellt er billig, ikke
# noedvendigvis hva regnskapstall sier.»
#
# HVORFOR DET TRENGS: Transocean fullfoerte oppkjoepet av Valaris 1.12.2026.
# Feltets egen rad for RIG blander aksjetall fra foer closing med kurs fra etter,
# og driftsmidler uten Valaris sine rigger. Her settes begge sider i samme
# selskap, og flaaten verdsettes til TRANSAKSJONSPRIS i stedet for bokfoert kost.
#
# HVA SOM ER MAALT OG HVA SOM ER ANSLAG. Alt under «maalt» er hentet fra SEC
# eller fra selskapets egne meldinger ved closing. Alt under «anslag» er mitt,
# bygget paa transaksjonene i TRANSAKSJONER, og det er der usikkerheten ligger.
SAMMENSLAATT = {
    "satt": "2026-12-26",
    "gjelder": "RIG",
    "maalt": {
        # Aksjer: RIG sine egne, pluss nye utstedt til Valaris-eierne.
        "rig_aksjer": 1_116_921_983,          # 10-Q, per 27.10.2026
        "val_aksjer": 69_443_058,             # 10-Q, per 29.10.2026
        "byttforhold": 15.235,
        # Balansene, BEGGE per 30.09.2026, altsaa samme dag.
        "rig_eiendeler": 15_068, "rig_egenkapital": 8_454,
        "rig_ppe": 12_238, "rig_kontanter": 499,
        "val_eiendeler": 5_482, "val_egenkapital": 3_271,
        "val_ppe": 2_259, "val_kontanter": 525,
        # Rentebaerende nettogjeld. Transoceans tall er Evercores anslag i
        # fusjonsdokumentet per 31.12.2025, det ferskeste som er offentlig;
        # Valaris sitt er langsiktig gjeld minus kontanter per 30.09.2026.
        "rig_nettogjeld": 4_807, "val_nettogjeld": 563,
        # Flaaten ved closing, fra selskapets egen melding 01.12.2026.
        "boreskip": 33, "semi": 7, "jackup": 28,
        "ordrereserve_musd": 12_700,
        "selskapets_ev_musd": 16_500,   # selskapets eget tall ved closing
    },
    # ANSLAG. Per enhet, i millioner dollar, forankret i transaksjonene.
    "anslag": {
        "boreskip": [230, 330],
        "boreskip_hvorfor": (
            "Deep Value Driller, 2014-bygd syvendegenerasjon, gikk for 300 i "
            "februar 2026 arbeidsklar. Valaris DS-13 og DS-14 gikk for 168,5 "
            "hver kaldstablet, pluss 40 til 150 i reaktivering. Gulvet er 20,5, "
            "som Noble fikk for to til resirkulering. Flaaten her er i hovedsak "
            "kontraktsfestet og inneholder aattendegenerasjon med 20 000 psi, "
            "som er verdt mer enn 300, og eldre sjettegenerasjon, som er verdt "
            "mindre. 230 til 330 er et blandet snitt, ikke en pris paa én rigg."),
        "semi": [250, 400],
        "semi_rolig": [100, 200],
        "semi_rolig_hvorfor": (
            "Semi i rolig farvann, ikke harsk miljoe. Seadrills egen tabell "
            "skiller de to, og det gjoer en forskjell: en Nordsjoe-semi gaar paa "
            "premiumrater, en Sevan-skrogsemi i Mexicogolfen gjoer ikke det. "
            "Satt lavere enn harsk-miljoe-semi, og dette er ogsaa et anslag."),
        "semi_hvorfor": (
            "SVAKESTE ANSLAGET. Ingen transaksjon funnet for en moderne "
            "harsk-miljoe-semi. Spennet er satt ut fra at de gaar i Nordsjoen "
            "paa premiumrater, og det er altsaa en vurdering, ikke en maaling. "
            "Syv enheter, saa feil her flytter totalen lite: 150 i spenn per "
            "enhet er 1 050 millioner, under syv prosent av flaateverdien."),
        "jackup": [57.4, 72.0],
        "jackup_hvorfor": (
            "To transaksjoner, begge fra Borrs 6-K: fem fra Noble for 360,0 "
            "samlet, altsaa 72,0 per rigg, og fem til BC Ventures for 287,0, "
            "altsaa 57,4. Dette er de best underbygde tallene i hele estimatet."),
    },
}


def sammenslaatt(kurs):
    """Transocean etter fusjonen, mot flaatens TRANSAKSJONSVERDI.

    Returnerer baade EV mot bokfoerte driftsmidler og EV mot anslaatt
    flaateverdi, med spenn. Kontrollen mot selskapets eget EV-tall ligger i
    svaret, saa et estimat som ikke stemmer med virkeligheten blir synlig.
    """
    m = SAMMENSLAATT["maalt"]
    a = SAMMENSLAATT["anslag"]
    nye = m["val_aksjer"] * m["byttforhold"]
    aksjer = m["rig_aksjer"] + nye
    mv = kurs * aksjer / 1e6
    # Forpliktelser som regnskapsidentitet, samme definisjon som ellers i feltet.
    forpl = ((m["rig_eiendeler"] - m["rig_egenkapital"])
             + (m["val_eiendeler"] - m["val_egenkapital"]))
    kont = m["rig_kontanter"] + m["val_kontanter"]
    ppe = m["rig_ppe"] + m["val_ppe"]
    nettogjeld = m["rig_nettogjeld"] + m["val_nettogjeld"]
    # TO EV-tall, med vilje. Feltet bruker alle forpliktelser; markedet og
    # selskapet bruker rentebaerende nettogjeld. De svarer paa hver sin ting.
    ev_bredt = mv + forpl - kont
    ev_gjeld = mv + nettogjeld
    flaate_lav = (m["boreskip"] * a["boreskip"][0] + m["semi"] * a["semi"][0]
                  + m["jackup"] * a["jackup"][0])
    flaate_hoy = (m["boreskip"] * a["boreskip"][1] + m["semi"] * a["semi"][1]
                  + m["jackup"] * a["jackup"][1])
    return {
        "kurs": kurs,
        "aksjer_millioner": round(aksjer / 1e6),
        "nye_aksjer_millioner": round(nye / 1e6),
        "rig_eiernes_andel": round(m["rig_aksjer"] / aksjer, 3),
        "markedsverdi_musd": round(mv),
        "forpliktelser_musd": forpl, "kontanter_musd": kont,
        "nettogjeld_musd": nettogjeld,
        "ev_alle_forpliktelser_musd": round(ev_bredt),
        "ev_nettogjeld_musd": round(ev_gjeld),
        "ppe_bok_musd": ppe,
        "ev_ppe_bok": round(ev_bredt / ppe, 2),
        "flaateverdi_musd": [round(flaate_lav), round(flaate_hoy)],
        "ev_flaate": [round(ev_gjeld / flaate_hoy, 2),
                      round(ev_gjeld / flaate_lav, 2)],
        "enheter": m["boreskip"] + m["semi"] + m["jackup"],
    }


# FLAATER per selskap, hentet for haand 26.12.2026. Dette er det Frode spurte om:
# «en liste med billige selskaper basert paa verdi av eiendeler». Enheter, ikke
# kroner, saa de kan ganges med transaksjonsprisene i SAMMENSLAATT["anslag"].
# SIKKERHETEN VARIERER, og det staar paa hver linje. Et flaatetall som er feil
# med én enhet flytter lite; et som er feil med fem flytter mye.
FLAATER = {
    "RIG": {"boreskip": 33, "semi": 7, "jackup": 28, "sikkerhet": "god",
            "kilde": ("selskapets egen melding ved closing 01.12.2026, 68 "
                      "enheter samlet etter fusjonen med Valaris"),
            "ev_overstyring": "sammenslaatt"},
    "NE": {"boreskip": 17, "semi": 7, "jackup": 6, "sikkerhet": "middels",
           "kilde": ("aarsrapporten for 2025 oppgir 31 enheter, 17 boreskip, 8 "
                     "semier og 6 jackups. Ocean Apex ble solgt til skraping i "
                     "juli 2026, saa semier er satt til 7. Markedsfoert flaate "
                     "er 28 per 26.10.2026, altsaa noen staar stablet")},
    "SDRL": {"boreskip": 10, "semi": 2, "semi_rolig": 2, "jackup": 1,
             "sikkerhet": "god",
             "kilde": ("PINNET NED 26.12.2026 mot selskapets EGEN tabell "
                       "«Drilling units owned» i aarsrapporten for 2025, Item 1: "
                       "10 boreskip i rolig farvann, 2 semier i rolig farvann, "
                       "2 harsk-miljoe-semier, 1 harsk-miljoe-jackup, og null "
                       "jackups i rolig farvann. Totalt 15 EIDE enheter. "
                       "Navnelisten bekrefter tallet rigg for rigg: West "
                       "Carina, Jupiter, Neptune, Saturn, Tellus, Auriga, Vela, "
                       "Gemini, Polaris og Capella er de ti boreskipene; Sevan "
                       "Louisiana, West Eclipse, West Aquarius og West Phoenix "
                       "er de fire semiene; West Elara er jackupen. De to "
                       "forvaltede boreskipene for Sonangol staar i en EGEN "
                       "tabell og er IKKE eid, saa de er holdt utenfor. "
                       "Kontroll: 15 eide minus 3 stablede pluss 2 forvaltede "
                       "er 14, som er nettopp den markedsfoerte flaaten "
                       "investorpresentasjonen i februar 2026 oppgir. De to "
                       "tellingene stemmer overens.")},
    "BORR": {"boreskip": 0, "semi": 0, "jackup": 31, "sikkerhet": "god",
             "kilde": ("Borrs 6-K for tredje kvartal 2026: 29 premium jackups, "
                       "alle levert 2008 eller senere, pluss fem eid 50/50 "
                       "gjennom BC Ventures, altsaa 2,5 netto, rundet til 31")},
}


def flaateverdi(tic):
    """Flaatens transaksjonsverdi for ett selskap, som et spenn."""
    f = FLAATER.get(tic)
    if not f:
        return None
    a = SAMMENSLAATT["anslag"]
    KL = ("boreskip", "semi", "semi_rolig", "jackup")
    lav = sum(f.get(k, 0) * a[k][0] for k in KL)
    hoy = sum(f.get(k, 0) * a[k][1] for k in KL)
    return {"lav": round(lav), "hoy": round(hoy),
            "enheter": sum(f.get(k, 0) for k in KL),
            "sikkerhet": f["sikkerhet"], "kilde": f["kilde"]}
