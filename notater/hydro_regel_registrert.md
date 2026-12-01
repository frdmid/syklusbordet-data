# Hydro-regelen, registrert 01.12.2026

Frodes beslutning etter at aluminium brøt størrelsesregelen i
`sonde_kjor_leadlag_raavare.py`. Dette notatet er registreringen og skal
ikke endres etterpå; endringer føres som nye avsnitt nederst med dato.

Dette er den **fjerde** registrerte regelen, og den **første som ikke
bruker DRAM-perpen** som signal.

## Regelen

| | |
| --- | --- |
| Signal | `ALI=F`, CME aluminium, bevegelsen 17:00 til 09:00 norsk tid |
| Grense | **1,6 prosent** |
| Instrument | NHY.OL, Norsk Hydro, Oslo Børs, NOK |
| Retning | Lang ved bevegelse opp, kort ved bevegelse ned |
| Inngang | Åpningsauksjonen 09:00 |
| Utgang | Sluttauksjonen 16:25, samme dag |
| Kostnad | 0,073 prosent tur og retur (Nordnet Gold, 39 kroner hver vei) |
| Startdato | 2026-12-01 |

## Hvorfor 1,6 og ikke 1,9

Frode ba først om 1,9. Følsomhetskurven er glatt og monoton fra 1,4 til
1,9, så 1,9 er ikke et heldig enkeltpunkt. Men:

| Grense | Handler på 2,3 år | Lange alene | Netto | p |
| --- | --- | --- | --- | --- |
| 1,5 % | 55 | | +0,604 % | 0,029 |
| **1,6 %** | **38** | **20** | **+0,903 %** | **0,0168** |
| 1,9 % | 22 | **10** | +1,576 % | 0,026 |

Ved 1,9 fyrer regelen **ti lange handler på 2,3 år**, altså fire i året.
Kravet om 30 nye handler ville tatt sju år. Ved 1,6 er det 17 signaler i
året begge veier, altså under to år. Frode valgte 1,6 etter at dette ble
lagt fram. Man kjøper ikke en større gevinst per handel med en regel man
aldri får prøvd.

## Kravet, satt nå og ikke senere

Bestått når 30 nye handler etter 01.12.2026 gir treffrate minst 60 prosent,
netto snitt over null etter kostnad, og ensidig binomialtest p under 0,10.
Under det er den forkastet. Telleren står på bordet.

## Tallene den registreres med

Målt på 558 netter, 2,3 år, i `sonde_kjor_hydro_alu.py`:

| | Verdi |
| --- | --- |
| Handler | 38 (20 lange, 18 korte) |
| Riktig retning | 26, altså 68,4 prosent |
| Netto snitt | +0,903 % |
| Netto median | +0,775 % |
| p | 0,0168 |
| Korrelasjon natt mot økt | +0,251 |
| Korrelasjon natt mot gap | +0,456 |
| Verste / beste | −5,25 % / +5,60 % |
| Bare lange | 20 handler, 65,0 % treff, +0,740 % |

Første halvdel: 19 handler, 68,4 prosent, +0,295 %.
Andre halvdel: 19 handler, 68,4 prosent, +1,511 %.
Uten de tre beste handlene: 35 handler, +0,543 %, 60,0 prosent treff.

Disse tallene teller **ikke** mot kravet.

## Kontrollene, som er grunnen til at denne er sterkere enn de andre

| Kontroll | Netto |
| --- | --- |
| **Aluminium mot Hydro** | **+0,903 %** |
| SPY mot Hydro | −0,527 % |
| Aluminium mot DNB | −0,090 % |
| Aluminium mot Telenor | −0,067 % |

Det er ikke global risikostemning, og det er ikke Oslo generelt. Og etter
at aluminiumsbevegelsen i Oslos åpningstid er regnet helt bort, står
b_økt på +0,411 med **t 6,61**, altså høyere enn rått.

Dessuten: **558 netter over 2,3 år**, mot 145 dager i ett regime for de tre
perpreglene. Dette er den eneste registrerte regelen som er målt over mer
enn én markedsfase.

## Kriteriet som ikke ble bestått

Sonden hadde fem kriterier, og **K2 falt**: den krevde minst 25 handler på
hver av tersklene 0,5 / 1,0 / 1,5 / 2,0, og 2,0 forekommer bare 18 ganger
på 558 netter. Regelen er altså registrert selv om den ikke besto
spesifikasjonen sin, etter Frodes uttrykkelige valg. Det skal stå her, for
det er forskjell på en regel som besto og en som ble registrert likevel.

## Det som kan velte den

1. **ALI=F er CME-kontrakten.** LME er den egentlige referansen for
   aluminium og finnes ikke gratis. Signalet er en støyete utgave av det
   ekte. Det trekker trolig i retning av at en LME-basert regel ville vært
   bedre, men det er en antakelse jeg ikke kan måle.
2. **Mesteparten av styrken ligger i andre halvdel** (+1,511 mot +0,295),
   selv om treffraten er identisk i begge.
3. **Bristen fra Oslo gjelder her også:** åpningsauksjonen avgjøres 09:00, i
   samme sekund som signalvinduet lukkes. Før per handel om du handlet på
   avlesningen 08:55 eller rett etter åpning. Det er to ulike regler.

## Hva som skal føres for hver handel

Dato, retning, nattbevegelsen i aluminium, om A eller B ble brukt, kursen du
faktisk fikk mot den offisielle åpningskursen, sluttkursen, og resultatet i
kroner etter kostnad.
