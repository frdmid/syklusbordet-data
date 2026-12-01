# AQ-regelen, registrert 01.12.2026

Frodes beslutning: av den nordiske elektronikkurven (NOTE, HANZA, AQ) vil
han bare ha med AQ Group videre. Dette notatet er registreringen. Det skal
ikke endres etterpå; endringer føres som nye avsnitt nederst med dato.

## Regelen

| | |
| --- | --- |
| Instrument | AQ.ST, AQ Group AB, Nasdaq Stockholm, SEK |
| Signal | Bevegelsen i `xyz:DRAM` på Hyperliquid, 22:00 til 09:00 norsk tid |
| Grense | 3,0 prosent |
| Retning | Lang ved bevegelse opp, kort ved bevegelse ned |
| Inngang | Åpningsauksjonen 09:00 |
| Utgang | Sluttauksjonen samme dag. Ingen posisjon over natten |
| Kostnad | **0,073 prosent** med SEK på valutakontoen, **0,573 prosent** uten |
| Startdato | 2026-12-01 |

## Kravet, satt nå og ikke senere

Bestått når 30 nye handler etter 01.12.2026 gir treffrate minst 60 prosent,
netto snitt over null etter kostnad, og ensidig binomialtest p under 0,10.
Under det er regelen forkastet. Ingen forlengelse, ingen justering underveis.

## Tallene den registreres med

Målt på 145 børsdager, 54 signaldager:

| | AQ.ST | NOD.OL | DRAM.DE |
| --- | --- | --- | --- |
| Handler | 54 | 54 | 44 |
| Treffrate | **81,5 %** | 59,3 % | 70,5 % |
| Netto snitt | +1,20 % | +0,70 % | +1,80 % |
| p | 0,0000 | 0,110 | 0,0048 |
| Korrelasjon | **+0,367** | +0,261 | +0,283 |

Omsetning 17,3 millioner SEK i median per dag, så en handel på 107 000 er
0,6 prosent av dagen. Dagsspennet er 2,82 prosent i median, altså smalere
enn DRAM.DE sine 4,25.

Disse tallene teller **ikke** mot kravet.

## Innvendingen, og hvorfor den ikke holder her

AQ ble valgt fordi den hadde det høyeste tallet av rundt 23 navn målt på de
samme dagene. Å plukke den beste av en bred leting er nettopp det
nullfordelingene finnes for å avsløre, og innvendingen måtte derfor besvares
før registrering, ikke etterpå.

Nullfordelingen for **hele** letingen, 500 tilfeldige forskyvninger av
nattserien, beste av 23 navn:

| | |
| --- | --- |
| Snitt | 0,183 |
| 95. persentil | 0,266 |
| 99. persentil | 0,311 |
| **AQ observert** | **0,367** |

AQ slår begge terskler. Letingen forklarer altså ikke korrelasjonen. Til
sammenligning ligger NOD på 0,261, under 95-terskelen, og registreres med
den svakheten skrevet inn i sitt eget notat.

## Kontrollen mot dataartefakt

81,5 prosent treff er høyt nok til at første mistanke måtte være feil i
dataene. På 18 av 145 dager er Yahoos åpningskurs nøyaktig lik gårsdagens
lukk, og på slike dager inneholder «økten» også nattgapet, noe som ville
blåst opp sammenhengen kunstig.

Uten de 18 dagene: 49 handler, korrelasjon +0,354, treffrate 79,6 prosent,
netto +1,16 prosent, p fortsatt 0,0000. **Artefakten er utelukket.**

## Mønsteret, som er verdt å merke seg

AQ gapper nesten ikke på nattnyheten: median absoluttgap er 0,42 prosent, og
nattbevegelsen korrelerer bare +0,178 med gapet, men +0,364 med økten.
DRAM.DE er motsatt: gapet er 2,32 prosent i median og korrelerer +0,753 med
natten.

Tolkningen, som er en hypotese og ikke et funn: ETFen blir priset av
market makers som leser natten med en gang, mens et tynt fulgt svensk
industriselskap repriser seg sakte gjennom dagen fordi ingen arbitrerer det
mot amerikansk minnestemning. Det passer med utgangssonden, som viste at
nær halve bevegelsen kommer etter klokka 14.

## Det som fortsatt kan velte alt

1. **Samme 145 dager, samme ene regime.** En historisk minneboom og et
   krakk. Alt som trendet med minne i de månedene ser bra ut nå. Dette er
   den innvendingen ingen in-sample-test kan svare på, og den gjelder like
   hardt for AQ som for alt annet på bordet.
2. **Mekanismen er indirekte.** AQ lager ikke minne, de kjøper det.
3. **SEK må ligge på valutakontoen.** Uten er kostnaden 0,573 prosent, som
   er mer enn halve fordelen.

## Bristen som må føres per handel

Stockholms åpningsauksjon avgjøres 09:00, i samme sekund som nattvinduet
lukkes. Enten handler du på avlesningen 08:55 med de siste fem minuttene
ukjent, eller rett etter åpning med glidning. **Det er to forskjellige
regler.** Før hvilken som ble brukt, ellers måler de 30 handlene et
gjennomsnitt av to ting.

## Hva som skal føres for hver handel

Dato, retning, nattbevegelsen i prosent, om A eller B ble brukt, kursen du
faktisk fikk mot den offisielle åpningskursen, sluttkursen, og resultatet i
kroner etter kostnad.
