# NOD-regelen, registrert 01.12.2026

Frodes beslutning. Nordic Semiconductor er det eneste norske papiret i
nærheten av dette markedet, og han vil vite om signalet virker der også.
Dette notatet er registreringen. Det skal ikke endres etterpå; endringer
føres som nye avsnitt nederst med dato.

## Regelen

| | |
| --- | --- |
| Instrument | NOD.OL, Nordic Semiconductor ASA, Oslo Børs, NOK |
| Signal | Bevegelsen i `xyz:DRAM` på Hyperliquid, 22:00 til 09:00 norsk tid |
| Grense | 3,0 prosent |
| Retning | Lang ved bevegelse opp, kort ved bevegelse ned |
| Inngang | Åpningsauksjonen 09:00 |
| Utgang | Sluttauksjonen 16:25, samme dag. Ingen posisjon over natten |
| Kostnad | 0,073 prosent tur og retur (Nordnet Gold, 39 kroner hver vei på
  rundt 107 000, ingen veksling siden papiret er i kroner) |
| Startdato | 2026-12-01 |

## Kravet, satt nå og ikke senere

Regelen er **bestått** når 30 nye handler etter 01.12.2026 gir:

- treffrate minst 60 prosent, OG
- netto snitt over null etter kostnad, OG
- ensidig binomialtest mot 50 prosent med p under 0,10.

Under det er den **forkastet**. Ingen mellomting, ingen forlengelse av
antallet, ingen justering av grensen underveis. Telleren står på bordet.

## Tallene den registreres med

Målt på 145 børsdager, 54 signaldager, i `sonde_kjor_nod_registrering.py`:

| | NOD.OL | DRAM.DE til sammenligning |
| --- | --- | --- |
| Handler | 54 | 44 |
| Treffrate | 59,3 % | 70,5 % |
| Netto snitt | +0,70 % | +1,80 % |
| p | 0,110 | 0,005 |
| Korrelasjon natt mot økt | +0,261 | +0,283 |
| Etter at OSEBX er regnet bort | +0,272 | |

Disse tallene teller **ikke** mot kravet. De står her for at man senere skal
kunne se hva vi trodde da vi registrerte.

## Hvorfor dette grunnlaget er svakt, sagt tydelig

1. **Sammenhengen ble funnet ved å lete.** Tolv Oslo-aksjer ble målt
   (`sonde_kjor_dram_oslo.py`). En tilfeldig forskjøvet nattserie gir en
   beste-av-tolv korrelasjon på 0,266 i 95. persentil. NOD ligger på 0,261,
   altså under. **Korrelasjonen er omtrent det slik leting gir av seg selv.**
2. **Den er ikke signifikant engang alene.** p er 0,110, over 0,10, før noen
   straff for at vi lette bredt.
3. **Treffraten er under kravet.** 59,3 mot 60.
4. Det eneste som taler for: effekten blir **sterkere** når OSEBX regnes
   bort (0,261 til 0,272), så det er ikke markedsbeta. OSEBX selv har
   −0,025. Og NOD er faktisk et halvlederselskap, så det finnes en mekanisme
   å peke på, om enn en svak en: det lager radiobrikker, ikke minne.

Registreringen er altså ikke et uttrykk for at vi tror regelen virker. Den
er måten å finne det ut på, og den koster ingenting så lenge ingen handler
gjøres på den.

## Bristen som må føres per handel

Oslo Børs avgjør åpningsauksjonen **09:00:00**, i samme sekund som
nattvinduet lukkes. På Xetra prises ETFen først rundt 09:04, så der rekker
man å se hele vinduet og så handle. På Oslo gjør man ikke det.

Det betyr at regelen slik den er registrert ikke er fullt utførbar, og at
det finnes to måter å handle den på:

- **A:** handle på avlesningen 08:55 og godta at de siste fem minuttene er
  ukjente.
- **B:** kjøpe rett etter åpning og godta glidningen.

**Dette er to forskjellige regler.** Før for hver handel hvilken som ble
brukt, ellers måler de 30 handlene et gjennomsnitt av to ting, og da er
resultatet verdiløst uansett hvilken vei det peker.

Vinduet til 08:55 kunne ikke måles på historikk: Hyperliquids 5-minutters
candles rekker bare elleve dager tilbake, mot 145 for timescandlene. Det er
en permanent begrensning, ikke noe som bedrer seg med tiden.

## Dette er ikke arbitrasje

Frode brukte ordet, og det er verdt å si klart fra. Det finnes ingen
risikofri gevinst her. Arbitrasje krever at man samtidig eier og selger det
samme. Dette er en statistisk skjevhet som kan være ekte eller innbilt, og
som i verste fall taper penger hver gang. Verste enkeltdag i utvalget var
−3,95 prosent.

## Hva som skal føres for hver handel

Dato, retning, nattbevegelsen i prosent, om A eller B ble brukt, kursen du
faktisk fikk mot den offisielle åpningskursen, sluttkursen, og resultatet i
kroner etter kostnad. Uten dette kan regelen aldri vurderes, og da er hele
registreringen bortkastet.
