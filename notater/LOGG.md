# LOGG

Felles logg for Cowork-økten og Claude Code-økten. Nyeste innslag øverst,
ett innslag per vesentlig endring. Hvert innslag har: dato og klokkeslett
(norsk tid), hvilken økt, hva som ble gjort, hvilke filer, og hva den andre
økten må vite. Detaljer kan ligge i egne notater i `notater/`, men hvert
notat skal ha en linje her. Automatiske commits fra GitHub Actions
("oppdatert ...", "sonderesultat ...") føres ikke.
Ved månedsskifte flyttes forrige måned ut til `notater/logg/<år>-<mnd>.md`,
ord for ord, og blokken «Status nå» oppdateres. Eldre innslag ligger der.

---

## Status nå

Oppdateres i SAMME commit som endringen, med samme regel som innslagene
under. Er den eldre enn det nyeste innslaget, er den ikke til å stole på.
Sist oppdatert 01.01.2027 11:18.

- **EDGESIDENS LISTE LIGGER I `edge_liste.json` (26.12.2026).** Tekst og
  rekkefølge for hånd, tall og trendstatus fra Yahoo i ukekjeden. Se innslagene.
- **EDGESIDEN HAR HÅNDFYLTE DELER.** Porteføljen, og platinagruver og raffinerier,
  «Vurdert, men passer ikke nå». Oppdateres ikke av `bygg_edge.py`.
- **CHALLENGER FOR INDEKSENES D OG NY GRAF I DASHBORDET, 15.12.2026.**
  (Frodes bestillinger: «Lag en Challenger for D med 24 måneders holdetid»
  og «Lag en egen graf for indeksenes D i dashbordet. Historikk fra 1990».)
  - **`challenger_indekser_d_v1`** er registrert og **starter onsdag
    23.12.2026.** Regelen: bottom_zone ved D ≥ 60 for S&P 500, Nasdaq-100 og
    Oslo, og for S&P i tillegg at Shillers Excess CAPE Yield ikke ligger i
    den dyreste tredjedelen. Utfallet måles på 24 måneder.
  - **Datamodulen:** `kontekst_indekser_d.py` kjører FØR Challengerne og
    skriver `serier/indekser_d.json` og `indekser_d.json`.
  - **Bygg:** `dashbord/bygg.py` har det nye markedsdokumentet `indekser_d`.
  - **Dashbordet versjon 92** viser grafen, med tallene fra i dag innbakt.
  - **xlrd er lagt i `requirements.txt`.**
  - **Pushet 16.12.2026 08:44 (aaa9a32), etter ukens kjøring.** Det ble altså
    ingen prøvekjøring 16.12. Første kjøring i Actions er 23.12, samme dag som
    Challengeren starter, og også første gang xlrd installeres der. Feiler
    Shiller-fila, får bare indeks_spx tom bunnsone; feiler hele modulen, får
    alle tre det. Til da viser grafen tallene fra 15.12 (innbakt).
- **A, Ad OG Ar FOR AKSJEINDEKSER, 15.12.2026** (Frodes bestillinger om rå A
  for OSEBX, S&P og Nasdaq på P/E og P/B, «Søk bredere» og «Test S&P med
  cape som sonde»). `kontekst_indekser.py` skriver `indekser.json` i roten med
  bordets egne formler (via `kontekst_miners`) på log(P/E), månedlig. **IKKE
  koblet inn på bordet; det er Frodes valg.** I dag: S&P 500 P/E 25,95
  (A 7,1, Ad 17,8, Ar 39,2) og CAPE 38,33 (A 2,2, Ad 5,4, Ar 11,7) fra
  Shiller; Nasdaq-100 P/E 23,89 (A 54,8, Ad 39,2, Ar 66,7) fra 1999 og MSCI
  Norway P/E 10,86 (A 64,4, Ad 76,3, Ar 75,8) fra 2010, begge fra
  WorldPERatio og bare fra fondenes start. **Mangler gratis:** all P/B, og
  OSEBX selv (Börsdata krever konto). **CAPE-SONDEN (`sonde_kjor_cape_spx.py`)
  ANBEFALER INGEN NIVÅ:** for få episoder etter 1956 (1 til 3) til at kravene
  kan prøves, og signalet har nesten ikke slått til siden 1990. **SONDEN FOR
  NASDAQ OG OSLO (`sonde_kjor_indekser_ndx_oslo.py`) ANBEFALER HELLER INGEN
  NIVÅER:** 3 episoder for Nasdaq og 1 til 2 for Norge, og månedene signalet
  sto på, ligger under grunnraten. **D-SONDEN (`sonde_kjor_indekser_d.py`,
  bordets kapitulasjon D på S&P fra 1927, Nasdaq fra 1985 og Oslo fra 1980,
  med CAPE mot renta som tilleggskrav for S&P) ANBEFALER HELLER INGEN
  NIVÅER:** D kommer for tidlig for kravet på 12 måneder, men ligger over
  grunnraten på 24 til 36 måneder nesten overalt. En 24-månedersregel må
  eventuelt prøves som Challenger eller ny sonde, ikke velges nå. Notat:
  `notater/2026-12-15_indekser_verdsettelse.md`.
- **NATTSIGNALERS DOKUMENT ER UNDER DATABASEGRENSEN FRA 15.12.2026.**
  Dokumentet `data/dram` var 461 kB (307 kB kompakt) mot grensen på 256 KiB per
  dokument. Dagradene lå både i hver blokk og i `dager` på toppnivået, og
  siden bruker bare toppnivået. Nå lagres de én gang, avrundet til fire
  desimaler: 218 kB, 131 kB kompakt. Alle seks blokkene og tallene er uendret.
- **CME-ALUMINIUM MANGLER OGSÅ PÅ HVERDAGER I DESEMBER.** Funnet 15.12.2026:
  ALI=F hadde siste timesbar før 09:00 kl. 03:00 i dag, og `_naermeste` godtar
  bare tre timer. Siden 08.12 har signalet tall på bare 2 av 6 dager (08.12 og
  10.12). Hydro-fanen sier da «Ingen ordre ... Kjør samleren på nytt», mens
  signalkortet viser et tall fra `natt_saa_langt`. Ikke rettet: toleransen er en
  del av hvordan regelen ble målt, så en endring er en regelendring.
  **Sonden 15.12.2026 15:06 (`sonde_kjor_alu_hverdag.py`) BESTOD IKKE K2:**
  siste kurs i vinduet uansett alder gjenvinner 48 hverdager (sluttkursen
  median 6 timer gammel), men regelen går fra 16 handler, 56,2 %, +0,20 % til
  17 handler, 52,9 %, +0,17 %, mot kravet 55 % og +0,20 %. Samleren er IKKE
  endret. **Frodes valg 15.12.2026: «Rett bare teksten».** Hydro-fanen sier
  nå på slike hverdager at ALI=F ikke ble handlet nær 09:00, viser tallet fra
  signalkortet, og at samleren IKKE skal kjøres på nytt. Regelen er uendret.
- **TGS MOT BRENT-NATTEN ER SJETTE REGEL PÅ NATTSIGNALER, 15.12.2026**
  (Frodes bestilling: «Legg inn TGS mot Brent i varselet og legg inn egen fane
  for TGS ... Bruk samme mal og forutsetninger som for de andre»). Nytt signal
  `brent` (xyz:BRENTOIL på Hyperliquid, 17:00 til 09:00, **grense 0,5 %**) og
  ny blokk `tgs` (TGS.OL, fanen «TGS», Nordnet-kurtasje som de andre norske).
  Telleverket starter 16.12. i_utvalget er hele perphistorikken 22.05 til
  14.12.2026: 53 lange handler, 60,4 % treff, +0,44 % netto, p 0,084. Grensen
  er valgt på de samme dagene og ikke prøvd utenfor. Fire rutinetekster og
  `tidlig_varsel.py` kjenner signalet. **Siden er ikke publisert på nytt**:
  den tegner faner og signalkort fra dataene, så TGS-fanen kommer når 08:45
  skriver 16.12, sist i rekken. Virker først når endringen er på main.
- **23/5-SONDEN, 15.12.2026: INGEN SAMLET ENDRING, ÉN KANDIDAT Å FØLGE.**
  Frode senket bevisst kravet til observasjoner for å finne kortlivede signaler
  etter at amerikanske børser gikk til 23/5 (natt til 07.12). Seks Oslo-dager
  ble målt mot placebouker før 06.12 (`sonde_kjor_23x5.py`, notat
  `notater/2026-12-15_23x5_sonde.md`). Vindu A (17:00 til 09:00) har 16 treff
  mot 95-persentilen 14, og vindu B (03:00 til 09:00) 12 mot 15. Nesten alt
  bæres av fredag 11.12, og Oslo har ikke tidligere fortsatt etter store
  netter. Eneste kandidat som består alt: **TGS mot Brent-perpen 17:00 til
  09:00**, r +0,96 også uten 11.12, mot +0,04 før. Men det er tre netter med
  stigende olje. NOD mot DRAM går feil vei etter 23/5 (r -0,66 i nattøkten).
  **Yahoo har ikke nattøkten**; bare Hyperliquid-perpene dekker den.

- **MASSE ER BYGGET SOM KONTEKSTMODUL, 09.12.2026** (Frodes bestilling «Bygg
  masse som kontekstmodul»), etter mønsteret til gullgruvene og uten å røre
  de frosne filene. `kontekst_masse.py` skriver `masse.json` i roten, kalt
  fra kontekstlista i `shadow_challenger.py` etter `kontekst_miners`, og
  `dashbord/bygg.py` tar den med under samme krav som gullgruvene
  (`krav_kontekst`). Observasjon uten flagg, gruppe «Skog», porten C ukjent.
  Lokalt: A 81,2, Ad 83,1, Ar 66,7, D 67,7, og bygg-steget ga 27 segmenter
  uten avviste. Kommer på bordet ved neste ukentlige kjøring (16.12).
  `test_shadow_oos.py` 0 feil, ingen frosne filer avviker. En Challenger for
  masse er IKKE registrert; den må lage sine egne rader fra `masse.json`.
- **STARTRUTINEN 06:45 HAR REPOTILGANG FRA 09.12.2026, og testen viser at den
  kan starte arbeidsflyten.** Frode spurte hvorfor ukens kjøring ikke hadde
  gått. Årsaken var den samme som 02.12: GitHubs cron fyrte ikke, og
  «Syklusbordet: start ukentlig innhenting» (`trig_01Jtvt5AzAD3KXpz9KJSUMKb`)
  fikk 403 på alt. Rutinens konfigurasjon hadde `sources: []`, altså INGEN
  repo koblet til. Det er nå rettet (Frodes «Ja, koble til»): repoet
  `frdmid/syklusbordet-data` er lagt til som kilde, og prompt, tidspunkt,
  varsling, miljø og verktøy er kontrollert uendret. **Ingen token.** En
  engangstest med repoet koblet til (`trig_01Wq4DFFdKr4tgxyF4qWom4A`) leste
  `index.json` og kjøringslista, og fikk **422 «No ref found»** på en dispatch
  mot en gren som ikke finnes, altså at økten har `actions=write`. Første
  ekte prøve er onsdag 16.12.2026 06:45. Vakthunden 08:45 står som før.
- **SIGNALNIVÅ FOR MASSE (`sonde_kjor_masse_signal.py`, 08.12.2026 14:00): sonden
  anbefaler INGEN nivå etter kriteriene, men av en grunn i mitt oppsett.**
  K1 krevde minst fire episoder i hver halvdel av prisens historikk, og
  første halvdel (1931 til 1978) har bare to (1932 og 1938) på ALLE nivåene.
  Kravet kunne aldri innfris. Beskrivende peker dataene på bordets EGEN regel,
  ikke på et nytt nivå: A og Ad begge minst 80, holdt i 24 måneder. Andre
  halvdel, sju episoder: prisen +12,7 prosent etter 12 måneder (71 prosent
  positive) og +22,0 etter 24 (86 prosent), mot grunnrate -0,5 og -3,7.
  Papirene, fire ekte episoder (2009, 2016, 2019, 2023): +25 og +46 prosent i
  median, mot +3,8 og +7,3. Prisen faller videre i opptil tre måneder etter
  signalet, fordi produsentprisen kommer etter markedet; papirene snur først.
  Nivå 70 kommer for tidlig, 85 og 90 har for få episoder. Masse står ikke
  på bordet nå, se neste punkt.
- **MASSE ER TATT UT IGJEN, 08.12.2026 14:06: den brøt Championens frys.** Masse ble
  bygget i `priser.py`, `instrumenter.py` og `kapitulasjon_d.py` (commit
  48c4808, pushet), og alle tre er blant Championens 16 frosne kodefiler
  (`config/champion_v1_1.json`). `test_shadow_oos.py` fanget det
  («frosne kodefiler avviker fra config») før noen Champion-kjøring brukte
  koden. De tre filene er satt tilbake byte for byte til 3a39eba, og alle
  testene består. **Før en fil endres: sjekk listen over frosne filer.** Et
  nytt segment etter frysingen bygges som gullgruvene: en egen
  `kontekst_*.py` som skriver fila i ROTEN og ikke i `segments/`, kalt fra
  `shadow_challenger.py` (som ikke er fryst), og tatt med i `dashbord/bygg.py`.
  Målingene fra i dag (sondene for nye segmenter og for signalnivået) står,
  og Challenger-utkastet ligger utenfor repoet til masse er bygget riktig.
- **NYE SEGMENTER VURDERT 08.12.2026, INGENTING BYGGET.** Forslaget om
  skurlast, masse, raffineringsmargin og stål ble målt mot bordets
  opptakskrav (`sonde_kjor_nye_segmenter.py`): alle fire falt på K1, ingen
  papirer over 0,30 mot produsentprisene. Diagnosen etterpå
  (`sonde_kjor_nye_segmenter_diagnose.py`, ikke kriterier) viste at feilen
  for masse og skurlast ligger i SERIEN og ikke i papirene:
  **BLS-PRODUSENTPRISENE KOMMER ETTER MARKEDET**, skurlast med en måned, masse
  og stål med rundt tre. Mot markedspriser i samme måned: Stora Enso, UPM og
  Suzano har r 0,40 til 0,41 og rm 0,37 til 0,40 mot SHFE-cellulose (96
  måneder), sagbrukene har r 0,50 og rm 0,45 mot CME-skurlast (bare 51
  måneder), SSAB akkurat 0,34 og 0,30 mot HRC. Raffinering har ingen slik
  unnskyldning: marginen er en markedspris, Valero når bare rm 0,275, og
  selv om marginen var høyere tolv måneder etter 10 av 11 bunnsoner (91 mot
  51 prosent), steg raffineriene i bare 7 av 11 (grunnrate 59). **Masse er den
  beste kandidaten**, men krever en blandet løsning bordet ikke har brukt før:
  A fra den lange produsentprisen, papirene prøvd mot SHFE. Det er Frodes
  valg. **Pink Sheet har ikke nordamerikansk skurlast**, bare tropisk fra
  Kamerun og Malaysia (r 0,05 mot bartre). Merk: oljeservice bruker også en
  BLS-produsentpris, og papirtesten der kan ha samme svakhet.
- **`OSEBX.OL` HOS YAHOO HAR INGEN EKTE ÅPNINGSKURS.** Median |gap| er 0,004
  prosent: åpningen er forrige lukk, så indeksens «økt» (lukk delt på åpning)
  inneholder hele nattgapet. OSEBX får da b 0,323 med t 15,9 mot forrige
  SPY-økt der enkeltaksjene har rundt null. **Bruk den aldri til noe som
  involverer åpningskursen**, verken som markedsmål eller kontroll; bruk et
  likevektet snitt av øktene til ekte aksjer. Lukkekurser er i orden. Målt
  07.12.2026, og den feilen ga først et «funn» på t -10 som ikke fins.
- **ROTASJONSHYPOTESEN ER AVGJORT, OG DATAENE PEKER MOTSATT VEI.** Tredje og
  siste form, `sonde_kjor_defensiv_stram.py` 07.12.2026: åtte defensive uten
  laks (Orkla, Europris, Kid, Gjensidige, Protector, Storebrand, Telenor,
  Bouvet). Etter at kurvens beta mot OSEBX (0,50) er regnet bort, er resten
  mot Nasdaq **+0,178 med t +3,46**, altså signifikant POSITIV. Samme med syv
  papirer uten Kid: +0,146 med t +3,12. Og over natten, på 762 dager der
  forrige SPY-økt falt mer enn ett standardavvik: defensiv minus syklisk
  -0,079 prosent med 46,6 prosent treff. **Norske «defensive» er ikke et
  tilfluktssted mot OSEBX når Nasdaq faller; ut over betaen faller de MER.**
  Den nærliggende forklaringen er at OSEBX domineres av olje, som drives av
  oljeprisen og ikke av global aksjerisiko, mens forbruk, forsikring og
  telekom prises mot internasjonal stemning og renter.
  **ORKLA ER UNNTAKET, og det er hele forklaringen på morgenens tall:** betaen
  mot OSEBX på 20-dagersblokker er Orkla 0,14, Telenor 0,37, Gjensidige 0,46,
  Bouvet 0,52, Europris 0,68, Kid 0,73, Protector 0,87, Storebrand 1,09.
  «Defensive på Oslo» er altså ikke en lavbetagruppe; Orkla er et særtilfelle.
  Per K6 prøves ingen fjerde kurv. Den omvendte sammenhengen er in-sample her
  og ville krevd sin egen forhåndsvalgte test på ferske data.
- **EN KURV AV DEFENSIVE OSLO-AKSJER GIR INGEN ROTASJON** (Frodes hypotese,
  `sonde_kjor_defensiv_kurv.py`, 07.12.2026). Tolv papirer, likevektet, 135
  blokker på 20 dager fra 2015: kurven minus OSEBX mot Nasdaq i samme blokk
  gir b -0,031 med t -0,53, og etter at kurvens beta mot OSEBX (0,61) er
  regnet bort er resten +0,101 med t +1,95, altså om noe POSITIV. En lengre
  utgave uten Kid og Europris (167 blokker fra 2013) gir -0,143 med t -2,81
  før betajustering og -0,006 med t -0,13 etter. **Orklas -0,400 i morges var
  betaen 0,14 og ingenting annet; en kurv har beta 0,61 og da forsvinner
  effekten.** Over natten: på 762 dager der forrige SPY-økt falt mer enn ett
  standardavvik, ga defensiv minus syklisk -0,053 prosent med 49,3 prosent
  treff. **ÅPNINGEN ER OGSÅ FOR DYR:** 10 000 euro fordelt på ti papirer
  koster 0,678 prosent tur og retur hos Nordnet Gold, fordi minstebeløpet på
  39 kroner betales ti ganger. Det trengs 93 000 euro i kurven før kostnaden
  kommer under 0,073 prosent. **Merk svakheten i kurven min:** fire av tolv
  er laks, som ikke er defensivt. En strammere kurv er en NY forhåndsvalgt
  test, ikke en ny kjøring av denne.
- **TYNNE OSLO-PAPIRER HOS YAHOO: TO FELLER, funnet 07.12.2026.**
  1) `VEI.OL` har «økter» på +400,0 prosent fordi ÅPNINGEN ikke er
  splittjustert mens lukk er det (lukk er eksakt 5 ganger åpning, også på
  dager børsen var stengt). Ett slikt papir ødela et helt kryssnitt: snittet
  ble +10,3 prosent med median -0,073. 2) Flere tynne papirer har ÅPNING LIK
  LUKK på mange dager, fordi de nesten ikke handles, og en slik dag teller
  som tap etter kostnad. AFG.OL fikk 32,7 prosent treffrate av den grunnen.
  **En sonde som bruker åpningskurser på tynne papirer må først filtrere på
  om papiret faktisk handles, og sjekke lukk delt på åpning for splittspor.**
- **BORREGAARD ER STENGT.** To sonder 07.12.2026. Den første
  (`sonde_kjor_borregaard_usa.py`) bestod ikke, og terskelkriteriet der var
  dårlig utformet: det valgte den laveste terskelen på snittet alene og landet
  på 0,5 sd med 49,6 prosent treff og negativ median. Den andre
  (`sonde_kjor_borregaard_prove.py`) rettet terskelregelen på TRENINGEN alene
  (krav om positiv median og treff over 55), valgte 1,0 sd = 0,65 prosent i
  SPY, og brukte det ene usette tallet: **holdeperioden 2020 til 2026 gir 332
  lange handler, 47,0 prosent treff og -0,088 prosent netto**, mot 58,7
  prosent og +0,307 i treningen 2012 til 2019. Uten 2020: 49,1 prosent og
  -0,020. K1 til K4 faller alle. **Driften er borte i den nyere perioden**, og
  per K6 prøves ingen annen terskel, indeks eller variant på Borregaard.
  Gap-varianten («SPY opp men åpningen fulgte ikke etter») ser sterk ut på
  TRENINGEN (75,6 prosent treff, p 0,0007), men den er en finpussing av en
  sammenheng som nettopp døde ut av utvalget, og den har en innvending som
  ikke kan besvares med gratis data: når åpningen «ikke fulgte etter» i et
  tynt papir, kan det bety at ingenting ble handlet på den kursen.
- **DEN BREDE LETINGEN 07.12.2026 GA INGEN NY REGEL.** 150 celler målt for
  Orkla, Elkem og Norske Skog. Det eneste treffet, Daqo (kinesisk polysilisium
  notert i USA) mot Elkems økt, bestod IKKE registreringssonden
  `sonde_kjor_daqo_elkem.py`: p 0,34 på hele historikken, holdeperioden etter
  08.2022 gir 11 handler med 45,5 prosent treff, og grensen som måtte velges
  (9,10 prosent i Daqo) gir bare 6,2 handler i året. **MÅL ALLTID DEN LANGE
  HALVDELEN FOR SEG I EN SCREENING.** Regresjonen ga t 3,73, men den bruker
  begge retninger, og toveis-tallet +0,234 prosent var i stor grad båret av
  SHORT-siden, som Frode ikke handler. Orkla og Norske Skog har ingen
  nattkandidat i det som finnes gratis. Se
  `notater/2026-12-07_leadlag_bredt.md`.

- **SHANGHAI MANGLET PÅ BORDET 03.12.2026 08:45** fordi PR-en ikke var
  flettet inn: morgenrutinen kjører koden i main, som ikke har Shanghai.
  Skyøkten skrev dagens tall med den nye koden kl. 08:49 (database versjon
  21). **Til PR-en er flettet inn, skriver hver rutine bordet tilbake uten
  Shanghai.** Samtidig funnet: Sina legger ut dagens dagsbar sent; samleren
  bruker nå sanntidskursen når økten er stengt og dagsbaren mangler.
- **CME-SIGNALET FINNES IKKE PÅ MANDAGER.** Vinduet er 17:00 til 09:00, og
  på en mandag ligger 17:00 på søndagen, da ALI=F har vært stengt siden
  fredag 23:00 norsk tid. Startkursen hentes med `_naermeste(..., timer=3)`,
  som nekter å strekke seg 42 timer tilbake, og det er riktig av den. Målt
  07.12.2026 på alle 10 091 timesbarene Yahoo har: **0 av 122 mandager** har
  hatt startkurs, mot 102 til 108 av 124 på de andre dagene. Funnperioden med
  31 handler har derfor heller ingen mandager, så tallene er konsistente;
  regelen handler fire dager i uken. Shanghai har ikke problemet, fordi
  `sina_vindu()` bruker fredag for mandag med vilje. **DET UTVIDEDE
  MANDAGSVINDUET ER MÅLT OG BESTOD IKKE** (`sonde_kjor_alu_mandag.py`,
  07.12.2026): fredag 23:00 til mandag 09:00 gir startkurs på 101 av 145
  mandager, men bare 2 av dem passerer terskelen 3,0 som ble satt før
  kjøringen, så K1 til K5 faller på for få handler. Bevegelsen er der (K6
  består: t = 3,16 etter at dagtidsbevegelsen er regnet bort, altså et ekte
  varsel og ikke samtidighet), men de store helgehoppene finnes nesten ikke:
  12 mandager over 1,5 prosent i to og et halvt år, p = 0,19. **Mandagsvinduet
  utvides ikke.** Teksten på Hydro-fanen er rettet: signalet `alu` har nå
  feltet `ingen_dag`, og på mandager sier bordet at CME har vært stengt siden
  fredag 23:00 og at samleren ikke skal kjøres på nytt. **Fra 15.12.2026 vet
  også rutinetekstene 07:30, 08:45 og 08:55 det**, så mandagen meldes ikke
  lenger som en feil hos Yahoo.
- **SHANGHAI STÅR FØRST** på bordet, i varselet 07:30 og i rutinetekstene
  fra 02.12.2026 17:22 (Frodes beslutning: «Det er det mest interessante»). I samleren
  sorteres `SIGNALER` og `REGLER` etter `REKKEFOLGE_SIGNAL` og
  `REKKEFOLGE_REGEL`; siden sorterer også selv (`ordne()`), så rekkefølgen
  gjelder uansett hvilken utgave av samleren som skrev tallene.
- **BARE NORSK TID i prosjektet og på bordet fra 02.12.2026 14:09** (Frodes
  beslutning: «Jeg bor i Norge og min klokke viser norsk tid»). Alt som vises
  (bordet, varsler, rapporter, rutinetekster, loggen og svar) skal ha norsk
  tid. Flytter et tidspunkt seg med sommertiden, skrives begge: Shanghai er
  «14:00 til 08:00 norsk tid om vinteren og 15:00 til 09:00 om sommeren».
  Beijing-tid, New York-tid og UTC hører bare hjemme inne i koden.
- **TIDSKONTROLL FRA 02.12.2026 13:47** (Frodes krav: «vi kan ikke ha feil som
  skyldes slurv med tid som faktor»). `python3 tidskontroll.py` prøver hvordan
  hver kilde merker barene (på ekte data), vinduene på 42 dager rundt hver
  overgang mellom sommer- og vintertid, kalenderen og kjente feilmønstre i
  koden. Skal kjøres før endringer i tidslogikk, før publisering og før nye
  sonder; første linje er OK, ADVARSEL eller FEIL. Skillen
  `.claude/skills/tid-og-tidssoner/SKILL.md` har sjekklisten. Skyrutinen
  «Nattsignaler: tidskontroll mandag» (`trig_015f1iGdPpixvFyNAycRrzWP`,
  mandag 09:47) kjører den fra main. **Regel: medgått tid regnes bare i UTC**
  (`timer_mellom()`, `legg_til_timer()`); i Python er `b - a` og
  `t + timedelta` veggklokke når tidspunktene har samme tidssone.
- **HYDRO-SHANGHAI ER REGISTRERT SOM FEMTE REGEL 02.12.2026 13:39** (Frodes
  beslutning). Nytt signal `shfe` i `SIGNALER`: SHFE-aluminium (AL0 hos
  Sina), dagsbarens åpning til lukk, 21:00 til 15:00 Beijing, grense 1,0 %.
  Ny regel `hydro_shfe` i `REGLER`, startdato 02.12.2026, krav 30 nye handler,
  egen fane «Hydro-Shanghai». Den gamle Hydro-fanen heter «NHY.OL» med
  «CME-aluminium» under. `i_utvalget` er funnperioden 2018 til 2026 (474
  handler, 63,3 %, +0,56 %); simuleringen og renters rente dekker samme
  periode. Kilde: `sina_natt()`, `sina_sanntid()` og `sina_kvarter()` i
  `dram_dashbord.py`. Dagens tall tas fra sanntidskursen bare mens dagøkten i
  Shanghai går (09:00 til 15:00 Beijing); under nattøkten tilhører kursen
  NESTE handelsdag. Varselet 07:30 tar med Shanghai. **Rutinetekstene må
  byttes for hånd** av Frode, fra
  `notater/rutinetekster_nattsignaler_2026-12-02.md`, helst før grenen
  flettes inn. **De gamle tallene i
  utvalget er fjernet fra bordet** (Frode: «de var feil uansett»); de står i
  loggen og i `sonder/nattvindu_tid.json`.
- **SAMLEREN BRUKER RIKTIG TIDSSTEMPEL fra 02.12.2026 13:27** (Frodes bestilling).
  `candles()`, `yahoo_timer_lang()` og `yahoo_timer()` i `dram_dashbord.py`
  merker nå hver timesbar med tidspunktet den SLUTTER, og baren som pågår med
  «nå» (`_slutt()`). Alt som bygger på dem følger med: telleverket,
  simuleringen, renters rente, grafen, ordren og varselet 07:30.
  `natt_saa_langt()` tar startkursen med `_naermeste()`, som `natt_per_dato()`.
  `i_utvalget` i `REGLER` er byttet til de rettede tallene, med
  `foer_rettelse` ved siden av, og siden sier hvorfor. Simuleringen (lange,
  10 000 euro) går for DRAM.DE fra +2 769 til −499 euro, NOD fra +298 til
  −640, AQ til +1 003 og Hydro til +337. **Rutinene kjører koden fra main**,
  så rettelsen virker først når grenen er flettet inn. Reglene, grensene og
  startdatoene er ikke endret.
- **SHANGHAI-ALUMINIUM MOT HYDRO: NIVÅ 1,00 PROSENT, BESTÅR ALT**
  (02.12.2026 13:27, `sonde_kjor_shfe_alu_hydro.py`). Nivået ble valgt på 2018 til 2026
  (høyest t, 474 handler, 63,3 % treff, +0,56 % netto) og prøvd uendret på
  2014 til 2017, som aldri var sett: 200 handler, 60,5 % treff, +0,31 %
  netto, t 2,62; bare lange 101 handler og +0,45 %. Vinterdagene, der
  signalet er ferdig 08:00, er like gode som sommerdagene. DNB og Telenor gir
  ingenting. **IKKE REGISTRERT**, venter på Frode.
- **TIDSSTEMPELFEIL I NATTVINDUET, FUNNET 02.12.2026** (skyøkten,
  `sonde_kjor_nattvindu_tid.py`). Hyperliquid og Yahoo merker timesbaren med
  tidspunktet den ÅPNER. `natt_per_dato()` i `dram_dashbord.py` og sondene
  som fant reglene tok derfor sluttkursen 10:00, ikke 09:00, og 23:00 i
  stedet for 22:00 (18:00 i stedet for 17:00 for aluminium). Den siste
  timen ligger inne i økten handelen gjør. Med riktig vindu, på samme dager:
  **DRAM.DE** korrelasjon 0,284 til 0,158, netto +1,80 til +0,75 %, lange
  handler +1,53 til −0,39 %. **NOD.OL** 0,256 til 0,156, treff 58,5 til
  52,0 %. **AQ.ST holder**: 0,365 til 0,303, treff 81,1 til 74,0 %, t 3,05.
  **NHY.OL** 0,248 til 0,179, netto +0,68 til +0,35 %. Etter sondens egne
  kriterier var grunnlaget for DRAM.DE og NOD i hovedsak den ekstra timen.
  Avlesningene 07:30, 08:45 og 08:55 er IKKE rammet (der er siste bar
  uferdig), men **telleverket er det**: det bruker `natt_per_dato()` på de
  nye handlene. Ingenting er endret i reglene, samleren eller bordet; det er
  Frodes valg.
- **BREDT NATTSØK FOR OSLO BØRS 02.12.2026** (`sonde_kjor_nattsok_oslo.py`
  og `sonde_kjor_nattsok_kina_kontroll.py`). 91 Oslo-papirer over 5 mill.
  kroner om dagen mot 54 Yahoo-futures, 76 Hyperliquid-perper og 63
  kinesiske futures, med USA (ES=F) regnet bort. Alle tre familiene har mer
  enn tilfeldigheten gir, men det meste er kjente ting: amerikansk teknologi
  (Nasdaq ut over S&P mot Pexip og Autostore) og Brent sett gjennom
  kinesiske oljekontrakter. **Ett funn er både nytt og overlever: aluminium
  i Shanghai (SHFE AL) mot Hydro**, t 8,17 over 2018 til 2026, og t 2,60 de
  siste to årene ETTER at CME-aluminium (t 0,31), kobber og ES er regnet
  bort. Shanghai bærer altså det CME-kontrakten bordet bruker i dag ikke
  har. Ingenting registrert.
- **Dashbord:** versjon 91, https://claude.ai/artifact/5fSPzKWdZhhV1vWB6DNZbF
- **Nattsignaler:** eget dashbord for korte handler, **versjon 20** fra
  02.12.2026 17:22, https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd . Kilden er
  `dashbord/dram.html`, tallene fylles av `dram_dashbord.py` til samlingen
  `data`, dokumentet `dram`. Lenket fra Syklusbordet. Siden henter ingenting
  selv; alderen på tallene vises stort og blir rød etter et døgn.
  Instrumentet er **den europeiske UCITS-ETFen DRAM.DE** (Defiance Memory,
  ISIN IE000CEUZ052, Xetra), ikke den amerikanske: en norsk privatkunde kan
  i praksis ikke kjøpe amerikanske ETFer, og signalet treffer den europeiske
  økten (+0,285) og ikke den amerikanske (+0,022). Nederst står en
  **simulering** med Frodes forutsetninger, og øverst en **Hent-knapp** som
  leser databasen om igjen. Knappen henter IKKE fra markedet; det kan en
  publisert artifact ikke. Rett under signalboksen står
  en graf over siste fem dager, perp og ETF indeksert til 100, med
  nattvinduene skyggelagt og signalene merket (grønn trekant opp for kjøp,
  rød ned, ring for en natt under grensen). Øverst står en **skriftlig
  ordre** (Frodes bestilling): grønt «Kjøp DRAM på åpning» eller rødt «Ikke
  kjøp DRAM på åpning», med begrunnelsen og **trendregimet** under.
  **Advarselsboksen er fjernet 30.11.2026 etter Frodes beslutning.**
  Forbeholdene står fortsatt i feltet «hva som kan gå galt» i hver boks, og
  simuleringen har sin egen om den beste handelen. Legg den ikke tilbake uten
  at Frode ber om det.
- **BARE FERDIGE ØKTER TELLER (Frode fant feilen 30.11.2026).** Yahoo gir
  dagens bar før børsen stenger, med «lukk» lik kursen i hentingsøyeblikket.
  Både sonden og simuleringen regnet den som en avsluttet handel. Nå ryker
  dagens dato ut av sonden uansett børs, og samleren skiller ferdige økter
  fra dagens: `etf.paagaar` og `simulering.aapen` står for seg på siden,
  utenfor alle tallene. Det tok sonden fra 44 til 43 handler og
  simuleringen fra 17 til 16.
- **INSTRUMENTET ER MÅLT 01.12.2026 og står uendret: DRAM.DE**
  (`sonde_kjor_dram_instrument.py`). Frode foreslo DRUP.DE (Amundi Global
  Memory Chips). Premisset hans stemmer: DRUP har høyere omsetning
  (964 000 mot 891 000 euro per dag i median) og smalere dagsspenn (3,48 mot
  4,25 prosent). Men signalet er dårligere der: korrelasjon 0,260 mot 0,283,
  treff 63,6 mot 70,5 prosent, netto +1,38 mot +1,80 prosent per handel.
  Man sparer rundt 0,1 til 0,2 prosentpoeng i spread og gir fra seg 0,42 i
  signal. Tre av fire kriterier falt. **Bytter vi senere, er det en NY regel
  med egen startdato**, men merk at 0 av 30 handler er gjort, så et bytte nå
  ville ikke kastet oppsamlet bevisbyrde.
- **BORDET HETER NÅ «NATTSIGNALER»** (Frodes beslutning 01.12.2026), ikke
  DRAM-bordet, siden det følger to signaler og fire regler og bare det ene
  handler om minne. Det har fått en logo: mørk avrundet firkant med en fet
  sikksakk og en prikk i aksentfargen. Filnavnene står som de er
  (`dram.html`, `dram_dashbord.py`, dokumentet `dram`), for å endre dem
  ville brutt rutinene, databasen og lenken fra Syklusbordet uten å gi noe.
  **Lenken fra Syklusbordet heter «Nattsignaler, korte handler»** i
  `dashbord/index.html`, endret 02.12.2026 (dashbord versjon 91).
- **HVER FANE HAR NÅ BARE TRE ELEMENTER** (Frodes beslutning 01.12.2026):
  ordre med trendregime, kurs, renters rente, nattsignalkortet, grafen og
  simuleringen. «Premie og funding» og «Grunnlaget for regelen» er fjernet,
  fordi begge sto dublert: premie og funding står på signalkortet på
  startsiden, og grunnlagstallene står i telleren nederst. Legg dem ikke
  tilbake. Fjerningen avdekket at premie-kortet viste PERPENS tall på
  Hydro-fanen, som ikke hører hjemme der.
- **ELKEM MOT KINESISK SILISIUM ER TESTET 02.12.2026 OG FORKASTET**
  (`sonde_kjor_elkem_silisium.py`). Silisium (GFEX) og ferrosilisium (ZCE)
  handles 02:00 til 08:00 norsk vintertid, altså perfekt plassert. Handelen
  så pen ut (56 % treff, +0,19 % netto per handel), men to av fem kriterier
  falt: t-verdien nådde ikke 2,3, og **signalet mistet styrken da kinesiske
  aksjer (CSI 300) ble tatt med**. Det er kinesisk risikostemning, ikke
  silisium. Korrelasjonen er +0,07, mot +0,25 for aluminium og Hydro.
  Borregaard og Norske Skog besto som kontroller (ingen effekt). Ingenting
  registrert. Data fra Sina virker gratis og uten nøkkel.
- **TIDLIG VARSEL PÅ E-POST 07:30 HVERDAGER fra 02.12.2026** (Frodes
  bestilling). Skyrutinen «Nattsignaler: tidlig varsel 07:30»
  (`trig_01FSmsCrSvK69FcirUxas8FV`) kjører `tidlig_varsel.py`, som bare
  leser: hvor langt perpen og aluminium har kommet i vinduene sine, hvor
  mye som mangler til grensen, og en overskrift som sier om noe er nær.
  «Nær» er to tredeler av veien til grensen (2,0 % for perpen, 1,07 % for
  aluminium). Den skriver ikke til databasen. Rutinene er nå fire:
  07:30 varsel, 08:45 ferske tall, 08:55 vakthund, 17:45 dagen lukkes.
  **De tre eldre ble oppdatert 02.12.2026** til to signaler og fire regler
  og heter nå «Nattsignaler: ...». Endrer du signaler eller regler i
  samleren, må tekstene i rutinene endres samtidig: de sjekker antall
  blokker og signaler ved navn.
- **3,0-GRENSEN ER TESTET OG STÅR 01.12.2026**
  (`sonde_kjor_perp_terskel.py`). Frode spurte om 2,9 eller 3,1 var bedre.
  Svaret er at **2,8, 2,9 og 3,0 er samme regel**: ingen natt i utvalget
  faller mellom dem, så alle tre gir 44 handler på DRAM.DE og 54 på NOD og
  AQ, med identiske tall. Kurven er flat over hele området 2,0 til 4,0, og
  **de tre papirene er uenige om hvor toppen ligger** (DRAM 3,2, NOD 3,6,
  AQ 2,8). Uenigheten er beviset: forskjellene er støy. Det styrker den
  registrerte regelen, for den henger ikke på terskelen. **Grensen ble ikke
  endret**, og beslutningsregelen om det sto i sonden før kjøring. Merk
  fellen som ble unngått: NOD har p 0,110 på 3,0 men 0,092 på 2,5, altså
  under 0,10. Å flytte grensen dit ville vært å kjøpe signifikans på de
  samme 145 dagene som fant sammenhengen.
- **BORDET HAR TO SIGNALER OG FIRE REGLER fra 01.12.2026.** Startsiden er en
  egen **signalfane** som bare viser signalene med farge og om de er utløst:
  DRAM-perpen (22:00 til 09:00, grense 3,0) og aluminium (17:00 til 09:00,
  grense 1,6). Hvert signal sier hvilke papirer det styrer. Flere signaler
  kan legges til i `SIGNALER` i `dram_dashbord.py`; det som kreves er en
  døgnåpen kilde, et vindu der børsen er stengt, og en grense satt på
  forhånd. Fanene er Signaler, DRAM.DE, NOD.OL, AQ.ST og NHY.OL.
- **NHY.OL ER REGISTRERT SOM FJERDE REGEL 01.12.2026**
  (`notater/hydro_regel_registrert.md`), og den første som IKKE bruker
  perpen. Aluminium 17:00 til 09:00, grense **1,6 prosent**, kjøp i
  åpningen 09:00 og salg i sluttauksjonen 16:25. In-sample 38 handler,
  68,4 prosent treff, +0,903 % netto, p 0,0168, målt over **558 netter og
  2,3 år**, altså mer enn én markedsfase. Alle kontrollene er negative:
  SPY mot Hydro −0,527, aluminium mot DNB −0,090, mot Telenor −0,067.
  **MEN den besto ikke sin egen spesifikasjon:** K2 krevde 25 handler på
  hver terskel, og 2,0 prosent forekommer bare 18 ganger. Registrert likevel
  etter Frodes uttrykkelige valg, og det står i notatet.
- **RÅVAREFUTURES MOT OSLO: prediksjonen holdt 01.12.2026**
  (`sonde_kjor_leadlag_raavare.py`). Brent om natten mot åtte norske
  oljepapirer med SAMME eksponering, fra Equinor (74 mill. euro/dag) til BW
  Energy (0,3). Andelen av responsen som kommer i økten faller med
  omsetningen: helning −0,113 per tierpotens, p under 0,001. **Equinor 0,049
  og Aker BP 0,086**, altså at gapet tar 95 prosent. Frodes to første
  eksempler er nettopp de som ikke virker, og det var forutsagt.
  DNO (0,281), BW Energy (0,360) og OKEA (0,200) viser derimot drift med
  t-verdier over 2. **Aker Solutions er kontrollen som skjerper det:** tynn
  (2,4 mill.) men et serviceselskap uten direkte råvarepris, og den viser
  ingenting. Det er ikke tynnhet alene, det er tynnhet PLUSS direkte
  eksponering.
- **NORSK HYDRO BRYTER STØRRELSESREGELEN, og det er det mest interessante**
  (01.12.2026). Likvid (25 mill./dag), men b_økt +0,409 med t 6,13 og andel
  0,40 mot aluminium over natten. Lekkasjehypotesen er avkreftet: natt og
  dagtid i aluminium korrelerer −0,010, og responsen overlever at dagtiden
  regnes bort (+0,272). Forklaringen som passer er at det er hvor godt fulgt
  SAMMENHENGEN er som teller, ikke bare papiret. Brent mot Equinor er den
  mest overvåkede koblingen på Oslo Børs; aluminium mot Hydro er det ikke.
- **EUROPEISK GASS KAN IKKE BRUKES som ledende:** TTF har fem nattetimer i
  hele materialet, altså ingen handel mens Oslo er stengt. Henry Hub mot
  Yara gir ingenting (b 0,007, t 0,39), som ventet av en dårlig
  stedfortreder.
- **LEAD-LAG I NORDEN ER BEKREFTET 01.12.2026, og det er det sterkeste
  funnet i hele undersøkelsen** (`sonde_kjor_leadlag_norden.py`). 59 papirer,
  fem år, 1 253 dager, fire størrelsesordener i omsetning. Jo tynnere papir,
  jo større del av responsen på gårsdagens amerikanske økt kommer i DAGENS
  ØKT i stedet for i åpningsgapet: helning **−0,216 per tierpotens
  omsetning, p 0,0002**. Tynneste tredjedel har positiv drift gjennom dagen
  (b 0,076), tykkeste REVERSERER gapet (b −0,058). Holder i begge halvdeler
  av femårsperioden og med både SPY og SMH som ledende, og overlever at de
  fem mest ekstreme navnene tas ut. **Dette er det første funnet som er
  testet i mer enn ett regime.** MEN størrelsen er liten: en amerikansk
  bevegelse på 1 prosent gir 7,6 basispunkter drift i et tynt papir, altså
  under kostnad. Det blir først interessant på store bevegelser, og det er
  nettopp derfor minnesignalet med 3 prosents grense virket.
- **BORDET HAR TRE FANER fra 01.12.2026**, en per registrert regel:
  DRAM.DE, NOD.OL og AQ.ST. Samme elementer i hver (ordre, kurs, graf, tre
  bokser, simulering), og gevinst og tap regnes med **samme forutsetninger**:
  10 000 euro per handel, bare lange, kjøp i åpningen og salg i lukk, med
  Nordnet Gold-kurtasje. Den er 15 euro for DRAM.DE (0,075 % hver vei
  utenfor Norden) og 7,3 euro for NOD og AQ (minstekurtasjen på 39 kroner).
  Øverst i hver fane står **renters rente**: 10 000 euro med alt reinvestert.
  Samleren er bygget om til `instrumenter`, en lik blokk per papir, og
  `etf`/`simulering` finnes ikke lenger på toppnivå. Alle tre rutinene er
  oppdatert til den nye formen.
- **AQ.ST ER REGISTRERT SOM TREDJE REGEL 01.12.2026**
  (`notater/aq_regel_registrert.md`). Frodes valg fra elektronikkurven.
  In-sample 54 handler, **81,5 prosent treff**, netto +1,20 %, p 0,0000,
  korrelasjon +0,367. Den slår nullfordelingen for HELE letingen på 23 navn
  både ved 95 (0,266) og 99 prosent (0,311), og overlever at de 18 dagene
  med mistenkelig åpningskurs tas ut (79,6 % treff). Det er det eneste
  funnet i hele undersøkelsen som kan si det. Kostnaden forutsetter **SEK på
  valutakontoen**; uten blir den 0,573 % og spiser mer enn hele fordelen.
- **FØRSTE KANDIDAT SOM BESTÅR ALT: nordisk elektronikkproduksjon**
  (`sonde_kjor_dram_norden.py`, 01.12.2026). Kurv av NOTE.ST, HANZA.ST og
  AQ.ST: rå korrelasjon **+0,314**, +0,293 etter at store nordiske
  teknologiselskaper er regnet bort, 54 handler, **74,1 prosent treff**,
  netto +0,67 prosent. Den slår alle fem kriterier, inkludert det strengeste
  (høyere korrelasjon enn DRAM.DE sine 0,283). Halvlederkurven (NOD, MYCR,
  SIVE, NAPA) ga +0,272 og 64,8 prosent. **IKKE REGISTRERT ENNÅ**, venter på
  Frode. Forbeholdet er det samme som alltid: samme 145 dager, samme ene
  regime, og kontrollkurven med store teknologiselskaper traff 68,5 prosent,
  så en god del av dette er nordisk teknologi generelt.
- **NOD.OL ER REGISTRERT SOM EGEN REGEL 01.12.2026** (Frodes beslutning,
  `notater/nod_regel_registrert.md`). Startdato 01.12, krav 30 nye handler,
  treffrate minst 60 prosent, netto over null, p under 0,10. In-sample: 54
  handler, 59,3 prosent, +0,70 prosent, p 0,110. Kostnad 0,073 prosent
  (Nordnet Gold i Norden, 39 kroner hver vei, ingen veksling).
  **Grunnlaget er svakere enn for DRAM.DE og det står i notatet:** 0,261 er
  omtrent det leting i tolv navn gir av seg selv, og p er over 0,10 alene.
  **BRIST som må føres per handel:** Oslos åpningsauksjon prises 09:00:00, i
  samme sekund som signalet er ferdig, så man må enten handle på
  avlesningen 08:55 eller rett etter åpning. Det er to ulike regler.
- **BORDET HAR NÅ EN TELLER for de 30 nye handlene**, begge regler, som
  teller automatisk fra startdatoen. Før var «0 av 30» en påstand ingen
  kontrollerte. Telleverket ligger i `teller()` i `dram_dashbord.py`.
- **NORSKE AKSJER ER MÅLT OG FORKASTET 01.12.2026**
  (`sonde_kjor_dram_oslo.py`). Tolv Oslo-papirer pluss OSEBX. Bare Nordic
  Semiconductor viser noe: rå 0,261 og **0,272 etter at OSEBX er regnet
  bort**, altså en ekte selskapseffekt og ikke markedsbeta. Men med tolv
  papirer testet gir en TILFELDIG forskjøvet nattserie en beste korrelasjon
  på 0,266 i 95. persentil, og NOD ligger under det. Treffraten er 59,3 mot
  kravet 60. **Nordic Semiconductor er akkurat det tilfeldigheten
  produserer.** OSEBX selv har −0,025, så det finnes ingen generell «Oslo
  følger USA over natten» i dette vinduet, og det er logisk: amerikansk
  børs er allerede stengt kl. 22:00. OTC er ikke testet, og det er en
  begrunnet utelatelse: NOTC har ingen åpningsauksjon og ingen ordrebok, så
  regelen har bokstavelig talt ingen inngang der.
  **Elliptic Labs og Ensurge er målt 01.12.2026** på Frodes forespørsel
  (`sonde_kjor_dram_oslo_smaa.py`): ELABS −0,027 og ENSU −0,081, altså
  ingenting. Begge er dessuten for tynne: en handel på 10 000 euro er
  18 prosent av ELABS sin dagsomsetning og 26 prosent av ENSU sin. Verste
  dag var −12,8 og −10,9 prosent. NOD omsetter 129 millioner og er det
  eneste av de tre som kan handles i den størrelsen.
- **KOSTNADEN ER NÅ FRODES FAKTISKE, 15 EURO PER HANDEL** (01.12.2026).
  Nordnet Gold: 0,075 prosent utenfor Norden, minimum 69 NOK, altså 7,50
  euro hver vei på 10 000. Valutakonto på Investeringskonto Zero sparer
  vekslingen på 0,25 prosent hver vei, og den er **kun tilgjengelig for
  Private Banking og Active Trader**. Simuleringen gikk fra 60 til 15 euro,
  og summen fra 2 004 til 2 769 euro. Bordet viser nå også varianten med en
  antatt spread på 0,25 prosent (40 euro per handel i alt): 2 343 euro.
  Spreaden er ikke målt, og den er den største gjenværende usikkerheten.
- **FORSINKET INNGANG ER MÅLT 01.12.2026** (`sonde_kjor_dram_inngang.py`).
  Kommer man ikke inn i åpningsauksjonen, beholder man likevel mye: fem
  minutter sen gir 84 prosent av fordelen igjen på lange handler, et kvarter
  77 til 81, en time 77. Korte faller raskere, 59 prosent etter en time, så
  K3 falt. Dette er en helt annen historie enn limitordren, som beholdt 3
  prosent. **Er du sen, så kjøp likevel. Ikke sett limit på åpningskursen.**
  Nordnet dokumenterer ikke om de sender ordrer inn i Xetras åpningsauksjon;
  de oppgir bare 09:00 til 17:30. Det må testes med en liten ordre.
- **LIMITORDRE PÅ ÅPNINGSKURSEN ER MÅLT OG FORKASTET 01.12.2026**
  (`sonde_kjor_dram_limit.py`). Den fylles ofte nok (76 til 89 prosent,
  avhengig av hvor raskt ordren legges), men **hver eneste dag den IKKE
  fylles, var lønnsom**: 4 av 4 lange og 6 av 6 korte. Markedsordre gir
  +1,49 prosent per signaldag, limit etter en time gir +0,05. Dagene som
  aldri handler tilbake til åpningen er nettopp dagene signalet traff.
  **Glidningen i åpningen er ikke en kostnad å unngå, den er inngangsbilletten.**
- **YAHOO REVIDERER DAGSBARENE, og bordet kan gå bakover** (funnet
  01.12.2026, RETTET samme dag). Kveldsrutinen 30.11 kl. 17:46 så mandagens bar som ferdig og
  skrev `etf.dato` 30.11 med 17 handler i simuleringen. Morgenrutinen 01.12
  kl. 08:46 fikk en serie UTEN mandagen og skrev `etf.dato` 27.11 med 16
  handler. Kl. 15 var mandagen tilbake hos Yahoo. Samleren har ingen hukommelse:
  hver kjøring bygger serien på nytt, så en dag som forsvinner hos kilden
  forsvinner fra bordet. **Ikke rettet.** Forslaget er en liten lokal
  historikkfil der en dag som én gang er sett som ferdig, aldri faller ut.
  **Rettet 01.12.2026:** samleren tar imot forrige utgave av dokumentet som
  hukommelse (`husk()`), og de tre rutinene gir den databasedokumentet før
  de kjører. Ferske tall vinner alltid for en dag som finnes begge steder,
  så revisjoner slipper gjennom; bare dager som er BORTE holdes på. Serien
  ligger i feltet `dager` i dokumentet. Samleren prøver også på nytt tre
  ganger ved 429 og 5xx, etter at Yahoo avviste kveldsrutinens første
  forsøk 30.11.
- **UTGANGEN ER MÅLT 30.11.2026 og står uendret** (`sonde_kjor_dram_utgang.py`).
  Alle tidlige utganger er dårligere enn salg på lukk: 10:00 gir +0,76 % mot
  +1,69 %, og kurven stiger jevnt gjennom økten. Nær halve resultatet kommer
  etter klokka 14. Gevinstmål på +0,5 % gir 98 prosent treff og +0,22 % i
  snitt, altså den dyreste gode følelsen man kan kjøpe. Ingen av rundt tjue
  utganger besto kriteriene.
- **RENTERS RENTE i utvalget, regnet 30.11.2026** på Frodes forutsetning om
  10 000 euro og full reinvestering: bare lange handler gir 11 889 euro
  (+18,9 %) over 16 handler, verste fall underveis 4,8 %. Tar man også de
  korte, 43 handler, blir det 18 192 euro (+81,9 %), verste fall 9,1 %.
  MEN: uten den beste dagen alene (23.11, +14,3 %) blir de lange 10 448 euro,
  altså +4,5 %. Tallene er fra de samme dagene regelen ble funnet i, og
  korte handler krever marginkonto og lån.
- **DRAM-bordet har TRE rutiner** i skyen, alle hverdager, alle kjører
  `dram_dashbord.py` fra det offentlige repoet og skriver til `data/dram`
  med versjonslås. Ingen av dem commiter eller publiserer.
  - `trig_01MyQsq5HuWfv8tEAAAng8Dp` kl. **08:45**, før åpning. Nattvinduet
    lukkes 09:00, så tallet er nesten, men ikke helt, endelig, og
    `etf.paagaar` er tom fordi Xetra ikke har åpnet.
  - `trig_01Sj6Zjghn5RYbr3usiX3hD4` kl. **08:55**, vakthund (Frodes
    bestilling 30.11.2026). Den leser databasen og ser om `laget` er fra i
    dag og klokka 08:00 eller senere. Er den ikke det, **henter den selv** og
    skriver, og sier i rapporten at morgenrutinen sviktet. Feiler også dens
    egen henting, skriver den ingenting og sier at bordet står på gamle tall.
    Den er den eneste av de tre som **sender e-post**, hver gang.
  - `trig_01FL7jBNedu3k5QeNd1DN9mD` kl. **17:45**, etter Xetra-lukk 17:30
    (Frodes bestilling 30.11.2026). Den lukker dagen: dagens handel går fra
    å stå som åpen til å bli en ferdig handel i simuleringen. Den sjekker at
    `etf.paagaar` er tom og sier fra hvis Yahoo ikke har lagt ut sluttkursen.
  Kveldsrutinen fyrer første gang **30.11.2026 17:45**, altså før
  morgenrutinens første gang 01.12 08:45. Ingen av dem er prøvefyrt, så de
  første planlagte kjøringene er også testene.
  **Rutinene er alt som holder databasen fersk.** Hent-knappen leser bare
  databasen, og siden kan ikke hente fra markedet. Fra v7 sier siden tydelig
  fra når ingen rutine har skrevet i dag: rødt felt med «Ingen tall er hentet
  i dag», ordren slås av og erstattes med hvilken åpning den gjaldt, og det
  store tallet mister fargen. **Ingen av de tre rutinene står i auto-modus.**
  Syklusbordets vakthund gjør det, via en `set_permission_mode`-hendelse,
  men den hendelsen får Claude Code ikke sette: klassifikatoren avviser den.
  Blir en kjøring stående på en tillatelse, må modusen settes på rutinesiden.
- **PASS PÅ:** kilden til dashbordet er `dashbord/index.html` i repoet, IKKE
  artifacten. Kjør `git pull` før du endrer eller publiserer, og
  `py -X utf8 dashbord/kontroller.py` før hver publisering. Publiserer du
  fra den gamle artifacten, overskrives arbeidet i mappen. Regelen ble
  snudd 12.11.2026 og gjelder fortsatt.
- **AVKLART 18.11.2026: en publisert artifact får IKKE hente fra noe
  eksternt nettsted.** Både raw.githubusercontent og jsDelivr ga «TypeError:
  Failed to fetch» i den publiserte siden (v84). Det er sandkassens CSP, og
  den kan ikke endres herfra. Utelukket underveis: friskhetsregelen
  (databasen 11.11 07:50 mot repoet 18.11 09:44), filen (26 segmenter, ingen
  alu_tilbud) og CORS/headere (samme henting virker fra et annet opphav
  lokalt). Forsøket er ryddet ut i v85; koden ligger i commit ff22032.
  Legg aldri henting tilbake uten å måle i den PUBLISERTE siden først, og
  aldri med headere.
- **ONSDAGSRUTINEN ER ENESTE VEI INN, og den er en KOPI fra 18.11.2026.**
  Den henter `dashbord/data.json` og skriver de 26 segmentene og de ni
  markedsdokumentene til databasen, hvis fila er fra samme dag (Frodes
  beslutning 18.11). Den henter ikke lenger de tjuefem enkeltfilene.
  Prompten ligger i `notater/onsdagsrutine_prompt_2026-11-18.txt` og er lik
  teksten i triggeren `trig_01HoJvyjwZRq5J4QNcXoFkr3`. Den gamle, lange
  prompten står i `notater/onsdagsrutine_prompt_2026-11-11.txt` som reserve.
  `dashbord/bygg.py` og `dashbord/data.json` står som før, men dashbordet
  kan ikke lese dem.
- **Databasen står på uke 48** fra 25.11 kl. 08:45: ukens tall er kopiert
  fra `dashbord/data.json` inn i databasen med Artifact-databasen, 26
  segmenter og ni markedsdokumenter, `alu_tilbud` urørt. Ingen segmenter i
  bunnsone; Henry Hub og jernmalm under oppsikt.
- **Alt som skal vises på bordet må skrives til databasen,** ikke bare til
  fila i repoet. `portefolje.uten_2020` lå bare i fila fra 16.11 og har
  derfor aldri vært synlig før kopien 18.11.
- **Linjen over tabellen Datahelse** sier hvilken kilde som ble brukt, med
  databasens dato, og hvilken lastelogikk som kjører («laster 2026-11-18d»).
  Den avslører en gammel side i cache. `kontroller.py` krever at den står.
- **Shadow-OOS:** Champion v1.1 og sju Challengere. Ingen nye bunnsoner;
  jernmalm og Henry Hub i oppsikt, gull i watch hos BEGGE. Ny 25.11.2026:
  `challenger_laks_adar_v1`, bunnflagg for laks fra Ad > 80 og Ar > 85
  (Frodes beslutning), virksom fra onsdag 02.12.2026. Championen har ingen
  flagg for laks. Grunnlaget er in-sample og kan ikke etableres på
  historikken: 17 signalmåneder i fire klynger, tre med kjent utfall, beste
  mulige p 0,125. Primært utfall er 12 måneder og ikke 24, fordi Frode mener
  laksesyklusen er kortere. Signalet sto AV ved registreringen, og laks har
  fortsatt ingen flagg på bordet; Challengeren logges bare i Shadow-OOS. Den
  vises i lakspanelet fra v87: grønn trekant opp for kjøp, rød ned for salg
  (v88), med teksten som sier at den ikke er testet. Fra v89 gjelder IKKE
  Championens pause på tolv måneder for laks på bordet: et nytt kjøp krever
  bare at det har vært et salg siden forrige kjøp (Frodes beslutning
  25.11.2026). Det gir seks episoder i stedet for fire. Shadow-OOS logger
  fortsatt bare fire, fordi pausen er en hard sperre i frossen kode; se
  `notater/laks_utgang_forhandsregistrert.md`. Det er
  FORMEN som skiller Challengeren fra Championen: prikker er Championens
  bunnsone og oppsikt, trekanter er Challengerens.
- **Ukeflyt:** `ukentlig.yml` har én cron fra 25.11.2026, `48 0-11 * * 3`,
  altså tolv forsøk onsdag 01:48 til 12:48 norsk vintertid (en time senere
  om sommeren). Vakthunden `trig_01NsfjGaHztBo9zs7JxZs6fJ` ser kl. 08:45 om
  index.json er fra i dag og sender e-post hvis ikke. Onsdagsrutinen 10:15
  og 13:15. Vakta stopper de overflødige kjøringene etter 10 til 14 sekunder,
  så tolv forsøk koster rundt to minutter maskintid i uka.
- **CRON-FORSØKENE VIRKER IKKE, MÅLT 02.12.2026.** Hele historikken er hentet
  fra Actions-API: i sju uker på rad, 21.10 til 02.12, har Frode startet
  kjøringen for hånd, og **ingen av cron-forsøkene har fyrt innenfor vinduet
  sitt en eneste gang**. Vinduet er 00:48 til 11:48 UTC; den tidligste
  planlagte kjøringen i hele historikken kom 14:31 UTC, og 21.10, 18.11 og
  02.12 fyrte ikke i det hele tatt. Det er null av rundt 84 forsøk. Mønsteret
  (tolv forsøk borte, så én eller to kjøringer tre til sju timer for sent)
  ser ut som at GitHub holder én kø per arbeidsflyt og forkaster resten som
  dubletter. Er det riktig, hjelper det ikke å legge til flere forsøk.
- **TO SKYRUTINER GJØR ONSDAGEN FRA 09.12.2026** (Frodes beslutning
  02.12.2026). 06:45 starter innhentingen, og 07:08 flytter tallene inn i
  dashbordets database, altså et kvarter etter, som Frode ba om. Kjøringen
  tar 9,3 til 11,5 minutter målt over de tre siste ekte kjøringene, så
  marginen holder. Frodes egne rutiner 10:15 og 13:15 står som før og hopper
  av seg selv når uken alt er skrevet, så de er nå reserve, ikke hovedvei.
- **«Syklusbordet: oppdater dashbordet»**,
  `trig_01RmXrYePNnmjhYJMDxama2E`, onsdag 07:08 norsk tid (07:00 ba om,
  planleggeren la på åtte minutter). Den henter
  `notater/onsdagsrutine_prompt_2026-11-18.txt` fra repoet og følger den ord
  for ord, så prompten finnes bare ett sted og kan ikke gli fra seg selv.
  Fire avvik står i rutinens egen tekst: den venter ikke når data.json er
  gammel, den endrer ikke rutinefilen, den hopper over ukeloggen, og den
  publiserer ikke siden på nytt.
- **ARBEIDSDELINGEN PÅ ONSDAG, fra 02.12.2026:** 06:45 starter kjøringen,
  07:08 skriver tallene til databasen, 10:15 fører UKELOGGEN og er reserve,
  13:15 er andre reserve. Punkt 3 i onsdagsrutinen er endret samme dag
  (Cowork-økten) slik at 10:15 fører ukeloggen OGSÅ når tallene alt er
  skrevet, og med et vern mot dobbel oppføring: finnes det alt en oppføring
  med samme dato som «laget», skriver den ingenting. Uten den endringen
  hadde uken falt ut av ukeloggen hver gang 07:08 virket.
  **Merk at 10:15 og 13:15 er ÉN rutine** (`trig_01HoJvyjwZRq5J4QNcXoFkr3`,
  cron `15 10,13 * * 3`), så den ene tiden kan ikke slettes uten den andre.
  **En rutinestartet økt har `ArtifactData`**, men som utsatt verktøy: den må
  hentes med `ToolSearch` «select:ArtifactData» først. Målt 02.12.2026.
- **SKYRUTINEN STARTER INNHENTINGEN fra 09.12.2026** (Frodes beslutning
  02.12.2026, alternativ 2 av fire). «Syklusbordet: start ukentlig
  innhenting», `trig_01Jtvt5AzAD3KXpz9KJSUMKb`, onsdag 06:45 norsk tid. Den
  leser `index.json` på main, og starter `ukentlig.yml` med
  `gh api -X POST .../dispatches -f ref=main` bare hvis tallene ikke alt er
  fra i dag og ingen kjøring står i kø. **RETTET 09.12.2026, se øverst: rutinen manglet
  repo i konfigurasjonen, og har det nå.** Det som sto her: **ADVARSEL: DEN
  VIRKER IKKE SLIK DEN STÅR.** En rutinestartet økt får HTTP 403 på ALT mot GitHub, også på å lese
  repoet: «GitHub access to this repository is not enabled for this session.
  Use add_repo to request access.» Målt i to prøvekjøringer 02.12.2026 kl.
  12:39 og 12:45. Det jeg målte tidligere på dagen (422 på ugyldig gren, ikke
  403) gjaldt DENNE Code-økten, ikke en rutinestartet økt, og det var en
  upresishet i loggen: repotilgang arves ikke fra økten som opprettet
  rutinen. Uten en retting gjør rutinen ingenting onsdag 09.12, og da må
  tallene startes for hånd som de sju foregående ukene.
  **Selvreparasjon er målt og utelukket:** `add_repo` finnes ikke i en
  rutinestartet økt. `ToolSearch` svarte «No matching deferred tools found»,
  selv om 403-meldingen peker på verktøyet. **AVGJORT 02.12.2026: SAKEN ER
  LUKKET, DET BLIR IKKE NOE TOKEN.** Frodes beslutning, da det ble lagt fram
  som tre veier. Rutinen står enabled og feiler synlig med push-varsel, så
  den er en påminnelse om å trykke selv, ved siden av vakthunden 08:45 på
  e-post. Frode starter kjøringen for hånd, og 07:08-rutinen fyller
  dashbordet etterpå. **Ikke be om et token igjen, og ikke bygg om rutinen,
  uten at Frode tar det opp selv.** Merk at bare DISPATCH krever
  tilgang: index.json kan leses over `raw.githubusercontent`, og
  kjøringslisten over api.github.com uten pålogging, siden repoet er
  offentlig.
  **MERK FELLEN:** `vakt_ukentlig.py` stopper bare kjøringer av typen
  `schedule`. En `workflow_dispatch` slipper alltid gjennom, så dublettvernet
  ligger i rutinens egen prompt, ikke i vakta. Endrer du den prompten, må
  kontrollen bli med. Cron-forsøkene i `ukentlig.yml` står urørt som reserve.
- **RUTINETEKSTENE BOR I REPOET fra 02.12.2026, I DRIFT kl. 13:01.** Frode
  limte inn de fire korte promptene selv, og de er verifisert kl. 14:03: hver
  rutine peker på SIN egen fil, klokkeslett, modell, varsling og
  kjøringshistorikk er uendret, og alle fire adressene leverer en fil som er
  tegn for tegn lik repoet og nevner Shanghai og grensen 1,0 prosent. De fire
  Nattsignal-rutinene henter altså sin egen instruks fra
  `notater/rutiner/nattsignaler_<klokkeslett>.txt` på main og følger den ord
  for ord. **Ikke verifisert ved en ekte kjøring:** `fire_trigger` har samme
  sperre som `update_trigger`, så bare Frode kan prøvekjøre dem. Første
  virkelige prøve er 17:45 i dag. **Filene er den levende kilden; endre dem der, ikke i rutinen.**
  Grunnen: ingen agent kan endre de fire rutinene (opprettet via http_api), så
  hver tekstendring krevde at Frode limte inn 4 kB for hånd. Nå limer han inn
  én kort prompt per rutine én gang, og alt senere er en filendring.
  Notatet `notater/rutinetekster_nattsignaler_2026-12-02.md` på grenen
  `claude/charming-cannon-q6cuxh` er Nattsignal-øktens overleveringsnotat og
  blir historikk når grenen flettes. Tekstene i `notater/rutiner/` er klippet
  ord for ord fra det, kontrollert tegn for tegn. **Hold dem ikke dobbelt:
  etter fletting er filene i `notater/rutiner/` eneste sted å endre.**
  De harde reglene (ingen IAI-data i det offentlige repoet, ikke commit, ikke
  push, ikke publiser, norsk tid, ingen tankestrek) står i den KORTE prompten
  og ikke bare i filen, fordi den korte prompten er den delen bare Frode kan
  endre. Flytt dem ikke inn i filen.
- **ONSDAGSRUTINEN TRENGER IKKE GITHUB-TILGANG** (presisering fra
  rutinechatten 02.12.2026). `trig_01HoJvyjwZRq5J4QNcXoFkr3` leser repoet over
  `raw.githubusercontent`, som virker uten GitHub-tilgang, og skriver til
  dashbordets database og til prosjektdokumentet. 403-en den fikk 02.12 traff
  bare fordi den ble bedt om å committe en fil, og det er ikke en del av
  rutinen. Onsdagskjøringene er altså IKKE blokkerte. Det som er blokkert, er
  ad hoc-oppgaver i den oppgaven, som å legge en fil i repoet: repoer følger
  chatten oppgaven blir OPPRETTET i, og `update_trigger` kan bare endre
  prompten. Skal det rettes, må oppgaven erstattes med en ny, opprettet i en
  chat som har repoene. **Når det gjøres:** la den nye oppgaven hente prompten
  fra `notater/onsdagsrutine_prompt_2026-11-18.txt` i stedet for å bære 16 kB
  prompt selv, slik 07:08-rutinen gjør. Da er filen eneste sted en endring må
  gjøres, og de to kan ikke komme ut av takt slik de gjorde 02.12.
- **Championens evalueringsprotokoll er kjørbar fra 02.12.2026.**
  `shadow_protokoll.py` (`python3 shadow_protokoll.py`) samler segmentradene
  til makroklynger, bruker avsnitt 5 i `notater/champion_evaluering.md` og
  skriver status: ikke avgjort, varsel, forkastet eller bestått. Den avgjør
  ingenting, skriver ingen filer og er med vilje IKKE koblet til
  ukekjøringen, siden onsdagsrutinen ikke skal vise shadow-status. Avsnitt 11
  i protokollen er nytt og har presiseringen som ble registrert samtidig:
  regelen for N klynger brukes på de N FØRSTE modne klyngene, etter
  modningsdato. Den står nå, før første inngang. Per i dag er det null
  innganger, så rapporten sier «ikke avgjort, 3 klynger igjen til første
  grense».
- **Tester:** `python test_shadow_oos.py`, 32 av 32 består. Før publisering:
  `py -X utf8 dashbord/kontroller.py`.
- **To utganger for laks er forhåndsregistrert** i
  `notater/laks_utgang_forhandsregistrert.md` (25.11.2026): U1, dagens
  registrerte (rå A 50 eller lavere), og U2 (samme krav to måneder på rad).
  De sammenlignes på de SAMME inngangene, fordi rammeverket ikke kan skille
  to utganger: en Challenger setter bare `bottom_zone`, utfall modnes på
  faste horisonter, og `finn_hendelser` blokkerer uansett ny inngang innen
  365 dager. To Challengere med samme inngang ville gitt identiske data.
- **Testflagget B2 og D utløste for aluminium 25.11.2026** (D for papirene
  59,7 til 60,4, terskel 60; B2 63,0 siden september). Det er flaggets
  FØRSTE tilfelle av tre før det vurderes. Aluminium er ikke i bunnsone:
  avstanden er 91,3. Hydro etter de ni historiske utløsningene slo
  verdensindeksen i 3 av 9 på tolv måneder, median −1,1 pp, mot en
  grunnlinje på 4 av 13 og −7,2 pp. Se `sonde_kjor_hydro_b_og_d.py`.
- **Halvledere er prøvd og forkastet 30.11.2026** (`sonde_kjor_halvleder.py`).
  Prisserien finnes, men den amerikanske produsentprisen er kvalitetsjustert
  og faller 98 % realt, så rå A står over 80 i 100 % av månedene og detrendet
  A traff bare 1 av 5 kjente nedturer. Ingen av de fem minnepapirene kom i
  nærheten av korrelasjonskravet. En ekte DRAM-pris ville vært et annet
  spørsmål, men den finnes ikke gratis. En ytelsesproxy kan ikke redde det:
  målt 30.11, korrelasjonene står stille i tredje desimal, fordi en glatt
  proxy bare legger en konstant til månedsendringene. AI compute er vurdert
  og ikke målt: prisindeksene starter i 2023 og er bak betalingsmur.
- **DRAM-innhentingen er fjernet igjen 30.11.2026, samme dag.** Orakelet
  viste seg å måle Roundhill Memory ETF, altså en aksjekurv og ikke en
  DRAM-pris: nivåforhold 1,0012 og korrelasjon 0,91 mot ETFen på 145 felles
  dager. `io:DRAM` er det samme (korrelasjon 1,000 mot xyz:DRAM). Begge
  Hyperliquid-markedene er aksjeperper. Det finnes ingen fysisk DRAM-pris
  der, og halvledersegmentet står derfor som forkastet.
- **Dagshorisont for DRAM-perpen, registrert 30.11.2026 og RETTET samme dag**
  (`sonde_kjor_dram_natt.py`). Første utgave målte nattvinduet i faste
  UTC-timer og endte 14:00 UTC, altså en halvtime etter at New York hadde
  åpnet: innsyn i fasiten for 123 av 142 netter. Vinduet er nå i norsk tid.
  Den registrerte regelen er **EU-formen**: perpens bevegelse 22:00 til 09:00
  norsk tid mot DRAM.DE sin egen økt samme dag, grense 3 %. 43 handler i
  utvalget (etter rettelse 2, se under), 30 riktig fortegn (70 %), netto
  +1,78 % i snitt og +1,57 % i median, 16 lange og 27 korte, korrelasjon
  +0,275 over 115 dager. MEN alt er ett vindu på fem måneder i en
  historisk minneboom og et krakk, med et fond som er like gammelt som
  utvalget. Regelen er låst og krever 30 NYE handler etter 30.11.2026. Ikke
  bordets maskineri. Kjør sonden minst hvert halvår, ellers går netter tapt
  (timescandles rekker 208 dager).
- **MemoryIndex samles privat fra 30.11.2026** (`memoryindex_privat.py`,
  kjøres for hånd eller fra en lokal planlagt oppgave). Ti kontrakter med
  fast spesifikasjon, pris per die eller stack. Lisensen sier intern bruk, så
  tallene ligger i `data_privat/` og ALDRI i repoet, som IAI-tallene. Vi
  starter på null: om tre år rundt 150 punkter, nok til et kontekstfelt, ikke
  til en bunnsone.
- **Åpne avgjørelser for Frode:** om `GH_DISPATCH_TOKEN`
  skal settes på vakthunden, slik at den kan starte innhentingen selv.
  Avgjort 18.11: onsdagsrutinen er en kopi fra repoet og er eneste vei inn. Championens evalueringsprotokoll er
  skrevet (`notater/champion_evaluering.md`, 12.11.2026) og kjørbar fra
  02.12.2026 (`shadow_protokoll.py`). Se `notater/2026-11-11_prompt_forbedringer.md`.
- **Eldre innslag:** `notater/logg/<år>-<mnd>.md`, en fil per måned.

---### 23.12.2026 10:19, Claude Code (Syklusbord-økten)

**URAN VURDERT MOT BORDET, nytt notat `notater/2026-12-23_uran_vurdert.md`.**
Frode leste Goehring & Rozencwajg sitt kvartalsbrev for Q3 2026 (datert
21.12.2026), der uran er den sterkeste anbefalingen, og ba om en vurdering
mot bordet. Ingen skår, regel eller rutine er endret, og ingen beslutning er
tatt.

**Hovedfunn: begge har rett om hver sin ting, og det lar seg tallfeste.**
Bordet har rett i at uran er historisk dyrt, 91. persentil av 467 måneder
siden 1988, og det tallet er robust fordi det er rå A. Brevet har rett i at
prisen ligger under insentivprisen, 98,50 i kontraktpris mot deres 112 til
144. Bordet har ingen skår for insentivpris, og det er hele forskjellen
mellom de to verktøyene.

**Ett av brevets argumenter faller på bordets egne data.** De kaller
spotrabatten mot kontraktprisen «considerable 10%». Bordet måler −8,9 prosent
mot en historisk median på −11,2 siden 1996, altså 57. persentil. Rabatten er
smalere enn normal. Det virkelig unormale var utgangen av 2023, da spot sto
33,8 prosent OVER kontraktprisen.

**Påstanden om billige aksjer er delt.** Forholdet aksje mot uranpris: de
brede gruvene (URNM) i 13. persentil, altså billig, men Cameco i 89., altså
dyr. Cameco har falt fra 1,42 i april til 0,73, men snittet 2016 til 2020 var
0,33 til 0,42.

**Der bordet er ENIG med brevet: tilbudssiden.** B2 er 73 med capex delt på
avskrivninger på 1,18, en av de bedre tilbudsskårene på bordet, mot 0 for
kobber og jernmalm.

**Og uran er det mest vindusfølsomme segmentet i trendsonden fra i går:**
detrendet A er 28 med voksende vindu, 7 med tjueårsvindu og 80 med
tiårsvindu, største spredning av alle 18. Enhver påstand om at uran er billig
mot trenden er et valg av periode. Rå A har ikke det problemet.

**Kjent svakhet notert:** uranraden i `uran_futures_uke.csv` byttet fra
futures til Sprott-spot 04.11, og kildekolonnen som gjennomgangen 11.11 ba om,
er fortsatt ikke lagt inn. Gjelder ukesfila, ikke månedsserien brukt her, men
bør rettes før noen kjører en sonde på uranprisen.

Filer: `notater/2026-12-23_uran_vurdert.md` (ny), `notater/LOGG.md`.
For Cowork: ingenting å gjøre.

---### 23.12.2026 10:27, Claude Code (Syklusbord-økten)

**VEDVARENHET I DETRENDET A: MÅLT, OG HYPOTESEN MIN ER FORKASTET.**
`sonde_kjor_vedvarenhet.py`, Frodes bestilling 23.12.2026. Kriteriene sto i
filen før kjøring.

Bakgrunnen var at `sonde_kjor_trendvindu` samme dag felte dom etter ANDEL
måneder og frikjente metoden, mens oljeservice skilte seg ut på noe
kriteriene ikke målte: en pågående rekke på 135 måneder over 80. Jeg skrev da
at vedvarenhet, ikke andel, trolig er det som skiller, og at en senere sonde
burde forhåndsregistrere på det. Denne sonden gjorde det, og **svaret er nei.**

**Begge kriteriene falt, og det ene med motsatt fortegn.** Over 12 måneder er
medianavkastningen etter en FERSK kryssing −3,0 prosent, etter en GAMMEL
rekke +1,8. Fersk er altså 4,8 prosentpoeng DÅRLIGERE, ikke bedre. Per segment
er fersk bedre i bare 2 av 10. Over 24 måneder snur fortegnet til +2,7
prosentpoeng i ferskens favør, men det er under kravet på 5 som sto på
forhånd.

**Konsekvens: oljeservice sin 135-månedersrekke er ikke bevis for at målet har
blitt dårligere.** Lengden på en rekke varsler ikke noe om råvarens egen
avkastning. Min formulering 23.12 om at vedvarenhet var «det som skiller
oljeservice ut», var en observasjon om fordelingen, ikke om prediksjon, og den
holder ikke som argument for at målet er ødelagt.

Men merk skillet: trendvindusonden viste at Ad er METTET for oljeservice,
altså at målet ikke skiller innenfor sin egen fordeling. Denne sonden viser at
metningen ikke varsler dårligere avkastning. Begge kan være sanne. Et mål kan
slutte å skille uten at det koster penger, fordi tokomponentkravet fanger det
uansett: bunnsonen for oljeservice har aldri stått på.

**ET FUNN SOM IKKE VAR FORHÅNDSREGISTRERT, og som derfor ikke teller:** den
midterste gruppen, måned 7 til 24 i en rekke, er best på begge horisonter,
med median +5,4 og +12,3 prosent og 61 prosent opp. Både ferske og gamle
rekker er svakere. Det er ikke testet, det er sett i de samme dataene som
produserte det, og det skal ikke brukes før en egen sonde har
forhåndsregistrert på det.

Grunnlaget er tynt og overlappende: framoverkastene fra nabomåneder deler
perioder, og flere segmenter har få uavhengige rekker. Ingen p-verdi er
regnet, med vilje. Sonden måler råvaren, ikke papirene.

Filer: `sonde_kjor_vedvarenhet.py` (ny), `sonder/sonde_kjor_vedvarenhet.txt`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Championen er uendret.

---### 23.12.2026 10:36, Claude Code (Syklusbord-økten)

**FRODES BESLUTNING: OLJESERVICE STÅR SOM OBSERVASJON.** Han spurte
23.12.2026 om segmentet burde få egne signalkriterier, med mindre vekt på A
og mer på B og D, etter at detrendet A viste seg mettet. Svaret er nei, og
beslutningen er hans.

Grunnlaget som ble lagt fram:

- **A:** bordet var allerede enig. Feltet `observasjon_grunn` sier at
  produsentprisen for boring har hatt ETT innslag i bunnsone siden 1985, og
  at en sonde ikke fant noe mønster etter aktivitetsbunnene. «Mindre A» var
  derfor ikke et forslag, men status quo.
- **B:** `rigg_b` finnes, men dens eget svakhetsfelt sier at avskrivningene
  etter 2021 er erstattet med anslått slitasje som bommet 17 prosent i
  median, og at offshore hviler på to selskaper per segment. Metoden er
  merket «Informasjon, ikke flagg» av gode grunner.
- **D:** `sonde_kjor_d_dekomponering` fant at de to største utslagene i hele
  sonden var oljeservicepapirene: SLB fra D 75,9 til 16,4 og Halliburton fra
  73,6 til 22,6 avhengig av Yahoos granularitet. De to navnene en omvekting
  ville lent seg på, er de to sonden fant mest ustabile.
- **Strukturelt:** egne vekter per segment betyr atten parametersett på et
  utvalg som knapt bærer ett. Evalueringsprotokollen sier alt at en
  bekreftende test ligger tiår unna for én regel.

**Konsekvens for senere økter: ikke ta opp igjen spørsmålet om egne kriterier
for oljeservice uten at Frode gjør det selv.** Det er vurdert og avgjort
23.12.2026. En eventuell ny regel ville uansett vært en Challenger med egen
startdato, ikke en omvekting av Championen, og det opplagte kandidatsignalet
(aktivitetsbunner) er allerede testet uten funn.

Filer: `notater/LOGG.md`. Ingenting annet er endret.
For Cowork: ingenting å gjøre.

---### 23.12.2026 15:15, Claude Code (Syklusbord-økten)

**NY: TILSTANDSINDIKATOR, EGEN MODELL UTENFOR SYKLUSBORDET.** `tilstand.py`
(ny), bestilt av Frode 23.12.2026. Championens 16 fryste filer er uberørt.
Ingen A, B, C, D, ingen bunnsone, ingen 24-måneders horisont.

Regelen er kausal: et bein har retning og alder, og snur først når kursen har
beveget seg 8 logpoeng mot løpende ytterpunkt. Tilstanden ved t bruker bare
data til og med t. Vektene er målt på S&P 1985 til 2026 og er **in-sample**:
full vekt i friske bein, halv i modne, ute i NED 4-12. Historisk ga det samme
CAGR som kjøp og hold, 9,2 %, med maks fall 41 % mot 53 %, på tre fjerdedeler
eksponering. NED 4-12 hviler på tre episoder: 2001, 2008 og 2022.

Utskriften gir tilstand, alder, vekt og **hvilket kursnivå som utløser neste
skifte**. Logger til `serier/tilstand_logg.csv`.

Status 23.12.2026: S&P 500 OPP 13+ (18 mnd, halv vekt, skifter under 7 095),
Oslo OBX OPP 4-12 (4 mnd, full vekt), gull NED 0-3 (2 mnd, full vekt).

**To datafunn som andre økter må kjenne til:**
1. `^OSEBX` og `^OSEAX` gir begge HTTP 404 hos Yahoo. `OBX.OL` virker og har
   lengst historikk, 268 barer mot OSEBX.OL sine 167.
2. **`GC=F` har 44 hull** i månedsserien. Alder må derfor regnes i
   kalendermåneder, ikke barnummer. Med barnummer ble gullets alder talt feil.
   Gullets tilstand bør behandles med forbehold til en bedre kilde er på plass.

Også: `range=max` grovkorner til kvartalsbarer selv når man ber om `1mo`.
Skillen tid-i-finans advarer bare mot `range=max` med `1d`; regelen er bredere.

Filer: `tilstand.py` (ny), `serier/tilstand_logg.csv` (ny), `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Indikatoren er ikke koblet til ukentlig kjøring
eller dashbordet; Frode avgjør om den skal dit.

---
### 01.01.2027 11:18, Claude Code (egen økt)

**BELLWAY ER LAGT INN PÅ EDGESIDEN OG I PORTEFØLJEN.** Frodes bestilling: «Ja,
legg inn Bellway på edge-siden og i porteføljen». Plass 5, dom «Kandidat», 4 av 5
vilkår (leveringstiden er for kort). Vekt 1,5 prosent, tatt fra reserven, som nå
er 1,5. Nå-kjøp er 19,5 prosent, ni venter.

- Kilder: Bellways årsresultat 13.10.2026 og finanskalenderen. Verste drift er
  minus 65,5 mill. pund (2024), målt siden 2020. Finanskrisen er ikke sjekket.
- Korrelasjon, ukesavkastning i kroner over tre år (156 uker): SDRL 0,01, NE
  minus 0,05, WFG 0,18, WEF minus 0,03, CFP 0,11, Outokumpu 0,21, UPM 0,16, WLK 0,06.
- EV/PPE gjelder ikke for boligbyggere (tomtene er varelager). Nytt felt `uten_ppe`.
- **CK Asset er kontrollert og forkastet:** boligsalg er 8 prosent av resultatet,
  og 54 av 63 mill. kvadratfot utviklingstomter ligger i Kina. **JOE er
  forkastet:** P/B 4,5 og 4,7 ganger bunnen.
- Rettet: OHN manglet i `RENTER_I_DRIFT`, så port C ville blitt feil etter
  tickerbyttet 05.01.2027.

Filer: `bygg_edge.py`, `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 01.01.2027 00:32, Claude Code (egen økt)

**OLIN ER BYTTET TIL OHN PÅ EDGESIDEN.** Frodes bestilling: «Bytt olin til onh nå.
Så er det gjort». Kortet heter nå OlinHuntsman (OHN). Yahoo har ingen kurs for OHN
før fusjonen er gjennomført, så `bygg_edge.py` prøver OHN først og bruker
`ticker_gammel` (OLN) til den nye gir komplette tall. Bytte av ticker 05.01.2027
trenger ikke gjøres for hånd. **Må fortsatt gjøres:** teksten og gjelden vurderes
på nytt når den første samlede balansen kommer.

Filer: `bygg_edge.py`, `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 31.12.2026 09:04, Claude Code (egen økt)

**TRE NYE LINJER PÅ HVERT KORT PÅ EDGESIDEN.** Frodes bestilling: «Ja», på
forslaget om å låne tre søyler fra Marhelm-modellen. Fri kontantstrøm og hva som
går til aksjonærene (utbytte minus vekst i antall aksjer) hentes av
`bygg_edge.py`. Neste utløser fylles for hånd i feltet `neste` og merkes
«Passert» når datoen er gått ut. **Linjene er opplysninger og teller ikke i de
fem vilkårene.** Rangeringen er ikke endret.

- Renter ført under finansiering trekkes fra kontantstrømmen, så IFRS og US GAAP
  blir like. `kontant_fast` er lest i rapportene for Northern Ocean, Outokumpu
  og Tharisa, der Yahoo mangler tall.
- **Ibstock rettet:** leirevirksomheten ble solgt for 50,1 mill. pund 17.11.2026,
  og kortet sa at salget gjensto. Anslått gjeld er 2,2 ganger driftsresultatet
  ((151,3 minus 50,1) / 45), ikke 3,4. Dommen er nå «Presset av gjeld».
- Listen hentes nå fire aksjer om gangen, 5 sekunder mot 21.
- **Må gjøres:** Olin bytter ticker til OHN 05.01.2027. Etter det henter
  skriptet ikke nye tall for OLN før tickeren og balansen er byttet.

Filer: `bygg_edge.py`, `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 29.12.2026 09:48, Claude Code (egen økt)

**PORTEFØLJE LAGT INN PÅ EDGESIDEN.** Frodes bestilling: «Legg inn porteføljen
på edge-siden». Ny seksjon rett etter listen: 30 prosent av hele porteføljen,
18 nå, 9 som venter og 3 i reserve, med vekt per aksje, regneeksempler for tap
og holdepunkter. **Seksjonen er håndfylt** og røres ikke av `bygg_edge.py`.
Korrelasjonene er ukesavkastning i kroner, 156 uker til 25.12.2026, fra Yahoo.
Rettet også «Femten aksjer» til «Seksten» i ingressen til listen.

Filer: `dashbord/edge.html`, `notater/LOGG.md`.

### 28.12.2026 15:50, Claude Code (egen økt)

**NORTHERN OCEAN LAGT INN PÅ EDGESIDEN MED DOMMEN «HØY RISIKO».** Frodes
bestilling: «Legg inn northern i oversikt». Plass 8, bak trelast og foran
Outokumpu. Oppfyller alle fem vilkårene, men kassen er knapp fram til riggen
starter for Shell i april 2027, og styret omtaler vesentlig tvil om videre
drift. Rapporten per 30.09.2026 er lest. Listen har nå 16 aksjer, og Borr står
på plass 14. Teksten på Seadrill sier ikke lenger «som eneste aksje».

**Balansen er justert for hånd (`fast`):** 30.09.2026 pluss emisjonene på 71,7
og 1,5 mill. dollar, før kostnader, og minus 11,7 i renter gjort opp ved
refinansieringen. Forbruket etter 30.09 er ikke trukket fra. Yahoo tar over når
balansen per 31.12.2026 kommer. Verste driftsår (2022) er fra Yahoo, 2022 til 2025.

**`bygg_edge.py`:** `fast` kan nå ha `aksjer`, for selskaper med ny emisjon, og
NOL.OL er lagt i `RENTER_I_DRIFT` fordi selskapet fører etter US GAAP.

Også vurdert, ikke lagt inn: BW Offshore (2 av 5) og norsk oljeservice ellers.

Filer: `edge_liste.json`, `bygg_edge.py`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 17:02, Claude Code (egen økt)

**OUTOKUMPU LAGT INN PÅ EDGESIDEN MED DOMMEN «VENT».** Frodes bestilling, etter
en gjennomgang av 54 nordiske råvareselskaper der ingen oppfylte alle fem
kravene. Plass 8, bak trelast og foran UPM. Listen har nå 15 aksjer, og Borr
står på plass 13. Outokumpus rapport per 30.09.2026 er søkt gjennom, ikke lest
i sin helhet. Lånekrav er ikke funnet. Verste driftsår (2025, 79 mill. euro)
er fra Yahoo, som bare dekker 2022 til 2025.

Også vurdert, ikke lagt inn: Norske Skog (2 av 5, lånekrav og avdrag i 2027),
Billerud, Stora Enso, SCA, Holmen og Elkem.

Filer: `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 15:09, Claude Code (egen økt)

**NOBLE KONTROLLERT MOT KVARTALSRAPPORTEN.** Frodes bestilling: «Kontroller
Noble på samme måte». 10-Q per 30.09.2026 er hentet fra selskapets side: balanse,
kontantstrøm, gjeld, tvister, ordrereserve og likviditet er lest. Ingen stor
tvist. Nytt på kortet: utbyttet er dekket av riggsalg og kasse, høy skatt, lån på
150 mill. dollar til Borr som Noble vil selge, Stanley Lafosse ledig tidligere,
lånekrav 3,0. Lånekravet og S&P (BB minus, 01.06.2026) er fra søk, ikke lest i
originalen. Rangeringen er uendret.

**Kobling i listen:** Noble er kreditor til Borr, som står på plass 12.

Filer: `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 15:05, Claude Code (egen økt)

**INNGANGSREGEL TESTET OG FALT, TRENDSTATUS LAGT PÅ EDGESIDENS KORT.** Frodes
bestilling: «Ja, test inngangsregelen og legg trendstatus på hvert kort», og så:
«Jeg trenger ingen strenge regler [...] men indikasjoner på timing».

- **`sonde_kjor_utflating.py`**, kriteriene committet før kjøring (5c4de9b). 129
  sykliske aksjer, 647 halveringer, 1977 til 2023. Regelen (vent på utflating,
  delt kjøp, stopp 3 % under bunnen) **holder ikke**: 5,2 pp dårligere i året,
  verste punkt 7,4 pp bedre mot kravet 10, og ikke bedre enn tilfeldig venting
  (p 0,91). Venting ga lavere kurs i 36 % av tilfellene. Unntaket er 2008.
- **`sonde_kjor_utflating_status.py`**, utforskende, skrevet etterpå. Videre fall
  på 20 % innen 126 dager: 48 % når aksjen faller, 38 % når den har flatet ut
  (forskjell 9,6 pp, 90 % fra 0,2 til 17,2). Svakt: innen samme måned er
  forskjellen 2,3 pp og usikker, og uten 2008 dekker intervallet null.
  **Første måling hadde en feil**: lik vekt på kalenderår lot sammenligningen
  kjenne årets forløp. Den står i utskriften, men svaret leses av «UTEN
  AARSSKJEVHET».
- Begge mangler selskaper som er tatt av børs.
- Passer med `sonde_kjor_timing` fra september: å vente på trend lønte seg ikke.
- `bygg_edge.py` har `trend()`, og statusen fornyes i ukekjeden. Den er en
  advarsel, ikke et signal, og endrer ikke rangeringen.

Filer: de to sondene med utskrift og JSON i `sonder/`, `sonder_ferdige.txt`,
`bygg_edge.py`, `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 14:59, Claude Code (egen økt)

**WEST FRASER KONTROLLERT MOT KVARTALSRAPPORTEN.** Frodes bestilling:
«Kontroller West Fraser på samme måte». Hele rapporten per 02.10.2026 er hentet
fra selskapet, og notene om gjeld, toll, tvister og hendelser etterpå er lest.
Ingen enkelttvist som hos Seadrill. Nytt på kortet: S&P BBB minus med negativ
utsikt, vinterforbruk på 342 mill. dollar, P/B 1,27 uten immaterielle verdier,
port C trang hvis fjerde kvartal gjentar 2025. Grensene i lånekravene står ikke
i rapportene. Rangeringen er uendret.

**Gjelder hele listen:** P/B regnes med goodwill. Vilkåret «billig» er derfor
snilt mot West Fraser (og Interfor, 1,6 uten). Regelen er ikke endret.

Filer: `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 14:55, Claude Code (egen økt)

**PETROBRAS-KRAVET MOT SEADRILL RETTET PÅ EDGESIDEN.** Frodes bestilling:
«Kontroller Petrobras-kravet i kvartalsrapporten til Seadrill». Kortet sa at
Petrobras krever 825 millioner dollar av Seadrill som alternativ. Det er rettet
mot Sete-selskapene; Seadrill har solidaransvar hvis det blir idømt. 213
millioner i dagbøter er kravet mot Seadrill Brazil. Lest i sin helhet: note 13 i
10-Q per 31.03.2026. For 30.09.2026 er bare utdrag og et sammendrag lest, fordi
sec.gov avviser automatiske kall. Rangeringen er uendret.

Filer: `edge_liste.json`, `dashbord/edge.html`, `notater/LOGG.md`.

### 26.12.2026 14:53, Claude Code (egen økt)

**LISTEN PÅ EDGESIDEN LAGET PÅ NYTT.** Frodes bestilling: «Vurder alle nærmere
og lag listen på nytt. Legg til et tekstfelt for hver aksje», med risiko ved
gjeld, likviditet og soliditet, og port C. 14 aksjer, trelast er ny.

- **Rekkefølge, dom og tekst er håndvurdert** og ligger i `edge_liste.json`.
  Tallene (P/B, EV/PPE, gjeld, fra bunn, omsetning, port C) hentes fra Yahoo av
  `bygg_edge.py` i ukekjeden. Teksten og dommen endrer seg IKKE av seg selv.
  Uten `marked/`: `python3 bygg_edge.py --bare-listen`.
- **Feil rettet:** siden kalte gjeld «andel av eiendeler», mens tabellen delte på
  forpliktelser pluss markedsverdi. Listen deler nå på eiendeler for alle. Noble
  går da fra 0,30 til 0,40 og oppfyller tre vilkår, ikke fire. `aksjefrys` har
  fortsatt den gamle definisjonen, og `vurder()` der er ikke rørt.
- **Port C** følger `port_fra` (prøvd mot den, samme svar i fem tilfeller), men
  med kontanter fra siste kvartal. Seadrill er stengt på tall fra før konkursen.
  Trelastselskapene Western, Canfor og Interfor har bare fire år historikk (2022 til 2025) fra Yahoo.
  Dette endrer ikke `c_manuell.json` eller `c_overlevelse.json`.
- Kilder: kvartalsrapporter for tredje kvartal 2026, Tharisas årsregnskap
  30.09.2026, FRED WPU0811 (trelast A 93, lineært detrendert 83).

Filer: `bygg_edge.py`, `edge_liste.json` (ny), `dashbord/edge.html`,
`notater/LOGG.md`. Artifacten er oppdatert.

### 26.12.2026 14:41, Claude Code (egen økt)

**PLATINAGRUVER OG RAFFINERIER PÅ EDGESIDEN.** Frodes bestilling: «Legg inn
platinagruver og raffinerier på edge-siden». Ny del, «Vurdert, men passer ikke
nå», nederst i `dashbord/edge.html`. Ingen av dem består. Tallene er hentet for
hånd (Yahoo, WPIC, IEA) og ligger **utenfor** merkene til `bygg_edge.py`, så
ukekjeden verken fyller eller overskriver dem. De må oppdateres for hånd.
Tidspunktet er klokka på maskinen; innslaget under har et senere klokkeslett.

Filer: `dashbord/edge.html`, `notater/LOGG.md`. Artifacten er publisert.

### 26.12.2026 20:15, Claude Code (Syklusbord-økten)

**Å GJØRE. Skrevet ved dagens slutt, på Frodes bestilling: «Skriv i logg hva som
bør gjøres før vi tar kveld.»** Ingenting her haster i natt. Rekkefølgen er etter
hva som faktisk kan gjøre skade eller gi feil tall, ikke etter hva som er
morsomst.

## 1. VENTER PÅ SVAR FRA FRODE

- **Privat Gersemi-data ligger fortsatt i git-historikken.** Fra `b7d7390`, cirka
  tre timer offentlig eksponering før det ble redigert bort i `4462c43`. Innholdet
  er borte fra arbeidstreet, men står i historikken. Frode ble spurt om historien
  skulle skrives om, og svarte ikke før samtalen gikk videre. **Dette er det
  eneste punktet med en sikkerhetsside, og det bør avgjøres.**
- **Skal rutinene melde fra om datovakten?** «Umulig dag»-varselet er bygget, men
  ingen rutine rapporterer det. Spurt, ikke besvart.

## 2. GIR FEIL ELLER MANGLENDE TALL

- **Valaris dobbelttelles mot Transocean.** VAL står fortsatt i `SELSKAP` i
  `kontekst_aksjefrys.py`, men ble fusjonert inn i Transocean 01.12.2026. Den
  hoppes over i dag fordi kursen er for gammel, så utvalget er riktig, men det er
  en tilfeldig grunn og ikke en villet. Bør enten fjernes eller merkes eksplisitt
  som fusjonert.
- **Fire gruveselskaper står som ufullstendige**, med kjente årsaker:
  BHP (regnskapsåret slutter 30.06.2025, utenfor `MAKS_ALDER_DAGER`),
  AMR (`PropertyPlantAndEquipmentNet` stopper 2020-03-31),
  ARLP og HCC (HTTPError på companyfacts, ikke undersøkt).
- **Transocean blir først sammenlignbar i februar 2027**, når årsrapporten for
  2026 kommer. Da bør EV/PPE 0,94 erstattes med det sammenslåtte tallet, anslått
  til 1,26, og `MERKNADER["RIG"]` oppdateres.

## 3. SVAKHETER I DET SOM ER BYGGET I DAG

- **Tredje fot svarer UKJENT for åtte av tretten segmenter.** For skip og de
  fleste metaller finnes ingen etterspørselsserie i repoet. Det er den største
  gjenstående svakheten i tilbudsfrys-feltet.
- **Vaktens signal 2 leser bare Transoceans nyhetsside.** Noble, Seadrill og Borr
  er ikke med: `investor.noble-corp.com` svarte ikke, `seadrill.com` ga 301. Bør
  enten finne adresser som svarer, eller si tydeligere på siden at kilden dekker
  ett av fire selskaper.

## 4. BØR KONTROLLERES ONSDAG 30.12

Første automatiske kjøring av edgesiden. **Sjekk at den faktisk ble publisert**,
ikke bare at tallene ble skrevet i repoet. Punkt 10 i onsdagsrutinen er nytt og
har aldri kjørt. Feiler det, står tallene riktig i `dashbord/edge.html` uansett,
og siden kan publiseres for hånd.

## 5. GAMMELT, IKKE HASTER

Enheten i `protokoll_ad_regimer.md` paragraf 4. Grenen
`claude/charming-cannon-q6cuxh` er fortsatt ikke flettet inn. `RuntimeWarning` i
`sma_signaler`. Artifacten har ingen thumbnail.

## IKKE GJØR DETTE

Oljeservice skal stå som observasjon, tilstandsindikatoren kjøres bare på
forespørsel, og det skal ikke bes om GitHub-token på nytt. Alle tre er Frodes
beslutninger 23.12.2026. **2021 til 2024 skal aldri tilbake i `I_UTVALGET`** i
utbyttefangsten: de årene var regnskapsfeil.

### 26.12.2026 19:30, Claude Code (Syklusbord-økten)

**EDGESIDEN INN I ONSDAGSKJØRINGEN.** Frodes spørsmål: «Hva med å bare legge
denne siden inn i samme kjøringer som syklusbordet hver onsdag.» Svaret var ja,
men det krevde at jeg først forsto hvordan onsdagen faktisk virker.

## FUNNET SOM STYRTE LØSNINGEN

**Syklusbordet republiseres aldri.** Rutinen 07:00 skriver tallene til
artifactens *database*, og siden leser databasen ved innlasting. Derfor står det
i rutineteksten: «ikke publiser artifacten på nytt».

**Edgesiden kan ikke gjøre det samme**, fordi tallene står i selve HTML-en. Den
må publiseres for å bli oppdatert. Løsningen ble derfor delt i to:

| Hvem | Når | Gjør hva |
| --- | --- | --- |
| `bygg_edge.py` i kjeden | onsdag 06:45 | fyller tallene i `dashbord/edge.html` |
| Onsdagsrutinen, punkt 10 | onsdag 07:08 | henter filen og publiserer siden |

## RANGERINGEN ER NÅ REPRODUSERBAR

Den var en vurdering da siden ble skrevet. Nå er de fem vilkårene kodet
eksplisitt i `bygg_edge.py`: begge føtter, lang frys (48 måneder), billig mot
eiendeler, lav gjeld, lite gått. Ett poeng per oppfylt vilkår.

| # | Aksje | Poeng | Dom |
| --- | --- | --- | --- |
| 1 | **SDRL** | **5/5** | Nærmest |
| 2 | NE | 4/5 | Nærmest |
| 3 | RIG | 3/5 | Fusjon |
| 4 | VALE | 3/5 | Tilbudet svarer |
| 5 | RIO | 3/5 | Tilbudet svarer |

Seadrill oppfyller alle fem. Vale og Rio kom inn på 3/5, som håndrangeringen min
ikke hadde. Merkelappen for Borr ble presisert fra «Ingen frys» til «For kort
frys»: 2,5 år er en ekte frys, bare for kort.

## EN FEIL JEG INNFØRTE OG RETTET SAMME TIME

`bygg_edge.kjor` skrev først HTML-en **til disk**. I GitHub Actions er det
`lager` som committer, så filen ville blitt skrevet og så forsvunnet uten spor.
Rettet til å lese og skrive gjennom lageret, som `dashbord/bygg.py` gjør. Testet
mot et falskt lager: skriver når noe er endret, skriver ikke når ingenting er
endret, og nekter trygt når filen mangler i lageret.

## DEN MÅNEDLIGE OPPGAVEN ER SLETTET

Jeg opprettet den 20 minutter tidligere. Den var overflødig når onsdagen tar
jobben, og den manglet uansett både repoet og connectors, så den ville ikke ha
virket. `trig_018faDqEQzZQm8va93pCSZrn`, slettet.

## FILER

Ny: `bygg_edge.py`, `dashbord/edge.html` (sidens kilde, som nå ligger i repoet og
ikke bare i scratchpad). Endret: `shadow_challenger.py` (plass 10 i kjeden, etter
vakt_dypt_vann), `notater/onsdagsrutine_prompt_2026-11-18.txt` (punkt 10), og
onsdagsrutinens eget punkt 4, som måtte skille Syklusbordet fra edgesiden.

### 26.12.2026 18:05, Claude Code (Syklusbord-økten)

**EGEN SIDE FOR EDGEN, LENKET BEGGE VEIER.** Frodes bestilling: «Kan du lage et
enkelt artifakt for arbeidet med edgen min? Ta med din definisjon av edge. Hvilke
situasjoner som passer. Og liste med aksjer som er nærmest kravet. Oppdatering
månedlig.»

Ny artifact: **Edgen min i sykliske aksjer**,
`https://claude.ai/artifact/YYe117s7wThNbaQYtYZ6kw`. Kilden er ikke i repoet, i
motsetning til dashbordet; siden er skrevet som én HTML-fil og publisert derfra.

## INNHOLD

Edgen operasjonelt definert: evnen til å eie noe billig mens det ennå ikke
betaler. Fire vilkår for at en situasjon passer, der det fjerde, at
etterspørselen **ikke** har snudd, er et inngangsvilkår og ikke en innvending.
Tabell med ti aksjer rangert etter hvor mange vilkår de oppfyller, med råtall og
ikke skåre. Seadrill og Noble merket «nærmest».

## LENKER BEGGE VEIER

Som Nattsignaler. Fra `dashbord/index.html` linje 423, med samme klasse
`til-dram`, og tilbake fra edgesiden til Syklusbordet. Dashbordet republisert,
versjon 98.

## EN KONTROLL SOM VAR VERDT Å GJØRE

Repofilen var **140 byte mindre** enn det publiserte, selv etter at jeg la til
rundt 430. Jeg stoppet og sjekket før publisering. Forklaringen: artifacten ble
publisert 10:47 UTC, mens commiten med volatilitetsrettelsen kom **10:50:28
UTC**, altså tre minutter etter. Repoet var nyest, og publiseringen tok med
rettelsen som ennå ikke var ute. Ingenting gikk tapt, men differansen var verdt
å forstå før og ikke etter.

### 26.12.2026 16:50, Claude Code (Syklusbord-økten)

**VAKT PÅ DYPT VANN-CASEN.** Frodes bestilling, etter at han sa jeg hadde gått
meg bort i kompleksitet: «Jeg søker ikke det perfekte, men de beste casene vi kan
finne for det som er min edge.» Vakten er derfor liten med vilje. To signaler, én
dom, ingen skåring. Ny fil `vakt_dypt_vann.py`.

## HVA DEN VOKTER

De to tingene som kan velte casen: **dagratene brekker** under rundt 400 000
dollar dagen, eller en **bølge av reaktiveringer** av kaldstablede rigger, som
gir nytt tilbud uten at noen bestiller noe.

## FØRSTE KJØRING

| | Siste kvartal | Mot i fjor | Endring |
| --- | --- | --- | --- |
| Noble | 24,3 musd per rigg | 26,6 | −8,7 % |
| Seadrill | 21,9 musd per rigg | 18,7 | +17,5 % |
| **Snitt** | | | **+4,4 %** |
| Transocean | 937 musd samlet | 1 028 | −8,9 % |

**Dom: rolig.** Terskel −15 prosent for advarsel, −25 for alarm. Ingen
reaktiveringsord på Transoceans nyhetsside.

## TRE FEIL FANGET UNDERVEIS

1. **To av fire CIK-er var helt andre selskaper.** Jeg hardkodet dem fra
   hukommelsen: `0000861884` er **Reliance Inc.**, ikke Transocean, og
   `0001715268` er **Golub Capital**, ikke Borr. Tallene så plausible ut, men
   årsomsetningen på 14,3 milliarder avslørte det. Vakten slår nå alltid opp CIK
   i SECs eget register. Det committede aksjefeltet gjør allerede dette og er
   uberørt, kontrollert.
2. **Samme «flest kvartaler vinner»-feil som i aksjefeltet.** Transocean fikk en
   serie som stoppet i 2018. Rettet til at ferskeste serie vinner.
3. **Førfusjonsomsetning delt på etterfusjonsflåte.** Ga Transocean 13,8 musd per
   rigg mot Nobles 24,3. Per-rigg utelates nå for RIG til flåtetallet gjelder;
   prosentendringen står, siden det er samme selskap i begge periodene.

## HVORFOR SIGNAL 2 IKKE ER REGNSKAPSBASERT

Capex fra SEC ble prøvd og **forkastet**: Noble og Borr rapporterer ingen
capex-tagg i XBRL i det hele tatt, og Seadrill bare for andre kvartal.
Reaktiveringskostnad er nettopp det Noble og Seadrill ville hatt, så en
capex-måling ville målt de to som ikke rapporterer. Leser i stedet
reaktiveringsord på selskapenes nyhetssider. Grovere, og det står i svaret.

## KONTROLLER

Ti mottester bestått: tersklene slår ut på riktig sted (−15 gir advarsel, −25
gir alarm), den sammenligner kvartal mot samme kvartal og ikke mot forrige, den
svarer None i stedet for å krasje på for få data, den skriver til lageret, den
skriver ikke på nytt når ingenting er endret, og den feiler mykt hvis SEC er nede
så kjeden ikke stopper. `tidskontroll.py --uten-nett`: ADVARSEL, 29 bestått, 0
feil, 1 kjent advarsel.

## HVORDAN DEN NÅR FRODE

Lagt i kjeden i `shadow_challenger.py`, etter `kontekst_aksjefrys`. Den står
**ikke** på dashbordet, etter Frodes «lager trenger ikke å publiseres». Dommen
går til `note()`, altså til ukeloggen, og et nivå over rolig merkes med «SE PÅ
DENNE».

### 26.12.2026 15:35, Claude Code (Syklusbord-økten)

**TREDJE FOT BYGGET, OG DEN AVKREFTER ALLE TRE TREFFENE.** Frodes bestilling:
«Ja, bygg lagersjekken».

## FELTET VISSTE DET SELV

`om`-teksten i `kontekst_tilbudsfrys.py` sa allerede: *«Feltet sier at tilbudet
ikke KAN svare, ikke at noen kommer til å spørre: etterspørselen står ikke i noen
av tallene.»* Mangelen var altså kjent og nedskrevet. Det nye er at bly ga et
**målt** eksempel på at den biter.

## HVA SOM MÅLES

Ikke lagerNIVÅET, men **gapet mellom etterspørselsvekst og tilbudsvekst**, i
prosentpoeng per år. Det følger regelen laksen ga: et nivå er en beholdning, et
gap er en strøm. 0 prosentpoeng gir 0, 2 prosentpoeng gir 100. To er satt lavt
med vilje, fordi tørrbulk 2021 hadde et langt større gap.

Kilder, og de dekker ikke alt:

| Kilde | Dekker | Hva den gir |
| --- | --- | --- |
| `etterspørsel.json` | olje, gass, kull, uran | verdensforbruk 1965-2024 |
| `kurve_hist.json` | brent, wti, gass, gull, kobber, kakao | backwardation = stramt lager |
| `RIGG_OMSETNING` | de tre riggsegmentene | omsetning per rigg, fra SEC |

For riggene finnes ingen forbruksserie, men noe bedre: **omsetning per rigg er
etterspørselen målt i kroner**, siden omsetning = dagrate × utnyttelse × flåte.

## RESULTATET

| Segment | To føtter | Tredje fot | Dom |
| --- | --- | --- | --- |
| Dypt vann | begge | **0** | **avkrefter** |
| Land | begge | **0** | **avkrefter** |
| Grunt vann | begge | **0** | **avkrefter** |
| Kull | billig, tilbudet svarer | 0 | etterspørselen står stille |
| Kobber | ingen | - | contango, rikelig lager |
| Åtte andre | - | - | **UKJENT**, og det står |

Alle tre riggtreffene avkreftes, fordi aggregatomsetningen falt 1,28 prosent i
2026 mens flåten står stille. Tilbudsveksten for dypt vann er satt til null, som
er forsiktig: ingen nye boreskip er bestilt siden 2014, og Noble resirkulerte to.

## FIRE MOTTESTER, ALLE BESTÅTT

1. **Skalaen peker riktig vei.** 2 pp gir 100, 0 pp gir 0, negativt gir 0.
2. **Foten er ikke blind for oppgang.** Transocean gikk fra 38 til 58 musd per
   rigg i 2022-2025, altså +15,1 prosent i året, og foten ville sagt
   **bekrefter** i 2025. **Det er 2026 som snudde den, ikke skalaen.**
3. **Den fanger blytilfellet.** Gap −0,04 pp gir 0, altså avkrefter.
4. **Den sier UKJENT når den ikke vet**, i stedet for å gjette.

Treffet **fjernes ikke** når tredje fot avkrefter, fordi de to første fortsatt er
målt. Det graderes, i `traff_med_tredje_fot` og `traff_uten_tredje_fot`.

## KONTROLLER

`krav_marked('tilbudsfrys', ...)` GODKJENT. Kjederekkefølgen står: tilbudsfrys
plass 7, aksjefrys 8, `dashbord/bygg` 12. `tidskontroll.py --uten-nett`:
ADVARSEL, 29 bestått, 0 feil, 1 kjent advarsel. Aksjefeltet uendret, ti i
utvalget med NE først.

## HVA DEN IKKE GJØR

Åtte av tretten segmenter svarer UKJENT. Kurven finnes bare fire måneder tilbake
og leses som et fortegn, ikke en persentil. Forbrukstallene stopper i 2024 og
dekker bare energi. **For skip og de fleste metaller finnes ingen
etterspørselsserie i repoet**, og det er den største gjenstående svakheten.

### 26.12.2026 14:20, Claude Code (Syklusbord-økten)

**DE SISTE FEM PRØVD. SØKET ER FERDIG. OG BLY AVSLØRTE EN MANGEL I SELVE
TESTEN.** Frodes bestilling: «Fortsett».

## SINK AVVIST GRATIS

Prisfoten er 16,8, altså under 60. **Et segment som ikke er billig kan ikke ha
begge føtter uansett hvor fryst tilbudet er.** Frysen ble ikke målt. Det sparte
en måling, og det bør være rekkefølgen generelt: sjekk prisfoten først.

## FIRE MÅLT PÅ PRODUKSJONSVEKST

`capex / avskrivninger` kan ikke brukes her: ingen av de fire har en SEC-kurv.
Nikkel domineres av Indonesia, Glencore og Nornickel, palmeolje av asiatiske
selskaper, te av Tata og McLeod Russel, bly er i hovedsak gjenvunnet. En kurv
ville målt ett eller to selskaper, og nettopp den feilen avslørte seg i olje i
dag. **Målet ble derfor global produksjonsvekst**, som følger regelen laksen ga:
mål en strøm. Den dekker dessuten statlige og unoterte produsenter og er på det
punktet bedre enn en capex-kurv.

Omregning satt før tallene ble sett: 0 % vekst gir frys 100, 4 % gir 0.

| Segment | Periode | Vekst/år | Frys | Prisfot | Dom |
| --- | --- | --- | --- | --- | --- |
| Nikkel | 2022-25 | **+5,73 %** | 0,0 | 79,2 | stryker |
| Te | 2021-25 | +2,94 % | 26,4 | 90,9 | stryker |
| Palmeolje | 2020-25 | +2,00 % | 50,0 | 63,5 | stryker |
| **Bly, gruve** | 2021-25 | **+0,18 %** | **95,5** | 66,4 | **bestod først** |

Nikkel er det motsatte av fryst: verdens gruveproduksjon gikk fra 3,3 til 3,9
millioner tonn, og Indonesia alene fra 1,04 i 2021 til 2,6 i 2025.

## BLY BESTOD, OG STRØK LIKEVEL

Jeg hentet ILZSGs egen femårstabell fra pressemeldingen 24.02.2026, i tusen tonn,
lest ut av PDF-en med `pdftotext`, ikke gjengitt fra hukommelsen:

| | 2021 | 2022 | 2023 | 2024 | 2025 | Per år |
| --- | --- | --- | --- | --- | --- | --- |
| Gruve | 4 542 | 4 453 | 4 470 | 4 541 | 4 575 | **+0,18 %** |
| Raffinert | 13 367 | 13 162 | 13 590 | 13 416 | 13 633 | +0,49 % |
| **Etterspørsel** | 13 322 | 13 327 | 13 430 | 13 355 | 13 563 | **+0,45 %** |
| **Lager** | 398 | 324 | 445 | 549 | 555 | **+39 % samlet** |

**Tre grunner til at den stryker, alle fra ILZSGs egen tekst:**

1. **Etterspørselen er like flat.** Tilbudet vokste 0,49 prosent i året,
   etterspørselen 0,45. **Tilbudet vokste raskest.**
2. **Lageret steg 39 prosent**, overskudd på 70 kt i 2025, og LME-prisen falt
   5,3 prosent samme år. Et marked med voksende lager og fallende pris er ikke
   stramt.
3. **Skranken er ikke hard.** 67,4 prosent er gjenvunnet, og ILZSG skriver rett
   ut at *«new secondary capacity was commissioned in 2025»* i Canada, Kina,
   India, Mexico og Brasil. Et sekundærsmelteverk bygges på måneder. Gruvetallet
   måler feil del av systemet, akkurat som biomasse gjorde for laks.

## MANGELEN I TESTEN, OG DEN RAMMER OGSÅ DYPT VANN

**De to føttene måler bare tilbud og pris. Ingen av dem ser på etterspørselen
eller lageret.** Et segment kan derfor bestå begge føtter og likevel være et
dårlig kjøp, fordi tilbudet står stille i et marked der ingen vil ha varen.

Billigste rettelse er en **lagersjekk**: stigende lager betyr at tilbudet er
større enn etterspørselen, uansett hva capex sier. Den er ikke bygget inn, fordi
lagertall mangler for de fleste segmentene, men den bør bygges.

**Og den rammer dypt vann også.** Omsetning per rigg steg 2022 til 2025, men
aggregatet for Transocean, Noble og Seadrill **falt 1,28 prosent** de første ni
månedene av 2026. Etterspørselssiden har sluttet å vokse der også. Frysen i dypt
vann er ekte og lang, men **den betaler ikke av seg selv**.

Dommer skrevet inn som `BLY_PROEVD` i `kontekst_tilbudsfrys.py`.

## SØKET ER NÅ FERDIG

Prøvd og strøket: tørrbulk, tank, jernmalm, kull, gull, kobber, uran, aluminium,
olje, gass, urea, laks, nikkel, te, palmeolje, bly. Avvist på prisfoten: sink.
**Dypt vann står alene, med forbeholdet over.**

### 26.12.2026 13:05, Claude Code (Syklusbord-økten)

**LAKS PRØVD OG STRYKER. OG FEILEN AVSLØRTE EN REGEL SOM GJELDER HELE METODEN.**
Frodes bestilling: mål laks mot bordets biomassefelt.

## LAKS SÅ UT SOM DEN BESTE KANDIDATEN UTENFOR RIGG

Tilbudet er begrenset av **norske konsesjoner**, maksimalt tillatt biomasse, som
staten setter og som bare vokser gjennom trafikklyssystemet med inntil seks
prosent annethvert år i grønne områder. Det er en hardere skranke enn et verft,
fordi penger ikke kan løse den. Prisfoten passerer også: A 50,2, detrendert 64,5.

## MÅLT PÅ STÅENDE BIOMASSE PASSERTE DEN

Fiskeridirektoratet via `laks_biomasse.json`: 870 605 tonn desember 2021 mot
895 014 november 2026, altså **+0,56 prosent i året** sammensatt. Omregnet på
skalaen null prosent fryst og fem prosent varmt, der fem er segmentets eget tempo
før trafikklyssystemet kom i 2017, gir det **frysskår 88,7**. Begge føtter,
tilsynelatende.

Omregningen ble skrevet FØR tallet ble sett, så den kunne ikke tilpasses svaret.

## MÅLT PÅ SLAKTEVOLUM STRYKER DEN HELT

Norske anlegg slaktet rundt **1,4 millioner tonn** de første ni månedene av 2026,
høyeste siden statistikken startet i 2018, **opp elleve prosent** fra samme
periode i 2025 og tretti prosent over 2024 (Mattilsynet, gjengitt av
Salmonbusiness og Intrafish). Mowis egen Norge-serie: 1 334, 1 365, 1 534 og
1 585 tusen tonn for 2023 til 2026E, altså **+5,9 prosent i året**.

**Frysskåren blir 0,0.**

| Mål | Vekst | Frys |
| --- | --- | --- |
| Stående biomasse, sammensatt | +0,56 % | **88,8** |
| Stående biomasse, siste 12 mnd | +0,97 % | 80,6 |
| **Slaktevolum, mot 2025** | **+11,0 %** | **0,0** |
| Slaktevolum, Mowi-serien | +5,9 % | 0,0 |

## HVORFOR DE TO ER UENIGE, og det er hele poenget

**BIOMASSE ER EN BEHOLDNING. PRODUKSJON ER EN STRØM.** En flat beholdning med
raskere omløp gir voksende tilbud. Fisken dør mindre og vokser bedre: andelen
produksjonsfisk, altså skadet fisk, falt fra **20,4 prosent i 2024 til 8,5 i
2026**. Samme stående biomasse leverer da langt flere kilo i året.

Konsesjonstaket er ekte, men det begrenser biomassen, ikke produktiviteten. Og
produktiviteten er der veksten kom.

## REGELEN SOM FØLGER, OG SOM GJELDER HELE FELTET

**En frysmåling skal måle en STRØM, ikke en beholdning.**

- `capex` delt på `avskrivninger` er to strømmer. **Riktig bygget.**
- Brukt mot nybygg er en pris, som bærer markedets forventning om leveringsplass.
  **Greit.**
- Stående biomasse, lagerbeholdning, installert kapasitet og reserver i bakken er
  **BEHOLDNINGER, og må aldri brukes alene.**

Dette er samme feilklasse som jeg gjorde tidligere i dag med jernmalm, bare
motsatt vei: der undervurderte driftsmidler eiendelene fordi reservene er en
beholdning utenfor balansen.

Felle og dom er skrevet inn i `kontekst_tilbudsfrys.py` som `LAKS_PROEVD`, så
målingen ikke gjentas av en senere økt.

## STATUS ETTER DAGENS SØK

Prøvd og strøket: tørrbulk, tank, jernmalm, kull, gull, kobber, uran, aluminium,
olje, gass, urea, **laks**. Umålt: te, palmeolje, bly, nikkel, sink.
**Dypt vann står fortsatt alene**, med 0,54 og frys 100 mot prisfot 98,4.

### 26.12.2026 12:10, Claude Code (Syklusbord-økten)

**SØKET ETTER SEGMENTER MED BEGGE FØTTER ER NÅ KOMPLETT. SVARET ER DYPT VANN,
OG BARE DET.** Frodes bestilling: «Ja let videre».

## BDI LAGT INN SOM PRISFOT FOR TØRRBULK

Kamsarmax og Ultramax sto som **«ufullstendig»** og ble aldri vurdert, nettopp
segmentene Frode tjente pengene på i 2021. Årsaken: frys-foten er fersk til
2026-12, men TC-ratene i `shipping.json` **stopper 2023-04**.

BDI ligger i repoet med 501 månedsobservasjoner fra 1985-01. Den er NOMINELL, og
det var ingen liten sak: **nominelt gir dagens nivå rå persentil 10,2, deflatert
30,3.** Tjue persentilpoeng, altså forskjellen på «svært dyrt» og «øvre middel».

**Deflatoren er bordets egen**, utledet av `serier/priser_mnd.csv` som real delt
på nominell, og kontrollert til å være **identisk på tvers av kobber, aluminium,
tinn og gull til seks desimaler**. Én felles KPI, 803 punkter fra 1960. Ingen ny
kilde innført.

**Forbehold som står:** BDI er en indeks for tørrbulk som helhet, ikke det
enkelte skipets rate. For juli 2020 gir BDI rå persentil 71,7, mens Kamsarmax sin
egen ettårs-TC ga 100. Målene er uenige om hvor billig 2020 var, og BDI er det
mildeste. Begge passerer likevel 60, så foten virker.

## TØRRBULK I DAG ER DEN KOMPLETTE INVERSEN AV 2020

| Skip | Nå 2026-12 | 2020-snitt |
| --- | --- | --- |
| Kamsarmax | **1,077** | 0,798 |
| Ultramax | **1,096** | 0,788 |
| Suezmax | **1,609** | 0,840 |
| VLCC | **1,654** | 0,811 |

**Brukt tonnasje koster nå MER enn nybygg.** Det er det motsatte av en frys: ingen
får leveringsplass, så kjøpere byr opp eksisterende skip. Og prisfoten: BDI rå
30,3, detrendert 12,0, mot 71,7 og 37,5 i juli 2020. **Begge føttene har snudd.**
Handelen fra 2021 kan ikke gjentas i tørrbulk nå.

## SYSTEMATISK SØK: TI UDEKKEDE SEGMENTER PASSERTE PRISFOTEN

Jeg sjekket prisfoten for alle 34 segmenter først, siden bare de billige
fortjener en frysmåling. Ti udekkede passerte 60: oljeservice (98,4, men det ER
riggsegmentene), te 90,9, gass US 85,2, nikkel 79,2, WTI 74,7, urea 68,8, bly
66,4, laks 64,5, palmeolje 63,5, Brent 60,2.

Frysen ble målt for de tre med SEC-kurver:

| Segment | capex/avskr. | frys | prisfot | begge? |
| --- | --- | --- | --- | --- |
| **Dypt vann** | **0,54** | **100** | **98,4** | **JA** |
| Olje (WTI) | 0,97 | 53,7 | 74,7 | nei |
| Urea | 1,02 | 47,5 | 68,8 | nei |
| Gass US | 1,09 | 38,3 | 85,2 | nei |
| Uran | 0,82 | 72,5 | 28,1 | nei |

## TO FEIL I MINE EGNE MÅLINGER, BEGGE FANGET

**1. Oljefunnet var en artefakt.** Første kjøring ga olje 0,81, altså frysskår 74,
som ville passert. Men kurven manglet COP, EOG og DVN, **nettopp skiferselskapene
der investeringsdisiplinen er hele poenget**. Med EOG (1,30) og DVN (1,14) inne
blir kurven 0,97 og skåren 54. **Funnet forsvant.** Tallet målte bare de tre store
integrerte.

**2. Antero på 0,19 var galt.** Jeg valgte tagg etter flest år, og ved uavgjort
vant den som sto først i lista, som var den smaleste. For et skiferselskap er
`PaymentsToExploreAndDevelopOilAndGasProperties` (boring) det riktige målet, ikke
`PaymentsToAcquireOilAndGasProperty` (oppkjøp av eiendom). Rettet for hånd mot
SEC: capex 601, 781, 964, 615, 685 mot avskrivninger 742, 715, 747, 762, 750,
altså **0,98, ikke 0,19**. Gass-kurven går da fra 0,90 til 1,09 og skåren fra 62
til 38. **Også dette funnet forsvant.**

**IKKE MÅLBART:** nikkel og sink/bly. Vale fører capex under
`PaymentsForDevelopmentProjectExpenditure`, som stopper i 2021, og Teck har ingen
capex-tagg i det hele tatt. Begge er IFRS-rapportører. Laks, te, palmeolje og bly
har ingen SEC-kurv. Disse står altså umålt, ikke avkreftet.

Filer: `kontekst_tilbudsfrys.py` (`_bdi_fot`, BDI-fallback for tørrbulk).

### 26.12.2026 10:40, Claude Code (Syklusbord-økten)

**TO TESTER PÅ FRODES BESTILLING: «Test riggverdiene. Og test andre råvareaksjer
i kapitulasjon som feks btu, labrador, champion».**

## TEST 1: STIGER RIGGVERDIENE?

**FØRSTE FORSØK FORKASTET PÅ DATAKVALITET, ikke på tesen.**
`RevenueRemainingPerformanceObligation` ga Noble 97 musd i kontraktsreserve.
Selskapets egen lysbildeserie sier **6 700**. Taggen fanger en delmengde, trolig
mobiliseringsinntekt. Serien ble forkastet, og regelen står: **hver serie
kontrolleres mot et kjent offentlig tall før den brukes.**

Andre forsøk målte omsetning per rigg, som lot seg kontrollere: Transocean 2025
på 3 965 musd mot ventet 3 700 (+7,2 %), Noble 3 286 mot 3 000 (+9,5 %). Begge
innenfor 15 prosent, altså godkjent.

| Tick | 2022 | 2023 | 2024 | 2025 |
| --- | --- | --- | --- | --- |
| RIG | 38 | 42 | 52 | 58 |
| NE | 47 | 86 | 102 | 110 |
| SDRL | - | 77 | 67 | 73 |
| BORR | 14 | 25 | 33 | 33 |

Stigende, men **kraftig avtagende**: Noble fra +83 % til +18,6 % til +7,4 %,
Borr flat på +1,0 %.

**2026 AVGJØR, og der snur bildet.** Ni måneder mot ni måneder:

| Tick | 2025 | 2026 | |
| --- | --- | --- | --- |
| RIG | 2 922 | 2 984 | +2,1 % |
| NE | 2 521 | 2 234 | **-11,4 %** |
| SDRL | 816 | 961 | +17,8 % |
| **Sum** | **6 259** | **6 179** | **-1,28 %** |

**MITT FORHÅNDSREGISTRERTE KRITERIUM VAR DÅRLIG VALGT, og det skal stå.** Jeg
skrev «flertallet av selskapene», og 2 mot 1 gir formelt BESTÅTT. Men tellingen
veier Noble likt med Seadrill, og Noble er tre ganger større. **Aggregatet
FALLER 1,28 prosent.** Riktig lesning: riggverdiene stiger ikke nå, de har
flatet ut. Kriteriet burde vært skrevet på aggregatet.

## TEST 2: RÅVAREAKSJER I KAPITULASJON

**BORDET SVARER SELV, og det avviser begge Frodes kandidater.**

| Segment | A | Ad | D | capex/avskr. | frys | tilstand |
| --- | --- | --- | --- | --- | --- | --- |
| Jernmalm | 84,2 | 70,4 | 78,3 | **1,777** | **0,0** | billig, men tilbudet svarer |
| Kull | 23,2 | 66,6 | 24,9 | 1,011 | 48,6 | billig, men tilbudet svarer |
| Dypt vann | 46,3 | 98,4 | - | **0,54** | **100** | begge føtter |

**Jernmalm er billig uten frys.** Selskapene investerer 1,78 ganger
avskrivningene, altså bygger de hardt. Det er NØYAKTIG tinn-fellen: tinn lå
under tiendepersentilen i 182 sammenhengende måneder og ga **-9,3 %**.
Kapitulasjonen er ekte (D 78,3, D_aksjer 87,6), men den andre foten mangler, og
det var den foten som bar tørrbulk 2021.

**Kull er ikke engang billig på råpris**, A 23,2. Bare den detrenderte foten sier
66,6, som uansett er under terskelen på 80. BTU står altså på «ingen av delene».

**MÅLTE AKSJER** (gruver lagt til i feltet, med IFRS-støtte):

| Tick | Kurs | P/B | EV/PPE | PPE-del | Gjeld |
| --- | --- | --- | --- | --- | --- |
| BTU | 16,94 | **0,64** | 1,18 | 0,54 | 0,52 |
| VALE | 9,71 | 0,94 | 1,75 | 0,50 | 0,62 |
| RIO | 78,29 | 1,58 | 1,82 | 0,65 | 0,38 |

**TO FORBEHOLD SOM MÅ STÅ:**
1. **EV/PPE betyr ikke det samme for en gruve.** Reservene står ikke i balansen,
   så driftsmidler UNDERVURDERER eiendelene. Over 1,0 betyr ikke dyrt her. Eget
   flagg `gruve` og `ev_ppe_advarsel` i raden.
2. **Gruvene er forankret på 2025-12-31**, ikke 30.09.2026 som borerne, fordi
   driftsmidlene bare tagges årlig. Et år gammel balanse mot dagens kurs.

**LABRADOR OG CHAMPION KAN IKKE MÅLES HERFRA.** De rapporterer ikke til SEC.
Tickerne CIA og LIF der er **Citizens Inc og Life360**, altså helt andre
selskaper, så et oppslag ville gitt tall fra feil foretak. Bordets tilbudsfrys
har likevel Champions investeringer gjennom en annen kilde, så segmentet er
dekket selv om aksjen ikke er det. LIF.TO er dessuten et ROYALTY-selskap:
eiendelene er en eierandel i IOC og en bruttoroyalty, ikke fysiske anlegg, så
EV mot driftsmidler ville vært meningsløst for den uansett.

## EN REGRESJON JEG INNFØRTE OG RETTET

Første IFRS-forsøk **ødela de fungerende selskapene**: Transocean og Alcoa mistet
alle tall, og utvalget endret seg uten at noe var galt med dem. Årsaken: jeg
sammenlignet datoer FØR skjemafilteret, så en serie med fersk dato fra et skjema
som ikke godtas kunne vinne og stå tom etter filtrering. Nå filtreres hver serie
først, og bare filtrerte serier sammenlignes. De opprinnelige ti er tilbake med
identiske skår.

Også verdt å merke: Vale HAR us-gaap-tagger, men serien **stopper i 2012**.
Modulen hentet en fjorten år gammel balanse, og `MAKS_ALDER_DAGER` kastet den.
**Vakten gjorde jobben sin.** Løsningen var å hente IFRS i tillegg, ikke å myke
opp vakten.

Filer: `kontekst_aksjefrys.py` (`GRUVER`, `IFRS_NAVN`, syv gruver i `SELSKAP`).

### 26.12.2026 09:25, Claude Code (Syklusbord-økten)

**SEADRILL PINNET NED. TREFFET FORSVANT.** Frodes bestilling: «Pinn ned Seadrill»,
fordi hele det ene treffet i flåtetabellen hvilte på et tall jeg hadde anslått.

**KILDEN SOM AVGJORDE:** Seadrills egen tabell «Drilling units owned» i Item 1 i
årsrapporten for 2025, hentet direkte fra SEC.

| Klasse | Eide 31.12.2025 |
| --- | --- |
| Boreskip, rolig farvann | **10** |
| Semi, rolig farvann | 2 |
| Jackup, rolig farvann | 0 |
| Semi, harsk miljø | 2 |
| Jackup, harsk miljø | 1 |
| **Totalt eid** | **15** |

Navnelisten bekrefter rigg for rigg: West Carina, Jupiter, Neptune, Saturn,
Tellus, Auriga, Vela, Gemini, Polaris og Capella er de ti boreskipene; Sevan
Louisiana, West Eclipse, West Aquarius og West Phoenix er de fire semiene; West
Elara er jackupen. **De to forvaltede boreskipene for Sonangol står i en EGEN
tabell og er ikke eid**, så de er holdt utenfor.

**TO UAVHENGIGE KONTROLLER:**
1. 15 eide minus 3 stablede pluss 2 forvaltede er **14**, som er nøyaktig den
   markedsførte flåten investorpresentasjonen i februar 2026 oppgir. De to
   tellingene stemmer overens.
2. Tredjekvartalsrapporten levert 04.11.2026 er gjennomsøkt for salg, kjøp,
   skraping og avhending av enheter. **Ingen flåteendring i 2026.** Tabellen per
   31.12.2025 gjelder altså fortsatt på måledatoen 30.09.2026.

**JEG BOMMET MED ÉN, OG DET VAR NOK.** Jeg anslo 11 boreskip, fasiten er 10. I
tillegg skiller selskapet mellom semi i rolig farvann og harsk miljø, noe jeg
ikke gjorde. Det er en reell forskjell: en Nordsjø-semi går på premiumrater, en
Sevan-skrogsemi i Mexicogolfen gjør ikke det. Ny klasse `semi_rolig` på 100 til
200 mot 250 til 400 for harsk miljø.

**RESULTATET, og det velter konklusjonen fra i natt:**

| Tick | Enh | EV musd | Flåteverdi | EV/flåte | Lesning |
| --- | --- | --- | --- | --- | --- |
| SDRL | 15 | 3 544 | 3 057-4 572 | **0,78-1,16** | spenner over 1,0 |
| NE | 30 | 9 213 | 6 004-8 842 | 1,04-1,53 | over 1,0 |
| RIG | 68 | 18 197 | 10 947-15 706 | 1,16-1,66 | over 1,0 |
| BORR | 31 | 3 501 | 1 779-2 232 | 1,57-1,97 | over 1,0 |

**INGEN SELSKAPER I UNIVERSET ER KLART BILLIGE MOT EIENDELENES MARKEDSVERDI.**
Seadrill var det eneste kandidaten, og med riktig flåtetall spenner spennet over
1,0 i stedet for å ligge under. Følsomhetstesten fra i natt forutså nettopp
dette: den viste at treffet velter ved 8 til 10 boreskip, og fasiten ble 10.

Filer: `kontekst_aksjefrys.py` (`FLAATER["SDRL"]`, `semi_rolig`, `flaateverdi`).

### 26.12.2026 08:40, Claude Code (Syklusbord-økten)

**SAMMENSLÅTT TRANSOCEAN OG FLÅTEVERDI PÅ TVERS. SVARET GÅR IMOT TESEN.** Frodes
bestilling: «Bygg sammenslått estimat. Jeg er interessert i hva som reellt er
billig, ikke nødvendigvis hva regnskapstall sier», og «en liste med billige
selskaper basert på verdi av eiendeler er akkurat det jeg trenger».

**METODEN ER BEKREFTET MOT EN UAVHENGIG KILDE.** Ved closing-kursen 5,13, utledet
av Valaris sin siste handel delt på byttforholdet, regner `sammenslaatt()` EV til
**16 525 millioner dollar** mot selskapets egne **16 500** ved closing. **0,2
prosent avvik.** Aksjetall, gjeld og metode stemmer altså.

**DEN FØRSTE KONSEKVENSEN: 0,94 VAR FEIL.** Sammenslått er Transocean 2 175
millioner aksjer, ikke 1 117. Markedsverdi 10 396, nettogjeld 5 370, EV 15 766.
Mot bokførte driftsmidler på 14 497 gir det **1,26, ikke 0,94**. Den tilsynelatende
billigheten var utelukkende artefakten av aksjetall fra før fusjonen mot kurs fra
etter.

**FLÅTEN TIL TRANSAKSJONSPRIS, ikke bok.** 33 boreskip, 7 semier, 28 jackups, 68
enheter. Anslag per enhet forankret i transaksjonene: boreskip 230 til 330
(Deep Value Driller 300 arbeidsklar, DS-13 og DS-14 168,5 kaldstablet, skrap
20,5), semi 250 til 400 (svakeste anslag, ingen transaksjon funnet), jackup 57,4
til 72 (to Borr-handler, best underbygd).

| Tick | Enh | EV musd | Flåteverdi | EV/flåte | Sikkerhet |
| --- | --- | --- | --- | --- | --- |
| **SDRL** | 16 | 3 544 | 3 587-5 302 | **0,67-0,99** | svak |
| NE | 30 | 9 213 | 6 004-8 842 | 1,04-1,53 | middels |
| RIG | 68 | 18 197 | 10 947-15 706 | 1,16-1,66 | god |
| BORR | 31 | 3 501 | 1 779-2 232 | 1,57-1,97 | god |

**KONKLUSJONEN, og den er negativ: sektoren er ikke billig mot eiendelenes
markedsverdi.** Bare Seadrill ligger under 1,0, og **det treffet er ikke robust.**
Følsomhetstesten:

| Boreskip | Semi | EV/flåte | Lesning |
| --- | --- | --- | --- |
| 13 | 4 | 0,59-0,88 | under 1,0 |
| 11 | 4 | 0,67-0,99 | under 1,0 (mitt anslag) |
| 8 | 4 | 0,82-1,22 | spenner over |
| 8 | 2 | **1,01-1,48** | **over 1,0** |

Seadrill oppgir markedsført flåte 14, men to av de ti boreskipene er FORVALTEDE
og ikke eide, og tre enheter står stablet uten at fordelingen er oppgitt. Om de
eide boreskipene er 8 eller 13 avgjør om selskapet er billig, og det kunne jeg
ikke fastslå. **Treffet står og faller på det tallet.**

**HVA DETTE BETYR FOR FRODES EDGE, nøkternt.** I tørrbulk 2020 fikk han BÅDE en
rabatt på eiendelene, 0,78 brukt mot ny, OG rateoppgangen. Her finnes bare den
andre. Frysen i dypt vann er reell og lengre enn tørrbulks, men **markedet har
alt priset den inn**: EV ligger på eller over flåtens omsetningsverdi hos alle
utenom kanskje Seadrill. Oppsiden ligger derfor ikke i å kjøpe en rabatt som
ikke finnes, men i at flåteverdiene selv skal stige mot gjenanskaffelse, 230 til
330 i dag mot over 1 000 for nybygg. Det er en annen og tregere handel enn den
som ga 4,7 ganger.

Filer: `kontekst_aksjefrys.py` (`SAMMENSLAATT`, `sammenslaatt()`, `FLAATER`,
`flaateverdi()`).

### 26.12.2026 07:30, Claude Code (Syklusbord-økten)

**RUTINEN OPPDATERT, OG TO FEIL FUNNET SOM VILLE KNEKT UKESKJØRINGEN.** Frodes
bestilling: «Oppdater rutinen», og underveis «sjekk dine tall opp mot offentlige
artikler eller analyser».

**FEIL 1, EN KRASJ JEG SELV INNFØRTE.** `kilder`-oppslaget i `dashbord/bygg.py`
manglet `tilbudsfrys` og `aksjefrys`, selv om id-ene var lagt i `MARKED`. Da
ville `kilder[mid]` gitt **KeyError** på neste ukeskjøring, og bordet fått ingen
tall i det hele tatt. Jeg hadde bare prøvd `krav_marked` direkte, aldri hele
`bygg()`. Rettet, og kontrollert at ingen id i MARKED står uten oppslag.

**FEIL 2, ET STILLE FALLBACK PÅ GAMLE DATA.** `kjor` leser frysen fra lageret,
men `bygg` falt tilbake på den lokale `marked/tilbudsfrys.json` når lageret ikke
hadde den. Motprøven med tomt lager viste frysen **full** i stedet for tom.
Samme feilklasse som de blandede regnskapsperiodene. Fallbacket er nå stengt i
kjeden med `tillat_lokal=False`, og åpent bare for håndkjøring.

**KJEDEN.** Ingen GitHub-arbeidsflyt kjører `dashbord/bygg.py` eller noen
kontekstmodul; det gjør kjeden i `shadow_challenger.py`. Begge nye er lagt inn
der med `kjor(lager, note)`:
`... volpersentil -> tilbudsfrys -> aksjefrys -> handel -> ... -> dashbord/bygg`.
Rekkefølgen er prøvd med et falskt lager, ikke antatt.

**OG SÅ DET STORE FUNNET, fra kryssjekken mot offentlige kilder:**

**Transocean fullførte oppkjøpet av Valaris 1. desember 2026.** Byttforhold
15,235 Transocean-aksjer per Valaris-aksje, Valaris-eierne fikk 47 prosent.
Bevisene i innleveringene: Valaris leverte **Form 15-12G 11.12**, altså
avregistrering, og S-8 POS 01.12; Transocean leverte 8-K 01.12 og 8-A12G 02.12;
Valaris sine Form 4-er klumper seg på 01.12.

**Feltet mitt leste en frossen kurs som om den var dagens.** Valaris sto med
78,14 dollar, **24 dager gammel**, og ble rangert på fjerdeplass blant ti. Ny
vakt `MAKS_KURSALDER_DAGER = 5` kaster nå raden ut. Utvalget er ti uten Valaris.

**OG TRANSOCEAN-TALLET KAN IKKE ETTERPRØVES NÅ.** Balansen er per 30.09.2026 og
er Transocean alene, uten Valaris sine rigger. Aksjetallet 1 116 921 983 er fra
forsiden av tredjekvartalsrapporten levert 03.11, altså også før closing, mens
kursen er etter. Teller og nevner er to forskjellige selskaper. Kontrollert mot
SEC: mitt aksjetall stemmer eksakt, og **det er nettopp problemet**. Står som
`merknad` på raden. Ny balanse ventes i årsrapporten februar 2027.

**DEN EKSTERNE KONTROLLEN FRODE BA OM, og den er uenig med feltet:** Evercore
regnet i fusjonsdokumentet implisitt egenkapitalverdi per Transocean-aksje til
**4,25 til 5,39 dollar** på EV mot 2026-EBITDA og **3,18 til 4,21** på 2027.
Kursen 4,78 ligger **inne i** det første spennet og **over** det andre. På
inntjening er aksjen altså ikke billig, selv om den er billig mot bokførte
driftsmidler. De to målene er uenige, og det skal stå. Nettogjelden Evercore
bruker, 4 807 millioner, er mindre enn mine 6 115, fordi de teller rentebærende
gjeld og jeg teller alle forpliktelser. Det er to definisjoner, ikke et avvik.

Også funnet: Transocean tok **3 036 millioner dollar i nedskrivning i 2025**, som
forklarer fallet i driftsmidler fra 15 831 til 12 577. Boken er altså nedskrevet
nylig også her, bare uten friskstart.

**EN TREDJE, LITEN FEIL:** rerating-funksjonen skrev til nøkkelen `mangler` og
overskrev avnoteringsmeldingen, så feltet sa «bare 6 månedsbarer» i stedet for
«kursen er 24 dager gammel». Den viktigste beskjeden forsvant bak den minst
viktige. Egen nøkkel nå.

Filer: `kontekst_aksjefrys.py`, `kontekst_tilbudsfrys.py`, `shadow_challenger.py`,
`dashbord/bygg.py`, `notater/onsdagsrutine_prompt_2026-11-18.txt`.
**For Cowork: rutineteksten sier nå fjorten markedsposter, ikke ni.**

### 26.12.2026 06:25, Claude Code (Syklusbord-økten)

**UTVALGET BYGGET INN I FELTET, UTLEDET OG IKKE VALGT.** Frodes bestilling:
«Bygg feltet også», etter at de ti ble gitt i chatten.

**PRINSIPPET:** rekkefølgen skal utledes av målte tall, ellers lagrer feltet
bare en mening. Reglene står i `NIVAA_TEKST` og `_nivaa`, og grunnlaget er
Frodes egen edge, hans ord: «tålmodighet og risktoleranse når aksjen er
syklisk». Da er det **ventetidens lengde** som avgjør, ikke hvor billig aksjen
ser ut.

**NIVÅENE**, avgjort av målte verdier alene:

| Nivå | Regel |
| --- | --- |
| 1 | Segment fryst, ingen ny kapasitet bestilt, leveringstid over fire år |
| 2 | Samme segment, men aktivalett, så EV/PPE måler noe annet |
| 3 | Fryst på capex, men syklusen kortere enn fire år |
| 4 | Tilbudet svarer, verftene leverer |

`LEVERINGSTID_MND` er ny: dypt vann 60, grunt vann 30, landrigg 6, aluminium
36. `LANG_FRYS_MND` er satt til 48, fordi tørrbulk 2020 hadde to til tre år og
dypt vann i dag har fem. Grensen skiller dem.

**RESULTATET, og det reproduserte håndlista uavhengig:** 1. NE, 2. SDRL, 3. TDW,
4. VAL, 5. RIG, 6. OII, 7. HP, 8. PTEN, 9. CENX, 10. WFRD.

**TO FEIL I MIN EGEN METODE, funnet og rettet:**

1. **Plasseringssum ignorerer størrelse.** Første versjon summerte plasseringer,
   og da havnet Tidewater på tredjeplass fordi 0,02 lavere gjeldsandel enn Noble
   veide **like tungt** som at aksjen alt hadde gått 15 ganger mot Nobles 1,9. En
   plassering kjenner ikke forskjell på stort og smått. Nå skaleres hver
   størrelse til 0 til 1 innen nivået, så avstand teller. Noble og Seadrill står
   nå på 0,14 mot Tidewaters 1,00.
2. **Oppgangen måles i logaritme**, fordi 2 til 4 ganger bruker opp like mye av
   potensialet som 4 til 8. Uten log så alt under ti ganger likt ut ved siden av
   Tidewaters femten.

**«UNDER EGEN TOPP» ER FORKASTET SOM MÅL.** Det er ødelagt av omvendte splitter:
Tidewater sto 97 prosent under en topp på 2 286 dollar og Nabors 97 prosent under
2 461, begge rene artefakter, mens Tidewater **samtidig** hadde gått 15 ganger
fra bunnen. Ganger fra sykluslaven er det eneste av de to som tåler bruk. Samme
feil som kurspersentil, tredje gang den dukker opp i dette feltet.

**FORBEHOLD SOM STÅR I FILEN:** `skaar` skaleres per nivå og sammenlignes bare
innen ett nivå. Oceaneering står alene på nivå 2 og får derfor 0,00 uten at det
betyr noe. Valaris har bare seks månedsbarer hos Yahoo, trolig fordi papiret ble
byttet ved reorganiseringen, så oppgangen er ukjent og plasseres bakerst.

**VAKT:** `krav_marked` avviser nå manglende utvalg, hull i rangeringen og
ukjent nivå. Alle tre prøvd begge veier.

Filer: `kontekst_aksjefrys.py`, `dashbord/bygg.py`.

### 26.12.2026 05:40, Claude Code (Syklusbord-økten)

**VALARIS LAGT TIL, OG DEN AVDEKKET DEN GROVESTE FELLEN I FELTET.** Frodes
bestilling: «Gi meg de ti». Før jeg kunne navngi noen måtte to hull lukkes.

**HULL 1: Valaris manglet.** De fire store flyterborerne er Transocean, Valaris,
Noble og Seadrill. Uten Valaris var sammenligningen ufullstendig. SEC lister
selskapet under OTC-tickeren **VALWF**, ikke børstickeren VAL, så det trengs en
eksplisitt CIK-overstyring til 0000314808. Kursen hentes fortsatt på VAL.

**EN LATENT FEIL SOM VALARIS AVSLØRTE:** en ticker uten CIK fikk ingen
`tilstand`, og utvelgelsen leser `r["tilstand"]` på hver rad. Feltet krasjet med
KeyError. Det ville skjedd for enhver ticker SEC ikke kjenner. Nå gir den en
ufullstendig linje i stedet for å stanse hele feltet.

**HULL 2, OG DET ER DET ALVORLIGE: FRISKSTART-REGNSKAP.**

| | PPE 2020 | PPE 2021 |
| --- | --- | --- |
| **Valaris** | 10 960 | **891** |
| Transocean | 17 667 | 17 098 |

Valaris skrev driftsmidlene ned **92 prosent på ett år**. Det er ikke
avskrivning, det er friskstart etter chapter 11, som setter eiendelene til
markedsverdi **på bunnen av syklusen**. Transocean har null friskstart-tagger og
en jevn kurve fra 17 402 i 2017 til 12 577 i 2025: **selskapet er det eneste av
de store flyterborerne som aldri gikk konkurs.**

**Følgen: EV mot driftsmidler kan ikke sammenlignes over den grensen.**
Transoceans nevner er historisk kost gjennom tiår, Valaris sin er et bunnmål fra
2021. Det gjør Transocean kunstig billig og Valaris kunstig dyr, **bare av
regnskapshistorie**. Transoceans 0,94 og Valaris sine 3,15 er ikke samme tall.

Merket `bok_nullstilt` settes nå automatisk ved fall over 50 prosent i
årsserien. Det fanget SDRL 2019 (6 659 til 27), TDW 2017 (2 659 til 851) og VAL
2021 (10 960 til 898). **Det fanger IKKE Noble**, fordi serien dens begynner i
2021 på 1 479 mot 5 403 i dag, uten historikk før reorganiseringen. Fravær av
merket beviser altså ikke at boken står urørt.

**DETTE ER GRUNNEN TIL AT TRANSAKSJONENE VEIER TYNGRE ENN BOKFØRT VERDI.** Ingen
av bokverdiene er gjenanskaffelse. Brukt mot ny er det eneste direkte målet.

Filer: `kontekst_aksjefrys.py`. Tretten selskaper nå.

### 26.12.2026 05:05, Claude Code (Syklusbord-økten)

**FLERE RIGGSALG HENTET, OG DE DELTE TESEN I TO.** Frodes bestilling: «Hent
flere salg», etter at brukt mot ny hvilte på ett salg per segment.

**FUNNET SOM GÅR IMOT TESEN, og det er det viktigste:** jackup-ordreboken er
IKKE tom. Dalian Shipbuilding Offshore er tildelt to 400-fots jackups til
1,7722 milliarder yuan for CNPC Offshore Engineering, med levering desember
2026 og mai 2027. ARO Drilling bygger Kingdom 3 og Kingdom 4 ved IMI i
Saudi-Arabia, og det er kuttet stål i Kingdom 4. Markedsoversikter anslår 8 til
12 jackup-leveranser i året i 2026 og 2027. **Grunt vann skal derfor ikke leses
som dypt vann.** Et lavt forholdstall uten fryst tilbud er VLCC i april 2020:
forholdet var 0,85, raten 80 000 dollar dagen, og to år senere var den ned 72
prosent.

**DEN ANDRE RETTELSEN:** nybyggprisen for jackup var feil. Første versjon satte
200 til 250 millioner dollar fra udaterte sekundærkilder og fikk forholdet 0,29
til 0,36. Dalian-tildelingen er en faktisk pris, rundt 125 millioner per rigg.
Forholdet er altså **0,44 til 0,60, ikke 0,29 til 0,36.**

**DYPT VANN HOLDER, nå på tre transaksjoner i stedet for én:**

1. Deep Value Driller til Eldorado for **300 musd**, arbeidsklart 2014-skip,
   70 ved signering og 230 i tredje kvartal 2026. Saipems avtale på 272,5 falt.
2. Valaris DS-13 og DS-14 for **337 musd samlet**, altså 168,5 per skip, men
   kaldstablet. Reaktivering anslås til 40 til 50 musd i én kilde og 100 til
   150 i en annen, så alt inkludert 210 til 290 per skip. Samme spenn.
3. Gulvet: Noble resirkulerte to boreskip for **41 musd samlet**, 20,5 per
   skip. Transocean solgte Discoverer Luanda til resirkulering.

**OG GRUNNEN TIL AT TILBUDET IKKE KAN SVARE:** ingen boreskip bestilt siden
2014, ingen spekulativ nybyggordre i denne syklusen, ordreboken fra 2015 og 2016
levert innen 2019, minst fem års leveringstid. Regnestykket: et nybygg krever
dagrater over **720 000 dollar** med femårskontrakt, mens ultradypt vann ligger
på 480 000 til 550 000. Ratene må altså opp rundt 40 prosent, og så tar det fem
år. Lengre frys enn tørrbulk i 2020.

| Segment | Brukt mot ny | Tilbudet |
| --- | --- | --- |
| **Dypt vann** | **0,17 til 0,50** | ingen nye bestilt siden 2014 |
| Grunt vann | 0,44 til 0,60 | **svarer, verftene leverer** |
| Tørrbulk 2020 | 0,78 | fryst, ga 4,7 ganger |

**BORRS TALL ER PRIMÆRKILDE.** Begge jackup-transaksjonene er lest direkte fra
selskapets egne 6-K på sec.gov, ikke fra pressedekning: fem premium jackups fra
Noble for 360,0 musd samlet, avtalt desember 2025 og gjennomført januar 2026,
alle levert 2008 eller senere; og fem singaporske jackup-selskaper til
felleskontrollert BC Ventures for 287,0 musd, avtalt 23.03.2026 og gjennomført
29.07.2026. Selgerkreditten på Noble-handelen er 150 musd, ikke 237 som et
tidligere notat sa.

**BÅNDET ER NÅ BREDERE, og det er riktigere.** Med flere salg per segment går
det fra laveste brukte mot høyeste nybygg til høyeste brukte mot laveste. Ett
salg ga et falskt presist tall.

Filer: `kontekst_aksjefrys.py`. Også rettet utdatert «dekning»-ordlyd til EV mot
driftsmidler to steder.
**For Cowork: `tilbudet_svarer` er nytt i `marked/aksjefrys.json`. True betyr at
verftene leverer, og da skal ikke et lavt forholdstall leses som frys.**

### 26.12.2026 04:20, Claude Code (Syklusbord-økten)

**AKSJEFELTET BYGGET. SJU FEIL FUNNET OG RETTET UNDERVEIS.** Frodes bestilling:
«Bygg aksjefeltet», med «du kan bruke min adresse for å logge inn på sec» og
«pris på rigger kan du skrape fra nett», og til slutt «jobb videre helt til du
har tallene du trenger og stoler på at de er riktige».

**HVORFOR FELTET FINNES.** `kontekst_tilbudsfrys` måler frysen per SEGMENT. Men
Frode handlet aldri råvaren, han handlet aksjene: Star Bulk gikk 4,7 ganger mens
Kamsarmax-raten gikk 2,9. Feltet finner selskapene i de fryste segmentene og
måler hvor billig hvert av dem er mot sine egne eiendeler.

**DET VIKTIGSTE TALLET, og det er en verifisert transaksjon:** Deep Value
Driller, et syvendegenerasjons boreskip fra 2014, er solgt til Eldorado Drilling
for **300 millioner dollar**, mot nybygganslag på 600 til over 1 000. Altså
**0,30 til 0,50 av ny kapasitet, mot tørrbulks 0,78 i 2020**, og med fem års
leveringstid mot to til tre for skip. Frysen i dypt vann er dypere og lengre enn
den som ga Frode 4,7 ganger.

**RESULTATET, tolv selskaper, alle forankret 30.09.2026:**

| Tick | Segm | P/B | EV/PPE | PPE-del | Gjeldsdel |
| --- | --- | --- | --- | --- | --- |
| **RIG** | 100 | **0,63** | **0,94** | 0,81 | 0,55 |
| SDRL | 100 | 0,99 | 1,11 | 0,81 | 0,28 |
| BORR | 80 | 1,54 | 1,23 | 0,79 | 0,62 |
| NBR | 82 | 2,29 | 1,48 | 0,65 | 0,73 |
| NE | 100 | 1,56 | 1,67 | 0,77 | 0,30 |
| HP | 82 | 1,64 | 2,11 | 0,57 | 0,49 |
| PTEN | 82 | 1,36 | 2,43 | 0,47 | 0,36 |
| TDW | 100 | 2,53 | 2,93 | 0,57 | 0,26 |

Alcoa, Century, Weatherford og Oceaneering er merket AKTIVALETT og rangeres
ikke, se feil 7. Transocean er eneste treff.

**DE SJU FEILENE, i rekkefølge, fordi hver av dem ga tall som så riktige ut:**

1. **Kurspersentil på aksjer.** Første forsøk målte kursen mot egen historikk,
   som bordets A. Transocean og Nabors sto begge «97 prosent under topp», men
   det er omvendte splitter og utvanning. Tidewater sto «96 prosent under topp»
   samtidig som den hadde steget 15 ganger fra 2016. Forkastet helt.
2. **Blandede perioder.** Transocean fikk dekning 1,07 av driftsmidler per
   30.09.2026 og gjeld per **31.12.2016**, fordi koden tok siste verdi per felt.
   Et forholdstall av tall fra to tiår er ikke et forholdstall.
3. **Feil tag.** Borr fikk driftsmidler 2 millioner dollar mot en balanse på
   3 700, og gearing 1 256, fordi `PropertyPlantAndEquipmentNet` fanget
   kontorutstyr.
4. **Manglende gjeld lest som null gjeld**, som ville fått et belånt selskap
   til å se ubelånt ut. Nå nektes beregningen i stedet.
5. **Tag-fallback stoppet ved første tag med data**, ikke den med ferskest.
   Alcoa og Helmerich fører `StockholdersEquity` bare årlig og mistet derfor
   pris mot bok helt.
6. **Seks gjeldstagger som ikke betyr det samme.** Transocean fikk
   `LongTermDebtAndCapitalLeaseObligations`, Nabors `LongTermDebtNoncurrent`,
   Century `DebtLongtermAndShorttermCombinedAmount`. Weatherford kom ut
   tilsynelatende gjeldfritt, gearing 0,05, fordi tagen utelot kortsiktig gjeld.
   Nå regnes forpliktelser som eiendeler minus egenkapital, en
   regnskapsidentitet, for alle. Kryssjekket mot tagen: fem av seks stemmer på
   0,00 prosent.
7. **EV mot driftsmidler er ikke sammenlignbart mellom aktivatunge og
   aktivalette selskaper.** Oceaneering kom ut på 9,41 og Weatherford 7,21, men
   de er ikke dyre, de eier bare få eiendeler, 0,16 og 0,22 av balansen mot
   borernes 0,77 til 0,81. Merkes nå i stedet for å rangeres.

Og en åttende, i min egen kontroll: avviket mellom tagget og avledet
forpliktelse ble først målt som **største avvik over hele historikken**, og
rapporterte 196 prosent for Weatherford fra et gammelt restruktureringsår selv
om dagens tall stemmer. Et kontrolltall som måler feil sted er verre enn ingen
kontroll, fordi det sår tvil om riktige tall. Måles nå på forankringsdatoen.

**SEC-KONTAKTEN SKRIVES ALDRI INN.** Personvernhooken blokkerer kommandoer som
inneholder adressen, og peker selv på løsningen. Feltet leser `SEC_KONTAKT` fra
miljøet, ellers `SEC_UA` i `tilbud_b.py`, som er prosjektets egen.
`data.sec.gov` godtar generisk klientnavn, men `www.sec.gov` gjør det ikke.

**KONTROLLER:** `ast.parse` på begge filer. Transocean kontrollregnet for hånd:
1 117 millioner aksjer, EV 11 454, EV/PPE 0,94, alle datoer 30.09.2026.
`krav_marked('aksjefrys', …)` godkjenner filen og avviser et tall uten
forankring, prøvd begge veier. `tidskontroll.py --uten-nett`: 0 feil, og null
tidsmønstre i begge nye filer.

**SVAKHETEN SOM STÅR IGJEN:** bokført verdi er ikke gjenanskaffelse. Derfor står
transaksjonene øverst i feltet, hentet for hånd og dateret, og de oppdateres
ikke av seg selv. Nabors er merket `forpliktelser_usikre`, 17 prosent avvik
etter at minoritetene i samarbeidet med Saudi Aramco er tatt med.

Filer: `kontekst_aksjefrys.py` (ny), `dashbord/bygg.py`.
**For Cowork: rutinen må kjøre `py -X utf8 kontekst_aksjefrys.py` etter
`kontekst_tilbudsfrys.py` og før `dashbord/bygg.py`. Feltet leser segmentfrysen
fra `marked/tilbudsfrys.json`, så rekkefølgen betyr noe.**

### 26.12.2026 02:45, Claude Code (Syklusbord-økten)

**DETRENDERT PRISFOT LAGT INN I TILBUDSFRYS, OG DEN SNUDDE SVARET.** Frodes
beslutning: «Legg inn detrendert.» Prisfoten måles nå både rått, som bordets A,
og detrendert, som bordets Ad. Den høyeste av de to bærer, og `billig_kilde`
sier hvilken.

**DET ENDRET HVEM SOM VARSLES. Fra null treff til tre:**

| Linje | Fryst | Rå | Detr | Tilstand |
| --- | --- | --- | --- | --- |
| **Dypt vann (flytere)** | **100** | 46 | **98** | **begge føtter** |
| **Land** | 82 | 46 | **98** | **begge føtter** |
| **Grunt vann (jackups)** | 80 | 46 | **98** | **begge føtter** |
| Uran | 73 | 9 | 28 | fryst, men ikke billig |
| Aluminium | 63 | 49 | 16 | fryst, men ikke billig |
| Kull | 49 | 23 | 67 | billig, men tilbudet svarer |
| Jernmalm | 0 | 84 | 70 | billig, men tilbudet svarer |

Alle tre riggsegmentene bæres av den detrenderte foten alene. Årsaken er at
oljeservice-realprisen har steget 2,2 prosent i året siden 1985, så den rå
persentilen straffer serien for å ha vokst. Uten detrendering ble segmentet med
den dypeste tilbudsfrysen i hele utvalget, 0,54 i capex mot avskrivninger, ikke
varslet i det hele tatt.

**VERIFISERT MOT BORDET PÅ DESIMALEN.** Formelen er gjenskapt i ren Python,
siden feltet bare bruker standardbiblioteket, og kontrollert mot
`dashbord/data.json` for alle sju segmenter som har begge tall:

| Segment | Feltets rå | Bordets A | Feltets detr | Bordets Ad |
| --- | --- | --- | --- | --- |
| Uran | 8,6 | 8,6 | 28,1 | 28,1 |
| Aluminium | 48,8 | 48,8 | 15,8 | 15,8 |
| Kull | 23,2 | 23,2 | 66,6 | 66,6 |
| Gull | 2,0 | 2,0 | 5,6 | 5,6 |
| Jernmalm | 84,2 | 84,2 | 70,4 | 70,4 |
| Kobber | 8,6 | 8,6 | 7,6 | 7,6 |
| Oljeservice | 46,3 | 46,3 | 98,4 | 98,4 |

Det var ikke gratis. Første forsøk ga 0,2 poeng for høyt overalt, fordi
`expanding_pct` i `priser.py` teller **med punktet selv** (`<=`, ikke `<`).
Rettet, og da stemte alle fjorten tallene.

**ET BEVISST AVVIK FRA BORDET:** bunnsonen krever at BEGGE prisføtter er over
80. Feltet bruker den høyeste. Begrunnelsen står i filhodet: her er prisfoten
bare «står prisen lavt», mens tilbudsfoten gjør jobben med å skille en syklisk
bunn fra en varig billig råvare. Det står eksplisitt i `om`-teksten, så ingen
leser tallet som bordets flagg.

Filer: `kontekst_tilbudsfrys.py`.
**For Cowork: feltet varsler nå tre riggsegmenter. Det er kontekst, ikke et
flagg, og bæres av den detrenderte foten alene.**

### 26.12.2026 02:10, Claude Code (Syklusbord-økten)

**TILBUDSFRYS LAGT INN SOM KONTEKSTFELT I BORDET.** Frodes bestilling: «Legg
inn som vakt», og deretter «et eget felt i syklusbordet som varsler når et
shipping segment eller annen råvare beveger seg likt med mønsteret som ga
avkastning på tørrbulk i 21 og tank i 22».

**TO FØTTER, OG BEGGE MÅ STÅ OVER 60.** BILLIG: prisen eller raten lavt i sin
egen historikk. FRYST: ingen bygger ny kapasitet. Begge tall går 0 til 100 der
høyt betyr billig eller fryst, altså samme retning som bordets A, så feltet kan
leses ved siden av A uten å snu fortegn.

**TRE FAMILIER, SAMME TO FØTTER:**
- **skip** fryst fra brukt femåring delt på nybygg (`shipping.json`, ukentlig
  fra Fearnleys), billig fra ettårs timecharter mot egen historikk
- **metall** fryst fra investeringer delt på avskrivninger, femårssnitt
  (`b_capex.json`, samme tall som bordets B2), billig fra realprisens
  utvidende persentil
- **rigg** samme forhold for riggselskapene (`b_rigg.json`), billig fra
  oljeservice-prisen

**ANKRENE, altså slik mønsteret så ut da det betalte:** tørrbulk 2020 fryst 64
billig 100, tank 2022 fryst 96 billig 92.

**FØRSTE KJØRING, 13 linjer, INGEN TREFF:**

| Linje | Råtall | Fryst | Billig | Tilstand |
| --- | --- | --- | --- | --- |
| Dypt vann (flytere) | 0,54 | **100** | 46 | fryst, men ikke billig |
| Land | 0,75 | 82 | 46 | fryst, men ikke billig |
| Grunt vann | 0,76 | 80 | 46 | fryst, men ikke billig |
| Uran | 0,82 | 73 | 9 | fryst, men ikke billig |
| Aluminium | 0,90 | 63 | 49 | fryst, men ikke billig |
| Jernmalm | 1,78 | **0** | **85** | billig, men tilbudet svarer |
| Suezmax | 1,61 | 0 | 4 | ingen av delene |
| VLCC | 1,65 | 0 | 4 | ingen av delene |

Jernmalm er billig NETTOPP fordi tilbudet svarer: 1,78 i capex mot
avskrivninger er den høyeste i hele utvalget. Tank er speilbildet av 2022.
Kamsarmax og Ultramax står «ufullstendig» fordi bulkratene i `shipping.json`
slutter i 2023H1, og feltet nekter å kalle noe fryst uten fersk rate. Det er
med vilje: VLCC i april 2020 hadde lavt forholdstall mens raten sto i 80 000
dollar dagen, og falt 72 prosent.

**EN EKTE TIDSFEIL FUNNET OG RETTET I MIN EGEN SONDE.** `tidskontroll.py` gikk
fra 42 til 46 mulige tidsfeil etter gårsdagens arbeid. Søket viste at
`sonde_kjor_taalmodighet.py` skrev tidsstempelet i resultatfilen med
`dt.datetime.now()` uten tidssone, mot regel 5 i tid-i-finans. Rettet til
`dt.datetime.now(OSLO)` med `laget_tz`, sonden kjørt på nytt, og tallet gikk
til 45. De 45 som står igjen, er 18 eldre sonder, ingen av dem produksjon.
Feltet og `dashbord/bygg.py` har null treff.

**KONTROLLER:** `ast.parse` på begge filer OK. `krav_marked('tilbudsfrys', …)`
godkjenner filen, og avviser både ukjent tilstand og under 8 linjer, prøvd
begge veier. `tidskontroll.py --uten-nett`: ADVARSEL, 29 bestått, 0 feil, bare
den kjente advarselen.

Filer: `kontekst_tilbudsfrys.py` (ny), `dashbord/bygg.py` (MARKED, kommentar,
`krav_marked`, `STEMPEL_OPPDATERT`), `sonde_kjor_taalmodighet.py` (tidsfeil),
`sonder/taalmodighet.json`.
**For Cowork: feltet skriver `marked/tilbudsfrys.json`, som IKKE er sporet i
git, som resten av `marked/`. Rutinen må kjøre `py -X utf8
kontekst_tilbudsfrys.py` før `dashbord/bygg.py`, ellers avvises bordet på at
feltet mangler.**

Etterslep samme natt: `marked/` er nå lagt i `.gitignore`, slik `data_privat/`
alt lå. Mappen er generert utdata og har aldri vært sporet, og utelatelsen
gjøres eksplisitt fordi `marked/alu_tilbud` holder private IAI-data og dette
repoet er offentlig.

### 26.12.2026 01:30, Claude Code (Syklusbord-økten)

**TØRRBULKMØNSTERET FRA 2020 DEFINERT OG TESTET. DEN NAIVE VERSJONEN FALT, DEN
EKTE MEKANISMEN HOLDT.** Frodes bestilling: definer mønsteret han handlet i
2020 og 2021 som en algoritme, og test om noe viser samme mønster nå. Han ga
fritak fra bordets A/B/C/D og pekte selv på Golden Ocean og Star Bulk.

**HVA MØNSTERET FAKTISK VAR, målt i `shipping.json` før noe ble definert:**

| Kvartal | Kamsarmax TC1Y | Brukt femåring / nybygg |
| --- | --- | --- |
| 2020K2 | 9 750 | 0,79 |
| 2020K3 | 11 500 | 0,78 |
| 2021K2 | 23 000 | 0,90 |
| 2021K3 | 28 000 | 0,93 |

Raten ble **2,9 ganger** høyere. SBLK gikk fra 5,09 til 24,04 dollar, altså
**4,7 ganger**, GNK 4,3 og DSX 4,2. Driftsgearingen forsterket rateutslaget
med rundt 1,5 ganger. Det er den tredje foten i mønsteret.

**TEST ÉN, TÅLMODIGHETSPÅSTANDEN: FALT PÅ EGET KRITERIUM.** Ny sonde
`sonde_kjor_taalmodighet.py`, 18 råvarer, realpriser 1960 til 2026, utvidende
persentil med minst 120 måneders historikk. Median realavkastning 24 måneder
fram:

| Gruppe | Måneder | Median 24m |
| --- | --- | --- |
| Alle måneder (kontroll) | 6 638 | −2,1 % |
| **BILLIG, persentil ≤ 10** | 1 203 | **+16,7 %** |
| BASE, ≤ 20 i 24 av 30 mnd | 1 052 | +7,5 % |
| BEGGE, billig nå og lenge | 707 | +12,9 % |

K1 krevde at BEGGE skulle ligge minst 5 prosentpoeng over BILLIG. Den ligger
3,8 **under**. Varigheten tilfører ingenting; den fortynner. K2 til K5 bestod
alle, men K1 var skrevet som det avgjørende, og det står.

Det drepende enkelteksempelet: **tinn lå under tiendepersentilen i 182
sammenhengende måneder**, fra november 1987 til november 2003, og ga −9,3 %.
Tålmodighet alene er ikke en kant, det er slik man dør.

**TEST TO, TILBUDSFRYSEN: HOLDT.** 134 par av forholdstall og rateendring 24
måneder fram, fire skipstyper:

| Brukt/nybygg | n | Median rate 24m fram | Andel opp |
| --- | --- | --- | --- |
| **under 0,80** | 61 | **+52 %** | **95 %** |
| 0,80 til 0,95 | 59 | +40 % | 66 % |
| 0,95 til 1,05 | 14 | +64 % | 86 % |

Men med ett lærerikt unntak: **VLCC i april 2020** hadde forholdstall 0,85 mens
raten sto i 80 000 dollar dagen, fordi skipene ble brukt som flytende lager.
Den falt 72 prosent. Signalet krever derfor **begge** føtter: lavt forholdstall
OG lav rate. Forholdstallet alene er ikke nok.

**ALGORITMEN, SLIK DEN FAKTISK SKAL SKRIVES.** Ikke «billig lenge», men:
1. Raten eller prisen i nedre del av sin egen historikk, ikke på en topp.
2. **Brukt kapasitet billigere enn ny kapasitet.** Det er årsaken, ikke et
   symptom: ingen bestiller nytt, så tilbudet kan ikke svare på to til tre år.
3. En børsnotert operatør med driftsgearing mot den raten.

**SCREENEN NÅ: INGENTING UTLØSER.**

- **Shipping:** alle forholdstall ligger 1,00 til 1,58. VLCC 1,58 og Suezmax
  1,44 betyr at en femåring koster **mer** enn en nybygg, altså det motsatte
  ytterpunktet.
- **Tankratene står i alle tiders topp:** VLCC 170 000 og Suezmax 132 500 mot
  22 500 og 15 200 i 2022. Den handelen har alt gått, og den var større enn
  tørrbulk i 2021.
- **Tørrbulkaksjene er nær topp:** SBLK 88 prosent av alltidtopp, HSHP 98,
  EGLE 96.
- **Råvarer:** ingen utløser begge føtter. Nærmest er Henry Hub (persentil 14,
  base 24 av 30 måneder, men 1,87 ganger over laveste notering noensinne) og
  jernmalm (persentil 15, men base bare 4 måneder).

Sonden endrer ingenting på bordet.

Filer: `sonde_kjor_taalmodighet.py` (ny), `sonder/taalmodighet.json` (ny),
`sonder_ferdige.txt`, `notater/LOGG.md`.
**For Cowork: forholdstallet brukt/nybygg fra `shipping.json` er det eneste
leddet som bestod testen. Det hentes alt ukentlig fra Fearnleys.**

### 26.12.2026 00:25, Claude Code (Syklusbord-økten)

**TIDFESTINGEN LIGGER NÅ SOM EGET KORT PÅ HVER FANE.** Frodes bestilling: «Legg
inn gap-tallet.» Kortet heter «Hvor mye av signalet rekker du?» og svarer på
det ene spørsmålet datokontrollen reiste: signalet måles om natten, men kjøpet
skjer i åpningen, så hvor mye er alt priset inn da?

**Tallene er FROSNE konstanter, ikke noe som regnes på nytt hver kjøring.**
`TIDFESTING` i `dram_dashbord.py`, målt 25.12.2026, med dato i feltet. Samme
behandling som `i_utvalget`: en frossen måling med dato kan etterprøves, en som
drifter kan det ikke. Skal de oppdateres, kjøres sonden på nytt og tallene
settes inn for hånd. Det står i kommentaren over tabellen.

Kortet viser én linje per vindu, med en kolonne for om regelen **kan** handle
det, og tre ting som slår ut av seg selv:

- Overskriften sier hvor stor andel åpningen tar, og merket sier «økten er
  størst» (grønt) eller «åpningen er størst» (grått).
- Er samvariasjonen med forrige dags økt størst, altså det utbyttefeilen så ut
  som, merkes den raden rød og teksten sier det uttrykkelig.
- Tjener den umulige dagen før mer enn regelens egen dag, står det «Her tjener
  den umulige dagen mer enn regelens egen, og det er et varsel.» Det slår ut på
  NHY.OL mot CME-aluminium (+0,520 mot +0,326) og på TGS (+0,147 mot +0,023).

Tegnet i nettleser på alle åtte fanene, ingen feil i konsollen. AQ.ST viser 32
prosent tatt i åpningen og grønt merke, TGS 79 prosent, NHY.OL 73 prosent.

**Utbyttefanen har ingen tidfesting, med vilje:** handelen der går motsatt vei,
sluttauksjon til åpningsauksjon, så vinduene finnes ikke. Den har sin egen
datovakt fra i går.

**Rettet samtidig:** utbyttefanen sa fortsatt «290 hendelser, 81 prosent av
utbyttet» i kortet «Hva dette er». Nå står det 213 hendelser og rundt 85
prosent, med en setning om at 2021 til 2024 er holdt utenfor.

Dokumentet er 242 kB av 256 KiB, 92 prosent. Kortet kostet 1,8 kB.
Siden er oppdatert til `1798202231-200f`, databasen til versjon 54.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`notater/LOGG.md`.
**For Cowork: hver regelfane har nå et felt `tidfesting` i blokken, med
korr_gap, korr_okt, korr_m1, korr_p1, netto_0, netto_m1 og netto_p1.**

### 25.12.2026 23:55, Claude Code (Syklusbord-økten)

**DATOKONTROLL AV ALLE SEKS REGLENE ETTER UTBYTTEFEILEN. INGEN HAR SAMME FEIL,
MEN ÉN TING GJELDER NESTEN ALLE.** Frodes bestilling: «Kontroller de andre
reglene.» Ny sonde `sonde_kjor_datokontroll_regler.py`, kriterier skrevet før
kjøring, resultat i `sonder/datokontroll_regler.json`.

Et nattsignal har ingen bevaringslov slik et utbytte har, så spørsmålet ble
stilt i to deler: **hvor ligger samvariasjonen i tid**, målt mot fire vinduer i
papiret, og **placebo-forskyvning** av handelsdagen til −2, −1, 0, +1 og +2.

**FUNN ÉN: ingen regel er feildatert slik utbyttefangsten var.** Ingen av dem
har avkastningen på forrige dags økt, altså før signalvinduet åpner.

**FUNN TO: åpningen tar mesteparten av signalet i fem av seks regler.**
Korrelasjon mot gapet (lukk til åpning, som regelen IKKE kan handle) mot
korrelasjon mot økten (åpning til lukk, som den handler):

| Regel | Gapet | Økten | Forhold |
| --- | --- | --- | --- |
| DRAM.DE (perp) | 0,755 | 0,148 | 5,1x |
| NHY.OL (CME-alu) | 0,464 | 0,173 | 2,7x |
| NOD.OL (perp) | 0,405 | 0,104 | 3,9x |
| NHY.OL (Shanghai) | 0,306 | 0,165 | 1,9x |
| TGS.OL (Brent) | 0,152 | 0,040 | 3,8x |
| **AQ.ST (perp)** | **0,152** | **0,322** | **0,5x** |

Dette er ikke en feil: reglene handler åpning til lukk med vilje. Men det sier
hva de er. Signalet er stort sett alt priset inn når børsen åpner, og regelen
høster en rest. Det forklarer hvorfor marginene er tynne.

**AQ.ST er det eneste unntaket, og det er økonomisk sammenhengende.** Papiret
er en svensk mellomstor aksje, og åpningsauksjonen priser ikke nattbevegelsen
fullt ut. Forskyvningen er ren: 72,5 % treff og +0,811 % (t = +3,57) på dag 0,
mot +0,134 % på dag −1 og −0,086 % på dag +1.

**FUNN TRE: Shanghai-regelen består, og er den best etterprøvde på bordet.**
482 handler, en skarp topp nøyaktig på dag 0:

| Skift | Handler | Treff | Netto | t |
| --- | --- | --- | --- | --- |
| −2 | 481 | 42,8 % | −0,292 % | −3,14 |
| −1 | 481 | 51,1 % | +0,152 % | +1,60 |
| **0** | **482** | **61,4 %** | **+0,551 %** | **+5,88** |
| +1 | 481 | 47,4 % | −0,003 % | −0,03 |
| +2 | 481 | 48,9 % | +0,017 % | +0,19 |

**FUNN FIRE: TGS er den svake, og sonden var først for hard mot den.** Sonden
dømte den FEILDATERT, men den dommen hvilte på 134 handler fra hele historikken,
og regelen gjelder bare etter 07.12.2026, da amerikanske børser gikk til
23/5-handel. Det står i koden fra før. Det reelle bildet:

- Brent-signalet utløses på **91 % av dagene** (134 av 148). Det er knapt et
  filter.
- Korrelasjon mot økten regelen handler: **0,040**. Praktisk talt null.
- Over hele historikken tjener en umulig dag −1 mer enn dag 0: +0,147 % mot
  +0,023 %. Bare lange: +0,326 % mot +0,132 %.
- I perioden regelen faktisk gjelder for er det **12 handler**: +0,307 % på dag
  0 mot +0,133 % på dag −1. Riktig retning, men ingen bevisverdi.

Regelen er altså ikke feildatert, den er **ikke målbar ennå, og den lengre
historikken taler mot den**. Koden sa selv at den «bygger paa svaert faa
handler» og at sammenhengen med TGS var svak før 23/5.

**FUNN FEM: fire av seks regler har for få handler til at kontrollen avgjør
noe.** DRAM.DE 43, NOD.OL 51, AQ.ST 51, NHY.OL (CME) 30. Terskelen i sonden var
60. Det er ikke en innvending mot reglene, det er grunnen til at kravet om 30
nye handler finnes.

Verken reglene eller bordet er endret av sonden. Det er Frodes valg.

Filer: `sonde_kjor_datokontroll_regler.py` (ny), `sonder/datokontroll_regler.json`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`.

### 25.12.2026 23:10, Claude Code (Syklusbord-økten)

**ÅRENE 2021 TIL 2024 I UTBYTTESTUDIEN ER BOKFØRINGSFEIL. RUNDE FIRE VAR FOR
HØY, OG TALLENE PÅ FANEN ER RETTET.** Frode spurte om CAGR siste fire år. Svaret
var 89 prosent, og det er ikke en utbyttefangst. 2023 ga +231 prosent på 20
netter, og YAR gikk ex et utbytte på 14,55 prosent og åpnet 0,48 prosent **opp**.

**Kontrollen som skulle vært gjort i runde én.** For hver hendelse ble det målt
hvor mye av utbyttet kursen faktisk gir fra seg, og **på hvilken dag**. Median
rho, altså andelen av utbyttet:

| Periode | Cum-dagen | Natten inn i ex | Ex-dagen | De tre til sammen |
| --- | --- | --- | --- | --- |
| 2000-2020 | −0,01 | **0,82** | 0,07 | 0,93 |
| **2021-2024** | **0,84** | **−0,06** | 0,16 | 0,98 |
| 2025-2026 | −0,03 | **0,87** | 0,17 | 1,01 |

Største fall lå på cum-dagen i **74 prosent** av hendelsene i 2021-2024, mot 6
og 2 prosent i de andre periodene. Utbyttet trekkes fra fullt ut i alle tre
periodene (0,93, 0,98, 1,01), bare på **ulik dag**. I 2021-2024 er
utbyttedatoen systematisk **en dag for sein**, hos Yahoo og hos stockanalysis.
Kjøpet skjedde da etter at fallet var tatt, og utbyttet ble kreditert likevel.

**Hvorfor ingen av de fire rundene fant det.** Runde to målte faktisk dette og
**feilet** på det: median rho 0,49, bare 27,2 prosent med største fall på dag
null. Konklusjonen «nei» var riktig. Runde fire verifiserte 419 av 420 datoer
mot stockanalysis og passerte, men den sjekket at **de to kildene er enige om
datoen**, ikke at kursen faller på den dagen. Begge kildene er like seine.
K4-stabilitetskravet fjernet 2020-2023, ikke 2021-2024, så ett korrupt år ble
igjen og kravet passerte.

**HVA SOM STÅR IGJEN, OG DET ER FORTSATT ET FUNN.** De to rene blokkene er
uavhengige og stemmer med hverandre: 2000-2020 ga +1,12 prosent over 155
handler, 2025-2026 ga +0,86 prosent over 58. Samlet 213 handler, snitt +1,05
prosent, median +0,60 prosent, treff 75,6 prosent, t = 8,25. Fratrekk for
papirets vanlige natt endrer lite (+1,01), og uten beste handel står +1,02.
Mekanismen er at kursen bare faller rundt 85 prosent av utbyttet.

**Svaret på spørsmålet, 100 000 kr i hver av de tre høyeste per kjøpsdag:**

| Periode | Handler | Resultat | Per handel | Per år på kapitalen ute |
| --- | --- | --- | --- | --- |
| 2023-2026 som først målt | 108 | +287 668 kr | +2,66 % | 25,0 % |
| **2025-2026, rene år** | 58 | **+50 105 kr** | **+0,86 %** | **11,8 %** |
| 2000-2020, rene år | 155 | +174 144 kr | +1,12 % | 2,2 % |

De 2,2 prosentene i den lange perioden skyldes få handler, 7 i året mot 29 nå,
så kapitalen sto stille. Framover, på dagens takt: 29 handler x 100 000 kr x
1,05 prosent = **rundt 30 500 kr i året**, altså 15 prosent på 200 000 kr avsatt,
før skatt. Maks 200 000 kr ute samtidig.

**NY DATOVAKT I KODEN, så feilen ikke kan komme tilbake usett.** Hver
gjennomført handel måler nå selv `rho` (andelen natten tok) og `rho_cum`
(andelen cum-dagen tok), og settes som `dato_mistenkt` når fallet ligger på
cum-dagen. `teller.dato_mistenkt` teller dem, og fanen viser en rød advarsel om
tallet ikke er null. Testet med en kunstig mistenkt handel: varselet tegner.

Siden er oppdatert til `1798200066-67d7`, databasen til versjon 53.

Filer: `utbyttevakt.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`notater/LOGG.md`.
**For Cowork: tallene for utbytteregelen er halvert. Bruk +1,05 prosent snitt
eller +0,60 prosent median, ALDRI +2,04 prosent. Årene 2021-2024 skal ikke
legges inn igjen.**

### 25.12.2026 21:40, Claude Code (Syklusbord-økten)

**UTBYTTEFANE I NATTSIGNALER, SJUENDE REGEL.** Frodes bestilling: «Lag
vaktliste», «Legg vaktliste som et eget signal i nattest», «Legg store utbytter
som egen fane som også tracker avkastning på samme måte som andre faner».

**Ny fil `utbyttevakt.py`.** Bare standardbiblioteket, som samleren krever.
Henter kommende ex-datoer fra stockanalysis.com for de 37 likvide papirene,
regner utbytteprosent mot siste lukk, og finner kjøpsdagen.

**Egen børskalender, testet mot fasit.** Kjøpet skjer siste handelsdag FØR
ex-dato, og `_forrige_handelsdag` i samleren hopper bare over helg. Rundt påske
og 17. mai gir det feil dag. Kalenderen med påskeregning ble kjørt mot 6841
faktiske handelsdager fra kursene selv, 2000 til 2026:

| Kontroll | Antall |
| --- | --- |
| kalenderen sa stengt, børsen var åpen | 15 |
| **kalenderen sa åpen, børsen var stengt** | **0** |

Null i den retningen som betyr noe for kjøpsdagen. De 15 ligger i 2005, 2006 og
skjærtorsdag 2017, og er **utfyllingsrader hos Yahoo, ikke handel**:
skjærtorsdag 2017 hadde 120 papirer med åpning = slutt = forrige slutt og null
med ekte bevegelse. Langfredag 2026 har ingen rader i det hele tatt. Prøve:
PUBLI med ex-dato 30.03.2027 får kjøpsdag 24.03.2027, fordi 25., 26. og 29.
mars er stengt. Den naive logikken ville gitt 29. mars, tre handelsdager feil.

**Registreringen, som de andre reglene:** `start` 25.12.2026, krav 30 handler,
kostnad 0,073 % tur-retur (Nordnet Gold Norden). Filtrene er utbytte mellom 3 og
15 % av kursen og bare den likvide halvparten, median daglig spenn under 3,05 %.
`i_utvalget` er målt på nøyaktig denne snittflaten, 290 handler over 27 år og 31
papirer: treff 81,0 %, netto +2,04 %, median +1,04 %, uten beste handel +2,00 %,
og +1,89 % når papirets egen vanlige nattbevegelse trekkes fra. Per periode:
2000-2019 +1,13 %, 2020-2024 +4,51 %, 2025-2026 +0,86 %.

**Tre ting som måtte løses, og som er verdt å vite:**

1. *Telleverket må huske.* stockanalysis gir bare de 20 siste utbyttene per
   papir, så en gjennomført handel **faller ut av kilden** etter hvert. Uten
   hukommelse ville telleverket gått bakover av seg selv. Handlene huskes
   derfor med nøkkel papir + ex-dato, som `husk()` gjør for dagsradene, og en
   husket handel skrives aldri om. Testet: bygget på nytt med et univers uten
   de papirene, og alle fem handlene besto.
2. *Dokumentgrensen.* Dokumentet var 92 % fullt (240 kB av 256 KiB) da fanen
   kom. Vakten lagrer derfor bare hendelser framover, maks 25 som passerer og
   5 som ikke gjør det, og maks 60 gjennomførte handler. Fullt gir det ca
   14,5 kB mot 26,9 kB ledig.
3. *Fanen feiler mykt, motsatt av de andre.* Svarer kilden ikke, får blokken
   feltet `feil` og resten av dokumentet skrives som vanlig. Det er med vilje:
   vakten er en **kalender**, ikke en måling simuleringene henger på.

**Henting to ganger om dagen.** `MAKS_ALDER_TIMER` er 8, så 07:30 henter, 08:45
og 08:55 gjenbruker, og 17:45 henter på nytt. Den siste er poenget: en handel
gjort i går 16:20 og lukket i dag 09:00 blir først gjennomført når Yahoo har
dagens åpning, og skal inn i telleverket samme kveld.

**Siden:** `dashbord/dram.html` har ny `utbytteFane()` med egen tegning, fordi
blokken verken har kurs, graf eller renters rente, og simuleringen har annen
form. Testet i nettleser: fanen tegner, ingen feil i konsollen.

**Rutinetekstene 08:45, 08:55 og 17:45** er oppdatert: sju blokker, nytt
sjekkpunkt, egen rapporteringslinje, og en uttrykkelig beskjed om at **tom
vaktliste er normalt og aldri skal meldes som feil.** 07:30 står urørt:
`tidlig_varsel.py` leser bare direktesignaler, og et live-søk på 37 sider ville
tatt minutter.

**TILSTANDEN NÅ: vaktlisten er tom.** Bare tre annonserte ex-datoer i hele det
likvide universet, og ingen over 3 %. Det er normalt: de store årlige utbyttene
på Oslo Børs annonseres i februar og mars, med ex-dato i april og mai. Fanen
står på 0 av 30 og fylles først til våren.

**Stikkprøve som er verdt å merke seg:** de fem store hendelsene i 2026 i de
største navnene (GJF, DNB, ORK, TEL to ganger) ga netto +1,29, +0,41, +0,35,
−0,50 og +0,25 %, altså **+0,36 % i snitt**, ikke 2 %. Det stemmer med at
effekten har krympet, og med at medianen er det realistiske tallet.

Tidskontrollen: ADVARSEL, 29 bestått, 0 feil, bare den kjente advarselen om
eldre sonder. Ingen ny tidsfeil.

Filer: `utbyttevakt.py` (ny), `dram_dashbord.py`, `dashbord/dram.html`,
`dashbord/dram_data.json`, `notater/rutiner/nattsignaler_{0845,0855,1745}.txt`,
`notater/vaktliste_utbytte.md` (ny), `notater/LOGG.md`.
**PUBLISERT 25.12.2026 21:55.** Artifacten er oppdatert til versjon
`1798198788-9d73`, og tallene er skrevet til databasen som versjon 52. Samleren
ble kjørt med morgenrutinens dokument (versjon 51, laget 08:46) som hukommelse,
slik rutinene gjør, så ingen telleverk gikk bakover: `dram` sto på 5 i
databasen mot 4 i min egen lokale kjøring, og 5 er bevart. Alle fire vinduene
var `ferdig`, og 1. juledag er børsen stengt, så ingen økt pågikk.
**For Cowork: Nattsignaler har SJU blokker nå, ikke seks. 17:45-rutinen vil
lese mitt dokument fra 12:40 som «morgenens», og det er riktig for signalene,
siden alle vinduene lukket senest 09:00.**

### 25.12.2026 19:10, Claude Code (Syklusbord-økten)

**UTBYTTEFANGST, RUNDE FIRE: EX-DATOENE ER VERIFISERT, OG SVARET FRA RUNDE TO
OG TRE VAR FEIL.** Frodes bestilling: «Prøv med ekte ex-datoer».

**V1, uavhengig kilde.** stockanalysis.com oppgir ex-dato, registreringsdato og
betalingsdato hver for seg. 30 papirer, 420 ekte ex-datoer kontrollert mot
Yahoo: **419 funnet med null dagers avvik, 99,8 %.** Eneste avvik er én dato i
AKER.OL. Yahoos utbyttedatoer for Oslo Børs er altså riktige.

**TO FEIL I MITT EGET ARBEID, BEGGE MINE:**

1. *Runde to blamet kilden på grunnlag av en diagnose som selv var feil.* Jeg
   utledet ex-datoen fra steg i `adjclose/close` og fant 1 til 3 dagers avvik.
   Det var min indeksering som bommet, ikke Yahoo: justeringen ligger på alle
   dager FØR ex-datoen, så steget viser seg på siste dag før. Da jeg kjørte V1
   første gang, ga den 0 av 420 treff, fordi mellomlageret har `Timestamp` og
   fasiten `date`. Kontrollen stoppet sonden i stedet for å gi feil svar, som
   den skal, og rettelsen ga 99,8 %.
2. *Lavt fallforhold rho er støy, ikke datafeil.* rho = −gap/y har y i
   nevneren. BWO betaler 1,5 % kvartalsvis mens nattstøyen i en shippingaksje
   er 2 til 3 %. Median rho nær 0 betyr da ingenting om datakvalitet. De 13
   papirene runde tre valgte på «riktig» rho, var i hovedsak de som betaler
   store årlige utbytter. **Rettelse til runde tre: jeg skrev at det utvalget
   var konservativt fordi R = y × (1 − rho). Det holder bare ved lik y. Utvalget
   traff også papirer med stor y, som trekker R opp, så det var ikke entydig
   konservativt slik jeg påstod.**

**RUNDE FIRE, `sonde_kjor_utbyttefangst4.py`.** Hele materialet, Frodes
15-prosentfilter beholdt, pluss `MIN_Y` = 1 % (kjent før handelen, siden
utbyttet er annonsert; under 1 % kan handelen ikke i teorien betale 0,20 % i
kostnader). 1056 hendelser, 71 papirer, 27 år. Nytt kriterium skrevet før
kjøring, som runde tre manglet:

> **K4 STABILITET.** Selv når det BESTE sammenhengende fireårsvinduet fjernes,
> skal netto være positiv med nedre 95 % over null.

Runde tre krevde bare at 60 % av årene var positive. Det fanger ikke en effekt
konsentrert i én episode, fordi mange små positive år teller likt med få store.

| Kriterium | Resultat |
| --- | --- |
| V1 datoer | BESTOD, 99,8 % |
| K1 utvalg | BESTOD |
| K2 kontroll mot vanlige netter | BESTOD, 1,574 % mot nullterskel 0,089 % |
| K3 kostnader | BESTOD, 1,374 % (95 % 1,229 til 1,534) |
| **K4 stabilitet** | **BESTOD**, uten 2020-2023: 0,86 % (0,69 til 1,02) |
| K5 nyere tid | BESTOD |

Positiv i 26 av 27 år. Effekten skalerer monotont med utbyttets størrelse, slik
teorien tilsier, som er en sterk intern konsistenssjekk: 1-2 % utbytte gir
0,60 %, 3-5 % gir 1,58 %, 8-15 % gir 4,79 %.

**MEN EFFEKTEN HAR KRYMPET KRAFTIG:**

| Periode | n | Netto 0,20 % | 95 % bånd |
| --- | --- | --- | --- |
| 2000 til 2019 | 392 | +0,96 % | +0,75 til +1,16 |
| 2020 til 2024 | 385 | +2,62 % | +2,31 til +2,92 |
| **2025 og 2026** | **279** | **+0,24 %** | +0,01 til +0,45 |
| 2026 alene | 139 | +0,07 % | −0,26 til +0,37 |

279 hendelser er ikke et lite utvalg. Kostnadsfølsomheten avgjør: ved 0,60 %
tur-retur er 2025-2026 negativ (−0,16 %), og ved 1,00 % er alt utenom den beste
perioden borte (+0,06 %).

**Beste snittflate:** utbytte minst 3 % og de 50 % mest likvide papirene, 281
hendelser: 2000-2019 +0,92 %, 2020-2024 +4,21 %, **2025-2026 +0,54 %** (0,19 til
0,97), omtrent 25 hendelser i året nå. Effekten er noe større i illikvide
papirer (1,64 % mot 1,21 %), men der er 0,20 % i kostnad urealistisk lavt.

**UTESTET FORUTSETNING, VIKTIG:** at Yahoos åpningskurs faktisk kan treffes i
åpningsauksjonen. Kontrollert er bare at åpningen avviker fra forrige slutt på
minst 80 % av dagene. For de illikvide er dette en reell risiko.

**KONKLUSJON: effekten er ekte, men tynn nå.** Ikke avvist, men heller ikke en
anbefaling. Skatt er omtrent nøytral for privatperson utenfor ASK.

**LÆRDOM, VIKTIGERE ENN FUNNET: en datakontroll som forkaster et resultat, må
selv verifiseres mot en uavhengig kilde før den får forkaste noe.** Runde to
forkastet et riktig materiale på grunnlag av en kontroll som var feil, og runde
tre bygget videre på den feilen. Begge rapporterte skråsikkert.

Filer: `sonde_kjor_utbyttefangst4.py` (ny), `sonder/utbyttefangst4.txt` (ny),
`sonder_ferdige.txt`, `notater/LOGG.md`.
**For Cowork: innslaget 18:05 under er FEIL og er merket som det. Yahoos
utbyttedatoer er riktige, verifisert 99,8 % mot uavhengig kilde.**

### 25.12.2026 18:05, Claude Code (Syklusbord-økten)

**VOLATILITETSFELTET SKILLER NÅ «MÅLT IKKE VEDVARENDE» FRA «UKJENT», OG EN
UTBYTTESONDE ER STARTET.** Frodes spørsmål: «Forklar meg enkelt hvorfor feks
jernmalm har stjerne» og «Hva betyr det at volatiliteten ikke er vedvarende fra
år til år», og bestillingen «Kan du teste strategi kjøp dagen før ex utbytte og
salg på morgen ex utbytte på norske aksjer?».

**FELTET, versjon 97.** Stjernen blandet to helt ulike ting. Med N
ikke-overlappende tolvmånedersvinduer er usikkerheten rundt null omtrent
1,96 / √(N−1), og da deler de seks seg i to grupper:

| Råvare | Vinduer | Korrelasjon | Usikkerhet | Merke |
| --- | --- | --- | --- | --- |
| Brent | 39 | 0,04 | ±0,32 | målt ikke vedvarende |
| WTI | 40 | 0,04 | ±0,32 | målt ikke vedvarende |
| Henry Hub | 29 | −0,04 | ±0,38 | målt ikke vedvarende |
| Kakao | 46 | 0,16 | ±0,30 | målt ikke vedvarende |
| **Laks** | 20 | 0,08 | ±0,46 | **ukjent** |
| **Jernmalm** | 16 | 0,04 | ±0,52 | **ukjent** |

Jernmalm har bare 16 vinduer, og målingen kan ikke skille 0,04 fra gullets
0,42. **Merket der betyr «vi vet ikke», ikke «det virker ikke»**, og det er
viktig fordi jernmalm er den Frode faktisk vurderer. `kontekst_volpersentil.py`
har nå `VEDVARENDE` med tre verdier (`ja`, `nei`, `ukjent`) i stedet for en
bolsk `PAALITELIG`, og dashbordet viser `*` og `?` med hver sin fotnote.
`kontroller.py`: alt i orden.

**UTBYTTESONDEN, `sonde_kjor_utbyttefangst.py`, kjørt én gang.** Kriteriene
står øverst i filen, skrevet før kjøring. Rå Yahoo-kurser, ikke justerte, fordi
adjclose alt har trukket ut utbyttet og ville gitt null per konstruksjon.
1270 hendelser, 71 papirer, 2000 til 2026.

**Alle fem kriterier bestod, og det er grunn til å tro at kriteriene var for
svake.** Brutto R = 1,66 % per handel, netto 1,22 %, mot et nullbånd på
±0,10 %. Men median fallforhold rho = 0,49, altså faller kursen bare halvparten
av utbyttet, mot 0,7 til 0,9 i internasjonal litteratur. Og
**enkelthendelsene avslører problemet**: VEND.OL med 27,5 % utbytte og en
nattbevegelse på +0,4 %, Yara med 14,6 % og +0,5 %. En aksje som deler ut en
fjerdedel av verdien åpner ikke flatt. Mistanken er at Yahoos utbyttedato for
en del av utvalget ikke er ex-datoen, slik at fallet alt har skjedd mens sonden
likevel krediterer hele utbyttet. **D1-kravet var for svakt**: det spurte bare
hvilken dag som lå nærmest 1,0, ikke om dag 0 faktisk er forenlig med 1,0.
Også verdt å merke: 2025 ga 0,32 % og 2026 ga 0,13 %, de to årene med flest
hendelser.

**RETTET 25.12.2026 19:10: KONKLUSJONEN UNDER ER FEIL.** Yahoos datoer er
riktige. Se innslaget 19:10 øverst. Teksten står igjen uendret, fordi den viser
hvordan feilen oppsto.

**RUNDE TO OG TRE, SVARET ER NEI.** Frodes filter («Fjern tilfeller hvor mer
enn 15% av selskapets verdi utbetales som utbytte») er lagt inn som `MAKS_Y`.
Det løste ikke datoproblemet, som ventet: Yara sto på 14,6 %, under grensen.

**Runde to, `sonde_kjor_utbyttefangst2.py`, med strammet D1 og D2 skrevet før
kjøring. Begge feilet:**

| Kontroll | Krav før kjøring | Målt |
| --- | --- | --- |
| D1 median rho dag 0 | 0,70 til 1,15 | **0,49** |
| D2 andel umulige | under 10 % | **13,0 %** |

Og det avgjørende: **bare 27,2 % av hendelsene har sitt største enkeltdagsfall
på dag 0.** 10,6 % ligger på dag −1, resten er spredt utover ±10 dager.
Fordelingen av rho er flat, ikke todelt: 20,5 % har rho under −0,2, og bare
21,9 % ligger i 0,8 til 1,2. Spredningen i rho **innad** i hvert papir er 0,74,
altså er blandingen per hendelse. Yahoos utbyttedatoer for Oslo Børs er ikke
pålitelige ex-datoer.

**Runde tre, `sonde_kjor_utbyttefangst3.py`.** rho per papir viste at de
største navnene har riktige data (EQNR 0,90 på 63 hendelser, DNB 0,85, TEL
0,81), mens små og kvartalsbetalende ligger på 0,00 (AHTS, BWO, KCC, NORAM).
Målingen ble kjørt på de 13 papirene med median rho mellom 0,70 og 1,15, 322
hendelser. **Utvalget går IMOT hypotesen**, fordi R = y × (1 − rho): å velge
høy rho er å velge lav R. K6 bestod formelt, netto +0,97 % per handel. Men
nedbrytningen viser hvor det kommer fra:

| Utvalg | n | Netto | 95 % bånd |
| --- | --- | --- | --- |
| Alt 2000 til 2026 | 322 | +0,97 % | +0,70 til +1,25 |
| **Uten 2021 til 2024** | 231 | **+0,10 %** | −0,04 til +0,24 |
| Bare 2021 til 2024 | 91 | +3,18 % | +2,50 til +3,91 |
| **Bare 2025 og 2026** | 60 | **−0,19 %** | −0,50 til +0,17 |
| Uten MPCC, HAUTO og 2021 til 2024 | 215 | +0,12 % | −0,02 til +0,27 |

**Hele effekten ligger i 2021 til 2024**, altså shipping- og energiutbyttene i
fraktboomen. I de 23 andre årene er den null, og i de to siste årene, som har
den tetteste dataen, er den svakt negativ. EQNR, det best dekkede navnet med 63
hendelser, gir +0,19 %, altså ingenting etter kostnader.

**KONKLUSJON: strategien virker ikke på norske aksjer.** Det som så ut som en
kant i runde én var dels en datafeil i ex-datoene, dels en enkeltepisode.
Lærdommen for senere sonder: **datakontrollene må avgjøre før strategikriteriene
måles.** Runde én målte strategien før den hadde slått fast at dataene var
ekte, og bestod da alle fem kriterier på et grunnlag som ikke holdt.

Skatt endrer ikke bildet: i Norge skattlegges utbytte og aksjegevinst med samme
effektive sats, så et mottatt utbytte og et kurstap motvirker hverandre omtrent
krone for krone for en privatperson utenfor ASK. Satsene bør kontrolleres.

Filer: `kontekst_volpersentil.py`, `dashbord/index.html`,
`sonde_kjor_utbyttefangst.py`, `sonde_kjor_utbyttefangst2.py`,
`sonde_kjor_utbyttefangst3.py` (alle nye), `sonder/utbyttefangst*.txt`,
`sonder_ferdige.txt`, `notater/LOGG.md`.
**For Cowork: utbyttefangst er avvist. Ingenting fra runde én skal brukes.
Trengs det en ny runde, må ex-datoene komme fra en uavhengig kilde, ikke Yahoo.**

---

### 25.12.2026 16:50, Claude Code (Syklusbord-økten)

**VOLATILITETSPERSENTILEN LAGT INN SOM KONTEKSTFELT I DASHBORDET, OG ET NYTT
FUNN: EFFEKTEN HANDLER OM TEMPO, IKKE OM TOTAL AVKASTNING.** Frodes
bestillinger: «Legg volatilitetspersentilen inn som kontekstfelt i dashbordet»
og «Sier den noe om avkastning på andre horisonter».

**HORISONTFUNNET FØRST, for det endret hva feltet skal si.** Jeg hadde bare
målt 24 måneder, som var bordets horisont og ikke et valg etter leting. Målt på
sju horisonter, råvarer, rangert innad i hver råvare:

| Horisont | rho | Null 95 % | Forskjell høy minus lav |
| --- | --- | --- | --- |
| 6 mnd | 0,049 | 0,116 | +0,4 pp |
| 12 mnd | 0,072 | 0,144 | +1,5 pp |
| 18 mnd | 0,106 | 0,148 | +3,5 pp |
| **24 mnd** | **0,127** | 0,173 | **+10,5 pp** |
| 36 mnd | 0,078 | 0,180 | +7,2 pp |
| 48 mnd | 0,056 | 0,181 | +10,1 pp |
| **60 mnd** | 0,032 | 0,172 | **−1,4 pp** |

**Ved 60 måneder gir rolige innganger +19,8 % og urolige +18,4 %. De møtes.**
Forskjellen handler altså om **tempo**, ikke om total avkastning. En rolig bunn
er ikke en dårlig bunn, den er en **langsom** bunn. Har du fem år, spiller uroen
liten rolle; har du to til fire, spiller den en rolle.

To lesninger, og begge skal stå: formen er en jevn pukkel med topp på to år og
null på fem, som er det en ekte syklisk gjeninnhenting ville sett ut som. Men
toppen ligger på nettopp den horisonten jeg målte først, og **ingen av de sju
slår sin egen nullterskel**, 24 måneder inkludert (0,127 mot 0,173).

**FELTET.** Ny modul `kontekst_volpersentil.py` etter mønsteret til
`kontekst_tilstand`. **`priser.py` står i KODEFILER og er urørt.** Modulen leser
bare bordets egen `serier/priser_mnd.csv` og gjør ingen nettkall, så den kan
ikke feile på henting. Viser alle 18 råvarer sortert etter persentil, med ord,
stolpe og en stjerne på de seks der volatiliteten **ikke** er vedvarende fra år
til år (Henry Hub, Kakao, Brent, WTI, Laks, Jernmalm). Der skal tallet leses,
men ikke handles på. **Ingen anbefalt vekt**, av samme grunn som i
tilstandsfeltet: et råd på et dashbord ser ut som belegg.

Koblet inn fire steder: `shadow_challenger.py` (kjører modulen før
`dashbord/bygg`), `dashbord/bygg.py` (MARKED, datokrav, egen validering på at
`raavarer` har minst 10 rader med tall, og kildekart), og `dashbord/index.html`
(CSS, seksjon rett under tilstandsfeltet, `visVolpersentil`, og kallet).
Feltet bærer forrige ukes verdi videre hvis modulen feiler, som de andre
kontekstfeltene.

`py -X utf8 dashbord/kontroller.py`: **alt i orden**. Modulen er også testet mot
nøyaktig den valideringen `bygg.py` vil kjøre: 18 råvarer, stempel 2026-12-25.

**OPPDATERT, versjon 96 (kl. 16:50, Frodes bestilling «Publiser så jeg kan se
på det»).** Dashbordet leser `marked`-samlingen fra databasen og ikke
`data.json`, så feltet ville stått skjult til onsdagsrutinen kjørte. Jeg skrev
derfor dokumentet `marked/volpersentil` direkte til databasen og oppdaterte
siden fra `dashbord/index.html` i repoet. Onsdagsrutinen skriver dokumentet på
nytt gjennom `bygg.py`, og overskriver det da med samme innhold.

**To ting ble rettet underveis, begge verdt å vite:**

1. **Kallet står nå i sin egen `try`, og sist.** De elleve `vis*`-kallene deler
   én `try`, så en feil i et nytt og utestet felt ville hoppet over
   `visRegime`, `visUranK`, `visHandel` og `visIndekserD`, altså også
   handlingslisten. Plasseringen på siden styres av seksjonen i HTML, ikke av
   rekkefølgen på kallene, så feltet vises likevel øverst.
2. **Grensene for ordene var for løse.** 78. persentil fikk «uvanlig urolig».
   Nå betyr «uvanlig» omtrent én av ti måneder: under 10 og over 90.

Avviket mellom publisert fil (799 270 byte) og repoet (798 724 ved forrige
commit) er et **serverlagt omslag** øverst i den publiserte filen (doctype,
viewport, safe-area), rundt 546 byte. Ingenting upublisert lå i artifacten.

Status på bordet nå: **ingen råvare er i bunnsone.** Nærmest er jernmalm med
A 84 og Ad 70, og den står på **7. persentil**, altså omtrent så rolig som den
blir. Etter funnet er det den langsomme typen inngang.

Filer: `kontekst_volpersentil.py` (ny), `shadow_challenger.py`,
`dashbord/bygg.py`, `dashbord/index.html`, `notater/LOGG.md`.
**For Cowork: en ny kontekstmodul kjører nå i ukerutinen før `dashbord/bygg`.
Championen og de seksten frosne filene er urørt.**

---

### 25.12.2026 15:10, Claude Code (Syklusbord-økten)

**UTVIDET AKSJEUNIVERS: KRITERIET BESTÅR, MEN MIN EGEN ROBUSTHETSSJEKK
SVEKKER DET.** Frodes bestilling: «Utvid aksjeuniverset».

98 nye symboler prøvd, 87 med nok historikk, **33 serier med minst 9 signaler
og 1339 signaler. 230 unike serie-år-par mot 47 i forrige sonde.** Regelen er
uendret: bunnsone er fortsatt både rå A ≥ 80 og detrendet A ≥ 80.

**De forhåndsskrevne kriteriene består begge:**

| | Verdi | Terskel | Dom |
| --- | --- | --- | --- |
| K1 rho i det rene holdoutet | **+0,168** | +0,119 | **OVER** |
| K2 styrken økte | +0,119 | mot +0,273 før | **OPPFYLT** |

**MEN JEG KJØRTE EN ROBUSTHETSSJEKK KRITERIENE IKKE BA OM, OG DEN ENDRER
BILDET.** Fordelt på de 33 seriene hver for seg:

- **Bare 18 av 33 har positiv rho. Tegntest p = 0,36**, altså omtrent myntkast.
- Medianen av rho over seriene er +0,134, men spredningen er nesten
  symmetrisk, fra +0,794 til −0,732.
- Det samlede tallet lener seg på noen få serier med mange signaler og sterk
  effekt, blant andre Transocean med 103 signaler og rho +0,655.

**Effekten er altså ikke bred.** Kriteriet mitt målte det samlede tallet, og
det samlede tallet skjulte dette.

**MAGNITUDEN PÅ AKSJER ER DESSUTEN IKKE TIL Å STOLE PÅ.** Beslutningstesten ga
+17,9 prosentpoeng på aksjer mot +5,5 på råvarer, altså tre ganger. Årsaken
er ekstrem skjevhet: aksjer med lang historikk som har steget hundrevis av
prosent i realpris gir enorme 24-måneders multipler på tidlige signaler. Royal
Gold ga +5373 prosentpoeng, som er et artefakt og ikke et resultat.
**Rangkorrelasjonen er skalafri og tåler dette; prosentpoengene gjør det ikke.**
Medianen over seriene er **+3,6 prosentpoeng**, ikke +17,9.

**DET SOM LIKEVEL STÅR, og det er det sterkeste argumentet:** fem ulike kutt
lander på samme størrelse.

| Kutt | rho |
| --- | --- |
| Råvarer, hele panelet | +0,127 |
| Råvarer før 1994 | +0,084 |
| Råvarer fra 1994 | +0,163 |
| Aksjer, de 8 gamle | +0,115 |
| Aksjer, 33 nye (holdout) | **+0,168** |
| Median over de 33 seriene | +0,134 |

Alle positive, alle i området 0,08 til 0,17. **Det er signaturen til en liten,
ekte effekt som de tidligere sondene ikke hadde styrke til å oppløse.** At
råvarer gir samme rho som aksjer er også et argument mot at
overlevelsesskjevheten driver det: råvarer kan ikke gå konkurs, og de gir
+0,163 mot aksjenes +0,168.

**SAMLET DOM: effekten er trolig ekte, men liten (rho ≈ 0,13), ikke bred, og
betalingen skal regnes fra råvarene (+5,5 pp), ikke fra aksjene (+17,9 pp).**
En regel som koster halvparten av handlene for rundt 5 prosentpoeng på
medianen er en marginal forretning. Den forhåndsskrevne dommen sa at neste
steg ved bestått K1 og K2 er en Challenger etter bordets vanlige regler, ikke
en endring av Championen. Det står, men robusthetssjekken gjør den
Challengeren svakt begrunnet, og jeg anbefaler ikke å lage den nå.

**RETTELSE AV EN FEIL I TRE SONDER.** Betingelsen `i + 1 + FRAM <= len(p)`
tillot `i + 1 + FRAM == len(p)`, som indekserte `p[len(p)]`. Den krasjet her
og er rettet til `i + 2 + FRAM` i `sonde_kjor_volinngang2.py`,
`sonde_kjor_volinngang.py` og `sonde_kjor_volregime_storrelse.py`. **Feilen er
fail-loud og krasjet aldri i de to første, så ingen verdi ble regnet feil der,
og de resultatene står.** I denne sonden ble `//` rettet til `#` i en
kommentarlinje før kjøring; teksten er uendret.

Championen er urørt. Ingen endring i bordet.

Filer: `sonde_kjor_volinngang2.py` (ny), `sonder/sonde_kjor_volinngang2.txt`
(ny), `sonde_kjor_volinngang.py`, `sonde_kjor_volregime_storrelse.py`,
`sonder_ferdige.txt`, `notater/LOGG.md`. For Cowork: ingenting å gjøre.

---

### 25.12.2026 14:05, Claude Code (Syklusbord-økten)

**FORHÅNDSREGISTRERT SONDE PÅ VOLATILITET VED INNGANG. IKKE BESTÅTT, MEN
HELLER IKKE MOTBEVIST: SONDEN ER FOR SVAK.** Frodes bestilling: «Skriv
sonden».

Hypotesen og retningen ble skrevet ned før kjøring, ensidig prøving.
**Raavarepanelet var alt sett i fullt utvalg 25.12 kl. 13:15, så det kunne
ikke bekrefte noe.** Sonden ble derfor bygget på data som ikke var brukt:
aksjene, som aldri inngikk i V4-analysen, og råvarenes andre halvdel.
Målet er Spearman innad i hver serie, uten tercilkutt. Nullen er **sirkulær
tidsforskyvning**, som beholder autokorrelasjonen i begge seriene og bare
ødelegger samstillingen.

| Test | rho | Null 95 % | Dom |
| --- | --- | --- | --- |
| T1 aksjer, ekte holdout | +0,115 | +0,273 | under |
| T2a råvarer før 1994 | +0,084 | +0,207 | under |
| T2b råvarer fra 1994, prøven | +0,163 | +0,189 | under |
| T3 hele råvarepanelet (sett før) | +0,127 | +0,133 | under |

**K1 og K2 feiler begge. Men T4 avgjør hvordan det skal leses.** Den
forhåndsskrevne dommen sa uttrykkelig at et nullresultat ikke er bevis for
fravær hvis sonden er for svak, og det er den:

- Observert effekt: **rho rundt 0,13**
- Sonden kan skille: **rho over 0,19 til 0,27**

Gapet er grunnen til at ingen enkelttest slår ut. 1134 signalmåneder er bare
171 unike serie-år-par, og 263 aksjesignaler bare 47. **Spørsmålet er altså
uavklart, ikke lukket.**

**DET KRITERIENE IKKE FANGET: alle tre uavhengige utvalg peker samme vei.**
Aksjer +0,115, råvarer før 1994 +0,084, råvarer fra 1994 +0,163. T3 teller
ikke, den er summen av de to råvarekuttene. Tre av tre positive gir
sannsynlighet **0,125** under nullhypotesen. Antydende, ikke avgjørende, og
det er en etterpåbetraktning, ikke et forhåndsregistrert kriterium.

**K3 BESLUTNINGEN ER OPPFYLT**, men den måler størrelse og ikke om effekten
finnes:

| | Alle signaler | Bare høy vol | Endring |
| --- | --- | --- | --- |
| Råvarer | +14,2 % | +19,7 % | **+5,5 pp**, mister 50 % av handlene |
| Aksjer | +68,1 % | +76,4 % | **+8,4 pp**, mister 51 % av handlene |

**ANBEFALING: ikke handle på dette ennå.** Fortegnet er konsistent og
størrelsen er materiell, men ingen enkelttest med riktig tidsklynget null
slår ut, og det er nettopp slike funn som forsvinner. Den billige veien til
et svar er mer uavhengige serier i holdoutet: **bare 8 av 30 aksjer fikk nok
signaler**, så et bredere aksjeunivers ville øke styrken direkte der det
teller. Det er et konkret neste steg hvis Frode vil ha saken avgjort.

Championen er urørt. Dette er ingen endring i bordet.

Filer: `sonde_kjor_volinngang.py` (ny), `sonder/sonde_kjor_volinngang.txt`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`. For Cowork: ingenting å gjøre.

---

### 25.12.2026 13:15, Claude Code (Syklusbord-økten)

**VOLATILITETSREGIMER OG POSISJONSSTØRRELSE PÅ RÅVARER OG AKSJER. VEDVARENHETEN
FINNES, MEN OMVENDT STØRRELSESSTYRING ER FEIL VEI.** Frodes bestilling: «Kan
samme modell brukes for vedvarenhet og størrelse på råvarer eller aksjer».

Bordets egne månedsdata, 18 råvarer og 11 aksjer, A og Ad regnet med bordets
egne funksjoner kopiert linje for linje fra `priser.py`. Championen er urørt.
Tidskontrollen kjørt før sonden: OK.

**V1 og V2: JA, og sterkere i råvarer enn i aksjer.**

| | Råvarer | Aksjer |
| --- | --- | --- |
| V1 vedvarenhet i log(r²) utenfor stokket bånd | **14 av 18** | 4 av 11 |
| V2 volatilitet forutsigbar 12 mnd fram, uten overlapp | **12 av 18** | 7 av 11 |

Sterkest vedvarenhet: palmeolje og kull 0,30, kobber 0,29, oljeservice 0,28,
uran 0,26. Til sammenligning lå krypto på 0,07 til 0,28 på dagsbarer.
**Viktig unntak: olje feiler V2.** Brent 0,08, WTI 0,11, Henry Hub −0,00.
Oljevolatilitet er ikke forutsigbar fra år til år, og det gjelder altså
nettopp energidelen av bordet.

V2 brukte IKKE-OVERLAPPENDE vinduer med vilje. Overlapp gir autokorrelasjon
ved konstruksjon, og det var nettopp fellen som ga korrelasjonsmålet ac1 =
0,97 i kryptosonden samme dag.

**V3: MIN EGEN FORHÅNDSANTAKELSE VAR FEIL.** Jeg skrev i sondehodet før
kjøring at volatiliteten trolig er HØY ved bordets bunnsignaler, siden bordet
går inn ved kapitulasjon. **Den er lav.** Snittpersentil 46 %, og for de
viktigste: uran 13 %, gull 25 %, nikkel 26 %, WTI 27 %, kobber 33 %.
Bordets bunner kommer i ROLIGE perioder, ikke i panikk. A og Ad måler billig
mot trend, og dyp billighet etter en lang nedsliping er en stille tilstand.
Høyere var bare TTF 76 %, aluminium 74 %, palmeolje 66 %.

**V4: BESLUTNINGSREGELEN SLO UT SOM SKREVET, OG SVARET ER NEI.** Bordets
signaler delt etter volatilitet ved inngang:

| Tercil | n | Realavkastning 24 mnd | Maks nedtrekk |
| --- | --- | --- | --- |
| Lav vol | 378 | **−3,3 %** | −19,5 % |
| Midt | 380 | +15,1 % | −20,9 % |
| Høy vol | 378 | **+32,1 %** | −28,1 % |

Høyvolatile innganger gir altså BEDRE avkastning, monotont. Den
forhåndsskrevne regelen sa at omvendt volatilitetsstyring bare kan forsvares
hvis høy vol gir dårligere eller lik avkastning. **Den ville krympet nettopp
de inngangene som betaler og forstørret dem som taper. Ikke forsvarlig.**

**KONTROLLENE, og de er grunnen til at det motsatte heller ikke kan brukes.**
Det fristende svaret er å styre størrelsen OPP i høy volatilitet. Tre
kontroller:

1. **Innad i hver råvare** krymper effekten fra +35,5 til **+17,5 %**
   (5,1 → 16,7 → 22,6 %). Halvparten av den opprinnelige effekten var altså
   sammensetning: hvilke råvarer, ikke hvilke måneder. Nedtrekksforskjellen
   **forsvinner helt** innad (−22,7 / −21,3 / −21,0), så høy vol ved inngang
   gir ikke dypere nedtrekk når man sammenligner likt. Det fjerner også
   risikoargumentet for å krympe.
2. **Blokk-bootstrap på kalenderår**, fordi signalene klumper seg i tid:
   båndet er **−0,1 til +32,1 %**, altså **inneholder null**. 95 % av
   trekningene er positive, men det holder ikke.
3. **Reelt antall observasjoner**: 1134 signalmåneder, men bare 49 ulike år og
   **171 unike råvare-år-par**. Med 24 måneders horisont overlapper
   nabomåneder nesten helt.

**KONKLUSJON. Vedvarenheten er ekte og sterkere enn i krypto, men den kan
ikke brukes til størrelse på bordets innganger.** Omvendt styring er direkte
skadelig, og motsatt styring står på 171 effektive observasjoner med et bånd
som inneholder null. Det er et SPOR, ikke et funn. Skal det forfølges, må det
være som eget forhåndsregistrert spørsmål med tidsklynget kontroll fra start,
ikke som en justering av bordet.

Filer: `sonde_kjor_volregime_storrelse.py` (ny),
`sonder/sonde_kjor_volregime_storrelse.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre, Championen er urørt.

---

### 25.12.2026 12:20, Claude Code (Syklusbord-økten)

**LETINGEN ETTER EN BEDRE OBSERVABEL: INGEN FINNES, OG ÅRSAKEN ER
STRUKTURELL.** Frodes bestilling: «Let etter observabel med større skifte.»

21 kandidater på 22 mynter og 529 dagsbarer, målt med nøyaktig samme metode
som ga driftens 0,8, så tallene er sammenlignbare. To kontroller: lag-1
autokorrelasjon og 200 stokkinger.

**FUNN 1: d er nesten utelukkende en funksjon av autokorrelasjon.**

| | |
| --- | --- |
| Sammenheng d mot autokorrelasjon | **r = +0,947** |
| Forklart varians | **90 %** |
| Regresjon | d = 0,48 + 2,11 × autokorr |
| Lav autokorrelasjon (under 0,3) **og** d over 1,5 | **0 av 21** |

En observabel med treghet får stor d nesten gratis: nabobarer er ikke
uavhengige, så et 60-bars vindu kan drive langt fra snittet ved ren
vedvarenhet. **Alle de store skiftene er treghet, ikke regimer.** Det bryter
også BOCPDs antakelse, så de tre som «oppdages» raskest (log handler XBT på
0 barer, korrelasjon på 0, log handler ETH på 1) er nettopp de mest
autokorrelerte, og den deteksjonen er ikke til å stole på.

**FUNN 2, og dette er det egentlige svaret.** Deler vi kandidatene etter om de
bærer RETNING:

| Gruppe | Snitt d | Spenn | n |
| --- | --- | --- | --- |
| Bærer retning (drift, bredde) | **0,59** | 0,53 til 0,68 | 4 |
| Retningsløs (volum, handler, volatilitet, spredning, korrelasjon) | **1,37** | 0,71 til 2,69 | 17 |

Stokket bånd for ren støy er 0,38 til 0,75. **Ingen av de fire
retningsbærende observablene kommer over 0,75**, altså ikke engang over det
tilfeldig valgte vinduer gir på støy.

**I krypto skifter det som ikke bærer retning, og det som bærer retning
skifter ikke.** Det er en egenskap ved markedet, ikke ved BOCPD og ikke ved
letingen. Derfor finnes det ingen observabel å finne for retningssignaler, og
letingen er ferdig.

**Dette skjerper også gårsdagens tall.** Driftens 0,8 var ikke bare lite: her
måles 0,53 til 0,68, altså **innenfor** det stokkede båndet. Driftens
«regimeskifte» er ikke skilleverdig fra ingen regimestruktur i det hele tatt.

**DET ENE SOM STÅR IGJEN, og det er ærlig ment.** Volum, antall handler og
volatilitet har ekte og vedvarende regimer. De er bare ubrukelige til retning.
De kan derimot brukes til **posisjonsstørrelse**, altså når man skal være
liten, ikke hvilken vei. Det er et annet produkt enn et signal, og det
forklarer også hvorfor rullende realisert volatilitet var en så sterk
referanse 24.12: vedvarenhet er nettopp det som gjør volatilitet forutsigbar.
Skal noe forfølges, hører det hjemme der, og ikke i en changepoint-detektor,
som forutsetter uavhengige observasjoner og dermed er feil verktøy for en
vedvarende serie.

**FORBEHOLD.** 529 dagsbarer, én vinduslengde (60), én standardisering. De
fire retningsbærende observablene er drift på tre mynter pluss bredde, altså
ikke uavhengige av hverandre. Konklusjonen hviler på et mønster over 21
kandidater, ikke på en formell test.

Filer: `sonde_kjor_observabler.py` (ny),
`sonder/sonde_kjor_observabler.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre, Championen er uberørt.

---

### 25.12.2026 11:30, Claude Code (Syklusbord-økten)

**POSTERIORTESTEN: EN ALVORLIG MÅLEFEIL HOS MEG, OG SÅ DET EGENTLIGE SVARET.**
Frodes bestilling: «Kjør test først», altså den billige testen på om
posterioren i det hele tatt kan samle seg, før sporet eventuelt legges ned.

**FØRST MÅLEFEILEN, OG DEN VELTER OVERSKRIFTEN MIN FRA KL. 10:40.** Testen ble
bygget med en positiv kontroll, og den **feilet**: P(brudd) var 1,0 ganger
prioren også på et syntetisk 3 standardavviks nivåskifte, altså på noe som
umulig kan være uoppdagbart. Årsaken er algebraisk:

```
log_brudd  = S + log H            der S = logsumexp(logR + logp)
sum_vekst  = S + log(1 - H)
normalisert:  P(r=0) = H / (H + (1-H)) = H     ALLTID
```

Begge grenene i rekursjonen vekter med **samme** prediktiv, så massen på r=0
forkortes til hazard-prioren uansett data. **P(r=0) er en identitet, ikke en
måling.**

**RETTELSE:** innslaget kl. 10:40 kalte «P(brudd) = 0,0056 = nøyaktig prioren»
for den avgjørende linjen og konkluderte at «posterioren samler seg aldri».
**Den slutningen er ugyldig og trekkes.** K2 i markedsaggregatet målte
ingenting. K1 og K3 der brukte andre størrelser (bruddtelling fra
MAP-løplengden og treffrate framover) og **står fortsatt**, så den negative
konklusjonen om aggregatet holder, men begrunnelsen jeg framhevet var feil.

Riktig størrelse er **P(r ≤ 5)**, massen på «tidlig i et nytt regime». Med den
virker kontrollen: 3 sd gir 89 %, volatilitetsskifte 1 til 4 gir 72 %.

**SÅ DET EGENTLIGE SVARET, og det er et tall.** Følsomhetsstigen, 20 kjøringer
per nivå, forsinkelse til P(r ≤ 5) passerer 50 %:

| Nivåskifte | Forsinkelse | Oppdaget |
| --- | --- | --- |
| 3,0 sd | 1 bar | 19/20 |
| 2,0 sd | 3 barer | 16/20 |
| 1,5 sd | | 5/20 |
| 1,0 sd | | 1/20 |
| 0,8 sd | | 1/20 |

**BOCPDs praktiske terskel ligger rundt 2 standardavvik.** Under 1,5 sd
feiler den.

Og hvor stort er et ekte kryptotrendskifte? Beste oppgangsperiode mot beste
nedgangsperiode, hver standardisert med sin egen volatilitet:

| Mynt | Driftskifte d | Forsinkelse | Regimet varer |
| --- | --- | --- | --- |
| Bitcoin | 0,74 sd | 58 barer | 60 barer |
| Ethereum | 0,79 sd | **oppdages aldri** | 60 barer |
| Solana | 0,89 sd | 22 barer | 60 barer |

**Kryptos trendskifter er rundt 0,8 sd. BOCPD trenger rundt 2.** Gapet er en
faktor 2,5 i signal, altså rundt 6 i nødvendige observasjoner. Når den endelig
fyrer, er bevegelsen stort sett over.

**Dette er en grense i signal mot støy, ikke en svakhet ved BOCPD.** Et skifte
på 0,8 sd krever i størrelsesorden (3/0,8)² ≈ 14 barer for tre sigmas
sikkerhet uansett metode. **Ingen online-detektor kommer rundt det.** Det
gjelder også SMA-kryss, Student-t-varianter og alt annet i samme familie, og
det forklarer alle fem negative testene i ett tall.

Vinsorisert variant endret ingenting (3 til 9 % mot 3 til 11 %).

**Anbefalingen fra kl. 10:40 står, men nå av riktig grunn.** Sporet bør legges
ned, ikke fordi BOCPD er dårlig implementert, men fordi signalet er for lite.
Den som vil videre må finne en observabel med større skifte enn 0,8 sd, ikke
en bedre detektor.

Rettet også i sonden: kolonnen «barer som trengs» brukte 1/d², som er
atskillelse på ett sigma. Riktig er rundt (3/d)². Kriteriene er kommentert,
ikke flyttet.

Filer: `sonde_kjor_bocpd_posterior.py` (ny),
`sonder/sonde_kjor_bocpd_posterior.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre, Championen er uberørt.

---

### 25.12.2026 10:40, Claude Code (Syklusbord-økten)

**MARKEDSAGGREGATET FEILET OGSÅ, OG NÅ VET VI HVORFOR. ANBEFALING: SLUTT MED
BOCPD PÅ KRYPTO.** Frodes bestilling: «Bygg markedsaggregatet.»

26 av Krakens mest omsatte USD-par, stablecoins og valuta fjernet. Hver mynt
standardisert med egen kausal etterslepende volatilitet, så tverrsnittssnittet,
så standardisert på nytt. Time-, firetimers- og døgnbarer.

**Alle tre kriteriene feilet på alle tre oppløsningene.**

**Den avgjørende linjen er K2.** Gjennomsnittlig P(brudd) ved de oppdagede
bruddene:

| Oppløsning | P(brudd) | Mot prioren 1/180 |
| --- | --- | --- |
| 1 time | 0,0056 | **1,0x** |
| 4 timer | 0,0056 | **1,0x** |
| 1 døgn | 0,0056 | **1,0x** |

**Nøyaktig hazard-prioren, til fire desimaler.** Posterioren samler seg aldri.
Dataene sier aldri «her skjedde et skifte». Bruddene er bare MAP-løplengden
som bytter mellom nesten like kandidater, altså støy.

**De to nullhypotesene forklarer mekanismen.** NULL A beholdt samvariasjonen og
ødela tidsrekkefølgen. NULL B ødela begge:

| Oppløsning | Ekte | NULL A | NULL B |
| --- | --- | --- | --- |
| 1 time | 35 | 22 til 46 | **1 til 19** |
| 4 timer | 38 | 19 til 40 | **8 til 23** |
| 1 døgn | 17 | 6 til 21 | **0 til 14** |

Ekte ligger innenfor NULL A overalt, men NULL B gir langt færre brudd.
**Bruddene drives av tverrsnittskorrelasjonen, ikke av når trenden snur.**
Korrelerte mynter gir store felles bevegelser, og BOCPD fyrer på dem enten det
finnes et regimeskifte eller ikke. K3 ga 49, 46 og 35 % treff, altså myntkast.

**RETTELSE AV FUNNET FRA 25.12 KL. 00:45.** Jeg skrev da at sammenfallet
mellom mynter på 1 time og 4 timer viste at «korte trendskifter i krypto er en
markedshendelse». **Den tolkningen er feil og trekkes.** Kontrollen min flyttet
signalposisjonene tilfeldig, men ødela ikke den felles årsaken. Når bruddene
drives av korrelasjon, faller de sammen nettopp fordi myntene samvarierer, uten
at noe regime skifter. Målingen står, tolkningen faller.

**ANBEFALING: dette sporet bør legges ned.** Fem forhåndsregistrerte tester,
alle negative, og mekanismen er nå identifisert i stedet for bare observert:

1. 23.12 BOCPD i bordets Ad
2. 24.12 Normal-Gamma på rå avkastning (fant haler)
3. 24.12 på log(r²) (fant volatilitet, slo ikke rullende vol)
4. 25.12 trendskifter, standardisert (ikke raskere enn SMA)
5. 25.12 markedsaggregat (P(brudd) = prioren)

Det som gjenstår hvis sporet likevel tas opp: en annen observasjonsmodell enn
Normal-Gamma, for eksempel Student-t med lav fast ν, eller en hazard som ikke
er konstant. Begge krever at noen først viser at posterioren i det hele tatt
kan samle seg på kryptodata. Det er den testen som bør komme før alt annet.

Filer: `sonde_kjor_bocpd_marked.py` (ny),
`sonder/sonde_kjor_bocpd_marked.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre, Championen er uberørt.

---

### 25.12.2026 00:45, Claude Code (Syklusbord-økten)

**NY MODELL: BOCPD PÅ TRENDSKIFTER I KRYPTO. ETT FUNN, OG EN VIKTIG ADVARSEL
OM METODEN.** Frodes bestilling: «Bruk heller BOCPD på å analysere
trendskifter i ulike kryptovaluta på ulike timeframes ... vi jobber nå med en
ny modell.» Dette hører IKKE til Syklusbordet og rører ikke Championen.

Observablen følger av de tre foregående feilene: avkastning standardisert med
en KAUSAL etterslepende volatilitet. Da ser BOCPD drift per risikoenhet, ikke
haler (feilen 24.12) og ikke volatilitet (den andre feilen 24.12). BTC, ETH og
SOL på 1 time, 4 timer, døgn og uke, fra Kraken.

**Hastighetspåstanden feilet.** BOCPD ser ikke et trendskifte raskere enn et
SMA-kryss kalibrert til samme antall signaler: 3 av 11 serier positive, K2
feiler overalt, fortegnet snur med λ i 8 av 11. **Fjerde negative test på
BOCPD.**

**Mitt eget K1 var dårlig formulert** og ble «oppfylt» med 3 av 11 positive,
fordi det bare spurte om det fantes to mynter og to oppløsninger blant de
positive. Kriteriet er ikke endret, bare kommentert i filen, slik regelen
krever.

**ADVARSELEN, og den er den viktigste linjen her.** Kontrollen stokket
avkastningene, altså fjernet all tidsstruktur og beholdt fordelingen.
**11 av 12 serier gir like mange BOCPD-brudd på stokkede data som på ekte.**

| Serie | Ekte brudd | Stokket, 5 til 95 % |
| --- | --- | --- |
| BTC 1 døgn | 21 | 13 til 39 |
| BTC 1 uke | 24 | 14 til 39 |
| SOL 1 døgn | 32 | 10 til 34 |
| ETH 1 døgn | **40** | **14 til 37** (eneste utenfor) |

**Antall BOCPD-brudd bærer nesten ingen informasjon om at det finnes ekte
regimer.** Det forklarer alle fire feilede testene i ett slag, og det er en
generell advarsel som gjelder all videre bruk av metoden her.

**FUNNET, og det består kontrollen.** Sammenfall mellom myntene, mot en
eksakt sjanseandel og 200 permutasjoner:

| Oppløsning | Par | Observert | Sjanse | 95-pst | Dom |
| --- | --- | --- | --- | --- | --- |
| 1 time | BTC mot ETH | 60 % | 34 % | 50 % | **utenfor** |
| 1 time | BTC mot SOL | 53 % | 27 % | 37 % | **utenfor** |
| 4 timer | BTC mot ETH | 50 % | 27 % | 44 % | **utenfor** |
| 4 timer | BTC mot SOL | 38 % | 16 % | 28 % | **utenfor** |
| 1 døgn | BTC mot ETH | 43 % | 32 % | 52 % | innenfor |
| 1 døgn | BTC mot SOL | 43 % | 27 % | 43 % | innenfor |
| 1 uke | BTC mot ETH | 29 % | 22 % | 38 % | innenfor |
| 1 uke | BTC mot SOL | 0 % | 4 % | 9 % | innenfor |

Alle fire korte utenfor, alle fire lange innenfor. **Korte trendskifter i
krypto er en markedshendelse, lange er myntspesifikke.** Forbehold: de to
parene deler BTC, så det er to oppløsninger med delvis avhengige par, ikke
fire uavhengige bekreftelser. De korte seriene dekker bare 30 og 120 døgn.

Peker mot at en modell bør aggregere på tvers av mynter på korte horisonter,
ikke bruke BOCPD på én mynt av gangen.

Filer: `sonde_kjor_bocpd_trend.py` (ny), `sonde_kjor_bocpd_trend_kontroll.py`
(ny), `sonder/sonde_kjor_bocpd_trend.txt` (ny),
`sonder/sonde_kjor_bocpd_trend_kontroll.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre.

---

### 24.12.2026 22:40, Claude Code (Syklusbord-økten)

**PRIVATE DATA LÅ I DETTE OFFENTLIGE REPOET I TRE TIMER. RETTET.**
Innslaget 24.12 kl. 19:15 under gjengav tall og intern vurdering fra et annet,
privat prosjekt av Frode. Dette repoet er offentlig. Det bryter regelen om at
private data aldri skal inn her.

Teksten er tatt ut av innslaget. **Den ligger fortsatt i git-historikken** fra
commit `b7d7390` (24.12 kl. 19:15) til rettelsen, og en historikkomskriving er
ikke gjort, for den krever Frodes beslutning. Omfanget var tre NAV-tall, en
posisjonsretning og én setning fra prosjektets interne vurdering. Ingen
legitimasjon, ingen nøkler.

Feilen var min: jeg koblet til det private repoet og førte funnet i feil logg.
Regelen for ettertiden: **arbeid i andre prosjekter føres i de prosjektenes
egne logger, aldri her.**

Dagens arbeid i det prosjektet er derfor skrevet som et utkast i scratchpad og
ikke lagt i noe repo.

Filer: `notater/LOGG.md`. Ingen kode endret. For Cowork: ingenting å gjøre,
Championen er uberørt.

---

### 24.12.2026 19:15, Claude Code (Syklusbord-økten)

**BOCPD PÅ CRYPTO: TO TESTER, BEGGE NEGATIVE.**
Frodes spørsmål: lær meg mer om BOCPD, kan det brukes på crypto, og kan det ha
en rolle i et annet prosjekt.

**Test 1** (`sonde_kjor_bocpd_krypto.py`), BTC og ETH daglig, BOCPD med
Normal-Gamma på avkastning. Hypotesen var spisset til mekanismen: rullende
20-dagers volatilitet er forurenset av det gamle regimet rett etter et brudd,
mens BOCPD bruker bare data etter bruddet. **Alle tre kriteriene feilet**, og
λ-følsomheten snudde fortegnet.

Men den feilet med en **identifisert årsak**, og det er lærdommen:

| | Test 1 (Gaussisk på avkastning) | Test 2 (på log r²) |
|---|---|---|
| Brudd, BTC | 270, ett hvert 17. døgn | **67, ett hvert 67.** |
| Dekning «etter brudd» | **65 %** | **21 %** |
| P(brudd) i topp ti | 0,01, altså hazard-prioren | meningsfull |

En gaussisk modell på et av de mest haletunge aktivaene som finnes leser hver
−15 %-dag som et regimeskifte. **BOCPD fant haler, ikke regimer.** Det er ikke
en svakhet ved BOCPD, det er feil observasjonsmodell. Dokumentasjonen Frode
sendte (fast-bocpd) peker på samme fiks: bruk en robust modell.

**Test 2** (`sonde_kjor_bocpd_krypto2.py`) kjørte BOCPD på log(r²) i stedet.
Arkontrollen besto, så testen var tolkbar. **Alle tre kriteriene feilet
likevel.** BTC −0,043, ETH +0,046, motsatt fortegn og begge innenfor
bootstrapen. Rullende realisert volatilitet er rett og slett en sterk referanse.

**Dette er tredje gang BOCPD feiler som modellkomponent**, etter Ad 23.12. Det
begynner å bli et mønster med en forklaring: BOCPD fjerner persistens, og
persistens er ofte selve signalet.

**BTC-REGIMESKIFTER DATERT.** BOCPD på volatilitet gir **ett eneste brudd i
hele 2026, 6. desember.** Resten av året hadde BTC ingen målbare
volatilitetsregimeskifter.

Dette ble brukt i et annet, privat prosjekt. Funnet og vurderingen der hører
hjemme i det prosjektets egen logg, ikke i dette offentlige repoet.
**RETTELSE 24.12:** den opprinnelige versjonen av dette innslaget gjengav
private tall fra det prosjektet. De er tatt ut. Teksten lå i den offentlige
git-historikken fra 24.12 kl. 19:15 til rettelsen.

Filer: `sonde_kjor_bocpd_krypto.py` (ny), `sonde_kjor_bocpd_krypto2.py` (ny),
`sonder/sonde_kjor_bocpd_krypto.txt` (ny),
`sonder/sonde_kjor_bocpd_krypto2.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre, Championen er uberørt.

---

### 23.12.2026 16:33, Claude Code (Syklusbord-økten)

**VEKTTEKSTEN TATT UT AV FELTET (VERSJON 94).** Frodes bestilling: «Slett den
lange teksten om vektene du la inn nå.»

Den lange begrunnelsen for hvorfor feltet ikke gir noen vekt, lagt inn 16:29,
er fjernet fra dashbordet. Feltet viser nå bare tabellen og «Hvordan feltet er
laget».

Begrunnelsen og tallene er ikke borte, de står bare ikke på bordet: de ligger i
filhodet til `kontekst_tilstand.py` og i innslaget 16:29 under. Feltet gir
fortsatt ingen vekt for noe marked, og merkelappen «kontekst, ikke signal» står
i overskriften som før.

`ingen_vekt` er tatt ut av både modulen og dokumentet i databasen
(`marked/tilstand` versjon 2). Dashbordet er **versjon 94**.

Filer: `kontekst_tilstand.py`, `dashbord/index.html`, `notater/LOGG.md`.
For Cowork: dashbordet er på versjon 94.

---

### 23.12.2026 16:29, Claude Code (Syklusbord-økten)

**DASHBORDET OPPDATERT (VERSJON 93). INGEN ANBEFALT VEKT, OG DET ER MÅLT.**
Frodes bestilling: «Publiser nå. Legg til anbefaling om vekt der det er
forsvarlig.»

**Svaret er at det ikke er forsvarlig noe sted, heller ikke for S&P.** Jeg kjørte
kontrollen jeg burde kjørt i morges: trekk vektene om på slump, så
eksponeringen er den samme og bare **timingen** ødelegges.

| | Vektet | Kjøp og hold | Slump (2000 trekk) |
|---|---|---|---|
| Største fall | **41 %** | 53 % | median 44 %, bånd **36 til 54** |
| Avkastning per år | 9,3 % | 9,2 % | |

**De ekte 41 % ligger inne i slumpens eget bånd.** Fallet blir mindre fordi
regelen holder mindre aksjer, full vekt bare 54 % av månedene og halv vekt
42 %, ikke fordi den treffer. Den er også ustabil: 1985-2005 gir 41 mot 46 % og
**koster** avkastning (8,1 mot 9,7 % i året), mens 2006-2026 gir 28 mot 53 %.

Det var mitt eget forslag fra i formiddag som falt. Feltet viser derfor ingen
vekt for noe marked, og begrunnelsen står synlig på dashbordet under tabellen,
ikke bare i koden.

**Publisering.** Kontrollerte først at repoet var foran artifacten: live versjon
var fra 15.12. kl. 15:42, og eneste endring på `dashbord/index.html` siden er
min i dag, så ingenting fra Cowork gikk tapt. Kontrolløren grønn før
publisering. Dashbordet er nå **versjon 93**.

Siden leser databasen, ikke `data.json`, så feltet ville stått skjult til
onsdag. `marked/tilstand` er derfor skrevet til databasen nå (versjon 1), og
feltet står på bordet med en gang. Onsdagsrutinen overskriver det med ferske
tall av seg selv.

Filer: `kontekst_tilstand.py`, `dashbord/index.html`, `notater/LOGG.md`.
For Cowork: dashbordet er på versjon 93. Hent den før du endrer noe der.

---

### 23.12.2026 16:24, Claude Code (Syklusbord-økten)

**TILSTANDSFELTET ØVERST I DASHBORDET, OG RYTMEANALYSEN PÅ 30 PROSENT.** To
bestillinger fra Frode.

**1. Rytmeanalysen på 30 prosent. Dette retter min egen rettelse 16:08.**
`sonde_kjor_rytme_terskel.py`. Jeg skrev 16:08 at musikkanalogien var målt på
feil skala. Det var delvis feil, og nyansen er viktig:

| Terskel | 0,08 | 0,15 | 0,20 | 0,30 | 0,40 |
|---|---|---|---|---|---|
| Puls | 9 m | 21 m | 25 m | 31 m | 61 m |
| **Asymmetri** | **5,3** | **6,1** | **6,0** | **6,7** | 9,1 |

**Pulsen er terskelavhengig. Asymmetrien er det ikke.** Den ligger på 5 til 7
uansett skala. Hovedfunnet fra i morges, at oppturer varer mange ganger lengre
enn nedturer, var altså ikke et artefakt.

Vendepunktene ved 0,30 er gjenkjennelige: 1987 (−36 % på 3 mnd), dotcom (−62 %
på 25) og finanskrisen (−75 % på 16). 2022 regnes som en dupp i oksemarkedet på
denne skalaen, ikke en egen nedtur.

Kriteriene: **A1 nei** (rå 6,7 ligger innenfor 2,2 til 26,2; båndet blir svært
vidt med bare 8 vendepunkter), **A2 nei** (0 av 2 tolkbare terskler utenfor),
**A3 ja** (lineært detrendet gir 10,7 mot bånd 0,7 til 7,1). Altså det samme
som i morges: rå pris skjuler asymmetrien, detrending avdekker den.

Jeg fant også en feil i min egen sonde: A2 var hardkodet til `False` i stedet
for å regnes ut. Rettet og kjørt på nytt. Dommen var uendret, men koden var feil.

**2. Tilstandsfeltet i dashbordet.** Ny `kontekst_tilstand.py`, etter mønsteret
til `kontekst_regime`. Skriver `tilstand.json`, kobles inn i
`shadow_challenger.py` før `dashbord/bygg`, tas med i `data.json` og tegnes
øverst i `index.html`, rett under helsevarselet (et varsel om manglende data
skal ikke gjemmes bak kontekst).

**To skalaer**, fordi sonden over viser at én terskel alene er misvisende:
syklus på 0,30 og kort sikt på 0,08. I dag: S&P og Oslo i langvarig opptur på
begge skalaer, gull i moden opptur strukturelt men **ung nedtur** taktisk.

**Ingen vekter i feltet**, selv om `tilstand.py` regner dem ut.
`sonde_kjor_varighet_marked` viste at mønsteret bak vektene bare besto for S&P.
En vekt for gull eller Oslo ville sett ut som et råd uten å ha belegg.

**To rettelser underveis:**
- Alderbøttene 3 og 12 måneder er laget for 0,08. På 0,30 ble **alt** «moden».
  Alderen måles nå mot seriens **egen medianbeinlengde** på samme terskel, så
  «moden» betyr det samme på begge skalaer.
- Feltet het `fra`, men var måneden vendingen ble **bekreftet**, ikke da beinet
  startet. På 0,30 er forskjellen et halvt år: bunnen i februar 2009 ble først
  bekreftet i august. Heter nå `bekreftet`.

**En tidsfelle som ville slått ut i praksis.** `index.json` stemples i UTC
(`pd.Timestamp.utcnow()` i priser.py), og `bygg.py` sammenligner
kontekstfilenes dato mot den. Første ukentlige kjøring går **00:48 UTC, altså
01:48 norsk tid**. Et norsk stempel ville lest en dag fram og blitt avvist
nettopp i den kjøringen som oftest kommer gjennom. Dokumentet har derfor to
stempler fra samme øyeblikk: `oppdatert` i UTC til sammenligningen og
`oppdatert_norsk` til visning.

**Ukentlig oppdatering er verifisert, ikke antatt.** Siden leser databasen, ikke
`data.json`, og onsdagsrutinens prompt fra 18.11 navngir bare ni
markedsdokumenter. Men `indekser_d`, lagt til 15.12 uten at prompten ble endret,
**ligger i databasen oppdatert i dag 06:02**. Rutinen kopierer altså alle nøkler
i `data.json`, så tilstand blir med uten at prompten må røres. Verifisert med
`db_list` mot artifacten. Prompten har et foreldet antall («ni markedsposter»,
nå elleve), men det er beskrivelse og ikke et filter.

Testet: modulen kjører, `krav_marked` godkjenner dokumentet og avviser tomt og
mangelfullt, kontrolløren er grønn, og feltet tegnes i både lys og mørk modus
uten sidefeil.

Filer: `kontekst_tilstand.py` (ny), `sonde_kjor_rytme_terskel.py` (ny),
`sonder/sonde_kjor_rytme_terskel.txt` (ny), `shadow_challenger.py`,
`dashbord/bygg.py`, `dashbord/index.html`, `sonder_ferdige.txt`,
`notater/LOGG.md`.
For Cowork: feltet kommer av seg selv på onsdag. Championen er uberørt.

---

### 23.12.2026 16:08, Claude Code (Syklusbord-økten)

**EGNE VARIGHETSINDIKATORER PER RÅVARE: NEI. OG TO RETTELSER AV MINE EGNE
KONKLUSJONER.** Frodes spørsmål: kan vi finne egne varighetsindikatorer for
hver råvare, basert på musikkanalogien?

`sonde_kjor_rytme_raavarer.py`. Sonden gjorde bevisst IKKE 18 egne regler: det
er 18 modeller på 20 til 60 effektive observasjoner hver, med seks bøtter og et
terskelvalg i hver. Den testet i stedet **én** hypotese på 15 grupper.

**Hypotesen besto mine registrerte kriterier, men faller på prosjektets eget.**
11 av 15 grupper positive (kravet var 10), gruppesnitt **+6,5 pp** mot bootstrap
−6,2 til +5,4. Men Championens beslutningsregel krever at et funn «holder også
uten den beste klyngen», og det kriteriet registrerte jeg ikke:

| Utelatt | Grupper | Snitt | Dom |
|---|---|---|---|
| ingenting | 15 | +6,5 pp | står |
| henryhub | 14 | **+4,7 pp** | **faller** |
| henryhub, laks | 13 | +2,7 pp | faller |

**Det holder ikke å fjerne én gruppe.** Funnet hviler på henryhub og laks.
Jeg registrerte svakere kriterier enn prosjektet krever, og det er min feil, ikke
dataenes.

**RETTELSE AV DEL 2, OG AV HELE RYTMEANALYSEN FRA I MORGES.** Sonden konkluderte
først at bordets holdetid på 24 måneder er 3 til 12 ganger lengre enn oppbeinene.
Det var feil, og feilen er terskelen. Median oppbein per terskel:

| Terskel | 8 % | 20 % | 30 % | 50 % |
|---|---|---|---|---|
| Median over alle | 5 m | 14 m | **19 m** | **30 m** |

**En 8-prosentsikksakk måler kortsiktig svingning, ikke sykluslengde.** En råvare
kan stige 200 % over fem år gjennom mange 8-prosentbein. Ved terskler som matcher
amplituden i ekte råvaresykluser, 30 til 50 %, er medianoppbeinet 19 til 30
måneder, og **bordets 24 måneder ligger midt mellom.** Holdetiden er godt valgt.

Dette rammer også rytmeanalysen av S&P i formiddag: «pulsen er 6 måneder» var en
egenskap ved 8-prosentterskelen, ikke ved markedet.

**Det som står:** oljeservice beveger seg genuint på en annen tidsskala, 23 mnd
ved 8 % og 110 mnd ved 30 %. Gull er tregest av de ekte råvarene, henryhub
raskest og mest synkopert (uran har høyest synkopering, 1,45).

**Svaret til Frode: nei.** Verken 18 egne regler eller den ene klasseregelen
holder. Filer: `sonde_kjor_rytme_raavarer.py` (ny),
`sonder/sonde_kjor_rytme_raavarer.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`. For Cowork: ingenting å gjøre. Championen er uberørt, og
holdetiden på 24 måneder er nå bekreftet som rimelig.

---

### 23.12.2026 16:01, Claude Code (Syklusbord-økten)

**GULLKILDEN FIKSET, OG VARIGHETSINDIKATOREN REPLIKERER IKKE.** To bestillinger
fra Frode 23.12.2026.

**1. Gullkilden.** `tilstand.py` brukte `GC=F` med 44 hull. Kilder prøvd:

| Kilde | Barer | Fra | Hull | Merknad |
|---|---|---|---|---|
| GC=F | 270 | 2000-08 | **44** | futures, 5 % fra spot |
| GLD, IAU, SGOL | 208-266 | 2004+ | 0 | ETF-kurs, ikke pris per unse |
| **Bordets egen serie** | **664** | **1971-08** | **0** | spot USD/unse |

Bordets serie vant på alle tre: lengst, hullfri og riktig vare. `tilstand.py`
leser nå `serier/priser_mnd.csv` for gull, og forlenger inneværende måned med
GLD sin bevegelse siden siste hele måned, der GLD bare brukes som forholdstall
og aldri som nivå.

**Fiksen endret svaret fullstendig.** Før: NED 0-3, friskt fall, 2 måneder,
full vekt. Etter: **NED 4-12, malende bjørn, 7 måneder, null vekt.** Den
hullete serien skjulte at gull toppet i mai 2026 på 4 587 og har falt 17,7 %
siden. Det er den verste bøtta, ikke den beste.

**2. Varighetsindikatoren på ni markeder.**
`sonde_kjor_varighet_marked.py`. Ni markeder i fire aktivaklasser, median
parvis korrelasjon 0,04 og effektivt 4,8 uavhengige, så de er genuint spredte.

**Bare S&P 500 består begge kriteriene. Åtte markeder faller.**

| Marked | NED 4-12 | Øvrige | V1 | V2 |
|---|---|---|---|---|
| S&P 500 | −11,6 % | +14,0 % | ja | **ja** |
| Nikkei 225 | **+12,6 %** | +5,2 % | nei | nei |
| Olje WTI | **+41,1 %** | +7,2 % | nei | nei |
| Kobber | +13,7 % | +8,8 % | nei | nei |
| Gull | −3,8 % | +7,9 % | ja | nei |
| Sensex | +6,8 % | +12,1 % | ja | nei |
| Lange stats | +0,2 % | +0,8 % | ja | nei |
| Dollarindeks | +2,4 % | −0,8 % | nei | nei |

**For råvarer er fortegnet motsatt, og det gir mening.** Olje gir +41,1 % etter
et langt fall. Et langvarig prisfall i en råvare ødelegger tilbud og setter opp
den neste oppturen. Det er jo nøyaktig Syklusbordets egen premiss. For aksjer
betyr et langt fall at noe er galt. To forskjellige mekanismer, og dataene
skiller dem.

Gull har også omvendt alderseffekt: OPP 13+ gir **+17,7 %**, den høyeste bøtta,
mot S&P der OPP 13+ er den laveste. Modne gulloppturer fortsetter. Momentum,
ikke tilbakevending, som passer et monetært aktivum.

**Konsekvens for `tilstand.py`:** vektene der er utledet av S&P og har nå ingen
støtte utenfor S&P. De bør leses som S&P-spesifikke i beste fall. Jeg bygget
indikatoren, og beviset undergraver den. Vektene er ikke endret, men dette står
nå i filhodet.

Filer: `tilstand.py`, `sonde_kjor_varighet_marked.py` (ny),
`sonder/sonde_kjor_varighet_marked.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`.
For Cowork: ingenting å gjøre. Championen er uberørt.

---

### 23.12.2026 15:52, Claude Code (Syklusbord-økten)

**RETTELSE AV INNSLAGET 15:44. CHALLENGEREN BLE IKKE LAGET, OG SKAL IKKE
LAGES.** Frode ba om den, jeg begynte, og stoppet da jeg leste Championens egen
begrunnelse i `priser.py` linje 237 til 254.

**Championen har allerede testet nøyaktig dette**, på 24 segmenter 2011 til
2026, der hver makrohendelse telles én gang og ikke én gang per segment:

| Regel | Klynger | Klyngemedian 24 mnd | p |
|---|---|---|---|
| Rå A over 80 alene | 4 | +8 % | 0,27 |
| Rå OG detrendet | 7 | +37 % | 0,014 |

Rå A alene lot seg ikke skille fra tilfeldige kjøpsdatoer.

**Min portsonde brukte feil enhet.** Den telte episoder per segment. Når
aluminium, kobber og sink flagger samme kvartal, er det én makrohendelse, ikke
tre. Jeg målte om igjen med makroklynge som enhet:

| Port | Segmentepisoder | Makroklynger | Klyngemedian | Andel over 0 |
|---|---|---|---|---|
| Rå A alene | 165 | 56 | +6,5 % | 59 % |
| Konjunksjonen | 123 | 48 | **+10,3 %** | 67 % |

Differansen blir **+3,8 pp**, som ville **bestått** P1-kravet på 3 pp som
månedsmedianen feilet med +1,3. Klyngekorreksjonen flytter altså resultatet i
Championens favør, ikke mot den.

**Og Championens frekvensinnvending holder:** rå A alene står åpen 44 % av
månedene for aluminium, 42 % for palmeolje og 40 % for henryhub. Med
konjunksjonen faller det til 6, 23 og 18 %. En port som står åpen 44 % av tiden
er en tilstand, ikke et signal.

**Konklusjon: innslaget 15:44 sin setning om at det er «grunnlag for å teste en
Challenger uten Ad-porten» er trukket tilbake.** Ad-porten har bedre
begrunnelse enn sonden min antydet, og sonden var dårligere konstruert enn
Championens egen test. Championen står uendret, og Ad-porten skal ikke røres.

Lærdommen for senere sonder i dette repoet: **enheten er makroklyngen, ikke
segmentmåneden.** Championens test fra 2026 gjorde det riktig; min gjorde det
ikke. Protokollen `protokoll_ad_regimer.md` har samme svakhet i §4, der
aggregeringen er per segment og per gruppe, men ikke per makrohendelse.

Filer: `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Ingen Challenger ble registrert.

---

### 23.12.2026 15:44, Claude Code (Syklusbord-økten)

**AD-PORTENS BIDRAG ER IKKE PÅVIST.** `sonde_kjor_ad_port.py`. Kriteriene sto
i filen før kjøring. Championen er uberørt.

Spørsmålet: tilfører Ad-leddet i bunnsonen noe rå A ikke har alene? Målt som
meravkastning 24 måneder fram, mot kurven som starter samme kalendermåned.

| Port | Måneder | Episoder | Median mer | Snitt mer | Andel over 0 |
|---|---|---|---|---|---|
| PA, rå A over 80 | 2108 | 165 | +7,6 % | +9,8 % | 63 % |
| PAD, Ad over 80 | 2185 | 185 | +4,7 % | +6,6 % | 58 % |
| PK, konjunksjonen | 1136 | 123 | **+8,9 %** | +13,0 % | 66 % |

| Kriterium | Resultat | Dom |
|---|---|---|
| P1, minst 3 pp bedre enn PA | **+1,3 pp** | ikke oppfylt |
| P2, begge halvdeler | A **−0,1 pp**, B +4,9 pp | ikke oppfylt |
| P3, utenfor bootstrapen | bånd −5,2 til +5,5 pp | ikke oppfylt |

**Konjunksjonen kaster 46 % av månedene og 25 % av episodene for å vinne 1,3
prosentpoeng som ikke kan skilles fra støy.** Og i sett A tilfører den
ingenting i det hele tatt, −0,1 pp. Hele gevinsten ligger i sett B.

**Snittet er fristende og ble holdt utenfor med vilje:** PK gir +13,0 % mot PA
sine +9,8 %, altså +3,2 pp, som ville passert P1. Medianen ble registrert som
avgjørende FØR kjøring nettopp fordi snittet i et kraftig overlappende utvalg
med 24 gangers overlapp domineres av noen få ekstreme episoder. Snittet
redder ikke funnet, og skal ikke få lov til det i ettertid.

Merk også: **PAD alene er svakere enn PA alene**, +4,7 mot +7,6 %. Det stemmer
med skårmålingen samme dag, der rå A var den sterkeste av de to.

**Hva dette IKKE sier.** Sonden isolerer Ad-leddet med C, B og D holdt utenfor,
og 123 episoder klumper seg i makroklynger, så det effektive antallet er lite.
«Ikke påvist» er ikke «påvist verdiløs».

**Hva det samlet peker mot.** Tre uavhengige målinger samme dag peker samme
vei: ingen detrendingsvariant slår R0 som skår, rå A sitt fortrinn som skår er
mekanisk, og Ad-porten tilfører ikke noe målbart. Det er nå grunnlag for å
TESTE en Challenger uten Ad-porten, med egen startdato. Det er ikke grunnlag
for å endre Championen, og Frode avgjør om Challengeren skal lages.

Filer: `sonde_kjor_ad_port.py` (ny), `sonder/sonde_kjor_ad_port.txt` (ny),
`sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre.

---

### 23.12.2026 15:38, Claude Code (Syklusbord-økten)

**REGELFAMILIEN KJØRT: INGEN REGEL FORETREKKES. R0 STÅR.**
`sonde_kjor_ad_regimer_fase2.py`, protokoll §3 til §7. Både Frodes idé om
regimeforankring og min BOCPD-variant er forkastet av egne kriterier.

| Regel | Alle | Sett A | Sett B | Før 2000 | Fra 2000 |
|---|---|---|---|---|---|
| R0, dagens | +0,208 | +0,156 | +0,267 | +0,218 | +0,228 |
| **RA, ingen detrending** | **+0,298** | +0,243 | +0,361 | +0,290 | +0,315 |
| R1, rullende 20 år | +0,215 | +0,156 | +0,281 | +0,211 | +0,211 |
| R2, regimeforankret K 3,0 | +0,180 | +0,150 | +0,214 | +0,182 | +0,180 |
| R3, BOCPD λ 120 | +0,151 | +0,103 | +0,207 | +0,138 | +0,180 |

**R2 og R3 er DÅRLIGERE enn dagens metode** på primærmålet, R3 dårligst av
alle fem. Men metningsdiagnosen viser at de gjør jobben de ble foreslått for:
andel over 95 faller fra 11,5 % til 6,3 og 7,8 %, og lengste sammenhengende
strekk fra 73 måneder til 28 og 24. **Å fjerne metningen koster prediktiv
kraft.** Det er funnets mest nyttige setning.

**RA klarte B1 til B3** og slo R0 med +0,087 til +0,094 i begge sett og begge
tidshalvdeler. Det så ut som at detrendingen er aktivt skadelig.

**Men B4 falt, og kontrollen snudde konklusjonen.** Blokk-bootstrapen gir RA
minus R0 på **median +0,114**, med 5 til 95 % fra +0,058 til +0,174. Den ekte
differansen er **+0,090**, altså innenfor båndet og under medianen. Fortrinnet
rå A har over detrendet A er **mekanisk**: det er hva en hvilken som helst
serie med samme volatilitetsklynging gir, og de ekte dataene viser litt
mindre av det enn tilfeldigheten. Uten C1 ville konklusjonen blitt «dropp
detrendingen», som er en stor, dyr og gal beslutning.

**Viktig begrensning:** protokollen målte Ad som kontinuerlig skår, ikke som
porten bordet faktisk bruker (rå A over 80 OG Ad over 80). Dette sier derfor
ikke at bordets Ad-port er verdiløs. Det sier at ingen detrendingsvariant slår
dagens som skår, og at rå A sitt tilsynelatende fortrinn er mekanisk.

BOCPD-implementasjonen er testet på syntetisk serie med kjente brudd: fant
bruddet ved t=200 nøyaktig, og et middelskift mindre enn ett standardavvik ved
t=400 med 13 observasjoners forsinkelse. Gamma-konstantene i Student-t måtte
med; de kanselerer ikke på tvers av løpelengder.

Filer: `sonde_kjor_ad_regimer_fase2.py` (ny),
`sonder/sonde_kjor_ad_regimer_fase2.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`.
For Cowork: ingenting å gjøre. Championen er uberørt, og skal forbli det:
undersøkelsen ga ingen grunn til å endre noe.

---

### 23.12.2026 15:31, Claude Code (Syklusbord-økten)

**TEST NULL BESTÅTT: Ad predikerer som kontinuerlig skår.**
`sonde_kjor_ad_regimer.py`, etter `notater/protokoll_ad_regimer.md` §2.
Kriteriene sto registrert før kjøringen.

Rangkorrelasjon mellom R0-skåren og **meravkastningen** 24 måneder fram, altså
mot den likevektede kurven som starter samme kalendermåned, aggregert per
segment, så per gruppe, så på tvers av grupper:

| Kriterium | Resultat | Dom |
|---|---|---|
| T0a, snitt minst +0,10 | **+0,208** | oppfylt |
| T0b, begge halvdeler | A +0,156, B +0,267 | oppfylt |
| T0c, utenfor C1 | bootstrap −0,024 til +0,153 | oppfylt |

**Tre ting som må leses sammen med tallet:**

1. **Bootstrapens median er +0,068, ikke null.** Skåren og avkastningen kommer
   fra samme prisbane, så nullhypotesen er positiv i utgangspunktet. Den ekte
   effekten over nullen er derfor **+0,14**, ikke +0,21. Uten C1 ville tallet
   sett dobbelt så sterkt ut.
2. **Sett A klarer så vidt kontrollen** (+0,156 mot 95-persentilen +0,153),
   mens sett B klarer den godt (+0,267). Aggregatet bæres av sett B. Det er
   motsatt av det vanlige overtilpasningsmønsteret, men verdt å vite.
3. **Tre segmenter er negative:** tinn −0,243, gull −0,096, oljeservice −0,037.
   Tinn var også det eneste skjøre segmentet i trendvindusonden samme dag, så
   det er andre gang tinn skiller seg ut. Oljeservice nær null stemmer med at
   Ad der er mettet og dermed uinformativ. Gull negativt er rimelig: det er et
   monetært aktivum, ikke en forbruksråvare med tilbudsrespons.

Sterkest: kull +0,543, henryhub +0,528, aluminium +0,459, nikkel +0,417.

**Implementasjonen er verifisert:** den raske lukkede OLS-formen er bit for bit
identisk med `priser.py` sin `expanding_pct_detrend`, største avvik 0,00e+00 på
uran, kobber og laks. Nødvendig fordi C1 krever 400 replikater.

Neste steg etter protokollen er §3, regelfamilien RA, R1, R2, R3 mot R0. Ikke
kjørt ennå.

Filer: `sonde_kjor_ad_regimer.py` (ny), `sonder/sonde_kjor_ad_regimer.txt`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Championen er uberørt.

---

### 23.12.2026 15:23, Claude Code (Syklusbord-økten)

**PROTOKOLL REGISTRERT: `notater/protokoll_ad_regimer.md`.** Kriteriene for
Ad-undersøkelsen står skrevet FØR første kjøring. Championens 16 fryste filer
endres ikke av protokollen, uansett utfall.

**Test null først, alene:** predikerer Ad noe som helst som kontinuerlig skår?
Bordets bevisgrunnlag er flaggbasert med sju makroklynger, men som skår har Ad
rundt 8 700 segmentmåneder. Faller test null, stopper undersøkelsen, og det er
i seg selv et resultat.

**Fem regler, lukket familie:** R0 dagens metode, RA ingen detrending (gulvet),
R1 rullende 20 år, R2 regimeforankret med K 3,0, R3 BOCPD med λ 120. Vinner RA,
er detrendingen pynt som skår, og det skal rapporteres like tydelig.

**Primærmålet er MERavkastning**, ikke råavkastning: differanse mot den
likevektede kurven av alle segmenter som starter samme kalendermåned. Det er
definisjonen, ikke et tillegg, og grunnen er midtgruppesonden samme dag, der
hele fortrinnet var kalenderklynging.

**Gruppestrukturen, målt i dag:** median parvis korrelasjon mellom segmentenes
realprisendringer er bare **0,12**, og effektivt antall uavhengige er **10,3**
av 18. Bare to reelle klynger: brent/wti på 0,91 og aluminium/kobber/sink på
rundt 0,50. Segmentene er altså mer uavhengige enn jeg antok. 15 grupper, og
treff telles per gruppe, aldri per segment.

Segmentsplitten er hovedsplitten og er skrevet ut i protokollen: sett A har 8
grupper (11 segmenter), sett B har 7. Tidssplitt ved 2000-01 er sjekk nummer
to.

Protokollen sier også hva den **ikke** kan svare på: forskjellen mellom R2 og
R3 vil sannsynligvis drukne i støy.

Filer: `notater/protokoll_ad_regimer.md` (ny), `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Ingen kjøring er gjort ennå.

---

### 23.12.2026 15:07, Claude Code (Syklusbord-økten)

**REGIMEFORANKRET DETRENDING MÅLT: VESENTLIG HISTORISK, NULL I DAG.**
`sonde_kjor_regimeforankret_ad.py`, Frodes idé 23.12.2026: la detrendingen
nullstilles ved hvert brudd og bygge historikk så lenge regimet varer, i
stedet for én rett linje gjennom hele historien. Kausal bruddregel: brudd når
residualet overstiger K ganger regimets egen spredning. Kaldstart under 36
måneder faller tilbake på dagens metode.

| K | Bunnsone ulik | Segmenter som endrer dom i dag |
|---|---|---|
| 2,5 | 8,46 % | 0 |
| 3,0 | 6,97 % | 0 |
| 4,0 | 4,33 % | 0 |

Kriteriet V1 (minst 5 prosent) er oppfylt ved K 2,5 og 3,0, så **historisk
ville det endret beslutninger**. Men ingen segmenters dom endrer seg i dag, på
noen K, akkurat som i trendvindusonden samme dag.

**Den gjør jobben den ble foreslått for:** oljeservice går fra Ad 98 til 30
ved K 2,5 og 34 ved K 3,0. Metningen forsvinner, fordi regimet nullstilles
etter bruddet i 2014 i stedet for å måle mot en linje trukket gjennom det.
Men segmentet får fortsatt ingen bunnsone, siden rå A aldri når 80.

**Knotten er farlig følsom, og det er hovedinnvendingen.** Antall brudd
svinger voldsomt med K: gull 8 brudd ved 2,5 og 0 ved 3,0, uran 12 ved 2,5 og
0 ved 4,0. En modell bygget på dette trenger en prinsipiell bruddregel, for
eksempel bayesiansk online changepoint med prior på regimelengde, ikke en
terskel valgt i ettertid.

Championen er uendret.

Filer: `sonde_kjor_regimeforankret_ad.py` (ny),
`sonder/sonde_kjor_regimeforankret_ad.txt` (ny), `sonder_ferdige.txt`,
`notater/LOGG.md`.
For Cowork: ingenting å gjøre.

---

### 23.12.2026 10:32, Claude Code (Syklusbord-økten)

**MIDTGRUPPEN ER FORKASTET, OG DET VAR KALENDEREN.**
`sonde_kjor_midtgruppen.py`, Frodes bestilling 23.12.2026. Kriteriene sto i
filen før kjøring. Tre av fire falt.

Vedvarenhetssonden hadde funnet at måned 7 til 24 i en rekke over 80 ga median
+5,4 prosent over 12 måneder. Sonden ble bygget med én kontroll som kunne
avlive den: meravkastning mot kurven, altså mot det likevektede snittet av
ALLE atten segmentene som starter i nøyaktig samme kalendermåned.

**Resultatet er så rent som det blir:** midtgruppens råtall er +5,4 prosent,
men kurven i de samme månedene ga +7,5. Meravkastningen er **−0,0 prosent**.
Hele fortrinnet var at midtgruppens måneder klumper seg i perioder der alle
råvarer steg. Signalet målte epoken, ikke tilstanden.

Og den gamle gruppen, som jeg i går trodde var den svakeste, kommer best ut
på meravkastning: +2,7 prosent, over kurven i 54 prosent av tilfellene.

Kriteriene: K1 falt (−0,0 mot kravet +3,0), K3 falt (−0,6 før 1996 og +3,1
etter, altså bare i den ene halvdelen), K4 falt (+2,7 i den ene
segmenthalvdelen og −1,1 i den andre). Bare K2 besto, 9 segmenter mot 7, og
det er for tynt til å bære noe alene.

**Saken er slutt. Funnet fra vedvarenhetssonden skal ikke brukes til noe.**

Lærdommen er verdt å ta vare på, for den gjelder flere av sondene i dette
prosjektet: et råtall som ser sterkt ut, må sammenlignes med hva alt annet
gjorde i de samme månedene. Uten den kontrollen måler man kalenderen. De to
foregående sondene i dag sammenlignet bare grupper med hverandre, aldri med
noe utenfor.

Tre sonder på en dag, alle med kriterier satt før kjøring, og alle tre felte
dom mot hypotesen som utløste dem. Championen er uendret etter alle tre.

Filer: `sonde_kjor_midtgruppen.py` (ny), `sonder/sonde_kjor_midtgruppen.txt`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre.

---

### 23.12.2026 10:25, Claude Code (Syklusbord-økten)

**KILDEKOLONNEN I `uran_futures_uke.csv` ER PÅ PLASS.** Gjennomgangen
11.11.2026 punkt 11 ba om den, og den manglet fortsatt. Fila har nå tre
kolonner: `dato,uxc2,kilde`. De 956 radene er fylt bakover etter grensene som
alt sto dokumentert i toppen av `kontekst_uran.py` og i loggen 04.11.2026:

- `uxc_fut2`, 946 rader, til og med 2026-09-20: UxC-futures, NEST nærmeste
  kontrakt, lastet opp for hånd 24.09.2026.
- `uxf_fut1`, 2 rader, 2026-10-11 og 2026-10-18: Yahoo UX=F, NÆRMESTE
  kontrakt. Uken 2026-10-25 mangler fordi UX=F sto stille.
- `sprott`, 8 rader, fra 2026-11-01: Sprott Physical Uranium Trust,
  sammensatt spot.

Altså tre regimer, ikke to som gjennomgangen antydet. De to ytterpunktene
måler heller ikke det samme: `uxc_fut2` er en futureskontrakt, `sprott` er
spot.

**DET KRITISKE: KOLONNEN MÅ ALLTID STÅ SIST.** `uran_kilde.py`, som er en av
Championens 16 hashede filer, leser fila med `pd.read_csv(...).iloc[:, :2]`,
og `helse.py` med `l.split(",")[0]`. Begge tåler en kolonne lagt til bakerst,
og ingen av dem tåler en ny kolonne satt inn foran verdien. Dette står nå både
i filhodet og i docstringen til `oppdater()`. **Sett aldri inn en kolonne
foran `uxc2`.**

Kontrollert før og etter: den fryste leseren gir 224 måneder og siste verdi
89,8533 i begge tilfeller, og `pandas.Series.equals` er sann. `helse.py` gir
samme siste dato. Ingen av de fryste filene er endret, og Championens hash er
uberørt, slik filhodet alltid har sagt at den ville være.

**`kontekst_uran.py` skriver kolonnen framover.** `siste_notering()` gir nå
(pris, dato, kilde), så det logges hvilken kilde som faktisk svarte, ikke
hvilken som skulle ha svart. `oppdater()` oppgraderer også en gammel
tokolonners header automatisk.

**To brudd på tidsregelen rettet i samme fil, begge forhåndseksisterende:**
`dt.date.today()` i aldersvakten for noteringen og i feltet `laget` i
`uran_kontrakt.json` er byttet til `dt.datetime.now(OSLO).date()`. Datoen
dashbordet viser er dermed norsk, ikke maskinens.

Filer: `uran_futures_uke.csv`, `kontekst_uran.py`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Ingen skår eller regel er endret.

---

### 23.12.2026 07:47, Claude Code (Syklusbord-økten)

**TRENDVINDUET I DETRENDET A: MÅLT, OG METODEN STÅR.**
`sonde_kjor_trendvindu.py`, Frodes bestilling 23.12.2026 etter at oljeservice
viste detrendet A på 98 med rå A på 46. Forslaget sto i gjennomgangen
11.11.2026 punkt 11. Kriteriene sto i filen før kjøring.

**Dommen er at dagens voksende trendvindu IKKE er vist fragilt.** Kravet var
minst tre fragile segmenter, altså mettet under voksende vindu og ikke under
rullende tjueårsvindu. Bare ett ble det: tinn. Medianandelen måneder med Ad
på 80 eller mer er 28 prosent under dagens metode og 26 under rullende, altså
begge godt under grensen på 40 som var satt på forhånd. Funnet i oljeservice
står som et enkelttilfelle.

**Det viktigste funnet er likevel beroligende, og det gjelder tokomponentkravet
fra 11.11.2026:** for oljeservice ville bunnsonen stått på i 0,0 prosent av
månedene under ALLE tre metodene, fordi rå A aldri kommer over 80. Det samme
gjelder kull. Kravet om at BÅDE rå og detrendet A skal over 80 fanger altså
nøyaktig denne feilmåten. En mettet Ad alene gjør ingen skade.

**Ingen segmenter endrer dagens dom** ved bytte av vindu. Men enkelttallene
flytter seg mye: oljeservice fra 98 til 30, nikkel 79 til 47, WTI 75 til 27,
og uran fra 28 til 80 med tiårsvindu. Målet er altså følsomt for vindusvalget
selv når den binære dommen ikke endres. Det bør stå i metodeteksten.

**Én ting kriteriene IKKE fanget, og som ikke skal brukes til å flytte dem
etterpå:** oljeservice er det eneste segmentet med en PÅGÅENDE rekke over 80,
135 måneder og fortsatt løpende. Alle de sytten andre står på 0. Tinn hadde en
lengre rekke, 159 måneder, men den er avsluttet. Vedvarenhet, ikke andel, er
altså det som skiller oljeservice ut. En senere sonde kan forhåndsregistrere
på vedvarenhet i stedet. Denne sonden gjorde det ikke, og dommen står som den
ble satt.

**Tinn er den ene oppfølgingen:** andel over 80 faller fra 41 til 32 prosent,
og bunnsonen fra 26 til 9 prosent med rullende vindu. Det er en stor endring
for ett segment.

Championen er uendret, slik sonden sa på forhånd at den ville være.

Filer: `sonde_kjor_trendvindu.py` (ny), `sonder/sonde_kjor_trendvindu.txt`
(ny), `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre. Ingen skår, regel eller rutine er endret.

---

### 16.12.2026 08:46, Claude Code

**CHALLENGER_INDEKSER_D_V1 OG D-GRAFEN ER PUSHET (aaa9a32), MEN ETTER UKENS
KJØRING.** Frodes «Ja, push» kom etter at kjøringen i morges hadde gått, så
prøvekjøringen 16.12 ble det ikke noe av. Commiten ble lagt oppå
morgenens automatiske commits uten konflikt, og `test_shadow_oos.py` ga 0
feil. Kontrollen av challenger_indekser_d_v1 fant ingen avvik.
**Den andre økten må vite:** første kjøring av `kontekst_indekser_d.py` i
Actions er 23.12, samme dag som Challengeren starter, og også første gang
xlrd installeres. Se ukerapporten 23.12 for linjene «kontekst
serier/indekser_d.json: skrevet» og «challenger challenger_indekser_d_v1».
Grafen i dashbordet viser tallene fra 15.12 fram til da. Filer:
`notater/LOGG.md`.

### 15.12.2026 15:42, Claude Code

**CHALLENGER_INDEKSER_D_V1 REGISTRERT (START 23.12.2026), OG GRAF OVER
INDEKSENES D I DASHBORDET (VERSJON 92).** Frodes bestillinger: «Lag en
Challenger for D med 24 måneders holdetid» og, underveis, «Lag en egen graf
for indeksenes D i dashbordet. Historikk fra 1990».
- **Regelen** (`challengers/indekser_d.py`, frosset): tre nye segmenter,
  indeks_spx, indeks_ndx og indeks_oslo. bottom_zone ved D ≥ 60, og for S&P
  i tillegg at Shillers Excess CAPE Yield ikke ligger i den dyreste
  tredjedelen.
- **D** er bordets formel, kopiert inn i regelen. Den er kontrollert mot
  sonden: største avvik er 0,000006 over 1123, 430 og 499 måneder.
- **Nivå 60** er det laveste nivået der S&P 500 hadde nok episoder til at
  kravene kunne prøves. Nivå og holdetid er valgt in-sample, og det står i
  spesifikasjonen.
- **Spesifikasjonen:** `challengers/spes_indekser_d_v1.json`. Registrert med
  `shadow_challenger.py registrer`, som skrev
  `config/challengers/challenger_indekser_d_v1.json` og en linje i
  `shadow/model_registry.csv`.
- **Avgjøres** først når tre nye makroklynger har modnet på 24 måneder. Med
  i snitt én episode per tiår per indeks kan det ta mange år.
- **Data:** `kontekst_indekser_d.py` henter tallene og skriver
  `serier/indekser_d.json`:
  - månedsslutt og andel uker under 200-dagers snitt for ^GSPC (fra 1927),
    ^NDX (fra 1985) og Oslo (Ødegaard VW fra 1980, lenket til OSEBX fra
    2013);
  - Shillers ECY;
  - siste kurs for SPY, QQQ, OSEBX.OL og USD/NOK.
  Dagens bar tas ikke med før børsen har stengt (`ferdige()`: New York
  16:00 lokal tid, Oslo 16:20). Feiler en kilde, beholdes forrige del med
  sin gamle dato, og Challengeren setter da bottom_zone til NULL.
- **Rekkefølgen:** modulen kalles FØR Challengerne i `shadow_challenger.kjor`
  (ny forløkke), så de leser ukens fil.
- **Utfallet:** papirene står ikke i `logg/kurser_uke.csv`, så
  `shadow_utfall` vil skrive mangler_kurs for dem. Utfallet regnes av
  kursene i Challengerens egne ukesnapshots, og det står i spesifikasjonen.
- **Grafen:** modulen skriver også `indekser_d.json` (D per indeks fra 1990,
  med Challengerens egen D-funksjon). `dashbord/bygg.py` tar den med som
  markedsdokumentet `indekser_d`, og onsdagsrutinen kopierer alt under
  «marked» generisk.
- **Dashbordet:** ny seksjon i `dashbord/index.html` etter regimeboksen, med
  tallene fra i dag innbakt (`INDD_SEED`) og overstyrt av databasen. Også
  lagt til: meta-taggen `claude:search`. `kontroller.py` er i orden, siden
  er sett i nettleser, og den er publisert som versjon 92 (1797345759-67ff).
- **I dag:** D er 14,8 for S&P 500 (ECY dyr), 30,9 for Nasdaq og 1,6 for
  Oslo. Ingen signal.
- **Tester:** `test_shadow_oos.py` 0 feil, og ingen frosne filer er endret.
- **Avvik i miljøet:** xlrd er lagt i `requirements.txt` (`>=2.0,<3.0`).
  `miljo_logg.py` kan melde den som ny pakke, og
  `config/miljo_kjent.json` oppdateres når første kjøring har vist
  versjonen.
**Den andre økten må vite:** alt må pushes før 23.12, helst før 16.12 06:45,
så datafila og dokumentet prøves i Actions først. Filer:
`kontekst_indekser_d.py`, `challengers/indekser_d.py`,
`challengers/spes_indekser_d_v1.json`,
`config/challengers/challenger_indekser_d_v1.json`,
`shadow/model_registry.csv`, `shadow_challenger.py`, `requirements.txt`,
`serier/indekser_d.json`, `indekser_d.json`, `dashbord/bygg.py`,
`dashbord/index.html`, `notater/OVERLEVERING.md`.

### 15.12.2026 15:30, Claude Code

**D-SONDEN FOR AKSJEINDEKSER: INGEN NIVÅER, MEN ET TYDELIG MØNSTER.** Frode
spurte om andre måter å få indekser inn på bordet. Forslaget var bordets
kapitulasjon D på indeksen, med verdsettelse som tilleggskrav. Bestillingen
var «Ja, kjør sonden med D og verdsettelse».
- **Oppsett:** `sonde_kjor_indekser_d.py` (kriterier øverst, skrevet før
  kjøring). `d_serie` kontrolleres mot `kontekst_miners._d`.
- **Indeksene:** ^GSPC fra 1927 og ^NDX fra 1985. Oslo er Ødegaards
  verdivektede indeks fra 1980, lenket til OSEBX fra 05.03.2013 (overlappet
  har korrelasjon 0,98).
- **Tilleggskravet for S&P:** Shillers Excess CAPE Yield utenfor den dyreste
  tredjedelen.
- **Nivåene T = 40 til 90 ble valgt etter at episodene var talt,** uten at
  utfallene var sett. Vanlige krav, holdetider 1 til 60 måneder.
- **Resultat:** ingen nivåer består. På 12 måneder ligger medianen under
  grunnraten der bunnen trakk ut: S&P i andre halvdel (D ≥ 60: +7,6 mot
  +12,1), Oslo 1987 til 1991, Nasdaq 2000/01. På 24 til 36 måneder er
  signalet over grunnraten nesten overalt.
- **Verdsettelseskravet** flytter S&P-signalet fra 2001 til juli 2002 og gir
  100 prosent positive i andre halvdel, men 12 måneder er fortsatt under.
- **Oslo fra 1993:** 5 episoder, +27,9 prosent på 12 måneder mot +14,3.
- **I dag:** D 5,8 for S&P, 20,6 for Nasdaq og 1,8 for Oslo.
**Den andre økten må vite:** ingenting er endret på bordet. En regel med 24
måneders holdetid vil være valgt etter å ha sett utfallene; den må
eventuelt prøves som Challenger eller som ny, forhåndsregistrert sonde.
Filer: `sonde_kjor_indekser_d.py`, `sonder/indekser_d.txt`,
`sonder/indekser_d.json`, `sonder_ferdige.txt`,
`notater/2026-12-15_indekser_verdsettelse.md`.

### 15.12.2026 15:24, Claude Code

**SONDEN FOR NASDAQ-100 OG OSLO: INGEN NIVÅER ANBEFALES.** Frodes bestilling:
«Kjør sonder for nasdaq og oslo også». `sonde_kjor_indekser_ndx_oslo.py` har
de samme kravene, formene (A og Ad ≥ T, Ad ≥ T, T 70 til 90) og holdetidene
(1 til 60 måneder) som CAPE-sonden.
- **Signal:** P/E fra WorldPERatio i fondsperioden (QQQ fra 1999, NORW fra
  2010).
- **Utfall, nominelt:** QQQ med ^NDX som kontroll, og OSEBX.OL (fra 2013) med
  NORW som kontroll. Bare lukkekurser.
- **Tid:** `tidskontroll.py` ble kjørt først (0 feil). Signalet handles ved
  utgangen av måneden etter, fordi P/E-en er kjent tidligst 22:00 norsk tid
  (21:00 i ukene med ulik sommertid), etter at Oslo har stengt.
- **Lærdommen fra masse og CAPE er brukt:** episodene ble talt FØR
  kriteriene ble skrevet (uten å se på utfall). Det står i toppen av fila at
  K1 ikke kan prøves (Nasdaq 3 episoder, alle i første halvdel, Norge 1 til
  2), og kravene ble ikke endret.
- **Resultat Nasdaq:** episodene (2004, oktober 2008, 2010) ga +34,6 prosent
  på 12 måneder mot +12,9. De 37 månedene signalet sto på, ga derimot +10,2
  mot grunnraten +19,0.
- **Resultat Oslo:** «A og Ad ≥ 80» har én episode (april 2022), −6,9
  prosent på 12 måneder mot +11,5. Månedene signalet sto på, ligger under
  grunnraten på 12 måneder.
- **Kontrollene på WorldPERatios hele serier** (ukjent kilde før fondene) er
  blandet til dårlige.
**Den andre økten må vite:** ingenting er endret på bordet. Sonden står i
`sonder_ferdige.txt`. Filer: `sonde_kjor_indekser_ndx_oslo.py`,
`sonder/indekser_ndx_oslo.txt`, `sonder/indekser_ndx_oslo.json`,
`sonder_ferdige.txt`, `notater/2026-12-15_indekser_verdsettelse.md`.

### 15.12.2026 15:18, Claude Code

**NASDAQ-100 OG NORGE INN I `kontekst_indekser.py`, OG CAPE-SONDEN FOR S&P 500.**
Frodes bestillinger: «Vi trenger vel ukentlige tall ... Søk bredere» og «Test
S&P med cape som sonde. Vanlige krav: test ulike nivåer for signal og flere
holdetider».
- **Bordet regner månedlig** (60 måneders minimum, 120 måneders vindu), så
  ukentlige tall trengs ikke; det som avgjør, er lengde og lik metode.
- **WorldPERatio** legger hele månedsserien i sidekoden, med siste måned
  oppdatert daglig. Nasdaq-100 (QQQ) brukes fra 1999-03 og MSCI Norway (NORW)
  fra 2010-11, bare fra fondenes start. Grunnen er at nettstedets S&P 500 er
  Shiller til 1992 og SPY fra 1993, med 23 prosent lavere nivå og helt feil i
  2008/09, og kilden før fondene er ukjent. Nasdaq kontrollert mot Siblis
  (november 28,53 mot 28,61) og ChartRow (23,89 mot 23,7). Samme nettsted
  viser åpenbart feil P/E for Emerging Markets (4,2) og Brasil (0,25), så fila
  har `hopp_siste_mnd_pst`. MSCI Norway er ikke OSEBX.
- **Prøvd uten hell:** GuruFocus og Trendonify (403), S&P DJIs regneark (403),
  multpl (nekter tilkobling) og VCP Scanner (fra 2021, avviker). Ingen gratis
  P/B-historikk funnet for noen indeks.
- **Sonden `sonde_kjor_cape_spx.py`** (kriterier øverst, skrevet før
  kjøring): bordets A og Ad på CAPE punkt i tid, inntjening forskjøvet seks
  måneder, T 70 til 90, holdetider 1 til 60 måneder, utfall real
  totalavkastning. **Ingen nivå anbefales: alle regler har for få episoder.**
  Før 1956 er det 4 til 11 episoder, etter 1956 bare 1 til 3 (1974, 1977,
  1984, 2009), og fra 1993 nesten ingen. Beskrivende er det første halvdel
  sterk: «A og Ad ≥ 80» ga +46,5 prosent på 24 måneder mot +15,3 for alle
  måneder. Utskrift i `sonder/cape_spx.txt` og `.json`. Sonden står i
  `sonder_ferdige.txt` fra start, fordi xlrd ikke finnes i Actions.
**Den andre økten må vite:** modulen er fortsatt ikke koblet inn. Samme lærdom
som for masse: kravet om episoder per halvdel ble ikke sjekket mot antall
episoder før kjøring. Filer: `kontekst_indekser.py`, `indekser.json`,
`sonde_kjor_cape_spx.py`, `sonder/cape_spx.txt`, `sonder/cape_spx.json`,
`sonder_ferdige.txt`, `notater/2026-12-15_indekser_verdsettelse.md`.

### 15.12.2026 15:16, Claude Code

**VERDSETTELSE AV AKSJEINDEKSER MED A, Ad OG Ar, BARE S&P 500 HAR DATA.**
Frodes bestilling: «Kan vi beregne en rå A for indekser som OSEBX, SP og
Nasdaq basert på P/E og P/B. Og så hente ut detrendet a og rullende a fra
denne?» Ny `kontekst_indekser.py` (kriteriene K1 til K5 øverst, skrevet før
kjøring) skriver `indekser.json` i roten. A, Ad og Ar er importert fra
`kontekst_miners` (kopi av de frosne formlene i `priser.py`) og brukt på
log(P/E) per måned, uten deflatering. Kilder kartlagt:
- S&P 500 P/E: Shillers ie_data.xls, månedlig 1871-01 til 2026-09. P/E
  25,95, A 7,1, Ad 17,8, Ar 39,2, median 15,08.
- S&P 500 CAPE fra samme fil, 1881-01 til 2026-12, som nærmeste alternativ
  til P/B: 38,33, A 2,2, Ad 5,4, Ar 11,7.
- S&P 500 P/B: multpl.com (eneste gratis kilde) nektet tilkobling herfra og
  fra en annen maskin. Nasdaq-100 og Composite: ingen gratis månedshistorikk
  (Siblis betalt, ChartRow bare dagens tall). OSEBX: Börsdata krever konto.
  Alle fem står som «mangler» i fila med grunn og alternativ, uten tall.
Forbehold: etterfølgende P/E er høyest i krakkene (desember 2008 P/E 59, A 0),
fordi inntjeningen faller raskere enn kursen. CAPE har ikke den feilen.
**Den andre økten må vite:** modulen er IKKE i kontekstlista i
`shadow_challenger.py` og ikke i `dashbord/bygg.py`. Skal den inn, må `xlrd`
først legges til i `requirements.txt`. Ingen frosne filer endret,
`test_shadow_oos.py` 0 feil. Filer: `kontekst_indekser.py`, `indekser.json`,
`notater/2026-12-15_indekser_verdsettelse.md`.

### 15.12.2026 15:09, Claude Code

**HYDRO-FANEN FORKLARER HVERDAGER UTEN NATTKURS, REGELEN ER UENDRET.** Frodes
valg etter aluminiumssonden: «Rett bare teksten og push». `dram_dashbord.py`:
`instrument()` regner tallet signalkortet ville vist for dagens ferdige vindu
(siste kurs i vinduet uansett alder) når regelen mangler nattall, og
`kommando()` sier da «Ingen ordre i dag» med forklaringen at kontrakten ikke ble
handlet nær åpning, og at samleren ikke skal kjøres på nytt. «Kjør samleren på
nytt» står bare igjen når også kortets tall mangler. Mandagsteksten går foran.
Kjørt lokalt 15:08: Hydro får den nye teksten med -0,14 prosent, de fem andre
blokkene er uendret, dokumentet 219 kB. `tidskontroll.py` 0 feil.

### 15.12.2026 15:06, Claude Code

**ALUMINIUMSHULLENE: SONDEN BESTOD IKKE, SAMLEREN ER IKKE ENDRET.** Frode ba
om å rette hullene på hverdager. `sonde_kjor_alu_hverdag.py` (kriteriene K1 til
K4 øverst, skrevet før kjøring, `tidskontroll.py` kjørt først) prøvde å bruke
siste kurs inne i vinduet uansett alder, slik signalkortet alt gjør, med
startkursens tretimersgrense uendret. K1: mandager fortsatt 0, tirsdag til
fredag fra 412 til 460 dager av 479. K2 nei: 17 handler, 52,9 %, +0,17 % mot
kravet 55 % og +0,20 % (gammel utregning 16, 56,2 %, +0,20 %). K3: 48
gjenvunne dager, én handel blant dem, tap. K4: ingen nye handler etter
01.12.2026. Utskrift: `sonder/sonde_kjor_alu_hverdag.txt`.

**Den andre økten må vite:** kortet og ordren regner fortsatt ulikt på
hverdager uten nattkurs nær 09:00. Hva som gjøres, er Frodes avgjørelse.

### 15.12.2026 14:38, Claude Code

**DOKUMENTET TIL NATTSIGNALER ER KRYMPET FRA 461 TIL 218 kB.** Frode spurte
hvilket dokument som var for stort, og sa «Ja, gjør det». Databasebeskrivelsen
sier at et dokument kan være høyst 256 KiB, og `data/dram` var 307 kB kompakt.
Skrivingen har gått likevel, men det er ikke sjekket om siden leser det.

- `dram_dashbord.py`: `instrument()` runder `aapen` og `lukk` til fire
  desimaler, og `bygg()` flytter dagradene fra hver blokk til `dager` på
  toppnivået, der hukommelsen og rutinenes sjekk alltid har lest dem. Siden
  brukte aldri radene i blokkene. NHY.OL lagres én gang, ikke to.
- Kjørt lokalt 14:3x: 218 288 byte med innrykk, 130 859 kompakt. Alle seks
  blokkene bygges uten feil, og simuleringen og renters rente er like som før
  (TGS 53 handler, +2 340 euro, 12 493 euro).
- Funnet underveis og IKKE rettet: CME-aluminium har tall på bare 2 av 6 dager
  siden 08.12, også på hverdager, fordi ALI=F mangler timesbarer om natten og
  `_naermeste` bare godtar tre timer. Se «Status nå».

**Den andre økten må vite:** første skriving med det nye formatet er 08:45
16.12, når dette er på main. Det gamle dokumentet i databasen har fortsatt
dager i blokkene; det gjør ingenting, for samleren leser bare toppnivået.

### 15.12.2026 13:50, Claude Code

**TGS MOT BRENT-NATTEN ER LAGT INN SOM REGEL, FANE OG LINJE I VARSLENE.**
Frodes bestilling etter 23/5-sonden. Samme mal som de fem andre: 10 000 euro,
bare lange handler, kjøp i åpningen og salg i lukk, krav om 30 nye handler,
Nordnet Gold i Norden (0,035 %, minst 39 kroner hver vei).

- `dram_dashbord.py`: `candles()` tar nå `coin` (standard er DRAM-perpen), og
  bygg-steget henter hver Hyperliquid-perp med sin egen kode. Nytt signal
  `brent` og ny regel `tgs` sist i rekkefølgen. Teksten «Fem registrerte
  regler på tre signaler» er nå «Seks ... fire».
- **Grensen 0,5 % er et valg, ikke et funn.** Målt på perpens hele
  historikk (5000 timesbarer fra 21.05.2026): 0,0 og 0,5 ga omtrent samme snitt
  (+0,27 og +0,31 % netto før 23/5), 0,5 siler bort småbevegelser som bare
  koster kurtasje, og 1,5 og 2,0 var negative før 23/5. Perpen handles også i
  helgene (1441 av 5000 timesbarer), så mandagen har startkurs.
- Kjørt lokalt 13:47: TGS-blokken bygger uten feil. Simuleringen gir 53
  handler, 30 i pluss, +2 340 euro (+1 014 med spread), renters rente 10 000 til
  12 493 euro. Dokumentet er 460 kB (var 450).
- `tidlig_varsel.py` leser Brent-perpen. Rutinetekstene 07:30, 08:45, 08:55 og
  17:45 sier fire signaler og seks blokker, har Brent-grensen, og har fått et
  nytt OVERGANG-avsnitt. Det gamle viste til en gren som for lengst er flettet
  inn.
- `tidskontroll.py` før og etter: ADVARSEL bare for eldre sonder, 0 feil.
  Prøve B dekker alt vinduet 17:00 til 09:00 (aluminium), og prøve A dekker
  Hyperliquid, så ingen ny prøve er lagt til.

**Den andre økten må vite:** `dashbord/dram.html` er ikke endret og ikke
publisert. Siden lager faner og signalkort fra dataene, så Brent og TGS kommer
sist i rekken (ORDEN i siden kjenner dem ikke). Skal de ha en annen plass, må
siden publiseres på nytt. Dokumentet er nå 460 kB mot oppgitt sidegrense på
256 kB, og det er fortsatt ikke sjekket om siden leser det.

### 15.12.2026 13:42, Claude Code

**23/5-SONDEN: SEKS DAGER MOT PLACEBOUKER.** Frode spurte etter lead-lag-
signaler som har oppstått eller endret seg siden amerikanske børser gikk til
23/5, og senket bevisst kravet til antall observasjoner («Jeg vil utnytte edge
nå»). `sonde_kjor_23x5.py` har kriteriene K1 til K6 øverst, skrevet før
kjøring. Den måler 10 Hyperliquid-perper mot 20 Oslo-aksjer i to vinduer, og
sammenligner 07.12 til 14.12 med hver seksdagersperiode før 06.12.
`tidskontroll.py` ble kjørt først: ADVARSEL bare for eldre sonder, 0 feil.
`sonde_kjor_23x5_etterkontroll.py` ble skrevet ETTER at resultatet var kjent,
og står som forklaring, ikke som kriterium. Den viser at fredag 11.12 bærer
nesten alle treffene, og at Oslo ikke fortsatte etter store netter før 23/5.
Resultatet står i notatet `notater/2026-12-15_23x5_sonde.md` og i «Status nå».

**Filer:** `sonde_kjor_23x5.py`, `sonde_kjor_23x5_etterkontroll.py`,
`sonder/sonde_23x5.json`, `sonder/sonde_kjor_23x5.txt`,
`sonder/sonde_kjor_23x5_etterkontroll.txt`, notatet, `sonder_ferdige.txt`.

**Den andre økten må vite:** Yahoo har ikke den nye nattøkten (null kurser
02:00 til 10:00 norsk tid), så alt som skal måle den, må bruke perpene.
Hyperliquid gir bare 5000 timesbarer (rundt sju måneder), så en ny kjøring
senere har kortere før-periode i starten. Ingenting er registrert, og bordet er
ikke endret.

### 15.12.2026 13:32, Claude Code

**MANDAGSREGELEN FOR CME-ALUMINIUM ER LAGT INN I RUTINETEKSTENE.** Frode
spurte mandag 14.12 hvorfor Nattsignaler ikke hadde data. Svaret: 08:45-rutinen
skrev ferske tall kl. 08:47 (versjon 33), men varselet meldte at alu «mangler
tall fra Yahoo». Det var feil diagnose. Alu har aldri tall på mandager, fordi
CME er stengt fra fredag kveld og vinduet som starter søndag 17:00 ikke har
noen startkurs (se punktet i «Status nå»). Bordet visste det, rutinetekstene
gjorde det ikke. Nå har `notater/rutiner/nattsignaler_0730.txt`,
`nattsignaler_0845.txt` og `nattsignaler_0855.txt` en setning ved siden av
unntaket for kinesiske helligdager: alu uten tall på en mandag er ikke en feil,
si det i en linje og meld det ikke som feil hos Yahoo. 08:55 har også fått en
linje i steg 2. Ingen kode er endret.

**Den andre økten må vite:** endringen virker først når den er på main, fordi
rutinene henter tekstene derfra. Ikke undersøkt: dokumentet `dram` er rundt
450 kB, og databasens oppgitte grense for sider er 256 kB. Skrivingen gikk
bra, men om siden får lest dokumentet, er ikke sjekket. OVERGANG-avsnittene i
tekstene viser fortsatt til en gren som er flettet inn; de er ikke ryddet.

### 09.12.2026 09:43, Claude Code

**SIMULERING: 200 000 KR PÅ HVERT FØRSTE SIGNAL FRA 2018, SOLGT ETTER 24
MÅNEDER.** Frodes spørsmål. `sonde_kjor_simulering_200k.py`, med samme
episoder, kurver og kurser som bordets papirportefølje (`kontekst_handel`).
Championens bunnsone, bare første signal (mer enn 12 måneder siden forrige
flagg), utbyttejustert i kroner, 0,5 prosent kostnad tur og retur.

Realistisk inngang (utgangen av måneden etter flagget): **7 handler, 1,4
millioner satt inn, 4,67 millioner tilbake, gevinst 3,27 millioner. XIRR
+75,2 prosent**, mot +14,6 for samme kontantstrømmer i MSCI World og +18,9 i
OSEBX. Høyst seks posisjoner åpne samtidig, altså 1,2 millioner bundet; som
pott satt av fra januar 2018 er det **+15,8 prosent i året**. Med bordets
inngang (utgangen av flaggmåneden) +86,9 og +17,7.

**Nesten alt kommer fra 2020.** Fire av sju handler hadde inngang i
koronakrakket (Brent, WTI, aluminium, kull), og kull alene ga +755 prosent.
**Uten 2020: tre handler, +28,5 prosent, XIRR +14,4 mot +16,4 i MSCI World**,
og som pott fra 2018 +4,1 prosent i året. Skjevhetene står i toppen av fila:
papirene er valgt i 2026, og regelen ble testet på en periode som omfatter
2018 til 2026.

**Filer:** `sonde_kjor_simulering_200k.py` (ny), `sonder/simulering_200k.json`,
`sonder/sonde_kjor_simulering_200k.txt`, `sonder_ferdige.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** en simulering, ingen regel er endret.

### 09.12.2026 09:40, Claude Code

**MASSE BYGGET SOM KONTEKSTMODUL.** Frodes bestilling. Riktig vei denne
gangen, etter at forsøket 08.12 i de frosne filene ble tilbakestilt.

- `kontekst_masse.py` (ny): henter produsentprisen for tremasse (FRED
  WPU0911, med standardagenten til requests og ingen kontaktadresse),
  deflaterer med `cpi_kopi.csv`, regner A, Ad og Ar, D for Suzano, UPM og
  Stora Enso pluss fondet WOOD (to deler papirer, én del fond, som
  kapitulasjon D), og skriver `masse.json` i roten. Formlene for A og D
  importeres fra `kontekst_miners`, som har dem kopiert fra de frosne
  filene, så det finnes én kopi. Feiler den, står forrige fil urørt.
- `shadow_challenger.py`: `kontekst_masse` i kontekstlista, etter
  `kontekst_miners` og før `dashbord/bygg`.
- `dashbord/bygg.py`: kravet for gullgruvene er gjort generelt
  (`krav_kontekst`), og løkken over `KONTEKST_SEGMENTER` tar med både
  `miners` og `masse`. Meldingene for gullgruvene er uendret.

**Kontrollert lokalt:** modulen ga A 81,2, Ad 83,1, Ar 66,7 og D 67,7 (Suzano
46, UPM 67, Stora Enso 75, WOOD 68), samme tall som sonden 08.12. Bygg-steget
ga 27 segmenter med masse og gullgruvene, ingen avviste. `test_shadow_oos.py`
0 feil. Ingen av de 16 frosne filene avviker. Tidskontroll 0 feil.

**Ikke gjort:** ingen Challenger for masse, og dashbordet er ikke publisert på
nytt (siden viser nye segmenter av seg selv). Porten C venter på Cowork, se
instruksen 08.12.

**Filer:** `kontekst_masse.py` (ny), `shadow_challenger.py`,
`dashbord/bygg.py`, `notater/LOGG.md`.
**Den andre økten må vite:** masse kommer inn ved den ukentlige kjøringen
16.12, ikke før. Feiler FRED fra Actions, står det i loggen i index.json som
«kontekst masse.json feilet».

### 09.12.2026 09:22, Claude Code

**UKENS KJØRING STARTET FOR HÅND, OG STARTRUTINEN ER RETTET.** Frode: «Hvorfor
har ikke ukentlig kjøring gått? Hva var det vi satt opp automatisk».

Morgenen, fra rutinenes egne logger: GitHubs tolv cron-forsøk fyrte ikke
(åttende uke på rad). Startrutinen 06:45 fikk 403 på alle kall og sendte
varsel. 07:09-rutinen fant tall fra 02.12 og skrev ingenting. Vakthunden
08:45 varslet på telefon og e-post.

Kjøringen ble startet fra denne Code-økten 09:11 (Frodes «Ja, start nå»,
kjøring 48258523327), etter kontroll av at ingen sto i kø. Den var ferdig
09:21: `index.json` 09:15, `data.json` 09:21 med 26 segmenter, ingen avviste
dokumenter, alle kilder OK. **Shadow-OOS uke 2026-W50: Championen og alle sju
Challengere `ok` med `code_changed false`**, altså at tilbakestillingen av de
frosne filene i går virket.

**Årsaken til 403** var at startrutinen hadde `sources: []` i konfigurasjonen.
Den 02.12 ble det tolket som at en rutineøkt ikke kan få repotilgang uten
token; det som ikke ble prøvd, var å koble repoet til selve rutinen. Det er
gjort nå, med hele konfigurasjonen sendt på nytt og kontrollert uendret ellers.
Testen er beskrevet i «Status nå». Testoppgaven var en engangsjobb og slår seg
av selv; den hadde fått alle kontoens tilkoblinger automatisk, og de ble tatt
bort før den kjørte.

**Filer:** `notater/LOGG.md`. Rutinene er endret i claude.ai, ikke i repoet.
**Den andre økten må vite:** fra 16.12 skal kjøringen starte av seg selv
06:45. Gjør den ikke det, står vakthunden 08:45 som før.

### 08.12.2026 14:06, Claude Code

**MASSE ER TATT UT IGJEN: JEG ENDRET TRE AV CHAMPIONENS FROSNE FILER.**
Da Frode ba om en Challenger for masse, kjørte jeg `test_shadow_oos.py`
etter registreringen, og to tester feilet: «frosne kodefiler avviker fra
config» og «kodefilene i repoet er endret etter frysing». Kontrollen mot
hashene i `config/champion_v1_1.json` viste at `priser.py`,
`instrumenter.py` og `kapitulasjon_d.py` stemte ved 3a39eba og avvek fra
48c4808, altså masse-commiten min fra 13:54. Den var pushet. Jeg sjekket
ikke fryselisten før jeg redigerte; det skulle jeg ha gjort.

**Ingen Champion-kjøring har brukt koden.** Neste ukentlige kjøring er
onsdag 09.12.2026 07:48 norsk tid. Hadde den kjørt med endringen, ville
Championens manifest og snapshot den uken fått `code_changed` for alltid.

**Rettet:** de tre filene er satt tilbake til 3a39eba, og hashene stemmer igjen.
`test_shadow_oos.py`: 0 feil. Challenger-registreringen (konfig og linje i
`shadow/model_registry.csv`) var ikke committet og er tatt ut igjen, fordi
den hviler på Championens rader for masse, som ikke lenger finnes. Modulen
og spesifikasjonen er lagt til side utenfor repoet. Masse står altså ikke på
bordet, og ingen Challenger er registrert.

**Det riktige mønsteret** er gullgruvenes (`kontekst_miners.py`): egen modul
som skriver `masse.json` i roten, så Championens skript aldri ser den, med
A- og D-formlene kopiert og ikke importert. En Challenger for masse må da
lage sine egne rader fra den fila i stedet for å lese Championens. Det er
et eget arbeid, og Frode avgjør om det skal gjøres.

**Står fortsatt:** sondene for nye segmenter (13:47) og for signalnivået
(14:00), og Coworks instruks om porten C for Suzano, UPM og Stora Enso, som
nå ikke haster.

**Filer:** `priser.py`, `instrumenter.py`, `kapitulasjon_d.py` (tilbake til
3a39eba), `notater/LOGG.md`.
**Den andre økten må vite:** commit 48c4808 på origin/main endret frosne
filer. Denne commiten retter det, og MÅ pushes før onsdagskjøringen 07:48.

### 08.12.2026 14:00, Claude Code

**SIGNALNIVÅ FOR MASSE, TESTET MOT 1, 3, 6, 9, 12 OG 24 MÅNEDER.** Frodes
bestilling. `sonde_kjor_masse_signal.py`. Forbeholdet sto i toppen før
kjøring: masse kom på bordet i dag og står i sonen, så et nivå valgt etter
det er fiske. Regelen for valget sto fast: laveste nivå der prisen slår
grunnraten på 12 og 24 måneder i BEGGE halvdeler av historikken, og papirene
gjør det samme. Nivåene 70 til 90, på bordets form (A og Ad) og på Ad alene.
Inngang ved utgangen av måneden ETTER signalmåneden, fordi BLS publiserer
rundt den 15.

**Dommen: ingen nivå anbefalt.** Men to feil i mitt oppsett må stå:
1. Første halvdel (1931 til 1978) har bare to episoder på alle nivåer, 1932
   og 1938. Etter krigen steg realprisen, så ingenting var lavt mot sin egen
   historikk før 1993. Kravet om fire episoder per halvdel var umulig, og det
   var det som stoppet K1, ikke retningen. Begge episodene var positive.
2. Papirenes første «episode» (2003-12) er der Yahoos kurser for UPM og Stora
   Enso begynner, mens signalet allerede var på. Den er ikke en inngang. Ekte
   papirepisoder er fire: 2009-05, 2016-11, 2019-07 og 2023-06.
Kriteriene er ikke flyttet.

**Hva tallene sier, beskrivende:** bordets egen regel, A og Ad minst 80, er
den beste i rutenettet (tallene i «Status nå»). Det betyr at svaret på «hvilket
nivå» ikke er et nytt nivå, men det bordet alt bruker for alle andre segmenter.
Holdetid: effekten bygger seg opp med tiden, og 24 måneder er klart best for
både prisen og papirene. 1 til 6 måneder er mest støy for prisen.

**Svakheter:** fire papirepisoder er få. To av dem, 2009 og 2019, faller
sammen med verdensomspennende krakk og gjenreisning, så en del av papirenes
avkastning er markedet og ikke massen. Det er ikke justert for her.

**Hva det betyr for bordet:** ingenting endres. Skal masse få flagg, er det
bordets standardregel (80 på begge, 24 måneder) som eventuelt bør inn, som en
CHALLENGER med startdato fra registreringen. Den står på i dag, så en slik
Challenger ville åpne en posisjon med en gang; regelen er ikke tilpasset
disse dataene, men det skal sies.

**Filer:** `sonde_kjor_masse_signal.py` (ny), `sonder/masse_signal.json`,
`sonder/sonde_kjor_masse_signal.txt`, `sonder_ferdige.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** de to commitene med masse-segmentet er pushet
(48c4808), etter at Frode kompilerte prisskriptet selv uten feil.

### 08.12.2026 13:54, Claude Code

**MASSE ER BYGGET SOM OBSERVASJONSSEGMENT.** Frodes beslutning «Ja, bygg
masse», etter vurderingen 13:47. Bygget etter mønsteret for oljeservice
(29.09.2026), med én forskjell som står i koden: en BLANDET løsning der A
regnes på den lange produsentprisen, mens papirene er valgt mot
SHFE-cellulose i Shanghai.

- **Serie:** BLS WPU0911 via FRED, nominelt fra 1926, deflatert med det samme
  KPI-speilet som resten av bordet. 1210 måneder, siste 2026-10.
- **Tall i dag** (regnet med bordets egne A-funksjoner, ikke ved å kjøre
  prisskriptet, se under): A 81,2, detrendet 83,1, rullende 66,7. Det har
  ligget over 80 på begge siden minst mai 2026. 119 av 1210 måneder ville
  vært bunnsone. **Ingen av dem blir flagg**, fordi segmentet er observasjon.
- **Papirer:** Suzano, UPM og Stora Enso, med r 0,40 til 0,41 og rm 0,37 til
  0,40 mot SHFE i kommentaren. SCA (rm 0,27) og Norske Skog (0,04) er utenfor.
- **D:** 66,1, kjørt lokalt. Papirene 45 (Suzano) til 75 (Stora Enso), fondet
  WOOD 67.
- **Gruppe «Skog»**, ny. Dashbordet sorterer på gruppenavnet og viser
  observasjon med samme merke som laks og oljeservice, så siden trenger ingen
  endring og ingen publisering. Onsdagsrutinen kopierer alle segmentene i
  `data.json`, så masse kommer med av seg selv; det blir 27 segmenter.

**INSTRUKS TIL COWORK, porten C:** ingen av de tre papirene får C
automatisk. UPM og Stora Enso er ikke hos SEC, og Suzano leverer 20-F etter
IFRS. Les Suzano (SUZ), UPM (UPM.HE) og Stora Enso (STERV.HE) inn i
`c_manuell.json` på samme måte som Vale, og start «Kvartalsvis
tilbudsskaar» i Actions etterpå. Til det er gjort står porten som ukjent.

**Ikke kontrollert her:** syntaksen i prisskriptet. Personvernfilteret stopper
enhver kommando som nevner filen, fordi den har Frodes e-postadresse i
User-Agent til FRED. Blokken er en linje-for-linje-kopi av oljeservice og er
lest gjennom, men Frode kjører kompileringen selv før det pushes. De to andre
filene er kompilert og D er kjørt. Merk at importen av `kapitulasjon_d`
kjører hele D-beregningen, fordi skriptet regner på modulnivå; uten token
publiserte den ingenting.

**Filer:** `priser.py` (2e), `instrumenter.py`, `kapitulasjon_d.py`,
`notater/LOGG.md`.
**Den andre økten må vite:** masse kommer på bordet ved neste ukentlige
kjøring etter push. Den står i sonen uten flagg, og det skal den gjøre.

### 08.12.2026 13:47, Claude Code

**NYE SEGMENTER VURDERT: SKURLAST, MASSE, RAFFINERINGSMARGIN OG STÅL.**
Frodes bestilling «Vurder å ta disse inn på syklusbordet», med et forslag om
tre segmenter. `sonde_kjor_nye_segmenter.py` målte dem mot bordets eget
opptakskrav fra 22.09.2026 (minst ett IKZ-papir med r og rm over 0,30 i
månedlige realendringer fra 2016, minst 72 måneder), og mot forslagets egne
kontroller: stål mot jernmalm-A (K3) og bunnsonen i raffineringsmarginen
(K4). Kriteriene sto i toppen før kjøring.

**Dommen som skrevet: alle fire falt på K1.** Produsentprisene (WPU0811,
WPU0911, WPU1017) ga r rundt null for alle papirer, også West Fraser mot
skurlast. K3 bestod: stål har A-korrelasjon 0,47 og månedskorrelasjon 0,06
mot jernmalm, så segmentet ville gitt noe nytt. K4 bestod på marginen, men
papirene fulgte ikke (se «Status nå»).

**Diagnosen, skrevet ETTER dommen og uten å flytte den**
(`sonde_kjor_nye_segmenter_diagnose.py`): produsentprisene er trege
kontraktspriser. Papirene treffer skurlast-PPI med én måneds etterslep
(Interfor r 0,43, rm 0,39) og markedsprisene i samme måned (tallene i
«Status nå»). Nivået i produsentprisen følger HRC godt (0,87 ved tre
måneders etterslep), SHFE-cellulose middels (0,63), og CME-skurlast dårlig
(0,30 til 0,40 på fire år).

**Forslaget hadde rett om papirene og feil om dataene.** De nordiske
masseselskapene består mot SHFE til tross for blandet virksomhet, som
forslaget fryktet. Men «Pink Sheet har skurlast fra 1960» gjelder tropisk
løvtre, og «FRED har produsentprisen for masse» holder for A, ikke for å
prøve papirene. Norske Skog hører ikke hjemme under masse: selskapet lager
avispapir og emballasje, ikke salgsmasse, og lå på 0,04.

**Hva som står igjen er et designvalg, ikke en ny sonde.** Tallene mot
futures er nå sett, så en «registreringssonde» ville ikke vært ut av
utvalget. Masse kan bygges etter mønsteret for oljeservice med A fra
WPU0911 og papirene Stora Enso, UPM og Suzano prøvd mot SHFE, hvis Frode
godtar blandingen. Skurlast har de reneste papirene men den svakeste
A-serien. Stål er på grensen (bare SSAB når 0,30) og står i dag på A 1,8,
nær rekordhøyt. Raffinering tas ikke inn.

**Ryddet:** de ti sondene fra 07. og 08.12 er ført i `sonder_ferdige.txt`.
**15 andre er ikke ført** og blir kjørt på nytt neste gang «ad hoc» startes:
`sonde_kjor_aq_registrering`, `dram_helg`, `dram_inngang`,
`dram_instrument`, `dram_limit`, `dram_norden`, `dram_oslo`,
`dram_oslo_smaa`, `dram_utgang`, `elkem_silisium`, `hydro_alu`,
`leadlag_norden`, `leadlag_raavare`, `nod_registrering` og
`perp_terskel`. De er fra Nattsignaler-arbeidet, og jeg har latt dem stå i
tilfelle noen skal kjøres igjen med vilje.

**Filer:** `sonde_kjor_nye_segmenter.py` og
`sonde_kjor_nye_segmenter_diagnose.py` (nye), `sonder/nye_segmenter.json`,
`sonder/nye_segmenter_diagnose.json`, de to utskriftene i `sonder/`,
`sonder_ferdige.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** ingenting er bygget på bordet, og ingen kode i
produksjon er endret. Se lista over sonder som ikke er ferdigmeldt.

### 07.12.2026 14:30, Claude Code

**DEN STRAMME DEFENSIVE KURVEN: HYPOTESEN ER AVGJORT, OG DEN PEKER MOTSATT
VEI.** Frodes valg «Ja, uten laks». `sonde_kjor_defensiv_stram.py`. Fordi
dette var TREDJE form av samme påstand i dag (Orkla alene, tolv papirer, åtte
uten laks), ble kravet på den avgjørende testen hevet fra t -2 til -2,5, og
K6 slo fast at ingen fjerde kurv prøves uansett utfall. Målemetoden er
identisk med forrige sonde ved at funksjonene IMPORTERES derfra, så ingen
forskjell i tallene kan skyldes at jeg regnet annerledes.

Tallene står i «Status nå». Det korte er: betaen til den stramme kurven er
0,50, ikke lav, og den betajusterte resten mot Nasdaq er +0,178 med t +3,46,
altså signifikant i motsatt retning av hypotesen. Kontrollkurven er ikke
spuriøst negativ (K4 bestod), så målet virker.

**Det mest opplysende er betaene enkeltvis:** Orkla 0,14 mot Storebrand 1,09.
Orkla er det eneste papiret i kurven som faktisk er lavbeta, og det forklarer
hele morgenens tall på -0,400: det var Orklas beta og ingenting annet. Hele
spørsmålet har altså hatt samme svar fra første måling, det tok bare tre
former å se det.

**Filer:** `sonde_kjor_defensiv_stram.py` (ny), `sonder/defensiv_stram.json`,
`sonder/sonde_kjor_defensiv_stram.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** seks sonder i dag, seks nei, ingenting
registrert. Rotasjonshypotesen er lukket per K6.

### 07.12.2026 14:20, Claude Code

**EN KURV AV DEFENSIVE OSLO-AKSJER: INGEN ROTASJON.** Frodes bestilling «Kan
vi teste en kurv av defensive aksjer som Orkla, Kid, Europris etc.
Gjensidige». `sonde_kjor_defensiv_kurv.py`. Det er en BEDRE test av hypotesen
hans enn Orkla alene: ett papir er for støyete til å måle en liten felles
rotasjon, og hypotesen handler om gruppen. Prediksjonen ble skrevet før
kjøring: K2a består, K2b faller, som for Orkla.

Resultatet er renere enn det. Tallene står i «Status nå». Kort: kurvens beta
mot OSEBX er 0,61 og ikke 0,14 som Orklas, så den mekaniske effekten er mye
mindre, og etter betajustering er det ingenting igjen i noen av utgavene.
Den brukbare varianten, forrige blokks Nasdaq mot denne blokkens relative
avkastning, er t -0,43. Så hypotesen kan heller ikke brukes til allokering,
og K6 ble ikke regnet.

**Kontrollkurven bekrefter at målet virker:** den sykliske kurven har beta
1,41 og riktig fortegn på K2a (+0,111), ingenting spuriøst noe sted. K3
bestod ikke som kriteriet var skrevet (den krevde positivt fortegn på BEGGE,
og den betajusterte er -0,042 med t -0,55, altså null), men formålet med K3
var å avdekke et ødelagt mål, slik OSEBX-økten var i morges, og det gjorde
den: ingen av kurvene er spuriøst negative.

**Dataporten tok to papirer:** Protector (åpning lik lukk 24,5 prosent av
dagene) og Bouvet (41,1) er ute av den raske prøven. 86 dager i Mowi, 5 i
Subsea 7 og noen få andre er droppet som justeringsfeil.

**Det praktisk viktigste for Frode:** en kurvhandel på 10 000 euro koster
0,678 prosent tur og retur, altså ti ganger en enkelthandel, fordi
minstekurtasjen på 39 kroner betales per papir. Selv en kant på 0,2 prosent
ville blitt spist. Kurver på Oslo Børs krever 93 000 euro før kostnaden er
sammenlignbar med en enkeltaksje.

**Filer:** `sonde_kjor_defensiv_kurv.py` (ny), `sonder/defensiv_kurv.json`,
`sonder/sonde_kjor_defensiv_kurv.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** ingenting er registrert. Fem sonder i dag, fem
nei. Svakheten i denne er at fire av tolv papirer er laks; en strammere
defensiv kurv er en ny forhåndsvalgt test og ikke en ny kjøring.

### 07.12.2026 14:10, Claude Code

**DEN ENE PRØVEN UT AV UTVALGET FALT, OG BORREGAARD ER STENGT.** Frodes valg
«Ja, siste prøve». `sonde_kjor_borregaard_prove.py` var ærlig på hva som var
sett: treningen på alle fire terskler var sett, holdeperioden på 0,5 sd var
sett, og det ENESTE usette tallet var holdeperioden på 1,0 sd. Terskelregelen
ble rettet (krav om positiv median og treffrate over 55, ikke bare snittet) og
valgte 1,0 sd = 0,65 prosent i SPY, slik jeg visste den ville.

Prøven: 332 lange handler, 47,0 prosent treff, netto -0,088 prosent, p 0,88.
Med spread -0,188. Begge halvdeler negative. Uten 2020: 49,1 prosent og
-0,020. Alle fire delene av K1 til K4 faller. Treningen hadde 58,7 prosent og
+0,307 med p 0,0073, så dette er et tydelig regimeskifte og ikke et svakt
funn: driften er borte etter 2019. Per K6 prøves ingenting mer på Borregaard.

Gap-varianten er målt BARE på treningen og tydelig merket som utestet. Den ser
sterk ut der (gap under null: 41 handler, 75,6 prosent treff, +0,954 prosent,
p 0,0007), men to ting taler mot å gå videre: den finpusser en sammenheng som
nettopp døde ut av utvalget, og i et papir som omsetter 1,1 millioner euro per
dag kan «åpningen fulgte ikke etter» bety at ingenting ble handlet på den
kursen. Det kan ikke avgjøres uten intradagdata.

**Dagen samlet: fire sonder, fire nei, ingenting registrert.** Daqo mot Elkem,
den brede letingen for Orkla, Elkem og Norske Skog, og to på Borregaard. De
tre reglene på bordet står urørt, og ingen kode i produksjon er endret bortsett
fra mandagsteksten tidligere i dag.

**Filer:** `sonde_kjor_borregaard_prove.py` (ny), `sonder/borregaard_prove.json`,
`sonder/sonde_kjor_borregaard_prove.txt`, `notater/2026-12-07_leadlag_bredt.md`,
`notater/LOGG.md`.
**Den andre økten må vite:** fire commiter fra i dag er ikke pushet.

### 07.12.2026 14:05, Claude Code

**BORREGAARD MOT FORRIGE AMERIKANSKE ØKT BESTOD IKKE.** Frodes valg «Ja, mål
Borregaard». `sonde_kjor_borregaard_usa.py`. Signalet er forrige SPY-økt og
ikke QQQ, selv om QQQ ga høyere t i screeningen (3,79 mot 3,39): å plukke den
beste av to er den fiskingen kriteriene skal hindre, og SPY er det
`sonde_kjor_leadlag_norden.py` brukte. Bare lange handler fra første tall,
etter lærdommen fra Daqo tidligere i dag. Borregaard var IKKE i det nordiske
universet, så dette var umålt før screeningen.

Dommen: K1 nei (1081 handler, 48,1 prosent treff, netto +0,051, p 0,90),
K3 nei (holdeperioden -0,046), K6 nei (positiv netto i 5 av 11 tynne
papirer), K7 nei (med 0,10 prosent spread blir netto -0,049). K2, K4, K5 og
K8 bestod. **K5 bestod i riktig retning:** samme regel på Equinor (93
millioner euro per dag) og Orkla (13) gir -0,053 og -0,070, altså under
Borregaards, slik tverrsnittsfunnet om tynne papirer forutsier.

**Tre ting som er verdt mer enn dommen**, alle ført i «Status nå»: at
terskelkriteriet mitt valgte den dårligste terskelen og at 1,0 sd i
holdeperioden fortsatt er usett; at gapet reverserer og at SPYs koeffisient
dobler seg når gapet er med, som peker på en bedre hypotese; og de to fellene
i Yahoos åpningskurser for tynne Oslo-papirer.

**Filer:** `sonde_kjor_borregaard_usa.py` (ny), `sonder/borregaard_usa.json`,
`sonder/sonde_kjor_borregaard_usa.txt`, `notater/LOGG.md`.
**Den andre økten må vite:** ingenting er registrert, ingen kode i produksjon
er endret, de tre reglene står urørt. Dagens tre sonder (Daqo, den brede
letingen, Borregaard) ligger i tre commiter som ikke er pushet.

### 07.12.2026 13:55, Claude Code

**DAQO MOT ELKEM BESTOD IKKE REGISTRERINGSSONDEN.** Frodes valg «Ja, mål
Daqo» etter den brede letingen. `sonde_kjor_daqo_elkem.py` var strengere enn
screeningen på tre punkter: bare LANGE handler, standardavviket regnet på
treningsperioden alene (22.03.2018 til 31.08.2022) i stedet for hele
historikken, og holdeperioden etter 31.08.2022 skilt ut. Terskelvalget fulgte
regelen i K2 og landet på 2,0 standardavvik, en fast grense på 9,10 prosent.

K1 nei: 50 lange handler, 54,0 prosent treff, netto +0,409 prosent, men
p 0,34 mot kravet 0,10. K3 nei: holdeperioden gir 11 handler, 45,5 prosent
treff og netto +0,027 prosent. K7 nei: 6,2 handler i året, så kravet om 30 nye
ville tatt fem år. K2, K4 (Daqo og JinkoSolar i snitt gir det samme, så det er
ikke ett selskaps særheter), K5 og K6 bestod.

**Lærdommen, ført i «Status nå»:** screeningens t 3,73 var ekte som
regresjon, men en regresjon bruker begge retninger. Den lange halvdelen alene
er 54 prosent treff på 50 handler. Neste screening skal måle den lange
halvdelen for seg med én gang.

**Filer:** `sonde_kjor_daqo_elkem.py` (ny), `sonder/daqo_elkem.json`,
`sonder/sonde_kjor_daqo_elkem.txt`, `notater/2026-12-07_leadlag_bredt.md`
(etterskrift og en advarsel øverst i Daqo-avsnittet), `notater/LOGG.md`.
**Den andre økten må vite:** ingenting er registrert, ingen kode i produksjon
er endret, og de tre reglene på bordet står urørt. Borregaard mot forrige
amerikanske økt er fortsatt umålt og er det nest mest interessante sporet.

### 07.12.2026 13:47, Claude Code

**BRED LETING ETTER NATTSIGNALER FOR ORKLA, ELKEM OG NORSKE SKOG.** Frodes
bestilling, med hypotesen hans om at de er inverse med Nasdaq lagt til
underveis. 150 celler målt i tre familier: kinesiske futures i dagsøkten,
den amerikanske økten dagen før, og kveldsvinduet i Yahoo-futures. Kravet var
hevet til t 3,5 fordi 150 celler med krav 2,0 ville gitt rundt tre tilfeldige
treff, og hvert par var spesifisert før kjøringen slik at resten av tabellen
er kontrollen. Alt står i `notater/2026-12-07_leadlag_bredt.md`.

**Ett treff: Daqo mot Elkems økt**, se «Status nå». Oppfølgingssonden målte
K7 i fire deler, og alle bestod.

**Frodes hypotese: nei over natten, og over uker er den bare lav beta.**
Mot en kurv av 15 ekte Oslo-aksjer er Orklas relative b mot forrige
Nasdaq-økt +0,000 med t 0,01. På 20 dagers blokker er Orkla minus OSEBX
-0,400 med t -4,69, men betaen mot OSEBX er 0,14, og når den er regnet bort
er det ingenting igjen (t -0,99). Hypotesen reduseres til at Orkla er et
lavbetapapir i en syklisk indeks, og den er samtidig, ikke ledende.

**En feil ble funnet og rettet underveis:** `OSEBX.OL` har ingen ekte
åpningskurs, se «Status nå». Første utgave av rotasjonsmålingen brukte den og
fikk t -10 for alle fem aksjer, Hydro inkludert, som var det som avslørte det.

**Biprodukt:** Borregaard, som bare var kontroll, har t 3,79 på forrige
Nasdaq-økt mot sin egen økt og -3,05 på «defensiv minus syklisk». Det er en
replikasjon av tverrsnittsfunnet 01.12.2026 om tynne papirer, men paret var
ikke spesifisert før kjøringen, så det er et spørsmål for en egen sonde.

**Filer:** `sonde_kjor_leadlag_bredt.py`, `sonde_kjor_bredt_oppfolging.py`
(nye), `sonder/leadlag_bredt.json`, `sonder/bredt_oppfolging.json`,
`sonder/sonde_kjor_leadlag_bredt.txt`,
`sonder/sonde_kjor_bredt_oppfolging.txt`,
`notater/2026-12-07_leadlag_bredt.md` (nytt notat), `notater/LOGG.md`.
**Den andre økten må vite:** ingenting er registrert og ingen kode i
produksjon er endret. De tre reglene på bordet står urørt. Skal Daqo måles
videre, er det en NY regel med egen startdato og krav om 30 handler.

### 07.12.2026 13:25, Claude Code

**MANDAGSSONDEN FOR CME MOT HYDRO BESTOD IKKE, OG TEKSTEN PÅ BORDET ER
RETTET.** Frode ba om en sonde på mandagssignalet med vinduet utvidet tilbake
til fredag 23:00, etter funnet tidligere i dag om at `alu`-signalet ikke
finnes på mandager. Kriteriene K1 til K6 ble skrevet i toppen av filen før
kjøringen og er ikke flyttet etterpå.

Resultatet: vinduet M (fredag 23:00 til mandag 09:00) gir en måling på 101 av
145 mandager, mot 3 for et ferskt vindu fra mandag 00:00. Men terskelen 3,0
(1,6 ganget med 1,9, satt før kjøringen fordi vinduet er mer enn tre ganger så
langt) treffes bare 2 ganger, så K1 til K5 faller på for få handler. På 1,5
prosent er det 12 handler, 66,7 prosent treff og +0,661 prosent netto snitt,
men p = 0,19, og 12 er langt under kravet på 30. K6 består: regressert på
Oslo-økten er t = 2,06 rått og 3,16 etter at dagtidsbevegelsen er regnet bort,
så helgebevegelsen i aluminium er et ekte varsel om Hydro, det er bare for
sjelden stort nok til å bli en regel. Kontrollen K5 viser også at Shanghai på
de samme mandagene gir 22 handler med bare +0,143 prosent netto snitt.

**Konklusjon: mandagsvinduet utvides ikke.** Den registrerte `alu`-regelen fra
01.12.2026 står låst og handler fire dager i uken.

Teksten er rettet i stedet: `kommando()` tar nå `sig` og `naa`, og signalet
`alu` har feltet `ingen_dag` med én tekst for mandag. Bordet sier nå «Ingen
ordre i dag» og forklarer at CME har vært stengt siden fredag 23:00, at det
gjelder hver mandag, og at samleren IKKE skal kjøres på nytt. De andre dagene
og de andre signalene er uendret: mangler nattbevegelsen virkelig, står det
gamle rådet.

Kontroller: `tidskontroll.py` ADVARSEL, 36 bestått, 0 feil (advarselen er de
42 kjente tidsmerkene i eldre sonder, ikke produksjon). `kontroller.py`: alt i
orden.

**Filer:** `sonde_kjor_alu_mandag.py` (ny), `sonder/alu_mandag.json`,
`sonder/sonde_kjor_alu_mandag.txt`, `dram_dashbord.py`, `notater/LOGG.md`.
**Den andre økten må vite:** rettingen i `dram_dashbord.py` virker først på
bordet når den er i `origin/main` og en rutine har skrevet databasen. Bordet
viser derfor det gamle rådet til neste rutinekjøring. HTML-en er ikke endret,
så ingen publisering er nødvendig.

### 07.12.2026 13:13, Claude Code

**FLETTINGEN I ARBEIDSMAPPEN ER RYDDET.** Den lokale `main` sto midt i en
uløst fletting av `origin/main` (PR-en `7639c10`) med konflikt i denne filen,
1 commit foran og 115 bak. Konflikten er løst med origin som grunnlag, fordi
den har månedsskiftet (november flyttet til `notater/logg/2026-11.md`) og den
nyeste statusblokken. Det som bare fantes i den lokale commiten `3ee2cca`
(«tt» fra Cowork), er ført inn igjen: innslaget 02.12.2026 10:05 og
statuslinjene om dashbord versjon 91 og lenkenavnet. Lenketeksten
«Nattsignaler, korte handler» i `dashbord/index.html` var allerede i
origin/main, så ingenting av Frodes arbeid er tapt.

**CME-SIGNALET MANGLET PÅ BORDET I DAG** (Frodes spørsmål). Det er ikke en
feil i dag, men hver mandag: se punktet i «Status nå». Målingen ligger i
svaret til Frode, ikke i en sonde. Ingenting er endret i koden, og teksten på
Hydro-fanen er fortsatt feil på mandager.

**Filer:** `notater/LOGG.md`. Ingen kode er endret.
**Den andre økten må vite:** Rutinene kjører fra `origin/main` og var
upåvirket av dette hele tiden. Er noe publisert fra den gamle arbeidskopien
mellom 03.12 og i dag, les det inn i kilden først.

### 03.12.2026 08:52, Claude Code (skyøkten, Nattsignaler)

**SHANGHAI MANGLET PÅ BORDET** (Frode: «Shanghaisignalet mangler i
dashbord»). Årsak: PR-en er ikke flettet inn, så kveldsrutinen 02.12 og
morgenrutinen 08:45 kjørte koden i main, uten signalet `shfe` og fanen
Hydro-Shanghai, og skrev over databasen. Siden viser det databasen har.

Rettet for i dag: samleren fra grenen kjørt kl. 08:49 og skrevet til
databasen med `merge` (versjon 20 til 21, historikken urørt). Vakthunden
08:55 ser at tallene er fra i dag og lar dem stå. Kveldsrutinen 17:45 vil
skrive dem tilbake hvis PR-en fortsatt ikke er flettet inn.

**Ny feil funnet underveis:** Sinas dagsbarer hadde ikke dagens bar kl. 08:48
(15:48 i Shanghai, nesten åtte timer etter at dagøkten stengte), så bordet
viste gårsdagens signal (+0,92 %) og ingen ordre for Hydro-Shanghai.
Sanntidskursen hadde baren: åpning 21 350, siste 21 175, klokkeslett 150000.
`sina_natt()` bruker nå sanntidskursen for en ferdig bar når dagsbaren
mangler (`sina_sanntid()` gir også klokkeslettet). Dagens signal: −0,82 %,
under grensen, ingen handel. Ny prøve B7 i `tidskontroll.py` for akkurat
dette; 29 av 29 lokale prøver består.

Filer: `dram_dashbord.py`, `tidskontroll.py`.

---

### 02.12.2026 17:22, Claude Code (skyøkten, Nattsignaler)

**SHANGHAI FØRST** (Frodes bestilling: «Legg shanghaisignalet først/øverst i
dashbord og varsling. Det er det mest interessante.» Skyøkten er enig: det er
det eneste signalet som er prøvd utenfor perioden det ble funnet i, det gir
flest handler, og det blir ferdig først).

- `dram_dashbord.py`: `SIGNALER` sorteres shfe, perp, alu og `REGLER`
  hydro_shfe, dram, nod, aq, hydro. Standardregelen i `kommando()` hentes nå
  ved navn (dram) og ikke som første i listen.
- `dashbord/dram.html`: `ordne()` sorterer signalkortene, fanene og telleren.
  Testet i Chromium: fanene er Signaler, Hydro-Shanghai, DRAM.DE, NOD.OL,
  AQ.ST, NHY.OL; ingen feil i konsollen. Publisert som versjon 20.
- `tidlig_varsel.py`: Shanghai først, og «Styrer Hydro-Shanghai (NHY.OL)»
  så de to Hydro-reglene kan skilles.
- `notater/rutiner/nattsignaler_*.txt` (Syklusbord-øktens pekerfiler, som
  rutinene henter fra main): bare norsk tid for Shanghai (Beijing-tiden var
  med fra notatet før det ble rettet 14:09), Shanghai først i bakgrunnen, i
  sjekkene og i svarene. Virker når grenen er flettet inn.
- Main er flettet inn i grenen igjen (loggkonflikt løst ved å sortere
  innslagene etter tid), så PR-en kan flettes.

Arbeidet ble avbrutt av brukergrensen mellom 14:20 og 17:20.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `tidlig_varsel.py`,
`notater/rutiner/nattsignaler_0730.txt`, `_0845.txt`, `_0855.txt`, `_1745.txt`.

**Den andre økten må vite:** de fire rutinefilene er endret på grenen
`claude/charming-cannon-q6cuxh`; ikke rett dem i main før den er flettet.

---

### 02.12.2026 14:15, Claude Code (skyøkten, Nattsignaler)

**SHANGHAI MOT HYDRO FØR NATTØKTEN, 2005 TIL 2013** (Frodes bestilling: «Test
shanghai mot perioden før nattsignalet. Fra 2005»). Sonde
`sonde_kjor_shfe_foer_natt.py`, kriteriene F1 til F4 skrevet før kjøring,
nivået låst på 1,00. Før desember 2013 hadde Shanghai bare dagøkt, 02:00 til
08:00 norsk tid om vinteren og 03:00 til 09:00 om sommeren, uten noe av
Vestens ettermiddag. Sluttdato 29.11.2013 med sikkerhetsrom. Perioden er aldri
sett før. Tidskontrollen ga OK (kjent advarsel) før kjøring.

- F1 korrelasjon +0,093, t 4,28 over 2 106 dager. Ja.
- F2 på 1,00: 306 handler, treff 54,6 % (krav 55), netto +0,31 %, t 1,92. NEI,
  på treffraten.
- F3 bare lange: 153 handler, +0,14 %. Ja.
- F4 2005 til 09.2007 (Hydro med olje og gass): 101 handler, 48,5 %, −0,04 %.
  NEI. 10.2007 til 2013 (etter fusjonen med Statoil): 205 handler, 57,6 %,
  +0,48 %, korrelasjon +0,107 (t 4,11). Ja.
- Kontroller: DNB −0,30 %, Telenor +0,04 %. Hydro høyere enn begge.
- Vinter (ferdig 08:00) 138 handler, +0,54 %; sommer (ferdig 09:00) 168
  handler, +0,11 %.
- Kurven: 1,50 gir 167 handler og +0,59 %, 2,00 gir 81 og +0,78 %; 0,50 og
  0,75 gir nær null.

Sammenhengen fantes altså uten nattøkt, men svakere enn 2018 til 2026
(korrelasjon 0,09 mot 0,17), og bare etter at Hydro ble et rent
aluminiumsselskap. Ingenting endret.

Filer: `sonde_kjor_shfe_foer_natt.py` (ny), `sonder/shfe_foer_natt.json`,
`sonder/sonde_kjor_shfe_foer_natt.txt`, `sonder_ferdige.txt`.

---

### 02.12.2026 14:10, Claude Code (skyøkten, Nattsignaler)

**BEGGE HYDRO-SIGNALENE SAMTIDIG** (Frodes spørsmål: hvor ofte slår begge ut,
og hva gir de handlene mot dagene med bare ett signal?). Sonde
`sonde_kjor_hydro_begge.py`, beskrivende, kriteriene for hva som rapporteres
skrevet før kjøring. Det første signalet er CME-aluminium, ikke LME.
Tidskontrollen ga OK (med den kjente advarselen) før kjøring.

384 handelsdager, 16.07.2024 til 01.12.2026 (2,4 år; CME-timesbarene rekker
ikke lenger). De to nattbevegelsene korrelerer +0,68.

| Gruppe | Handler | Per år | Treff | Netto | t |
|---|---|---|---|---|---|
| Begge, samme retning | 19 | 8,0 | 73,7 % | +0,56 % | 1,08 |
| Bare CME | 11 | 4,6 | 36,4 % | −0,30 % | −0,53 |
| Bare Shanghai | 43 | 18,1 | 60,5 % | +0,52 % | 2,07 |
| Begge, mot hverandre | 0 | | | | |
| CME-regelen alene | 30 | 12,6 | 60,0 % | +0,24 % | 0,63 |
| Shanghai-regelen alene | 62 | 26,1 | 64,5 % | +0,53 % | 2,29 |

Når CME slår ut, slår Shanghai også ut i 63 % av dagene; motsatt 31 %. De har
aldri pekt hver sin vei. Bare lange: begge 11 handler +0,50 %, bare CME 6
handler −0,35 %, bare Shanghai 20 handler +0,24 %. Alle gruppene utenom
«bare Shanghai» er under 15 handler, og ingenting er signifikant i seg selv.
Den verste dagen med begge (10.04.2025, tollkaoset, Hydro −5,18 %) trekker
snittet for «begge» mye ned.

Filer: `sonde_kjor_hydro_begge.py` (ny), `sonder/hydro_begge.json`,
`sonder/sonde_kjor_hydro_begge.txt`, `sonder_ferdige.txt`.

---

### 02.12.2026 14:09, Claude Code (skyøkten, Nattsignaler)

**BARE NORSK TID** (Frodes beslutning: «Bruk bare norsk tid i prosjektet og
dashbordet. Jeg bor i norge og min klokke viser norsk tid»).

- Bordet: Shanghai-vinduet står nå som «14:00 til 08:00 norsk tid» (vintertid,
  regnet ut per dag, så det blir 15:00 til 09:00 om sommeren), og teksten om
  signalet og forklaringen under nattsignalet sier begge tidene i norsk tid.
  Pausene i Shanghai står som 18:00 og 02:00 norsk tid (19:00 og 03:00 om
  sommeren). «Ikke UTC» er tatt ut av teksten for de andre signalene, og en
  gammel tekst som sa «før klokka 15:00 norsk tid» om perpen (feil vindu) sier
  nå «før vinduet lukkes». Publisert som versjon 19, og signaltekstene er
  skrevet til databasen (versjon 19, bare feltet `signaler`).
- `tidskontroll.py`: kalenderen viser overgangene i norsk tid. New York
  stiller klokka 14.03.2027 kl. 08:00 og 07.11.2027 kl. 07:00 norsk tid.
- `notater/rutinetekster_nattsignaler_2026-12-02.md`: Shanghai-vinduet i
  norsk tid i alle tre tekstene. Er de alt limt inn, står Beijing-tid
  fortsatt i dem; ingenting annet i dem er endret.
- Skillene (`tid-og-tidssoner` i repoet og den personlige `tid-i-finans`):
  regelen er nå «bare norsk tid i alt som vises», og tabellen over
  sommertid står i norsk tid. Minnenotatet om tid er oppdatert med samme regel.
- Kodekommentarer som forklarer Beijing-tid er beholdt: koden må regne i
  kinesisk tid og UTC for å bli riktig, og det vises ikke.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `tidskontroll.py`,
`notater/rutinetekster_nattsignaler_2026-12-02.md`,
`.claude/skills/tid-og-tidssoner/SKILL.md`.

**Den andre økten må vite:** regelen gjelder hele prosjektet, også
Syklusbordet og loggen.

---

### 02.12.2026 14:03, Claude Code (skyøkten, Nattsignaler)

**NATTSIGNALER PUBLISERT SOM VERSJON 18** (Frodes bestilling: «Oppdater
artifact nå»). Siden fra `dashbord/dram.html` (riktig tidsstempel, fem
faner med Hydro-Shanghai, de gamle tallene fjernet). `tidskontroll.py` ga OK
før publisering, og main ble flettet inn først (loggkonflikt løst ved å
sortere innslagene etter tid).

Databasen (`data/dram`) er skrevet med `merge` fra en kjøring kl. 14:00 med
den nye samleren, versjon 17 til 18. Kurshistorikken (`dager`) ble utelatt
fra skrivingen og står derfor urørt i databasen som rutinenes hukommelse;
dokumentet uten den er 35 kB. **Kveldsrutinen 17:45 kjører koden i main**,
som ikke har rettelsen. Er grenen ikke flettet inn da, skriver den tallene
med vinduet til 10:00 og fire faner tilbake, og siden viser dem til
grenen er inne og neste rutine har kjørt.

Den ukentlige tidskontrollen (`trig_015f1iGdPpixvFyNAycRrzWP`) er rettet:
en rutine laget fra en skyøkt har tomt arbeidsområde (den andre øktens måling
13:52), så den henter nå `dram_dashbord.py` og `tidskontroll.py` med curl fra
raw.githubusercontent til `/tmp/tk`. Prøvd her med bare de to filene: OK.

Filer: `notater/LOGG.md`.

---

### 02.12.2026 13:58, Claude Code (Syklusbord-økten)

**DE FIRE RUTINETEKSTENE LIGGER NÅ I REPOET, OG RUTINENE SKAL BARE PEKE PÅ
DEM.** Frodes valg etter at tre andre veier var målt og forkastet. Nye filer:
`notater/rutiner/nattsignaler_0730.txt`, `_0845.txt`, `_0855.txt` og
`_1745.txt`, klippet ord for ord fra Nattsignal-øktens notat på grenen
`claude/charming-cannon-q6cuxh` og kontrollert tegn for tegn mot det (alle
fire IDENTISK).

Frode limer inn fire korte prompter, én per rutine, som henter sin egen fil
med cache-brekk og følger den. Etter det er hver framtidige tekstendring en
filendring jeg kan gjøre, og han limer aldri inn igjen. Det er samme mønster
som 07:08-rutinen for Syklusbordet.

**Hva som IKKE skal gjøres:** ingen rutine slettes, ingen erstattes med en ny.
De fire beholder id, klokkeslett, modell, varsling og kjøringshistorikk. Bare
promptteksten byttes, hele, ikke tillegg.

**Designvalget verdt å huske:** de harde reglene står i den KORTE prompten, og
ikke bare i filen. Den korte prompten er den delen bare Frode kan endre, så
den er stedet sperrene hører hjemme: ingen IAI-data eller private data til det
offentlige repoet, ikke commit, ikke push, ikke publiser siden, norsk tid,
ingen tankestrek, og at ingen av reglene er bevist. Kan filen en dag ikke
hentes, skal rutinen si det og gjøre INGENTING, ikke improvisere fra
hukommelsen. Det er viktigst for 08:45 og 08:55, som går før børsåpning.

Filer: `notater/rutiner/` (fire nye), `notater/LOGG.md`.
For Nattsignal-økten: etter at grenen din er flettet, er filene i
`notater/rutiner/` eneste levende kilde for de fire promptene. Notatet ditt
blir stående som historikk. Endrer du signaler eller blokker, endre filene, og
ikke rutinene: de peker nå på filene.

---

### 02.12.2026 13:52, Claude Code (Syklusbord-økten)

**EN RUTINESTARTET ØKT HAR TOMT ARBEIDSOMRÅDE. MÅLT 02.12.2026.** Frode spurte
om innlimingen kunne unngås, og den nærmeste veien var å erstatte de fire
Nattsignal-rutinene med rutiner laget herfra, som jeg da kunne endre selv. Den
veien er død, og det ble målt før den ble foreslått:

```
pwd                                   /home/user
ls -a                                 . ..        (tomt)
git rev-parse --show-toplevel         fatal: not a git repository
ls /home/user/syklusbordet-data       No such file or directory
dram_dashbord.py                      MANGLER
tidlig_varsel.py                      MANGLER
python3 -c "import pandas"            ModuleNotFoundError
```

**Konsekvensen:** en rutine laget med `create_trigger` fra en skyøkt kan ikke
kjøre noe som ligger i repoet. De fire Nattsignal-rutinene kjører
`dram_dashbord.py` og `tidlig_varsel.py`, og de leser og rydder i filer i
repoet med `git checkout`. De MÅ altså bli stående på flaten de kjører på nå,
der repoet er utsjekket og pandas er installert. Flytting er ikke en mulighet,
ikke bare uklokt.

**Dette forklarer også hvorfor de to nye rutinene fra i dag virker:**
07:08-rutinen henter data.json over `raw.githubusercontent` og skriver med
`ArtifactData`, og 06:45-rutinen bruker bare `gh`. Ingen av dem rører en fil i
repoet. Det var flaks i utformingen, ikke innsikt. **Regel framover: en rutine
laget herfra kan bare bruke nett og artifact-verktøy, aldri repoets filer
eller python-pakker utenfor standardbiblioteket.**

Samme prøve bekreftet 403 på GitHub en tredje gang, og at `gh auth status`
melder GH_TOKEN som ugyldig i en slik økt.

Prøven endret ingenting og startet ingen arbeidsflyt.

Filer: `notater/LOGG.md`.
For Cowork: de fire Nattsignal-rutinene skal ikke flyttes til skyrutiner.

---

### 02.12.2026 13:47, Claude Code (skyøkten, Nattsignaler)

**TIDSKONTROLL, SKILL OG MINNE** (Frodes bestilling: «Kan du lage et minne
eller en skill som sikrer at vi alltid tar hensyn til riktig tid i slike
prosjekter. Og at vi rutinemessig kontrollerer at logikken rundt tidssoner er
korrekt»).

- `tidskontroll.py` (ny, bare standardbiblioteket). A: kildene på ekte data
  (Hyperliquid t og T, Yahoo timesbar mot femminuttersbarer for CL=F og
  ALI=F, Sina kvartersbar 15:00 mot dagsbaren). B: vinduene på kunstige
  serier for fredag, søndag og mandag rundt hver overgang fra i fjor til om
  to år, avlesningen før vinduet er ferdig, `_slutt()`, medgått tid,
  grafens nattskygger, `sina_vindu()` over overgangene, `sina_natt()` med
  falske svar fra Sina (dagøkt, mellom øktene, nattøkt, sommer 08:55 og
  09:05), og `ferdige()`. C: kalender med neste overganger og ukene der USA
  og Europa har ulik sommertid. D: kjente feilmønstre i koden. 35 prøver
  består. Prøvd motsatt vei: med den gamle merkingen (barens start) slår A1
  og begge A2 ut.
- Gjennomgangen fant feil i GRAFEN: nattskyggene og dagsmerkene ble regnet
  som veggklokke-forskjeller (`d - d_no` med samme tidssone), mens kursene
  regnes i medgått tid. Natten klokka stilles, sto skyggen en time feil.
  `graf_med_signal()` la til timer med veggklokke-aritmetikk. Begge er
  rettet med `timer_mellom()`, `legg_til_timer()` og `nattvinduer()`.
  `natt_per_dato()` bruker nå `nattvindu()` (veggklokke eksplisitt); den
  gamle «slutt minus 11 timer» var riktig, men bare fordi Python regner
  veggklokke for tidspunkter med tidssone. `yahoo()` leser datoen i norsk tid.
- Kalenderen viser at «amerikansk stengning 22:00» ikke stemmer i ukene med
  ulik sommertid (14.03 til 27.03.2027 og 31.10 til 06.11.2027): da stenger
  New York 21:00 norsk tid. Perpvinduet er definert i norsk tid og er
  uendret, men beskrivelsen gjelder ikke de ukene.
- D-delen advarer om 42 mulige tidsfeil i eldre sonder. De sondene som målte
  reglene på bordet, er alt målt på nytt med riktig vindu.
- Skill: `.claude/skills/tid-og-tidssoner/SKILL.md`. Minne: notatet
  «tid-og-tidssoner-krav» i Claude Code-minnet for repoet.
- Skyrutine «Nattsignaler: tidskontroll mandag»
  (`trig_015f1iGdPpixvFyNAycRrzWP`), mandag 09:47 norsk tid, ny økt hver
  gang, svarer med utskriften. Laget av denne økten, så den kan endres
  herfra.

Filer: `tidskontroll.py` (ny), `.claude/skills/tid-og-tidssoner/SKILL.md`
(ny), `dram_dashbord.py`.

**Den andre økten må vite:** skillen gjelder hele repoet, også
Syklusbordet. Kjør `tidskontroll.py` før endringer som berører tid.

---

### 02.12.2026 13:45, Claude Code (Syklusbord-økten)

**EN AGENT KAN IKKE ENDRE EN RUTINE SOM ER OPPRETTET VIA http_api. MÅLT.**
Frode ba denne økten lime inn de nye rutinetekstene for Nattsignaler, fra
`notater/rutinetekster_nattsignaler_2026-12-02.md` på grenen
`claude/charming-cannon-q6cuxh`. Det går ikke. `update_trigger` svarte:
«this routine was created via "http_api", not by an agent. Agents can only
update routines they created (via create_trigger).» Det er samme sperre
Nattsignal-økten traff, og notatet hadde rett: bare Frode kan redigere dem.

**Dette er en regel verdt å kjenne, ikke et uhell.** Rutiner opprettet med
`create_trigger` fra en økt kan den samme flaten endre, slik 07:08-rutinen ble
endret i dag. Rutiner Frode har laget selv, eller som er laget via http_api
(de fire Nattsignal-rutinene, vakthunden 08:45 for Syklusbordet), kan ingen
agent endre. En rutine kan bare slå seg selv AV. Ikke prøv på nytt, og ikke
lag en ny rutine som erstatning uten at Frode ber om det: en ny rutine mister
kjøringshistorikken og klokkeslettet, og den vil stå ved siden av den gamle.

De fire tekstene er delt i én fil per rutine i denne øktens scratchpad, så
Frode kan lime dem inn én for én. Scratchpad forsvinner med økten; kilden er
notatet på grenen.

Rekkefølgen er viktig: tekstene har en overgangsregel som godtar både gammel
kode (to signaler, fire blokker) og ny (tre signaler, fem blokker), så de skal
limes inn FØR grenen flettes inn i main. Flettes grenen først, kan de gamle
tekstene nekte å skrive når de ser fem blokker.

Filer: `notater/LOGG.md`. Ingen rutine er endret, og grenen er ikke flettet.
For Cowork: ingenting å gjøre. Nattsignal-øktens gren står urørt.

---

### 02.12.2026 13:39, Claude Code (skyøkten, Nattsignaler)

**NYTT SIGNAL OG NY FANE: HYDRO-SHANGHAI** (Frodes bestilling: «Push. Fjern
gamle tall fra dashbord. De var feil uansett. Legg til nytt signal for
shanghai og ny fane for Hydro-Shanghai»).

- `dram_dashbord.py`: signalet `shfe` og regelen `hydro_shfe` (grense 1,0,
  start 02.12.2026, kost 0,073 %). Tre nye funksjoner mot Sina: dagsbarer
  (`getDailyKLine`), sanntid (`hq.sinajs.cn`, feltene åpning [2], siste [8],
  dato [17]) og kvartersbarer for grafen (`getFewMinLine`, merket med
  slutten i Beijing-tid). En bar regnes bare når den er ferdig (15:00
  Beijing), eller mens dagøkten pågår; under nattøkten (21:00 til 01:00)
  hører kursen til neste handelsdag og holdes utenfor dagens tall. Serien
  begynner 02.01.2018, samme periode som `i_utvalget`. Signalmerkene i
  grafen hentes fra dagsbarene, ikke fra kvartersbarene. `simuler()` tar nå
  natt-ordboken direkte, så alle signaltyper regnes likt. Fanene har feltene
  `fane` og `fane_under`, så de to Hydro-fanene kan skilles.
- `foer_rettelse` er fjernet fra `REGLER`, og siden viser ikke lenger de
  gamle tallene. Avsnittet under telleren forteller om Hydro-Shanghai.
- `dashbord/dram.html`: faner med eget navn, grafens forklaring og overskrift
  følger signalet (før sto «Perp xyz:DRAM» også på Hydro-fanen), vinduet
  forklares i Beijing-tid for Shanghai, «Kostnad mangler» i telleren er
  rettet (eldre feil: telleren hadde ikke `kost_pst`), og de innbakte
  reservedataene (`SEED`) er byttet fra 01.12 til en kjøring i dag. Testet
  lokalt i Chromium: seks faner, tre signalkort, ingen feil i konsollen.
- `tidlig_varsel.py`: Shanghai er med. Kjørt i dag 13:38: +0,92 %, nær
  grensen.
- Dagens tall: Shanghai +0,92 %, under grensen; ingen handel i dag. Første
  mulige handel som teller er 03.12.

**Rutinene er IKKE oppdatert.** Skyøkten fikk ikke endre dem: de er laget
via API av en annen økt, og agenter kan bare endre rutiner de selv har
laget. De nye tekstene for 08:45, 08:55, 17:45 og 07:30 ligger i
`notater/rutinetekster_nattsignaler_2026-12-02.md`, med lenke til hver
rutineside, til Frode. De har en overgangsregel (to signaler og fire blokker
er også i orden), så de kan limes inn før grenen flettes inn, og bør være
det: de gamle tekstene krever FIRE blokker og kan nekte å skrive når de ser
fem.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `tidlig_varsel.py`,
`notater/rutinetekster_nattsignaler_2026-12-02.md` (ny).

**Den andre økten må vite:** ingenting i dens filer er endret.

---

### 02.12.2026 13:27, Claude Code (skyøkten, Nattsignaler)

**1. TIDSSTEMPELET ER RETTET I SAMLEREN** (Frodes bestilling: «Korriger
beregninger i dashbord som endres med nytt tidspunkt for signal»).
`dram_dashbord.py`: ny `_slutt()`, og `candles()`, `yahoo_timer_lang()` og
`yahoo_timer()` merker barene med slutten. Baren som pågår, merkes med nå,
fordi sluttkursen dens er kursen nå; ellers ville avlesningen 08:45 mistet
siste tre kvarter. `natt_saa_langt()` henter startkursen med `_naermeste()`
(siste sluttkurs på eller før 22:00 eller 17:00), samme regel som
`natt_per_dato()`. Kontrollert: dagens natt blir lik i begge (perp −2,49,
aluminium +0,47), og NOD får 50 handler, som i `sonde_kjor_nattvindu_tid.py`.

`i_utvalget` i `REGLER` er byttet til de rettede tallene, med p som ensidig
binomisk på treffraten, slik de gamle var regnet:

| Regel | Handler | Treff | Netto | p | Korr |
|---|---|---|---|---|---|
| DRAM.DE | 44 til 39 | 70,5 til 64,1 % | 1,80 til 0,75 % | 0,005 til 0,054 | 0,283 til 0,158 |
| NOD.OL | 54 til 50 | 59,3 til 52,0 % | 0,70 til 0,34 % | 0,110 til 0,444 | 0,261 til 0,156 |
| AQ.ST | 54 til 50 | 81,5 til 74,0 % | 1,20 til 0,75 % | 0,0001 til 0,0005 | 0,367 til 0,303 |
| NHY.OL | 38 til 31 | 68,4 til 61,3 % | 0,90 til 0,35 % | 0,017 til 0,141 | 0,251 til 0,179 |

Hydro er målt på 403 dager mot 558 ved registreringen, fordi Yahoos
timesbarer nå begynner 12.07.2024. Siden (`dashbord/dram.html`): telleren
viser de gamle tallene i parentes, avsnittet om de nordiske reglene sier
hva som er rettet og at AQ sin sammenligning med nullfordelingen ikke er
kjørt på nytt, og grafens forklaring viser riktig vindu per signal (før
sto det 22:00 til 09:00 også for Hydro). Ikke publisert ennå: rutinene
kjører koden fra main, så siden og databasen må følge med når grenen er
flettet inn.

Simuleringen med riktig vindu (lange, 10 000 euro, bare ferdige økter):
DRAM.DE 17 handler, 8 treff, −499 euro (var +2 769); NOD 22 handler,
−640 (var +298); AQ 22 handler, 13 treff, +1 003 (var +2 310); Hydro 17
handler, +337 (var +666).

**2. SHANGHAI-ALUMINIUM MOT HYDRO, NIVÅET** (`sonde_kjor_shfe_alu_hydro.py`,
kriteriene skrevet før kjøring). Signal: SHFE AL, hovedkontrakten, dagsbarens
åpning til lukk (21:00 Beijing kvelden før til 15:00 Beijing). Handel: Hydro
i signalets retning, kjøp 09:00, salg 16:25, kostnad 0,073 %. Nivået velges
på funnperioden 2018 til 2026 og prøves uendret på 2014 til 2017, som verken
nattsøket eller noen annen sonde har sett.

| Grense | Handler 2018–26 | Per år | Treff | Netto | t | Lange netto |
|---|---|---|---|---|---|---|
| 0,50 | 1 019 | 114 | 58,3 % | +0,32 % | 5,24 | +0,35 % |
| 0,75 | 687 | 77 | 61,0 % | +0,44 % | 5,72 | +0,49 % |
| **1,00** | **474** | **53** | **63,3 %** | **+0,56 %** | **5,88** | **+0,57 %** |
| 1,25 | 324 | 36 | 62,3 % | +0,60 % | 4,98 | +0,64 % |
| 1,50 | 232 | 26 | 64,7 % | +0,69 % | 4,81 | +0,71 % |
| 2,00 | 128 | 14 | 65,6 % | +0,62 % | 2,96 | +0,71 % |

Kurven er flat over 0,75 til 1,75, så nivået henger ikke på én verdi.
- H1 holdeperioden: korrelasjon +0,138, t 4,30 over 949 dager. Ja.
- H2 på 1,00: 200 handler, 60,5 % treff, +0,31 % netto, t 2,62. Ja.
- H3 bare lange: 101 handler, 62,4 % treff, +0,45 %. Ja.
- V1 vinter (ferdig 08:00): 211 handler, 64,5 %, +0,59 %; sommer (ferdig
  09:00): 263, 62,4 %, +0,53 %. Ja, effekten ligger ikke i siste minutt.
- Kontroller: DNB −0,01 %, Telenor −0,27 %.
- Mot dagens regel (CME 1,6, rettet) på 384 felles dager: CME 30 handler,
  60,0 %, +0,24 %; SHFE 1,00 62 handler, 64,5 %, +0,53 %. AL og CME
  korrelerer +0,68.

Forbehold: kostnaden er kurtasje alene; spreaden i Hydro kommer i tillegg,
men er liten. En levende avlesning av SHFE før 09:00 er ikke bygget eller
testet; dagsbaren fra Sina er hentet etter stengning.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `sonde_kjor_shfe_alu_hydro.py`
(ny), `sonder/shfe_alu_hydro.json`, `sonder/sonde_kjor_shfe_alu_hydro.txt`,
`sonder_ferdige.txt`.

**Den andre økten må vite:** ingenting. Begge filene er Nattsignalers.

---

### 02.12.2026 13:20, Claude Code (skyøkten, Nattsignaler)

Skyøkten har tatt over eierskapet til Nattsignaler fra den lokale
DRAM-økten. Frode ba om et større søk: finnes det Oslo-papirer som
korrelerer med obskure futures eller perper natten før, og der bevegelsen
ikke er tatt ut i åpningskursen, men kommer gjennom dagen?

**1. TIDSSTEMPELFEIL (funnet underveis, `sonde_kjor_nattvindu_tid.py`).**
Begge kildene merker timesbaren med starttid. Kontrollert 02.12: Hyperliquid
oppgir selv t og T i baren, og for CL=F er Yahoos timesbar merket 08:00 lik
siste femminuttersbar før 09:00. `natt_per_dato()` velger baren merket
09:00, altså sluttkurs 10:00. Samme feil ligger i sondene som fant reglene
(`sonde_kjor_dram_natt.py` bruker `time_h.loc[t1]` med t1 = 09:00).
Kriteriene R1 til R3 sto i sonden før kjøring.

| Regel | Korr gammel | Korr riktig | Treff | Netto per handel | Lange netto |
|---|---|---|---|---|---|
| DRAM.DE | 0,284 | 0,158 | 70,5 til 64,1 % | +1,80 til +0,75 % | +1,53 til −0,39 % |
| NOD.OL | 0,256 | 0,156 | 58,5 til 52,0 % | +0,68 til +0,34 % | +0,06 til −0,29 % |
| AQ.ST | 0,365 | 0,303 | 81,1 til 74,0 % | +1,21 til +0,75 % | +1,00 til +0,46 % |
| NHY.OL | 0,248 | 0,179 | 69,0 til 61,3 % | +0,68 til +0,35 % | +0,24 til +0,20 % |

DRAM.DE og NOD treffer to av tre rettelseskriterier: grunnlaget var i
hovedsak den ekstra timen. AQ og Hydro treffer ingen. Det forklarer også
to gamle funn i ettertid: at forsinket inngang beholdt det meste av
fordelen, og at limitordre på åpningskursen tapte nettopp dagene signalet
traff. Den levende avlesningen er riktig, telleverket er det ikke.

**2. DET BREDE SØKET (`sonde_kjor_nattsok_oslo.py`).** Kriteriene K0 til K4
sto i sonden før kjøring, med riktig tidsstempel fra start. Universet: de
91 papirene på Oslo-listen med median omsetning minst 5 mill. kroner.
Signalets nattbevegelse mot papirets økt (åpning til lukk), med ES=F i
samme vindu regnet bort fra begge, og ekstreme dager klippet. Nullfordeling:
300 forskyvninger av alle signalene samtidig.

| Familie | Dager | Par | Par med \|t\| ≥ 3 | Null 95 % | K1-grense | Kandidater |
|---|---|---|---|---|---|---|
| F1 Yahoo-futures, V17 og V22 | 494 | 6 910 | 118 | 39 | 4,44 | 2 |
| F2 Hyperliquid-perper, V17 og V22 | 146 | 12 462 | 99 | 63 | 4,67 | 0 |
| F3 kinesiske futures, dagsbar | 2 225 | 5 606 | 176 | 27 | 4,44 | 9 |

- F1: Nasdaq ut over S&P (NQ=F) mot Pexip (t 5,43) og Autostore (4,58).
  Det er lead-lag fra amerikansk teknologi, kjent fra 01.12, ikke obskurt.
  Rett under grensen: aluminium mot Hydro (V22 4,25, V17 4,04) og palladium
  mot Hydro (4,21).
- F2: ingen par over grensen. **DRAM-perpen mot NOD gir t +0,16** med riktig
  vindu og USA regnet bort. Telenor går MOT risikonetter (XYZ100 −5,37,
  JP225 −4,83, og NQ=F −3,97 i F1): defensiv rotasjon, men K4 falt.
- F3: alle ni kandidater ble kontrollert mot vestlige tvillinger i samme
  vindu (`sonde_kjor_nattsok_kina_kontroll.py`, kriteriet C1 skrevet før
  kjøring), fordi den kinesiske dagsbaren begynner 21:00 Beijing kvelden før
  og spenner over hele den amerikanske økten. **Bare SHFE-aluminium mot
  Hydro består**: t 2,60 etter IF, ES, ALI=F (0,31) og HG=F. LU mot BlueNord
  og PP og PF mot TGS forsvinner når Brent tas med. TF, TS og jernmalm mot
  Hydro og PF mot Subsea 7 har ingenting de siste to årene selv før
  tvillingen tas med; der er C1-merket «vestlig» strengt tatt «svakt nå».
- AL mot Hydro i hovedsøket: andel i økten 0,50, grense 1,5 sd = 1,64 %,
  andre halvdel 78 handler med +0,42 % netto etter 0,30 %, lange 35 med
  +0,47 %. Sommertid gjør at den kinesiske dagøkten slutter 09:00 norsk tid,
  samme sekund som Oslo åpner: samme brist som for NOD.

To kodefeil ble rettet under kjøringen, før noe resultat ble brukt: en
tidsenhet (mikro- mot nanosekunder ga bare tomme serier) og at
kontrollkolonnene ES=F og IF sto igjen i rutenettet. Toppen av sonden sa
allerede at de skulle ut. Kriteriene ble ikke endret.

Filer: `sonde_kjor_nattvindu_tid.py`, `sonde_kjor_nattsok_oslo.py`,
`sonde_kjor_nattsok_kina_kontroll.py` (nye), `sonder/nattvindu_tid.json`,
`sonder/nattsok_oslo.json`, `sonder/nattsok_oslo_par.csv.gz`,
`sonder/nattsok_kina_kontroll.json` og utskriftene i `sonder/`,
`sonder_ferdige.txt`.

**Den andre økten må vite:** telleverket og in-sample-tallene på bordet
bygger på vinduet til 10:00. Ingenting er rettet ennå. Hydro-regelen bruker
CME-aluminium, og Shanghai-aluminium ser ut til å være det bedre signalet,
men det er en ny regel og krever egen sonde.

---

### 02.12.2026 12:45, Claude Code (Syklusbord-økten)

**FRODE: «LA DET STÅ.» INGEN TOKEN, SAKEN ER LUKKET.** Han spurte om vi lagde
en stor sak uten grunn, og det gjorde vi. Kostnaden ved å ikke rette
403-problemet er ett knappetrykk i uka, og det kommer to varsler som minner om
det: push fra 06:45-rutinen som feiler synlig, og e-post fra vakthunden 08:45.

Vei 2 av tre er altså valgt: 06:45-rutinen står enabled som varsler, Frode
starter ukekjøringen for hånd, og 07:08-rutinen fyller dashbordet etterpå uten
å trenge GitHub-tilgang. Det er samme arbeidsmengde for ham som de sju
foregående ukene, og dashbordet er det som ble bedre i dag.

Ikke be om et GitHub-token igjen, og ikke bygg om rutinen for å komme rundt
403-en, uten at Frode tar det opp selv. Målingene står i de to innslagene
over, så en ny økt trenger ikke gjøre dem på nytt.

Filer: `notater/LOGG.md`. Ingen kode, ingen rutine og ingen hemmelighet er
endret.
For Cowork: ingenting å gjøre.

---

### 02.12.2026 12:42, Claude Code (Syklusbord-økten)

**SELVREPARASJON ER UTELUKKET. 06:45-RUTINEN TRENGER ET TOKEN.** Prøve nummer
to kl. 12:45 målte om rutinen kan kalle `add_repo` med access «push» selv ved
hver kjøring. Den kan ikke: `ToolSearch` med
`select:mcp__claude-code-remote__add_repo,...` svarte «No matching deferred
tools found». Verktøyet finnes ikke i en rutinestartet økt, selv om
403-meldingen fra GitHub uttrykkelig peker på det. Det er en felle verdt å
huske: feilmeldingen foreslår en utvei økten ikke har.

**Hva prøven likevel viste at VIRKER:** økten leste `index.json` over
`raw.githubusercontent` uten problem, og rapporterte riktig at ukens tall alt
var hentet kl. 10:22. Rutinens egen logikk er altså i orden; det er bare
knappetrykket som mangler rettighet. Og 07:08-rutinen er uberørt: den bruker
`raw.githubusercontent` og `ArtifactData`, som begge virket i prøven 10:33.
**Halvparten av det Frode ba om i dag virker: dashbordet oppdateres av seg
selv. Det som ikke virker, er å starte innhentingen.**

**Veien videre er tilbake til alternativ 1 fra i dag:** et GitHub-token med
rett til å starte arbeidsflyter, lagt inn som nettverkshemmelighet på
miljøet, slik at proxyen legger det på kall til api.github.com fra alle økter
i miljøet. Da trenger ikke rutinen `gh`, bare curl, og tokenet står ingen
steder i repoet eller i prompten. Det krever at Frode lager tokenet, og det
er bedt om i chatten. **Ikke opprett det selv, og ikke legg et token i en
fil.**

**Rutinen står enabled.** Den feiler synlig og sender push-varsel, altså
virker den som en påminnelse om å trykke på knappen selv, i tillegg til
vakthunden 08:45 på e-post. Slå den ikke av uten at Frode ber om det.

Begge prøvekjøringene startet ingenting og endret ingen filer.

Filer: `notater/LOGG.md`.
For Cowork: 09.12 må ukekjøringen startes for hånd med mindre tokenet er på
plass. Dashbordet fylles uansett av 07:08-rutinen, så lenge tallene er i
repoet.

---

### 02.12.2026 12:41, Claude Code (Syklusbord-økten)

**06:45-RUTINEN HAR IKKE GITHUB-TILGANG, OG VILLE IKKE VIRKET 09.12.** Funnet
i to prøvekjøringer startet for hånd 02.12 kl. 12:39 og 12:45. Økten får HTTP
403 på alt mot GitHub, også på å bare lese repoet: «GitHub access to this
repository is not enabled for this session. Use add_repo to request access.»

**Dette retter en upresishet i min egen logg fra i formiddag.** Jeg skrev at
«en skyøkt har rett til å starte arbeidsflyten selv, målt 02.12.2026». Målingen
var ekte, men den ble gjort i DENNE Code-økten, ikke i en rutinestartet økt.
Rutinechatten antok at de to nye oppgavene arver repotilgangen fra økten som
opprettet dem, siden de ble laget herfra kl. 09:24 og 09:32. Det stemmer ikke.
Tilgangen følger ikke med.

Grunnen til at det ble oppdaget nå og ikke onsdag: rutinechatten påpekte at
antakelsen var uverifisert, og at første reelle test var 09.12. Den kunne
testes uten å starte noe, med en dispatch mot en gren som ikke finnes, så den
ble testet.

Prøvekjøringene startet ingenting og endret ingen filer. Begge stoppet på 403
før de kom til noe som skriver. Frode kan ha fått push-varsel fra dem.

**Hva som IKKE er blokkert:** bare dispatch krever tilgang. `index.json` kan
leses over `raw.githubusercontent`, og listen over kjøringer over
api.github.com uten pålogging, fordi repoet er offentlig. Det er bare det å
TRYKKE på knappen som trenger en rettighet.

Prøve nummer to måler om rutinen kan reparere seg selv ved å kalle `add_repo`
med access «push» i starten av hver kjøring. Går det, er rettingen én blokk i
rutinens prompt og ingen ny oppgave. Går det ikke, står alternativ 1 fra
02.12 igjen: `GH_DISPATCH_TOKEN` og curl. Resultatet føres i neste innslag.

Filer: `notater/LOGG.md` («Status nå»: advarsel på 06:45-rutinen, og
presiseringen om hvor dispatch-retten ble målt).
For Cowork: regn IKKE med at tallene kommer av seg selv 09.12 før dette er
avklart. Vakthunden 08:45 varsler som før.

---

### 02.12.2026 12:34, Claude Code (Syklusbord-økten)

**LENKEN HETER NÅ «NATTSIGNALER» I REPOET.** `dashbord/index.html` linje 380
sa fortsatt «DRAM-bordet, korte handler». Bordet skiftet navn 01.12.2026, og
lenken er Syklusbord-øktens fil, så den måtte endres her. Den heter nå
«Nattsignaler, korte handler». Kommentaren over CSS-klassen er oppdatert med
navneskiftet.

Klassenavnet `til-dram` står som det er, av samme grunn som filnavnene på
Nattsignaler-siden: å endre det ville rørt tre steder uten å gi noe.

`python3 dashbord/kontroller.py` kjørt etter endringen: alt i orden, 755 549
byte, filen kan publiseres som den er. **Den er ikke publisert fra denne
økten.** Cowork sa 02.12 at lenken var endret der; den endringen var ikke i
repoet, så den ble gjort rett i artifacten. Nå er repoet og det Frode ba om
likt, og neste publisering fra repoet overskriver ikke navnet tilbake.

Filer: `dashbord/index.html`, `notater/LOGG.md`.
For Cowork: publiser fra `dashbord/index.html` i repoet, aldri fra artifacten.

---

### 02.12.2026 11:39, Claude Code (Syklusbord-økten)

**ONSDAGSRUTINEN FØRER NÅ UKELOGGEN SELV OM TALLENE ALT ER SKREVET.** Dette
lukker svakheten som ble loggført 10:33 i dag. Endringen i selve rutinen er
gjort av Cowork-økten; denne økten har lagt den samme teksten i repoet, ord
for ord hentet fra rutinen med `get_trigger`, ikke gjenskapt fra en
oppsummering. Filen og rutinen er dermed identiske.

Bakgrunnen: 07:08-rutinen kan ikke føre ukeloggen, fordi en Claude
Code-skyøkt ikke har Projects-verktøyet (målt i prøvekjøringen 10:33, og det
lå ikke blant de utsatte verktøyene heller). Uten endringen ville 10:15 sett
at uken alt var skrevet, hoppet av, og da hadde uken falt ut av
`claude/syklusbordet-ukelogg.md` hver uke 07:08-rutinen virket.

**De sju endringene i rutineteksten:** punkt 3 heter nå «ER TALLENE ALLEREDE
SKREVET?» og hopper over punkt 4, 6 og 7, men lager rapporten og fører
ukeloggen; et vern mot dobbel oppføring leser loggen først og stopper hvis
det alt finnes en oppføring med samme dato som «laget»; bevaringskontrollen
mot databasen hoppes over når tallene alt er skrevet, men «avvist» og
«bevart» tas med; avsnittet heter nå «TRE FORSØK OG NORSK TID» og beskriver
07:08-rutinen; setningen om at «denne rutinen er eneste vei til databasen» er
borte, siden 07:08 også skriver; første kulepunkt i punkt 8 kan si at tallene
alt lå der; og punkt 9 sier at loggføringen ofte er hele jobben kl. 10:15.

**Punkt 3 i avvikslisten til 07:08-rutinen er rettet samtidig.** Den sa at
10:15 ville hoppe av og at uken da manglet i ukeloggen. Det stemmer ikke
lenger. Den sier nå at ukeloggen ikke er dens jobb, at den skal hoppe over
punkt 9 og si det i én linje, og at det ikke er et hull fordi 10:15 fører
loggen.

Merk at 10:15 og 13:15 er ÉN rutine med cron `15 10,13 * * 3`, ikke to. Det
kom opp fordi Frode spurte om 10:15 kunne slettes. Svaret er at den ikke kan
slettes alene, og at den nå har en jobb ingen annen kjøring kan gjøre.

Filer: `notater/onsdagsrutine_prompt_2026-11-18.txt` (19 linjer inn, 8 ut),
`notater/LOGG.md`. Rutinen `trig_01RmXrYePNnmjhYJMDxama2E` er oppdatert.
For Cowork: filen i repoet er nå lik rutinen din. Endrer du rutinen igjen, må
filen endres i samme slengen, ellers følger 07:08-rutinen en gammel tekst.

---

### 02.12.2026 10:33, Claude Code (Syklusbord-økten)

**DASHBORDET OPPDATERES NÅ AV EN SKYRUTINE, ET KVARTER ETTER INNHENTINGEN.**
Frodes bestilling: samme økt skal også oppdatere bordet når GitHub-kjøringen er
ferdig, regnet som 15 minutter fra start. Ny rutine «Syklusbordet: oppdater
dashbordet», `trig_01RmXrYePNnmjhYJMDxama2E`, onsdag 07:08 norsk tid. 07:00 ble
bestilt; planleggeren la på åtte minutter av seg selv.

**Marginen er målt, ikke gjettet.** De tre siste ekte kjøringene tok 9,4, 9,3
og 11,5 minutter (02.12, 25.11 og 18.11, fra Actions-API). Et kvarter holder
med god margin, og rutinen skriver ingenting hvis `laget` i data.json ikke er
fra i dag, så en sen kjøring gir ikke gale tall, bare en linje om at den venter.

**Prompten ligger ETT sted.** Rutinen henter
`notater/onsdagsrutine_prompt_2026-11-18.txt` fra repoet og følger den ord for
ord, i stedet for å ha en kopi av de 98 linjene i rutineteksten. Da kan de ikke
gli fra hverandre. Rutinens egen tekst har bare sammenhengen og fire avvik:
den venter ikke, den endrer ikke rutinefilen, den gjør databaseskrivingen selv
om ukeloggen ikke kan føres, og den publiserer ikke siden på nytt.

**En rutinestartet økt HAR `ArtifactData`.** Det var usikkert, siden
`create_trigger` advarer om at rutinen ikke lagrer connectors. Målt i en
prøvekjøring 02.12.2026: verktøyet finnes, men som utsatt verktøy, så det må
hentes med `ToolSearch` «select:ArtifactData» før det kan brukes. Advarselen
gjelder altså andre connectors, ikke artifact-databasen.

**SVAKHETEN SOM MÅ KJENNES:** skriver rutinen uken kl. 07:08, kommer Frodes
egen rutine kl. 10:15 til å se at uke.ny_dato alt er satt og hoppe av, og da
fører den heller ingen oppføring i ukeloggen `claude/syklusbordet-ukelogg.md`.
Har den nye rutinen ikke Projects-verktøyet, mangler uken i ukeloggen selv om
tallene står på bordet. Rutinen er bedt om å si det tydelig i rapporten hver
gang det skjer. Skal det lukkes, må Frodes 10:15-rutine endres til å føre
ukeloggen også når databasen alt er skrevet, og det er en endring i hans egen
rutine og i rutinefilen, ikke her.

Prøvekjøringen ble startet for hånd 02.12 kl. 10:33, fordi databasen da fortsatt
sto på forrige uke (uke.ny_dato 25.11 07:38) mens data.json i repoet var fra i
dag kl. 10:27. Frodes rutine kl. 10:15 hadde gått for tidlig: arbeidsflyten ble
startet 10:18 og la fila i repoet 10:27.

Filer: `notater/LOGG.md` («Status nå»: onsdagen beskrevet som to skyrutiner).
Ingen kode er endret, og rutinefilen er urørt.
For Cowork: onsdagstallene skal nå stå på bordet før kl. 07:30. Blir de ikke
det, varsler vakthunden 08:45, og rutinene 10:15 og 13:15 er fortsatt reserve.

---

### 02.12.2026 10:25, Claude Code (Syklusbord-økten)

**EN SKYRUTINE STARTER NÅ UKEKJØRINGEN. GITHUBS CRON HAR ALDRI VIRKET.**
Frode startet innhentingen for hånd i dag, og sa at det ikke så ut som den
hadde prøvd å kjøre i det hele tatt. Det stemte. Jeg hentet hele historikken
fra Actions-API, og den er verre enn det som sto i «Status nå»: i sju uker på
rad, 21.10 til 02.12.2026, har Frode startet kjøringen selv, og ingen av
cron-forsøkene har fyrt innenfor vinduet sitt en eneste gang. Vinduet er
00:48 til 11:48 UTC. Den tidligste planlagte kjøringen i hele historikken kom
14:31 UTC, og 21.10, 18.11 og 02.12 fyrte ikke i det hele tatt. Null av rundt
84 forsøk. Det som sto i loggen før, «6,6 til 8,8 timer for sent, fjerde uke
på rad», var altså for mildt.

Mønsteret er tolv forsøk som blir borte, og så én eller to kjøringer tre til
sju timer for sent. Det ser ut som at GitHub holder én kø per arbeidsflyt og
forkaster de elleve andre som dubletter, og at køen tømmes når det er
kapasitet. Er det riktig, hjelper det ikke å legge til flere cron-forsøk; det
er den samme køen som forkastes flere ganger.

Fire veier ble lagt fram for Frode: gi vakthunden `GH_DISPATCH_TOKEN` så den
trykker på knappen, la en egen skyrutine gjøre det, flytte cron til tirsdag
kveld så forsinkelsen lander onsdag morgen, eller flytte innhentingen ut av
Actions. **Frode valgte skyrutinen.** De to første er de eneste som løser at
kjøringen forsvinner helt; tirsdag kveld er et plaster, og å flytte ut av
Actions er for stort for et problem som er ett knappetrykk.

**Rutinen:** «Syklusbordet: start ukentlig innhenting»,
`trig_01Jtvt5AzAD3KXpz9KJSUMKb`, onsdag 06:45 norsk tid, første gang
09.12.2026. Den leser `index.json` på main, regner om til norsk tid med
zoneinfo, og starter `ukentlig.yml` bare hvis tallene ikke alt er fra i dag og
ingen kjøring står i kø. Den venter ikke på kjøringen, skriver ingen filer og
committer ingenting. 06:45 er valgt for å ligge to timer foran vakthunden
08:45 og godt foran onsdagsrutinen 10:15.

**Den trenger ikke noe token.** Jeg målte det før rutinen ble laget: en skyøkt
har selv rett til å starte arbeidsflyten. En dispatch mot en ugyldig gren gir
422 «No ref found», ikke 403. Spørsmålet om å sette `GH_DISPATCH_TOKEN` på
vakthunden, som har stått som åpen avgjørelse siden 21.10, er dermed ikke
lenger nødvendig å svare på.

**FELLEN SOM MÅ HUSKES:** `vakt_ukentlig.py` stopper bare kjøringer av typen
`schedule`. En `workflow_dispatch` slipper alltid gjennom, uten kontroll. Hele
dublettvernet for den nye rutinen ligger derfor i rutinens egen prompt, ikke i
vakta. Endrer noen den prompten, må kontrollen av `index.json` bli med, ellers
kan det bli to innhentinger samme dag. Cron-forsøkene i `ukentlig.yml` står
urørt som reserve, og vakta stopper dem som før.

Rutinen lagrer ingen connectors, men den trenger ingen: den bruker bare `gh`
og Python.

Filer: `notater/LOGG.md` («Status nå»: Ukeflyt delt i tre punkter, med målingen
og rutinen). Ingen kode er endret.
For Cowork: ingenting å gjøre. Fra 09.12 skal tallene komme av seg selv; blir
de ikke det, varsler vakthunden 08:45 som før.

---

### 02.12.2026 10:20, Claude Code (Syklusbord-økten)

**EVALUERINGSPROTOKOLLEN FOR CHAMPIONEN ER GJORT KJØRBAR.** Ny modul
`shadow_protokoll.py`. Protokollen fra 12.11.2026 hadde grensene, og
`shadow_utfall.py` regner avkastningene, men avsnitt 5 var et løfte om at en
økt skulle samle segmentene til klynger og si fra. Med 24 måneders modning må
løftet holdes av økter som ikke finnes ennå, og et løfte som ikke er kode blir
tolket på nytt hver gang. Modulen gjør regnestykket: den samler segmentradene
til makroklynger (klyngen er snittet av segmentenes meravkastninger, ikke et
lagret tall), bruker varsel ved tre, forkasting ved fem og bestått ved seks,
og skriver status med de faste forbeholdene protokollen krever.

Den **avgjør ingenting**, skriver **ingen filer** og gjør **ingen nettkall**.
Den er med vilje IKKE koblet til ukekjøringen, fordi onsdagsrutinen ikke skal
vise shadow-status (Frodes regel 05.10.2026); den kjøres for hånd med
`python3 shadow_protokoll.py`. Den er ikke hashet av Championen, av samme
grunn som `shadow_utfall.py`: en feil her skal kunne rettes uten å gjøre
Championen ugyldig. D95 holdes utenfor, slik avsnitt 1 sier.

**En presisering er registrert samtidig, og den er ny:** protokollen sier
«etter fem modne klynger», og når klynge nummer seks modnes kan det leses som
de fem første, de fem siste eller alle modne. Modulen bruker regelen for N
klynger på de N FØRSTE, etter modningsdato. Det er den eneste lesningen som
ikke lar utfallet henge av hvor mange klynger som kom senere. Presiseringen er
gjort nå fordi `shadow/shadow_events.csv` fortsatt har null innganger og
`shadow/shadow_outcomes.csv` bare overskriften, altså før noe utfall er kjent.
Samme vilkår som presiseringen i avsnitt 3 fra 12.11.2026.

Ni nye tester, 32 av 32 består: at d95 ikke teller, at tre klynger med negativ
median gir varsel og ikke forkasting, at forkasting krever BEGGE kravene i 5b,
at bestått krever både antall og størrelse i 5c, at en god sjette klynge ikke
opphever forkastingen fra de fem første, at en klynge uten kjøpbart papir står
i nevneren men ikke i medianen, at de sekundære horisontene ikke avgjør, og at
modulen ikke skriver filer og ikke kaster når en kilde er nede.

Ingenting i avsnitt 1 til 10 i protokollen er endret. Grensene står som de ble
forhåndsregistrert.

Filer: `shadow_protokoll.py` (ny), `test_shadow_oos.py`,
`notater/champion_evaluering.md` (nytt avsnitt 11), `notater/OVERLEVERING.md`.
For Cowork: ingenting å gjøre. Kjør `python3 shadow_protokoll.py` hvis du vil
se hvor protokollen står; svaret er «ikke avgjort» til første inngang kommer.

---

### 02.12.2026 10:15, Claude Code (Syklusbord-økten)

**LOGGEN RULLET VED MÅNEDSSKIFTET.** November er flyttet til
`notater/logg/2026-11.md`, 61 innslag, ord for ord. LOGG.md gikk fra 204 KB
til 77 KB og har nå desember (18 innslag) og «Status nå».

Kontrollert tre veier før commit: den flyttede delen er tegn for tegn lik det
som sto i LOGG.md (bare den tomme linjen foran skilletegnet er borte), alle 61
innslagsoverskriftene står i samme rekkefølge, og `git diff` viser 0 tillegg
og 2241 slettinger i LOGG.md, altså at det som står igjen er et rent prefiks
av den gamle filen.

Merk for den andre økten: rullingen rører bare november, så et innslag du
skrev i dag står der det sto. Skriver begge øktene i LOGG.md samtidig neste
gang en måned rulles, kan det gi en merge-konflikt; da er `notater/logg/` fasit
for det som er flyttet.

Filer: `notater/LOGG.md`, `notater/logg/2026-11.md` (ny).
For Cowork: ingenting å gjøre, men les «Status nå» i LOGG.md, ikke bunnen av
filen: eldre innslag ligger nå i `notater/logg/`.

---

### 02.12.2026 10:05, Cowork

Lenken fra Syklusbordet til det andre bordet byttet navn fra «DRAM-bordet,
korte handler» til «Nattsignaler, korte handler» (Frodes bestilling), slik
innslaget om navnebyttet 01.12.2026 ba om. Bare lenketeksten er endret, på
linje 380 i `dashbord/index.html`: lenkeadressen, klassen `til-dram` og
kommentaren i stilen er uendret, og alle andre linjer i filen er byte for byte
like. Arbeidskopien var lik main før endringen, og `kontroller.py` gikk
gjennom uten feil og uten advarsler. Dashbordet er publisert som versjon 91
fra live-versjonen med en tekstendring (samme linje 380 og samme antall linjer
som kilden før endringen), og toppen av siden er kontrollert: `<title>` står
først, og omslaget er ikke doblet. Siden er ikke åpnet i en nettleser.
**Filer:** `dashbord/index.html`, `notater/LOGG.md`; dashbordet v91.
**Claude Code må vite:** Kilden i repoet og den publiserte siden er like etter
Frodes push. Er det publisert noe annet til dashbordet før den pushen, må det
leses inn i `dashbord/index.html` først. Filnavn og dokument for Nattsignaler
(`dram.html`, `dram_dashbord.py`, dokumentet `dram`) er ikke rørt.

### 02.12.2026 09:48, Claude Code (DRAM-økten)

**ELKEM MOT KINESISK SILISIUM: FORKASTET.** Frode spurte om råvarer med
futures som kan kobles til Elkem, Borregaard eller Norske Skog. Bare Elkem
hadde gode kandidater: industrielt silisium (GFEX, SI) og ferrosilisium
(ZCE, SF). Begge har bare dagøkt, 09:00 til 15:00 Beijing, altså 02:00 til
08:00 norsk vintertid og 03:00 til 09:00 sommertid. Det er målt i Sinas
timesbarer, ikke antatt. Borregaard og Norske Skog ble kontroller.

Sonden `sonde_kjor_elkem_silisium.py`, kriterier skrevet før kjøring.
Signalet er åpning til lukk i den kinesiske dagøkten, fordi lukk til lukk
overlapper Oslos økt og hopper når hovedkontrakten rulles.

| | SI silisium | SF ferrosilisium |
|---|---|---|
| Dager | 922 fra 22.12.2022 | 2037 fra 22.03.2018 |
| Korrelasjon mot Elkems økt | +0,070 | +0,045 |
| K1 t (krav 2,3) | 2,13 **NEI** | 2,04 **NEI** |
| Handel 1,0 sd | 238 handler, 56,3 %, +0,193 % | 425 handler, 56,2 %, +0,173 % |
| K2, K3, K4a, K5 | ja | ja |
| K4b med CSI 300 og SPY | t 1,72 **NEI** | t 1,88 **NEI** |
| CSI 300 alene mot Elkem | t 2,59 | t 1,77 |

**Det avgjørende er K4b.** Kinesiske aksjer i samme økt forklarer Elkems
dag minst like godt som silisium, i SI-perioden bedre. Det er kinesisk
risikostemning som slår gjennom, rimelig nok for et selskap med stor
silikonvirksomhet i Kina, og ikke silisiumprisen. Effekten er dessuten en
størrelsesorden svakere enn Hydro: korrelasjon 0,07 mot 0,25.

En mulig ny hypotese, «kinesiske aksjer om natten forutsier Oslo-papirer
med Kina-eksponering», er funnet i disse tallene og er derfor ikke testet.
Den måtte i så fall ha egne kriterier og et bredt utvalg, ikke Elkem alene.

To ting om arbeidet: CSI 300 fra Yahoo ga ingen rader, så indeksfuturen IF
fra Sina ble brukt i stedet. Og første utkast kuttet SF til SIs periode;
det ble endret til full historikk etter at SI-tallene var sett, men før
noe SF-tall var sett. Begge står i sonden.

Filer: `sonde_kjor_elkem_silisium.py` (ny), `sonder/elkem_silisium.json`,
`sonder/sonde_kjor_elkem_silisium.txt`.

---

### 02.12.2026 08:54, Claude Code (DRAM-økten)

**SIGNALENE STÅR RETT UNDER KNAPPEN** (Frodes beslutning). Forklaringen til
«Hent nyeste tall» sto mellom knappen og fanene og dyttet signalkortene ned.
Den er flyttet til under faneinnholdet, og teksten er rettet: den nevner nå
varselet 07:30 og sier «feltet øverst» i stedet for «feltet over». På
signalsiden er innledningen «Dette er signalene, ikke papirene ...» fjernet,
etter Frodes ønske. Rekkefølgen er nå alderen, knappen, fanerekken og så
signalkortene. Fanerekken står fortsatt mellom knappen og kortene, så den
ikke hopper når man bytter fane.

Bordet er publisert som **versjon 17**. Kontrollert lokalt: to signalkort
rett under fanene, ingen feil i konsollen.

Filer: `dashbord/dram.html`.

---

### 02.12.2026 08:50, Claude Code (DRAM-økten)

**DE TRE ELDRE RUTINENE ER OPPDATERT TIL TO SIGNALER OG FIRE REGLER**
(Frodes ja). Ombyggingen 01.12 til Hydro og signalfane ble ikke fulgt opp i
rutinetekstene, og det skulle vært gjort samme dag. De sa fortsatt «TRE
regler», sjekket at instrumenter hadde «tre blokker», og rapporterte bare
perpen. Morgenrutinen 02.12 klarte seg ved skjønn (den så fire blokker og
skrev likevel), men det var flaks.

Endret i alle tre (08:45 `trig_01MyQsq5HuWfv8tEAAAng8Dp`, 08:55
`trig_01Sj6Zjghn5RYbr3usiX3hD4`, 17:45 `trig_01FL7jBNedu3k5QeNd1DN9mD`),
klokkeslett uendret:
- navnet er «Nattsignaler: ...» i stedet for «DRAM-bordet: ...»
- bakgrunnen beskriver begge signalene, vinduene, grensene og hvilke papirer
  hvert styrer, og sier at signalene ligger i listen `signaler`
- sjekken krever FIRE blokker og to signaler, perp og alu
- svarene rapporterer begge signalene og alle fire papirene
- **ny rydderegel:** samleren skriver `dashbord/dram_data.json` i repoet, og
  da ba en stop hook i skyen kjøringen 02.12 om å committe. Kjøringen nektet,
  riktig nok, men da ble svaret om hooken den siste meldingen, og det er den
  siste meldingen som går på e-post. Nå kjører rutinene `git checkout --
  dashbord/dram_data.json` etter at tallene er i databasen.
- 17:45 leser morgenens signaler fra det GAMLE dokumentet, for kl. 17:45 har
  aluminiumsvinduet for neste natt alt åpnet.

**Kveldsrutinen 01.12 gikk ikke.** Den traff kontoens femtimersgrense og
stoppet etter ett sekund. Morgenrutinen 02.12 hentet det som manglet, så
ingenting er tapt, men det betyr at mange kjøringer tett kan sperre
rutinene.

---

### 02.12.2026 08:39, Claude Code (DRAM-økten)

**TIDLIG VARSEL PÅ E-POST KL. 07:30 HVERDAGER** (Frodes bestilling: «Da vet
jeg om jeg må følge med senere»). Ny skyrutine «Nattsignaler: tidlig varsel
07:30», `trig_01FSmsCrSvK69FcirUxas8FV`, cron `CRON_TZ=Europe/Oslo 30 7 * *
1-5`, e-post på, ingen tilkoblinger. Den går i skyen og ikke på PCen, som
er av før 08-09.

Rutinen kjører `tidlig_varsel.py` og svarer med utskriften ord for ord.
Skriptet bruker samlerens egne funksjoner, så tallene er de samme som
bordet viser, og det **skriver ingenting**: ikke databasen, ikke repoet.
For hvert signal står bevegelsen så langt, hvor mange prosentpoeng som
mangler til grensen, når siste kurs i kilden er fra, og hvilke papirer
signalet styrer. Første linje er en overskrift, for eksempel
«Nattsignaler 07:30: begge langt unna grensen».

**Klassene, satt før første kjøring:** OVER GRENSEN, NÆR GRENSEN (to
tredeler av veien, altså 2,0 % for perpen og 1,07 % for aluminium) og LANGT
UNNA. Første utkast brukte et fast bånd på 1,0 prosentpoeng, men det ville
sagt «nær» for aluminium allerede ved 0,6 %, og varselet ville ropt ulv de
fleste morgener. Grensene er ulike, så båndet må være en andel.

Merk: aluminium er en tynn kontrakt, og siste timesbar kan være flere timer
gammel. Varselet sier derfor alltid hvor gammel siste kurs er.

Filer: `tidlig_varsel.py` (ny).

---

### 01.12.2026 15:19, Claude Code (DRAM-økten)

**3,0-GRENSEN FOR PERPSIGNALET ER TESTET OG STÅR.** Frode spurte om den var
bedre på 2,9 eller 3,1. Sonden `sonde_kjor_perp_terskel.py` måler kurven,
men hensikten er motsatt av å finne beste terskel, og det står i sonden:
reglene ER registrert på 3,0 med telleverk på 0 av 30, så å flytte grensen
til tallet som måler best på de samme dagene er å tilpasse regelen til støy
i sitt eget utvalg. Beslutningsregelen sto skrevet før kjøring:
**sonden endrer ikke grensen.** Den har to utfall, «stol mer» eller «stol
mindre», og utfallet ble det kjedelige jeg håpet på.

**1. 2,8, 2,9 og 3,0 er samme regel.** Ikke én natt i utvalget faller mellom
dem. Alle tre gir 44 handler på DRAM.DE og 54 på NOD og AQ, med identiske
treffrater og identisk netto. Spørsmålet om 2,9 har altså ikke noe svar å
gi: det er ikke en annen regel på disse dataene.

**2. Kurven er flat over hele området.** Netto per handel:

| Grense | DRAM.DE | NOD.OL | AQ.ST |
|---|---|---|---|
| 2,5 % | +1,76 % | +0,71 % | +1,09 % |
| **3,0 %** | **+1,80 %** | **+0,70 %** | **+1,20 %** |
| 3,2 % | +1,99 % | +0,72 % | +1,13 % |
| 3,6 % | +1,69 % | +0,84 % | +1,04 % |
| 4,0 % | +1,39 % | +0,50 % | +0,61 % |

**3. De tre papirene er uenige om hvor toppen ligger:** DRAM 3,2, NOD 3,6,
AQ 2,8. Det er det avgjørende. Fantes det et ekte optimum i signalet, ville
de tre pekt samme vei. Uenigheten sier at forskjellene mellom nivåene er
støy, og at terskelen bare er et handelsfilter. Regelen hviler på den
terskelfrie korrelasjonen natt mot økt, som er +0,283 for DRAM, +0,261 for
NOD og +0,367 for AQ.

**4. Fellen som ble unngått, og som er verdt å ha skrevet ned:** NOD har
p 0,110 på 3,0, altså over kravet om 0,10, men p 0,092 på 2,5. Det finnes
altså en terskel som ville gjort NOD-regelen «signifikant». Å flytte den dit
er å kjøpe signifikans på de samme 145 dagene som fant sammenhengen. Den
står på 3,0.

**5. En liten ting som ble avdekket underveis, og som ikke er en feil men
verdt å vite:** telleverket på bordet måler «riktig» på BRUTTO, slik regelen
ble registrert. På NOD og AQ er det det samme, for kostnaden er 0,073 %. På
DRAM.DE med 0,25 % skiller de seg: 70,5 prosent brutto, 63,6 prosent etter
kostnad. Begge over 60, så kravet er ikke i fare, men en regel kan i
prinsippet bestå 60-prosentkravet brutto og likevel ha under 60 prosent
handler som tjener penger. Sonden rapporterer nå begge.

Bordet er ikke endret, og ingen regel er endret. Dette er bare en test av
en regel vi alt har.

Filer: `sonde_kjor_perp_terskel.py` (ny), `sonder/perp_terskel.json`,
`sonder/sonde_kjor_perp_terskel.txt`, `sonder/perp_terskel_graf.svg`.

---

### 01.12.2026 15:11, Claude Code (DRAM-økten)

**Bordet heter nå «Nattsignaler»** (Frodes beslutning). Navnet DRAM-bordet
ble gitt da det fantes én regel på ett signal om minne. Nå er det fire
regler på to signaler, og bare det ene handler om minne. Logoen er en mørk
avrundet firkant med en fet sikksakk som går flatt og så hopper, og en prikk
i aksentfargen der den bryter ut. Den bruker `--ink` og `--ground`, så den
snur seg riktig i mørk modus.

**Filnavnene står urørt.** `dashbord/dram.html`, `dram_dashbord.py` og
dokumentet `dram` i databasen heter som før. Å endre dem ville krevd at alle
tre rutinene, databasen og lenken fra Syklusbordet ble endret samtidig, uten
at noe ble bedre. **Lenken fra Syklusbordet sier fortsatt «DRAM-bordet»**;
den ligger i `dashbord/index.html`, som tilhører Syklusbord-økten.

**Og tre feil i hjelpetekstene, funnet fordi Frode ba meg se på dem**
(simuleringen på Hydro-fanen):

1. **Teksten påsto en retning som var feil.** Trendblokken sa «signalet
   tjente penger når ETFen falt, og tapte når den steg». Det var sant for
   DRAM, der stigende trend ga −58 euro per handel og fallende +214. På
   Hydro er det motsatt: +95 mot −32. Påstanden ble skrevet inn den gangen
   bordet bare hadde DRAM, og arvet uendret til tre nye faner. Teksten leser
   nå retningen ut av tallene.
2. **«ETFen» om alt.** Norsk Hydro er ikke en ETF. Papirets eget navn
   brukes nå, både i overskriften, i de to feltene og i ordreboksen.
3. **Grensen ble skrevet med null desimaler.** Hydro-ordren sa «under
   grensen på 2» der grensen er 1,6. Samtidig sto tallene med punktum i
   stedet for komma. Begge rettet med `_n()` i samleren.

Dette er samme mønster som i forrige innslag: tekst skrevet da bordet hadde
ett signal og ett papir, som blir feil når det får flere, og som ser like
riktig ut til noen leser den. **Alt som står i en fane må hentes fra fanens
eget instrument, også ordene.**

Bordet er publisert som **versjon 16**.

Filer: `dashbord/dram.html`, `dram_dashbord.py`, `dashbord/dram_data.json`.

---

### 01.12.2026 15:07, Claude Code (DRAM-økten)

**«Premie og funding» og «Grunnlaget for regelen» er fjernet fra alle faner**
(Frodes beslutning: de tilfører ikke noe). Han har rett, og grunnen er at
begge sto dublert etter ombyggingen tidligere i dag: premie, funding, mark,
orakel og døgnvolum står på perpens signalkort på startsiden, og
grunnlagstallene står i kortet «Alle tre reglene» nederst, som dessuten er
det eneste stedet de hører hjemme ved siden av telleren.

**Fjerningen avdekket en feil jeg ikke hadde sett:** premie-kortet leste
`d.perp` og ble tegnet på ALLE faner, også Hydro, som ikke har noen perp.
Hydro-fanen viste altså DRAM-perpens premie og funding som om de gjaldt
aluminium.

**Og den samme feilen satt i nattsignalkortet.** Det leste `d.natt`, altså
perpsignalet, på alle fanene. Hydro-fanen viste +0,63 prosent, som er
perpens nattbevegelse, i stedet for aluminiums −0,37. Kortet slår nå opp
instrumentets eget signal i `d.signaler`, og teksten er gjort generell:
signalets navn, marked og vindu kommer fra signalet i stedet for å være
skrevet inn som «perpen» og «22:00 til 09:00».

Lærdommen er verdt å notere for neste ombygging: da bordet hadde ett signal,
var det riktig å lese `d.natt` overalt. Da det fikk to, ble hver slik
lesning en feil, og de ser like riktige ut som før helt til noen ser på
tallet. Alt som tegnes per instrument må hente fra instrumentet.

Bordet er publisert som **versjon 15**.

Filer: `dashbord/dram.html`.

---

### 01.12.2026 15:02, Claude Code (DRAM-økten)

**NORSK HYDRO REGISTRERT, OG BORDET HAR FÅTT EN SIGNALFANE** (Frodes
beslutninger). Bordet følger nå **to signaler og fire regler**, og det er en
strukturell endring: fram til i dag var «signalet» og «bordet» samme sak.

**1. Undersøkelsen først.** `sonde_kjor_hydro_alu.py`, kriterier skrevet før
kjøring og fire kontroller som kunne avlivet funnet. Alle kontrollene
består:

| | Netto |
|---|---|
| **Aluminium mot Hydro** | **+0,903 %** |
| SPY mot Hydro | −0,527 % |
| Aluminium mot DNB | −0,090 % |
| Aluminium mot Telenor | −0,067 % |

Og etter at aluminiumsbevegelsen i Oslos åpningstid er regnet helt bort,
står b_økt på +0,411 med **t 6,61**, altså høyere enn rått. Det er ikke
global risiko og ikke Oslo generelt.

**Men regelen besto ikke sin egen spesifikasjon.** K2 krevde minst 25
handler på HVER terskel fra 0,5 til 2,0, og 2,0 forekommer bare 18 ganger på
558 netter. Den er registrert likevel, etter Frodes uttrykkelige valg om å
se bort fra K2. Det står i registreringsnotatet, for det er forskjell på en
regel som besto og en som ble registrert likevel.

**2. Grensen ble 1,6 og ikke 1,9.** Frode ba først om 1,9. Følsomhetskurven
er glatt og monoton fra 1,4 til 1,9, så 1,9 er ikke et heldig enkeltpunkt,
men ved 1,9 fyrer regelen bare **ti lange handler på 2,3 år**. Kravet om 30
nye handler ville tatt sju år. Ved 1,6 er det 17 signaler i året begge veier.
Han valgte 1,6 da det ble lagt fram. Lærdommen er verdt å ha skrevet ned:
**en større gevinst per handel er verdiløs hvis regelen aldri kan avgjøres.**

| Grense | Handler | Lange | Netto | p |
|---|---|---|---|---|
| 1,5 % | 55 | | +0,604 % | 0,029 |
| **1,6 %** | **38** | **20** | **+0,903 %** | **0,0168** |
| 1,9 % | 22 | 10 | +1,576 % | 0,026 |

**3. Signalfanen er ny startside.** Den viser bare signalene, med farge og
beskjed: grønt når det er utløst opp, rødt når utløst ned, grått under
grensen. Hvert kort sier hvilke papirer signalet styrer, om vinduet er
ferdig, og hva grensen er. Perpkortet har også mark, orakel, premie,
funding og døgnvolum. Flere signaler legges til i `SIGNALER` i samleren.

**4. Samleren er bygget om.** `SIGNALER` er en egen liste, hver regel peker
på sitt signal med feltet `signal`, og vinduene (`ut_t`, `inn_t`) og
grensen følger signalet i stedet for å være globale konstanter. Grafen,
simuleringen, telleverket, renters rente og kommandoen tar alle signalets
eget vindu og grense.

**Tre feil funnet og rettet under ombyggingen:**
- En lapp falt på et anker og skrev ingenting, mens neste lapp kjørte mot
  den urørte filen. Ingen skade, men det er grunnen til at `&&` mellom
  lappene er riktig og en ny linje er feil.
- **Navnekollisjon:** parameteren `serie` i `instrument()` het det samme som
  en lokal variabel for aksjens dagsserie, så grafen fikk dagskurser der den
  ventet timeskurser. Parameteren heter nå `kilde`.
- **Telleverket krevde eksakt treff på klokkeslettet.** Perpen har en bar
  hver time, men aluminium er en tynn kontrakt med hull, så netter som
  fantes forsvant, og Hydro-fanen sa «Nattbevegelsen mangler». Nå brukes
  siste kurs på eller før måltidspunktet, høyst tre timer før, aldri etter.
  Perptallene er uendret etter rettelsen, som de skal være.

Bordet er publisert som **versjon 14**. Alle fire reglene står på 0 av 30.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`notater/hydro_regel_registrert.md` (ny), `sonde_kjor_hydro_alu.py`,
`sonder/hydro_alu.json`, `sonder/sonde_kjor_hydro_alu.txt`,
`sonder/hydro_alu_graf.svg`.

---

### 01.12.2026 14:37, Claude Code (DRAM-økten)

**RÅVAREFUTURES OM NATTEN MOT OSLO NESTE DAG** (Frodes spørsmål). Ny sonde
`sonde_kjor_leadlag_raavare.py`. Dette var ikke en åpen leting, men en
**forhåndssagt prediksjon** fra tverrsnittet tidligere i dag: tykke papirer
priser nyheten inn i åpningen, tynne driver videre gjennom dagen. Equinor og
Aker BP er blant de mest likvide på Oslo Børs, så hypotesen sa at nettopp
Frodes to første eksempler ikke skulle virke.

**Testen er bedre enn den nordiske**, fordi råvaren er den samme for alle
åtte oljepapirene. Da varierer likviditeten og ikke hva selskapet driver
med. Vinduet er futuresprisen 17:00 mot 09:00 neste børsdag; Oslo stenger
16:25, så begge punktene ligger utenfor økten.

| Papir | Omsetning | b_gap | b_økt | t | Andel i økten |
|---|---|---|---|---|---|
| EQNR.OL | 74 mill. | +0,422 | +0,022 | 0,75 | **+0,049** |
| AKRBP.OL | 26 mill. | +0,356 | +0,034 | 1,16 | +0,086 |
| VAR.OL | 16 mill. | +0,400 | +0,039 | 1,27 | +0,089 |
| SUBC.OL | 7 mill. | +0,118 | +0,037 | 1,08 | +0,237 |
| DNO.OL | 2,7 mill. | +0,296 | +0,116 | **3,26** | +0,281 |
| AKSO.OL | 2,4 mill. | +0,202 | +0,045 | 1,35 | +0,181 |
| OKEA.OL | 0,65 mill. | +0,362 | +0,091 | **2,15** | +0,200 |
| BWE.OL | 0,30 mill. | +0,216 | +0,122 | **2,36** | +0,360 |

**K1 replikasjon:** helning −0,113 per tierpotens omsetning, t −4,09,
p under 0,001. **K2 prediksjonen:** Equinor 0,049 og Aker BP 0,086, begge
under 0,10. Gapet tar 95 prosent. Prediksjonen holdt presist.

**Aker Solutions er kontrollen som gjør funnet skarpere.** Den er like tynn
som DNO, men et serviceselskap uten direkte råvarepris i inntekten, og den
viser ingenting: netto −0,059 ved 2 prosents grense. Det er altså ikke
«tynne papirer driver», det er «tynne papirer MED direkte eksponering
driver».

**K3 og K4, handelbarhet:** ved 2 prosents nattbevegelse gir DNO +0,35,
OKEA +0,50 og BW Energy +0,48 prosent netto per handel over 113 signaler,
og alle tre er positive i BEGGE halvdeler. Ved 3 prosent ser tallene bedre
ut (+0,34 til +0,73), men første halvdel har bare åtte signaler og er
negativ, så 3 prosent er ikke bestått. **2 prosent er terskelen som holder.**
Merk likviditeten: BW Energy omsetter 297 000 euro i median, så en handel på
10 000 er 3,4 prosent av dagen. DNO på 2,7 millioner er den praktiske.

**NORSK HYDRO BRYTER REGELEN, og det er dagens mest interessante funn.**
Hydro er likvid (25 mill./dag), men har b_økt +0,409 med t 6,13 og andel
0,40 mot aluminium over natten. Det skulle ikke skje etter størrelseslogikk.

Jeg mistenkte lekkasje: at CME-aluminium er en dårlig stedfortreder for LME,
og at «nattbevegelsen» i CME egentlig speiler en LME-bevegelse som skjer
mens Oslo er åpen. **Den hypotesen er avkreftet.** Natt og dagtid i
aluminium korrelerer −0,010, altså ingen autokorrelasjon å lekke gjennom, og
Hydros økt korrelerer +0,272 med natten selv etter at dagtidsbevegelsen er
regnet bort (rått +0,250).

Forklaringen som passer er en forfining av hele funnet: **det er hvor godt
fulgt SAMMENHENGEN er som teller, ikke bare hvor likvid papiret er.** Brent
mot Equinor er den mest overvåkede koblingen på Oslo Børs, og den prises inn
i åpningen av folk som gjør nettopp det. Aluminium mot Hydro er det ikke.
Det gjør Hydro til det eneste papiret vi har funnet som er tynt nok til å
drive og tykt nok til å handles.

**To råvarer måtte utelates, og det er svar i seg selv:** TTF, europeisk
gass, har fem nattetimer i hele materialet. Den handles ikke mens Oslo er
stengt og kan ikke være ledende. Henry Hub mot Yara gir ingenting (b 0,007,
t 0,39), som ventet av amerikansk gass som stedfortreder for europeisk.
Aluminium er dessuten CME og ikke LME, som er den egentlige referansen.

Ingenting registreres. De tre reglene står urørt.

Filer: `sonde_kjor_leadlag_raavare.py` (ny), `sonder/leadlag_raavare.json`
(ny), `sonder/sonde_kjor_leadlag_raavare.txt` (ny).

---

### 01.12.2026 14:27, Claude Code (DRAM-økten)

**LEAD-LAG PÅ HELE DET NORDISKE UNIVERSET: bekreftet, og det er det
sterkeste vi har** (Frodes bestilling etter pod shop-spørsmålet). Ny sonde
`sonde_kjor_leadlag_norden.py`.

**Tre valg skiller denne fra alt annet vi har gjort, og de er grunnen til at
resultatet er verdt noe:**

1. **Signalet er ikke perpen.** Hyperliquid rekker 145 dager, så alt annet på
   bordet ligger i ett regime. Den egentlige ledende informasjonen er
   gårsdagens amerikanske økt, som stenger 22:00 norsk tid, lenge før Norden
   åpner. Den har fem år med historikk.
2. **Testen er et tverrsnitt**, ikke en jakt på det beste navnet. Påstanden
   er strukturell: fordeler responsen seg ulikt mellom gapet og økten
   avhengig av hvor tynt papiret er? Da spiller det liten rolle hvilke navn
   som kom med, så lenge universet spenner over størrelsene. Det gjør det:
   fra 234 millioner til 46 000 euro i dagsomsetning.
3. **Den kan deles i to perioder.** Fem år delt på midten, og funnet må holde
   i begge. Det er innvendingen jeg har hatt mot alt annet på bordet, og her
   kan den faktisk besvares.

**Resultatet, 54 papirer med målbar respons, SPY som ledende:**

| Kriterium | | |
|---|---|---|
| K1 tverrsnittet | helning **−0,216** per tierpotens omsetning | t −3,70, p 0,0002 |
| K2 tynneste tredjedel | b_økt **+0,076**, andel i økten 0,13 | |
| K2 tykkeste tredjedel | b_økt **−0,058**, andel i økten −0,21 | |
| K3 første halvdel | −0,148 | p 0,0035 |
| K3 andre halvdel | −0,286 | p 0,0000 |
| K4 uten fem ekstreme | −0,159 | p 0,0000 |

Med SMH (halvledere) som ledende: −0,212, p 0,0002, og K3 holder i begge
halvdeler der også.

**Hva tallene betyr.** For hver tierpotens mindre omsetning flytter omtrent
0,22 av responsen seg fra åpningsgapet til dagens økt. De tykke papirene har
NEGATIV andel, altså at økten reverserer deler av gapet: de overreagerer i
åpningen og kommer tilbake. De tynne underreagerer i åpningen og driver
videre gjennom dagen. Det er lærebokmønsteret for langsom
informasjonsspredning, og det holder på tvers av 54 nordiske selskaper over
fem år.

Ytterpunktene: ENSU.OL +0,43, BEIA-B.ST +0,32, NCAB.ST +0,31, INSTAL.ST
+0,31 i den ene enden; FRO.OL −1,22, NESTE.HE −1,18, AKRBP.OL −0,93 i den
andre.

**AQ-mønsteret er altså ikke en minnegreie.** Det er en størrelseseffekt.
Men merk nyansen: AQ sin egen b_økt mot SPY har t-verdi 1,05, altså ikke
signifikant alene. AQ skilte seg ut mot MINNESIGNALET, ikke mot markedet
generelt, og ligger midt på treet i dette tverrsnittet (andel 0,15).

**Og det som gjør funnet mindre nyttig enn det ser ut:** størrelsen. b_økt
på 0,076 betyr at en amerikansk bevegelse på 1 prosent gir 7,6 basispunkter
drift gjennom dagen i et tynt papir. Det er langt under spread og kurtasje i
nettopp de papirene. Effekten blir først handlbar på STORE bevegelser, og
det er antakelig hele grunnen til at minnesignalet med 3 prosents grense
virket: perpen beveger seg flere prosent når minneaksjer gjør det.

Statistisk er dette altså solid og regimeuavhengig. Handelsmessig er det en
forklaring på hvorfor det andre virket, ikke en ny strategi. En eventuell
strategi måtte kombinere et STORT ledende utslag med papirer som er tynne nok
til å drive og tykke nok til å handles, og det er akkurat der AQ ligger.

Ingenting registreres fra dette. De tre reglene står urørt.

**To feil rettet under kjøringen:** `ols()` hadde et minstekrav på 100
punkter, ment for tidsserier, og tverrsnittet med noen titalls papirer falt
derfor stille igjennom uten å skrive noe. Og delperiodene for K3 ble valgt
med en maske bygget av aksjens børskalender, som har tre dager flere enn
SPYs. Delperioden velges nå med dato, og hver serie filtrerer på sin egen
indeks.

Filer: `sonde_kjor_leadlag_norden.py` (ny), `sonder/leadlag_norden.json`
(ny), `sonder/sonde_kjor_leadlag_norden.txt` (ny).

---

### 01.12.2026 14:01, Claude Code (DRAM-økten)

**AQ.ST REGISTRERT, OG BORDET BYGGET OM TIL TRE FANER** (Frodes
beslutninger). Dette er den største endringen bordet har hatt.

**1. AQ.ST er registrert** som tredje regel, `notater/aq_regel_registrert.md`.
Frode ville bare ha AQ videre av elektronikkurven. Innvendingen måtte
besvares før registrering, ikke etterpå: AQ ble valgt fordi den hadde det
høyeste tallet av 23 navn målt på de samme dagene.

Nullfordelingen for **hele** letingen, beste av 23 navn: snitt 0,183,
95. persentil 0,266, 99. persentil 0,311. **AQ observert: 0,367.** Den slår
begge. Letingen forklarer altså ikke korrelasjonen, og det er det eneste
funnet i hele undersøkelsen som kan si det. NOD ligger til sammenligning
under 95-terskelen.

Kontroll mot dataartefakt, fordi 81,5 prosent treff er høyt nok til at
første mistanke måtte være dataene: på 18 av 145 dager er Yahoos åpningskurs
nøyaktig lik gårsdagens lukk, og da inneholder «økten» også nattgapet. Uten
de 18 dagene: 49 handler, korrelasjon +0,354, treff 79,6 %, p 0,0000.
Artefakten er utelukket.

Et mønster verdt å merke seg: AQ gapper nesten ikke på nattnyheten (median
0,42 %, korrelasjon +0,178 mot gapet) men +0,364 mot økten. DRAM.DE er
motsatt: gap 2,32 % i median, +0,753 mot gapet. Hypotesen, ikke et funn:
ETFen prises av market makers som leser natten straks, mens et tynt fulgt
svensk industriselskap repriser seg sakte gjennom dagen.

**2. Bordet har tre faner**, en per regel, med de samme elementene i hver:
ordre, kurs, femdagersgraf, de tre boksene og simulering. Gevinst og tap
regnes med **samme forutsetninger** overalt, som Frode ba om: 10 000 euro
per handel, bare lange, kjøp i åpningen og salg i lukk, bare ferdige økter.
Det eneste som varierer er kurtasjen, fordi den faktisk er ulik: Nordnet
Gold gir 15 euro for DRAM.DE (0,075 % hver vei utenfor Norden) og 7,3 euro
for NOD og AQ, der minstekurtasjen på 39 kroner slår inn.

**3. Renters rente øverst i hver fane**, også Frodes bestilling: 10 000 euro
med alt reinvestert i neste handel. Kurtasjen regnes av kapitalen etter hvert
som den vokser, så prosentsatsen synker når beløpet passerer minstekurtasjen.

| Papir | Bare lange | Alle signaler |
|---|---|---|
| DRAM.DE | 13 007 € (+30,1 %), 17 handler | 22 285 € (+122,9 %), 44 handler |
| NOD.OL | 10 254 € (+2,5 %), 23 handler | 14 370 € (+43,7 %), 54 handler |
| AQ.ST | 12 545 € (+25,4 %), 23 handler | 18 964 € (+89,6 %), 54 handler |

Verste fall underveis er 3,4 til 8,6 prosent. Tallene er in-sample, og
renters rente forstørrer én god dag kraftig, så de står med den teksten ved
siden av seg.

**4. To feil funnet og rettet underveis:**
- Dokumentet ble **952 kB**, fordi NOD og AQ har kurshistorikk tilbake til
  nittitallet og hele serien ble lagret som hukommelse. Kappet til 400 dager
  per papir, som er langt mer enn perpens 145. Nå 90 kB.
- `kost_pst` betydde to ulike ting: regelens målegrunnlag og Frodes faktiske
  kurtasje. Fanen viste «0,250 % / 15 euro», som motsier seg selv. Skilt i
  `maalt_med_kost_pst` og `kost_pst`.

**5. Alle tre rutinene er oppdatert** til den nye dokumentformen. De lette
før etter `etf` og `simulering` på toppnivå, og de feltene finnes ikke
lenger. De sjekker nå at `instrumenter` har tre blokker med `kurs.siste`
over null, og at `dager[papir]` ikke har færre rader enn før.

Bordet er publisert som **versjon 13**.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`notater/aq_regel_registrert.md` (ny), `sonde_kjor_aq_registrering.py` (ny),
`sonder/aq_registrering.json` (ny), `sonder/sonde_kjor_aq_registrering.txt` (ny).

---

### 01.12.2026 13:27, Claude Code (DRAM-økten)

**NORDISKE HALVLEDERE OG ELEKTRONIKK: første kandidat som består alt**
(Frodes spørsmål). Ny sonde `sonde_kjor_dram_norden.py`.

**Designet er valgt stikk i strid med hva som føles naturlig, og det er
poenget.** Vi hadde alt målt femten navn på de samme 145 dagene. Å teste
åtte nye enkeltaksjer ville ikke gitt åtte nye sjanser, det ville gjort
funnene vi alt har svakere, fordi terskelen følger antallet. Derfor tre
KURVER, altså tre hypoteser om en mekanisme:

| Kurv | Rå | Etter kurv C | Handler | Treff | Netto |
|---|---|---|---|---|---|
| A halvledere (NOD, MYCR, SIVE, NAPA) | +0,272 | +0,261 | 54 | 64,8 % | +1,10 % |
| **B elektronikkproduksjon (NOTE, HANZA, AQ)** | **+0,314** | **+0,293** | 54 | **74,1 %** | +0,67 % |
| C store teknologiselskaper (kontroll) | +0,192 | | 54 | 68,5 % | +0,34 % |
| DRAM.DE til sammenligning | +0,283 | | 44 | 70,5 % | +1,80 % |

**Kurv B består alle fem kriteriene**, også K5, som var satt strengt med
vilje: etter alt vi har lett gjennom måtte en ny kandidat ha HØYERE
korrelasjon enn instrumentet vi alt bruker. 0,314 mot 0,283. Det er første
gang noe har klart det.

Mekanismen er ikke urimelig: NOTE, HANZA og AQ bygger elektronikk, og de
kjøper minnebrikkene. Etterspørselen etter det de lager er den samme
etterspørselen som driver minneprisen.

**Tre grunner til at jeg likevel ikke ville handlet på det i morgen:**

1. **Kontrollkurven traff 68,5 prosent.** Den skulle ikke vise noe. At tre
   store nordiske teknologiselskaper også følger natten, betyr at en god del
   av dette er bred teknologi og ikke minne. K2 sier at B overlever når C
   regnes bort, men C er bare tre navn og en grov faktor.
2. **Samme 145 dager, samme ene regime.** En historisk minneboom og et
   krakk. Alt som trendet sammen med minne i de månedene ser bra ut nå.
   Dette er den samme innvendingen som rammer alt annet på bordet.
3. **Nettoen er lavere enn DRAM.DE**, +0,67 mot +1,80, og en kurv betyr tre
   handler per signal. Med Nordnet Gold i Norden slår minstekurtasjen på 39
   kroner inn tre ganger hver vei, altså 234 kroner på 107 000, som er
   0,22 prosent. Sonden regnet med 0,25, så det stemmer omtrent, men
   fordelen er mindre og arbeidet tre ganger større.

Enkeltpapirene, bare som beskrivelse: AQ.ST +0,367 (høyest av alt vi har
målt), NOKIA.HE +0,301, MYCR.ST +0,259, NOTE.ST +0,252, NAPA.OL +0,234,
SIVE.ST +0,185, HANZA.ST +0,179, ERIC-B.ST 0,000, HEXA-B.ST −0,048.

**Ikke registrert.** Det ville vært den tredje uprøvde regelen på 0 av 30,
og det er Frodes avgjørelse, ikke min. Registreres den, må den ha egen
startdato og egne 30 handler, som de to andre.

Filer: `sonde_kjor_dram_norden.py` (ny), `sonder/dram_norden.json` (ny),
`sonder/sonde_kjor_dram_norden.txt` (ny).

---

### 01.12.2026 13:06, Claude Code (DRAM-økten)

**NOD.OL REGISTRERT SOM EGEN REGEL** (Frodes beslutning: han vil følge det
eneste norske papiret i nærheten av dette markedet). Registreringen ligger i
`notater/nod_regel_registrert.md` og skal ikke endres etterpå.

Startdato 01.12.2026, krav 30 nye handler med minst 60 prosent treff, netto
over null og p under 0,10. Kostnad 0,073 prosent, som er under en tiendedel
av DRAM.DE sin, fordi Nordnet Gold i Norden tar 39 kroner hver vei og
papiret er i kroner.

| | NOD.OL | DRAM.DE |
|---|---|---|
| In-sample handler | 54 | 44 |
| Treffrate | 59,3 % | 70,5 % |
| Netto snitt | +0,70 % | +1,80 % |
| p | 0,110 | 0,005 |

**Notatet sier rett ut at grunnlaget er svakt**, og det er med vilje:
korrelasjonen på 0,261 er omtrent det leting i tolv navn gir av seg selv,
p er over 0,10 alene, og treffraten er under kravet. Registreringen er ikke
et uttrykk for at vi tror på regelen. Den er måten å finne det ut på, og den
koster ingenting så lenge ingen handler gjøres.

**EN HARD BEGRENSNING FUNNET UNDERVEIS, og den er verdt å huske for alle
framtidige sonder:** Hyperliquids candles rekker ULIKT langt tilbake etter
oppløsning. Timescandler rundt 145 dager, 5-minutters bare **elleve**.
Jeg ville måle et nattvindu som slutter 08:55, fordi Oslos åpningsauksjon
prises 09:00:00 og en regel som krever at man kjenner kursen 09:00 og
handler i auksjonen 09:00 ikke er utførbar. Det lot seg ikke gjøre: fem
signaldager finnes, og fem dager er ingen måling. Vinduet til 08:55 er
umålbart på historikk, i dag og for alltid bakover.

Følgen er en **brist i regelen** som må føres per handel: enten handles det
på avlesningen 08:55 med de siste fem minuttene ukjent, eller rett etter
åpning med glidning. Det er to ulike regler, og blandes de, måler de 30
handlene et gjennomsnitt av to ting. På DRAM.DE finnes ikke problemet, fordi
Xetra priser rundt 09:04 og gir fire minutters slingringsmonn.

**BORDET HAR FÅTT EN TELLER, og det er den viktigste endringen i dag.**
Fram til nå har «0 av 30» stått som en tekst i HTML-en, altså en påstand
ingen kontrollerte. Nå teller `teller()` i samleren faktisk opp handlene
hver regel har utløst etter sin egen startdato, med treffrate og netto, og
bordet viser begge med framdriftsstolpe. Kortet heter «De 30 nye handlene»
og står rett under grafen, med teksten «dette er dommen». Alt annet på
bordet er in-sample; dette er det eneste som teller.

Begge står på 0 av 30.

Bordet er publisert som **versjon 10**.

Filer: `sonde_kjor_nod_registrering.py` (ny), `sonder/nod_registrering.json`
(ny), `sonder/sonde_kjor_nod_registrering.txt` (ny),
`notater/nod_regel_registrert.md` (ny), `dram_dashbord.py`,
`dashbord/dram.html`, `dashbord/dram_data.json`.

---

### 01.12.2026 12:57, Claude Code (DRAM-økten)

**NOD, ELLIPTIC LABS OG ENSURGE** (Frodes oppfølging). Ny sonde
`sonde_kjor_dram_oslo_smaa.py`, kriteriene skrevet før kjøring, denne gangen
med et eget **likviditetskriterium**, fordi to av de tre er små.

| Papir | Rå | Etter OSEBX | Treff | Netto | Verste dag | Omsetning/dag | Handelen er |
|---|---|---|---|---|---|---|---|
| NOD.OL | +0,261 | +0,272 | 59,3 % | +0,52 % | −3,95 % | 129 mill. | 0,1 % |
| ELABS.OL | −0,027 | −0,025 | 44,4 % | +0,15 % | −12,75 % | 580 000 | 18,4 % |
| ENSU.OL | −0,081 | −0,077 | 44,4 % | −0,51 % | −10,94 % | 406 000 | 26,3 % |

**Elliptic Labs og Ensurge har ingen sammenheng med signalet.** Begge er
svakt negative, altså på feil side av null. Og selv om de hadde hatt en:
en handel på 10 000 euro er 106 771 kroner, som er 18 prosent av ELABS sin
daglige omsetning og 26 prosent av ENSU sin. Man ville flyttet kursen selv,
og da måler sonden noe annet enn det man kan gjøre. ENSU koster 0,38 kroner,
så minste kurssteg alene er 0,26 prosent.

**NOD er uendret og er ikke en ny test.** Det er de samme 54 handlene på de
samme dagene som i morgenens sonde. Den faller fortsatt på K3: treffrate
59,3 mot kravet 60, og netto +0,52 % mot DRAM.DE sine +1,80.

**En viktig presisering om K5.** I denne sonden er universet tre papirer, og
da er nullfordelingens terskel 0,191, som NOD slår. I morgenens sonde var
universet tolv, og terskelen 0,266, som NOD ikke slår. **Det er den siste
som gjelder.** Å teste det samme papiret på nytt i et mindre univers vasker
ikke bort at vi lette i tolv navn på de samme dataene. Terskelen følger
søket, ikke sonden.

**Egenkritikk, funnet under kjøring:** første utgave regnet
medianomsetningen over HELE historikken, som for NOD går tilbake til
nittitallet med helt andre kurser og volumer. Det ga 6,5 millioner i stedet
for 129. Likviditeten måles nå i det samme vinduet som signalet. Kriteriet
er uendret; det var implementeringen som var feil, og den feilen ville gjort
K4 meningsløs for alle tre.

Filer: `sonde_kjor_dram_oslo_smaa.py` (ny), `sonder/dram_oslo_smaa.json`
(ny), `sonder/sonde_kjor_dram_oslo_smaa.txt` (ny).

---

### 01.12.2026 12:50, Claude Code (DRAM-økten)

**NORSKE AKSJER: målt og forkastet, men funnet er interessant** (Frodes
spørsmål). Ny sonde `sonde_kjor_dram_oslo.py`, kriteriene skrevet før
kjøring. Oslo Børs åpner 09:00, samme klokkeslett som Xetra, så det
registrerte vinduet kunne brukes uendret.

**Sonden er bygget rundt én felle:** nattbevegelsen er i praksis en
temperaturmåler på amerikansk teknologi, og hvis en norsk aksje korrelerer,
er standardforklaringen «Oslo følger USA», ikke «denne aksjen følger
minnebrikker». Derfor måles også korrelasjonen mot det som er IGJEN av
økten når OSEBX er regnet bort.

| Papir | Rå | Etter OSEBX | Handler | Treff | Netto |
|---|---|---|---|---|---|
| NOD.OL | +0,261 | **+0,272** | 54 | 59,3 % | +0,52 % |
| SCATC.OL | +0,172 | +0,185 | 54 | 55,6 % | +0,21 % |
| DNB.OL | +0,140 | +0,155 | 54 | 55,6 % | −0,08 % |
| ... ni til, alle under 0,07 eller negative | | | | | |
| OSEBX.OL | −0,025 | | 54 | 53,7 % | −0,22 % |
| DRAM.DE | +0,283 | | 44 | 70,5 % | +1,80 % |

**To ting er verdt å merke seg, og de peker hver sin vei.**

Det positive: Nordic Semiconductor er den eneste med noe, og effekten blir
**sterkere** når markedet regnes bort (0,261 til 0,272). Det er altså ikke
markedsbeta, det er selskapet. OSEBX selv har −0,025, så det finnes ingen
generell «Oslo åpner i takt med USA» her. Det er logisk når man tenker på
vinduet: amerikansk børs er stengt fra 22:00, så natten måler bare det som
kommer ETTER stengning, og det er stort sett minnenyheter.

Det avgjørende: **med tolv papirer testet samtidig gir en tilfeldig
forskjøvet nattserie en beste korrelasjon på 0,266 i 95. persentil.** NOD
ligger på 0,261, altså under. Treffraten er 59,3 mot kravet på 60, og netto
+0,52 % mot DRAM.DE sine +1,80 %. Nordic Semiconductor er med andre ord
akkurat det man skal forvente å finne ved et uhell når man leter i tolv
navn. K4 var skrevet nettopp for dette, og den gjorde jobben sin.

**OTC er ikke testet, og det er en begrunnet utelatelse.** NOTC er ingen
regulert børs med ordrebok, men en rapporteringsplass med avtalte handler,
uten åpningsauksjon og ofte uten en eneste handel på en gitt dag. En regel
som krever kjøp på åpningskursen og salg på lukk har ingen inngang der.
Peker Frode på et konkret papir med en prisserie, kan det måles, men da må
regelen formuleres på nytt.

**Hvis dette skal forfølges**, er den ærlige veien å forhåndsregistrere
NOD.OL alene, uten de elleve andre. Da forsvinner straffen for å ha testet
tolv, og spørsmålet blir rent: holder 0,27 på nye data? Prisen er en regel
til som står på 0 av 30, ved siden av den vi alt har. Frodes valg.

Filer: `sonde_kjor_dram_oslo.py` (ny), `sonder/dram_oslo.json` (ny),
`sonder/sonde_kjor_dram_oslo.txt` (ny).

---

### 01.12.2026 12:35, Claude Code (DRAM-økten)

**FRODES FAKTISKE KOSTNAD INN I SIMULERINGEN, og den er fire ganger lavere
enn anslaget.** Han oppga megler og status: Nordnet, Investeringskonto Zero,
Gold (Private Banking), og har søkt om valutakonto.

| Post | Sats | På 10 000 euro |
|---|---|---|
| Kurtasje utenfor Norden, Gold | 0,075 %, min 69 NOK | 7,50 euro hver vei |
| Veksling MED valutakonto | holder euro, veksler én gang | 0 per handel |
| Veksling UTEN valutakonto | 0,25 % hver vei | 50 euro per handel |

Simuleringen bruker nå **15 euro per handel** i stedet for 60, og summen går
fra 2 004 til **2 769 euro** over 17 handler. Den beste dagen står nå for 50
prosent av resultatet i stedet for 68, fordi kostnadsdraget er mindre.

**Valutakontoen er ikke en detalj, den er avgjørende, og den virker bare
fordi han har Gold.** Nordnet skriver at valutakonto på IKZ «er kun
tilgjengelig for Private Banking og Active Trader kunder». Uten den veksles
hver handel automatisk til 0,25 prosent hver vei, altså 50 euro, som alene
er mer enn tre ganger kurtasjen.

**Bordet viser nå to summer.** Kurtasjen er ikke hele kostnaden: spreaden i
papiret kommer i tillegg og er ikke målt. Legges det på 0,25 prosent av
beløpet, altså 40 euro per handel i alt, faller summen til 2 343 euro. Det
står på siden, fordi det er den usikkerheten som betyr mest for om dette er
verdt å gjøre.

**FORSINKET INNGANG MÅLT** (`sonde_kjor_dram_inngang.py`), fordi Nordnet
ikke dokumenterer om de sender ordrer inn i Xetras åpningsauksjon. De oppgir
bare at Xetra er åpen 09:00 til 17:30, og har en egen FAQ om åpningsauksjon
for Oslo Børs, men ingen for Xetra.

| Hvor sen | Lange, igjen av fordelen | Korte |
|---|---|---|
| 5 minutter | 84 % | 90 % |
| 15 minutter | 77 til 81 % | 89 til 99 % |
| 30 minutter | 81 til 86 % | 74 til 82 % |
| 1 time | 77 % | 59 % |

K3 falt, fordi de korte faller raskere enn de lange etter en time. Men
hovedbildet er klart, og det står i skarp kontrast til limitordren:
**er du sen, så kjøp likevel.** Fem minutter koster rundt en sjettedel av
fordelen; en limit på åpningskursen kostet 97 prosent av den. De fine
tallene bygger på ni dager og er indikasjoner.

De to målingene henger sammen og gir ett praktisk råd: svaret på «jeg
treffer kanskje ikke åpningskursen» er ikke å legge limit på den, men å
kjøpe til markedskurs noen minutter senere.

**Tidene på Xetra, hentet fra børsen selv:** innringingsfasen for ETFer
starter 08:55, og prisen settes i overgangen til kontinuerlig handel, for
ETFer rundt 09:04, med randomisert slutt. Nattvinduet vårt lukkes 09:00,
altså før auksjonsprisen settes. Det er riktig vei.

Bordet er publisert som **versjon 9**.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`sonde_kjor_dram_inngang.py` (ny), `sonder/dram_inngang.json` (ny),
`sonder/sonde_kjor_dram_inngang.txt` (ny).

---

### 01.12.2026 12:17, Claude Code (DRAM-økten)

**LIMITORDRE PÅ ÅPNINGSKURSEN: målt og forkastet, og funnet er sterkt**
(Frodes spørsmål, som treffer bordets egen største usikkerhet: man får ikke
nødvendigvis åpningskursen). Ny sonde `sonde_kjor_dram_limit.py`.

**Det som gjør regnestykket rent:** blir limiten fylt, er inngangskursen
nøyaktig den samme som i dagens regel, og utgangen er den samme lukk.
Avkastningen på en fylt dag er altså identisk. Forskjellen er utelukkende
hvilke dager man er med på.

| Hvor raskt ordren legges | Fylt | Markedsordre per signaldag | Limit per signaldag |
|---|---|---|---|
| Innen fem minutter (5-min barer, 60 dager) | 8 av 9 | +2,41 % | +1,87 % |
| Innen et kvarter (15-min, 60 dager) | 7 av 9 | +2,41 % | +0,31 % |
| Innen en time (timesbarer, hele utvalget) | 13 av 17 | +1,49 % | **+0,05 %** |

**Hver eneste dag vi mister, var lønnsom.** Lange: 14.07 (+2,65 %), 12.08
(+3,40 %), 11.11 (+5,16 %) og 23.11 (+14,28 %), altså 4 av 4, snitt +6,12 %.
Korte: 6 av 6, snitt +5,12 %. Det er ikke tilfeldig, det er utvalgsskjevhet
i sin reneste form: **dagene som aldri handler tilbake til åpningskursen er
nettopp dagene signalet traff.** En limitordre velger systematisk bort dem.

Konklusjonen snur problemstillingen: **glidningen i åpningen er ikke en
kostnad å unngå, den er inngangsbilletten.** Får man ikke åpningen, har man
ikke denne fordelen. Det riktige svaret på bekymringen er å måle glidningen
man faktisk får ved å delta i åpningsauksjonen, ikke å unngå den.

Tidspunktet for fyll, når det kommer, er tidlig: median 60 minutter på
timesbarer, 15 på kvartersbarer, 5 på fem-minutters. De sene fyllene (opptil
435 minutter) er dager der kursen kom tilbake først på ettermiddagen, og da
kjøper man inn i en dag som alt har snudd. Spredningsplottet ligger i
`sonder/dram_limit_scatter.svg`.

**Egenkritikk, ført fordi kriterier ikke flyttes:** første måling ga 100
prosent fyll, alle i første bar, median null minutter. Det er en tautologi:
åpningskursen ligger per definisjon inne i første bars spenn. K1 til K4 står
med sin dom, men de ble stilt mot et mål som ikke kunne svare. Måling 2, med
nye kriterier K5 til K8 skrevet før kjøring, hopper over åpningsbaren og
måler på tre horisonter. Begge står i sondefilen.

**ROBUSTHET, de to skavankene fra i går er rettet:**
1. `husk()` i samleren tar forrige utgave av dokumentet som hukommelse. En
   dag som én gang er sett som ferdig, faller aldri ut igjen. Ferske tall
   vinner for dager som finnes begge steder, så revisjoner slipper gjennom.
   Serien ligger i feltet `dager`. Alle tre rutinene er oppdatert: de leser
   databasedokumentet til `/tmp/forrige/data/dram.json` og gir samleren
   stien.
2. `_hent()` prøver tre ganger med voksende pause ved 429, 5xx og
   nettverksfeil. En 404 faller fortsatt straks, for den er en feil i koden.

Bordet er publisert som **versjon 8**. Dagserien er bevisst holdt UTENFOR
den innbakte SEED-en: siden bruker den ikke, den hører hjemme i databasen.

En detalj verdt å merke: mandagens økt ga +1,66 prosent da kveldsrutinen
leste den 17:46, og +2,86 prosent etter at Yahoo hadde satt den offisielle
sluttkursen. Kveldsrutinens tall er altså foreløpige, og morgenrutinen
retter dem. Det står nå i kveldsrutinens egen tekst.

Filer: `dram_dashbord.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`sonde_kjor_dram_limit.py` (ny), `sonder/dram_limit.json` (ny),
`sonder/dram_limit_scatter.svg` (ny), `sonder/sonde_kjor_dram_limit.txt` (ny).

---

### 01.12.2026 12:01, Claude Code (DRAM-økten)

**RUTINENE VIRKER. Alle tre har nå kjørt.** Dette var testen, siden ingen av
dem kunne prøvefyres.
- Kveldsrutinen 30.11 kl. 17:46, ferdig på 25 sekunder. Skrev `data/dram`
  versjon 6 til 7. Rapporten: natten +4,23 %, økten +1,66 %, fortegnet
  stemte, 17 handler i simuleringen. Dagen var lukket, `etf.paagaar` tom.
- Morgenrutinen 01.12 kl. 08:46, 39 sekunder.
- Vakthunden 01.12 kl. 08:56, 8 sekunder: «Tallene er på plass: lagt 08:46 i
  dag. Nattbevegelsen er 0,63 prosent (opp), langt under grensen på 3.»
  Altså ingen handel i dag.

**Auto-modus var ikke noe problem likevel.** Kjøringene setter den selv; en
`set_permission_mode`-hendelse ligger i loggen til hver kjøring. Det som ble
avvist, var at JEG satte den på rutinen. Ingenting mer trengs.

**To skavanker som kom fram i kjøringene:**
1. **Yahoo svarte 429** på kveldsrutinens første forsøk. Samleren har ingen
   gjentakelse, så den falt igjennom og måtte kjøres en gang til. Med tre
   rutiner mot samme kilde vil dette skje igjen.
2. **Yahoo reviderer dagsbarene.** Mandagens bar var ferdig kl. 17:46, borte
   kl. 08:46 og tilbake kl. 15:00. Bordet gikk derfor fra 17 handler til 16
   og tilbake. Begge er ført i «Status nå» og ingen av dem er rettet.

**DRUP.DE ER MÅLT OG FORKASTET** (Frodes spørsmål). Ny sonde
`sonde_kjor_dram_instrument.py`, kriteriene skrevet før kjøring, målt på de
samme 116 dagene.

| | DRAM.DE | DRUP.DE |
|---|---|---|
| Omsetning, median | 891 000 € | **964 000 €** |
| Dagsspenn, median | 4,25 % | **3,48 %** |
| Korrelasjon natt mot økt | **+0,283** | +0,260 |
| Treffrate | **70,5 %** | 63,6 % |
| Netto snitt | **+1,80 %** | +1,38 % |
| Netto median | **+1,84 %** | +0,61 % |
| Uten beste handel | **+1,52 %** | +1,14 % |

**Frodes premiss stemmer, men konklusjonen blir likevel nei.** DRUP er det
bedre papiret å handle i: mer omsetning og 18 prosent smalere dagsspenn. Det
er trolig verdt 0,1 til 0,2 prosentpoeng i spread per handel. Men signalet er
0,42 prosentpoeng svakere der, altså to til fire ganger gevinsten.

Forklaringen henger sammen med det vi alt vet: perpens orakel er Roundhill
Memory ETF, en konsentrert amerikansk minnekurv. Defiance ligger nærmere den
kurven; Amundi Global Memory Chips er bredere. De to ETFene korrelerer 0,842
med hverandre, så de er like, men ikke like nok.

**Om avgiften (TER), siden den var en del av premisset:** den er nesten
irrelevant for en dagshandel. En forskjell på 0,2 prosentpoeng i året er
0,0008 prosent for en holdetid på åtte og en halv time. Spread og kurtasje er
tusen ganger viktigere, og det er derfor sonden måler dagsspenn og omsetning
og ikke TER.

**En ting å merke seg om timing:** 0 av 30 nye handler er gjort. Skal
instrumentet noen gang byttes, koster det minst nå. Venter vi til handel 15,
må telleverket starte på null igjen. Det er et argument for å avgjøre slike
spørsmål tidlig, ikke for å bytte.

Antall handler i denne sonden er 44 og ikke 43, fordi mandag 30.11 nå er en
ferdig dag. Den registrerte regelen står fortsatt med 43 fra 30.11.

Filer: `sonde_kjor_dram_instrument.py` (ny), `sonder/dram_instrument.json`
(ny), `sonder/sonde_kjor_dram_instrument.txt` (ny).
