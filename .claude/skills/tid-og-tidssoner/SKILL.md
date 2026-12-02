---
name: tid-og-tidssoner
description: Bruk ALLTID når kode, sonder, rutiner eller tekster i finansprosjekter berører klokkeslett, datoer, tidssoner, sommertid, børsåpning og -stengning, handelsvinduer, timesbarer, dagsbarer eller tidsstempler fra kilder (Yahoo, Hyperliquid, Sina, andre API-er). Også før publisering av Nattsignaler, før en ny sonde kjøres, og når et nytt signal eller en ny kilde legges til. Inneholder sjekklisten og kontrollen tidskontroll.py.
---

# Tid og tidssoner i finansprosjekter

Frodes krav (02.12.2026): «Tid er ofte helt vesentlig i finans, så vi kan ikke
ha feil som skyldes slurv med tid som faktor.» Overganger mellom sommer- og
vintertid skal være 100 prosent riktige.

Bakgrunnen: 02.12.2026 viste det seg at «kursen 09:00» i alle målingene for
Nattsignaler var kursen 10:00, fordi Hyperliquid og Yahoo merker en timesbar
med tidspunktet den STARTER. Grunnlaget for to av fire regler var i hovedsak
den ekstra timen. Under oppryddingen ble det også funnet at grafen regnet
veggklokke der den skulle regne medgått tid.

## Før du skriver kode som berører tid

1. **Hvilket tidspunkt merker kilden en bar med? Mål det, ikke anta det.**
   - Hyperliquid `candleSnapshot`: `t` er start, `T` er slutt. Sluttkursen
     gjelder ved `t + intervallet`.
   - Yahoo `interval=60m`/`1h`: tidsstempelet er starten. Kontrollert mot
     femminuttersbarer.
   - Yahoo `interval=1d`: tidsstempelet er åpningen; datoen skal leses i
     børsens tidssone, ikke UTC. `range=max` gir månedsbarer; bruk `period1`.
   - Sina (kinesiske futures): minuttbarer er merket med SLUTTEN, i kinesisk
     tid. Dagsbaren for dag D begynner med nattøkten 14:00 norsk tid dagen før
     (15:00 om sommeren, fredag for mandag) og slutter 08:00 norsk tid (09:00
     om sommeren).
   - En ny kilde: sammenlign en grov bar med de fine barene inni den før du
     bruker den, og skriv svaret i koden.
2. **Merk alltid en bar med tidspunktet sluttkursen er kjent**, og en bar
   som pågår med «nå». I Nattsignaler gjør `_slutt()` det.
3. **Vinduer defineres i veggklokke i børsens tidssone**, med `zoneinfo`,
   aldri som faste UTC-timer. Lag tidspunktet med
   `datetime.combine(dato, time(t), ZoneInfo(...))`.
4. **Medgått tid regnes bare i UTC.** I Python gir `b - a` mellom to
   tidspunkter med SAMME tidssone veggklokke-forskjellen, og `t + timedelta`
   er veggklokke-aritmetikk. Over en natt med tidsskifte blir begge én time
   feil. Bruk `timer_mellom()` og `legg_til_timer()` i `dram_dashbord.py`,
   eller konverter til UTC først.
5. **Aldri tidspunkter uten tidssone:** ikke `datetime.now()`,
   `date.today()`, `utcnow()` eller `utcfromtimestamp()`. Bruk
   `datetime.now(ZoneInfo("Europe/Oslo"))` og
   `fromtimestamp(ts, timezone.utc)`.
6. **Ikke noe fra fasiten:** signalvinduet må være FERDIG før handelen
   begynner. Sjekk at siste kurs i vinduet er fra før åpningsauksjonen, og
   at ingen del av økten som handles, ligger i signalet.
7. **Bare ferdige økter teller.** Dagens bar fra Yahoo før stengning er ikke
   en ferdig handel.

## Overganger mellom sommer- og vintertid

- Europa: siste søndag i mars (02:00 til 03:00) og siste søndag i oktober
  (03:00 til 02:00).
- USA: andre søndag i mars (08:00 norsk tid) og første søndag i november
  (07:00 norsk tid). I ukene mellom er New York 5 og ikke 6 timer bak Oslo:
  amerikansk stengning er 21:00 norsk tid, og New York åpner 14:30.
- Kina stiller ikke klokka. Shanghai-vinduet er 14:00 til 08:00 norsk tid om
  vinteren og 15:00 til 09:00 om sommeren. Om sommeren er det ferdig i samme
  sekund som Oslo åpner.
- Et vindu som spenner over en overgang er en time kortere eller lengre i
  medgått tid. Det er riktig når børsene følger veggklokka.
- Test alltid fredagen før, søndagen og mandagen etter hver overgang.

## Kontrollen

```bash
python3 tidskontroll.py
```

Den skal kjøres:
- før hver endring i kode som leser kurser, vinduer eller datoer, og etter
- før hver publisering av Nattsignaler
- når en ny kilde eller et nytt signal legges til (utvid da prøvene A og B)
- av skyrutinen «Nattsignaler: tidskontroll» hver mandag

Første linje er `TIDSKONTROLL: OK`, `ADVARSEL` eller `FEIL`. Ved FEIL skal
ingenting publiseres, og ingen sonde kjøres før feilen er forstått.
Kontrollen tester A) hvordan hver kilde merker barene, på ekte data;
B) vinduene på kunstige serier rundt hver overgang fra i fjor til om to år;
C) kalenderen med neste overganger og ukene med ulik sommertid i USA og
Europa; D) kjente feilmønstre i koden.

## Når du skriver en sonde

Skriv i toppen, før kjøring: kildens tidsstempel (start eller slutt), vinduet
i veggklokke og tidssone, når signalet er ferdig i forhold til åpningen, og
hvordan sommertid håndteres. Kjør `tidskontroll.py` først. Gjenbruk
funksjonene i `dram_dashbord.py` i stedet for å skrive tidslogikken på nytt.

## Når du rapporterer

**Bare norsk tid** (Frodes beslutning 02.12.2026: «Jeg bor i Norge og min
klokke viser norsk tid»). Det gjelder alt som vises: bordet, rapporter,
e-poster, loggen og svar. Regn om alle tidspunkter fra andre soner. Flytter
et tidspunkt seg med sommertiden, skriv begge, for eksempel «08:00 norsk tid
om vinteren og 09:00 om sommeren». Andre tidssoner og UTC hører bare hjemme
inne i koden, der de trengs for å regne riktig.
