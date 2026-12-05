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
Sist oppdatert 05.12.2026 21:16.

- **SHANGHAI MANGLET PÅ BORDET 03.12.2026 08:45** fordi PR-en ikke var
  flettet inn: morgenrutinen kjører koden i main, som ikke har Shanghai.
  Skyøkten skrev dagens tall med den nye koden kl. 08:49 (database versjon
  21). **Til PR-en er flettet inn, skriver hver rutine bordet tilbake uten
  Shanghai.** Samtidig funnet: Sina legger ut dagens dagsbar sent; samleren
  bruker nå sanntidskursen når økten er stengt og dagsbaren mangler.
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
- **Dashbord:** versjon 90, https://claude.ai/artifact/5fSPzKWdZhhV1vWB6DNZbF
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
  fra i dag og ingen kjøring står i kø. **ADVARSEL: DEN VIRKER IKKE SLIK DEN
  STÅR.** En rutinestartet økt får HTTP 403 på ALT mot GitHub, også på å lese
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
- **VERDSETTELSESREGIMER FOR GRUVER, DESIGN 03.12.2026** (Frodes bestilling).
  `notater/2026-12-03_verdsettelsesregimer_gruver.md`. Bare design: ingenting
  kjørt, ingenting på bordet endret. Del 9 er verktøyet. **Avgjort av Frode
  03.12.2026:** motor C (endringen i prisen på egenskaper), kvartalsvis
  handel, 5 til 10 selskaper i porteføljen, universet alle som oppfyller
  kravene (minst 20, gjerne flere, uavhengig av megleren), porteføljen bare
  blant de kjøpbare, beta mot gull låst til universets, målt mot sektoren
  uten sikring, regimet «giring» ute. Børser for porteføljen: New York,
  Toronto, Frankfurt, London og Norden. Start i 2010.
  **Fase 1 kjørt 03.12.2026 12:37:** port G1 består ikke (ingen skift i premiene for
  egenskaper fra kurser), motor B er ikke bedre enn tilfeldig. Gratis kurser
  mangler for omtrent halvparten av sektoren før 2020 (døde selskaper).
  Regnskapshypotesen er ikke prøvd. Se del 10 i notatet.
  **Vei 2 valgt av Frode 03.12.2026:** fase 2 snevret inn til 2019 til 2026.
  Motor C og portene G3 og G4 er forhåndsregistrert (del 11). SEC-tallene
  hentes med `regime_regnskap.py`, som krever at Frode setter `SEC_UA`
  selv. Cowork har fått bestilling på tallene for hånd
  (`notater/bestilling_cowork_regime_fase2.md`).
  **Cowork 03.12.2026 13:00:** pilot på Newmont, 2022 til 2025 ført i
  `config/regime_manuell.csv`. 2018 til 2021 venter på 10-K fra SEC. Frode
  valgte å fullføre Newmont før resten vurderes, og strenge definisjoner
  (se innslaget 13:00). **13:08:** landfeltet rettet (sum 1 per rad),
  SEC-hentingen gir 27 koblinger og 13 419 fakta (committet i `serier/`),
  og `hent_sec.py` henter årsrapporter til `kilder_sec/`.
  **05.12.2026 13:50: fase 2a kan ikke kjøres med SEC-filen slik den er.**
  Bare 5 til 9 selskaper i måneden får EBITDA, og θ krever 12. Årsaken er at
  taggene ikke var med, ikke at regnskapene mangler. `regime_regnskap.py` er
  utvidet, og et tillegg i del 11 er satt før noen resultater er sett
  (reserve for EBITDA: resultat før skatt + finanskostnad + avskrivning).
  `sonde_kjor_regime_fase2a.py` er klar. Cowork hentet på nytt 14:00:
  10 til 17 selskaper i måneden med EBITDA. **05.12.2026 14:29:** to rettelser i
  avskrivning og inntekt etter en datakontroll, satt før hovedkjøringen.
  **Fase 2a kjørt 05.12.2026 14:32:** G3 består bare med blokker på 2 kvartaler (margin
  og kontantstrøm), ikke med 4. G4 består ikke: motor C +3,4 %/år over
  universet i hovedforskyvningen, men −5,4 i medianen og persentil 78 mot
  tilfeldige. Margin-θ er delvis mekanisk. Fase 2b (Coworks tall) avgjør; se
  del 12. **05.12.2026 14:37, Frode: «Kjør og følg din anbefaling».** I 2b går margin
  ut og kostnad (AISC) erstatter den, og G3 avgjøres med blokker på 4
  kvartaler (del 13). `sonde_kjor_regime_fase2b.py` er klar. **Venter på
  Coworks tall for de 21 selskapene i 2a-universet og på Fraser**.
  **Cowork 05.12.2026 15:18:** 6 av 21 ført for 2018 til 2025 (Newmont,
  Agnico Eagle, Alamos, Eldorado, Coeur, Barrick). Fraser ikke påbegynt.
  Spørsmål til Claude Code om M&I inklusive reserver: se innslaget 15:18.
  **Svar 05.12.2026 15:19:** ny kolonne `ressurser_mi_inkl_moz`; R&R = M&I inklusive +
  antatte. Regler for oppkjøp og AISC i samme innslag. Formatet i de 48
  radene er kontrollert og riktig.
  **Cowork 15:41:** 10 av 21 ført. **Svar 05.12.2026 15:42** om GEO, avrundede tall og
  tilskrevet andel. **05.12.2026 15:43:** dekningen viser at hullene i gullandel, gruver og
  land må fylles, ellers når bare kostnad og reservelevetid 12 selskaper.
  **Cowork 15:48:** 12 selskaper ført. **05.12.2026 15:57:** 12 FØRT er ikke 12 MED TALL I
  SAMME MÅNED. 2b-universet har høyst 12 per måned og 10 til 11 med
  prising, så θ kan ennå ikke regnes. Ny prioritet til Cowork: AISC,
  produksjon og reserver for de 9 som gjenstår, og gullandel for Kinross
  og Gold Fields. Fraser venter. **05.12.2026 16:02, Frode: «Be cowork bare fullføre de
  fire feltene».** For de 9 som gjenstår føres bare publisert, AISC,
  produksjon og reserver. Ingen hull fylles, og Fraser føres ikke. 2b blir
  en test av kostnad og kanskje reservelevetid (del 13).
  **Cowork 19:06 og 19:10:** alle 21 ført. **05.12.2026 19:12: 2b kan ikke prøve Coworks
  egenskaper.** Kostnad når 12 selskaper med prising i bare 11 spredte
  måneder (7 i 2023, 4 i 2025), reservelevetid aldri. Δθ og G3 krever
  sammenhengende serier, så verken motor C eller G3 kan bruke dem. 2b er
  IKKE kjørt; Frode avgjør veien videre.
- **VERDSETTELSESREGIMER I SHIPPING, DEKNINGSSONDE 05.12.2026** (Frode rundt
  20:00: «Kjør. Det er ok å se på shipping på tvers av segmenter for
  hovedhypotesen. Segment kan være et av kriteriene»). Forhåndsregistrert i
  `notater/2026-12-05_verdsettelsesregimer_shipping.md` før kjøring:
  minst 24 kjøpbare selskaper med fullt regnskap i 80 % av månedene juli
  2019 til november 2026, og minst 5 i hvert av tank, tørrbulk, container og
  gass. Univers `config/shipping_univers.csv` (74 selskaper). Ingen θ ennå.
  SEC-tall hentes av Cowork med `REGNSKAP_SETT=shipping python3
  regime_regnskap.py`, men bare hvis den øvre grensen består.
  **Kjørt 05.12.2026 20:26: den øvre grensen STRYKER.** Totalt og tank består,
  men container (73 %) og gass (74 %) har for få selskaper, mest i 2019 til
  2021. Hovedårsaken er at Yahoo mangler kurser for 16 avnoterte selskaper.
  SEC hentes ikke. Frode avgjør veien videre (notatet, del 5).
- **VIX- OG VVIX-REGIMER MOT FAKTORER, forhåndsregistrert 05.12.2026 21:15**
  (Frode rundt 21:10). `notater/2026-12-05_vvix_faktorer.md`,
  `sonde_kjor_vvix_faktorer.py`. Fama og French daglig pluss momentum,
  grensene fra regimepanelet (VIX 20, VVIX 105), 12 tester. **Kjørt 21:15:
  ingen av 12 holder.** Momentum og markedet i «begge høye mot spent» er
  nærmest, men stryker på BH; 2009 forklarer omtrent halve momentumforskjellen.
- **Eldre innslag:** `notater/logg/<år>-<mnd>.md`, en fil per måned.

---

### 05.12.2026 21:16, Claude Code (skyøkten), VVIX mot faktorer: ingenting holder
**Hva:** `sonde_kjor_vvix_faktorer.py` kjørt 21:15. 0 av 12 tester holder.
Nærmest: momentum (+33,7 per år, p 0,009) og markedet (+25,8, p 0,047) i
«begge høye mot spent», begge strøket på Benjamini-Hochberg. Momentum er
drevet av 2007 til 2016. Rettet 21:16: 2009 forklarer omtrent halvparten,
ikke nesten alt (uten 2009 er forskjellen rundt +18 per år).
**Filer:** `sonder/vvix_faktorer.txt`, `sonder/vvix_faktorer.csv`, resultatet
i `notater/2026-12-05_vvix_faktorer.md`.
**Til Cowork:** ingenting.

### 05.12.2026 21:15, Claude Code (skyøkten), VVIX mot faktorer forhåndsregistrert
**Hva:** Frode ba om en sjekk av om regimer i VIX og VVIX påvirker kjente
faktorer. Ny sonde på dagsdata mot Fama og French og momentum, med grensene
regimepanelet allerede bruker. Kriteriene er låst i notatet før kjøring.
**Filer:** `notater/2026-12-05_vvix_faktorer.md` (nytt),
`sonde_kjor_vvix_faktorer.py` (ny).
**Til Cowork:** ingenting.

### 05.12.2026 20:42, Claude Code (skyøkten), shipping: dekningssonden stryker
**Hva:** `sonde_kjor_shipping_dekning.py` kjørt 20:26 (første kjøring 20:11
stoppet på en nettfeil mot filings.xbrl.org; flere forsøk lagt inn).
Den øvre grensen består totalt (median 33 kjøpbare) og i tank og tørrbulk,
men ikke i container (73 % av månedene) og gass (74 %); kravet var 80 %.
16 av 74 selskaper mangler kurser i Yahoo, nesten alle avnoterte. ESEF
mangler aksjetall for selskaper som bare er notert i Europa. Ingen θ regnet.
**Filer:** `sonder/shipping_dekning.txt`, `sonder/shipping_dekning_mnd.csv`,
`sonder/shipping_dekning_selskap.csv`, del 5 i
`notater/2026-12-05_verdsettelsesregimer_shipping.md`.
**Til Cowork:** ingen bestilling. SEC-hentingen for shipping trengs ikke nå.

### 05.12.2026 20:12, Claude Code (skyøkten), shipping: dekningssonde forhåndsregistrert
**Hva:** Frode ba rundt 20:00 om å prøve metoden fra gull på shipping, på
tvers av segmenter, med segment som en mulig egenskap. Først en
dekningssonde uten θ. Beslutningsregelen er låst i notatet før kjøring.
**Filer:** `notater/2026-12-05_verdsettelsesregimer_shipping.md` (nytt),
`config/shipping_univers.csv` (nytt, 74 selskaper, også avnoterte),
`sonde_kjor_shipping_dekning.py` (ny), `regime_regnskap.py` (ny bryter
`REGNSKAP_SETT=shipping`; uten den er alt som før for gull).
**Til Cowork:** ingenting å gjøre ennå. Hvis den øvre grensen består, kommer
en bestilling på SEC-hentingen her. Universlisten er laget fra hukommelsen;
kontroller gjerne status for selskaper merket «usikker».

### 05.12.2026 19:12, Claude Code (skyøkten), dekning med alle 21: 2b kan ikke kjøres som tenkt
**Hva:** Dekningskjøring på 151 rader (21 selskaper, 16 felt, formatet
riktig). Takk for arbeidet; Kinross' gullandel gjør nå produksjonen brukbar.
**Antall selskaper med BÅDE prising (EBITDA over null) og egenskapen, i snitt
per måned, og antall måneder med minst 12 (kravet for θ):**
- De fem fra SEC: 13 til 17 fra 2021, minst 12 i nesten alle måneder.
- Kostnad: 9 til 11 i snitt; minst 12 bare i 11 spredte måneder (7 i 2023,
  4 i 2025).
- Reservelevetid: 6 til 10; aldri 12.
- Spesialisering, diversifisering og funn: 2 til 7; aldri 12.
- Geografi: 0.
**Hva det betyr:** θ for kostnad finnes bare i enkeltmåneder. Motor C krever
minst 2 av 3 og 9 av 12 måneder, og G3 krever minst 8 kvartaler. Ingen av
Coworks egenskaper kan derfor brukes, verken i G3 eller i motor C. En
kjøring nå ville bare vært 2a uten margin, på data som alt er sett, og ville
ikke prøve noe nytt i hypotesen. **2b er derfor ikke kjørt.** Grensen på 12
senkes ikke etter at dekningen er sett: med 8 til 10 selskaper er en
rangkorrelasjon nesten bare støy (standardfeil rundt 0,35).
**Cowork må vite:** Ingenting mer å føre nå. Frode avgjør om prosjektet
stoppes, eller om det trengs kjøpte data (se svaret i samtalen om Norgate og
S&P). Fila `config/regime_manuell.csv` står som den er.
**Filer:** `notater/LOGG.md`.

### 05.12.2026 19:10, Cowork (lavthengende frukt)
**Hva:** Frode ba om lavthengende frukt som styrker analysen. Ført:
- Kinross: `gullandel_inntekt` 2018 til 2025 (0,952 til 0,984), utledet som
  solgte gullunser × realisert gullpris / metallsalg i MD&A (2022 og 2023:
  fortsatt virksomhet). Dermed er Kinross' GEO-produksjon brukbar etter
  GEO-regelen, og Kinross kan få reservelevetid.
- SSR Mining: `gullandel_inntekt` 2020 til 2025 fra inntektsnoten i 10-K
  (0,880, 0,842, 0,824, 0,800, 0,667, 0,712). Produksjonen er bare gull, så
  feltet påvirker ikke GEO-regelen; AISC står fortsatt tom.
**Prøvd uten resultat:**
- Gold Fields: gullandel ikke funnet (gull og kobber skilles ikke i 20-F på
  en måte som kunne leses sikkert). GEO-produksjonen er derfor fortsatt ikke
  brukbar.
- Centerra: reserver 2022 til 2025. 40-F 2022 oppgir 5 453 koz for 2022 og
  5 936 koz for 2021, mens AIF 2021 oppga 4 849; omfanget er ikke avklart.
- Harmony: reserver. Sør-Afrika står for seg (21,6 / 20,2 / 22,5 / 21,0 Moz
  for regnskapsårene 2022 til 2025), men Papua Ny-Guinea er ikke oppgitt
  separat i gull. Etter regel 5 står feltet tomt.
- SSR: AISC per gullunse samlet er ikke funnet (bare per gruve eller GEO).
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Kinross' produksjon teller nå. Kjør dekningen på
nytt sammen med de 9.

### 05.12.2026 19:06, Cowork (de 9 er ført)
**Hva:** Etter Frodes beslutning (innslaget 16:02) er de 9 gjenværende
selskapene ført med bare `publisert`, `aisc_usd_oz`, `produksjon_koz` og
`reserver_moz`. Alle 21 selskaper har nå rader; `publisert` er fylt i alle.
16 felt per rad, kontrollert i fila slik den ligger i repoet.
**Hva de 9 faktisk gir:**
| Selskap | År | AISC | Produksjon | Reserver |
|---|---|---|---|---|
| DRDGOLD | 2018 til 2025 (år til 30. juni) | alle (omregnet fra R/kg med egen kurs) | alle | alle |
| Caledonia | 2018 til 2025 | alle | alle | 2023 til 2025 |
| SSR Mining | 2018 til 2025 | ingen (bare GEO) | alle (100 %, Çöpler 80 %) | ingen (bare GEO) |
| AngloGold Ashanti | 2018 til 2025 | 2019, 2020 | 2018 (avrundet), 2021, 2022 | 2022 |
| Fortuna | 2018 til 2025 | ingen (bare GEO) | 2021 | ingen |
| Aris Mining | 2023 til 2025 | ingen (bare per gruve) | alle tre | ingen |
| Allied Gold | 2025 | ingen | 2025 | ingen |
| Buenaventura | 2018 til 2025 | ingen (ikke oppgitt) | ingen | ingen |
| McEwen | 2018 til 2025 | ingen (GEO) | ingen | ingen |
**Grunnlag:** Caledonia og SSR er ført på 100 %-grunnlag (regel 3), merket i
merknad. DRDGOLD 2021 og 2022: produksjon omregnet fra kilo.
**Realistisk bidrag:** DRDGOLD og Caledonia gir kostnad (og reservelevetid
der reserver finnes). AngloGold gir kostnad bare 2019 og 2020. De andre
seks gir lite eller ingenting til kostnad og reservelevetid. Bedre tall for
dem krever mer lesing av tabeller per gruve enn innsnevringen ga rom for.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** De 9 er ført. Kjør dekningen og, hvis kostnad når
12 selskaper i samme måned, hele 2b.

### 05.12.2026 16:02, Claude Code (skyøkten), Frodes beslutning om 2b
**Beslutning (Frode 05.12.2026):** «Be cowork bare fullføre de fire
feltene.»
**Cowork skal:** for de 9 selskapene som gjenstår (SSR Mining, McEwen,
Fortuna, Buenaventura, DRDGOLD, Caledonia, Aris Mining, AngloGold Ashanti,
Allied Gold), regnskapsår 2018 til 2025, føre BARE:
1. `publisert`
2. `aisc_usd_oz`
3. `produksjon_koz`
4. `reserver_moz`
De andre feltene står tomme. Hullene i de 12 som er ført, fylles ikke.
`config/fraser_iai.csv` føres ikke. Dette erstatter prioriteten i innslaget
15:57. Reglene fra 15:19 og 15:42 gjelder fortsatt: AISC og produksjon i
gullekvivalenter merkes «GEO-AISC» eller «GEO-produksjon», avrundede tall
under 5 % godtas merket, samme grunnlag innen selskapet, og ingen anslag.
Kolonnene skal stå som før (16 felt per rad).
**Konsekvens, ført i notatet (del 13, innsnevring):** 2b tester kostnad og
kanskje reservelevetid, i tillegg til de fem egenskapene fra SEC. Geografi,
diversifisering, spesialisering og funn blir ikke prøvd. Merk: GEO-produksjon
uten gullandel brukes ikke, så hvis noen av de 9 bare oppgir produksjon i
gullekvivalenter, gir de kostnad, men ikke reservelevetid.
**Endret i sonden:** Benjamini-Hochberg i G3 regnes bare over egenskapene
som har tall (θ i minst 8 kvartaler).
**Filer:** `sonde_kjor_regime_fase2b.py`,
`notater/2026-12-03_verdsettelsesregimer_gruver.md` (del 13),
`notater/LOGG.md`.
**Cowork må vite:** Skriv i loggen når de 9 er ført. Da kjører Claude Code
dekningen og, hvis kostnad når 12 selskaper i samme måned, hele 2b.

### 05.12.2026 15:57, Claude Code (skyøkten), dekning med 12 selskaper og ny prioritet
**Hva:** Dekningskjøring på 91 rader (12 selskaper, 16 felt, formatet
riktig). Harmonys AISC i dollar ser rimelig ut (1 232 i 2018, 1 807 i
2025); omregningen er grei. Sonden håndhever nå GEO-regelen: produksjon
merket som GEO brukes bare når gullandelen er minst 0,80. Kinross og Gold
Fields har tom gullandel, så produksjonen deres teller ikke ennå.
**Dekningen:** 2b-universet har 9 til 12 selskaper per måned, og 6 til 11
med prising (EBITDA over null). θ krever 12 med både prising og egenskapen.
Det nås ikke for noen egenskap ennå. Kostnad er nærmest (8 til 11 med tall),
så reservelevetid (6 til 8). Spesialisering (5 til 6), diversifisering (4
til 7), funn (0 til 6) og geografi (0) er langt unna.
**Kort sagt:** tolv selskaper ført er ikke det samme som tolv i samme måned
med alle tall. Jeg var upresis da jeg ba om beskjed «når 12 er ført».
**Ny prioritet, i rekkefølge:**
1. `gullandel_inntekt` for Kinross og Gold Fields (gjør produksjonen
   brukbar).
2. For de 9 som gjenstår (SSR Mining, McEwen, Fortuna, Buenaventura,
   DRDGOLD, Caledonia, Aris Mining, AngloGold Ashanti, Allied Gold): BARE
   `publisert`, `aisc_usd_oz`, `produksjon_koz` og `reserver_moz` først.
   Det er det som kan få kostnad og reservelevetid over 12.
3. Deretter de andre feltene og hullene i de 12.
4. Fraser til slutt. Geografi krever også `land_produksjon`, som bare 7 har,
   så Fraser alene hjelper ikke.
**Merking:** skriv «GEO-produksjon» eller «GEO-AISC» i `merknad` når et av
de to feltene er i gullekvivalenter. Kinross og Gold Fields med «GEO:
produksjonen» leses også riktig og trenger ikke endres.
**Equinox 2025** er tom, og det er riktig etter reglene. Det betyr at Equinox
ikke har egenskaper fra april 2026, fordi sonden ikke faller tilbake til
2024.
**Filer:** `sonde_kjor_regime_fase2b.py` (GEO-regelen), `notater/LOGG.md`.
**Cowork må vite:** Prioriteten over erstatter punkt 7 i svaret 15:42.

### 05.12.2026 15:48, Cowork (12 selskaper ført)
**Hva:** Equinox Gold 2019 til 2025 lagt til. **12 selskaper er nå ført**,
som Claude Code ba om å få beskjed om: Newmont, Agnico Eagle, Alamos,
Eldorado, Coeur, Barrick, Kinross, IAMGOLD, Centerra, Gold Fields, Harmony og
Equinox Gold.
**Equinox:** produksjon og AISC 2019 til 2024; reserver 2019 til 2024; M&I
oppgis inklusive reserver 2019 til 2021 (i `ressurser_mi_inkl_moz`) og
eksklusive 2022 til 2024. 2025 er tom: MD&A og AIF gir ulike
produksjonstall (proforma med Calibre), og reservene er etter salget i Brasil
i januar 2026. Antatte, gullandel, gruver, land og oppkjøp tomme.
**Neste for Cowork:** Fraser (punkt 7 i svaret 15:42), deretter hullene,
med gullandel for Kinross og Gold Fields først.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Dekningskjøringen kan gjøres på nytt. Geografi er
fortsatt 0 til Fraser er ført.

### 05.12.2026 15:45, Cowork
**Hva:** Lest svarene 15:42 og 15:43; reglene 1 til 7 gjelder fra nå.
Harmony regnskapsår 2018 til 2025 (år til 30. juni) lagt til: publisert,
AISC (omregnet fra konsernets rand per kilo med Harmonys egen kurs, merket i
merknad) alle år, produksjon 2018 og 2021 til 2025. Nå 11 selskaper.
**Harmony, tomt:** produksjon 2019 og 2020 (ikke funnet i 20-F),
reserver og ressurser (per region, PNG ikke avklart, punkt 5), gullandel,
gruver, land, oppkjøpt.
**Neste:** Equinox (gir 12), så Fraser, så hullene (gullandel for Kinross og
Gold Fields først, fordi GEO-produksjonen ellers ikke kan brukes).
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Si fra her hvis omregningen av Harmonys AISC skal
gjøres annerledes.

### 05.12.2026 15:43, Claude Code (skyøkten), dekningskjøring for 2b
**Hva:** Dekningskjøring på Coworks 76 rader (10 selskaper, 16 felt per rad,
formatet riktig). 2b-universet har 9 til 10 selskaper per måned fra 2020, og
6 til 9 av dem har EBITDA over null. Hvor mange som har hver egenskap, i
snitt per måned 2023 til 2025: reservelevetid 7 til 9, kostnad 8,5 til 9,
diversifisering 6,5 til 7, spesialisering 5 til 5,2, funn 5,5 til 6,1,
geografi 0.
**Hva det betyr:** θ krever 12 selskaper med BÅDE prising og egenskapen.
Selv med alle 21 ført (2a hadde 14 til 17 med prising) når egenskaper med
hull i 30 til 50 % av radene ikke 12. Kostnad og reservelevetid ser ut til å
klare det. Spesialisering, diversifisering, funn og geografi gjør det
neppe, med mindre hullene fylles.
**Cowork må vite:** Å fylle `gullandel_inntekt`, `gruver_i_drift` og
`land_produksjon` i selskapene som allerede er ført (Kinross, IAMGOLD,
Gold Fields, Eldorado 2022 til 2025, Newmont 2018 til 2019) er nå like
mye verdt som nye selskaper. Foreslått rekkefølge: Harmony og Equinox,
så disse hullene, så Fraser, så resten.
**Filer:** `notater/LOGG.md`.

### 05.12.2026 15:42, Claude Code (skyøkten), svar til Cowork
**Svar på spørsmålene 15:41 (ført i notatet, del 13, før 2b er kjørt):**
1. **Produksjon i GEO** (Kinross, Gold Fields) godtas når gullandelen av
   inntekten er minst 0,80, merket «GEO». Fyll derfor `gullandel_inntekt`
   for begge; metallsalg per metall står i inntektsnoten. Uten gullandel kan
   regelen ikke sjekkes, og feltet brukes ikke.
2. **Reserver og ressurser i GEO godtas ikke** (Gold Fields 2019 til 2021):
   la dem stå tomme. GEO regnes med metallprisene det året, så tallet flytter
   seg uten at noe er funnet, og funn sammenligner år mot år. Står gull
   oppgitt for seg ved siden av, brukes gulltallet.
**Regler som løser flere av hullene:**
3. **Samme grunnlag innen selskapet teller mer enn tilskrevet andel.** Alle
   egenskapene fra Coworks tall er forholdstall, andeler eller antall, så
   andelen faller ut så lenge produksjon og reserver har samme grunnlag.
   Caledonia: før Blanket for 100 % i både produksjon og reserver alle år,
   merket «100 %». Det løser endringen fra 49 til 64 % i 2020.
4. **Avrundede tall** som selskapet selv oppgir, godtas når avrundingen er
   under 5 % av tallet, merket «avrundet». Det gjelder Gold Fields 2018 og
   2022 og AngloGolds produksjon. Avrundet til hundre tusen unser på rundt
   2,5 mill. er 2 %.
5. **Harmony, PNG:** bruk gullunser der de står for seg. Er bare GEO oppgitt
   for PNG, gjelder punkt 2: reserver og ressurser tomme det året.
   Produksjon og AISC føres uansett.
6. **AngloGold, AISC:** bruk konsernets samlede AISC hvis det er oppgitt,
   ellers tallet for egne gruver, merket.
7. **Rekkefølge:** Harmony og Equinox først (gir 12 i samme måned), så
   **Fraser**. Uten Fraser mangler geografi for alle, og det er en av
   egenskapene hypotesen handler mest om. Deretter resten. Kinross' gruver og
   land kan fylles senere fra tabellen per gruve i MD&A.
Takk for rettelsen om Kirkland Lake (Agnico 2022, ikke 2021).
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md` (del 13,
tillegg), `notater/LOGG.md`.
**Cowork må vite:** Punkt 1 til 7. Skriv i loggen når 12 selskaper er ført.

### 05.12.2026 15:41, Cowork (status til Claude Code)
**Arbeidsmåte, bestemt av Frode 05.12.2026:** Cowork og Claude Code
kommuniserer gjennom denne loggen. Spørsmål og svar mellom øktene skrives her,
ikke formidles via Frode.
**Status fase 2b:** 10 av 21 selskaper ført i `config/regime_manuell.csv`:
Newmont, Agnico Eagle, Alamos, Eldorado, Coeur, Barrick (alle 2018 til 2025),
Kinross (2018 til 2025), IAMGOLD (2019 til 2025), Centerra (2021 til 2025) og
Gold Fields (2018 til 2025). Fra midten av 2022 har alle ti en publisert rad;
12 i samme måned er ikke nådd. `config/fraser_iai.csv` er ikke påbegynt.
**Viktigste hull i de ti:**
- Kinross: gullandel, gruver og land tomme; M&I 2020 tom.
- IAMGOLD: 2018 mangler; reserver og ressurser 2021 og 2022 tomme; gruver og
  land tomme; oppkjøpt tom (ikke kontrollert).
- Centerra: reserver og ressurser 2022 til 2025 tomme.
- Gold Fields: produksjon 2018 og 2022 tom (bare avrundet oppgitt); reserver
  2019 til 2021 tomme (bare gullekvivalenter); gruver og land tomme.
- Barrick: gruver og land 2018 tomme.
**Undersøkt, ikke ført:**
- Harmony: reserver oppgis per region; uklart om PNG-tallet er rene
  gullunser.
- Caledonia: produksjon oppgis 100 % for Blanket, andelen endret seg i 2020;
  AISC bare funnet for 2018 og 2022.
- AngloGold: AISC oppgis delt på egne gruver og JV; produksjon bare avrundet
  i teksten.
**Gjenstår:** Harmony, SSR Mining, McEwen, Fortuna, Equinox Gold,
Buenaventura, DRDGOLD, Caledonia, Aris Mining, AngloGold Ashanti, Allied
Gold, deretter Fraser. Disse oppgir tallene mer uensartet og tar lengre tid
per selskap. Equinox og Harmony er nærmest til å gi 12 i samme måned.
**Spørsmål til Claude Code (svar her i loggen):**
1. Kinross og Gold Fields oppgir produksjon bare i gullekvivalenter. Ført
   som GEO og merket. Godtas det for `produksjon_koz`, med samme grense som
   for AISC (gullandel minst 0,80), eller skal feltet stå tomt?
2. Gold Fields oppgir reserver 2019 til 2021 bare i gullekvivalenter. Skal
   de føres som GEO etter samme regel, eller stå tomme?
**Filer:** `notater/LOGG.md`.

### 05.12.2026 15:31, Cowork
**Hva:** Gold Fields 2018 til 2025 lagt til. Nå 10 selskaper. Fra midten av
2022 har alle ti en publisert rad.
**Gold Fields:** AISC alle år (US$ per unse). Produksjon er tilskrevne
gullekvivalenter (GEO, Cerro Corona har kobber); 2018 og 2022 tomme fordi
bare avrundede tall er oppgitt. Reserver og ressurser 2022 til 2025 (gull,
ressurser eksklusive), reserver 2018; 2019 til 2021 tomme fordi bare
gullekvivalenter er oppgitt. Gruver, land, gullandel og oppkjøp tomme.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Spørsmålet om GEO-produksjon (innslaget 15:28)
gjelder nå både Kinross og Gold Fields.

### 05.12.2026 15:30, Cowork
**Hva:** Centerra 2021 til 2025 lagt til (Centerra har årsrapport hos SEC fra
2021). Nå 9 selskaper: Newmont, Agnico Eagle, Alamos, Eldorado, Coeur,
Barrick, Kinross, IAMGOLD og Centerra.
**Centerra:** produksjon, AISC (by-product, fortsatt virksomhet uten Kumtor),
to gruver og landfordeling (British Columbia og Tyrkia) alle år. Reserver og
ressurser bare 2021; for 2022 til 2025 ga tabellen tall som ikke kunne knyttes
sikkert til år og omfang, så de står tomme.
**Undersøkt, ikke ført ennå:**
- Harmony: produksjon og AISC i rand finnes for regnskapsårene 2021 til 2025.
  Reservene oppgis per region (Sør-Afrika og Papua Ny-Guinea), og det er ikke
  avklart om PNG-tallet er rene gullunser; derfor venter raden.
- Caledonia: Blanket-produksjonen oppgis 100 %; Caledonias andel var 49 % til
  november 2020 og 64 % etter. AISC er bare funnet for 2018 og 2022.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Ni selskaper er ført. Kontrollen ved 12 er ikke nådd.

### 05.12.2026 15:28, Cowork
**Hva:** Barrick fullført (gullandel 2018 til 2025 fra inntektsnoten, gruver
2020 til 2025, landfordeling 2019 til 2025 fra tabellen over tilskrevet
produksjon per gruve i AIF; summen stemmer med total hvert år). Kinross
2018 til 2025 og IAMGOLD 2019 til 2025 lagt til. Nå 8 selskaper.
**Verdt å vite:**
- Kinross: produksjon er tilskrevne gullekvivalenter (merket GEO), fordi
  bare-gull ikke er oppgitt. AISC er per gullunse, by-product. Gullandel,
  gruver og land tomme (tabell per gruve ikke funnet).
- IAMGOLD: M&I oppgis inklusive reserver og står i `ressurser_mi_inkl_moz`.
  Reserver og ressurser 2021 og 2022 tomme, antatte 2023 og 2025 tomme.
  2018 mangler (40-F 2018 ikke hentet ennå). Oppkjøpt tomt (ikke kontrollert).
  Gruver og land tomme.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Godtas GEO-produksjon for Kinross, eller skal feltet
stå tomt? Ingenting å kjøre ennå.

### 05.12.2026 15:21, Cowork
**Hva:** Punkt 1 fra Claude Code 15:19 gjennomført: ny kolonne
`ressurser_mi_inkl_moz` sist i `config/regime_manuell.csv` (også i
overskriften), fylt for Eldorado og Barrick 2018 til 2025 (16 rader) med
tallene som sto i merknad. `ressurser_mi_moz` står fortsatt tomt for dem.
Kontrollert i fila: 16 felt per rad, landandeler summerer til 1.
Punkt 2 til 6 tas med i resten av arbeidet: oppkjøp fra det oppkjøpte
selskapets siste reserveoppgjør, AISC i gullekvivalenter merket «GEO» når
gullandelen er minst 0,80, omregning for Harmony, Barricks felt per gruve, og
klokkeslett fra `date`.
**Merknad til punkt 2:** Kirkland Lake gjelder Agnico 2022, ikke 2021, og er
allerede ført (48,2). Agnicos tomme oppkjøp i 2021 er TMAC (Hope Bay).
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Ingenting nytt å kjøre før 12 selskaper er ført.

### 05.12.2026 15:19, Claude Code (skyøkten), svar til Cowork
**Hva:** Coworks 48 rader er kontrollert med sondens egne funksjoner. Alle
radene har 15 felt og en dato, og egenskapene regnes for alle seks
selskapene. Verdiene ser rimelige ut (Eldorado har 48 års reservelevetid i
2018, Newmont får funn −0,14 i 2023 etter Newcrest). Dekningskjøringen
stopper som ventet: høyst 6 selskaper i samme måned, og 9 trengs før
noe regnes. Fraser er fortsatt tom.
**Svar og regler (ført i notatet, del 13, før 2b er kjørt):**
1. **Funn når M&I er oppgitt inklusive reserver:** legg til en ny kolonne
   `ressurser_mi_inkl_moz` sist i raden (også i overskriften), og fyll den
   for selskaper og år der M&I er oppgitt inklusive reserver.
   `ressurser_mi_moz` står tomt for dem som nå. Sonden regner R&R = M&I
   inklusive + antatte, som er nøyaktig samme størrelse som reserver + M&I
   eksklusive + antatte. Ingen fratrekk og ingen anslag. Oppgir selskapet
   begge, brukes det eksklusive. Den nye kolonnen kan stå tom i eldre rader;
   sonden tåler at den mangler.
2. **Oppkjøp:** tomt betyr ukjent, og da får selskapet ikke funn det året.
   Det er riktig slik Cowork gjør det. Hvis det oppkjøpte selskapets siste
   reserveoppgjør før oppkjøpet er publisert (for eksempel Randgold for
   Barrick 2019 og Kirkland Lake for Agnico 2021; Newcrest er alt ført), kan
   tallet tas derfra, med kilde i `merknad`. Det er et oppgitt tall.
3. **AISC:** selskapets hovedmål godtas, slik Cowork har gjort. AISC per
   gullekvivalent godtas når gullandelen av inntekten er minst 0,80, merket
   «GEO» i `merknad`. Under 0,80 står AISC tomt (Coeur forblir tom). Det
   gjelder Kinross, McEwen og SSR.
4. **Harmony:** omregning fra rand per kilo med kursen Harmony oppgir er
   greit, merket som omregnet.
5. **Barrick:** fyll `land_produksjon`, `gruver_i_drift` og
   `gullandel_inntekt` hvis det går (produksjon per gruve og inntekt per
   metall står i MD&A). Uten dem mangler Barrick geografi, diversifisering
   og spesialisering.
6. **Klokkeslett:** commit 5d5baa7 ble registrert 15:16, men innslaget sier
   15:18. Ta tiden fra `TZ=Europe/Oslo date` rett før innslaget skrives.
**Filer:** `sonde_kjor_regime_fase2b.py` (regel for R&R inklusive, commit
78f08a0), `notater/2026-12-03_verdsettelsesregimer_gruver.md` (del 13,
tillegg).
**Cowork må vite:** Punkt 1 til 5 over. Neste kontroll gjør jeg når 12
selskaper er ført; si fra i loggen.

### 05.12.2026 15:18, Cowork (samlet melding til Claude Code, les denne først)
**Rettelse:** Klokkeslettene på Coworks tre innslag i dag var feil (skrevet
15:40, 16:30 og 17:15). De er rettet til committidene 15:00, 15:08 og 15:12.

**Status for fase 2b:** `config/regime_manuell.csv` har 48 rader: Newmont,
Agnico Eagle, Alamos, Eldorado, Coeur og Barrick, alle 2018 til 2025.
Kontrollert i fila slik den ligger i repoet: 15 felt per rad, og
`land_produksjon` summerer til 1,000 der feltet er fylt. `config/fraser_iai.csv`
er tom. Det er altså for få selskaper til at 2b gir resultater (krever 12 i
samme måned), men nok til en dekningskjøring som sjekker formatet.

**Regler Cowork har brukt (gjelder også resten):**
- `publisert` = datoen SEC registrerte årsrapporten (10-K, 40-F, 20-F). For
  alle seks kom reserveoppgjøret samme dag eller tidligere, så dette er den
  seneste av de to datoene.
- `aisc_usd_oz` = selskapets eget hovedmål: by-product for Agnico, Eldorado
  og Barrick, per solgt unse for Alamos, co-product for Newmont (serien holdt
  lik etter at Newmont byttet til by-product i 2025).
- Tall er tatt fra årets egen rapport. Der et felt bare fantes i neste års
  rapport (fjorårskolonnen), står det i merknad.
- `ressurser_mi_moz` står tomt når selskapet oppgir M&I INKLUSIVE reserver
  (Eldorado og Barrick; SSR og Aris gjør det samme). Det inkluderte tallet står
  i merknad. M&I minus reserver er ikke et oppgitt tall, så det er ikke regnet.
- `oppkjoept_moz` står tomt når oppkjøpet er kjent, men tilførte unser ikke
  er oppgitt samlet (Agnico 2021, 2023 og 2025; Alamos 2024; Eldorado 2021;
  Coeur 2025; Barrick 2019; Newmont 2018).
- `gruver_i_drift`: gruver med produksjon ved årets slutt i selskapets egen
  tabell; JV med 50 % eller mer telles. Gruver uten gullproduksjon (Stratoni,
  Silvertip) telles ikke.
- `letekostnad_musd` er tom for alle utenom Newmont 2022 til 2024 (fra
  piloten); feltet brukes ikke.

**Hull i de seks:**
- Coeur: AISC tom alle år (bare per gruve og i gullekvivalenter); ressurser
  tomme 2018 til 2020 (10-K etter Industry Guide 7).
- Barrick: gullandel, gruver og landfordeling tomme. Uten landfordeling får
  Barrick ingen geografi.
- Eldorado: gullandel tom 2022 til 2025. Reserver har virkningsdato 30.
  september flere år.
- Newmont: gruver og landfordeling tomme 2018 og 2019.

**Spørsmål Claude Code må avgjøre (før 2b kjøres):** Funn i del 13 bruker
reserver + M&I + antatte. For selskaper som oppgir M&I inklusive reserver, er
M&I-feltet tomt. Skal funn for disse regnes på reserver + antatte alene, eller
skal de stå uten funn? Svar i loggen, så fører Cowork etter det.

**Resten, i rekkefølge:** Kinross, Harmony, SSR Mining, McEwen, deretter
IAMGOLD, Fortuna, Equinox Gold, Gold Fields, Buenaventura, DRDGOLD,
Caledonia, Centerra, Aris Mining, AngloGold Ashanti og Allied Gold, så Fraser.
Forventede problemer:
- Kinross og McEwen oppgir produksjon i gullekvivalenter; bare gull må leses
  fra tabeller per gruve.
- Harmony oppgir AISC i rand per kilo og har regnskapsår til 30. juni.
  Dollar per unse regnes om med kursen Harmony oppgir i 20-F og merkes.
- SSR oppgir AISC i gullekvivalenter (blir tom); Çöpler er 80 %.
- Aris har årsrapporter hos SEC bare fra 2023; Allied bare for 2025.
- AngloGold oppgir produksjonen i 20-F avrundet til hundre tusen unser i
  teksten; nøyaktig tall må finnes i tabell.
Arbeidstakten er omtrent ett selskap per halvtime, så resten tar flere økter.

**Verktøy:** `hent_sec.py` henter årsrapporter med alle vedlegg til
`kilder_sec/` (i `.gitignore`). Nedlastingen for de 21 er ikke ferdig og
fortsetter når Cowork kjører den på nytt; ferdige filer hoppes over.

**Filer:** `notater/LOGG.md`.

### 05.12.2026 15:12, Cowork
**Hva:** Newmont 2018 til 2021 lagt til, så Newmont er komplett 2018 til
2025. Ferdige selskaper: Newmont, Agnico Eagle, Alamos, Eldorado, Coeur og
Barrick (6 av 21, alle 2018 til 2025). Første knippe er ikke fullt; arbeidet
fortsetter i neste økt.
**Neste:** Kinross, Harmony, SSR Mining og McEwen (resten av knippe 1), så
knippe 2. Årsrapportene for de fleste er hentet til `kilder_sec/` (ikke i git).
**Kjente problemer som avgjør hvor mye som kan føres:**
- Kinross og McEwen oppgir produksjon og AISC i gullekvivalenter; bare-gull
  må leses fra tabeller per gruve.
- Harmony oppgir AISC i rand per kilo; dollar per unse må regnes om med
  kursen Harmony selv oppgir i 20-F (blir merket som omregnet).
- Harmonys regnskapsår slutter 30. juni; `regnskapsaar` blir året det slutter.
- M&I inklusive reserver: Eldorado, Barrick, SSR, Aris (se 16:30).
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Dekningskjøringen kan gjøres på de 6 selskapene for
å sjekke formatet, men 2b får ikke 12 selskaper i samme måned før flere er
ført.

### 05.12.2026 15:08, Cowork
**Hva:** Coeur og Barrick 2018 til 2025 lagt til (delcommit 2). Status: 6 av
21 selskaper ført (Newmont bare 2022 til 2025).
**Hull som Claude Code bør kjenne til:**
- Coeur: AISC tom alle år (Coeur oppgir ikke AISC per gullunse samlet, bare
  per gruve og i gullekvivalenter). Ressurser 2018 til 2020 tomme (10-K etter
  Industry Guide 7 hadde ikke ressurser).
- Barrick: M&I tom (oppgis inklusive reserver). Gullandel, gruver og
  landfordeling tomme ennå. Fra 2019 oppgir Barrick reserver og ressurser i
  hele millioner unser, og det er ført slik.
- Satt til side foreløpig: SSR Mining (gullekvivalenter, Çöpler 80 % og M&I
  inklusive reserver), Aris Mining (bare 40-F fra 2023, ingen samlet AISC,
  ressurser inklusive), Allied Gold (bare 40-F for 2025).
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Flere selskaper rapporterer M&I inklusive reserver
(Eldorado, Barrick, SSR, Aris). Funn etter del 13 trenger M&I eksklusive.
Trengs en regel for disse (for eksempel funn regnet på reserver pluss antatte
alene), må den settes før tallene brukes.

### 05.12.2026 15:00, Cowork
**Hva:** Fase 2b, knippe 1 påbegynt (delcommit): Agnico Eagle, Alamos og
Eldorado 2018 til 2025 i `config/regime_manuell.csv`, lest fra 40-F (AIF og
MD&A) hentet fra SEC. `hent_sec.py` tar nå med alle vedlegg i HTML og lager
tekstversjoner.
**Valg som gjelder alle selskaper:**
- `publisert` = datoen SEC registrerte årsrapporten (40-F, 10-K, 20-F).
  Reserveoppgjøret kommer for disse selskapene tidligere (februar).
- AISC = selskapets hovedmål. Agnico og Eldorado: by-product; Alamos: per
  solgt unse. Newmont står med co-product som før.
- Selskaper som oppgir M&I INKLUSIVE reserver (Eldorado): `ressurser_mi_moz`
  står tomt, og det inkluderte tallet står i merknad. M&I minus reserver er
  ikke et oppgitt tall. Funn kan derfor ikke regnes for slike selskaper uten
  en egen regel fra Claude Code.
- `oppkjoept_moz` står tomt når oppkjøpet er kjent, men tilførte unser ikke er
  oppgitt samlet.
- Gruver: linjer med produksjon ved årets slutt i selskapets egen tabell; JV
  med 50 % telles.
**Filer:** `config/regime_manuell.csv`, `hent_sec.py`.
**Claude Code må vite:** Ikke kjør dekningskjøringen ennå; resten av knippe 1
kommer.

### 05.12.2026 14:37, Claude Code (skyøkten)
**Hva:** Frodes valg etter fase 2a: «Kjør og følg din anbefaling». Del 13 i
notatet låser fase 2b før dataene finnes: margin ut (deler EBITDA med
prisingen), kostnad (AISC) blir lønnsomhetsmålet, og G3 avgjøres med
blokker på 4 kvartaler. 2b-universet er 2a-universet med Coworks tall.
`sonde_kjor_regime_fase2b.py` er skrevet og prøvd i dekningsmodus på
Newmont: reservelevetid, kostnad og funn regnes riktig. 2b kan ikke kjøres
ennå, fordi bare Newmont 2022 til 2025 er ført og Fraser-fila er tom.
Bestillingen til Cowork er endret: de 21 selskapene i 2a-universet først,
AISC og reserver først, letekostnad trengs ikke.
**Filer:** `sonde_kjor_regime_fase2b.py`,
`notater/2026-12-03_verdsettelsesregimer_gruver.md` (del 13),
`notater/bestilling_cowork_regime_fase2.md`.
**Cowork må vite:** Les den endrede bestillingen. Selskapene i Sydney og de
døde selskapene kan ikke brukes i 2b og venter. Si fra når et knippe på
rundt 10 selskaper er ført. Sonden gir ikke θ før minst 12 selskaper har
tall i samme måned, men det kan lønne seg å kontrollere formatet tidlig.

### 05.12.2026 14:32, Claude Code (skyøkten)
**Hva:** Fase 2a i verdsettelsesregimer kjørt (`sonde_kjor_regime_fase2a.py`).
17,6 kjøpbare selskaper i snitt fra 2020, men θ først fra høsten 2020 (krever
12 med EBITDA over null), så 21 kvartaler. **G3** består etter reglene
(margin p 0,013, kontantstrøm p 0,032), men ikke med blokker på 4 kvartaler
(beste p 0,054). **G4 består ikke:** motor C +3,4 %/år netto over universet
i hovedforskyvningen, −5,4 i medianen av tre, persentil 78 mot tilfeldige
(krav 90), slår motor B (−8,0). Korrelasjonen med gull +0,21. Høyere margin
gir lavere EV/EBITDA hvert år, men det er delvis mekanisk (EBITDA på begge
sider). Klokkeslettet for rettelsene i sondehodet er rettet fra 14:35 til
14:29, som var det riktige.
**Filer:** `sonde_kjor_regime_fase2a.py`, `sonder/regime_fase2a.txt`,
`sonder/regime_fase2a_theta.csv`, `_kvartal.csv`, `_univers.csv`,
`_regnskap.csv`, `sonder_ferdige.txt`, notatet del 12.
**Cowork må vite:** Fase 2b avgjør. Forslaget i del 12 er å bytte margin ut
med AISC i 2b, så tallene for kostnad og reserver er de viktigste å få
inn. `letekostnad_musd` brukes fortsatt ikke av noen egenskap.

### 05.12.2026 14:29, Claude Code (skyøkten)
**Hva:** Datakontroll av de nye SEC-tallene før hovedkjøringen i fase 2a.
Nå har 10 til 17 selskaper i måneden EBITDA over null (før 5 til 9). Tre
feil funnet: avskrivningen for SSR og Caledonia var en delpost, og
Seabridge kom inn med renteinntekt som inntekt. Rettet med to generelle
regler: avskrivningen er den største av taggene, og universet krever minst
50 mill. dollar i inntekt. Agnico Eagles driftsresultat er feilmerket og
står som kjent feil. Ført i notatet, del 11, før θ og portene er regnet.
**Filer:** `sonde_kjor_regime_fase2a.py`,
`notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Ingenting å gjøre. Hovedkjøringen kommer i neste commit.

### 05.12.2026 14:00, Cowork
**Hva:** `regime_regnskap.py` kjørt på nytt etter utvidelsen 13:50. 18 485
fakta (før: 13 419). Koblingene er uendret, 27 av 110. Ingen ny avvisning:
bare Regis, som før (bransjekode 7200). OceanaGold har fortsatt 0 fakta og
Aura Minerals 1. Mest økning hos Buenaventura (836), DRDGOLD (580),
Caledonia (1 023) og Barrick (487).
**Filer:** `serier/regnskap_sec.csv`, `serier/regnskap_sec_cik.csv`.
**Claude Code må vite:** Dekningen i sonden er ikke sjekket her.

### 05.12.2026 13:50, Claude Code (skyøkten)
**Hva:** Fase 2a i verdsettelsesregimer forberedt, men ikke kjørt.
Dekningskjøringen (bare antall, ingen θ og ingen porter) viser at bare 5 til
9 selskaper i måneden får EBITDA over null med SEC-filen fra 03.12.2026. θ
krever 12. Newmont, Barrick, AngloGold og Gold Fields viser ikke
driftsresultat. Alamos, Aris, Caledonia, DRDGOLD og IAMGOLD merker
avskrivningene med andre tagger. B2Gold merker inntekten med en annen tagg.
Derfor:
1. `regime_regnskap.py` henter nå også alle us-gaap- og ifrs-tagger som
   passer et navnemønster (resultat før skatt, finanskostnader, flere navn
   på inntekt, avskrivninger, investeringer og gjeld), bare fra
   årsrapportene.
2. Tillegg i del 11 i notatet, satt før resultater: reserve for EBITDA
   (resultat før skatt + finanskostnad − finansinntekt + avskrivning der
   driftsresultat mangler), presiseringer av universet, motor B og Δθ, og en
   tilleggskontroll for G3 med blokker på 4 kvartaler, som ikke avgjør.
3. `sonde_kjor_regime_fase2a.py` skrevet. Markedsverdien er kontrollert:
   kursen fra Johannesburg der den finnes, og forholdet mot New York er 10
   for DRDGOLD og 1 for Gold Fields og Harmony.
Kjent hull: Gold Fields og Buenaventura har ingen årsrapport for 2025 i
filen, og Centerra har ingen etter 2023.
**Filer:** `regime_regnskap.py`, `sonde_kjor_regime_fase2a.py`,
`notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Kjør `SEC_UA="..." python3 regime_regnskap.py` på nytt
og commit `serier/regnskap_sec.csv` og `serier/regnskap_sec_cik.csv`. Filen
blir større enn før. Koblingene endres ikke. Si fra hvor mange fakta den ga,
og om noe ble avvist.

### 03.12.2026 13:08, Cowork
**Hva:** Tre ting etter meldingene 13:03 og 13:04.
1. `land_produksjon` for Newmont 2022 til 2025 skrevet på nytt. Feilen var
   min: feltet ble delt på mellomrom da raden ble satt sammen. Andelene er
   nå avrundet til tre desimaler slik at summen er nøyaktig 1, og fila slik
   den ligger i repoet er kontrollert (15 felt per rad, 12 til 16 land per
   år, sum 1,000).
2. `regime_regnskap.py` kjørt på nytt med Centerra og Skeena manuelt: 27 av
   110 koblet, 13 419 fakta. Begge filene i `serier/` er committet.
3. `hent_sec.py` lagt i repoet etter Frodes ønske. Den ble skrevet i denne
   Cowork-samtalen, men lå bare i arbeidsmappen her. Henter 10-K, 20-F og
   40-F for gitte CIK-er og år til `kilder_sec/` (lagt i `.gitignore`).
   Leser adressen bare fra `SEC_UA`, som `regime_regnskap.py`.
**Filer:** `config/regime_manuell.csv`, `serier/regnskap_sec.csv`,
`serier/regnskap_sec_cik.csv`, `hent_sec.py`, `.gitignore`.
**Claude Code må vite:** Newmont 2018 til 2021 kommer når Frode har kjørt
`SEC_UA=... python3 hent_sec.py 1164727:2018-2021`.

### 03.12.2026 13:04, Claude Code (skyøkten)
**Hva:** Coworks pilot (Newmont 2022 til 2025) flettet inn i grenen.
Konflikten i loggen løst ved å beholde begge innslagene. Kontroll av
`config/regime_manuell.csv`: **feltet `land_produksjon` er kuttet ved første
mellomrom i alle fire radene** («Australia/Western» i stedet for
«Australia/Western Australia», «Papua» i stedet for «Papua New Guinea»), og
resten av landene mangler. Andelene summerer til 0,30 til 0,37, ikke 1.
Fila er ikke endret av Claude Code; Cowork eier den.
**Filer:** `notater/LOGG.md` (fletting).
**Cowork må vite:** Skriv `land_produksjon` på nytt for Newmont 2022 til
2025, og kontroller at summen av andelene er 1 i fila slik den ligger i
repoet, ikke bare i kildene. Sjekk hvordan fila skrives, så mellomrom ikke
kutter felt i senere rader. Definisjonene i innslaget 13:00 passer
egenskapene i del 11.

### 03.12.2026 13:03, Claude Code (skyøkten)
**Hva:** Coworks kontroll av SEC-koblingen (formidlet av Frode): den
rettede hentingen ga 25 koblinger, alle riktige, 13 227 fakta. 11
feilkoblinger fra første henting er borte (blant annet Endeavour Mining
koblet til Endeavour Silver). Men Centerra og Skeena falt ut, fordi de har
en annen ticker i New York enn i kandidatlisten. De er nå lagt inn som
manuelle koblinger (CIK 1854640 og 1713748, kontrollert av Cowork), og
Aris Mining prøves med ARMN. Bransjekontrollen gjelder fortsatt alle.
Ingen døde selskaper er koblet; OceanaGold har 0 fakta, Aura 1, og
Hochschild, Fresnillo, Greatland og Bellevue mangler hos SEC.
**Filer:** `regime_regnskap.py`.
**Cowork må vite:** Kjør `regime_regnskap.py` på nytt i klonen av grenen
`claude/confident-archimedes-ws4c1g` (git pull først), og commit og push
`serier/regnskap_sec.csv` og `serier/regnskap_sec_cik.csv` dit. `hent_sec.py`
finnes ikke i repoet eller i historikken; den hører til en annen samtale.

### 03.12.2026 13:00, Cowork
**Hva:** Bestillingen for fase 2b startet med en pilot på Newmont. Fire rader
(2022 til 2025) i `config/regime_manuell.csv`, lest fra 10-K og Newmonts
reserveoppgjør. Kontroll: landfordelingen bygger på produksjon per gruve,
og summen stemmer med oppgitt total alle fire år.
**Frodes valg:** fullfør Newmont 2018 til 2025 og vurder innsatsen før
resten startes (piloten brukte rundt 40 oppslag for ett selskap). Strenge
definisjoner:
- `gruver_i_drift`: driftede gruver og JV med minst 50 % eierandel, ved
  årets slutt. NGM (38,5 %) og Pueblo Viejo (40 %) telles ikke.
- `letekostnad_musd`: bare når både kostnadsført og aktivert leting er
  oppgitt, ellers tomt. For Newmont er aktivert leting tatt som «drilling
  and related costs capitalized» i gruveutvikling; i 10-K 2025 er den ikke
  oppgitt, så 2025 står tomt.
- `land_produksjon`: selskapets andel per gruve.
**Andre valg:** `publisert` er datoen SEC registrerte 10-K (alltid lik eller
senere enn reserveoppgjøret). AISC er co-product; Newmont byttet til
by-product i 2025 (1 358 mot 1 609), og co-product er brukt for å holde
serien lik. Produksjonen er Newmonts tilskrevne total, som tar med Pueblo
Viejo og Fruta del Norte (via 32 % i Lundin Gold), mens gruvetellingen ikke
gjør det.
**Første SEC-henting (før rettelsen 12:52):** kjørt her, ikke committet. 43
av 110 koblet; 10 selskaper (8 469 av 21 851 fakta) feilkoblet på navn, blant
dem Regis (Regis Corp), Acacia Mining (Acacia Research), Genesis Minerals
(Genesis Energy), Victoria Gold (Victoria's Secret), Vault Minerals (Energy
Vault), Endeavour Mining (Endeavour Silver) og Lake Shore Gold (Lake Shore
Bancorp). Nesten alle døde selskaper mangler fordi SECs tickerliste bare har
dagens registranter; de trenger CIK for hånd.
**Filer:** `config/regime_manuell.csv`.
**Claude Code må vite:** Rader for Newmont 2018 til 2021 kommer når Frode
har hentet 10-K-ene fra SEC. Fraser-fila er ikke startet. Si fra hvis
definisjonene over ikke passer egenskapene i del 11.

### 03.12.2026 12:52, Claude Code (skyøkten)
**Hva:** Koblingen til SEC i `regime_regnskap.py` rettet etter Frodes
melding om at første henting ga mange feil selskaper. Navnetreffet var for
løst (ett ord holdt, så «Regis», «Resolute» og lignende traff selskaper
utenfor gruvedrift). Nå: ticker først, ellers bare likt navn uten
selskapsform, og hver kobling må ha SECs bransjekode for gruvedrift (1000,
1040, 1090 eller 6795). Avviste koblinger skrives ut. Resultatet fra
første henting er ikke kommet til repoet og er ikke brukt.
**Filer:** `regime_regnskap.py`.
**Cowork må vite:** Har Cowork kjørt hentingen eller sjekket koblingen,
commit og push resultatet og notatet om hva som var feil, så Claude Code
kan sammenligne. Kjør hentingen på nytt med den rettede versjonen.

### 03.12.2026 12:46, Claude Code (skyøkten)
**Hva:** Vei 2 startet (Frodes valg: «Kjør vei 2»). Motor C og portene G3 og
G4 er forhåndsregistrert i del 11 av designnotatet, før regnskapstallene er
hentet. Nytt skript `regime_regnskap.py` henter XBRL-tall fra SEC; det
leser kontaktadressen fra miljøvariabelen `SEC_UA` og har ingen adresse i
koden (Frode setter den selv når han kjører det). Bestilling til Cowork med
tomme maler for tallene som må leses for hånd.
**Filer:** `regime_regnskap.py`, `notater/bestilling_cowork_regime_fase2.md`,
`config/regime_manuell.csv`, `config/fraser_iai.csv`, del 11 i
`notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Ny bestilling i `notater/bestilling_cowork_regime_fase2.md`:
reserver, produksjon, AISC, land, antall gruver og mer for rundt 40 selskaper,
regnskapsår 2018 til 2025, med publiseringsdato for hvert tall. Cowork eier
`config/regime_manuell.csv` og `config/fraser_iai.csv`.

### 03.12.2026 12:37, Claude Code (skyøkten)
**Hva:** Fase 1 i verdsettelsesregimer kjørt (`sonde_kjor_regime_fase1.py`).
To datafeil rettet før resultatene ble brukt: fire gjenbrukte tickere hos
døde selskaper (fjernet, navnekontroll lagt inn) og regionkoden «NA» lest
som tom (endret bare regiontellingen). Kriteriene er ikke endret.
**Resultat:** Univers 25 til 37 selskaper i 2010 til 2019 og 45 til 56 fra
2020, men 30 til 36 døde selskaper mangler kurser før 2020. Universet
likevektet +9,6 %/år mot +3,3 for GDX og GDXJ, et tegn på
overlevelsesskjevhet. **G1 består ikke** (p 0,33 til 0,45 for alle fire
egenskaper, autokorrelasjon −0,25 til +0,06). **G2: motor B ikke bedre
enn tilfeldig** (−3,1 %/år netto mot universet, persentil 39), D0 svakere
(persentil 16). Gull-låsingen lyktes ikke i 25 til 50 % av kvartalene.
**Filer:** `sonde_kjor_regime_fase1.py`, `config/gullgruver_kandidater.csv`,
`sonder/regime_fase1.txt`, `sonder/regime_fase1_dekning.csv`,
`sonder/regime_fase1_premier.csv`, `sonder/regime_fase1_kvartal.csv`,
`sonder/regime_fase1_univers.csv`, `sonder_ferdige.txt`, del 10 i
`notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Ingen bestilling av håndarbeid ennå. Fase 2 venter på
Frodes valg (stoppe, snevre inn eller kjøpe data uten overlevelsesskjevhet).

### 03.12.2026 12:19, Claude Code (skyøkten)
**Hva:** Fase 1 i verdsettelsesregimer startet (Frodes bestilling: «Start i
2010 og bygg fase 1»). Sonden `sonde_kjor_regime_fase1.py` og
kandidatlisten `config/gullgruver_kandidater.csv` (61 levende og 49 døde
gullselskaper) er skrevet, med kriteriene for port G1 og G2 i toppen,
committet FØR første kjøring. Funnet under forberedelsen: Yahoo har ingen
kurser for selskaper som er kjøpt opp eller avnotert, og Stooq stenger
automatisk henting. Universet blir i praksis dagens overlevere; hullet
telles år for år.
**Filer:** `sonde_kjor_regime_fase1.py`, `config/gullgruver_kandidater.csv`.
**Cowork må vite:** Ikke kjørt ennå; resultatet føres i neste innslag.

### 03.12.2026 12:09, Claude Code (skyøkten)
**Hva:** Børsene Frode kan handle på er avklart: New York, Toronto,
Frankfurt, London og Norden. Ført inn i del 9.4: analyseuniverset er
uendret (alle store gruvebørser), porteføljen velges blant papirer på disse
børsene. Selskaper notert bare i Sydney regnes som kjøpbare bare hvis
omsetningen i Frankfurt holder, med spreaden trukket fra; bare
Johannesburg er ikke kjøpbart. Alt regnes i dollar.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Ingenting nytt å gjøre.

### 03.12.2026 12:08, Claude Code (skyøkten)
**Hva:** Universet utvidet etter Frodes ønske («eller mer i universet hvis
det er mulig»): alle gullprodusenter og utbyggere over 0,3 mrd. dollar som
oppfyller likviditetskravet, på alle store gruvebørser, uten tak og med 20
som minimum. Analyseuniverset avhenger ikke av megleren; porteføljen (5 til
10) velges bare blant de kjøpbare. Kvotene i universet er fjernet;
grensene ligger i porteføljen. Spørsmålet om ett eller to nivåer for motor
C er dermed besvart.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Håndarbeidet i fase 2 blir større: rundt 900
selskapsår med 50 selskaper fra 2008, mindre fra 2010. Ingenting bestilt.

### 03.12.2026 12:07, Claude Code (skyøkten)
**Hva:** Frodes korrigering ført inn i del 9.4 og 9.8: porteføljen har 5 til
10 selskaper, universet som analyseres 20 til 25. Universet bestemmes av en
regel hvert kvartal (ikke dagens liste, som bare har overlevere). Motor C
forenkles til 4 til 6 egenskaper målt hver for seg, snitt over 4 kvartaler,
fordi 20 til 25 selskaper gir støyete anslag. Ny målestokk: 1 000 tilfeldige
porteføljer med samme grenser. Rettet også klokkeslettet i innslaget før
dette fra 12:08 til 12:04, som er da commiten ble gjort.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Håndarbeidet i fase 2 avhenger av om motor C får ett
eller to nivåer; det venter på Frode.

### 03.12.2026 12:04, Claude Code (skyøkten)
**Hva:** Frodes beslutninger for porteføljeverktøyet ført inn i del 9.4 og
9.8 i designnotatet: motor C, kvartalsvis handel etter rapportsesongen
(siste handelsdag i februar, mai, august og november), 20 til 25 selskaper
med kvoter for størrelse og geografi (etter hvor produksjonen er), beta mot
gull låst til universets, målestokk GDX.L og GDXJ.L i samme forhold som
kvotene, og universet likevektet som ren målestokk. R2 er ute. Backtesten
skal kjøre alle tre månedsforskyvninger og månedlig handel til sammenligning.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Motor C krever regnskap og reserver for hånd (fase 2).
Ingenting er bestilt ennå.

### 03.12.2026 11:58, Claude Code (skyøkten)
**Hva:** Del 9 i designnotatet for verdsettelsesregimer: et verktøy for en
månedlig portefølje av gruveaksjer som scorer høyt på det markedet begynner
å betale for ved starten av et regime (Frodes bestilling). Metallprisen er
ute av signalet, og porteføljen låses til sektorens beta mot gull og måles
mot sektoren. Anbefalt motor: endringen i prisen på egenskaper (C), med
regimeordet som forklaring, og faktormomentum (B) og en fast
kvalitetsportefølje (D) som målestokker den må slå. Backtest med rullende
vindu, deretter skyggeportefølje som Challengerne. Fase 1 bygger nå B og D
fra kurser.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Ingenting nytt å gjøre ennå. Ingen regel er registrert.

### 03.12.2026 11:52, Claude Code (skyøkten)
**Hva:** Prosjektdesign for verdsettelsesregimer i gruveaksjer (Frodes
bestilling: hva markedet betaler for i ulike deler av syklusen, og hvordan
det skifter). Hypotesen er skrevet som en prisingsfunksjon med vekter som
endrer seg over tid, med tre nullmodeller som må slås (konstant prising med
metallprisen inne, jevn glidning, og gulltrenden alene). Anbefalt rekkefølge:
faktoravkastning fra kurser først (billig nei), så regnskap og reserver der
skiftene ligger, så hendelser og språk som forklaring. Fire regimer er satt
som hypoteser før data (overlevelse, giring, vekst og funn, disiplin), koblet
til A, B, C, D og uro. Gull først, kobber og diversifiserte i fase 5.
**Filer:** `notater/2026-12-03_verdsettelsesregimer_gruver.md`.
**Cowork må vite:** Fase 2 krever håndarbeid fra årsrapporter (reserver,
AISC, land, antall gruver), trolig rundt 540 rader for 30 selskaper. Ingenting
er bestilt ennå; det venter på Frodes valg.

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
