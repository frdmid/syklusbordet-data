# Verdsettelsesregimer i shipping: dekningssonde

Skrevet 05.12.2026 kl. 20:10 norsk tid av Claude Code-økten, FØR sonden er
kjørt.

## 1. Bakgrunn og beslutning

Frode 05.12.2026 rundt kl. 20:00: «Kjør. Det er ok å se på shipping på tvers av
segmenter for hovedhypotesen. Segment kan være et av kriteriene vi vurderer
mht hva markedet verdsette».

Hypotesen er den samme som for gull: markedet priser egenskaper ulikt i
ulike faser av syklusen. Kandidater i shipping er soliditet, gearing,
flåtealder, kontantstrøm, størrelse, kontraktsdekning og segment. I gull
stoppet motor C fordi universet var for lite og egenskapene fra
presentasjoner manglet (se `notater/2026-12-03_verdsettelsesregimer_gruver.md`,
avsnitt 13). Derfor kommer en dekningssonde først, uten θ.

## 2. Hva sonden gjør

`sonde_kjor_shipping_dekning.py` med universet i `config/shipping_univers.csv`:

- 74 selskaper notert i New York, Oslo, København, Brussel og Milano, med
  avnoterte fra 2018. Segmentene er tank (råolje, produkt, skytteltank),
  tørrbulk, container (tonnasje og linje), gass (LNG og LPG), kjemikalie,
  bil og diversifisert. Jones Act-selskaper (OSG, Matson, American Tanker),
  offshore og rigg er utelatt. Listen er laget fra hukommelsen og må
  kontrolleres: sonden skriver ut Yahoos navn per ticker.
- Kurser fra Yahoo, regnskap fra ESEF (filings.xbrl.org) og SEC. SEC hentes
  av Cowork med `REGNSKAP_SETT=shipping python3 regime_regnskap.py`, fordi
  SEC krever kontaktadresse.
- Regler for tid, kjøpbarhet og fullt regnskap står i toppen av sonden.

## 3. Beslutningsregel (låst før kjøring)

Månedene juli 2019 til november 2026 (Fearnleys-seriene starter mars 2019).
En måned teller hvis minst 24 kjøpbare selskaper har fullt regnskap på
tidspunktet (egenkapital, kontanter, gjeld og aksjetall). Videre til
preregistrering av θ krever:

1. minst 80 % av månedene med minst 24 selskaper totalt, og
2. minst 80 % av månedene med minst 5 selskaper i HVERT av tank, tørrbulk,
   container og gass.

24 er to ganger kravet på 12 i gull: det gir rom for rangering innenfor
segment og for segment som egenskap. Fem per segment er det minste som gir
mening for en segmentdummy.

Før SEC er hentet regner sonden en ØVRE grense der alle med amerikansk
ticker telles som mulige. Stryker den øvre grensen, stoppes shipping uten at
SEC hentes.

## 4. Hva sonden ikke avgjør

Prisingsmålet. EV/EBITDA er dårlig i shipping fordi EBITDA følger
spotratene. P/NAV er bransjens mål, men NAV krever flåtelister. Valget mellom
pris mot bokført egenkapital, EV mot bokførte skip og NAV fra flåtelister og
Fearnleys-priser tas i preregistreringen, hvis sonden består. Gearing målt
mot vår egen NAV er mekanisk koblet til P/NAV, slik margin var koblet til
EV/EBITDA i gull; det må håndteres da.

## 5. Resultat (kjørt 05.12.2026 20:26, ført 20:42)

**Den øvre grensen stryker. Etter regelen i del 3 stoppes shipping, og
SEC-tallene hentes ikke.** Utdata: `sonder/shipping_dekning.txt`,
`sonder/shipping_dekning_mnd.csv` og `sonder/shipping_dekning_selskap.csv`.

| Krav (juli 2019 til november 2026, 89 måneder) | Resultat | Krav |
|---|---|---|
| Minst 24 selskaper totalt | 94 % av månedene, median 33 | 80 % |
| Tank minst 5 | 100 %, median 13 | 80 % |
| Tørrbulk minst 5 | 88 %, median 7 | 80 % |
| Container minst 5 | 73 %, median 5 | 80 % |
| Gass minst 5 | 74 %, median 5 | 80 % |

Container mangler i 24 måneder (juli 2019 til august 2023, mest før 2021),
gass i 23 (juli 2019 til oktober 2021). Dette er en ØVRE grense: alle med
amerikansk ticker er regnet som om SEC-tallene er fullstendige.

Tre funn:

1. **Kurser for avnoterte selskaper mangler.** 16 av 74 har ingen brukbare
   kurser i Yahoo, nesten alle avnoterte eller fusjonerte: Diamond S, Navios
   Acquisition, Golden Ocean, Eagle Bulk, Navios Holdings, Grindrod, Scorpio
   Bulkers, Atlas, Navios Containers, Cool Company, GasLog, GasLog Partners,
   Höegh LNG Partners, Teekay LNG, Avance Gas og Ocean Yield. Tickerne GOGL,
   EGLE og GRIN er gjenbrukt av fond. Hullene ligger nettopp i container og
   gass i 2019 til 2021. Universet er altså skjevt mot de som overlevde, og
   det er hovedårsaken til at regelen stryker.
2. **ESEF gir ikke aksjetall** for selskaper som bare er notert i Europa
   (Odfjell, Stolt, Norden, Mærsk, MPCC, Wallenius, Höegh Autoliners,
   Belships, BW LPG før 2024, Exmar og flere). Bare Frontline, CMB.Tech,
   Okeanis og Hafnia fra 2024 har alle fire felt. ESEF starter dessuten
   først med regnskapsåret 2020 eller 2021, så det hjelper ikke 2019 og 2020.
   Hapag-Lloyd finnes ikke i registeret.
3. **Tank og tørrbulk alene holder.** Tank har median 13 kjøpbare selskaper.

Ingen θ er regnet, og ingen avkastning er sett.
