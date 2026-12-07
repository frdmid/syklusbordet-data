# Bred leting etter nattsignaler for Orkla, Elkem og Norske Skog

07.12.2026, Claude Code. Sonder: `sonde_kjor_leadlag_bredt.py` og
`sonde_kjor_bredt_oppfolging.py`. Tall: `sonder/leadlag_bredt.json`,
`sonder/bredt_oppfolging.json`. Ingenting er registrert.

## Spørsmålet

Frode 07.12.2026: «Søk etter liknende kortsiktige signaler for Orkla, Elkem og
Norske Skog. Let bredt etter mulige signaler for en lead lag strategi.» Og
underveis: «dette er aksjer som kan være inverse med Nasdaq og generell
risk-on. Får flows når det ikke er andre fristende investeringer.»

## Hva som ble målt

150 celler, altså signal mot aksje, i tre familier. Alle krever at signalet er
FERDIG før Oslo åpner:

1. Kinesiske futures, dagsøkten 02:00 til 08:00 norsk vintertid: cellulose
   (SHFE), palmeolje og jernmalm (DCE), sukker, rapsolje, ferrosilisium og
   silikomangan (ZCE), industrisilisium og polysilisium (GFEX),
   armeringsstål (SHFE), CSI 300 som kontroll.
2. Den amerikanske økten dagen før, ferdig 22:00 norsk tid: Suzano,
   International Paper, Packaging Corp, Smurfit Westrock, staples-ETF,
   Mondelez, General Mills, Hershey, Daqo, First Solar, og SPY, QQQ, gull og
   statsobligasjoner som kontroller.
3. Kveldsvinduet i Yahoo-futures, 17:00 til siste kurs før 09:00: aluminium,
   kakao, sukker, kaffe, hvete, tømmer.

Målaksjer: Orkla, Elkem, Norske Skog. Kontroller i hver celle: Norsk Hydro og
Borregaard, pluss de to andre målaksjene. Hvert par var spesifisert FØR
kjøringen; resten av tabellen er kontrollen. Kravet var hevet til t 3,5, fordi
150 celler med krav om 2,0 ville gitt rundt tre tilfeldige treff.

**Kakao, sukker og kaffe kan ikke være nattsignaler.** De har 1149, 574 og
1153 timesbarer i de 14 nattetimene på 730 dager, mot 4574 for aluminium.
Vinduet deres er i praksis 17:00 til ICE-lukk rundt 19:00 til 20:00, og det
står i tabellen. Samme innvending som TTF fikk 01.12.2026.

## Ett treff av 150: Daqo mot Elkems økt

Daqo New Energy (DQ), kinesisk polysilisium notert i USA, stenger 22:00 norsk
tid, elleve timer før Oslo åpner.

| | |
|---|---|
| signalet | Daqos økt dagen før, standardavvik 3,97 % |
| Elkems økt | b 0,047, t 3,73, 2184 dager fra 22.03.2018 |
| med First Solar og SPY i samme regresjon | b 0,049, **t 3,51** |
| gapet | b 0,031, t 4,21, altså 60 % av responsen i økten |
| 1,0 sd (3,97 %) | 548 handler, treff 54,0 %, netto **+0,234 %**, p 0,033 |
| 0,5 sd | 1173 handler, netto +0,174 %, p 0,065 |
| 1,5 sd | 254 handler, netto +0,348 %, p 0,019 |
| første halvdel 2018 til 2022 | 336 handler, netto +0,286 % |
| andre halvdel 2022 til 2026 | 212 handler, netto +0,152 %, p 0,19 |
| uten de tre beste | 545 handler, netto +0,183 % |

Alt etter 0,073 prosent kostnad. Kontrollene er svakere: Orkla t -0,13,
Norske Skog +0,63, Hydro +1,84, Borregaard +2,63. K7 bestått i alle fire deler.

> **AVGJORT SAMME DAG, 13:55: NEI.** `sonde_kjor_daqo_elkem.py` maalte dette
> som en registreringssonde med bare LANGE handler og terskelen valgt paa
> treningsperioden. Den bestod ikke. Se avsnittet nederst.

**Dette er en kandidat, ikke en regel.** Den kom ut av 150 celler, andre
halvdel er klart svakere enn den første, og signalet er et enkeltselskap med
nesten 4 prosent daglig standardavvik. Skal den registreres, må den måles som
en ny regel med egen startdato og krav om 30 nye handler, slik alu-regelen ble.

## Det som IKKE virker

- **Cellulose mot Norske Skog:** t 0,50 på økten. SHFE-cellulose treffer
  Hydro (t 2,61) hardere enn Norske Skog. Papirkjeden gir ingenting.
- **Amerikansk emballasje mot Norske Skog:** International Paper er sterkest
  med t 2,50, Packaging Corp 1,33, Smurfit Westrock 1,44, Suzano 0,38.
- **Mat og drikke mot Orkla:** staples-ETF t 0,34, Mondelez 0,45, General
  Mills 0,49, Hershey -0,01. Orklas natt ligger i gapet, ikke i økten, akkurat
  som `sonde_kjor_leadlag_norden.py` forutsa for et tykt papir (13,3 millioner
  euro per dag mot Elkems 2,2 og Norske Skogs 0,7).
- **Kinesisk silisium mot Elkem:** industrisilisium t 2,15 og ferrosilisium
  2,04, som 02.12.2026, altså uendret under 3,5. Silikomangan -0,26 og
  polysilisium 1,76.
- **Palmeolje, sukker, rapsolje mot Orkla:** alle under 1,1 på økten. Det de
  treffer er Hydro (palmeolje t 4,08, gap 11,06), og da er det kinesisk
  risikostemning og ikke matvarer.

## Frodes hypotese: inverse med Nasdaq

**Over natten: nei.** Målt mot et likevektet snitt av øktene til 15 ekte
Oslo-aksjer er Orklas relative b mot forrige Nasdaq-økt +0,000 med t 0,01.
Elkem +0,012, Norske Skog +0,056, Hydro -0,003. Ingen rotasjon over natten.

**En feil som måtte rettes først:** første utgave brukte OSEBX-økten som
markedsmål, og fikk da Orkla -0,210 med t -10,2. Det var et artefakt.
Yahoos `OSEBX.OL` har median |gap| på 0,004 prosent, altså er ÅPNINGEN FORRIGE
LUKK, så indeksens «økt» inneholder gapet: OSEBX får b 0,323 med t 15,9 mot
forrige SPY-økt der enkeltaksjene har rundt null. Trekker man den fra, blir
alle aksjer kunstig negative. **OSEBX.OL skal ikke brukes til noe som
involverer åpningskursen.** Lukkekurser er i orden.

**Over uker: hypotesen er riktig om Orkla, men mekanismen er lav beta.**
På 20 dagers ikke-overlappende blokker, bare lukkekurser:

| | minus OSEBX mot Nasdaq | beta mot OSEBX | resten mot Nasdaq |
|---|---|---|---|
| Orkla | **-0,400, t -4,69** | **0,14** | -0,075, t -0,99 |
| Elkem | +0,514, t +3,65 | 1,50 | +0,317, t +2,23 |
| Norske Skog | +0,055, t +0,25 | 0,94 | +0,086, t +0,39 |
| Norsk Hydro | +0,182, t +1,64 | 1,22 | +0,098, t +0,88 |
| Borregaard | -0,168, t -1,45 | 0,49 | +0,023, t +0,20 |

Orkla taper mot OSEBX når Nasdaq stiger og vinner når Nasdaq faller, med
t -4,69. Men betaen mot OSEBX er 0,14, og når den er regnet bort, er det
ingenting igjen: t -0,99. Hypotesen reduseres altså til at **Orkla er et
lavbetapapir i en syklisk indeks**. «Får flows når det ikke er andre fristende
investeringer» ville vist seg som noe UT OVER beta, og det gjør det ikke.
Elkem er det motsatte, og litt mer Nasdaq-følsom enn betaen tilsier (t 2,23),
som passer med Daqo-funnet. Uansett er dette SAMTIDIG og ikke ledende, så det
kan ikke handles på åpningen.

## Et biprodukt: Borregaard

Borregaard var bare kontroll, men gjør det de tre målaksjene ikke gjør:

- forrige Nasdaq-økt mot Borregaards økt: b 0,104, t 3,79, og 3,70 relativt
  til kurven. Forrige SPY-økt: t 3,39.
- «defensiv minus syklisk» (XLP minus QQQ dagen før): b -0,090, t -3,05, og
  889 handler på 1,0 sd med netto +0,120 % og p 0,041.

> **AVGJORT SAMME DAG, 14:10: NEI, OG BORREGAARD ER STENGT.** Prøven ut av
> utvalget (`sonde_kjor_borregaard_prove.py`) ga 332 lange handler, 47,0
> prosent treff og -0,088 prosent netto i 2020 til 2026, mot 58,7 prosent og
> +0,307 i 2012 til 2019. Driften er borte i den nyere perioden.

Det er en replikasjon av tverrsnittsfunnet 01.12.2026: tynne papirer priser
natten inn gjennom ØKTEN. Borregaard omsetter 1,1 millioner euro per dag. Dette
er IKKE en kandidat herfra, fordi paret ikke var spesifisert før kjøringen og
kom ut av en kontrollkolonne. Det er et spørsmål som fortjener en egen sonde
med kriterier skrevet først.

## Hva som bør skje

1. Daqo mot Elkem er den eneste kandidaten. En registreringssonde med egen
   startdato, grense i standardavvik og krav om 30 handler kan avgjøre den.
2. Borregaard mot forrige amerikanske økt er det nest mest interessante, og
   er helt umålt som en egen hypotese.
3. Orkla har ingen nattkandidat. Det tykke papiret priser natten inn i
   åpningen, og det er samme svar som for Equinor.
4. Norske Skog har ingen nattkandidat i det som finnes gratis. Cellulose,
   emballasje og tømmer er alle under kravet.

## Etterskrift 07.12.2026 13:55: Daqo bestod ikke registreringssonden

`sonde_kjor_daqo_elkem.py`, Frodes valg «Ja, mål Daqo». Tre ting var strengere
enn i screeningen: bare LANGE handler (Frode shorter ikke), standardavviket
regnet på treningsperioden alene i stedet for hele historikken, og
holdeperioden etter 31.08.2022 skilt ut.

Terskelvalget fulgte regelen i K2 og landet på 2,0 standardavvik, altså en
fast grense på **9,10 prosent** i Daqo over en dag. Det var den eneste
terskelen som ga både minst 25 lange handler og netto over +0,20 prosent i
treningen.

| | lange handler | treff | netto | p |
|---|---|---|---|---|
| 1,0 sd i treningen | 148 | 51,4 % | +0,194 % | 0,40 |
| 2,0 sd i treningen (valgt) | 39 | 56,4 % | +0,516 % | 0,26 |
| hele historikken | 50 | 54,0 % | +0,409 % | 0,34 |
| holdeperioden etter 08.2022 | 11 | 45,5 % | +0,027 % | 0,73 |
| uten de tre beste | 47 | 51,1 % | +0,159 % | 0,50 |
| med 0,10 % spread i tillegg | 50 | 52,0 % | +0,309 % | 0,44 |
| Daqo og JinkoSolar i snitt | 49 | 55,1 % | +0,456 % | 0,28 |

K1 nei (p 0,34, kravet var under 0,10), K3 nei (holdeperioden er død), K7 nei
(6,2 handler per år, så kravet om 30 nye ville tatt fem år). K2, K4, K5 og K6
bestod.

**Hvorfor screeningen pekte feil:** t 3,73 var ekte som regresjon, men
regresjonen bruker begge retninger. Den lange halvdelen alene har treffrate
rundt 54 prosent på 50 handler, som ikke kan skilles fra tilfeldighet. Det
toveis-tallet +0,234 prosent var altså i stor grad båret av SHORT-siden, som
Frode ikke handler. På 0,5 sd er den lange halvdelen 47,8 prosent treff mot
+0,174 prosent netto toveis, og det er den samme historien.

**Lærdom til neste screening: mål den lange halvdelen med én gang.** En
regresjon på begge retninger overdriver hva en kjøpsregel kan hente, og den
feilen kostet en runde her.
