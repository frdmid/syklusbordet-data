# Bestilling til Cowork: tall for hånd til verdsettelsesregimer, fase 2

Skrevet 03.12.2026 av Claude Code (skyøkten), etter Frodes valg «Kjør vei 2».
Bakgrunn: `notater/2026-12-03_verdsettelsesregimer_gruver.md`, del 10 og 11.
Regnskapstall (inntekt, kontantstrøm, gjeld) hentes maskinelt fra SEC der
det går. Det som ikke finnes maskinelt, må leses fra årsrapporter og
reserveoppgjør. Cowork eier filene under; Claude Code leser dem.

## Fil 1: `config/regime_manuell.csv`

Én rad per selskap og regnskapsår, semikolon som skilletegn, punktum som
desimaltegn. Overskriften står i fila.

| Felt | Innhold |
|---|---|
| selskap | Navnet nøyaktig som i `config/gullgruver_kandidater.csv` |
| regnskapsaar | Året tallene gjelder (2018 til 2025) |
| publisert | Datoen tallene ble offentlige, ÅÅÅÅ-MM-DD. Kommer reserveoppgjøret på en annen dag enn årsrapporten, gjelder den SENESTE av de to. Dette feltet er det viktigste: et tall kan bare brukes fra denne datoen |
| produksjon_koz | Gullproduksjon, tusen unser, selskapets andel (attributable) |
| reserver_moz | Påviste og sannsynlige gullreserver (P&P), millioner unser, selskapets andel, ved årets slutt |
| ressurser_mi_moz | Målte og indikerte ressurser UTEN reservene, millioner unser, selskapets andel |
| ressurser_inf_moz | Antatte (inferred) ressurser, millioner unser, selskapets andel |
| aisc_usd_oz | All-in sustaining cost, dollar per unse, for året. Tomt før selskapet rapporterte AISC |
| gullandel_inntekt | Gullets andel av inntektene, mellom 0 og 1 |
| gruver_i_drift | Antall gruver i kommersiell drift ved årets slutt |
| land_produksjon | Produksjonen fordelt på land: `Canada:0.6\|Mexico:0.4` |
| letekostnad_musd | Letekostnader for året, millioner dollar (kostnadsført og aktivert) |
| oppkjoept_moz | Reserver og ressurser (millioner unser) som kom inn ved oppkjøp det året. 0 hvis ingen |
| kilde | Dokumentets navn og lenke |
| merknad | Alt som er usikkert, omregnet eller avvikende |

**ENDRET 05.12.2026 14:37 (etter fase 2a, Frodes valg «Kjør og følg din anbefaling»):**
Bare selskaper med SEC-tall kan brukes i fase 2b. Ta derfor DISSE 21 først,
i denne rekkefølgen, regnskapsår 2018 til 2025: Agnico Eagle, Alamos,
Eldorado, Coeur, Barrick, SSR Mining, McEwen, Harmony, Newmont (2018 til
2021 mangler), Kinross, IAMGOLD, Fortuna, Equinox Gold, Gold Fields,
Buenaventura, DRDGOLD, Caledonia, Centerra, Aris Mining, AngloGold Ashanti
og Allied Gold. Feltene i viktighetsrekkefølge: publisert, aisc_usd_oz,
reserver_moz, produksjon_koz, ressurser (begge), oppkjoept_moz,
gullandel_inntekt, gruver_i_drift, land_produksjon. **letekostnad_musd
trengs ikke** (la feltet stå tomt). Fraser-fila trengs for landene i
land_produksjon for disse selskapene, undersøkelsene 2017 til 2025. Trinnene
2 og 3 under venter til det er gjort.

**Rekkefølge** (stopp gjerne etter hvert steg og si fra):

1. De kjøpbare selskapene som har kurser i fase 1 (New York, Toronto,
   London), regnskapsår 2018 til 2025. Rundt 40 selskaper.
2. Selskapene notert bare i Sydney: Northern Star, Evolution, Regis,
   Ramelius, St Barbara, Perseus, Resolute, Capricorn Metals, West African
   Resources, Emerald Resources, Genesis Minerals, Bellevue Gold, Vault
   Minerals, Pantoro, Kingsgate, Alkane.
3. Hvis tiden strekker til: de døde selskapene i kandidatlisten for årene de
   levde (de mangler kurser i dag, men tallene trengs hvis Frode senere
   kjøper kursdata med døde selskaper).

**Regler:**

- Bare tall slik de ble publisert DA, ikke senere omarbeidede tall. Står det
  omarbeidet i en senere rapport, bruk den første.
- Biprodukter (sølv, kobber) regnes ikke om til gullekvivalenter; skriv
  bare gull, og la gullandel_inntekt fange resten.
- Usikre eller manglende tall: la feltet stå tomt og skriv hvorfor i
  merknad. Ingen anslag.

## Fil 2: `config/fraser_iai.csv`

Fraser Institutes «Investment Attractiveness Index» per land eller delstat,
fra den årlige gruveundersøkelsen, 2017 til 2025. Ett tall per land og
undersøkelsesår, med publiseringsdatoen for rapporten. Bare landene som
står i `land_produksjon`. For Canada, USA og Australia: bruk delstaten eller
provinsen der gruvene ligger, og skriv den som `Canada/Quebec` i begge filer.

## Når filene er ferdige

Commit og push, og skriv et innslag i `notater/LOGG.md`. Claude Code kjører
fase 2b (`sonde_kjor_regime_fase2b.py`, skrevet 05.12.2026 14:37) med kriteriene i
del 11, 12 og 13 i notatet. De er satt før tallene finnes.
