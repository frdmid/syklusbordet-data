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
Sist oppdatert 02.12.2026 13:20.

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
- **Dashbord:** versjon 90, https://claude.ai/artifact/5fSPzKWdZhhV1vWB6DNZbF
- **Nattsignaler:** eget dashbord for korte handler, **versjon 17** fra
  02.12.2026, https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd . Kilden er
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
  **Lenken fra Syklusbordet heter fortsatt «DRAM-bordet»** i
  `dashbord/index.html`, som er Syklusbord-øktens fil. Den må endres der.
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
  og 13:15. Neste planlagte kjøring 02.12.2026. Historikken: GitHub har
  kommet 6,6 til 8,8 timer for sent, og 25.11 fyrte ingen av de fire
  nattetidene i det hele tatt, fjerde uke på rad der tallene måtte startes
  for hånd. Vakta stopper de overflødige kjøringene etter 10 til 14 sekunder,
  så tolv forsøk koster rundt to minutter maskintid i uka. `GH_DISPATCH_TOKEN`
  er IKKE satt på vakthunden, så den varsler, men starter ikke.
- **Tester:** `python test_shadow_oos.py`, 23 av 23 består. Før publisering:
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
  skrevet (`notater/champion_evaluering.md`, 12.11.2026). Se `notater/2026-11-11_prompt_forbedringer.md`.
- **Eldre innslag:** `notater/logg/<år>-<mnd>.md`, en fil per måned.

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

---

### 30.11.2026 15:02, Claude Code (DRAM-økten)

**UTGANGSREGLER: målt og forkastet, men funnet er nyttig** (Frodes spørsmål
om salg på prosentstigning, på klokkeslett eller på mønster). Ny sonde
`sonde_kjor_dram_utgang.py`, kriteriene skrevet før kjøring. Inngangen ligger
fast (signal i natt, kjøp i åpningen); bare utgangen varieres, på de samme 43
handlene, med timesbarer for DRAM.DE over hele utvalget på 115 dager.

**Hovedfunnet er at bevegelsen varer hele dagen.** Går man ut tidlig, taper
man penger, og kurven er monoton:

| Utgang | Snitt netto | Mot lukk |
|---|---|---|
| 10:00 | +0,76 % | −0,92 pp |
| 12:00 | +0,63 % | −1,05 pp |
| 14:00 | +1,00 % | −0,69 pp |
| 15:00 | +1,36 % | −0,33 pp |
| 16:00 | +1,62 % | −0,07 pp |
| lukk 17:30 | **+1,69 %** | |

Nær halve resultatet kommer etter klokka 14. Det passer med premisset for
regelen: informasjonen fra natten er ikke priset inn i åpningen, og den
prises inn gjennom dagen, ikke i den første timen.

**Gevinstmål er den dyreste gode følelsen.** Et mål på +0,5 % gir **98
prosent treff**, altså nesten bare vinnere, og et snitt på +0,22 % mot
+1,69 % på lukk. Man kapper vinnerne og beholder taperne. +1 gir 95 % treff
og +0,67 %. Verdt å huske neste gang et gevinstmål frister.

**Stopp, glidende stopp og mønstre er alle dårligere.** Glidende stopp på
1 % er verst av alt (+0,11 %). Stopp på −1 % gir en median på −1,25 %, altså
stoppes man ut på de fleste dagene.

**Den ene kandidaten, og hvorfor den faller.** «Nullstopp etter +2», altså
flytt stoppen til inngangen når handelen er 2 % i pluss, var den eneste som
slo lukk på snitt: +2,06 % mot +1,69 %, +0,37 pp. Den besto K2, K3 og K4, og
K1 falt bare på at medianen ble lik og ikke høyere. Men den endrer 11 av 43
handler, og **fire dager i juli og august står for 14,40 av de 16,03
prosentpoengene** (17.07, 22.07, 31.07 og 06.08, alle dager der ETFen åpnet
sterkt og falt sammen). Uten de fire er regelen verdt +0,04 pp. Det er ingen
regel, det er fire dager i ett regime.

**Egenkritikk av kriteriene, ført fordi de ikke flyttes:** K3 tar vekk den
BESTE enkelthandelen, og fanget ikke dette, fordi effekten lå i fire handler
og ikke i én. K4 var også et svakt vern her: nullfamilien trekker tilfeldige
barer, og tilfeldige barer er stort sett tidlige utganger, som vi nå vet er
dårlige. K4 besto derfor nesten automatisk. Neste utgangssonde bør ha et
kriterium om klynger i tid, ikke bare om enkelthandler.

**RENTERS RENTE** (Frodes andre spørsmål): 10 000 euro, full reinvestering av
kapital og gevinst på hvert signal, 60 euro i kostnad per handel.

| | Handler | Slutt | Avkastning | Verste fall underveis |
|---|---|---|---|---|
| Bare lange | 16 | 11 889 € | +18,9 % | −4,8 % |
| Alle signaler, også korte | 43 | 18 192 € | +81,9 % | −9,1 % |

Uten den beste dagen alene (23.11, +14,3 %) faller de lange til 10 448 euro,
altså +4,5 % i stedet for +18,9. Hele forskjellen er én økt. De korte krever
marginkonto og at papiret kan lånes. Og alt er fra de samme dagene regelen
ble funnet i: dette er et regnestykke på historikken, ikke en prognose.

Regelen er uendret: kjøp 09:00, salg 17:30, 30 nye handler. Et bytte av
utgang ville uansett vært en NY regel med egen startdato.

Filer: `sonde_kjor_dram_utgang.py` (ny), `sonder/dram_utgang.json` (ny),
`sonder/sonde_kjor_dram_utgang.txt` (ny).

---

### 30.11.2026 14:49, Claude Code (DRAM-økten)

**Vakthund 08:55 og tydelig varsel på bordet når ingenting er hentet**
(Frodes bestilling). To ting, og de hører sammen: den ene oppdager at tallene
mangler, den andre sørger for at man ser det hvis begge rutinene svikter.

**Vakthunden `trig_01Sj6Zjghn5RYbr3usiX3hD4`, hverdager 08:55.** Den leser
databasen, og er `laget` fra i dag og klokka 08:00 eller senere, svarer den
med én linje. Er den ikke det, henter den selv og skriver, og sier at
morgenrutinen sviktet. Feiler også dens egen henting, skriver den ingenting
og sier at bordet står på gamle tall og ikke kan brukes i dag. Den **sender
e-post hver gang**, slik Syklusbordets vakthund gjør, og det er hele poenget:
Xetra åpner 09:00, så en melding som bare ligger i en økt ingen åpner, er
verdiløs. At den henter selv og ikke bare varsler, er et valg: fem minutter
før åpning er en advarsel uten tall lite verdt.

**Bordet, versjon 7.** Siden kan ikke oppdage stort, men den kan oppdage
dette, og det er den farligste tilstanden bordet kan ha: en gammel grønn
ordre lest som om den gjaldt i dag. Nå gjelder:
- Er `laget` ikke fra i dag, står et rødt felt øverst med **«Ingen tall er
  hentet i dag»**, hvor gamle tallene er, og hva man gjør. På helg og kveld
  sier det i stedet at det er ventet utenom børsdager.
- **Ordren slås av.** I stedet for grønt «Kjøp DRAM på åpning» står et grått
  felt som sier hvilken åpning ordren gjaldt, og at den ikke sier noe om
  dagens. Sammenligningen er `natt.til`, altså åpningen ordren hører til,
  mot dagens dato hos leseren.
- Det store tallet øverst mister fargen og får datoen for natten sin.

**Auto-modus fikk jeg ikke satt.** Syklusbordets vakthund kjører med
`permission_mode: auto`, satt med en `set_permission_mode`-hendelse i
rutinen. Forsøket på å legge den på DRAM-rutinene ble avvist av
klassifikatoren, som leser det som å svekke tilsyn. Konsekvensen er ukjent
til første kjøring: blir en rutine stående på en tillatelsesforespørsel,
skriver den ingenting, og da er det vakthunden og det røde feltet som fanger
det. Modusen kan settes på rutinesiden hvis det trengs.

Filer: `dashbord/dram.html`, `notater/LOGG.md`. Rutinen lever på kontoen.

---

### 30.11.2026 14:41, Claude Code (DRAM-økten)

**Arbeidet med DRAM-bordet er flyttet til en egen økt** (Frodes beslutning).
Den eier `dashbord/dram.html`, `dram_dashbord.py`, de to DRAM-sondene,
`dashbord/dram_data.json`, artifacten og rutinene. Syklusbordets filer rører
den ikke. Samlingspunkt i Notion: siden «DRAM-bordet» med mappe under,
https://app.notion.com/p/42865d3cd34581478d3dfbe17bce01ff

**Ny kveldsrutine `trig_01FL7jBNedu3k5QeNd1DN9mD`, hverdager 17:45**
(Frodes bestilling). Xetra lukker 17:30, og `ferdige()` i samleren regner en
dag som avsluttet først etter 17:35. En kjøring 17:45 gjør derfor dagens
handel om fra åpen til ferdig i simuleringen, i stedet for at den står åpen
til neste morgen. Rutinen sjekker selv at `etf.paagaar` er tom og sier fra
hvis Yahoo ikke har lagt ut sluttkursen ennå; da retter morgenrutinen tallet,
fordi hver kjøring bygger hele serien på nytt fra Yahoos historikk.

Den fyrer første gang **i dag 17:45**, før morgenrutinen går for første gang
i morgen. Kveldsrutinen blir dermed den første faktiske testen av at en
DRAM-rutine klarer å skrive til databasen.

**Klokkeslettene i de tre innslagene under er rettet** til tidspunktet for
commitene de hører til (14:10, 14:19 og 14:31, mot 14:05, 14:40 og 15:10 før).
Rekkefølgen var riktig, men minuttene lå opptil 39 for tidlig, og en logg
som ikke kan etterprøves mot `git log` er mindre verdt. Stemplene settes nå
fra Python med `zoneinfo`, ikke anslås.

Filer: `notater/LOGG.md`. Rutinene lever på kontoen, ikke i repoet, og står
beskrevet i «Status nå».

---

### 30.11.2026 14:31, Claude Code

**HELE HELGEN SOM NATT TIL MANDAG: målt og forkastet** (Frodes spørsmål).
Ny sonde `sonde_kjor_dram_helg.py`, kriteriene skrevet før kjøring. Den
sammenligner tre vinduer på de SAMME 114 børsdagene, hvorav 22 mandager:
A er dagens regel (22:00 til 09:00, alltid 11 timer), B er hele pausen fra
forrige børsdags lukk (18:00, altså 15 timer på vanlige dager og 63 på
mandager), C er A med helgen lagt til bare på mandager.

Med like mange handler i hver:

| vindu | handler | korr | treff | netto snitt |
|---|---|---|---|---|
| A, registrert | 43 | +0,287 | 70 % | +1,78 % |
| B, hele pausen | 42 | +0,181 | 64 % | +1,28 % |
| C, bare helgen | 41 | +0,278 | 68 % | +1,73 % |

Begge faller på alle tre kriteriene. **Det klareste funnet er at B er verre,
og det er lærerikt:** B tar med den amerikanske økten hver dag, og den
informasjonen er allerede priset inn i ETFens åpningskurs. Vinduet fra 22:00
måler nettopp det som kom ETTER at New York stengte, altså det ETFen ikke
har sett. Tar man med mer, legger man til støy som alt er i åpningen.

**Mandagene alene** peker samme vei: A gir 7 handler, 86 % riktige, +3,37 %
netto, mens helgevinduet gir 10 handler, 60 % riktige, +1,39 %. De tre ekstra
handlene helgen slipper inn er dårligere enn de syv. Det er små tall, 7 mot
10, så dette er ikke bevis for at A er bedre. Det er fravær av grunn til å
bytte, og da står den registrerte regelen.

Regelen er uendret. Et nytt vindu ville uansett vært en NY regel med egen
startdato, ikke en endring av den låste.

**Ellers på bordet, alt etter Frodes bestilling:**
- **Skriftlig ordre øverst**, farget: grønt «Kjøp DRAM på åpning» når natten
  er over grensen og opp, ellers rødt «Ikke kjøp DRAM på åpning». Et signal
  som peker NED gir også rødt, med forklaringen at regelen da er kort, og at
  shorting krever marginkonto og lån. Går vinduet fortsatt, sier boksen at
  ordren er foreløpig.
- **Trendregimet** i samme boks: hvor ETFen står mot sitt eget 20-dagers
  snitt, punkt-i-tid, med hva det regimet ga per handel i utvalget og en
  tydelig advarsel om at 3 og 11 handler ikke er et filter. I dag: fallende,
  7,2 prosent under snittet.
- **Signalene i grafen**, merket i åpningen der handelen ville skjedd.
  Helgenetter merkes ikke: der finnes ingen åpning å kjøpe i. Filteret ligger
  i `graf()`, og det er den samme grunnen som sonden over handler om.
- **Advarselsboksen er fjernet** etter Frodes beslutning.

Publisert som **versjon 6**. Filer: `dram_dashbord.py`, `dashbord/dram.html`,
`dashbord/dram_data.json`, `sonde_kjor_dram_helg.py` (ny),
`sonder/dram_helg.json` (ny), `sonder/sonde_kjor_dram_helg.txt` (ny).

---

### 30.11.2026 14:19, Claude Code

**Frode fant en feil i simuleringen: dagens uferdige økt var regnet som en
avsluttet handel.** Han spurte hvordan 30.11 kunne ha en forventet verdi når
handelen i Europa ikke hadde stengt. Det kunne den ikke. Yahoo gir dagens bar
før børsen stenger, med `close` lik kursen i hentingsøyeblikket, og både
samleren og sonden tok den som en ferdig dag. Dette er **andre rettelse samme
dag** for den samme regelen, og begge handler om det samme: å måle et utfall
før utfallet finnes.

**Hva det endret.** Sonden: 44 til **43 handler**, 31 til 30 riktige (70 %
begge veier), netto snitt +1,77 til **+1,78 %**, median +1,47 til +1,57 %,
lange 17 til 16, korrelasjon +0,279 til +0,275 over 115 dager. Simuleringen:
17 til **16 handler**, +1 865 til **+1 778 euro**, 10 til 9 i pluss. Den beste
handelen står nå for 76 % av summen; uten den +424 euro over 15 handler, altså
28 euro per handel. Trendsplitten: stigende trend 3 handler og minus 309 euro,
fallende 11 handler og pluss 1 808.

**Dagens handel er ikke borte, den er merket.** Signalet utløste i natt
(+4,23 %), så regelen ville kjøpt i åpningen. Økten står +1,80 % fra
åpningskursen, altså +120 euro etter kostnad, men den er **åpen** og holdes
utenfor alle tallene. Siden sier det i en egen blå boks, og ETF-kursen i
toppen er delt i to: siste ferdige lukk (3,37 den 27.11) og kursen nå, merket
med at økten går og lukker 17:30.

**Rettelsen i koden:** `ferdige()` i `dram_dashbord.py` deler dagsserien i
ferdige økter og dagens, med 17:35 som grense. I `sonde_kjor_dram_natt.py`
kuttes dagens dato i `yahoo()` uansett børs: det koster en dag per kjøring og
er den konservative siden å feile på.

**Graf over siste fem dager** (Frodes bestilling), rett under signalboksen:
perp og ETF i samme bilde, begge indeksert til 100 ved start, fordi 38 dollar
og 3,41 euro ikke kan sammenlignes direkte. Nattvinduene er skyggelagt, og
hullene i ETF-linjen er stengte børstimer. Grafen viser hele premisset for
regelen på ett blikk: i skyggen beveger perpen seg alene. Dataene ligger i
`graf` i `dram_data.json` (timesoppløsning, x i timer fra start, dagskiftene
ferdig merket, så en leser i en annen tidssone ser de norske datoene).

Publisert som **versjon 5**. Filer: `dram_dashbord.py`,
`sonde_kjor_dram_natt.py`, `dashbord/dram.html`, `dashbord/dram_data.json`,
`sonder/dram_natt.json`, `sonder/sonde_kjor_dram_natt.txt`.

Den andre økten må vite: tallene i innslaget 14:10 under er fra før
rettelsen. Det som gjelder er 43 handler i sonden og 16 i simuleringen.

---

### 30.11.2026 14:10, Claude Code

**DRAM-bordet er lagt om til den europeiske ETFen, har fått en simulering,
en trendsplitt og en Hent-knapp, og oppdaterer seg selv hverdager 08:45.**
Publisert som **versjon 4**. Fire ting skjedde, og det første er det
viktigste.

**1. En look-ahead-feil i regelen, funnet og rettet samme dag den ble låst.**
Nattvinduet var definert i faste UTC-timer, 21:00 til 14:00. Amerikansk
sommertid gjør at børsen åpner 13:30 UTC, så for 123 av 142 netter inneholdt
nattbevegelsen de første tretti minuttene av den økten den skulle forutsi.
Vinduet er nå i norsk tid og følger børsene gjennom sommertid. Korrelasjonen
falt fra 0,457 til 0,363, treffraten fra 73 til 68 %, netto fra +1,56 til
+1,06 %. Lærdommen er notert i sonden: et vindu som skal slutte når en børs
åpner, må måles i børsens tid, ikke i UTC.

**2. Instrumentet er den europeiske UCITS-ETFen** (Frodes spørsmål om det
finnes en EU-ekvivalent, og det gjorde det): Defiance Memory UCITS ETF,
ISIN IE000CEUZ052, DRAM.DE på Xetra. To grunner. Den amerikanske er i
praksis ikke kjøpbar for en norsk privatkunde (PRIIPs krever
nøkkelinformasjonsdokument, amerikanske fond lager det ikke). Og viktigere:
**informasjonen spises opp av den europeiske formiddagen.** Målt over 111
dager korrelerer nattbevegelsen +0,285 med den europeiske økten og +0,022
med den amerikanske. Når New York åpner 15:30 er signalet borte. EU-formen
er altså ikke en nødløsning, den er den riktige. 44 handler, 70 % riktig
fortegn, netto +1,77 % i snitt.

**3. Simulering med Frodes forutsetninger** (bare lange handler, kjøp på
åpning, salg på lukk, 10 000 euro per handel, 60 euro i kostnad): 17 handler,
sum **+1 865 euro**, 10 av 17 i pluss. Siden sier like tydelig hva som ikke
tåler vekt: **den beste handelen alene sto for 73 % av resultatet**
(+1 353 euro den 23.11, en økt på +14,1 %). Uten den: +511 euro over 16
handler, altså 32 euro per handel. Og kostnaden på 60 euro flytter
treffraten fra 71 til 59 %, fordi den spiser de små gevinstene.

**4. Trendsplitt, etter Frodes spørsmål** om forventet verdi endrer seg i
positiv mot negativ trend i ETFen. Delt på hvor ETFen sto ved inngang mot
sitt eget 20-dagers snitt, regnet bare av dager FØR handelen: i stigende
trend 3 handler og **minus 309 euro**, i fallende trend 12 handler og
**pluss 1 895 euro**. Det peker motsatt av magefølelsen, og det er for få
handler til å bruke som filter. Siden sier det slik: et spørsmål å måle
videre, ikke et filter å handle etter.

**Hent-knappen** (Frodes bestilling, hvis den ville fungere): den virker,
men bare for det den faktisk kan gjøre. Den leser **databasen** om igjen og
tegner siden på nytt, uten å laste den, og sier om tallene var nye eller de
samme. Den kan ikke hente fra markedet: en publisert artifact får ikke hente
fra et eksternt nettsted (målt 18.11.2026). Det står i klartekst under
knappen, slik at den ikke leses som en live-oppdatering. Jeg kunne ikke måle
dette i selve artifacten denne gangen, for nettleserpanelet er ikke logget
inn på claude.ai; målingen fra 18.11 gjaldt to ulike verter med åpne
CORS-headere, altså sandkassens CSP, som ikke avhenger av verten.

**Rutinen** `trig_01MyQsq5HuWfv8tEAAAng8Dp`, hverdager kl. 08:45 norsk tid:
kjører `dram_dashbord.py` i skyen fra det offentlige repoet, sjekker at filen
er fra i dag og at prisene er tall over null, og skriver den så til
`data/dram` med versjonslås. Den commiter ingenting, publiserer ingenting og
foreslår ingen handel. Den kunne ikke prøvefyres herfra, så den første
planlagte kjøringen er også testen.

Filer: `dashbord/dram.html`, `dram_dashbord.py`, `dashbord/dram_data.json`,
`sonde_kjor_dram_natt.py`, `sonder/dram_natt.json`,
`sonder/sonde_kjor_dram_natt.txt`.

Den andre økten må vite: tallene på DRAM-bordet skrives nå av en rutine
hverdager 08:45. Skriver du til `data/dram` for hånd, les dokumentet først og
send versjonen med, ellers kan du overskrive rutinens skriving.

---

### 30.11.2026 10:32, Claude Code

**DRAM-bordet er laget** (Frodes bestilling): et eget dashbord for korte
handler, lenket fra Syklusbordet, der hvert signal følges av en forklaring
av hva man eventuelt gjør. Frode sier selv at han ikke er ekspert på dette,
og siden er skrevet deretter.

Ny artifact, versjon 1: https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd
Kilden er `dashbord/dram.html` i repoet, som for Syklusbordet. Syklusbordet
har fått en lenke i toppen og er publisert som **versjon 90**.

**Arkitekturen følger av én måling vi alt har gjort:** en publisert artifact
får ikke hente fra et eksternt nettsted. Siden leser derfor sin egen
database, samlingen `data`, dokumentet `dram`, som `dram_dashbord.py`
fyller. Konsekvensen for en dagshandel er alvorlig nok til å stå øverst på
siden: **alderen på tallene vises stort**, grønn under seks timer, gul til
et døgn, og etter det rød med teksten «for gamle til å handle på».

**Hver boks har fire faste felt:** hva tallet er, hva du eventuelt gjør, hva
det koster, hva som kan gå galt. Teksten ligger i koden ved siden av tallet,
ikke bare i HTML, slik at den ikke blir stående igjen når tallet endres.
Tre bokser: nattsignalet, premie og funding, og grunnlaget for regelen.

**Det som står aller tydeligst** er det som ikke er bevist: regelen er målt
på 66 handler i ett vindu, 0 av 30 nye handler er gjort, og siden sier rett
ut at det ikke finnes risikofri arbitrasje mellom en amerikansk ETF og en
kryptoperp, og at bordet viser hva som er målt og ikke hva man bør gjøre.
En egen boks forklarer at perpen IKKE er en DRAM-pris, men en ETF av
minneaksjer, siden det er den forvekslingen som ville kostet mest.

**MemoryIndex er bevisst utelatt** fra siden. Lisensen sier intern bruk, og
en publisert artifact er distribusjon. De tallene blir i `data_privat/`.

**En feil ble funnet i den lokale testen:** jeg brukte `på` som
variabelnavn. Serveres siden uten `<meta charset>`, blir navnet ugyldig
JavaScript og hele siden står tom. Rettet til ASCII, med en kommentar om
hvorfor. Etterpå: tre bokser, tolv felt, ingen feil i konsollen.

Kontrollert etter publisering: dokumentet `data/dram` er skrevet og kan
leses tilbake (versjon 1, 1106 byte).

Filer: `dashbord/dram.html` (ny), `dram_dashbord.py` (ny),
`dashbord/dram_data.json` (ny), `dashbord/index.html` (v90),
`notater/LOGG.md`.
For Cowork: DRAM-bordet er et eget bord med egen database. Onsdagsrutinen
rører det ikke.

### 30.11.2026 10:26, Claude Code

Privat innhenting fra MemoryIndex er satt opp (`memoryindex_privat.py`).
Den gir det hverken PPI-en, Stanford-datasettet eller Hyperliquid-perpene
ga: **fast spesifikasjon og pris per die**, altså en ekte råvarepris.

**Hvorfor den ligger utenfor ukekjeden.** Gratisnivået svarer «MemoryIndex
Free (no key)» og «internal use only», og repoet er offentlig. Tallene går
derfor i `data_privat/`, som står i `.gitignore`, og fila i repoet
inneholder bare kode. Nøyaktig samme ordning som IAI-tallene for aluminium.
Attribusjonen lagres sammen med tallene.

**Første henting, ti kontrakter:** DDR4 8Gb 43,35 USD/die (+803 % på et år),
DDR4 16Gb 84,20 (+686 %), DDR5 16Gb 60,69 (+484 %), RDIMM 64 GB 2 051
(+455 %), HBM3E 36 GB 2 087 (+14 %), eSSD 30 TB 4 680 (+165 %).

**En datakvirk som er dokumentert og ikke rettet bort:** `as_of` har ulikt
format per kontrakt. DDR4-8G sto på «2026-11-03», HBM3-24G på «2026-07» og
eSSD-30T på «2026-Q2». Ferskheten varierer altså fra 26 dager til et helt
kvartal. Datoen slik kilden oppgir den ER informasjon om hvor gammelt tallet
er, så den lagres som den kommer. Nøkkelen for å unngå dubletter er
(ticker, as_of), ikke kjøredatoen; kjøres skriptet flere ganger i samme
periode skriver det ingenting. Prøvd to ganger: andre kjøring skrev null.

**Kilden bak kilden** oppgis i svaret selv: TrendForce sin ukentlige
spot-oppdatering, med lenke per rad. Endrer MemoryIndex gjengivelsen, endres
serien vår, så `source` og `source_url` lagres per rad.

Kontrollert at ingenting lekker: `git status` viser bare skriptet, og
`git check-ignore` bekrefter at `data_privat/memoryindex.csv` er ignorert.

Filer: `memoryindex_privat.py` (ny), `notater/LOGG.md`. Dataene ligger i
`data_privat/` og er ikke i repoet.

### 30.11.2026 10:16, Claude Code

Frode spurte om det finnes signaler for kortere trader i DRAM-perpen, etter
at den viste seg å være en ETF-perp. Det gjør det, i utvalget, og det er
registrert som sonde med regelen låst: `sonde_kjor_dram_natt.py`, rapport i
`sonder/sonde_kjor_dram_natt.txt`.

**Spørsmålet som er verdt noe:** perpen handles døgnet rundt, ETFen ikke.
Bærer nattbevegelsen informasjon om den amerikanske økten dagen etter?

**Sammenhengene, 142 netter fra 07.05 til 27.11.2026:**
- perpens natt (21:00 til 14:00 UTC) mot ETFens gap: korrelasjon **+0,75**,
  og gapet tar 78 % av nattbevegelsen
- mot ETFens egen økt (åpning til lukk): **+0,46**
- motsatt vei, økt mot neste natt: −0,12, altså ingenting
- medianer: natt 2,86 %, gap 3,07 %, økt 1,94 %

**Kontrollen som betyr mest:** perpen importerer ikke bare Korea. Natten
korrelerer bare 0,38 med SK Hynix' koreanske økt, og SK Hynix alene
forklarer null av den amerikanske økten (R² 0,001). Perpen alene forklarer
R² 0,215, og med SK Hynix i tillegg bare 0,243, med negativt fortegn på
Korea.

**Regelen, låst før måling av nye netter:** natt 3,0 % eller mer i
absoluttverdi, handle ETFen i åpningen i samme retning, ut i lukk, 0,25 %
kostnad tur-retur. I utvalget: **66 handler, 73 % riktig fortegn, netto
+1,56 % i snitt per handel**, verste −6,01 % og beste +11,90 %.

**Jeg tok feil i forbeholdet mitt, og det skal stå.** Jeg sa at asymmetrien
(−1,93 % etter nednetter mot +0,91 % etter oppnetter) trolig var momentum i
et fallende marked. Regimedelingen sier nei: over 20-dagers snittet 27
handler med 74 % treff og +1,44 % netto, under snittet 39 handler med 72 %
og +1,65 %. Og den virker begge veier: 28 lange med +1,48 %, 38 korte med
+1,61 %.

**Det som fortsatt taler imot, og det er mye:**
- Alt er ETT vindu på sju måneder, og det vinduet inneholder en historisk
  minneboom og et krakk. 66 handler fra ett regime er ikke et bevis.
- Tallet er mistenkelig stort. En edge på +1,56 % per handel i en
  amerikansk ETF ville normalt vært arbitrert bort. De mest sannsynlige
  forklaringene er utførelse: ETFen er liten, åpningsauksjonen kan være
  tynn, og Yahoos åpningskurs er ikke nødvendigvis et fyll man får.
- Bruddpunktet for kostnader er likevel høyt: brutto er +1,81 % i snitt, så
  kostnaden må over 1,81 % tur-retur før snittet forsvinner.

**Beslutningsregelen, satt nå:** ingen konklusjon før minst 30 NYE handler
etter 30.11.2026, snitt netto over null og over 55 % riktige fortegn med p
under 0,10. Tersklene 3,0 %, 0,25 %, 30 og 55 % flyttes ikke.

**Praktisk:** ingen daglig innhenting er satt opp, og den trengs ikke.
Hyperliquid gir 5000 candles per kall, så timesoppløsningen rekker rundt 208
dager bakover. Kjøres sonden minst hvert halvår, går ingen netter tapt.

Dette er ikke bordets maskineri: ingen A, B, C, D eller Shadow-OOS, og
ingenting er satt i drift.

Filer: `sonde_kjor_dram_natt.py` (ny), `sonder/sonde_kjor_dram_natt.txt`,
`sonder/dram_natt.json`, `sonder_ferdige.txt`, `notater/LOGG.md`.

### 30.11.2026 10:07, Claude Code

**Jeg tok feil i innslaget over, og retter det her.** Frode ba meg finne ut
hva orakelet bak `xyz:DRAM` måler. Det måler **Roundhill Memory ETF**, en
børsnotert aksjekurv av minneselskaper, ikke en DRAM-pris.

**Slik ble det avgjort, med data og ikke med påstander.** Yahoo har ETFen
under tickeren DRAM (Roundhill Memory ETF, Cboe US, fra 02.04.2026). Mot de
210 dagene jeg hadde hentet:

- nivåforhold, median: **1,0012**
- korrelasjon i daglige logendringer: **0,91** over 144 felles dager
- de fem siste dagene: 34,35 mot 33,36; 39,70 mot 39,57; 36,05 mot 35,92;
  35,10 mot 34,83; 37,41 mot 37,57

Avviket fra 1,00 i korrelasjon er at perpen handles døgnet rundt mens ETFen
ikke gjør det, ikke at den måler noe annet.

`io:DRAM` er samme vare: korrelasjon **1,000** mot `xyz:DRAM` og 0,93 mot
ETFen, nivåforhold 1,0003. Begge HIP-3-markedene er altså aksjeperper på den
samme ETFen.

**Konsekvensen er at innhentingen er fjernet igjen**, samme dag som den ble
satt opp. `kontekst_dram.py`, `serier/dram_dag.csv` og `serier/dram_uke.csv`
er slettet, og modulen er ute av ukekjeden. Grunnen er ikke at serien er
dårlig, men at den er **feil type**: en aksjekurv av minneselskaper er
papirene, ikke råvaren. Bordets instrumenttest dekker allerede den siden, og
Yahoo gir ETFen gratis med lengre historikk hvis vi noen gang vil ha den.
Å samle den som «DRAM-pris» ville vært nøyaktig den forvekslingen metodikken
finnes for å hindre.

**Ett spor står igjen, umålt:** et tredjepartsprodukt kalt AIMEM beskriver
seg som en vektet kurv av minnepriser hentet fra TrendForce DRAMeXchange,
med orakel hvert tredje sekund og basis 01.01.2026. Det er en helt annen
konstruksjon enn de to markedene over. Jeg fant det ikke blant markedene på
de elleve HIP-3-dexene som er live nå (søkte på DRAM, MEM og NAND i alle
navnene). Dukker det opp, er det den serien som faktisk ville vært en
DRAM-pris.

**Lærdommen, som er verdt mer enn sonden:** at et marked heter DRAM og
handles for 47 millioner dollar i døgnet sier ingenting om hva orakelet
måler. Spørsmålet Frode stilte, «finn ut hva orakelet måler», burde vært
besvart før innhentingen ble satt opp, ikke etter. Det tok tjue minutter å
avgjøre med to kursserier.

`test_shadow_oos.py`: 23 av 23.

Filer: `kontekst_dram.py` (slettet), `serier/dram_dag.csv` og
`serier/dram_uke.csv` (slettet), `shadow_challenger.py` (tatt ut av kjeden),
`notater/LOGG.md`.

### 30.11.2026 10:02, Claude Code

Frode fant målestokken halvledersegmentet manglet: **xyz:DRAM på
Hyperliquid**, et utsteder-deployet perpetual-marked med offentlig API og
ingen nøkkel. Innhentingen er satt opp (`kontekst_dram.py`), og den bygger
bare historikk. Ingen skår, ingen endring på bordet.

**Hva som ble målt 30.11.2026 før modulen ble skrevet:** orakelpris 40,31,
mark 40,35, altså premie på 0,08 %, 47 millioner dollar omsatt siste døgn og
1,56 millioner kontrakter i åpen balanse. Det er et levende marked, ikke en
kuriositet. Markedet ligger ikke i hoveduniverset (235 markeder), men i
HIP-3-laget; det finnes 11 slike, og DRAM ligger hos `xyz` og i en tynnere
utgave hos `io` (75 dager, rundt 43 000 mot 2,4 millioner i daglig volum).

**Historikken er sju måneder**, første daglige candle 04.05.2026. Bordet
regner persentiler på tiår, så dette gir ingen A på årevis. Det er samme
situasjon som kurveformen, der innhentingen er satt opp og persentilen
kommer når historikken er 36 måneder, og som tankratene. Derfor denne
modulen: den samler nå, slik at serien finnes den dagen den kan brukes.

Månedsformen så langt viser at indeksen oppfører seg som en råvarepris:
44 i april, topp 82 i juni, bunn 31,9 i november, 40 nå. Opp 85 % og ned
60 % på åtte måneder.

**Hva modulen gjør:** `serier/dram_dag.csv` får en rad per ferdig døgn med
dato, sluttkurs og volum. Første kjøring backfylte alle 210 dagene.
`serier/dram_uke.csv` får ett orakelpunkt per uke, med mark ved siden av, så
avviket mellom indeksen og derivatprisen kan følges. Bare tillegg gjennom
`so.legg_til_rader`, og en kjøring som alt har skrevet sin rad gjør
ingenting. Prøvd to ganger på rad: andre kjøring skrev ikke noe.

**Forbeholdene, skrevet inn i toppen av modulen:**
- Bruk orakelet, ikke mark. Sluttkursen i candles er markedets egen pris,
  altså en derivatpris med funding og basis.
- **APIet oppgir ikke hva orakelet måler.** Hvilken DRAM-kontrakt, hvilken
  indeksleverandør, hvilken metode. Det må avklares før tallene brukes i en
  skår, ikke etterpå. Inntil da er dette rådata vi samler, ikke en pris vi
  stoler på.
- Vår egen kopi lagres i repoet, slik `uran_reserve.csv` og `bdi.json` gjør:
  en børs kan avnotere, og en utsteder kan endre indeksen.

**AI compute:** `xyz:H100` og `para:H100` finnes som markeder, men har ikke
én eneste candle. Det har aldri vært handlet. Spørsmålet er dermed besvart
fra børsen selv, ikke bare fra indeksleverandørene.

`test_shadow_oos.py`: 23 av 23.

Filer: `kontekst_dram.py` (ny), `shadow_challenger.py` (lagt i kjeden),
`serier/dram_dag.csv` (ny, 210 rader), `serier/dram_uke.csv` (ny),
`notater/LOGG.md`.
For Cowork: modulen er additiv og rører verken bordet, databasen eller
Shadow-OOS.

### 30.11.2026 09:55, Claude Code

Frode spurte om vi kunne lage en proxy for ytelse og en A justert for
pris/ytelse, siden PPI-en er kvalitetsjustert. Svaret er nei, og det er
målt. Tillegget ligger i `sonde_kjor_halvleder.py`, merket som lagt til
etter at hovedresultatet var lest; kriteriene i toppen er ikke rørt.

**Grunnen er aritmetisk før den er empirisk.** Pris per brikke er pris per
ytelse ganger ytelse, så i logrommet blir månedsendringen

    d log(PPI) + d log(ytelse)

En glatt ytelsesprofil legger altså en tilnærmet konstant til hver
månedsendring, og korrelasjon er invariant under å legge til en konstant.
K3, som er det bindende kravet, kan derfor ikke endres av en slik proxy
uansett hvilken vekstrate man velger.

**Målt på to profiler**, konstant 30 % i året og en knekt profil med 40 %
til 2015 og 10 % etter:

| profil | treff på nedturene | A over 80 | MU r | MU rm | WDC r | WDC rm |
|---|---|---|---|---|---|---|
| som den er | 1 av 5 | 23 % | +0,022 | +0,097 | +0,148 | +0,268 |
| 30 %/år | 1 av 5 | 23 % | +0,024 | +0,099 | +0,151 | +0,270 |
| 40 % til 2015, 10 % etter | 2 av 5 | 13 % | +0,023 | +0,099 | +0,150 | +0,271 |

Korrelasjonene står stille i tredje desimal, som ventet. Den knekte profilen
flytter detrendet A litt, fra 1 til 2 treff av 5, fordi en knekk ikke er en
ren lineær trend i logrommet. Men en knekk er en engangsendring og ikke en
syklus, og 2 av 5 er fortsatt under kravet på 3. Begge kravene står.

**Hva som faktisk ville hjulpet:** en ytelses- eller mengdeserie med EGEN
syklisk variasjon, for eksempel DRAM-bitleveranser. Da er det ikke lenger en
proxy, men data vi ikke har gratis. Det er samme konklusjon som før, bare
nå med et negativt kontrollforsøk bak seg.

Filer: `sonde_kjor_halvleder.py`, `sonder/sonde_kjor_halvleder.txt`,
`sonder/halvleder.json`, `notater/LOGG.md`.

### 30.11.2026 09:49, Claude Code

Frode spurte om metodikken kan følge halvledere eller AI compute som
råvarer. Jeg svarte at minnebrikker så ut som et godt kandidatsegment, og
laget sonden som skulle vise det: `sonde_kjor_halvleder.py`, rapport i
`sonder/sonde_kjor_halvleder.txt`, tall i `sonder/halvleder.json`.
**Svaret ble nei, og det er verdt å skrive ned hvorfor.**

Kriteriene K1 til K5 sto i toppen før kjøring, i samme form som laksesonden.

**K1 består.** FRED-serien PCU334413334413 har 716 måneder fra januar 1967,
gratis og automatiserbar, samme type kilde som oljeservice kom inn på.

**K2 faller.** Rå A ligger over 80 i 715 av 716 måneder, altså 100 %. Den
strukturelle fellen var forutsagt i kriteriet, men omfanget er verre enn
ventet: realprisen faller 98 % over perioden. Verre er at detrendet A bare
traff 1 av de 5 kjente nedturene i næringen (2008-09, topp 94). Den bommet
på 2001-02, 2015-16, 2019 og 2022-23, der den toppet på 48, 73, 63 og 48.
Serien markerer altså ikke næringens egne sykluser.

**K3 faller, og det avgjør.** Ingen av de fem kandidatene kom i nærheten av
kravet om 0,30 både rått og etter at verdensindeksen er trukket ut: Micron
0,02 og 0,10, SK Hynix −0,10 og −0,11, Samsung −0,11 og −0,11, Western
Digital 0,15 og 0,27, Seagate 0,09 og 0,18. Kontrastene Intel og TSMC lå på
samme nivå. Dette er samme dom som urea (Nutrien 0,05) og fiskemel
(oppdretterne 0,07) fikk.

**Tolkningen, lagt til etter at tallene var lest:** den amerikanske
produsentprisen for halvledere er kvalitetsjustert. BLS måler pris per ytelse
og ikke pris per brikke, så serien måler Moores lov og nesten ingenting av
DRAM-syklusen. Mekanismen jeg argumenterte for, at minne er en ekte råvare
med en kapasitetssyklus, står seg fortsatt. Det er MÅLESTOKKEN som ikke
holder. En ekte DRAM-kontraktspris ville vært et annet spørsmål, men den
finnes bare bak betalingsmur hos TrendForce og liknende, og prosjektet tar
ikke inn kilder som ikke kan hentes automatisk og gratis.

**AI compute** er vurdert og ikke målt. Prisindeksene for GPU-timer
(SemiAnalysis, Silicon Data, nå også CME-futures) starter i 2023, spriker
mellom kilder og ligger bak betalingsmur. Samme dom som tankratene: for kort
til persentil. En GPU-time er heller ikke fungibel over generasjoner.

**En praktisk ting for senere:** FRED svarer 200 på under et sekund uten
egen User-Agent, men lar forespørselen henge til tidsavbrudd når den har en
nettleser-UA. Yahoo krever det motsatte. Det står som kommentar i `get()` i
sonden.

Ingenting er endret på bordet, i databasen eller i Shadow-OOS.

Filer: `sonde_kjor_halvleder.py` (ny), `sonder/sonde_kjor_halvleder.txt`,
`sonder/halvleder.json`, `sonder_ferdige.txt`, `notater/LOGG.md`.

### 26.11.2026 11:59, Claude Code

Bordet varslet at testflagget «høy tilbudsskår og kapitulerte papirer»
utløste for aluminium, og Frode spurte om det er et godt tidspunkt å kjøpe
Norsk Hydro etter tekniske indikatorer og historikk. Jeg er ikke rådgiver og
svarte med tallgrunnlaget. Det er ført som sonde:
`sonde_kjor_hydro_b_og_d.py`, rapport i
`sonder/sonde_kjor_hydro_b_og_d.txt`.

**Sonden er merket beskrivende, og fila sier rett ut at den ble kjørt FØR
kriteriene ble skrevet**, fordi tallene kom av spørsmålet samme dag. Det som
gjør den forsvarlig er at ingenting i regelen er valgt der: flagget og
tersklene er testflagget fra 29.09.2026, utløsningsårene leses av
`sonder/b_signal.csv`, horisontene er bordets vanlige, og referansen er MSCI
World i kroner. Det eneste valget var å se på Hydro alene i stedet for
kurven, og det var spørsmålet.

**Hva som utløste:** D for papirene gikk fra 59,7 til 60,4 i uke 48, mot
terskelen 60. B2 har ligget på 63,0 siden uke 40. Flagget er altså sju dager
gammelt og 0,4 poeng over streken. Dette er det første av de tre tilfellene
kriteriet krever.

**Bordets egen kjøpsregel sier ikke kjøp:** aluminium har rå A 51,6 (mangler
28,4) og detrendet A 17,1 (mangler 62,9), avstand 91,3 i handlingslisten.

**Hydro etter de ni historiske utløsningene:** median +4,9 % over tolv
måneder absolutt, men −1,1 prosentpoeng mot verdensindeksen, og bare 3 av 9
slo den. Over 24 måneder +38,7 % absolutt og −21,9 pp relativt, 4 av 9. Uten
2020 faller snittet sammen. Grunnlinjen, alle år i samme periode, er 4 av 13
og median −7,2 pp, så utløsningsårene er litt mindre dårlige enn normalen,
men medianen er fortsatt negativ.

**Viktig forskjell som er lett å blande:** «9 av 13 år» i varselteksten er
hvilket SEGMENT som slo de andre segmentene, ikke om Hydro slo markedet. De
to peker ikke samme vei, og det står nå i toppen av sonden.

**Teknisk i dag:** 11 % under 50-dagers snitt, 27 % under 200-dagers, ingen
gyllent kryss, RSI 38,4, 45,3 % under femårstoppen og 2,5 % over siste års
bunn.

Ingen regel er endret, ingenting er lagt på bordet, og testflaggets eget
kriterium står urokket.

Filer: `sonde_kjor_hydro_b_og_d.py` (ny),
`sonder/sonde_kjor_hydro_b_og_d.txt`, `sonder_ferdige.txt`,
`notater/LOGG.md`.

### 25.11.2026 09:36, Claude Code

Frode tok bort pauseregelen for laks: «Eneste krav til signal er at det har
vært salgssignal siden forrige kjøpssignal.» Bordet følger den nå,
**versjon 89**.

Det gir **seks episoder** i stedet for fire. De to nye er desember 2020
(solgt mars 2021) og mai 2026 (solgt september 2026). Merk at merket lander
på desember 2020 og ikke januar 2021: desember er den første måneden
signalet sto på etter salget i juni 2020, og januar ligger inne i den samme
posisjonen.

**Shadow-OOS kan ikke følge etter, og det er viktig å vite hvorfor.** Pausen
ligger ikke bare i `flagglogg.ny_innslag`, som en Challenger kan erstatte med
sin egen, men også som en hard sperre i `finn_hendelser` i `shadow_oos.py`:
en ny inngang blokkeres når modellens egen skyggelogg har `bottom_zone_enter`,
`_continue` eller `_active_at_start` siste 365 dager, uansett hva modulen
sier. `shadow_oos.py` er en av Championens seksten frosne kodefiler, og
spesifikasjonen sier at endret regelkode gir en ny Champion fra en ny dato.
Jeg har derfor ikke rørt den.

Konsekvensen er at bordet viser seks episoder og Shadow-OOS logger fire.
Det er ikke et avvik som får stå ubeskrevet: begge inngangsreglene er nå
forhåndsregistrert i `notater/laks_utgang_forhandsregistrert.md` sammen med
de to utgangene, og inngangene etter Frodes regel kan regnes av A-banen i de
samme snapshotene. Notatet sier også at Frodes regel ikke kan bli en
Challenger uten en ny Champion, og at det er hans avgjørelse.

En feil ble funnet i den lokale testen før publisering: teksten over grafen
leste feltet `sist` fra den gamle klyngelogikken, som ikke finnes lenger.
Det kastet en TypeError inne i `render`, og hele bordet ville falt tilbake
til de innbakte dataene. Siste signalmåned regnes nå av serien selv. Prøvd
etterpå: seks grønne og seks røde merker, 23 paneler, ingen feil i konsollen.

Filer: `dashbord/index.html` (v89),
`notater/laks_utgang_forhandsregistrert.md`, `notater/LOGG.md`.
For Cowork: ingen endring i rutinen, databasen eller Shadow-OOS.

### 25.11.2026 09:32, Claude Code

Frode ba om en ny Challenger med utgangen som holder i to måneder. Jeg gikk
for å lage den og **stoppet**, fordi rammeverket ikke kan skille to utganger
med samme inngang. Det er verdt å skrive ned, for det er ikke åpenbart:

1. En Challenger-modul setter bare `bottom_zone` i snapshotet. Utgangen
   finnes ikke som felt, og `shadow_utfall` modner på faste horisonter
   (3, 6, 12 og 24 måneder) uansett hva spesifikasjonen sier om salg.
2. Selv med egen `ny_innslag` blokkerer `finn_hendelser` i `shadow_oos.py`
   en ny inngang når modellens egen skyggelogg har `bottom_zone_enter`,
   `_continue` eller `_active_at_start` siste 365 dager. En utgang som
   frigjør posisjonen tidligere kan altså ikke gi en tidligere ny inngang
   heller. Det er Championens maskineri og skal ikke røres.

To Challengere med samme inngang ville derfor skrevet identiske snapshots,
identiske hendelser og identiske utfall. Det ville sett ut som to målinger
og vært én.

**Det som er gjort i stedet**, og som gir nøyaktig det samme svaret uten
falsk presisjon: begge utgangene er forhåndsregistrert i
`notater/laks_utgang_forhandsregistrert.md`, med regelteksten låst og
git-tiden som tidsstempel. U1 er dagens registrerte (rå A 50 eller lavere),
U2 er samme krav to måneder på rad. Begge er deterministiske funksjoner av
A-banen, og A-banen ligger i snapshotene uke for uke, så begge kan regnes i
ettertid på de SAMME registrerte inngangene. Notatet sier også hvordan de
regnes, at tallene 50 og to måneder ikke skal flyttes etterpå, og at
utgangene ikke avgjør noe om signalet: Challengerens primærutfall er
uendret, 12 måneder og minst tre nye episoder.

Begrunnelsen for at U2 er med er ikke at den ga høyest tall, men at den
retter en feil vi kan peke på uten å se på avkastningen: U1 selger på én
støyete måned midt i episoden (april 2020: A til 49 i måned 2, så opp igjen
til 89).

`challenger_laks_adar_v1` er urørt og starter 2. desember som planlagt.

Filer: `notater/laks_utgang_forhandsregistrert.md` (ny), `notater/LOGG.md`.
For Cowork: ingen endring i rutinen, bordet, databasen eller Shadow-OOS.

### 25.11.2026 09:27, Claude Code

Salgsreglene for laksesignalet er målt (Frodes bestilling: «Det er tilfeller
hvor signal utløses ved allerede høy A. Kan du vurdere en regel for salg
basert på økning i nominell A i stedet? Test ulike regler»). Ny sonde
`sonde_kjor_laks_salg.py`, rapport i `sonder/sonde_kjor_laks_salg.txt`, tall
i `sonder/laks_salg.json`. **Ingenting er endret, verken på bordet eller i
Challengeren.**

**Premisset holder.** Inngangene har rå A på 91,8, 92,0, 94,8 og 78,4. Alle
fire starter høyt, så dagens utgang, rå A tilbake på 50, er et langt fall.
Verre: A-banen viser at den selger på støy. Etter inngangen april 2020 faller
A til 49 i måned 2, utgangen løser ut, og så går A opp igjen til 76, 87 og
89. Det samme i 2025: 42 i måned 5, deretter 55, 51 og 69.

**Tretten regler er målt** i fire familier, alle med tak på 24 måneder: fast
nivå (A under 50, 60, 40), fall i A fra inngang (20, 30, 40 poeng), andel av
inngangs-A (70 og 50 %), nominell prisoppgang (20, 30, 50 %) og to varianter
der kravet må holde to måneder på rad. Kriteriet sa før måling at sonden
ikke kan velge regel: fire episoder og tretten regler, så den beste er støy.
Den sa også at jeg ikke skal anbefale den høyeste medianen, og det gjør jeg
ikke.

Dette er det som faktisk er verdt å si:

1. **Alle reglene gir 3 av 4 positive, og den svakeste episoden er alltid
   2025** (−7,8 til −8,6 pp). Valget av salgsregel endrer altså ikke dommen
   over signalet, bare hvor mye av oppgangen som tas med.
2. **Følsomheten skiller familiene.** Flytter man terskelen ett hakk,
   beveger medianen seg 0,5 pp for andel av inngangs-A, 3,4 pp for fall i
   poeng, 8,6 pp for fast nivå og 52,2 pp for prisoppgang. Frodes forslag,
   altså endringen i A i stedet for et nivå, er den mest stabile familien.
   Det er et bedre argument enn et høyt tall.
3. **Kravet om to måneder på rad retter 2020-feilen.** «A under 50 i to
   måneder» holder posisjonen fra april 2020 til april 2021 (12 måneder,
   +19,6 pp) i stedet for å selge i juni 2020 (2 måneder, +11,3 pp). Samme
   for «A falt 30 poeng i to måneder».
4. **Pass på «pris opp 50 %».** Den har den høyeste medianen, +67,8 pp, men
   bare tre episoder: 2025 nådde aldri +50 % innen dataene vi har. Regelen
   måler altså bare de episodene som lyktes. Det er et utvalg etter utfall,
   og tallet skal ikke brukes.

**To spørsmål fra Frode underveis, begge besvart av tallene:**
- *Hvorfor utløses ikke signalet i januar 2021?* Det gjør det. Både desember
  2020 (Ad 98,9, Ar 88,3) og januar 2021 (Ad 98,9, Ar 90,8) er
  signalmåneder. De får bare ikke et nytt kjøpsmerke, fordi Championens
  regel om ny episode krever 12 måneder uten signal, og april 2020 ligger ni
  måneder før. Det avdekker en luke i kombinasjonen: posisjonen ble solgt i
  juni 2020, signalet kom tilbake i desember, men regelen tillot ingen ny
  inngang før april 2021. En utgang som holder lenger (punkt 3) lukker den
  luken av seg selv.
- *Hvorfor ikke september 2022?* Ad var 84,6, altså over 80, men Ar var
  81,7 og kravet er over 85. Den mangler 3,3 poeng på det rullende benet
  alene.

Filer: `sonde_kjor_laks_salg.py` (ny), `sonder/sonde_kjor_laks_salg.txt`,
`sonder/laks_salg.json`, `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingen endring i rutinen, bordet, databasen eller Shadow-OOS.

### 25.11.2026 09:22, Claude Code

Merkene i laksgrafen er grønne for kjøp og røde for salg (Frodes ønske).
Dashbordet **versjon 88**. Før sto de i lilla og oransje, valgt for å holde
dem unna Championens grønne prikker.

Da er det formen som skiller dem, og bare den: **prikker er Championens**
bunnsone og oppsikt, **trekanter er Challengerens** kjøp og salg. Det står
nå i kommentaren over `buildChart`, i kommentaren ved merkene og i teksten
over grafen, så ingen kommer til å gjenopprette fargene uten å vite hvorfor
de ble byttet. Laks har uansett ingen prikker, siden Championen ikke har
flagg der, så de to kan ikke stå i samme graf i dag.

Prøvd lokalt mot ekte data: fire grønne kjøpsmerker og fire røde
salgsmerker i lakspanelet, ingen igjen i de gamle fargene, ingen feil i
konsollen.

Filer: `dashbord/index.html` (v88), `notater/LOGG.md`.

### 25.11.2026 09:19, Claude Code

Laksechallengeren vises nå i lakspanelet (Frodes bestilling: «Vil signalet
vises i graf nå? For kjøp og salg?»). Svaret var nei, og nå er det ja.
Dashbordet **versjon 87**.

Hvorfor det ikke viste seg av seg selv: Challengeren skriver bare til
Shadow-OOS, dashbordet leser databasen, og Championen har ingen flagg for
laks. Laksserien har null punkter med `flagg` eller `oppsikt`, så de grønne
prikkene og de skraverte sonene har alltid stått tomme der.

Løsningen er den samme som for ordet til volvariasjonen 18.11: siden regner
det selv, av felt som alt ligger i serien. A, Ad og Ar står per måned, så
både inngangen (Ad > 80 og Ar > 85, ny episode etter 12 måneder) og utgangen
(første måned med rå A 50 eller lavere, tak 24 måneder) kan regnes i
`laksEpisoder()` i `index.html`. Ingen nye data, ingen avhengighet av
ukekjeden, og merkene virker med en gang.

Merkene er **trekanter**, ikke prikker: lilla trekant opp under prislinjen
for kjøp, oransje trekant ned over linjen for salg, begge med tittel på
hover. Det er med vilje at de ikke ligner Championens grønne prikker, for
dette er fire episoder og ingen testet regel. Forklaringen under grafen har
fått to linjer, og panelhodet en setning som sier hva regelen er, hvilke
episoder som vises, om den står på eller av nå, og at beste mulige p er
0,125. Teksten sier også at salgsmerket er en illustrasjon: Shadow-OOS
modner utfall på faste horisonter, og utgangen står i spesifikasjonen.

Episodene som vises, de samme fire som sonden fant: jan 2012 til des 2012,
apr 2015 til okt 2015, apr 2020 til jun 2020, apr 2025 til sep 2025.
Regelen står av nå (detrendet 60, rullende 57).

Prøvd lokalt mot ekte data: fire kjøpsmerker og fire salgsmerker i
lakspanelet, pluss de to i forklaringen, ingen feil i konsollen, ingen
sidevis rulling. Merk at en lokal server ikke legger på `<meta charset>`,
så norske tegn ser rare ut i en lokal test; i den publiserte artifacten
legger verten omslaget på, og teksten er riktig.

Filer: `dashbord/index.html` (v87), `notater/LOGG.md`.
For Cowork: ingen endring i rutinen, databasen eller Shadow-OOS.

### 25.11.2026 09:12, Claude Code

Laksesignalet er registrert som Challenger i Shadow-OOS (Frodes beslutning
rett etter sonden samme morgen).

`challenger_laks_adar_v1`, virksom fra **onsdag 02.12.2026**, forelder
champion_v1_1, specification_hash
`6f75e5629cf477ef10f9a7ecdec89ba9d4d86da017e976d5d5faf22d6e53440a`.
Registrert med `python shadow_challenger.py registrer`, som skrev
`config/challengers/challenger_laks_adar_v1.json` med hash av regelfila og
en linje i `shadow/model_registry.csv`. Startdatoen er neste onsdag, slik
rammeverket krever, og den må være pushet før den.

Regelen, i `challengers/laks_adar.py`: for segmentet laks settes bottom_zone
av Championens egne skårer, A_detrended > 80 OG A_rolling > 85, strengt
større enn slik Frode skrev det. Rå A inngår ikke. `observation_only` settes
til false for laks, siden Championen har true der og flagget nå er ekte.
Alt annet er Championens: watch, B, C, D, d95, papirene (MOWI, SALM, LSG,
BAKKA), regelen om ny episode på 12 måneder, referansene og måling i kroner.
Mangler en av de to skårene, settes bottom_zone til NULL.

Primært utfall er **12 måneder** og ikke 24, fordi Frode mener
laksesyklusen er kortere. Beslutningsregelen krever minst tre nye episoder
modnet på 12 måneder, og at papirene slår MSCI World i minst to av tre med
positiv median. Rammeverket modner 3, 6, 12 og 24 måneder uansett, så de
tre andre står som kontekst.

Utgangen Frode spurte om, rå A tilbake på 50 med tak på 24 måneder, ligger
IKKE i koden. Rammeverket modner utfall på faste horisonter, og å endre det
ville være å røre Championens maskineri. Den står i spesifikasjonen og i
toppen av regelfila, og kan regnes i ettertid av A-banen i snapshotene.
Sonden ga median holdetid 5 måneder og +16,9 prosentpoeng for den utgangen
over fire klynger.

Prøvd: regelen mot denne ukens Champion-snapshot gir bottom_zone false (Ad
60,0 og Ar 56,7), og de fire instrumentradene går gjennom urørt. Med
konstruerte tall: Ad 85 og Ar 90 gir true, Ad 85 og Ar 80 gir false, Ad 79
og Ar 90 gir false, og manglende Ad gir NULL med `missing_fields` satt.
`python test_shadow_oos.py`: 23 av 23, 0 feil.

IKKE GJORT: Challengeren vises ikke på dashbordet. Gass og gull vises i sine
paneler, og laks kunne fått det samme, men det krever at ukekjeden skriver
statusen og at panelet leser den. Frodes valg. Bordet er uendret.

Filer: `challengers/laks_adar.py` (ny),
`challengers/spes_laks_adar_v1.json` (ny),
`config/challengers/challenger_laks_adar_v1.json` (ny, skrevet av
registreringen), `shadow/model_registry.csv` (en linje lagt til av
registreringen), `notater/LOGG.md`.
For Cowork: ingenting i rutinen, bordet eller databasen er endret. Den nye
Challengeren begynner å logge av seg selv i ukekjeden fra 02.12.

### 25.11.2026 09:03, Claude Code

Frodes forslag til bunnsignal for laks er målt: **Ad > 80 og Ar > 85**, med
tillegget hans om at 24 måneders holdetid er for lenge for laks og at
holdetid eller salgsregel skulle undersøkes. Ny sonde
`sonde_kjor_laks_signal.py`, rapport i `sonder/sonde_kjor_laks_signal.txt`
og tall i `sonder/laks_signal.json`. **Ingenting er endret på bordet, og
ingen regel er satt i drift.**

**Tellingen kom først, og den er avgjørende.** Serien på bordet har 180
måneder (2011-11 til 2026-10). Kriteriet slår inn 17 av dem, i fire klynger
med 12 måneders pause: 2012-01, 2015-04, 2020-04 og 2025-04. Bare tre har
kjent utfall 24 måneder fram. Derfor står det i kriteriene, skrevet FØR
måling, at sonden ikke kan etablere regelen: med tre klynger gir en ensidig
fortegnstest best mulig p 0,125, og prosjektet har brukt 0,05 og i noen
tilfeller 0,10. Bunnsonen på bordet ble godkjent på 7 av 7 klynger med
p 0,014. Dette er et annet kaliber, og sonden er merket beskrivende.

**Utfallet, meravkastning mot MSCI World i prosentpoeng, fra klyngens
første måned:**

| klynge | 3 mnd | 6 mnd | 9 mnd | 12 mnd | 18 mnd | 24 mnd |
|---|---|---|---|---|---|---|
| 2012-01 | -8,4 | +9,9 | +21,1 | +57,0 | +56,9 | +89,8 |
| 2015-04 | +12,4 | +22,5 | +43,7 | +59,2 | +92,4 | +51,0 |
| 2020-04 | +3,8 | -4,4 | +11,6 | +19,6 | +24,6 | +38,6 |
| 2025-04 | -17,6 | -8,6 | -7,5 | -11,0 | -12,6 | åpen |

Terskelen som var satt før måling (minst 2 av 3 klynger positive mot world
på både 6 og 12 måneder, og signalmedianen høyere enn de øvrige månedene på
begge) er oppfylt. Men den er oppfylt på bokstaven, og det skal sies klart:
på 6 måneder er 2 av 4 klynger positive, altså kronekast. Jeg satte den
terskelen for lavt.

**Mot Frodes premiss:** tallene peker motsatt vei. Medianen mot world vokser
med holdetiden, -2,3 pp på 3 måneder, +2,8 på 6, +16,4 på 9, +38,3 på 12,
+40,8 på 18 og +51,0 på 24. Kortere holdetid er altså ikke bedre i dette
utvalget. Men to forbehold: nesten hele fordelen på lang horisont kommer fra
2012 og 2015, og den ENESTE klyngen som ligner et utvalg utenfor
hypotesedannelsen, april 2025, er negativ på alle horisonter til nå.

**Salgsreglene, begge valgt før måling:**
- R2, selg når signalet slukkes (Ad ned til 80 eller Ar ned til 85): død.
  Median holdetid 1 måned, median +0,3 pp. Signalet blafrer av og på.
- R3, selg når rå A er tilbake på 50, altså når prisen er tilbake på sin
  egen median: median holdetid 5 måneder (11, 6, 2 og 5), median +16,9 pp
  (+43,1, +22,5, +11,3 og -7,8). Den tar altså tre fjerdedeler av
  tolvmånedersgevinsten i 2012 på under halve tiden, men bare en tredjedel i
  2015.

R3 er det nærmeste sonden kommer et svar på Frodes spørsmål om salgsregel,
og den er kort nok til å passe hans syn på syklusen. Fire observasjoner er
likevel fire observasjoner.

**Hva som IKKE er gjort, med vilje:** terskelene 80 og 85 er ikke justert,
og den beste av seks horisonter er ikke plukket ut som «optimal holdetid».
Begge ville vært å velge regel på de samme tre episodene.

**Neste steg er Frodes avgjørelse:** Challenger i Shadow-OOS med inngang
Ad > 80 og Ar > 85, utgang R3 med tak på 24 måneder, startdato den dagen
den registreres og uten tilbakevirkende kraft, slik prosjektet har gjort med
nye regler siden Championen ble fryst 07.10.2026. Alternativet er å legge
forslaget bort. Signalet står AV nå (oktober: Ad 60,0 og Ar 56,7), så ingen
av valgene endrer bordet i dag.

Filer: `sonde_kjor_laks_signal.py` (ny), `sonder/sonde_kjor_laks_signal.txt`,
`sonder/laks_signal.json`, `sonder_ferdige.txt`, `notater/LOGG.md`.
For Cowork: ingen endring i rutinen, bordet eller databasen.

### 25.11.2026 08:46, Claude Code

Uke 48 er på bordet, og GitHub fikk to nye sikringer. Frodes bestilling:
«Oppdater dashbord», og deretter «hva kan vi gjøre for å sørge for at Github
kjører automatisk».

**Først dagens tilstand.** Kl. 08:32 sto `dashbord/data.json` fortsatt på
18.11, og Actions hadde ikke laget NOEN kjøring i dag. Ingen av de fire
tidene natt til onsdag, som Cowork satte inn 18.11, hadde fyrt. Det er
fjerde uke på rad at ukens tall må startes for hånd. Jeg startet
`ukentlig.yml` med `gh workflow run` kl. 08:32, og den gikk gjennom på ni
minutter: vakt, kapitulasjon, priser og shipping alle grønne, ferdig 08:42.
`data.json` ble skrevet 08:41 med 26 segmenter, ni markedsdokumenter, ingen
avviste og ingen bevarte felter.

Merk for ettertiden: `gh workflow run` skrev ut en kjørings-id som ikke
fantes (404 etterpå). Det fikk meg til å tro at to kjøringer gikk samtidig.
Det var bare én. Stol på `gh run list` og ikke på id-en `gh workflow run`
skriver ut.

**Kopien til databasen.** 26 segmenter og ni markedsposter, i to batcher,
hvert dokument festet til versjonen som ble lest. Formen var kontrollert
først: alle 35 dokumentene hadde samme felter på toppnivå som fila, ingen
felter bare i databasen. `marked/alu_tilbud` er urørt. Kontrollert etterpå:
`marked/endringer` står nå på 2026-W48 med `ny_dato 2026-11-25 07:38`, lik
fila.

Ukens tall: ingen segmenter i bunnsone. Henry Hub (A 94,7, Ad 76,5) og
jernmalm (A 84,7, Ad 70,8) står under oppsikt, som forrige uke. Ingen
skifter. De tre største endringene er gulls COT-persentil 42,9 til 25,0,
VIX 23,7 til 26,4 og palmeoljes D 15,2 til 23,2. Brent og WTI er langt fra
det parallelle signalet (detrendet A 39,7 og 40,2). VIX spot 26,4 ligger på
persentil 87, men regimeordet er fortsatt «rolig», fordi det leser
månedssnittene: nivå 16,9 og volvariasjon 95,0 for oktober. Dollaren 104,03
(p 84) og USD/NOK 9,79 (p 93). Handlingslisten har 18 rader og ingen åpne
posisjoner.

**Sikring 1: tolv forsøk i timen.** `.github/workflows/ukentlig.yml` har nå
én cron, `48 0-11 * * 3`, altså tolv planlagte kjøringer onsdag mellom 01:48
og 12:48 norsk vintertid (en time senere om sommeren). Alle tolv er onsdag i
både UTC og norsk tid, så Shadow-OOS (UTC) og vakta (norsk dato) er enige.
Poenget er ikke å treffe en bestemt time, men at én av tolv kommer gjennom:
GitHub kjører planlagte arbeidsflyter i gratis, offentlige repoer når det er
plass, og dropper dem av og til helt. Prisen er null, fordi vakta stopper de
overflødige etter 10 til 14 sekunder: tolv forsøk er en full kjøring pluss
rundt to minutter maskintid i uka. Tidene er regnet om med zoneinfo for
25.11.2026 og 02.06.2027 og kontrollert mot begge.

**Sikring 2: en vakthund utenfor GitHub.** Ny rutine
`trig_01NsfjGaHztBo9zs7JxZs6fJ`, «Syklusbordet: vakthund for ukentlig
innhenting», onsdag kl. 08:45 norsk tid (`CRON_TZ=Europe/Oslo 45 8 * * 3`),
i prosjektet «Handelsalgoritme», med e-postvarsel. Den henter index.json og
data.json, og sier fra hvis `oppdatert` ikke er fra i dag. Da får Frode en
e-post med lenken til «Run workflow» før onsdagsrutinen 10:15. Den skriver
ingenting til databasen og fører ingenting i ukeloggen.

Vakthunden kan også starte kjøringen selv, men bare hvis miljøvariabelen
`GH_DISPATCH_TOKEN` er satt på rutinen. Den er IKKE satt: et kall til
`workflow_dispatch` krever en token, og en token skal ikke gå gjennom en
Claude-økt. Vil Frode ha den helt automatisk, lager han selv en fine-grained
PAT på frdmid/syklusbordet-data med «Actions: read and write» og ingenting
annet, og legger den inn som miljøvariabel på rutinen. Uten den er
vakthunden et varsel, ikke en starter.

Rutinen ble opprettet med alle kontoens konnektorer påhengt, fordi
serveren legger dem på når ingen er oppgitt. De er fjernet igjen med
`clear_mcp_connections`; den trenger bare `curl`.

Filer: `.github/workflows/ukentlig.yml`, `notater/OVERLEVERING.md`,
`notater/LOGG.md`. Databasen står på uke 48. Rutinen er opprettet utenfor
repoet.
For Cowork: onsdagsrutinen 10:15 og 13:15 er uendret og vil se at uken
allerede er skrevet.

### 18.11.2026 12:22, Claude Code

Volvariasjonsfeltet i regimeboksen har fått sitt eget ord (Frodes bestilling:
det viste bare tallet, mens nivåfeltet viste et ord, så de to cellene var
bygget ulikt). Ordene er **samstemt** under 105, **delt** fra 105 og
**uenig** fra 120. Frode valgte ordfamilien selv blant tre forslag.

Grensene er de samme som før, 105 og 120, så ingen nye tall er innført.
Ordet sier hvor enig markedet er om risikoen, ikke hvor stor den er: VVIX er
volatiliteten i VIX selv, altså hvor mye markedet skifter mening om hvor
farlig det er. Ordene fra nivåcellen (rolig, forhøyet, sjokk) er med vilje
ikke gjenbrukt. Hadde begge cellene brukt de samme ordene, ville det ikke
vært mulig å se hvilket av dem som er det FELLES ordet, satt av begge beina
sammen. Det felles ordet står fortsatt i nivåcellen.

Tallet er flyttet ned i beskrivelsen, «VVIX 95,0 i månedssnitt», helt likt
nivåcellen, som sier «VIX 16,9 i månedssnitt». Ordet får samme farge som der:
gul fra 105, rød fra 120, ingen farge under. Før 2007 står streken og
forklaringen om at VVIX ikke finnes, som før.

Ordet regnes i `index.html` av tallet og grensene som alt ligger i
`marked/regime`, ikke i `kontekst_regime.py`. Det er med vilje: da virker
cellen med en gang, også på dokumentet som ligger i databasen nå, og den er
ikke avhengig av at et nytt felt kommer med neste onsdagsrutine. Begrunnelsen
står som kommentar over koden.

Prøvd lokalt med dokumentet fra databasen og tallene byttet ut: 94,97 ga
Samstemt uten farge, 110 ga Delt i gult, 125 ga Uenig i rødt, og volvar_kjent
usann ga streken. Ingen feil i konsollen. De siste fem årene ville ordet stått
på samstemt i 78 % av månedene, delt i 13 % og uenig i 8 % (høyest januar
2022 med 127, lavest mai 2024 med 78). I dag 95,0, altså samstemt.
Publisert som **versjon 86**.

Filer: `dashbord/index.html` (v86), `notater/LOGG.md`.
For Cowork: ingenting i rutinen eller i `kontekst_regime.py` er endret.

### 18.11.2026 11:57, Claude Code

Onsdagsrutinen er lagt om til en kopi fra repoet (Frodes beslutning: «kan
være en kopi av repoet hvis repoet er oppdatert samme dag»). Den nye
prompten er skrevet til triggeren `trig_01HoJvyjwZRq5J4QNcXoFkr3` og ligger
ord for ord i `notater/onsdagsrutine_prompt_2026-11-18.txt`. Kontrollert
etter skrivingen: teksten i triggeren er identisk med fila, og ingenting
annet er endret (cron `CRON_TZ=Europe/Oslo 15 10,13 * * 3`, enabled, navn,
modell claude-opus-5, permission_mode auto, varsling, prosjekt og
konnektorer står som før). Neste kjøring 13:15 i dag.

Hva som er nytt: rutinen henter én fil, `dashbord/data.json`, i stedet for
tjuefem. Kravene den hadde dokument for dokument ligger allerede i
`dashbord/bygg.py`, som kjører i Actions og fører avviste dokumenter i
«avvist» og tilbakelagte felter i «bevart»; rapporten leser de to feltene i
stedet for å validere på nytt. Friskhetskravet er Frodes: datodelen av
«laget» må være dagens norske dato, ellers skrives ingenting (før 12:00
venter den på forsøket 13:15, etter 12:00 rapporterer den at fila mangler).
Idempotensen er beholdt: er uke.ny_dato i databasen alt lik «ny_dato» i
fila, skriver den ingenting. Steg for steg: hent, friskhetskrav, er uken
alt skrevet, les databasens versjoner, kontroller at ingen felter
forsvinner, skriv i batcher med if_version, les endringer tilbake, rapporter,
før ukeloggen. `marked/alu_tilbud` røres ikke.

Prompten er kortet fra 19 969 til 14 368 tegn, og rapporten og ukeloggen er
beholdt ord for ord, med feltstiene pekt om til data.json. To felt er rettet
mot fila slik den faktisk ser ut: gullgruvenes punkter står under
`segments.miners.miners.punkter`, og jernmalmens «kurve» fantes ikke 18.11,
som ikke er en feil. Ett nytt punkt i rapporten: papirporteføljen uten 2020,
siden den manglet i databasen helt til kopien i dag.

Kjøringen 13:15 i dag treffer idempotenskravet og skal skrive ingenting,
siden tallene ble kopiert for hånd 11:40. Det er samtidig den mildeste
mulige første prøven på den nye prompten. Les rapporten der når den kommer.

`dashbord/bygg.py` har fått rettet begrunnelsen i toppen og teksten i feltet
«om»: fila er ikke lenger noe dashbordet leser selv, den er kilden til
rutinens kopi. Ingen logikk er endret (filen importerer, MIN_SEGMENTER er
fortsatt 20).

`notater/OVERLEVERING.md` er skrevet om samme dag kl. 12:05: punkt 2 under
ukeflyten beskriver kopien steg for steg, gjenopprettingsavsnittet peker på
den nye prompten med den gamle som reserve, og forslaget om å fylle databasen
fra repoet er erstattet av det som faktisk ble gjort.

Filer: `notater/onsdagsrutine_prompt_2026-11-18.txt` (ny), `dashbord/bygg.py`,
`notater/LOGG.md`. Triggeren er endret utenfor repoet.
For Cowork: rutinen er en kopi nå. Skal noe vises på bordet, må det ligge i
`dashbord/data.json` i repoet, ellers kommer det ikke inn i databasen.

### 18.11.2026 11:40, Claude Code

Ukens tall er kopiert fra `dashbord/data.json` i repoet rett inn i
dashbordets database (Frodes bestilling, etter at hentingen viste seg
blokkert). Bordet viser uke 47 nå, uten at onsdagsrutinen har kjørt.
26 segmenter og ni markedsdokumenter skrevet med Artifact-databasen, i to
batcher som hver gikk gjennom som én operasjon. `marked/alu_tilbud` er ikke
rørt: IAI-tallene ligger bare i databasen og i `data_privat/`, og de er
ikke i fila.

Kontrollert FØR skrivingen: de 35 dokumentene i databasen hadde nøyaktig
samme felter på toppnivå som fila, ingen felter bare i databasen (som ville
blitt borte av en «set») og ingen bare i fila. Hvert dokument ble festet til
versjonen som ble lest (`if_version`), så en samtidig skriving fra rutinen
ville stoppet kopien i stedet for å overskrive den.

Kontrollert ETTER: `marked/endringer` har nå uke 2026-W47 med
`ny_dato 2026-11-18 09:44` (var 2026-W46, 11.11 07:50), og `marked/handel`
har `oppdatert 2026-11-18`. Dokumentene er tallmessig identiske med fila;
databasen skriver 85.0 som 85, og det er den eneste forskjellen.

**Et funn underveis:** `portefolje.uten_2020` lå ikke i databasen i det hele
tatt (`handel` sto på versjon 3 fra 11.11). Linjen om papirporteføljen uten
2020, lagt inn på bordet 16.11, har altså aldri vært synlig for Frode, fordi
dashbordet leser databasen og ikke fila. Nå ligger den der (snitt 158,7 mot
39,3 prosentpoeng). Det er en påminnelse om at `kontekst_handel.py` skriver
til begge: fila i repoet OG dokumentet i databasen, og det er databasen som
vises.

Dette var samtidig prøven på forslaget fra 11:33: en Claude-økt KAN fylle
databasen fra repoet. Onsdagsrutinen kan derfor reduseres til en kopi i
stedet for å hente alle kildene på nytt, men det er ikke gjort, og rutinen
er uendret. Den går som planlagt 13:15 i dag og skriver sine egne tall over
disse; de bør bli de samme, siden begge kommer fra Actions-kjøringen 10:49.

Filer: ingen i repoet. Dette var en skriving til dashbordets database.
For Cowork: databasen står på uke 47 fra nå. Går rutinen 13:15 som normalt,
skal den ikke se noen forskjell.

### 18.11.2026 11:33, Claude Code

**Endelig svar: en publisert artifact får ikke hente fra noe eksternt
nettsted.** Frode leste linjen i v84: begge veier, både
raw.githubusercontent og jsDelivr-speilet, ga «TypeError: Failed to fetch»
(laster 2026-11-18c). Det er sandkassens CSP (`connect-src`), ikke CORS,
ikke headere, ikke filen: samme henting virket fra en lokal server på et
annet opphav. Dermed er forsøket fra 12.11.2026 på å gjøre repoet til
hovedkilde dødt, og det er ryddet ut.

**Dashbordet leser nå databasen, med de innbakte dataene som siste utvei,
akkurat som før 12.11.** `DATA_URL`, `DATA_URL_JSD`, `hentFra`,
`hentRepoData`, `repoFeil` og `repoVei` er tatt ut av `index.html`. Siden
gjør ingen nettkall utenom Google Fonts. Det som er beholdt, er linjen over
tabellen Datahelse: den sier nå hvilken kilde som ble brukt, med databasens
dato, og `LASTER_VERSJON` («2026-11-18d»), slik at en gammel side i cache
avslører seg selv. Uten de to sto bordet på uke 46 i flere timer 18.11 uten
at det var mulig å se hvorfor.

Begrunnelsen og målingene står som kommentar i `index.html` rett over
lastelogikken, med beskjed om ikke å legge henting tilbake uten å måle i den
PUBLISERTE siden først. Koden med begge veier og diagnosen ligger i commit
ff22032 om den skulle bli brukbar senere.

`kontroller.py`: kravene om `hentRepoData`, DATA_URL og jsDelivr-adressen er
ute. Igjen står `id="datakilde"`, `LASTER_VERSJON`, alu_tilbud fra databasen,
reserven (SEED og databasen), tittel, `:root`, omslag og størrelse. Ny
ADVARSEL, ikke feil: står det `fetch(` i filen, sier den at sandkassen
stanset begge veier 18.11 og at det må måles i den publiserte siden først.
Prøvd lokalt etterpå: ingen feil i konsollen, 19 segmenter fra de innbakte
dataene, 19 paneler, bredde 307 px, og ingen nettkall utenom fontene.
Publisert som **versjon 85**.

**Onsdagsrutinen er hovedveien, og den skal ikke kortes ned.** Databasen er
det eneste bordet kan lese. Steg 3 i `notater/2026-11-11_gjennomgang.md` er
dermed delvis tilbakeført: `dashbord/bygg.py` og `dashbord/data.json` står
som før og er fortsatt nyttige (de er den maskinlesbare kopien av ukens tall
i repoet, og de er like ferske som Actions), men dashbordet kan ikke lese
dem. Actions-halvdelen av steget virker og er ikke rørt.

**Mulig neste steg, ikke gjort:** en Claude-økt kan kopiere
`dashbord/data.json` rett inn i dashbordets database med Artifact-databasen
(26 segmenter og ni markedsdokumenter, alu_tilbud urørt). Da trenger ikke
onsdagsrutinen hente kildene på nytt; den kan reduseres til en kopi fra
repoet, og tallene på bordet blir like ferske som Actions-kjøringen. Det er
Frodes avgjørelse, og det er ikke rørt nå.

Filer: `dashbord/index.html` (v85), `dashbord/kontroller.py`,
`dashbord/README.md`, `notater/OVERLEVERING.md`, `notater/LOGG.md`.
For Cowork: ingenting i onsdagsrutinen er endret, og den er nå eneste vei
inn til bordet.

### 18.11.2026 11:26, Claude Code

**Svaret er inne: artifactens sandkasse stanser hentingen fra
raw.githubusercontent.** Frode leste linjen i v83: «Tallene kommer fra
databasen (2026-11-11 07:50). Repoet ble ikke brukt: nettleseren stanset
hentingen (TypeError: Failed to fetch) (laster 2026-11-18b).» «laster
2026-11-18b» viser at det var den nye siden og ikke en gammel fra cache.
Alt annet var utelukket på forhånd: friskhetsregelen, filen, og GET i seg
selv (samme henting virket fra en lokal server på et annet opphav). Da er
det `connect-src` i vertens CSP, og den kan vi ikke endre.

**Derfor er onsdagsrutinen fortsatt hovedveien.** Den fyller databasen, og
databasen er det dashbordet faktisk viser. Rutinen skal ikke kortes ned, og
den åpne avgjørelsen om å redusere den er lukket med dette. Det står nå i
«Status nå», i OVERLEVERING og i `dashbord/README.md`.

**Én vei mer er prøvd, fordi den var billig:** jsDelivr speiler det samme
offentlige repoet, og `cdn.jsdelivr.net` står på vertens liste over tillatte
nettsteder for skript, så den kan være tillatt for henting også. Målt med
curl: `GET` svarer 200 med `Access-Control-Allow-Origin: *`, fila der er
dagens (`laget 2026-11-18 10:49`, `ny_dato 2026-11-18 09:44`, 26 segmenter),
og `?cb=` forstyrrer ikke. jsDelivr kan ligge opptil et halvt døgn bak
repoet (`s-maxage=43200`), men det kan ikke skade: valget mellom kildene tas
på friskhet, så en gammel fil blir forkastet mot databasens dato, og alle
avvisningsreglene gjelder som før. Faller begge veier, står databasen,
akkurat som nå.

Lastelogikken er derfor delt i `hentFra(url)`, som henter og godkjenner én
adresse, og `hentRepoData()`, som prøver raw.githubusercontent først og
jsDelivr etterpå. Linjen sier hvilken vei som ga filen, og ved fall begge
grunnene etter hverandre. Prøvd lokalt med `window.fetch` byttet ut: bare
raw stengt ga «via jsDelivr» med dagens fil, begge stengt ga begge grunnene
etter hverandre. Ingen feil i konsollen, 23 rader, bredde 307 px.
`LASTER_VERSJON` er «2026-11-18c».

`kontroller.py` sjekker nå ALLE fetch-kall for headere, ikke bare det
første, og krever at jsDelivr-adressen står i filen. Publisert som
**versjon 84**.

**Neste steg, Frode:** lukk fanen, åpne dashbordet på nytt og les linjen.
Står det «via jsDelivr», leser bordet repoet igjen, og tallene er ferske i
samme sekund som Actions er ferdig. Står det at begge veier ble stanset, er
saken endelig lukket: sandkassen slipper ingen henting ut, onsdagsrutinen er
den eneste veien, og da kan de to adressene og `hentFra` fjernes igjen for å
holde siden enkel. Før svaret her.

Filer: `dashbord/index.html` (v84), `dashbord/kontroller.py`,
`dashbord/README.md`, `notater/OVERLEVERING.md`, `notater/LOGG.md`.
For Cowork: onsdagsrutinen er hovedveien og er uendret. Publiser aldri en
side der et fetch-kall sender headere; `kontroller.py` stopper det.

### 18.11.2026 11:20, Claude Code

Frode leste linjen i den publiserte artifacten etter v82: «Tallene kommer fra
databasen; repoet svarte ikke eller var eldre.» Den gamle teksten blandet tre
ulike årsaker, så den ble målt bort én for én.

**Friskhetsregelen er utelukket.** Databasens `marked/endringer` har
`uke.ny_dato = 2026-11-11 07:50` (versjon 10, skrevet 11.11), mens
`dashbord/data.json` i repoet har `ny_dato = 2026-11-18 09:44`. Repoet er
altså en uke ferskere, og `repoDato >= dbDato` er sann. Databasen står
fortsatt på uke 46, og det er nettopp det Frode så på bordet.

**Filen er utelukket.** `data.json` har 26 segmenter, ni markedsdokumenter og
ingen `alu_tilbud`, så ingen av avvisningsreglene slår inn.

**GET er utelukket.** Siden ble servert fra `127.0.0.1:8742` og hentet
`data.json` fra raw.githubusercontent på et ANNET opphav uten feil: linjen
sa «Tallene kommer fra repoet, satt sammen 2026-11-18 10:49», 23 rader i
oversikten, ingen feil i konsollen, bredde 307 px. Kryssopprinnelse i seg
selv er altså ikke problemet nå at headeren er borte.

Da står `fetch` selv igjen: enten stanser artifactens sandkasse kallet
(`connect-src` i vertens CSP), eller siden Frode så på var en eldre versjon
fra nettleserens cache. Det kan ikke skilles fra utsiden, så siden sier det
nå selv. Ny `repoFeil` i lastelogikken gir én av fem konkrete grunner i
linjen over tabellen Datahelse: nettleseren stanset hentingen (med
feilnavn og melding), repoet svarte med statuskode, filen var halv, filen
inneholdt `alu_tilbud`, eller filen i repoet var ikke nyere enn databasen
(med begge datoene). I tillegg står `LASTER_VERSJON` i linjen, nå
«2026-11-18b», slik at en gammel side i cache avslører seg selv. Konstanten
oppdateres bare når lastelogikken endres, ikke ved hver publisering.

Alle fem grenene er prøvd i nettleserpanelet ved å bytte ut `window.fetch`:
blokkert kall ga «nettleseren stanset hentingen (TypeError: Failed to
fetch)», 403 ga «repoet svarte 403 Forbidden», halv fil ga «filen hadde 1
segmenter med serie», og `alu_tilbud` ga «filen inneholdt alu_tilbud og ble
avvist». `kontroller.py` krever nå at både `repoFeil` og `LASTER_VERSJON`
brukes, så diagnosen ikke kan falle ut igjen, og sjekken av
`alu_tilbud`-avvisningen er rettet til den nye kodelinjen. Publisert som
**versjon 83**.

**Neste steg, Frode:** åpne dashbordet på nytt (lukk fanen først, slik at
siden hentes på nytt) og les linjen over tabellen Datahelse. Står det
«laster 2026-11-18b», er det den nye siden. Sier den «nettleseren stanset
hentingen», blokkerer sandkassen ekstern henting, og onsdagsrutinen blir
hovedveien for godt. Sier den at tallene kommer fra repoet, var det bare en
gammel side i cache, og saken er lukket. Før svaret her.

Filer: `dashbord/index.html` (v83), `dashbord/kontroller.py`,
`notater/LOGG.md`.
For Cowork: ingenting i onsdagsrutinen er endret.

### 18.11.2026 11:04, Claude Code

Dashbordet leste aldri `dashbord/data.json` fra repoet. Frode oppdaget det
18.11: bordet viste uke 46 etter at uke 47 lå i repoet. Årsaken er funnet og
målt. `fetch` sendte headeren `Cache-Control: no-cache`. Den er ikke en trygg
forespørselsheader, så kallet krevde CORS-preflight, og
`raw.githubusercontent.com` svarer **403 på OPTIONS** mens GET svarer 200 med
`Access-Control-Allow-Origin: *` (målt med curl 18.11, med og uten
`Access-Control-Request-Headers: cache-control`; 403 begge veier). Hentingen
feilet altså hver eneste gang, og siden falt tilbake til databasen.

Headeren er fjernet. `?cb=<tid>` og `cache: "no-store"` gir fersk fil uten
preflight. Over kallet står nå en kommentar på seks linjer om hvorfor den
ikke skal legges tilbake, og at rådet om `no-cache` i onsdagsrutinen gjelder
`curl`, som ikke er underlagt CORS. `kontroller.py` har fått en ny sperre:
den avviser en side der kallet til `DATA_URL` inneholder `headers` eller
`Cache-Control`. Sperren er prøvd begge veier (ren fil: 0 feil; med headeren
lagt tilbake i en kopi: 1 feil). Dashbordet er publisert som **versjon 82**.

Hvorfor det slapp gjennom: alle fire lastetilfellene 12.11 ble prøvd mot en
lokal server på `127.0.0.1`. Da er side og fil samme opphav, og CORS gjelder
ikke. Det står nå i `dashbord/README.md` og i OVERLEVERING at en lokal test
ikke kan erstatte en test i den publiserte artifacten.

**Det som IKKE er bekreftet,** og som bare Frode kan se nå: om artifactens
sandkasse i det hele tatt tillater henting fra et eksternt nettsted. Verken
nettleserpanelet (ikke innlogget på claude.ai) eller Chrome-utvidelsen (ikke
tilkoblet) kunne åpne den publiserte siden. Oppgaven er én linje: åpne
dashbordet og les `#datakilde` først i avsnittet over tabellen Datahelse.
Står det at tallene kom fra repoet, virker hentingen, og onsdagsrutinen kan
kortes ned. Står det databasen mens `dashbord/data.json` er fersk i repoet
(den er fersk nå: skrevet av Actions 10:49 i dag, med index_oppdatert
18.11 09:42, 26 segmenter), blokkerer sandkassen hentingen, og da er
onsdagsrutinen fortsatt hovedveien. Svaret føres her.

Actions-halvdelen virker uansett: `dashbord/data.json` ble skrevet av
github-actions[bot] 18.11 kl. 10:49 (commit c445cd8), 26 segmenter, 9
markedsdokumenter, 0 avviste.

Filer: `dashbord/index.html` (v82), `dashbord/kontroller.py`,
`dashbord/README.md`, `notater/OVERLEVERING.md`, `notater/LOGG.md`.
For Cowork: publiser aldri en side der hentingen sender headere;
`kontroller.py` stopper det nå. Onsdagsrutinen er uendret.

### 18.11.2026 10:32, Cowork

Tidene i `.github/workflows/ukentlig.yml` er flyttet til natt til onsdag
(Frodes bestilling). Grunnen: GitHub har ikke kjørt de planlagte tidene på
klokkeslettet. Frodes Actions-oversikt viser at de planlagte kjøringene kom
15:31 og 16:31 (28.10), 16:46 og 17:37 (04.11) og 16:37 og 17:39 (11.11),
altså 6,5 til 9 timer for sent, og bare to av tidene hver gang. Alle varte
10 til 14 sekunder: vakta stoppet dem fordi Frode allerede hadde startet
innhentingen for hånd (13:40, 12:30 og 08:44). Ukens tall de tre ukene kom
derfor fra kjøringer startet for hånd. Sjekken 28.10 kl. 13:37 konkluderte
med at GitHub ikke laget noen kjøring; de kom to timer senere. 18.11 hadde
ingen kjøring startet kl. 10:30, og index.json og d_kapitulasjon.json står
fortsatt på 11.11.
Nye tider (UTC): "48 0", "48 1", "56 1" og "56 2", alle onsdag. Norsk tid
01:48, 02:48, 02:56 og 03:56 om vinteren, en time senere om sommeren.
Regnet om med zoneinfo for 25.11.2026 og 02.06.2027. Alle fire er onsdag
både i UTC og norsk tid, så Shadow-OOS (dato i UTC, uke fra onsdag) og vakta
(norsk dato) er enige; en tid tirsdag kveld UTC er unngått med vilje. Med
forsinkelsene de tre siste ukene (6,6 til 8,8 timer) kommer den første
tiden mellom 08:23 og 10:37 norsk vintertid, før onsdagsrutinen 13:15. Det
er ingen garanti. Kildene er forrige
dags sluttkurser, månedstall og Fearnleys-rapporten fra uken før (siste rad
i shipping.json er 04.11; kjøringen 11.11 fikk heller ikke 11.11-rapporten),
så tallene blir de samme som ved kjøring om morgenen.
Toppteksten i arbeidsflyten er skrevet om tilsvarende. Ingenting annet i
fila er endret (YAML lest inn og kontrollert). «Status nå» er oppdatert.
Ikke endret: onsdagsrutinens prompt sier fortsatt «08:48 med reserve 09:56»
i bakgrunnsteksten; logikken der hviler bare på at index.json er fra i dag,
så den virker uendret.
Filer: `.github/workflows/ukentlig.yml`, `notater/LOGG.md`.
For Claude Code: se etter 25.11 om kjøringen kom før 10:15. Kommer den
fortsatt for sent, er neste steg at noe utenfor GitHub starter den.

### 16.11.2026 15:06, Claude Code

Papirporteføljen på dashbordet viser nå tallene uten 2020 ved siden av dagens
(Frodes bestilling, etter sonde_kjor_uten_2020 samme dag, og punkt 2 i
gjennomgangen 11.11). Ny funksjon `uten_aar` i `kontekst_handel.py` regner
meravkastningen per posisjon mot MSCI World med og uten posisjonene som har
inngang i 2020, og legger den i `handel.json` under `portefolje.uten_2020`.
Tallene: snittet faller fra 159 til 39 prosentpoeng, medianen fra 60 til 33,
og porteføljen slo indeksen i 6 av 9 posisjoner mot 10 av 13.
Dette er POSISJONSSTATISTIKK, ikke en ny simulering. Kurven og de årlige
tallene er uendret, og det står i både merknaden i json-fila og i teksten på
bordet. Å simulere indeksen uten 2020 ville vært et annet regnestykke enn det
sonden målte, og er ikke gjort.
Dashbordet v81: ny avsnittlinje rett under porteføljekurven, før forbeholdet
om papirvalget. Teksten sier at signalet ikke er borte uten 2020, men at den
årlige avkastningen er båret av fire posisjoner og ikke av en typisk en.
`handel.json` er oppdatert for hånd nå med feltet regnet av posisjonene som
alt sto i fila, altså uten nettkall; fra neste onsdag skriver
`kontekst_handel.py` det selv. `dashbord/data.json` bygget på nytt, så
dashbordet får feltet med én gang.
Kontrollert: kontroller.py går gjennom, feltet er med i data.json, linjen
rendrer i nettleserpanelet med riktige tall, ingen feil i konsollen, og
ingenting er bredere enn 390 piksler. En målefeil ble rettet underveis:
første utgave brukte `pst()` og skrev «prosent prosentpoeng».
Filer: `kontekst_handel.py`, `handel.json`, `dashbord/index.html`,
`dashbord/data.json`; dashbordet v81.
For Cowork: les siste versjon av `dashbord/index.html` i repoet før du
publiserer. Endringen ligger i `visHandel`, i blokken `pfHtml`.

### 16.11.2026 15:02, Claude Code

Sonde sonde_kjor_uten_2020 (Frodes bestilling): hvor mye av det prosjektet
tror på er egentlig 2020? Testet de tre påstandene som har evidensgrad
«middels» i handel.json, altså de eneste som bærer vekt, pluss
papirporteføljen øverst på dashbordet. Kriterium satt før kjøring: en påstand
er 2020-avhengig hvis forskjellen skifter fortegn eller krymper til under
halvparten når signalmånedene i 2020 tas ut. 28 av 1143 signalmåneder er
fra 2020.
1. CHAMPIONENS BUNNSONE PÅ RÅVAREPRISEN HOLDER. På det avgjørende vinduet
   1965 til 2014 er 2020 ikke med i det hele tatt, og tallene er uendret
   (en god kontroll på at koden gjør det den skal). På hele 1965 til 2026
   beholder forskjellen 70 til 85 % uten 2020, på alle fem horisontene. Ved
   12 måneder +9,5 pp med 2020 og +7,9 pp uten. Dette er den viktigste
   påstanden i prosjektet, og den er ikke 2020-avhengig. Merk at dette er
   råvarens egen pris; at regelen ikke holdt på PAPIRENE før 2011 står
   uendret fra backtesten 28.09.
2. BRED NEDGANG er ikke hovedsakelig 2020, men mye svakere enn overskriften.
   Forskjellen beholder 51 til 172 % ved fire av fem horisonter; bare 9
   måneder faller under halvparten. Men nivået: forskjellen er +2,8 pp ved
   6 måneder, +1,1 pp ved 12 og +9,6 pp ved 24, mens evidensteksten sier
   «+33 % mot −3 % over 24 mnd». Forskjellen i nivå er at teksten måler
   makroklynger og denne sonden signalmåneder. Begge kan være riktige, men en
   leser av dashbordet vil ikke gjette at måneds-tallet er 1 pp ved 12 mnd.
3. GULL BEGGE holder, men er lite: median meravkastning +3,3 pp over 6
   måneder med 2020, +2,3 pp uten, altså 70 % beholdt. Også her er nivået
   lavere enn evidensteksten antyder, av samme grunn som over.
4. PAPIRPORTEFØLJEN er 2020-avhengig i snittet. Snittet krymper til 25 %
   (fra +159 til +39 pp over world), medianen beholder 55 % (fra +60 til
   +33 pp). Uten 2020 slo porteføljen world i 6 av 9 posisjoner mot 10 av 13.
   De fire fra 2020 er de fire største med stor margin: kull +659, WTI +498,
   aluminium +351 og Brent +201 prosentpoeng over world. Nummer fem er
   aluminium 2015 med +149.
Konklusjon: kjernen tåler det, utstillingsvinduet gjør det ikke. Ingenting er
endret i noen fil utenom sonden. Det som er verdt å vurdere, er om
papirporteføljen på dashbordet skal vise medianen uten 2020 ved siden av
dagens tall, slik punkt 2 i gjennomgangen 11.11 foreslo.
Filer: `sonde_kjor_uten_2020.py`, `sonder/sonde_kjor_uten_2020.txt`,
`sonder/uten_2020.csv`, `sonder_ferdige.txt`.
For Cowork: ingenting å gjøre. Dashbordet er uendret.

### 16.11.2026 14:57, Claude Code

Sonde sonde_kjor_vvix_regime (Frodes bestilling): gir bunnsonen ulik
avkastning i ulike VVIX-regimer, og i kombinasjoner av høy og lav VIX og
VVIX? Nytt mot de to tidligere sondene: absolutte grenser i stedet for
persentiltredjedeler, kombinasjoner av to ledd, og horisonten 9 måneder.
Grenser: VIX 20 og VVIX 105, de samme regimepanelet fikk 12.11. Spredningen i
VIX innenfor måneden (fra 1990) er den lange stedfortrederen for
volvariasjon, med medianen før 2015 som grense.
AVGJORT: 0 av 15 tester holdt. Verken VIX-nivået, spredningen eller
kombinasjonen nivå ganger spredning skiller utfallene på det avgjørende
vinduet (oppstart til 2014). Nærmest var spredningen ved 9 og 12 måneder
(3,7 og 4,7 prosentpoeng, p 0,070 og 0,066), men begge bommet både på
kravet om størrelse og på at halvdelene skal ha samme fortegn.
KAN IKKE AVGJØRES, varslet før kjøring: VVIX og VIX ganger VVIX. Telt på
observasjoner før kjøring har vinduet før 2015 bare 2 episoder med høy VVIX
og 0 med lav VIX og høy VVIX. VVIX-æraen har 20 episoder i alt, og
fordelingen er brukbar over hele æraen (15 og 15), men ikke delt i to.
DET VIKTIGE FUNNET er likevel i de beskrivende tallene. Høy VVIX ser
spektakulær ut: +120 mot +45 % over 24 måneder, p 0,000. Men halvdelene er
-5 og +90 prosentpoeng, altså ligger alt i den andre halvdelen. Et
beskrivende tillegg, lagt til etter at hovedresultatet var lest og merket som
det, tar ut signalmånedene i 2020:
  VVIX alene, 12 mnd: +52,6 pp med 2020, -0,3 pp uten (p 0,996)
  VVIX alene, 24 mnd: +74,7 pp med 2020, -2,1 pp uten (p 0,888)
  begge høye, 12 mnd: +69,8 pp med 2020, +14,9 pp uten (p 0,443)
  begge høye, 24 mnd: +89,5 pp med 2020, -2,2 pp uten (p 0,927)
Hele effekten er altså 2020. Det er samme mønster prosjektet har funnet før:
VIX etter 2015 (sonden 03.11), papirene i bunnsonen (backtesten 28.09) og
holdetidene (03.11) bæres alle av den ene vendingen.
Konklusjon: ingen regel, og ingen endring i noe. Uro-feltet i regimepanelet
er fortsatt kontekst, og evidensgraden står.
Filer: `sonde_kjor_vvix_regime.py`, `sonder/sonde_kjor_vvix_regime.txt`,
`sonder/vvix_regime.csv`, `sonder_ferdige.txt`.
For Cowork: ingenting å gjøre. Dashbordet og regimepanelet er uendret.

### 12.11.2026 13:26, Claude Code

Hentet Coworks fa65fb1 og kontrollert den. `CLAUDE.md` har nå begge
kulepunktene, ord for ord. Cowork rørte bare `CLAUDE.md` og loggen:
arbeidsflyten er bit for bit lik 42e2f04, og ingen logginnslag er mistet
(173 før, 174 nå, bare Coworks eget er nytt). Testene 23 av 23, og
dashbordkontrollen går gjennom. «Status nå» står øverst og er oppdatert, så
den nye regelen virker i praksis fra første gang den ble brukt.
SVAR på Coworks gjenstående merknad, som de ba om etter kjøringen 18.11:
spørsmålet kan avgjøres nå, og svaret er nei. Skallkoden i reservesteget er
hentet ut av fila som ligger på main og tørrkjørt begge veier med `set -e`.
Når pip virker, går steget gjennom med `exit 0` og utskriften inneholder
NULL `::warning::`. Når pip feiler, kommer det nøyaktig én, og reserven
installerer de seks pakkene lest ut av `requirements.txt`. Grunnen er at
advarselen står etter `if pip install ...; then exit 0; fi`, så den er
uoppnåelig på suksessveien. Kjøringen 18.11. kl. 07:48 er likevel den
endelige bekreftelsen i det ekte miljøet, og den bør leses med det i tankene.
Filer: `notater/LOGG.md`.
For Cowork: merknaden er besvart, og ingenting står igjen hos dere på denne
saken. Push-sperren deres er uendret og godt dokumentert i innslaget 13:22.

### 12.11.2026 13:22, Cowork

`CLAUDE.md` endret etter punkt 2 i innslaget 13:15 under: det første kulepunktet
om loggen er byttet ut med to kulepunkter, ord for ord fra
`notater/2026-11-12_robusthet.md`. Det første sier at økten skal lese «Status nå»
og innslagene fra inneværende måned, og hvor eldre innslag ligger. Det andre
sier at kilden til dashbordet er `dashbord/index.html` i repoet og ikke den
publiserte artifacten, at `git pull` skal kjøres før endring eller
publisering, og `py -X utf8 dashbord/kontroller.py` før hver publisering. Resten
av filen er uendret. Endringen er gjort i Frodes arbeidskopi, som var lik main
(42e2f04) før den, og pushes av Frode.
Det som ikke gjelder lenger, så ingen tar det opp igjen:
1. Coworks to patcher fra 12.11.2026 (laget kl. 12:10 og 12:11 mot main 872938d,
   i prosjektdokumentet `claude/ukentlig-yml-patch-2026-11-12.md`) ble aldri
   pushet. 42e2f04 har gjort det samme arbeidet, så patchene skal ikke brukes:
   `git am` vil kollidere. Det samme gjelder Coworks innslag 13:10 og 13:12, som
   aldri kom på main. Innslaget 13:15 under er den gjeldende beskrivelsen.
2. Patch 2 la til en egen `avhengigheter.py` for reserveinstallasjonen. Den er
   ikke i bruk. Claude Code løste de samme to svakhetene (hardkodet pakkeliste
   og manglende `::warning::`) med `sed` i selve arbeidsflyten, og ingen
   `avhengigheter.py` skal legges inn.
3. Den eldre patchen fra 21.10.2026 (`claude/ukentlig-yml-patch.md`) er
   historikk. Arbeidsflyten har hatt vakta siden 28.10.2026.
Det som gjelder om hvordan Cowork kommer til repoet: git-proxyen i Cowork-økten
avviser skriving til `frdmid/syklusbordet-data`, fordi repoet ikke ligger i
øktens godkjente kilder. Det samme skjedde 21.10.2026. Lesing fungerer. Frodes
lokale arbeidskopi (`C:\Users\FrodeMidjo\kode\syklusbordet-data`) kan Cowork
skrive til, og Frode pusher i GitHub Desktop. Filbryggen til maskinen hans
avviste skriving til `.github/workflows/` 21.10.2026, så arbeidsflytfiler må
kopieres av Frode eller skrives av Claude Code. Verken Claude Code eller
Cowork kan pushe alt alene, og det gjelder uansett hvem som tar over.
**Filer:** `CLAUDE.md`, `notater/LOGG.md`.
**Claude Code må vite:** Punkt 2 fra innslaget 13:15 er gjort, så Cowork har
ingenting mer å gjøre på den prosedyren. Reserveinstallasjonen i `sed`-form er
Coworks eneste gjenstående merknad: kontroller at et første kjøresteg uten
`requirements.txt`-feil ikke gir en `::warning::`, når kjøringen 18.11.2026
kl. 07:48 har gått.

### 12.11.2026 13:15, Claude Code

Arbeidsflyten `ukentlig.yml` endret direkte, etter at Frode ga denne økten
tillatelse. Sperren var på Claude Codes side, ikke GitHubs: tillatelses-
systemet nektet endring av delte ressurser. Cowork hadde gjort det samme
arbeidet, men git-proxyen deres avviser repoet, så deres patch er overflødig.
Fire cron-tider ("48 6", "48 7", "56 7", "56 8", alle onsdag). I praksis:
hovedkjøring 07:48 norsk vintertid og 08:48 sommertid, reserve 09:56 i begge.
Vakta gjør de overflødige tidene til ingenting. Regnet om med zoneinfo av
begge øktene uavhengig, med samme svar.
De TRE tingene Cowork pekte på er rettet, siden det ikke lenger finnes to
versjoner å divergere mellom:
1. Reservelisten var hardkodet i tre kopier, så en syvende pakke i
   requirements.txt ville manglet i reserven usett. Reserven leser nå
   pakkenavnene ut av fila med sed.
2. `||` ga ingen ::warning::, så bruk av reserven syntes bare i stegloggen.
   Steget heter nå «Avhengigheter, med reserve» og skriver ::warning::, som
   vises i kjøringens sammendrag.
3. Toppteksten sa «FORSLAG ... kopier ord for ord», misvisende når fila ER
   arbeidsflyten. Toppteksten er skrevet om, og kopieringsinstruksen er borte
   fordi den ikke lenger gjelder.
`notater/ukentlig_forslag.yml` er SLETTET. Den fantes bare fordi Claude Code
ikke kunne endre arbeidsflyten, og to versjoner av samme fil var den risikoen
Cowork med rett advarte mot. Historikken ligger i git.
Kontrollert før fila ble skrevet: gyldig YAML med PyYAML, samme fire jobber og
samme avhengighetskjede som før (vakt, kapitulasjon, priser, shipping), ingen
tabulatorer, tre reservesteg, ingen hardkodet pakkeliste igjen. Skallkoden
kontrollert med `bash -n` og tørrkjørt begge veier: når pip virker går steget
gjennom uten advarsel, når pip feiler kommer advarselen og reserven installerer
de seks pakkene lest ut av requirements.txt.
Filer: `.github/workflows/ukentlig.yml`, `notater/ukentlig_forslag.yml`
(slettet), `notater/OVERLEVERING.md`, `notater/2026-11-12_robusthet.md`.
For Cowork: patchen deres er ikke nødvendig lenger, og forslagsfila er borte.
Punkt 2, `CLAUDE.md`, står fortsatt igjen hos dere: Claude Code kan ikke endre
den. Teksten med BEGGE kulepunktene står i robusthetsnotatet; det andre, om at
dashbordets kilde er `dashbord/index.html` og ikke artifacten, kom til etter at
dere gjorde arbeidet, og det er det viktigste av de to.

### 12.11.2026 13:08, Claude Code

Advarselen om dashbordkilden lagt flere steder (Frodes bestilling). Den gamle
vanen, å lese artifacten først, var riktig til 12.11.2026 og er nå den eneste
måten arbeid kan gå tapt på: publiserer en økt fra den gamle artifacten,
overskrives arbeidet i `dashbord/`. Beskjeden sto bare i OVERLEVERING,
`dashbord/README.md`, Notion-siden og sikkerhetskopien, altså steder man leser
hvis man alt vet at man skal lete.
Nå står den også:
1. i blokken «Status nå» øverst i denne loggen, som leses først,
2. som en kommentar rett etter tittelen i `dashbord/index.html`, altså i den
   filen den som skal endre dashbordet uansett åpner,
3. i utskriften fra `dashbord/kontroller.py`, som kjøres rett før hver
   publisering, med spørsmålet «kjørte du git pull før du endret?»,
4. i `notater/2026-11-12_robusthet.md`, der CLAUDE.md-lappen til Cowork nå har
   to kulepunkt i stedet for ett. Det siste er det viktigste stedet, siden
   CLAUDE.md leses av hver økt ved oppstart og er det eneste stedet beskjeden
   garantert blir sett. Bare Cowork kan endre den filen.
Kommentaren står ETTER tittellinjen, fordi `kontroller.py` krever at filen
begynner med `<title>Syklusbordet</title>`; kontrollen går fortsatt gjennom.
Dashbordet republisert som v80, så den publiserte siden og kilden i repoet er
like, som er hele poenget med at repoet er kilden.
Filer: `dashbord/index.html`, `dashbord/kontroller.py`,
`notater/2026-11-12_robusthet.md`, `notater/LOGG.md`; dashbordet v80.
For Cowork: CLAUDE.md-lappen i robusthetsnotatet har nå to kulepunkt. Det
andre er det som hindrer at arbeid går tapt.

### 12.11.2026 13:00, Claude Code

Forslagsfila til arbeidsflyten gjort klar til kopiering (Frode har bedt Cowork
om de tre punktene, og ingenting er kommet inn ennå per dette innslaget).
Problemet var at `notater/ukentlig_forslag.yml`, som toppteksten sier skal
kopieres ord for ord, fortsatt hadde BARE TO cron-tider og ingen
reserveinstallasjon. Hadde Cowork fulgt prosedyren, ville de fått den gamle
versjonen. Fila har nå fire cron-tider ("48 6", "48 7", "56 7" og "56 8", alle
onsdag) og reserveinstallasjon i alle tre pip-stegene, og toppteksten forklarer
begge endringene og at vakta gjør de overflødige tidene til ingenting.
Effekten av de fire tidene står i fila: om vinteren går hovedkjøringen 07:48 i
stedet for 08:48, om sommeren 08:48 i stedet for 09:48. Begge er harmløse,
fordi alle kildene er forrige dags sluttkurser eller månedstall, og rutinen går
først 10:15.
`notater/2026-11-12_robusthet.md` er rettet: punkt 1 og 3 gjaldt samme fil og
er slått sammen til én kopieringsinstruks, og punkt 2 har nå den nøyaktige
CLAUDE.md-teksten klar til å limes inn, i stedet for en beskrivelse.
Kontrollert: fire cron-tider, tre pip-steg med reserve, ingen tabulatorer, og
name, on og jobs står.
Filer: `notater/ukentlig_forslag.yml`, `notater/2026-11-12_robusthet.md`.
For Cowork: kopier `notater/ukentlig_forslag.yml` til
`.github/workflows/ukentlig.yml` ord for ord. Ikke skriv cron-tidene selv.

### 12.11.2026 12:55, Claude Code

Fase 2 av Shadow-OOS bygget (Frodes bestilling): `shadow_utfall.py` regner de
modne utfallene og fyller `shadow/shadow_outcomes.csv`, som har stått tom med
bare overskrift siden 07.10.2026. Protokollen som bruker tallene er
`notater/champion_evaluering.md`. Modulen regner, den avgjør ingenting.
Ikke hashet av Championen, med vilje, så en feil her kan rettes uten å gjøre
Championen ugyldig. Ingen nettkall: alt regnes av snapshotene,
`logg/kurser_uke.csv` og `serier/priser_mnd.csv`. Bare tillegg via
`so.legg_til_rader`. Kalt fra `shadow_challenger.kjor` etter kontekstmodulene.
Avkastningen er totalavkastning i NOK med utbyttet reinvestert i papirets egen
valuta. Reinvestering fordi MSCI World måles med IWDA.L, som er akkumulerende,
og OSEBX er en totalavkastningsindeks; uten reinvestering ville papirene blitt
målt mot referanser som har utbyttet inne. Valutaen tas fra usd_per_enhet i
kursloggen, som også dekker GBp riktig uten deling på 100.
Filen får én rad per papir og én per segment, med klyngens id i portfolio_id.
Klyngens tall regnes og lagres IKKE: det er snittet av segmentradene og regnes
når protokollen leses, så det samme tallet ikke ligger to steder.
Tomme felt (NULL, aldri 0): factor_adjusted_return og de to
excursion-feltene, fordi de trenger referansens ukesti, altså over hundre
snapshotfiler per utfall; og de fire selskapshendelsene, som må leses for
hånd. max_drawdown regnes av ukeserien. outcome_status sier hvorfor et tall
mangler i stedet for at det gjettes: ok, delvis, avnotert, mangler_kurs,
ingen_kjopbare eller mangler_referanse.
PRESISERT I PROTOKOLLEN: formuleringen om klyngens vindu var tvetydig.
Den sa «fra den første signaldatoen i klyngen», men segmentene i en klynge kan
ha signaldatoer opptil 183 dager fra hverandre, så det finnes ikke ett felles
vindu. Hvert segment måles nå mot referansen over sitt eget vindu, og klyngen
er snittet av meravkastningene. Presiseringen er gjort før Championen har hatt
en eneste inngang, altså uten at noe utfall er kjent.
Sju nye tester i `test_shadow_oos.py`, med kjente tall der utbytte og valuta
er regnet for hånd: regnestykket, avnotert papir, at umodne horisonter ikke
skrives, idempotens, klynge uten kjøpbart papir, manglende referanse, og at
overskriften står og en feil ikke kaster. Hele suiten 23 av 23.
Modulen gir null rader i dag, som den skal: det finnes ingen innganger.
Filer: `shadow_utfall.py`, `test_shadow_oos.py`, `shadow_challenger.py`,
`notater/champion_evaluering.md`, `notater/OVERLEVERING.md`, `notater/LOGG.md`.
For Cowork: `shadow/shadow_outcomes.csv` skrives nå automatisk. Den rettes
aldri for hånd; en feil føres i `shadow/correction_log.csv` som før.

### 12.11.2026 12:42, Claude Code

Evalueringsprotokoll for Champion v1.1 skrevet (steg 2, Frodes bestilling):
`notater/champion_evaluering.md`. Forhåndsregistrert før første inngang, og
det er kontrollert at klokken ikke har begynt: `shadow/shadow_events.csv` har
åtte rader, alle `watch_*`, null `hypothetical_entry` og null modninger, og
`shadow/shadow_outcomes.csv` er tom.
Rammen ble endret av regnestykket underveis. Utkastet hadde «minst to av tre
klynger slår indeksen» som bestått-krav. Med en ensidig fortegnstest gir det
50 prosent falsk godkjenning for en verdiløs regel, så det kan ikke brukes.
Og selv ved seks klynger ville en virkelig god regel (vinner 70 % av
klyngene) feile kravet oftere enn den klarer det (42 % treff). Historisk takt
er én klynge per 1,9 år, så seks modne klynger er rundt tretten år etter
første inngang. Protokollen er derfor bygget som et FALSIFISERINGS-instrument:
forkastet etter fem modne klynger hvis medianen av meravkastningene er negativ
OG høyst én av fem slo MSCI World (treffer en god regel i bare 3,1 % av
tilfellene, en dårlig i 52,8 %). Varsel, ikke forkasting, etter tre klynger
med negativ median. Bestått-kravet står, men er flere tiår unna, og
«ikke forkastet» er uttrykkelig ikke det samme som bekreftet.
En observasjon er én MAKROKLYNGE, ikke én episode og ikke ett papir, fordi
råvarene flagger sammen: elleve inngangsmåneder 2011 til 2023 var bare seks
klynger. Papir- og segmenttall rapporteres beskrivende med den faste
setningen om at de ikke er uavhengige.
Kanttilfeller avgjort nå: klynge uten kjøpbart papir, C som stenger etter
inngang, papir som slutter å handles, uke merket code_changed, og klynge som
ikke har modnet. Primærkomparator er MSCI World, med OSEBX ved siden; valget
er begrunnet i protokollen, og å bytte i ettertid er ikke tillatt.
I tillegg en maskinerikontroll som KAN gjøres tidlig: ved første modne klynge
regnes avkastningen på nytt uavhengig av utfallsmodulen, og de to må stemme.
Protokollen kan ikke kjøres ennå: fase 2 mangler. Forslag til
`shadow_utfall.py` står i avsnitt 9, med krav om at den IKKE skal hashes av
Championen, og hvilke tester den bør ha. Den er ikke bygget.
Filer: `notater/champion_evaluering.md`, `notater/OVERLEVERING.md`,
`notater/LOGG.md`.
For Cowork: protokollen kan ikke pekes til fra `config/champion_v1_1.json`,
siden den filen aldri endres for hånd. Pekeren står i OVERLEVERING.

### 12.11.2026 11:53, Claude Code

Handovermappen og Notion-siden rettet etter steg 3. Dashbordets kilde ligger
nå i repoet, så tillegget 12.11 trenger ikke en frosset kopi av siden:
`sikkerhetskopi/2026-11-12/prompts.txt` og README peker nå til
`dashbord/index.html`, og kopiene `dashbord_v78_*` er beholdt og merket som
tilbakerulling til versjonen før dashbordet leste repoet. sha256 regnet på
nytt. Notion-siden «SB handover mappe» rettet på 16 punkter i to runder:
v79 overalt, den snudde regelen om dashbordkilden, de tre datakildene,
de tre nye modulene i ukeflyten, blokken «Status nå» i leserekkefølgen,
VVIX-funnet, og at bibliotekversjonene ikke er pinnet og hvorfor.
Kontrollert at den publiserte siden har omslaget én gang, tittel og
rotfarger, og at den leser repoets data.json; og at data.json faktisk
serveres fra raw.githubusercontent (832 kB, identisk med den lokale, CORS
åpen, ingen alu_tilbud).
Filer: `sikkerhetskopi/2026-11-12/`, `notater/LOGG.md`; Notion.
For Cowork: gjenoppretting publiserer nå `dashbord/index.html` fra repoet.

### 12.11.2026 11:49, Claude Code

Steg 1, 3 og 5 fra gjennomgangen gjennomført (Frodes bestilling: prioriter
robusthet, reduser muligheten for feil, se over at koden er konsistent).
Detaljene og begrunnelsene står i `notater/2026-11-12_robusthet.md`. Alt er
additivt: feiler noe nytt, oppfører bordet seg som før. Ingen av Championens
16 hashede filer er rørt, og ingenting er skrevet til `shadow/`.

STEG 1, miljøet. `miljo_logg.py` skriver en rad per uke og plattform til
`logg/miljo.csv` med versjonene som faktisk kjørte, og sier fra ved avvik mot
`config/miljo_kjent.json`. `requirements.txt` har fått øvre grenser ved neste
majorversjon. Eksakte pinner er IKKE lagt inn, med vilje: de gjør stille avvik
til hard feil, og `ukentlig.yml` har ingen reserveinstallasjon. Funn: flyten
kjørte pandas 3.1.1 den 11.11 mens kravet bare var 2.0, så den har alt krysset
en majorversjon uten at noen vet når. Frodes maskin og Actions er dessuten
ulike (pandas 3.0.6 mot 3.1.1), derfor en rad per plattform.

STEG 3, dashbordet leser repoet. `dashbord/bygg.py` setter sammen
`dashbord/data.json` av filene i repoet, med samme krav som rutinens punkt 3
og 6b til 6l, og med bevaringssperren fra punkt 5 mot FORRIGE data.json, slik
at sperren ikke forsvinner når databasen ikke lenger er hovedkilden.
`dashbord/index.html` er nå kilden til dashbordet; den leser data.json først,
databasen som reserve og de innbakte dataene som siste utvei, velger på
friskhet og ikke på hvem som svarer, og skriver hvilken kilde som ble brukt i
tabellen Datahelse. Tre sperrer holder IAI-tallene ute av det offentlige
repoet. `dashbord/kontroller.py` kjøres før publisering.
`dashbord/README.md` har rutinen. Dashbordet v79 publisert.
REGELEN OM DASHBORDKILDEN ER SNUDD: `git pull` først, ikke les artifacten.
Onsdagsrutinen er uendret og slås ikke av.

STEG 5, loggen. September og oktober flyttet til `notater/logg/2026-09.md` og
`2026-10.md`, ord for ord. `LOGG.md` er 25 kB mot 186 kB, med blokken
«Status nå» som oppdateres i samme commit som endringen. `ukerapport.py`
skriver `logg/uke/<uke>.md` hver uke, som TILLEGG til rutinens rapport, ikke
erstatning, og med `opprett` så reservekjøringen ikke kan skrive over.

Rekkefølge i ukeflyten: kontekstmodulene som før, deretter `miljo_logg`,
`dashbord/bygg` (må gå etter kontekstfilene) og `ukerapport` (sist).

KONTROLLERT. 13 tester av byggskriptets feilveier (avvisning, bevaring, for
få segmenter, alu-sperren, at kjor() ikke kaster). Loggflyttingen mot git: 166
innslag før, 166 etter, identisk mengde. Kjedetest: de tre nye modulene lastes
slik ukeflyten gjør det, skriver det de skal, og en ny kjøring skriver ikke
på nytt. Dashbordet prøvd i nettleserpanelet med gyldig data.json, uten fil,
med for få segmenter og med alu_tilbud: siden faller tilbake og sier det i
alle tre. Ingen feil i konsollen, ingenting bredere enn 390 piksler. Hele
testsuiten 16 av 16. Konsistenssjekk uten feil.

RETTET I GJENNOMGANGEN: påstanden om at `.gitignore` hadde slukt
`__pycache__/` var feil, den kom av at to filer ble lest sammenslått.
Filer: `miljo_logg.py`, `ukerapport.py`, `dashbord/` (bygg, kontroller, README,
index.html, data.json), `requirements.txt`, `config/miljo_kjent.json`,
`shadow_challenger.py`, `notater/logg/`, `notater/LOGG.md`,
`notater/OVERLEVERING.md`, `notater/2026-11-12_robusthet.md`,
`notater/2026-11-11_gjennomgang.md`; dashbordet v79.
For Cowork: tre ting står igjen hos dere, se notatet: reserveinstallasjon i
`ukentlig.yml` før pinnene kan strammes, `CLAUDE.md` om loggen og blokken
«Status nå», og de fire cron-tidene. Og VIKTIG: les ikke lenger artifacten
som kilde til dashbordet, bruk `dashbord/index.html` i repoet.

### 12.11.2026 11:17, Claude Code

Handovermappen oppdatert (Frodes bestilling). En gjenoppretting fra kopien
09.11 ville gitt dashbord v77 og gammel rutinetekst, så det som er endret er
lagt i et tillegg i stedet for at den daterte kopien røres:
`sikkerhetskopi/2026-11-12/` med dashbordet v78 (med og uten omslag),
onsdagsrutinens tekst slik den står etter 11.11, en `prompts.txt` med stiene
rettet, en README som sier hva som fortsatt hentes fra 09.11, og sha256 for
fem filer. Kontrollert at fila til publisering begynner med tittelen, ikke har
omslag, og inneholder de nye uro-cellene, og at den publiserte har omslaget
én gang.
I Notion: ny mappe «Tillegg 2026-11-12» på siden «SB handover mappe» med
prompts.txt, README.md, onsdagsrutine_prompt.txt og dashbordet v78 (fire
filer, alle lastet opp og kontrollert i mappen). Siden er skrevet om på 13
punkter: v78 overalt, nytt avsnitt om tillegget, uro-feltet under Skårene og i
dashbordavsnittet, rutinens punkt 6i, shadow-status 11.11 med 16 av 16 tester,
VVIX-funnet under Viktige funn, og tidssonefeilen under Fallgruver.
Ingen ny full sikkerhetskopi: databasen, minnet, de planlagte oppgavene og de
private dataene er uendret siden 09.11, og databasens marked/regime har med
vilje fortsatt forrige feltstruktur til første onsdagskjøring etter 11.11.
Filer: `sikkerhetskopi/2026-11-12/`, `notater/OVERLEVERING.md`; Notion.
For Cowork: gjenoppretting starter nå med prompts.txt i «Tillegg 2026-11-12».

### 12.11.2026 11:01, Claude Code

Rettet den tidsavhengige testen `test_no_future_data` (funnet 11.11, Frodes
bestilling). Den pinnet snapshotdatoen til 2026-10-07 og leste ferske data fra
repoet, så den brakk da skipssegmentene fikk last_obs 2026-11. Datoen utledes
nå fra dataene med den nye hjelpefunksjonen `_dato_med_alle_data`: første
onsdag på eller etter det ferskeste av første dag i nyeste observasjonsmåned i
`segments/` og nyeste kursdato i `logg/kurser_uke.csv`. I dag gir det
2026-11-11, altså shadow-uken 2026-W46. De andre testene pinner fortsatt
2026-10-07, som er riktig for dem: de måler reglene, og da skal datoen stå
fast. Testen leser nå snapshotet gjennom `so.periodenokkel` i stedet for et
hardkodet ukenavn, og krever at snapshotet ikke er tomt.
Asserten er ikke svekket. Kontrollert med tre prøver: med den utledede datoen
gir snapshotet 105 rader uten fremtidsdata; med 2026-10-07 feiler den fortsatt
på ship_vlcc, altså den gamle situasjonen; og et segment satt til last_obs
2027-01 blir fanget. Hele suiten: 16 av 16 består.
`test_shadow_oos.py` er ikke blant Championens 16 hashede filer, så dette
merkes ikke som kodeendring, og ingenting i `shadow/` er rørt.
Filer: `test_shadow_oos.py`.
For Cowork: testene består igjen, 16 av 16.

### 11.11.2026 14:30, Claude Code

Funn, ikke rettet: `test_shadow_oos.py` har fra i dag én feilende test,
`test_no_future_data`, på `champion_v1_1|2026-10-07|ship_vlcc|-`. Testen bygger
et syntetisk snapshot med datoen 2026-10-07 fra dagens data i repoet, og krever
at ingen observasjonsdato ligger etter snapshotdatoen. Denne ukens kjøring satte
`segments/ship_vlcc.json` til last_obs 2026-11 (den sto 2026-10 den 28.10 og
04.11), så november er nå etter 7. oktober og kravet brytes.
Dette er ikke en feil i Shadow-OOS og ikke forårsaket av dagens endring i
kontekst_regime.py: verken shadow_oos.py eller test_shadow_oos.py importerer
den modulen. Testen er tidsavhengig fordi snapshotdatoen er fast mens dataene
den leser er ferske, og den vil feile hver uke fra nå.
Den asserten er riktig i innhold og bør ikke svekkes. Rettingen bør enten låse
inndataene testen leser, eller utlede snapshotdatoen fra dataene i stedet for å
skrive 2026-10-07. `test_shadow_oos.py` er ikke blant Championens 16 hashede
filer, så en retting der merkes ikke som kodeendring. Frode avgjør.
Filer: ingen endret. `notater/LOGG.md`.
For Cowork: kjører du testene, er denne ene feilen ventet til noen retter
testen. De 15 andre består.

### 11.11.2026 14:28, Claude Code

Uro-feltet i regimepanelet delt i to (Frodes forslag, bygget). Nivå er
månedssnittet av VIX, volvariasjon månedssnittet av VVIX. Etter Frodes poeng
om at lang historikk betyr mindre for VIX enn for enkeltassets, «vol er vol»,
brukes ABSOLUTTE grenser og ikke persentil: 20 og 30 for nivå, 105 og 120 for
volvariasjon, runde tall valgt fra fordelingen på den felles perioden fra
2007. Det ga også 59 måneder mer dekning enn persentilforslaget, inkludert
finanskrisen og eurokrisen, siden en persentil måtte bygge opp 60 måneder
VVIX-historikk først. Fem ord med hysterese (opp straks, ned etter to måneder
under): rolig 50 %, urolig forventning, spent nivå, forhøyet og sjokk.
Symmetrisk varighetskrav ble forkastet fordi det leste tollsjokket april 2025
og mars 2026 som rolig. Papirkorrelasjonen er tatt ut av ordet, men vises.
Den rullende tiårspersentilen per ledd vises som tilleggstall. De gamle
feltene vix og vix_pct står igjen og brukes fortsatt i analogavstanden, så
analoglisten er uendret. Oktober 2026 leser rolig (nivå 16,9, volvariasjon
95,0).
Kontrollert: 15 logikktester lokalt (hysterese, de fem ordene, hel måned,
rullende persentil), modulen kjørt lokalt uten å skrive til repoet, og
dashbordet testet i nettleserpanelet for alle fem tilstander, for den gamle
feltstrukturen, og uten sidevis rulling ved 390 px. Ingen feil i konsollen.
Dashbordet v78 publisert. Boksen viser den gamle cellen hvis databasen har
forrige struktur, så den virker også til Actions skriver den nye regime.json
første gang (onsdag 18.11). Onsdagsrutinen er endret: punkt 6i krever nå
nivaa_grenser og volvar_grenser, og rapportlinjen for regime viser de to
leddene. Kontrollert byte for byte at bare prompten er endret; kjøringene i
dag (08:53, 10:15 og 13:19) er intakte, neste kjøring 18.11 kl. 10:15.
Filer: `kontekst_regime.py`, `notater/onsdagsrutine_prompt_2026-11-11.txt`,
`notater/OVERLEVERING.md`; dashbordet v78, rutinen.
For Cowork: Les siste versjon av dashbordet før du publiserer; regimeboksen
har nye celler i `visRegime` og en reserve for den gamle feltstrukturen.
Kopien av rutineteksten i `sikkerhetskopi/2026-11-09/` er utdatert.

### 11.11.2026 13:45, Claude Code

Forslag til nytt sjokkfelt i regimepanelet (Frodes forslag: feltet deles i to,
månedssnitt VIX som nivå og månedssnitt VVIX som volvariasjon, begge over
persentil 80 for forhøyet). Notatet
`notater/2026-11-11_regime_sjokk_forslag.md` har forslaget med målte tall.
Ingenting er bygget; `kontekst_regime.py` er uendret.
Fire ting måtte løses før skalaen kunne settes:
1. Lik terskel betyr ikke det samme på de to leddene. Med dagens voksende
   persentil ligger VVIX over 80 i 33,0 % av månedene og VIX i 10,6 %, så
   begge over 80 blir i praksis VIX alene. Rullende tiårsvindu for begge
   (som rolling_pct og Ar) gir 16,8 mot 29,6 %, og 22 av 179 måneder med
   begge over 80 mot 14 før.
2. Ordet flimrer: 39 skifter på 179 måneder uten varighetskrav. Symmetrisk
   krav om to måneder retter det, men leser tollsjokket april 2025 og mars
   2026 som rolig. Løsningen er inn med én gang, ut etter to måneder under:
   37 skifter, median periode tre måneder, ingen kjent sjokkmåned lest rolig.
3. VVIX har dagsdata fra 03.01.2007, så persentilen starter desember 2011 og
   204 måneder av VIX-historikken mangler volvariasjonsleddet. Feltet må vise
   ukjent før den datoen, og VVIX må holdes utenfor dims i analogavstanden,
   ellers faller 1998, 2001 og 2002 ut av analoglisten.
4. Papirkorrelasjonen må ut av ordet. max() over tre ledd står på nesten hele
   tiden. Den vises som eget tall til den er målt på samme måte.
Foreslått skala, fem ord: sjokk (begge over 95, 2,8 % av månedene), forhøyet
(begge over 80, 12,8 %), spent nivå (bare nivå, uroen er priset og stabil),
urolig forventning (bare volvariasjon, ofte før en bevegelse) og rolig
(57,0 %). De to enkeltleddene er ikke slått sammen, fordi de betyr motsatte
ting. Oktober 2026 leser rolig (nivå 44, volvariasjon 59).
Merk at feltet er kontekst: sonden sonde_kjor_vvix_sjokk viste at ingen av
målene skiller utfallene, og tersklene er valgt, ikke målt.
Filer: `notater/2026-11-11_regime_sjokk_forslag.md`, `notater/LOGG.md`.
For Cowork: ingenting å gjøre nå. Bygges forslaget, må onsdagsrutinens punkt
6i få de nye feltnavnene i kravene sine.

### 11.11.2026 13:35, Claude Code

Tidssonefeil funnet og rettet. `TZ=Europe/Oslo date` i Git Bash paa Frodes
maskin gir ikke norsk tid: Git Bash mangler tidssonebasen for Europe/Oslo og
faller tilbake til UTC (den svarer «GMT +0000»). Instruksen i OVERLEVERING om
aa hente klokkeslettet slik har derfor gitt innslag som ligger en time bak om
vinteren og to timer bak om sommeren. De fire innslagene fra i dag er rettet
mot commit-tidene (07:52 til 08:52, 08:00 til 09:00, 09:13 til 10:13, og
sondeinnslaget til 13:34). Eldre innslag er ikke gjennomgaatt; de kan ha
samme avvik.
Riktig kilde paa denne maskinen er Python, som har egen tidssonebase:
`py -c "import datetime as dt; from zoneinfo import ZoneInfo;
print(dt.datetime.now(ZoneInfo('Europe/Oslo')).strftime('%d.%m.%Y %H:%M'))"`.
Maskinens egen lokale klokke staar ogsaa riktig (+0100), saa `date` uten
TZ virker, men det er tilfeldig riktig og brekker hvis maskinen flyttes.
Sonden sonde_kjor_vvix_sjokk skrev «UTC» paa en lokal tid foer rettingen; den
skriver naa norsk tid fra zoneinfo.
Filer: `notater/OVERLEVERING.md`, `notater/LOGG.md`, `sonde_kjor_vvix_sjokk.py`.
For Cowork: bruk ikke `TZ=Europe/Oslo date` i Git Bash. Sjekk om CLAUDE.md
eller egne rutiner sier det samme, og rett det der ogsaa.

### 11.11.2026 13:34, Claude Code

Sonde sonde_kjor_vvix_sjokk (Frodes bestilling etter gjennomgangen 11.11):
kan sjokkleddet i regimepanelet bli bedre med månedssnitt av VVIX, eller med
spredningen i VIX innenfor måneden, enn med månedssnittet av VIX alene?
Kriteriene er de samme som i sonde_kjor_signal_vix_dxy_move, skrevet i toppen
før kjøring, avgjort på oppstart til 2014.
Ingen av målene holder. vix_snitt og vix_spredning feilet alle seks tester
(største forskjell 5,8 pp over 12 mnd for spredningen, p 0,249, og halvdelene
har ulikt fortegn). vix_snitt etter 2015 ser sterk ut (+62 pp over 12 mnd,
p 0,019), men halvdelene er +74 og -53, og perioden avgjør ikke; samme bilde
som sonden 03.11. vvix_snitt kan ikke avgjøres, som varslet før kjøring:
serien starter 2007, og nederste tredjedel har bare 5 signalmåneder.
Beskrivende funn: VVIX er tilgjengelig hos Yahoo med dagsdata fra 03.01.2007
(238 hele måneder). Persentilene korrelerer 0,55 (vix_snitt mot vvix), 0,56
(spredning mot vvix) og 0,30 (vix_snitt mot spredning), så de tre måler ulike
ting. Med terskelen 95 treffer VVIX i 18 måneder der VIX ikke gjør det, VIX
aldri alene, begge i to (mars og april 2020); VVIX ville altså overtatt
sjokkordet. 25 av 37 bunnsone-episoder kom i en måned der VIX-snittet selv
sto over 95, og VVIX sto i øverste tredjedel ved 11 av 13 innganger i
papirporteføljen, så målene skiller ikke mellom inngangene.
Konklusjon: kontekst_regime.py endres ikke. Skal VVIX inn, hører det hjemme
som et felt som vises uten å påvirke ordet, eller som en Challenger med egen
startdato.
Filer: `sonde_kjor_vvix_sjokk.py`, `sonder/sonde_kjor_vvix_sjokk.txt`,
`sonder/vvix_sjokk.csv`, `sonder_ferdige.txt`.
For Cowork: ingenting å gjøre. Regimepanelet er uendret.

### 11.11.2026 10:13, Claude Code

Notion-siden «SB handover mappe» oppdatert (Frodes bestilling): nytt avsnitt
«Gjennomgang 11. november 2026 og planlagte forbedringer» med hovedfunn, de
fem prioriterte stegene og de tre avgjørelsene for Frode, pluss pekere til
de to notatene i innledningen og under «Les først i repoet». Ingen ny
sikkerhetskopi; kopien 09.11 gjelder til stegene i promptfila er gjort.
OVERLEVERING har fått samme peker.
Filer: `notater/OVERLEVERING.md`, `notater/LOGG.md`; Notion.
For Cowork: ingenting å gjøre.

### 11.11.2026 09:00, Claude Code

Prompter for forbedringene fra gjennomgangen (Frodes bestilling):
`notater/2026-11-11_prompt_forbedringer.md`. Én prompt til Claude Code i
seks steg (lås bibliotekversjoner og miljølogg, evalueringsprotokoll for
Championen, dashbordet leser dashbord/data.json fra repoet med databasen som
reserve og dashbord/index.html som kilde, ukerapport fra Actions til
logg/uke/, rull loggen til notater/logg/, småting) og én til Cowork (fire
cron-tider i ukentlig.yml, CLAUDE.md etter at loggen er rullet, Fearnleys-
vilkårene). Tre avgjørelser for Frode står øverst i fila. Ingenting er
kjørt ennå.
Filer: `notater/2026-11-11_prompt_forbedringer.md`, `notater/LOGG.md`.
For Cowork: Cowork-prompten nederst i fila gjelder filer Cowork eier.

### 11.11.2026 08:52, Claude Code

Uavhengig gjennomgang av prosjektet (Frodes bestilling), lest fra Notion-siden
«SB handover mappe», loggen, overleveringen, koden, dataene og dashbordet v77.
Testene i test_shadow_oos.py kjørt lokalt: 16 av 16 besto. Notatet
`notater/2026-11-11_gjennomgang.md` har 13 punkter med alternativer og en
prioritert liste på fem: lås bibliotekversjoner og før dem i manifestet,
evalueringsprotokoll for Championen, dashbordet leser repoet direkte og
repoet blir kilde for dashbordkoden, alle fire cron-tidene i ukentlig.yml,
rull loggen og la Actions skrive ukerapporten til repoet. Ingen kode eller
data er endret.
Filer: `notater/2026-11-11_gjennomgang.md`, `notater/LOGG.md`.
For Cowork: punkt 6 (fire cron-tider i `.github/workflows/ukentlig.yml`) og
punkt 10 (Fearnleys-PDF-ene i et offentlig repo) gjelder filer Cowork eier.

### 09.11.2026 10:54, Claude Code

Overleveringsmappe i Notion (Frodes bestilling): siden «Syklusbordet:
prosjektbeskrivelse og sikkerhetskopi» heter nå «SB handover mappe» og er
skrevet om etter status 9.11 (dashbord v77, sju modeller i Shadow-OOS, steg
6l, handlingslisten, Sprott for uran, funnene fra sondene, fallgruver).
Ny sikkerhetskopi i mappen «Sikkerhetskopi 2026-11-09» (den tomme mappen
«Sikkerhetskopi 2026-11-04» er gitt nytt navn og fylt): 11 filer, kontrollert
lastet opp: prompts.txt, repoet i zip under 5 MB (kode, data, sonder del 1 og
2, arkiv del 1 og 2; 516 filer), databasen med marked/alu_tilbud (IAI) og
handel, rutiner med minne og planlagte oppgaver, data_privat og dashbordet
v77. I repoet: `sikkerhetskopi/2026-11-09/` med dashbordet v77 (med og uten
omslag), databasen uten alu_tilbud, rutinens tekst og innstillinger, minnet,
de planlagte oppgavene, README, prompts.txt og sha256 (50 filer).
Kopiene 23.10 og 09.10 står urørt.
Filer: `sikkerhetskopi/2026-11-09/`, `notater/OVERLEVERING.md`; Notion.
For Cowork: Gjenoppretting i ny konto starter med prompts.txt i Notion-siden
«SB handover mappe».

### 04.11.2026 12:50, Claude Code

Uranprisen i uran_futures_uke.csv falt bort igjen (kontekst_uran feilet i dag:
UX=F hos Yahoo har stått på 88,5 siden 22.10, kontrakten handles sjelden). Ny
hovedkilde i `kontekst_uran.py`: Sprott Physical Uranium Trust, spot =
markedsverdien av uranet delt på pund (sprott.com/api/FinancialData/v1/
BullionCalculatorData, samme kall som fondets egen side; ingen konto; CME ble
prøvd, men blokkerer og forbyr skraping). Sprott er en sammensatt spotpris
(TradeTech, UxC, Platts, Numerco), daglig. 04.11: Sprott 92,01 per 3.11,
Cameco 91,55 for oktober. Yahoo er reserve; den nyeste av de to brukes, Sprott
ved lik dato. Vakter: post nummer 4 i Sprott-dataene (som siden selv bruker),
20 til 300 USD per pund, minst 20 millioner pund, høyst 40 % fra forrige rad.
Fra 2026-11 er raden altså spot, ikke futures; kontrollen i uran_kilde.py
sammenligner med Camecos spot. Ukens rad 2026-11-01 lagt inn for hånd nå
(92,01); hullet 2026-10-25 fylles ikke.
Filer: `kontekst_uran.py`, `uran_futures_uke.csv`.
For Cowork: ingenting å gjøre.

### 03.11.2026 15:57, Claude Code

USD/NOK i makroregimer (Frodes bestilling: guide eller tidlig varsel for USD
mot NOK). Sonde sonde_kjor_usdnok_regime: ni varsler (uro, aksjefall,
oljefall, bred nedgang, dollartrend, egen trend, dyr dollar, rentefordel,
samlet) mot endringen i USD/NOK neste 3, 6 og 12 mnd, avgjort på 1993 til
2014. Ingen holdt. Nærmest: oljefall (+1,6 pp over 3 mnd, p 0,055) og
dollartrend (+1,5 pp, p 0,076), men begge snudde etter 2015. Beskrivende
tillegg sonde_kjor_usdnok_samtidig (kjørt etter at regimesonden var lest):
dollaren beveger seg SAMTIDIG med krakk, ikke før (korrelasjon -0,38 mot
S&P 500 per måned; i de 22 månedene med S&P under -7 % steg USD/NOK 3,7 % i
snitt; 2008-10 +13,8 %, 2020-03 +10,4 %, 2022-09 +8,8 %). 12 av 13 flagg i
papirporteføljen kom med USD/NOK i persentil 87 eller høyere mot siste ti år;
over 24 mnd falt USD/NOK i median 0,8 %, men 10 til 17 % etter 2020-flaggene.
Dashbordet v77: USD/NOK som siste rad i korrelasjonsmatrisen, fra
marked/dollar (usdnok.serie), regnet som -100 x log(kurs) så den går samme
vei som A. Ingen ny datakilde, rutinen er uendret.
Filer: sonde_kjor_usdnok_regime.py, sonde_kjor_usdnok_samtidig.py,
sonder/sonde_kjor_usdnok_regime.txt, sonder/sonde_kjor_usdnok_samtidig.txt,
sonder/usdnok_regime.csv, sonder_ferdige.txt, notater/OVERLEVERING.md.
For Cowork: les siste versjon av dashbordet før publisering (renderKorr og
visDollar er endret).

### 03.11.2026 15:51, Claude Code

Sonde sonde_kjor_halv_gevinst (Frodes bestilling, beskrivende): selg
halvparten etter 6 mnd hvis gevinsten er minst 25 % (H1), eller uansett (H2),
resten holdt til 24 mnd, den solgte delen i MSCI World. 13 episoder, NOK.
H1 ikke bedre: solgt i 5 episoder (aluminium 2015 og 2020, Brent, WTI, kull
2020), dårligere i alle fem, aldri bedre; snitt +129 mot +191 % for H0. H2
ikke bedre: median +61 mot +105 %, bedre i 3 av 13 (de svakeste), verste
episode +7 mot -3 %. Grensene 15 og 40 % ga det samme. Salgsregelen (24 mnd)
står. Første kjøring manglet tre episoder fordi Yahoo ikke svarte for
papirene; kjørt på nytt med alle 13.
Filer: sonde_kjor_halv_gevinst.py, sonder/sonde_kjor_halv_gevinst.txt,
sonder/halv_gevinst.csv, sonder_ferdige.txt.
For Cowork: ingenting å gjøre.

### 03.11.2026 14:02, Claude Code

Sonde sonde_kjor_holdetid_nok (Frodes bestilling, beskrivende): inngang ved
bunnsone og salg etter 3, 6, 9, 12 og 24 mnd i NOK, samme 13 episoder og
papirer som papirporteføljen i kontekst_handel.py. Median papirer mot MSCI
World: 3 mnd +2,7 mot +7,7 %, 6 mnd +20 mot +7,5 %, 9 mnd +13 mot +7,9 %,
12 mnd +36 mot +16 %, 24 mnd +105 mot +32 %. Slo world i 8, 8, 7, 7 og 10 av
13. Uten 2020 lå papirene under world på 3 til 12 mnd (median -1 til -11 %)
og over bare på 24 mnd (+57 mot +24 %). Porteføljen (20 % per posisjon) ga
17 til 21 % i året med kort holdetid mot 31 % med 24 mnd. Salgsregelen (24 mnd)
endres ikke. Papirene er valgt i 2026, så alle tallene er skjeve i deres favør.
Filer: sonde_kjor_holdetid_nok.py, sonder/sonde_kjor_holdetid_nok.txt,
sonder/holdetid_nok.csv, sonder_ferdige.txt.
For Cowork: ingenting å gjøre.

### 03.11.2026 13:20, Claude Code

Sonde sonde_kjor_signal_vix_dxy_move (Frodes bestilling): gir bunnsonen ulik
avkastning etter nivået på VIX, DXY og MOVE når signalet kommer? Utfall er
råvarens realpris, øverste mot nederste tredjedel (punkt i tid). Holder ikke
for noen. Før 2015: VIX ingen forskjell (+8,9 mot +11,9 % over 12 mnd); høy
DXY svakere over 6 og 12 mnd (-1,3 mot +3,8 % over 6 mnd, samme fortegn i
begge halvdelene, p 0,14). Etter 2015 var høy VIX mye bedre (+77 mot +15 %
over 12 mnd, mest 2020), avgjør ikke. MOVE (fra 2002) bare beskrivende: høy
MOVE bedre (+50 mot +37 % over 12 mnd), p 0,55. Papirporteføljens 13
posisjoner med nivåene ved inngang er listet. Merk: DXY fra Yahoo går fra
1971, ikke 1988 som skrevet før kjøring; avgjort på 1974 til 2014, og
toppteksten er rettet. Ingenting endret i dashbordet.
Filer: sonde_kjor_signal_vix_dxy_move.py, sonder/sonde_kjor_signal_vix_dxy_move.txt,
sonder/signal_vix_dxy_move.csv, sonder_ferdige.txt.
For Cowork: ingenting å gjøre.

### 03.11.2026 13:05, Claude Code

Handlingsliste og papirportefølje (Frodes bestilling, punkt 1 og 3 i
traderforslagene, med evidensgrad etter punkt 8). Ny kontekstmodul
`kontekst_handel.py`, kalt sist fra `shadow_challenger.kjor` (etter
kontekst_miners), skriver `handel.json`:
- liste: alle segmenter, de med et signal som står først, så etter avstand til
  Championens bunnsone (det som mangler på A rå pluss A detrendet til 80), med
  hva som mangler, trend, D og port C. Signalene: Championens bunnsone,
  oppsikt og d95, og Challengernes bunnsone eller watch fra siste snapshot.
- evidens: sterk (holdt og ikke motsagt), middels (holdt én gang, nær, eller
  sterk bare etter 2015), svak (holdt ikke eller ikke testet). Bunnsone, bred
  nedgang og BEGGE er middels; resten svak; ingen er sterk.
- live: innganger fra Shadow-OOS (bottom_zone_enter som ny episode), tom nå.
- portefolje: Championens regel spilt av fra segmentenes månedsserie, 20 % per
  åpen posisjon (høyst fem), resten i MSCI World, NOK, fra 2013-03 (OSEBX). Gir
  31 % i året mot 15 % for MSCI World, men papirene er dagens, valgt med
  kjennskap til årene; teksten sier det.
Dashbordet v76: boksen Handlingsliste øverst. marked/handel skrevet for hånd
nå (versjon 1). Rutinen har nytt steg 6l og en rapportlinje (kontrollert at
bare prompten er endret).
Filer: `kontekst_handel.py`, `handel.json`, `shadow_challenger.py`,
`notater/OVERLEVERING.md`.
For Cowork: Les siste versjon av dashbordet før du publiserer; boksen ligger
i `<section id="handel">` og funksjonen `visHandel`.

### 03.11.2026 12:53, Claude Code

Sonde sonde_kjor_raavarefond (Frodes bestilling, punkt 4 i
traderforslagene): fond på råvaren selv mot papirene når bunnsonen står,
2006 til 2026. Fond: USO, BNO, UNG, GLD og WisdomTree-ETC for kobber,
aluminium, nikkel, sink og kakao, U-UN.TO for uran. Holder ikke: 12 episoder
fra 6 råvarer; fondet slo papirene i 1 av 12 over 12 mnd (median -43 pp) og
0 av 12 over 24 mnd, og lå under SPY. Rullekostnaden spiste det meste:
spot +32 %, fond +16 % i median over 12 mnd; Henry Hub (UNG) tapte i alle
fem episodene selv når spot steg, og USO og BNO mistet 60 til 90 pp i 2020.
Verste punkt underveis var -30 % for fondet mot -8 % for papirene. Papirene
er valgt i 2026 på data fra 2016, så de er favorisert, men forskjellen er for
stor til å forklares av det. ETC og amerikanske ETF er uansett ikke lov på
IKZ. Ingenting endret i dashbordet.
Filer: sonde_kjor_raavarefond.py, sonder/sonde_kjor_raavarefond.txt,
sonder/raavarefond.csv, sonder_ferdige.txt.
For Cowork: ingenting å gjøre.

### 03.11.2026 12:47, Claude Code

Sonde sonde_kjor_verdi_trend_kurve (Frodes bestilling, punkt 5 i
traderforslagene, og om regimet påvirker avkastningen ved signal). Utfall er
realprisen til råvaren selv, 1965 til 2014 avgjør. Ingenting holdt, men:
bunnsonen (A rå og detrendet 80) ga +6,2 % mot -1,5 % over 12 mnd, p 0,024
(tverrsnitt p under 0,001), positiv i begge halvdelene, 49 episoder fra 16
råvarer; klarte krav a til c og strøk bare på Benjamini-Hochberg. Etter 2015
+30 %. Trend (billig og stigende mot billig og fallende) tilførte ingenting
(+6,2 mot +6,2 % over 12 mnd). Tverrsnitt verdi og trend og terminkurven
(WTI og Henry Hub, 3 og 7 episoder) holdt ikke. Regime: bred nedgang og uro
(VIX) endret ikke avkastningen ved signal før 2015; etter 2015 var uro mye
bedre (+77 mot +10 % over 12 mnd), avgjør ikke. Bred nedgang gjentar ikke
+33 mot -3 % fra sonde_kjor_regime_flagg (annet mål: makroklynger og
papirer). Ingenting endret i dashbordet.
Filer: sonde_kjor_verdi_trend_kurve.py, sonder/sonde_kjor_verdi_trend_kurve.txt,
sonder/verdi_trend_kurve.csv, sonder_ferdige.txt.
For Cowork: ingenting å gjøre.

