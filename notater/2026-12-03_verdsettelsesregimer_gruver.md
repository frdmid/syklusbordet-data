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
