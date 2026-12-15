# Verdsettelse av aksjeindekser med bordets A, Ad og Ar

Skrevet 15.12.2026 av Claude Code. Frodes bestilling: «Kan vi beregne en rå A
for indekser som OSEBX, SP og Nasdaq basert på P/E og P/B. Og så hente ut
detrendet a og rullende a fra denne?»

Modul: `kontekst_indekser.py`, som skriver `indekser.json` i roten. Den er
IKKE koblet inn i kontekstlista i `shadow_challenger.py` og kommer ikke på
bordet før Frode sier ja. Ingen frosne filer er endret (`test_shadow_oos.py`
0 feil).

## Definisjonen er bordets egen

A, Ad og Ar er de frosne formlene i `priser.py` (`expanding_pct`,
`expanding_pct_detrend`, `rolling_pct`), importert gjennom `kontekst_miners`,
akkurat som masse gjør. De brukes på log(P/E) per måned:

- **A (rå):** andelen av hele historikken opp til denne måneden som lå
  høyere, ganger 100. Høy A betyr billig.
- **Ad (detrendet):** samme persentil, men på avviket fra en lineær trend som
  er tilpasset bare på det som var kjent da.
- **Ar (rullende):** persentilen mot de siste 120 månedene.
- Minst 60 måneder kreves. Ingen deflatering, fordi P/E er et forholdstall
  mellom to nominelle størrelser.

## Dekning: bare S&P 500 har gratis historikk

| Indeks | Mål | Kilde | Frekvens | Periode | Status |
|---|---|---|---|---|---|
| S&P 500 | P/E (siste 12 mnd) | Shiller, ie_data.xls | månedlig | 1871-01 til 2026-09 (1869 mnd) | med |
| S&P 500 | CAPE (P/E10) | samme fil | månedlig | 1881-01 til 2026-12 (1752 mnd) | med, som alternativ til P/B |
| S&P 500 | P/B | multpl.com (kvartalsvis fra 1999) | | | mangler: nektet tilkobling 15.12.2026 |
| Nasdaq-100 / Composite | P/E og P/B | Siblis (betalt), ChartRow (bare i dag) | | | mangler |
| OSEBX | P/E og P/B | Börsdata (krever innlogging) | | | mangler |

- **S&P 500 P/B:** multpl.com er den eneste gratis kilden, og den nektet
  tilkobling (ECONNREFUSED) både fra denne maskinen og fra en annen.
  GuruFocus krever innlogging, og YCharts er betalt og har avsluttet serien.
  Kommer multpl tilbake, kan P/B bygges som månedlig kurs delt på siste
  kjente bokførte verdi per aksje, med 27 års historikk.
- **Nasdaq:** ingen gratis månedshistorikk, verken for Nasdaq-100 eller for
  Composite. Siblis Research viser gratis bare ti årsslutt-tall (Nasdaq-100
  P/E 28,61 ved utgangen av november 2026), og det er for lite for A. Månedlig
  fra 1995 er betalt. ChartRow viser bare dagens tall (P/E 26,4 og P/B 7,3
  via QQQ, 14.12.2026).
- **OSEBX:** ingen gratis historikk. Börsdata har ti år med P/E og P/B, men
  krever konto. Det er Frodes valg, og ingen økt oppretter kontoer. Ødegaards
  «Empirics of the Oslo Stock Exchange» har årlige tall for hele børsen, men
  årlige tall gir under 60 observasjoner, så A kan ikke regnes med bordets
  definisjon. Tallene der er ikke kontrollert.

## Dagens verdier, S&P 500

| Mål | Måned | Verdi | A | Ad | Ar | Median hele historikken |
|---|---|---|---|---|---|---|
| P/E | 2026-09 | 25,95 | 7,1 | 17,8 | 39,2 | 15,08 |
| CAPE | 2026-12 | 38,33 | 2,2 | 5,4 | 11,7 | 16,62 |

S&P 500 er dyr mot hele egen historikk (A 7 og 2), fortsatt dyr når trenden
er trukket ut (Ad 18 og 5), og middels til dyr mot de siste ti årene (Ar 39
og 12). P/E slutter i september fordi inntjeningen kommer med etterslep. CAPE
går til desember, der Shiller bruker kursen 3. desember og en anslått KPI.

## Historikk (desember hvert år)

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

Alle år står i `indekser.json` under `aarlig`, og de siste 180 månedene under
`serie`.

## Det viktigste forbeholdet

**Etterfølgende P/E sier «dyrt» akkurat i bunnene.** I 1932 og 2008 falt
inntjeningen raskere enn kursen, så P/E steg: desember 2008 har P/E 59 og A 0,
altså den dyreste måneden i historikken, midt i krakket. CAPE har ikke den
feilen (2008: Ad 67, Ar 98). For en indeks er derfor CAPE det mest brukbare
målet av de to, og P/E bør ikke leses alene.

Det er ikke testet om høy A for en aksjeindeks gir høyere avkastning senere.
Bunnregelen (A og Ad over 80) er testet på råvarer, og modulen setter ingen
flagg.

## Hvis den skal på bordet

1. Frode avgjør om den skal med.
2. `xlrd` må legges til i `requirements.txt` (Shiller-fila er .xls).
3. Én linje i kontekstlista i `shadow_challenger.py`, etter `kontekst_masse`.
4. `dashbord/bygg.py` og dashbordet må få et sted å vise den. Formatet er
   ikke et segment, fordi én indeks har flere mål.
