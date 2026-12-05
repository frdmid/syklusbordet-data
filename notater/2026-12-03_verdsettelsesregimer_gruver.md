# Verdsettelsesregimer for gruveselskaper: prosjektdesign

Skrevet 03.12.2026 11:52 av Claude Code (skyøkten), etter Frodes bestilling:
«Jeg har en hypotese om at i ulike deler av syklusen for gruveselskaper er det
ulike ting som påvirker prising. Det aksjemarkedet verdsetter ulikt i ulike
perioder kan være cash-flow, soliditet/lav risk, nye funn, kjente reserver,
diversifisering, størrelse, spesialisering, PE ratio, geografi. Design et
prosjekt for å identifisere ulike verdsettelsesregimer og hvordan de oppstår
og endres over tid.»

Dette er et design, ikke en sonde. Ingenting er kjørt, ingen data er hentet,
og ingenting på bordet er endret.

---

## 1. Hypotesen gjort testbar

To ting må holdes fra hverandre, fordi de gir ulike prosjekter:

- **Nivå (prising):** hva markedet betaler for en egenskap akkurat nå. Måles i
  tverrsnittet: hvorfor har selskap X høyere EV per unse i reserve enn Y på
  samme dag?
- **Endring (belønning):** hva som gir avkastning over en periode. Måles som
  avkastningen til selskaper med mye av en egenskap mot selskaper med lite.

Hypotesen handler om nivå. Vi skriver prisingen som en funksjon:

    log(EV)_i,t = f(kjennetegn_i,t ; θ_t) + støy

der θ_t er vektene markedet legger på hver egenskap i måned t. **Et
verdsettelsesregime er en periode der θ_t er rimelig stabil, og et regimeskift
er et brudd i θ_t som er tydeligere enn den vanlige glidningen.**

Delhypoteser, i rekkefølgen de bør testes:

- **H1** θ_t varierer mer over tid enn tilfeldig støy i tverrsnittet tilsier.
- **H2** Variasjonen samler seg i et lite antall regimer (2 til 4), ikke i
  jevn glidning.
- **H3** Regimene henger sammen med tilstanden i syklusen: metallprisens
  nivå og trend, kapitalsyklusen, kreditt og uro.
- **H4** Overgangene kan sees tidlig, i det minste før de er åpenbare i
  kursene.

H1 og H2 er beskrivende og sannsynligvis oppnåelige. H3 er forklarende og
realistisk. H4 er den kommersielt interessante, og den med lavest odds.

### Den viktigste innvendingen: mekanisk giring

Mye av det som ser ut som at «markedet verdsetter noe annet nå», er samme
prisingsfunksjon med en annen metallpris. Når gullet stiger 20 %, stiger
verdien av en gruve med kostnad 1 800 dollar per unse prosentvis mye mer enn
en med kostnad 1 000. Det ser ut som at markedet plutselig betaler for høy
kostnad og høy risiko, men det er ren regning. Det samme gjelder
leteselskapene, som oppfører seg som opsjoner på metallprisen. Bordet har
allerede målt at gullgruvene har beta rundt 1,8 mot gull (sonden 28.10.2026).

Derfor må prosjektet slå tre nullmodeller før noe kalles et regime:

- **N0** Konstant θ, og metallprisen går inn i en enkel verdimodell
  (reserver ganger margin). Alt som forklares av denne, er ikke regime.
- **N1** θ glir jevnt (rullende vindu uten brudd). Regimer må forklare mer
  enn glidning.
- **N2** Regimet er bare metallprisens trend omdøpt (gull siste 6 eller 12
  mnd opp eller ned, som `miners.regime` på bordet i dag). Hvis regimene
  ikke sier mer enn den, er det svaret.

---

## 2. Univers og periode

**Start med gull.** Grunner: enheten er lik (unser), kostnadsmålet AISC har
vært standardisert siden 2013, det er mange børsnoterte selskaper i alle
faser, og repoet har kurven og indeksene fra før (NEM, Barrick, AEM, GFI, AU,
HMY, KGC, AGI, IAG, EGO, BVN, ^XAU, GDX, GDXJ).

**Kobber og diversifiserte tas i fase 5.** Diversifisering og spesialisering
kan egentlig bare testes der (BHP, Rio, Glencore, Anglo, Vale, Teck,
Freeport, Southern Copper, Antofagasta, First Quantum, Lundin Mining,
Boliden). Blant rene gullselskaper betyr diversifisering bare antall gruver
og land.

**Fasene i et selskaps liv må med**, ellers kan «nye funn» ikke måles: leting,
utbygging og produksjon (Lassonde-kurven). Kjernen er produsenter og
utbyggere med regnskap. Leteselskapene tas inn samlet, gjennom GDXJ mot GDX og
TSX Venture, fordi de mangler tallene resten bygger på.

**Periode 2002 til 2026.** For gull gir det oppturen 2001 til 2011, nedturen
2011 til 2015, sidelengs 2016 til 2019 og oppturen 2019 til 2026. For kobber:
supersyklusen 2003 til 2008, krakket 2008, 2009 til 2011, nedturen 2011 til
2016 og 2016 til 2026. **Det er to til tre hele sykluser per metall.** Det er
den harde grensen for hva prosjektet kan bevise.

**Overlevelse:** selskapene som døde i nedturen er nettopp observasjonene som
viser hva som ble priset i bunnen. Universet må bygges fra det som fantes da
(GDX- og GDXJ-beholdninger fra arkiverte sider fra 2006, SEC-registrerte
selskaper som har sluttet å rapportere), ikke fra dagens liste.

---

## 3. Egenskapene: hvordan hver kan måles

| Egenskap (Frodes liste) | Mål | Kilde | Kostnad |
|---|---|---|---|
| Kontantstrøm | Fri kontantstrøm mot EV, EBITDA-margin, margin over AISC | SEC XBRL, ESEF, årsrapporter | Middels |
| Soliditet, lav risiko | Netto gjeld mot EBITDA, kvartaler kontantene holder (samme som C-porten) | Samme, `c_manuell.json` | Middels |
| Nye funn | Vekst i ressurser som ikke kommer fra oppkjøp, letekostnad som andel av kostnadene | Årsrapporter, ressursoppgjør | Høy |
| Kjente reserver | Reserver per aksje, reservelevetid (år), gehalt (g/t) | Årsrapporter (S-K 1300, NI 43-101, JORC) | Høy, for hånd |
| Diversifisering | Antall gruver i drift, antall land, konsentrasjon (Herfindahl) av produksjonen | Årsrapporter | Middels |
| Størrelse | Markedsverdi, produksjon | Kurser og rapporter | Lav |
| Spesialisering | Andel av inntekten fra hovedmetallet | Årsrapporter | Middels |
| P/E | P/E, EV/EBITDA, kurs mot kontantstrøm | Beregnet | Lav når regnskapet finnes |
| Geografi | Produksjonsvektet Fraser-indeks (Investment Attractiveness, årlig fra 2007), andel i OECD-land | Fraser Institute, rapporter | Middels |

Fire egenskaper bør legges til, fordi litteraturen og bransjen peker på dem:

- **Kostnadsposisjon** (AISC-kvartil). Sannsynligvis den viktigste enkeltfaktoren.
- **Kapitalavkastning til eierne** (utbytte og tilbakekjøp). Ble en egen
  prisfaktor etter 2013.
- **Utvanning** (vekst i aksjeantall). Straffes i nedturer, ignoreres i oppturer.
- **Investering mot avskrivning**, selskapets egen B2. Repoet regner den
  allerede for bransjen.

**Den avhengige variabelen:** EV per unse i reserve og ressurs, og EV/EBITDA
for produsentene. Det bransjen faktisk bruker er kurs mot NAV, men NAV krever
meglernes metallprisforutsetninger, og de er ikke gratis.

### Datakilden avgjør det meste

- **SEC XBRL** gir 10-K-selskapene fra rundt 2009 (Newmont, Coeur, Hecla,
  Royal Gold, AngloGold Ashanti etter flyttingen i 2023). De som rapporterer
  på 20-F og 40-F (Barrick, Agnico, Kinross, Gold Fields, Harmony, Sibanye) har
  IFRS-XBRL først fra regnskapsåret 2018 eller så. Det må måles, ikke antas.
- **ESEF** gir europeiske selskaper fra 2020 (Boliden og andre), og sonden
  `sonde_esef.py` viste at taket i praksis er 2019.
- **Nedturen 2011 til 2015, som er den mest interessante perioden, må derfor
  i stor grad leses for hånd** for de utenlandske selskapene. Det er Cowork-
  arbeid, på samme måte som `c_manuell.json`.
- **Reserver, AISC, land og antall gruver** finnes ikke strukturert noe sted
  gratis. Alt det er håndarbeid fra årsrapporter.
- **Betalte databaser** (S&P Capital IQ Pro med Mining Intelligence, tidligere
  SNL Metals and Mining) har alt dette punkt i tid, inkludert NAV og
  konsensus. Det ville kuttet fase 2 fra måneder til dager. Etter Frodes regel
  oppretter ingen økt konto; det er Frodes valg om det er verdt prisen.

Grovt anslag for håndarbeidet: 30 selskaper i 18 år med årlige tall gir rundt
540 rader med 10 til 15 felt. Det er gjennomførbart, men det er ukevis med
arbeid, ikke dager.

---

## 4. Metode: fire veier, og hva jeg anbefaler

### A. Prisingsfunksjonen i tverrsnittet (kjernen)

Hvert kvartal: regresjon av log(EV) på egenskapene over alle selskapene som
fantes da. Koeffisientene θ_t er markedets pris på hver egenskap det
kvartalet. Så legges θ_t på en tidslinje.

- **For:** svarer direkte på spørsmålet. «I 2013 betalte markedet X for en
  ekstra unse reserve og Y for netto kontanter; i 2020 noe annet.»
- **Mot:** krever regnskap og reserver punkt i tid. 30 til 60 selskaper per
  tverrsnitt gir støyete koeffisienter. Størrelse, diversifisering og
  geografi henger sammen, så egenskapene må standardiseres og regresjonen
  krympes (ridge), eller listen kuttes til 5 til 6 egenskaper.

### B. Faktoravkastning fra kurser (billigst, og bør komme først)

Hver måned: sorter selskapene etter en egenskap, mål avkastningen til
toppen mot bunnen, og let etter regimer i disse seriene.

- **For:** lang historikk, billige data, mer statistisk kraft. Størrelse,
  beta mot gull, volatilitet og likviditet kan regnes fra kursene alene.
- **Mot:** måler endring, ikke nivå. Er sterkt blandet med giring mot
  metallprisen, så hver faktor må renses for beta mot gull først.

### C. Fortellinger og hendelser (forklaringslaget)

Hvordan reagerer kursen på funn, oppkjøp, emisjoner og nedskrivninger i ulike
faser, og hva snakker ledelsen og investorene om (vekst, unser, disiplin,
avkastning, frikontantstrøm) i kvartalspresentasjonene?

- **For:** viser hvorfor et regime skifter, og dateringen blir skarpere.
  Bransjens eget språk skiftet tydelig rundt 2013 («ounces at any cost» til
  «returns and discipline»).
- **Mot:** delvis skjønn, vanskelig å gjøre punkt i tid, og lett å finne det
  man leter etter.

### D. Klyngeanalyse av kursene uten regnskap (forkastet)

Finner grupper av aksjer som beveger seg likt, men gruppene lar seg ikke tolke
som «markedet betaler for soliditet». Med to til tre sykluser tilpasser den
seg støyen. Forkastet som hovedvei; kan brukes som kontroll.

### Anbefaling: B, så A, med C som forklaring

Kombinasjonen gjør dette:

1. **B først** (fase 1, bare kurser): gir en grov kartlegging av når
   faktorpremiene skiftet. Hvis ingenting skifter utover beta mot gull, er
   det et billig nei, og prosjektet stopper eller snevres inn før det dyre
   håndarbeidet.
2. **A der B peker** (fase 2 og 3): regnskap og reserver hentes først for
   periodene rundt skiftene B fant, så håndarbeidet går dit det betyr mest.
   A avgjør om skiftet er en ny pris på en egenskap eller bare giring.
3. **C for overgangene** (fase 4): daterer skiftene og gir mekanismen.

**Selve regimefinningen** på θ_t eller faktorseriene: to metoder som må være
enige. Bruddpunktsanalyse (Bai-Perron eller PELT) finner når det skiftet, og
en Markov-modell med to til tre tilstander finner hvilke perioder som ligner.
Et regime godtas bare hvis begge finner det, det varer minst 6 måneder, og det
slår N0 til N2. Høyst fire regimer.

---

## 5. Hvordan regimer kan oppstå og endres: hypoteser satt før data

Disse skrives ned nå, med forventet fortegn, slik at prosjektet ikke kan
tilpasse fortellingen til det det finner. Dette er hypoteser, ikke funn.

| Regime | Når | Hva markedet betaler for | Hva straffes eller ignoreres | Tilstand på bordet |
|---|---|---|---|---|
| **R1 Overlevelse** | Bunn, kapitulasjon | Netto kontanter, lav kostnad, trygg geografi | P/E (meningsløs), vekst, utvanning | D høy, C-porter stengt, uro høy, A høy |
| **R2 Giring** | Tidlig opptur | Høy beta, høykostgruver, unser i bakken uansett kvalitet, små selskaper | Soliditet mister premien | Metallprisen snur opp fra høy A, kreditten bedres |
| **R3 Vekst og funn** | Sen opptur | Produksjonsvekst, funn, størrelse, oppkjøpspremie, høy EV per unse hos utbyggere | P/E, kostnadskontroll | A lav (høy pris), B stiger, mange emisjoner |
| **R4 Disiplin** | Etter toppen | Fri kontantstrøm, utbytte, kostnadskontroll | Vekst og store prosjekter, nedskrivninger | B høy og på vei ned, metallprisen flater ut |

Mulige drivere for skiftene, hver testbar som en tilstandsvariabel:

1. **Metallprisen og marginen.** Den mekaniske delen. Må regnes bort først.
2. **Kapitalsyklusen.** Når bransjen overinvesterer (B2 høy), begynner
   markedet å straffe vekst. Dette er den mest interessante koblingen til
   bordet, fordi B allerede regnes.
3. **Finansieringsvinduet.** Kreditt, emisjonsvolum og strømmer inn i GDXJ.
   Når pengene er billige, betales det for unser; når de er dyre, for
   kontanter.
4. **Hvem som eier aksjene.** Når generalistene kommer inn i sektoren, prises
   størrelse og likviditet; når bare spesialistene er igjen, prises
   gruvekvalitet.
5. **Hendelser.** Store nedskrivninger (2013), ressursnasjonalisme (Mali,
   Burkina Faso, Cobre Panama 2023). Kan utløse skift i geografipremien
   uavhengig av syklusen.
6. **Refleksivitet.** Selskapene endrer atferd etter hva som belønnes (AISC
   ble innført, utbytte ble vanlig). Det forsinker skiftet og forsterker det
   når det først kommer.

Testen for H3 og H4: overgangssannsynligheten i Markov-modellen gjøres
avhengig av tilstandsvariablene (metalltrend, A, B, kreditt, uro, gull mot
olje), og det måles om de leder eller henger etter skiftet.

---

## 6. Validering og fallgruver

- **Punkt i tid.** Reserver publiseres i februar og mars for året før,
  kvartalstall 30 til 45 dager etter kvartalet, og 40-F og 20-F senere. Hver
  rad får publiseringsdatoen, og et tall brukes bare fra den datoen. Ellers
  ser modellen inn i framtiden. Tidskravene i `tid-og-tidssoner` gjelder,
  selv om dette er månedsdata.
- **Få sykluser.** To til tre per metall gir en håndfull overganger. Det holder
  til en strukturert beskrivelse, sannsynligvis ikke til en statistisk sikker
  varslingsmodell. Det bør sies høyt fra start.
- **Etterpåklokskap.** R1 til R4 og fortegnene står over, satt før data.
  Avviker funnene, rapporteres avviket.
- **Ut av utvalget.** Regimene finnes på gull 2002 til 2016 og prøves uendret
  på 2017 til 2026. Fase 5 prøver om de samme regimene finnes i kobber, uten
  å tilpasse dem.
- **Nullmodellene N0 til N2** må slås. Slår regimene ikke N2 (gulltrenden),
  er resultatet at markedets pris på egenskaper følger metallprisen, og ikke
  noe mer.
- **Overlevelse** måles: andel av universet som døde, og om resultatene
  endrer seg når de døde tas ut.

---

## 7. Faser, porter og leveranser

| Fase | Innhold | Omfang | Port (stopp eller fortsett) |
|---|---|---|---|
| 0 | Forhåndsregistrering: dette notatet gjort om til kriterier i toppen av sonden | 1 dag | Frode godkjenner egenskaper, nullmodeller og kriterier |
| 1 | B: univers på 40 til 60 gullaksjer med kurser fra 2002, faktorer fra kurser alene (størrelse, beta, volatilitet, likviditet) pluss det SEC XBRL gir | 1 til 2 uker | Finnes skift i faktorpremiene som ikke er beta mot gull? Nei: stopp eller snevre inn |
| 2 | Regnskaps- og reservepanel: XBRL der det finnes, Cowork for hånd ellers, først rundt periodene fase 1 pekte på | 3 til 6 uker | Dekning minst 80 % av selskapsårene |
| 3 | A: prisingsfunksjonen θ_t og regimene | 1 til 2 uker | Regimer som slår N0 til N2 og overlever ut av utvalget |
| 4 | Drivere og overganger, med C som forklaring | 1 til 2 uker | Leder noen tilstandsvariabel skiftene? |
| 5 | Kobber og diversifiserte: diversifisering og spesialisering testes skikkelig | 3 til 6 uker | Samme regimer uten tilpasning? |
| 6 | Felt på bordet: «Hva betaler markedet for nå», dagens θ og nærmeste historiske regime | 1 uke | Kontekst uten flagg, som `kontekst_miners.py` |

Hver sonde følger repoets regler: kriteriene i toppen av skriptet før
kjøring, resultatet i loggen, og ingen terskel flyttes etterpå.

---

## 8. Hva som er realistisk å forvente

- **Mest sannsynlig:** to til tre tydelige regimer, særlig skillet mellom
  vekst og giring på den ene siden og disiplin og overlevelse på den andre,
  tett knyttet til metallprisens trend og kapitalsyklusen.
- **Vanskelig:** å slå en enkel regel som «gull siste 12 mnd opp eller ned» når
  det gjelder å si hvilket regime vi er i. Bordets egne sonder har vist at
  gruvene ikke lar seg tidsbestemme mot gull og olje (`sonde_kjor_miners_feilpris`,
  28.10.2026). Det er grunn til å være edruelig med H4.
- **Kjent fra før i bransjen:** kurs mot NAV utvides i oppturer, Lassonde-
  kurven, og skiftet til disiplin etter 2013. Det nye vil ligge i å tallfeste
  det, og i koblingen til kapitalsyklusen (B) og overlevelse (C) som bordet
  allerede måler.
- **Verdien** ligger mest i forklaring og innsikt: et kart over hva markedet
  betaler for i hver fase, og hvor vi står nå. Det er mer en analyse som kan
  presenteres enn et handelssignal.

## Åpne valg for Frode

1. Gull først, eller rett på kobber og diversifiserte (der diversifisering og
   spesialisering betyr mest, men dataene er tyngre)?
2. Håndarbeid via Cowork, eller vurdere en betalt database for fase 2?
3. Skal fase 1 kjøres nå, før det tas stilling til resten?

---

## 9. Verktøy: portefølje ved starten av et regime (kvartalsvis fra 03.12.2026 12:04)

Tillegg 03.12.2026 11:58, etter Frodes bestilling: «Jeg ønsker å bruke denne
kunnskapen til å lage et verktøy som setter opp en månedlig portefølje basert
på selskaper som scorer høyt på det som verdsettes ved inngangen eller
starten på et nytt regime. Jeg ønsker å holde metallprisen utenfor fordi den
ser alle aktører og er en kjent korrelasjon.»

### 9.1 Hvor pengene faktisk ligger

Et selskap som scorer høyt på det markedet betaler for nå, er allerede priset
for det. Det er definisjonen av et regime. Avkastningen kommer bare fra
**endringen** i prisen på egenskapen, mens markedet går fra gammelt til nytt
regime. Verktøyet tjener derfor bare penger hvis tre ting holder:

1. Omprisingen tar tid (måneder til år), og skjer ikke i ett hopp.
2. Skiftet kan oppdages mens det meste av omprisingen gjenstår.
3. Det kan oppdages uten å se inn i framtiden.

Punkt 3 er en felle i selve regimemetoden: en Markov-modell som estimeres på
hele historikken, daterer skiftene med kunnskap om hva som kom etterpå
(glattede sannsynligheter). Verktøyet kan bare bruke det som var kjent ved
hver månedsslutt (filtrerte sannsynligheter, eller bruddpunkt funnet bare på
data fram til da). Forsinkelsen fra skiftet skjedde til verktøyet ser det,
er det tallet som avgjør om verktøyet er verdt noe, og det må måles i
backtesten. Er forsinkelsen halve regimets lengde, er det ingenting igjen.

### 9.2 Metallprisen: ute av signalet, men ikke ute av avkastningen

To ting som lett blandes:

- **Ute av signalet.** Metallprisen brukes ikke til å velge selskaper eller
  til å finne regimer. Det er gjennomførbart. Regimene må da finnes fra
  tverrsnittet selv (vektene θ_t, faktoravkastningen, spredningen mellom
  selskapene) og fra tilstander som ikke er metallprisen: kapitalsyklusen
  (B), overlevelse (C), kreditt, uro, emisjonsvolum og strømmer inn i GDXJ.
- **Ute av avkastningen.** En portefølje av gullgruver har beta rundt 1,8 mot
  gull uansett hvordan den er valgt. Uten noe mer vil avkastningen i
  hovedsak være gullprisen, og effekten av regimene drukner.

Løsningen som anbefales: **porteføljen velges og måles mot sektoren, ikke i
absolutte tall.** Den skal ha samme beta mot gull som universet (likevektet),
og resultatet er avkastningen over universet. Da er metallprisen ute av det
som måles, uten at noe må sikres. Om Frode i tillegg vil sikre bort gullet i
selve beholdningen (for eksempel kort GDX.L), er et eget valg.

**En konflikt som må tas på alvor:** i regimet «giring» (R2) er det markedet
betaler for nettopp eksponering mot metallprisen: høy kostnad, høy beta. Med
porteføljen låst til sektorens beta blir R2 tomt. Enten tas R2 ut av
verktøyet, eller så aksepteres metalleksponering i det regimet. Det første
er renest og passer Frodes ønske.

### 9.3 Fire måter å bygge motoren på

**A. Regimebryter (Frodes idé).** Verktøyet anslår hvilket regime vi er i,
og bruker regimets vekter på egenskapene.
For: tolkbart, og knytter verktøyet direkte til regimeprosjektet.
Mot: få regimer (fire til åtte overganger i gull siden 2002), sen
oppdagelse, og fare for å hoppe fram og tilbake rundt overgangene.

**B. Faktormomentum.** Ingen regimer: hver egenskap vektes etter hvor godt den
har betalt seg de siste 6 til 12 månedene. Starten på et nytt regime fanges
automatisk, med forsinkelse.
For: enkelt, få valg, og best belagt i litteraturen (faktorpremier har vist
seg å fortsette i aksjemarkeder generelt).
Mot: kommer sent, og taper ved snuene.

**C. Endring i prisen på egenskaper.** Kjøp det markedet begynner å betale mer
for: egenskapene der vekten θ i tverrsnittet har steget mest siste 3 til 6
måneder, mot sin egen historikk. Det er det nærmeste man kommer «inngangen
til et nytt regime» uten å sette navn på regimet.
For: treffer Frodes idé direkte, og raskere enn B fordi den leser prisene og
ikke venter på avkastningen.
Mot: krever regnskap og reserver punkt i tid, og θ er støyete med 30 til 60
selskaper.

**D. Fast kvalitetsportefølje.** Ingen regimer: alltid fri kontantstrøm, lav
gjeld og lav kostnad.
For: robust, lite handel.
Mot: fanger ingen skift. Den er med som målestokk, ikke som kandidat.

**Anbefaling:** C som motor, med regimeordet fra A som forklaring og filter
(for eksempel ingen ny posisjon før to måneder på rad peker samme vei), og
B og D som målestokker verktøyet må slå. **Slår C ikke B, gjør
regimeprosjektet ingen nytte i porteføljen**, og da er B verktøyet og
regimene blir forklaring. Det er et ærlig og ganske sannsynlig utfall.

### 9.4 Porteføljeregelen (oppdatert 03.12.2026 12:07 etter Frodes korrigering)

Frodes beslutninger 03.12.2026: porteføljen skal ha samme følsomhet for gull
som sektoren og måles mot sektoren, uten sikring. Kvartalsvise handler.
Motor C. **Korrigert 12:07: porteføljen skal ha 5 til 10 selskaper, og
universet som analyseres 20 til 25**, store og små, med geografisk spredning.
**Utvidet 12:08: gjerne flere i universet hvis det er mulig.** Universet er
derfor alle som oppfyller kravene under, uten tak, med 20 som minimum.

**Følger av beslutningene:**

- **Regimet «giring» (R2) er ute av verktøyet.** Med beta låst til
  sektorens er det ingenting å kjøpe i det regimet. Det beholdes i
  regimeprosjektet som forklaring.
- **Konsentrert portefølje.** 5 til 10 av 20 til 25 er et kraftig utvalg.
  Gevinsten mot sektoren kan bli større, men avviket i begge retninger blir
  mye større, og enkelthendelser (ulykke i en gruve, kupp, nasjonalisering,
  et prosjekt som feiler) kan avgjøre et helt år.
- **Spredningen må ligge i universet.** Universet bygges med kvoter for
  størrelse og region; porteføljen får enklere grenser (under).
- **Motor C blir svakere med få selskaper.** Med 40 til 60 halveres
  omtrent problemet under, og regresjon med flere egenskaper samtidig blir
  mulig. Prisen på en egenskap
  anslås fra hvordan multippelen henger sammen med egenskapen på tvers av
  selskapene. Med 22 selskaper har en rangkorrelasjon en usikkerhet på rundt
  ±0,2, så bare store skift kan skilles fra støy. Det betyr: høyst 4 til 6
  egenskaper, hver målt for seg (rangkorrelasjon, ikke en regresjon med alle
  samtidig), og snittet over de siste 4 kvartalene før endringen leses.
- **Universet bestemmes av en regel, ikke av en liste fra i dag.** Velges de
  20 til 25 selskapene som finnes nå, er alle overlevere, og backtesten blir
  for god. Hvert kvartal tas de som oppfylte kravene med tall kjent da.

**Univers (alle som oppfyller kravene, minst 20, regel som gjelder hvert kvartal):**

- Gullprodusenter og utbyggere med regnskap, på alle store gruvebørser
  (New York, Toronto, London, Sydney, Johannesburg). **Analyseuniverset
  avhenger ikke av megleren**: et selskap som bare er notert i Sydney, sier
  like mye om hva markedet betaler for. **Porteføljen velges bare blant dem
  Frode kan kjøpe.** Avklart 12:09: børsene Frode kan handle på er New York,
  Toronto, Frankfurt, London og Norden.
- Hva det betyr for porteføljen:
  - Nord-Amerika (New York og Toronto) har de fleste gullselskapene, så det
    meste av universet er kjøpbart.
  - Sørafrikanske selskaper er stort sett kjøpbare gjennom papirer i New
    York. Selskaper notert bare i Johannesburg er ikke kjøpbare.
  - Selskaper notert bare i Sydney kan ofte kjøpes i Frankfurt, men der
    handles de mens Sydney er stengt. Kursen er da market makerens anslag,
    og spreaden er ofte stor. Et slikt papir regnes som kjøpbart bare hvis
    omsetningen i Frankfurt oppfyller likviditetskravet, og spreaden der
    trekkes fra i backtesten.
  - Norden har få rene gullselskaper (Lundin Gold er notert i Stockholm i
    tillegg til Toronto). Det betyr lite for universet.
  - Notert flere steder: signalet og egenskapene regnes på hovednoteringen.
    Handelen gjøres der omsetningen er størst blant Frodes børser.
- Valuta: alt regnes i dollar. Porteføljen og målestokken har samme
  valutaeksponering mot kroner, så det relative resultatet påvirkes ikke av
  dollarkursen. Valutavekslingen ved hver handel regnes inn i kostnaden.
- Hvor stor andel av universet som er kjøpbar, måles i fase 1.
- Likviditet: minst 2 mill. dollar omsetning per dag for store, minst 0,5
  mill. for små.
- Markedsverdi over 0,3 mrd. dollar. Store er over 5 mrd., resten
  mellomstore og små. Ingen kvoter i universet, men fordelingen på størrelse
  og region rapporteres hvert kvartal (regionen målt etter hvor produksjonen
  er: Nord-Amerika, Latin-Amerika, Afrika, Australia og Stillehavet, Asia og
  resten).
- Hvor mange det blir, må måles i fase 1. Mitt grove anslag, ikke målt: 40 til
  70 i dag, færre rundt 2005.
- **Det som setter grensen er håndarbeidet**, ikke markedet. Reserver, AISC
  og land må leses fra årsrapporter. 50 selskaper fra 2008 gir rundt 900
  selskapsår. Det kan kuttes ved å starte i 2010 (dekker toppen i 2011,
  nedturen og snuen i 2019), og ved å hente alt som finnes i SEC XBRL og ESEF
  maskinelt først.
- Bare enkeltaksjer, ikke amerikanske fond.

**Portefølje (5 til 10):**

- De høyest skårede, med disse grensene: minst 2 store og minst 2 små, minst
  tre regioner, høyst 40 % i én region.
- Vekter mellom 7 og 20 % per selskap, utgangspunkt likevekt, vippet av
  skåren.
- Beta mot gull låses til universets: vektene justeres så lite som mulig til
  porteføljens beta er lik universets. Beta estimeres på 104 uker mot gull og
  trekkes mot sektorsnittet. Med bare 5 til 10 selskaper kan låsingen kreve
  skjeve vekter; går det ikke innenfor 7 til 20 %, byttes det svakeste
  selskapet med det neste på listen som gjør det mulig.
- **Kontrollen på at metallprisen er ute:** i backtesten skal
  meravkastningen mot sektoren ha korrelasjon nær null med gullprisen. Med så
  få selskaper vil det bli mer gull igjen enn i en bred portefølje; hvor mye,
  rapporteres.

**Kvartalsvis handel:**

- Bytter fire ganger i året, etter rapportsesongen: siste handelsdag i
  februar, mai, august og november. Da er kvartalstallene publisert
  (40-F og 20-F kommer senere enn 10-K), og reservene for året før kommer i
  februar og mars. Flere sørafrikanske og australske selskaper rapporterer
  bare halvårlig; for dem brukes siste publiserte tall.
- Buffer: et selskap i porteføljen byttes bare ut når det faller under
  1,5 ganger porteføljestørrelsen i rangeringen (med 8 i porteføljen: under
  plass 12 av universet), så omsetningen holdes nede.
- Ingen unntaksregel mellom kvartalene i første versjon. Det holder reglene
  enkle å forhåndsregistrere.
- Tidspunkt og tidssoner etter `tid-og-tidssoner` (Toronto, New York,
  London, Sydney og Johannesburg har ulik sommertid).

**Målestokker:**

- Hovedmålestokk: det Frode ellers ville kjøpt, en blanding av GDX.L og
  GDXJ.L i samme forhold som store og små i universet.
- Ren målestokk for utvalget: de kjøpbare i universet, likevektet. Den viser
  om skåren velger bedre enn tilfeldig.
- Tilfeldig utvalg: 1 000 tilfeldige porteføljer av samme størrelse med de
  samme grensene. Med så få selskaper er det den ærligste prøven på om
  resultatet er mer enn flaks.

**Hvorfor kvartalsvis, og hva det koster:**

- For: egenskapene oppdateres uansett bare hvert kvartal eller år, regimer
  varer år og ikke måneder, og handelskostnadene i små gruveaksjer er høye.
  Månedlig handel i små gruveaksjer blir dyrt.
- Mot: verktøyet reagerer i snitt 1,5 måneder senere ved starten av et
  regime, og det er nettopp der gevinsten skal ligge.
- Alternativer som ble vurdert: kvartalsvis med en unntaksregel når
  regimesignalet skifter kraftig (raskere, men en ekstra regel å
  forhåndsregistrere og en ny måte å overtilpasse på), og tre transjer der
  en tredjedel byttes hver måned (fjerner flaksen i hvilke måneder som
  velges, men tredobler antall handler).
- Valgt: rent kvartalsvis. **I backtesten kjøres alle tre månedsforskyvninger**
  (februar, mars og april som start), og spredningen mellom dem rapporteres.
  Månedlig handel kjøres som sammenligning, så det er målt hva som tapes på
  å vente.

### 9.5 Testing

1. **Backtest med rullende vindu** 2005 til 2026: alle vekter, regimer og
   grenser estimeres bare på data fram til hver måned. Metallprisen er ute av
   signalet. Rapporteres mot universet, med kostnader, og med selskapene som
   døde.
2. **Fasit settes før kjøring:** avkastning over universet etter kostnader, mot
   B og D, informasjonsrate, verste periode, og forsinkelsen i oppdagelsen av
   hvert regimeskifte.
3. **Skyggeportefølje fra registreringsdato**, på samme måte som
   Challengerne i `shadow_challenger.py`: regelen fryses med hash, hver måned
   logges uten mulighet til å endre bakover. Med så få regimeskift vil
   backtesten domineres av én eller to overganger, så skyggen, som logges
   framover, er den eneste rene testen. Ekte penger først når skyggen har gått
   en avtalt periode.

### 9.6 Realistisk forventning

Backtesten vil ha svært lite statistisk kraft: fire til åtte overganger, der
én eller to avgjør resultatet. Den kan vise at ideen ikke virker, men den kan
neppe bevise at den virker. Det mest sannsynlige er at faktormomentum (B)
gjør det omtrent like godt som regimemotoren, og at gevinsten mot universet
er liten etter kostnader i små gruveaksjer. Det som taler for å prøve likevel:
B kan bygges fra kurser alene i fase 1, uten håndarbeid, og gir et første
verktøy og en målestokk tidlig.

### 9.7 Endret rekkefølge i fasene

- Fase 1 bygger nå også motor B og målestokk D (fra kurser og det SEC XBRL
  gir), og første backtest av dem. Det er første versjon av verktøyet.
- Fase 3 bygger motor C og regimeordet A når regnskap og reserver finnes.
- Ny fase 7: skyggeporteføljen registreres og logges månedlig.

### 9.8 Åpne valg for Frode

Avgjort 03.12.2026: børsene for porteføljen er New York, Toronto, Frankfurt,
London og Norden (Frode 12:09). Metallprisen (målt mot sektoren, ingen sikring), R2 (ute),
handelshyppighet (kvartalsvis), motoren (C, endringen i prisen på egenskaper;
Frode 12:04) og størrelsen: 5 til 10 selskaper i porteføljen, universet minst
20 til 25 og gjerne flere (Frode 12:07 og 12:08). Dermed er spørsmålet om ett
eller to nivåer for motor C i praksis besvart: ett bredt univers styrt av en
regel, der porteføljen velges blant dem som kan kjøpes. B og D er fortsatt målestokkene C må slå. Siden C
trenger regnskap og reserver punkt i tid, finnes den første ekte utgaven av
verktøyet først etter fase 2 og 3; fase 1 gir bare målestokkene. Gjenstår:

1. Kvotene for størrelse og geografi i 9.4 er forslag; de settes endelig i
   fase 0.
2. Startår for håndarbeidet i fase 2: 2008 eller 2010.
3. Om fase 1 skal startes.

---

## 10. Resultat av fase 1 (03.12.2026 12:37)

Sonden `sonde_kjor_regime_fase1.py`, kriteriene committet før første
kjøring (12:19). Utskrift i `sonder/regime_fase1.txt`, tallene i
`sonder/regime_fase1_*.csv`. Bare kurser, ingen regnskap.

**Feil funnet og rettet før resultatene ble brukt** (ingen kriterier endret):
fire døde selskaper hadde fått tickeren gjenbrukt av andre selskaper
(fjernet, og sonden har fått en navnekontroll), og regionkoden «NA» ble lest
som tom verdi. Regionfeilen endret bare regiontellingen, ikke noe resultat.

**Dekning.** Universet er 25 til 37 selskaper per måned i 2010 til 2019 og
45 til 56 fra 2020. I 2010 til 2019 mangler 30 til 36 døde selskaper fra
kandidatlisten kurser hos Yahoo, altså omtrent like mange som er med. Fra
2020 krymper hullet, og i 2026 er det null. Torex og Orla mangler også,
fordi Yahoo bare har de siste ukene. Selskaper notert bare i Sydney er med i
analysen, men ikke kjøpbare.

**Tegn på overlevelsesskjevhet:** universet likevektet ga +9,6 % i året mot
+3,3 % for GDX og GDXJ 50/50, som eide selskapene som døde. Små selskaper slo
store nesten hvert år, med opptil 60 prosentpoeng (2015 og 2016). Det er det
skjevheten gir: de små som overlevde, er de som gikk bra.

**Port G1: ingen skift utover tilfeldighet.** Ingen av de fire egenskapene
(størrelse, momentum, særegen svingning, fall fra topp) har premier som
skifter mer enn tilfeldig når gull er regnet bort (p 0,33 til 0,45).
Autokorrelasjonen fra kvartal til kvartal er nær null eller negativ (−0,25
til +0,06), så det finnes ingen varighet å følge.

**Port G2: motor B er ikke bedre enn tilfeldig.** Etter kostnader −3,1 %
i året mot universet (hovedforskyvningen), −1,9 og −0,1 for de to andre.
Før kostnader persentil 39 av 1000 tilfeldige porteføljer. Motor D0 (lav
særegen svingning): −3,9 % netto, persentil 16. Den eneste positive
varianten er B med 10 selskaper (+1,6 % netto), men med ni varianter er én
positiv det tilfeldigheten gir.

**Kontroll av gull-låsingen.** For B virker den (korrelasjon med gull
+0,12). For D0 ikke fullt ut (−0,25). Låsingen lyktes ikke i 25 til 50 % av
kvartalene, og i 7 av 67 kvartaler ble en vekt litt over 20 % (høyst
21,1 %) etter omregningen. Med 8 selskaper og grenser på 7 til 20 % er
målet ofte uoppnåelig. Det må løses før motor C (bredere grenser, eller
låsing gjennom valget og ikke bare vektene).

**Hva fase 1 betyr:**

- Den billige veien er stengt: egenskaper regnet fra kurser har ikke
  varige premier, og faktormomentum virker ikke.
- Hypotesen om regnskap og reserver (kontantstrøm, soliditet, reserver,
  funn, geografi) er IKKE prøvd. Fase 1 kunne ikke måle dem.
- Testen er svekket av skjevheten: selskapene som døde i nedturen 2013
  til 2016, er de som ville vist hva markedet straffet. Et nei herfra er et
  svakt nei.
- Etter regelen satt før kjøring skal fase 2 nå stoppe eller snevres inn.
  Det er Frodes valg.

---

## 11. Fase 2, vei 2: forhåndsregistrering (03.12.2026 12:46)

Frodes valg 03.12.2026: «Kjør vei 2». Regnskapshypotesen prøves direkte med
motor C, bare der dekningen er god (regnskapsår 2018 til 2025, rebalansering
2020 til 2026). Alt i denne delen er satt FØR regnskapstallene er hentet.

### Data

- **Fase 2a:** regnskapstall fra SEC (XBRL) for selskapene som rapporterer
  dit, hentet med `regime_regnskap.py` til `serier/regnskap_sec.csv`. Bare
  årsrapporter (10-K, 20-F, 40-F). Kursene er de samme som i fase 1.
- **Fase 2b:** i tillegg tallene Cowork leser for hånd
  (`notater/bestilling_cowork_regime_fase2.md`): reserver, ressurser,
  produksjon, AISC, gullandel, antall gruver, land, letekostnad og oppkjøp,
  og Fraser-indeksen per land.
- **Punkt i tid:** et tall brukes først dagen etter at rapporten ble levert
  (SECs «filed», Coworks «publisert»). Brukes alltid den siste årsrapporten
  som var levert før dagen før rebalanseringen.
- **Valuta:** alt til dollar med valutakursen ved periodens slutt.

### Prisingen (avhengig variabel)

log(EV/EBITDA) ved hver månedsslutt, der EV er markedsverdi pluss gjeld
minus kontanter, og EBITDA er driftsresultat pluss avskrivninger fra siste
årsrapport. Bare EBITDA over null. Markedsverdi er aksjeantallet fra siste
rapport ganger kursen, rettet for splitter etter rapporten og for
ADR-forholdet. I 2b vises også EV per unse i reserve og ressurs, men den
avgjør ikke.

### Egenskapene (ingen av dem inneholder aksjekursen)

| Navn | Mål | Fase |
|---|---|---|
| storrelse | log inntekt i dollar | 2a |
| margin | EBITDA delt på inntekt | 2a |
| kontantstrom | (driftskontantstrøm minus investeringer) delt på inntekt | 2a |
| soliditet | (kontanter minus gjeld) delt på eiendeler | 2a |
| vekst | endring i inntekt i dollar fra året før | 2a |
| investering | investeringer delt på avskrivninger (selskapets egen B2) | 2a |
| reservelevetid | reserver delt på produksjon | 2b |
| kostnad | minus AISC (høy = lav kostnad) | 2b |
| geografi | produksjonsvektet Fraser-indeks | 2b |
| diversifisering | antall gruver i drift | 2b |
| spesialisering | gullandel av inntekt | 2b |
| funn | vekst i reserver og ressurser uten oppkjøp, delt på ressursene året før | 2b |

P/E og EV/EBITDA er prisen selv, så de står på venstre side og ikke blant
egenskapene.

### Motor C

- θ_k ved månedsslutt m: rangkorrelasjonen mellom prisingen og egenskap k på
  tvers av selskapene, minst 12 selskaper.
- Endringen: snittet av θ_k for de tre siste månedene (m−3 til m−1) minus
  snittet for de tolv før (m−15 til m−4). Måned m brukes ikke; den har
  rebalanseringsdagens kurs.
- Vekt per egenskap = endringen delt på summen av absoluttverdiene. Skår =
  sum av vekt ganger standardisert rang. Kjøp det markedet begynner å betale
  mer for.
- Porteføljeregelen fra del 9.4, 8 selskaper, kvartalsvis
  (februar, mai, august, november, og de to andre forskyvningene), samme
  kostnader.
- **Endret låsing** (lærdommen fra fase 1, der låsingen ikke lyktes i 25 til
  50 % av kvartalene): grenser 5 til 25 % per selskap. Går låsingen
  fortsatt ikke, byttes inntil tre ganger det svakest skårede selskapet på
  feil side av målet ut med det best skårede ikke-valgte på riktig side,
  innenfor reglene for størrelse og region. Vektene klippes på nytt etter
  omregning, så ingen vekt går over grensen.

### Portene

- **G3 (skifter prisene på egenskapene?):** kvartalssnittet av θ_k. Testtall:
  variansen i det rullende snittet over 4 kvartaler (8 er for langt med rundt
  30 kvartaler). Nullfordeling: 2000 sirkulære blokktrekk med blokker på 2
  kvartaler. Benjamini-Hochberg 10 % over egenskapene. «Skift finnes» hvis
  minst én består.
- **G4 (virker motor C?):** meravkastning mot universet (kjøpbare med
  regnskapstall, likevektet) etter kostnader over null for hovedforskyvningen
  og for medianen av de tre, før kostnader over 90-persentilen av 1000
  tilfeldige porteføljer med samme regler, OG bedre etter kostnader enn motor
  B kjørt på samme univers og periode. Kontroll: korrelasjonen mellom
  meravkastningen og gull under 0,2 i absoluttverdi.
- **Fase 2a er foreløpig og kan ikke stoppe prosjektet alene.** Fase 2b
  avgjør. Har 2a færre enn 15 selskaper med tall i snitt per måned, kjøres
  bare G3, og G4 venter på 2b.

### Hva vi kan forvente

Rundt 25 kvartaler og 20 til 50 selskaper. Testen har lav styrke: den kan
vise et tydelig ja eller et nei, men en svak effekt vil ikke kunne skilles
fra tilfeldigheter. 2020 til 2026 er dessuten for det meste en opptur i gull,
så regimet «overlevelse» er knapt med.

### Tillegg 05.12.2026, satt før noen resultater er sett

**Hvorfor:** Med taggene `regime_regnskap.py` hentet 03.12.2026, får bare 9
til 12 av de 27 selskapene EBITDA. Etter kravene til universet (kurs,
omsetning, inntekt over null) har bare 5 til 9 i måneden EBITDA over null.
θ krever 12, så fase 2a kan ikke kjøres slik den står. Årsaken er merkingen,
ikke regnskapene. Newmont, Barrick, AngloGold og Gold Fields viser ikke
driftsresultat i resultatregnskapet. Alamos, Aris, Caledonia, DRDGOLD og
IAMGOLD merker avskrivningene med tagger som ikke var med. B2Gold merker
inntekten med en tagg som ikke var med. Dette ble sett i en ren
dekningskjøring (`REGIME_BARE_DEKNING=1`), der verken θ eller portene
regnes ut.

**Endringer (gjelder fra nå, før første kjøring med θ):**

1. `regime_regnskap.py` henter i tillegg alle tagger i us-gaap og
   ifrs-full som passer et fast navnemønster (inntekt, driftsresultat,
   resultat før skatt, finanskostnader og -inntekter, avskrivninger,
   driftskontantstrøm, investeringer, kontanter, gjeld), bare fra
   årsrapportene. Frode eller Cowork må kjøre hentingen på nytt med `SEC_UA`.
2. **EBITDA, reserve:** der driftsresultat ikke rapporteres, er EBITDA lik
   resultat før skatt pluss finanskostnad minus finansinntekt pluss
   avskrivninger. Mangler finanspostene, regnes de som null. Hovedregelen
   (driftsresultat pluss avskrivninger) gjelder uendret der den kan brukes.
   Kilden telles og vises.
3. Presiseringer som del 11 ikke sa noe om:
   - Taggene for hvert begrep er listet i hodet på
     `sonde_kjor_regime_fase2a.py`. Inntekt og investering er den største
     av taggene; de andre bruker første tagg i en fast rekkefølge.
   - Rapporterer et selskap ingen gjeldstagg, regnes gjelden som null. Det
     telles.
   - Markedsverdien beregnes med kursen i Johannesburg der den finnes (de
     ordinære aksjene, slik SEC teller dem), ellers med kursen i New York.
     Kontrollen gir forholdet 10 for DRDGOLD og 1 for Gold Fields og
     Harmony, som det skal.
   - Universet krever inntekt over null, så utbyggere uten inntekt er ute.
     «Store» er de 10 med størst markedsverdi.
   - Δθ krever minst 2 av de 3 nye og minst 9 av de 12 gamle månedene.
     Ellers får egenskapen vekt 0.
   - Motor B i G4 er faktormomentum med fase 1-egenskapene, regnet på samme
     univers og kjørt på nøyaktig de samme rebalanseringene som motor C.
     Faktormomentum på de seks regnskapsegenskapene vises også, men avgjør
     ikke.
   - G4 kjøres hvis universet har minst 15 kjøpbare selskaper i snitt per
     måned fra januar 2020.
4. **Tilleggskontroll for G3, avgjør ikke:** samme test med blokker på 4
   kvartaler. Regnskapstallene byttes én gang i året, så θ henger mekanisk
   sammen innen et år. Med blokker på 2 kan G3 derfor bestå av den grunn
   alene. Består G3 bare med blokker på 2, sies det.

**Kjent hull etter dekningskjøringen:** Gold Fields og Buenaventura har ingen
årsrapport for 2025 i SEC-filen. De faller derfor ut fra juli 2026,
når 2024-rapporten blir eldre enn 550 dager. Centerra har ingen etter 2023.

### Rettelser 05.12.2026 14:29, etter en kontroll av tallene og før θ og portene

Cowork hentet SEC-tallene på nytt 05.12.2026 14:00 (18 485 fakta). Nå har
10 til 17 selskaper i måneden EBITDA over null. Før hovedkjøringen ble
inntekt, EBITDA, avskrivning og investering kontrollert per selskap og år.
θ og portene var ikke regnet.

- **Avskrivning:** SSR 2018 og 2019 fikk 0,5 mill. dollar (en delpost) i
  stedet for 108 mill. dollar, og Caledonia 1,2 mill. i stedet for 4,6.
  Regel: den største av avskrivningstaggene, og
  AdjustmentsForDepreciationExpense er lagt til.
- **Inntekt:** Seabridge, som er en utbygger, kom inn med 72 000 kanadiske
  dollar i renteinntekt ført som inntekt. Regel: universet krever minst
  50 mill. dollar i inntekt.
- **Ikke rettet:** Agnico Eagle fører et beløp nær inntekt minus
  produksjonskostnad som driftsresultat (ProfitLossFromOperatingActivities).
  Marginen blir derfor for høy (0,81 i 2019). Ingen generell regel fanger
  dette uten å treffe andre, så det står som en kjent feil. Barricks margin
  for 2019 (0,90) skyldes engangsgevinster i resultatet før skatt. Det er
  svakheten ved reserveregelen som er nevnt over.

## 12. Resultat av fase 2a (05.12.2026 14:32)

Kjørt med `sonde_kjor_regime_fase2a.py` etter del 11, tillegget og
rettelsene. Utskriften står i `sonder/regime_fase2a.txt`. Fase 2a er
foreløpig og stopper ikke prosjektet alene.

**Dekning.** 14 til 19 selskaper i universet per måned fra 2019, og 17,6
kjøpbare i snitt fra 2020. Det holder til G4. Men bare 10 til 17 har EBITDA
over null, og θ krever 12. θ finnes derfor stort sett først fra høsten
2020, og motor C kan handle først i juni til august 2021: 21 kvartaler per
forskyvning, ikke 25. Universet er de som overlevde og rapporterer til SEC.
Det steg 25 %/år mot 19 % for GDX/GDXJ, så det er ikke sektoren.

**θ (hva markedet betaler for), snitt over perioden:** høyere margin gir
lavere EV/EBITDA hvert eneste år, mellom −0,34 og −0,87. Det er i stor
grad mekanisk: EBITDA står både i marginen og under brøkstreken i prisingen,
så selskaper med høy margin får lav multippel uten at markedet «betaler»
noe for det. Kontantstrøm (−0,22), soliditet (−0,24) og vekst (−0,25) er
også negative i snitt. Størrelse svinger rundt null (fra −0,37 til +0,48
per kvartal).

**Port G3: består etter reglene, men er svak.** Margin (p 0,013) og
kontantstrøm (p 0,032) består med blokker på 2 kvartaler etter
Benjamini-Hochberg. Med blokker på 4, som tar hensyn til at
regnskapstallene byttes én gang i året, består ingen (margin p 0,054, de
andre 0,12 til 0,29). Det var dette tillegget varslet om: skiftet som
finnes, kan være det mekaniske årsmønsteret og ikke regimer.

**Port G4: består ikke.**

| Motor, 8 selskaper | Netto over universet, hovedforskyvning | Median av tre | Persentil mot tilfeldige |
|---|---|---|---|
| C | +3,4 %/år | −5,4 | 78 |
| B (fase 1-egenskaper) | −8,0 | −5,1 | 3 |
| B på regnskapsegenskapene | −4,6 | −4,6 | 15 |

Motor C slår motor B og er over null i hovedforskyvningen. Men i de to
andre forskyvningene ligger den 5 til 9 prosentpoeng under universet, og
før kostnader når den bare 78-persentilen av tilfeldige porteføljer (kravet
er 90). Resultatet i hovedforskyvningen er dermed ikke til å skille fra
flaks. Korrelasjonen med gull er +0,21, så låsingen holder heller ikke
helt. Låsingen lyktes ellers i alle kvartaler (motor C trengte 5 bytter i alt), så
grensene fra del 11 løste fase 1-problemet.

**Hva det betyr.** Med SEC-tallene alene finnes det ingen gevinst av å
følge endringen i hva markedet betaler for. Det er ikke det samme som at
hypotesen er feil:
- Utvalget er lite (17 selskaper og 21 kvartaler).
- Margin-θ er delvis mekanisk.
- Egenskapene hypotesen egentlig handler om (reserver, kostnad, geografi,
  funn, spesialisering og diversifisering) er ikke med ennå. De kommer i
  fase 2b.

Det ærlige utgangspunktet for 2b er likevel en skeptisk forventning. Får
ikke 2b et tydeligere resultat enn 2a, bør motor C legges bort.

**Forslag til fase 2b (avgjøres av Frode før data):** bytt margin ut med en
egenskap som ikke deler EBITDA med prisingen, for eksempel kostnad (AISC),
som allerede står i 2b. Behold G3 med blokker på 4 som hovedtest, siden
blokker på 2 er for løse når tallene byttes årlig.

## 13. Fase 2b: Frodes valg og forhåndsregistrering (05.12.2026 14:37)

Frode 05.12.2026: «Kjør og følg din anbefaling». Begge forslagene fra del 12
gjelder. De er satt før Coworks tall for 2b finnes; bare Newmont 2022 til
2025 er ført, og Fraser-fila er tom.

1. **Margin ut.** Den deler EBITDA med prisingen og gir derfor en mekanisk
   negativ θ. Kostnad (minus AISC) står allerede blant egenskapene og tar
   plassen som mål på lønnsomhet. Egenskapene i 2b er storrelse,
   kontantstrom, soliditet, vekst og investering fra SEC, og
   reservelevetid, kostnad, geografi, diversifisering, spesialisering og
   funn fra Coworks tall. Det er 11 i alt.
2. **G3 avgjøres med blokker på 4 kvartaler**, og Benjamini-Hochberg på
   10 % brukes over de 11. Blokker på 2 vises, men avgjør ikke.

**Presiseringer, satt nå:**
- Universet er 2a-universet pluss kravet om en rad i
  `config/regime_manuell.csv` som var publisert. Selskaper uten Coworks tall
  er ute av 2b, så 2b-universet blir aldri større enn 2a-universet: rundt
  20 selskaper.
- Punkt i tid: en rad brukes fra dagen etter «publisert», og bare hvis den
  er publisert senest to dager før rebalanseringen. Raden er høyst 450
  dager gammel. Fraser-tallene følger samme regel.
- Geografi krever en indeks for minst 80 % av produksjonen. Finnes ikke
  delstaten i Fraser-fila, brukes landet foran skråstreken.
- Funn = (R&R i år − R&R i fjor − oppkjøpt) / R&R i fjor, der R&R er
  reserver pluss målte og indikerte pluss antatte. For 2018 mangler
  fjoråret, så funn starter med regnskapsåret 2019.
- G4, motor B og dekningskravet er som i 2a: minst 15 kjøpbare i snitt fra
  januar 2020, og minst 12 selskaper per θ.
- Til informasjon, avgjør ikke: EV per unse i reserve og i R&R.

**Hva som trengs:** 2b kan bare gi svar hvis Cowork fører tallene for
selskapene i 2a-universet. De 21 er, etter hvor lenge de var med: Agnico
Eagle, Alamos, Eldorado, Coeur, Barrick, SSR Mining, McEwen, Harmony,
Newmont, Kinross, IAMGOLD, Fortuna, Equinox Gold, Gold Fields,
Buenaventura, DRDGOLD, Caledonia, Centerra, Aris Mining, AngloGold Ashanti
og Allied Gold. De skal føres for 2018 til 2025, og i tillegg trengs Fraser
for landene deres. Selskapene i Sydney og de døde selskapene i bestillingen
kan ikke brukes i 2b, fordi de mangler SEC-tall. Feltet `letekostnad_musd`
brukes ikke og kan stå tomt.

Prøvekjøring på Newmont (bare dekningsmodus): reservelevetid 16,1 til 24,5
år, kostnad −1 211 til −1 609, funn −0,14 i 2023 (Newcrest regnet bort som
oppkjøp). Sonden: `sonde_kjor_regime_fase2b.py`.

### Tillegg 05.12.2026 15:19, før 2b er kjørt (svar på Coworks spørsmål)

- **Funn for selskaper som oppgir M&I inklusive reserver** (Eldorado,
  Barrick, SSR, Aris): R&R = M&I inklusive + antatte. Det er den samme
  størrelsen som reserver + M&I eksklusive + antatte, og ingenting trekkes
  fra eller anslås. Cowork fører det inkluderte tallet i en ny kolonne,
  `ressurser_mi_inkl_moz`, sist i raden.
- **Tomt `oppkjoept_moz`** betyr ukjent, og da mangler funn det året. 0
  betyr ingen oppkjøp.
- **AISC:** selskapets eget hovedmål godtas (by-product, co-product eller per
  solgt unse), og målet holdes likt innen selskapet. AISC per
  gullekvivalent godtas når gullandelen av inntekten er minst 0,80, merket i
  `merknad`. Ellers står feltet tomt.

### Tillegg 05.12.2026 15:42, før 2b er kjørt (svar på Coworks spørsmål om GEO)

- **Produksjon i gullekvivalenter (GEO)** godtas når gullandelen av
  inntekten er minst 0,80, merket i `merknad`, som for AISC.
- **Reserver og ressurser i GEO godtas ikke.** De står tomme. Grunnen:
  GEO regnes med metallprisene det året, så tallet endrer seg uten at noe er
  funnet, og funn sammenligner år mot år. Er gull oppgitt for seg ved siden
  av GEO, brukes gulltallet.
- **Samme grunnlag innen selskapet er viktigere enn tilskrevet andel.** Alle
  egenskapene fra Coworks tall er forholdstall, andeler eller antall
  (reservelevetid, kostnad per unse, landandeler, gruver, gullandel, funn).
  Oppgir et selskap både produksjon og reserver for 100 % av en gruve, kan
  begge føres for 100 %, merket. Forholdet blir det samme.
- **Avrundede tall** som selskapet selv oppgir, godtas når avrundingen er
  under 5 % av tallet, merket «avrundet».

### Innsnevring 05.12.2026 16:02, Frodes valg, før 2b er kjørt

Frode 05.12.2026: «Be cowork bare fullføre de fire feltene». For de 9
selskapene som gjenstår, føres bare `publisert`, `aisc_usd_oz`,
`produksjon_koz` og `reserver_moz`. Hullene i de 12 som er ført, fylles
ikke, og Fraser føres ikke.

**Konsekvens:** 2b blir i praksis en test av kostnad og kanskje
reservelevetid, ved siden av de fem egenskapene fra SEC. Geografi får ingen
tall. Spesialisering, diversifisering og funn når neppe 12 selskaper.
Kinross og Gold Fields får ikke reservelevetid, fordi produksjonen deres er
i gullekvivalenter og gullandelen ikke fylles. Hypotesen om geografi,
diversifisering, spesialisering og funn blir altså ikke prøvd.

**Endring i G3, satt nå:** Benjamini-Hochberg brukes bare over egenskapene
som har θ i minst 8 kvartaler. En egenskap uten tall er ingen test, og å
telle den med ville bare gjort kravet strengere for de andre. Motor C og
G4 er uendret: en egenskap uten θ får vekt 0.

### Dekning med alle 21 selskaper (05.12.2026 19:12): 2b ikke kjørt

Coworks tall for alle 21 er ført (151 rader). Kravet for θ er 12 selskaper
med både prising og egenskapen. Kostnad når det i bare 11 spredte måneder,
og reservelevetid aldri. Spesialisering, diversifisering og funn får 2 til
7 selskaper, og geografi har ingen tall. Ingen av egenskapene fra Coworks
tall kan derfor brukes i G3 eller motor C. Fase 2b er ikke kjørt. Grensen
på 12 senkes ikke etter at dekningen er sett.
