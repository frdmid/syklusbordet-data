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
