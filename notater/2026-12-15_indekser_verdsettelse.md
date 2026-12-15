# Verdsettelse av aksjeindekser med bordets A, Ad og Ar

Skrevet 15.12.2026 av Claude Code, utvidet samme dag. Frodes bestillinger:
- «Kan vi beregne en rå A for indekser som OSEBX, SP og Nasdaq basert på P/E
  og P/B. Og så hente ut detrendet a og rullende a fra denne?»
- «Vi trenger vel ukentlige tall for å bruke syklusbord metodikken. Det er
  rart om det ikke finnes gratis oversikter med daglige eller ukentlige tall
  for dette. Søk bredere»
- «Test S&P med cape som sonde. Vanlige krav: test ulike nivåer for signal og
  flere holdetider»

Modul: `kontekst_indekser.py`, som skriver `indekser.json` i roten. Den er
IKKE koblet inn i kontekstlista i `shadow_challenger.py` og kommer ikke på
bordet før Frode sier ja. Sonde: `sonde_kjor_cape_spx.py`, med utskrift i
`sonder/cape_spx.txt` og `sonder/cape_spx.json`. Ingen frosne filer er endret
(`test_shadow_oos.py` 0 feil).

## Definisjonen er bordets egen, og den er månedlig

A, Ad og Ar er de frosne formlene i `priser.py` (`expanding_pct`,
`expanding_pct_detrend`, `rolling_pct`), importert gjennom `kontekst_miners`,
akkurat som for masse. De brukes på log(P/E) per måned:

- **A (rå):** andelen av hele historikken fram til denne måneden som lå
  høyere, ganger 100. Høy A betyr billig.
- **Ad (detrendet):** samme persentil, men av avviket fra en lineær trend som
  er tilpasset bare på det som var kjent da.
- **Ar (rullende):** persentilen mot de siste 120 månedene.
- Det kreves minst 60 måneder. Tallene deflateres ikke, fordi P/E er et
  forholdstall mellom to nominelle størrelser.

**Bordet trenger ikke ukentlige tall.** Alle segmentene regnes på
månedsserier (MIN_HIST 60 måneder, rullende vindu 120 måneder). Det som
avgjør, er hvor langt tilbake serien går og at metoden er den samme hele
veien, ikke hvor ofte den oppdateres. WorldPERatio oppdaterer siste måned
daglig, så dagens verdi er alltid fersk.

## Dekning etter det bredere søket

| Indeks | Mål | Kilde | Frekvens | Brukt periode | Status |
|---|---|---|---|---|---|
| S&P 500 | P/E (12 mnd) | Shiller, ie_data.xls | månedlig | 1871-01 til 2026-09 (1869 mnd) | med |
| S&P 500 | CAPE (P/E10) | samme fil | månedlig | 1881-01 til 2026-12 (1752 mnd) | med |
| S&P 500 | P/B | multpl.com | kvartalsvis fra 1999 | | mangler: nekter tilkobling |
| Nasdaq-100 | P/E (12 mnd) | WorldPERatio, QQQ-fondet | månedlig, siste daglig | 1999-03 til 2026-12 (334 mnd) | med |
| Nasdaq-100 | P/B | Siblis (betalt), ChartRow (bare dagens 7,3) | | | mangler |
| Norge, MSCI Norway | P/E (12 mnd) | WorldPERatio, NORW-fondet | månedlig, siste daglig | 2010-11 til 2026-12 (194 mnd) | med |
| OSEBX | P/E og P/B | Börsdata (krever konto) | | | mangler |

Kilder som ble prøvd og ikke holdt:
- **GuruFocus** (Nasdaq-100 P/E, S&P 500 P/B) og **Trendonify** (P/E per land)
  svarer 403 på henting.
- **S&P Dow Jones' eget regneark** (`sp-500-eps-est.xlsx`, med bokført verdi
  per aksje) svarer også 403.
- **multpl.com** nekter tilkobling både herfra og fra en annen maskin.
- **Siblis Research** gir gratis bare ti årsslutt-tall. Månedlige tall er
  betalt.
- **VCP Scanner** har ukentlig P/E for Nasdaq-100, men bare fra 2021. Serien
  går motsatt vei av alle de andre i 2026 (38 til 41 mot 32 til 34).
- **Börsdata** krever konto.
- **MSCIs egne verktøy** har nivåer, men ingen gratis historikk for P/E eller
  P/B funnet.
- **Ødegaards data for Oslo Børs** har avkastninger og faktorer, men ikke P/E
  eller P/B per måned.

**Hvorfor WorldPERatio bare brukes fra fondenes start.** WorldPERatio har
Nasdaq-100 fra 1990 og Norge fra 1994, men fondene startet i 1999 og 2010, og
de oppgir ikke hvor tallene før kommer fra. For S&P 500 kunne skjøten
kontrolleres:
- Til 1992 er serien Shillers tall for tall.
- Fra 1993 bygger den på SPY, og den delen ligger rundt 23 prosent lavere.
- I 2008/09 bommer den helt: 11 til 14 mot Shillers 59 til 124.

En skjøt av to metoder gir feil A, fordi den nye delen ser billigere ut mot
den gamle. Derfor brukes bare fondsperioden.

**Kontroll av Nasdaq-100 mot andre kilder.** Seriene stemmer der de kan
sammenlignes:
- November 2026: 28,53 mot Siblis 28,61.
- 14.12.2026: 23,89 mot ChartRows faktaarkmetode 23,7.

Årsslutt-tallene ligger 5 til 25 prosent under Siblis. WorldPERatio holder
tapsbedriftene utenfor, og det trekker tallet ned.

**Varsel om WorldPERatio:** samme nettsted viser P/E 4,2 for MSCI Emerging
Markets og 0,25 for Brasil, og det er åpenbart feil. Fila har derfor feltet
`hopp_siste_mnd_pst`. Siste måned har Nasdaq-100 falt 16,3 prosent og Norge
15,4 prosent i P/E. For Nasdaq stemmer fallet med ChartRow og med sterk
inntjeningsvekst (Siblis: +49 prosent på et år), men det bør følges.

**MSCI Norway er ikke OSEBX.** MSCI Norway har rundt et dusin store selskaper
og domineres av Equinor og DNB.

## Dagens verdier

| Indeks og mål | Måned | Verdi | A | Ad | Ar | Median i brukt periode |
|---|---|---|---|---|---|---|
| S&P 500 P/E | 2026-09 | 25,95 | 7,1 | 17,8 | 39,2 | 15,08 |
| S&P 500 CAPE | 2026-12 | 38,33 | 2,2 | 5,4 | 11,7 | 16,62 |
| Nasdaq-100 P/E | 14.12.2026 | 23,89 | 54,8 | 39,2 | 66,7 | 25,19 |
| MSCI Norway P/E | 14.12.2026 | 10,86 | 64,4 | 76,3 | 75,8 | 12,04 |

Lest slik:
- **S&P 500 er dyr på alle tre målene.**
- **Nasdaq-100 er midt på treet.** Rå A 54,8 er pumpet opp av at historikken
  starter på toppen av IT-boblen (P/E 45 til 80 i 1999 til 2002), mens Ad
  39,2 trekker trenden bort.
- **Norge er rimelig, men ikke i bunnsonen.** Ad 76,3 er nær bordets grense
  på 80.

## Historikk (desember hvert år)

S&P 500, Shiller:

| År | P/E | A | Ad | Ar | CAPE | A | Ad | Ar |
|---|---|---|---|---|---|---|---|---|
| 1920 | 8,51 | 93,8 | 90,7 | 69,2 | 4,78 | 99,8 | 99,8 | 99,2 |
| 1929 | 13,29 | 51,3 | 38,7 | 35,8 | 22,01 | 6,1 | 2,4 | 11,7 |
| 1932 | 16,63 | 18,5 | 13,2 | 24,2 | 8,26 | 86,9 | 81,9 | 83,3 |
| 1949 | 7,13 | 95,8 | 95,7 | 88,3 | 10,53 | 80,7 | 61,5 | 74,2 |
| 1974 | 7,54 | 95,5 | 95,6 | 98,3 | 8,29 | 92,4 | 92,6 | 99,2 |
| 1981 | 8,06 | 92,2 | 91,7 | 76,7 | 7,83 | 93,9 | 92,2 | 96,7 |
| 1999 | 29,66 | 0,8 | 0,8 | 10,8 | 44,20 | 0,0 | 0,0 | 0,0 |
| 2008 | 58,98 | 0,0 | 0,0 | 0,0 | 15,38 | 52,3 | 67,1 | 98,3 |
| 2011 | 14,30 | 50,4 | 73,6 | 95,8 | 20,52 | 21,1 | 44,5 | 77,5 |
| 2020 | 39,26 | 1,1 | 1,2 | 0,0 | 33,77 | 2,2 | 5,4 | 0,0 |
| 2022 | 22,65 | 10,4 | 28,3 | 45,0 | 28,32 | 7,6 | 23,6 | 53,3 |
| 2024 | 28,60 | 3,3 | 9,3 | 10,0 | 37,71 | 1,6 | 4,2 | 2,5 |
| 2025 | 29,06 | 3,1 | 8,9 | 9,2 | 39,59 | 1,2 | 3,1 | 0,0 |

Nasdaq-100 (QQQ) og MSCI Norway (NORW), P/E:

| År | NDX P/E | A | Ad | Ar | Norge P/E | A | Ad | Ar |
|---|---|---|---|---|---|---|---|---|
| 2008 | 18,48 | 97,5 | 65,3 | 97,5 | | | | |
| 2011 | 12,69 | 98,1 | 69,5 | 97,5 | | | | |
| 2016 | 22,39 | 53,7 | 0,9 | 18,3 | 14,60 | 4,1 | 20,3 | 4,1 |
| 2018 | 17,50 | 72,3 | 23,9 | 46,7 | 12,08 | 43,9 | 98,0 | 43,9 |
| 2020 | 32,90 | 25,2 | 0,4 | 1,7 | 15,80 | 4,1 | 45,1 | 4,2 |
| 2021 | 28,76 | 33,2 | 7,3 | 12,5 | 11,84 | 61,2 | 99,3 | 68,3 |
| 2022 | 22,19 | 59,4 | 22,7 | 46,7 | 8,25 | 96,6 | 97,3 | 96,7 |
| 2024 | 34,94 | 18,7 | 3,5 | 1,7 | 10,08 | 72,9 | 74,1 | 79,2 |
| 2025 | 33,62 | 23,6 | 8,7 | 10,8 | 13,97 | 19,2 | 22,0 | 29,2 |

Alle år står i `indekser.json` under `aarlig`, og de siste 180 månedene under
`serie`.

**Etterfølgende P/E sier «dyrt» akkurat i bunnene.** I 1932 og 2008 falt
inntjeningen raskere enn kursen. Desember 2008 har P/E 59 og A 0, altså den
dyreste måneden i historikken, midt i krakket. CAPE har ikke den feilen. Det
samme gjelder Nasdaq og Norge, der bare etterfølgende P/E finnes gratis.

## Sonden: CAPE som signal for S&P 500

`sonde_kjor_cape_spx.py` har kriteriene øverst, skrevet før kjøring, etter
mønsteret til masse-sonden:
- **Signal:** bordets A og Ad på log(CAPE), i formene «A og Ad ≥ T» og
  «Ad ≥ T», for T = 70, 75, 80, 85 og 90.
- **Utfall:** S&P 500 realt med reinvestert utbytte, over 1, 3, 6, 9, 12,
  24, 36 og 60 måneder.
- **CAPE punkt i tid:** inntjeningen er forskjøvet seks måneder, så den var
  kjent da signalet kom.
- **Handel:** signalet handles måneden etter.
- **Episoder:** en ny episode krever minst 12 måneder uten signal.
- **K1:** median over grunnraten og minst 60 prosent positive på 12 og 24
  måneder, i begge halvdeler av historikken (delt i 1956), med minst 4
  episoder per halvdel.
- **K2:** median over grunnraten fra 1993, med minst 3 episoder.

**Resultat: ingen nivåer anbefales, fordi ingen regel har nok episoder til at
kravene kan prøves.** Ingen regel falt heller. Hver regel har 4 til 11
episoder før 1956, men bare 1 til 3 etter, og fra 1993 har nesten ingen regel
noen episode. Den eneste er «Ad ≥ 70», med én episode i februar 2009.
Episodene etter 1956 er juli 1974, 1977, juni 1984 og februar 2009. Shillers
egen CAPE-kolonne gir det samme.

Beskrivende, uten at det er bestått:

| Regel | Episoder før / etter 1956 | 12 mnd, første halvdel | 24 mnd, første halvdel | 24 mnd, andre halvdel |
|---|---|---|---|---|
| A og Ad ≥ 75 | 7 / 1 | +29,1 % (alle mnd +7,7), 86 % pos | +55,8 % (+15,3), 100 % | +28,8 % (+16,3) |
| A og Ad ≥ 80 | 6 / 2 | +37,4 % (+7,7), 83 % | +46,5 % (+15,3), 100 % | +11,2 % (+16,3), 50 % |
| A og Ad ≥ 85 | 4 / 3 | +22,0 % (+7,7), 75 % | +28,2 % (+15,3), 100 % | +28,8 % (+16,3), 100 % |
| Ad ≥ 70 | 11 / 2 | +12,5 % (+7,7), 82 % | +33,9 % (+15,3), 91 % | +38,5 % (+16,3), 100 % |

Det kortsiktige er svakt: på 1 til 3 måneder er medianen ofte under
grunnraten. Det lange er sterkt der det finnes data. **Det viktigste funnet er
at signalet nesten aldri har slått til siden 1990.** CAPE har ligget høyt i
over 30 år. Selv i 2008/09 nådde Shillers CAPE bare Ad 67 (desember 2008), og
CAPE-en punkt i tid kom så vidt over 70 i februar 2009. Hvis S&P 500
kommer på bordet, vil den i praksis stå uten signal.

Samme lærdom som i masse-sonden: kravet om fire episoder i hver halvdel ble
ikke prøvd mot antall episoder før kjøring. Sonden skiller nå «for få
episoder» fra «prøvd og falt». En ny test med andre krav er en ny,
forhåndsregistrert sonde, ikke en ny kjøring av denne.

## Sonden: Nasdaq-100 og Oslo

Frodes bestilling: «Kjør sonder for nasdaq og oslo også». Sonden
`sonde_kjor_indekser_ndx_oslo.py` har utskrift i
`sonder/indekser_ndx_oslo.txt` og `.json`. Kravene er de samme som i
CAPE-sonden, og formene, nivåene og holdetidene er de samme.

- **Signal:** bordets A og Ad på log(P/E) fra WorldPERatio, bare i
  fondsperioden.
- **Utfall, nominelt i fondets valuta:**
  - Nasdaq-100: hovedutfall QQQ med utbytte, kontroll ^NDX.
  - Oslo: hovedutfall OSEBX.OL med utbytte (fra 2013), kontroll NORW.
- **Tid:** P/E-en er regnet på amerikanske sluttkurser, som er kjent
  tidligst 22:00 norsk tid (21:00 i ukene USA og Europa har ulik sommertid).
  Oslo er da stengt, så signalet handles ved utgangen av måneden etter.
  `tidskontroll.py` ble kjørt først og ga 0 feil.

**Episodene ble talt før kriteriene ble skrevet**, uten å se på utfallene.
Nasdaq-100 har 3 episoder (2004, oktober 2008 og 2010), alle i første
halvdel, og Norge har 1 til 2 (2017/2018, 2021/2022). Kravet om fire
episoder per halvdel kan derfor ikke prøves, og sonden er i praksis
beskrivende. Det står i toppen av fila. Kravene ble ikke endret.

**Resultat: ingen nivåer anbefales, og tallene peker heller ikke mot et
signal.**

| Regel | Utfall | Episoder, 12 / 24 mnd | Alle måneder signalet sto på, 12 / 24 mnd | Grunnrate, 12 / 24 mnd |
|---|---|---|---|---|
| Nasdaq «A og Ad ≥ 80» | QQQ | 3 ep: +34,6 / +52,9 % | 37 mnd: +10,2 / +22,0 % | +19,0 / +35,6 % |
| Norge «A og Ad ≥ 80» | OSEBX | 1 ep (2022-04): −6,9 / +11,9 % | 24 mnd: +9,8 / +26,9 % | +14,0 / +25,5 % |
| Norge «Ad ≥ 80» | OSEBX | 2 ep: +2,4 og +10,5 / −9,9 og +9,8 % | 59 mnd: +3,7 / +21,8 % | +14,0 / +25,5 % |

(Episodenes egne grunnrater per halvdel står i utskriften. For Nasdaq er den
+12,9 og +27,0 prosent.)

- **Nasdaq:** episodene ser sterke ut, men en av dem er bunnen i oktober
  2008. Signalet sto på i lange perioder (2004 til 2007 og 2010 til 2012), og
  tar man alle de månedene, lå QQQ under grunnraten. Kontrollen på
  WorldPERatios hele serie fra 1990 (der kilden før 1999 er ukjent) er
  dårligere: «Ad ≥ 70» slo til i desember 2000, midt i fallet etter
  IT-boblen, og ga −40 prosent på 12 måneder.
- **Oslo:** én eller to episoder, og de ligger under grunnraten. Månedene
  signalet sto på, ligger også under på 12 måneder og rundt grunnraten på 24.
  Kontrollen med WorldPERatios hele serie mot OBX fra 2004 (3 til 5
  episoder) er blandet og stort sett under grunnraten.

Kort sagt: med de gratis dataene som finnes, er P/E-historikken for Nasdaq
og Norge for kort til bordets krav, og det som kan ses, gir ingen grunn til
å lete videre etter et nivå.

## Sonden: kapitulasjon D på indeksene, med verdsettelse som tilleggskrav

Frode spurte om andre måter å få indekser inn på bordet. Forslaget var D på
indeksen som signal og verdsettelse som tilleggskrav, og bestillingen var
«Ja, kjør sonden med D og verdsettelse». Sonden er
`sonde_kjor_indekser_d.py`, med utskrift i `sonder/indekser_d.txt` og
`.json`.

**Oppsett:**
- **D er bordets egen formel.** `d_serie` gir hele serien, og kjøringen
  stopper hvis siste verdi avviker fra `kontekst_miners._d`. Den gjorde ikke
  det.
- **Indeksene:**
  - S&P 500: ^GSPC fra 1927.
  - Nasdaq-100: ^NDX fra 1985.
  - Oslo: Ødegaards verdivektede indeks fra 1980, lenket til OSEBX fra
    05.03.2013. Overlappet 2013 til 2024 har korrelasjon 0,98 daglig og 0,97
    månedlig.
- **Verdsettelse for S&P 500:** Shillers Excess CAPE Yield (CAPE-avkastning
  minus realrente) skal ikke ligge i den dyreste tredjedelen av egen
  historikk. For Nasdaq og Oslo vises P/E-skåren bare som informasjon.
- **Krav og tid:** de vanlige kravene, og signalet handles ved utgangen av
  måneden etter.
- **Nivåene T = 40 til 90 ble valgt etter at episodene var talt**, uten at
  utfallene var sett. På 70 til 90 har S&P 500 bare 3 til 5 episoder.

**Resultat: ingen nivåer anbefales, men mønsteret er det samme i alle tre.**

| Regel | 12 mnd, 1. halvdel | 12 mnd, 2. halvdel | 24 mnd, 1. / 2. halvdel | Fra 1993, 12 / 24 mnd |
|---|---|---|---|---|
| S&P «D ≥ 60» | 6 ep +12,8 % (g +6,8) | 4 ep +7,6 % (g +12,1) | +19,7 / +31,4 % (g +12,5 / +21,2) | +7,0 / +22,1 % (g +12,2 / +21,8) |
| S&P «D ≥ 60 og ikke dyrt» | 6 ep +12,8 % (g +6,8) | 4 ep +9,2 % (g +12,1), 100 % pos | +19,7 / +31,4 %, 100 % pos | +8,3 / +22,1 % |
| Oslo «D ≥ 50» | 4 ep +6,0 % (g +14,8) | 2 ep +32,7 % (g +11,4) | +36,5 / +55,9 % (g +31,1 / +19,5) | 5 ep +27,9 / +58,3 % (g +14,3 / +23,3) |
| Nasdaq «D ≥ 50» | 2 ep −13,2 % (g +13,4) | 2 ep +45,1 % (g +20,4) | −6,5 / +80,1 % | 3 ep +24,9 / +59,2 % (g +19,3 / +36,4) |

(g er grunnraten: medianen over alle måneder med D i samme periode.)

- **D kommer for tidlig for tolv måneder.** Der bunnen trakk ut, falt indeksen
  videre etter signalet: S&P 500 i 1937 og 2001, Oslo i 1987 til 1991,
  Nasdaq i 2000/01. Medianen på 12 måneder er da under grunnraten, og det er
  der kravene stopper. På 3 måneder er medianen ofte negativ.
- **På 24 til 36 måneder er signalet over grunnraten nesten overalt.** Det
  gjelder også alle månedene signalet sto på. For S&P «D ≥ 60 og ikke dyrt»
  gir de 84 månedene +26,9 prosent på 24 måneder mot +17,7. For Oslo
  «D ≥ 80» gir 59 måneder +68,4 mot +23,0.
- **Verdsettelseskravet hjelper S&P 500 litt.** Det flytter signalet fra
  mars 2001 (fortsatt dyrt) til juli 2002 og fra januar til mai 1970, og
  andelen positive i andre halvdel blir 100 prosent. Medianen på 12 måneder
  er likevel under grunnraten (+9,2 mot +12,1).
- **Oslo fra 1993 ser sterkt ut** (5 episoder: 1998, 2001, 2008, 2011 og
  2020), men første halvdel med 1987 og bankkrisen trekker ned.
- **I dag** er D 5,8 for S&P 500, 20,6 for Nasdaq og 1,8 for Oslo, altså
  langt unna. ECY ligger i den dyreste femtedelen.

**Hva dette betyr:** D på en aksjeindeks er et bedre utgangspunkt enn
verdsettelse alene, fordi det finnes episoder også i nyere tid. Men det
oppfyller ikke bordets krav på 12 måneder. Det som ser ut til å virke, er en
lengre holdetid (24 måneder). Å gjøre det til en regel nå ville være å velge
holdetiden etter å ha sett utfallene. Skal det prøves, må det være som en
Challenger med egen startdato, eller som en ny forhåndsregistrert sonde på
andre indekser (for eksempel Europa eller Japan) med 24 måneder som krav fra
start.

## Hvis den skal på bordet

1. Frode avgjør om den skal med, og med hvilke indekser.
2. `xlrd` må legges til i `requirements.txt`, fordi Shiller-fila er .xls.
3. Én linje i kontekstlista i `shadow_challenger.py`, etter `kontekst_masse`.
4. `dashbord/bygg.py` og dashbordet må få et sted å vise den. Formatet er
   ikke et segment, fordi én indeks har flere mål.
