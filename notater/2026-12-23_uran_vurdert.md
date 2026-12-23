# Uran vurdert mot bordet, 23.12.2026

Skrevet av Claude Code (Syklusbord-økten) på Frodes bestilling, etter at han
leste Goehring & Rozencwajg sitt kvartalsbrev for tredje kvartal 2026, datert
21.12.2026. Uran er den sterkeste anbefalingen i brevet, og bordet sier noe
annet. Dette notatet måler hvem som har rett i hva.

**Dette er en vurdering, ikke en registrert regel og ingen beslutning.** Ingen
skår, terskel eller rutine er endret. Championen er fryst fra 07.10.2026 og
berøres ikke.

## Kort konklusjon

Begge har rett, om forskjellige ting, og det lar seg tallfeste.

- Bordet har rett i at uran er **historisk dyrt**: 91. persentil av 467
  måneder siden 1988. Det tallet er robust og henger ikke på metodevalg.
- Brevet har rett i at prisen er **under insentivprisen**: 98,50 dollar i
  kontraktpris mot deres 112 til 144. Bordet har ingen skår for dette, og det
  er hele forskjellen mellom de to verktøyene.
- Av de tre bevisene brevet fører for uran, holder **ett** mot bordets data,
  **ett faller**, og **ett er delt**.

## Datagrunnlag og metode

- Bordet: `dashbord/data.json` bygget 16.12.2026, serier til november 2026.
  Uranserien er spotpris i USD per pund U3O8, månedsslutt, snittet av UxC og
  TradeTech slik Cameco publiserer det, historikk fra 1988. Kilde oppgitt i
  segmentets eget notat.
- Hele realprisserien: `serier/priser_mnd.csv`, 467 måneder, deflatert med
  amerikansk KPI som resten av bordet.
- Kontraktprisen: `marked/uran_kontrakt` i data.json, serie fra 1996-03.
- Aksjekurser: Yahoo månedsbarer, utbyttejustert, dato lest i børsens egen
  tidssone. Forholdstallet aksje delt på uranpris har vilkårlig nivå; bare
  persentilen i papirets egen historikk betyr noe.

## 1. Prisnivået: bordet har rett, og tallet er robust

Realpris 89,8 USD/lb, **91. persentil av 467 måneder**. Bare 40 måneder har
vært dyrere, i to klynger: 2006 til 2011 og 2023 til i dag. Toppen er 219,3 i
juni 2007, bunnen 13,7 i desember 2000.

| Tiår | Median realpris | Spenn |
|---|---|---|
| 1990-tallet | 22,9 | 17,9 til 35,5 |
| 2000-tallet | 36,8 | 13,7 til 219,3 |
| 2010-tallet | 50,0 | 25,1 til 110,8 |
| 2020-tallet | 62,0 | 32,1 til 109,2 |
| November 2026 | 89,8 | |

Dette er rå A, ikke detrendet, så det er ikke utsatt for metningsproblemet
`sonde_kjor_trendvindu` målte 23.12.2026.

**Men detrendet A for uran er det mest vindusfølsomme tallet på hele bordet:**
28 med voksende vindu, 7 med tjueårsvindu, **80 med tiårsvindu**. Største
spredning av alle 18 segmenter i sonden. Grunnen ligger i tabellen over: et
tiårsvindu dekker bare oppgangen fra 18 til 90 dollar, trendlinjen blir bratt,
og dagens pris havner under den. **Enhver påstand om at uran er billig mot
trenden, er et valg av periode og ikke en måling.** Rå A har ikke det
problemet.

## 2. Kontraktspreaden: brevets argument faller

Brevet skriver at spot handler til «a considerable 10% discount to the
long-term contract price», og bruker det som bevis på at spekulativ interesse
er borte.

Bordet sporer nøyaktig dette:

| Mål | Verdi |
|---|---|
| Spot | 89,78 |
| Langsiktig kontraktpris | 98,50 |
| Spread | −8,9 % |
| **Historisk median siden 1996** | **−11,2 %** |
| Dagens persentil | 57 |
| Kontraktprisen siste 12 mnd | +14,5 % |

Rabatten er **smalere enn den historiske medianen**, ikke uvanlig stor. Det
virkelig unormale var utgangen av 2023, da spot sto 33,8 prosent **over**
kontraktprisen. Dette argumentet holder ikke mot bordets egne data.

Merk at kontraktprisen opp 14,5 prosent på tolv måneder derimot stemmer med
brevets framstilling, og at den er en viktigere pris enn spot: det meste av
uranet selges på langsiktige kontrakter, og spot er et tynt marked.

## 3. Aksjer mot metallet: delt, og avhenger av papiret

Brevet hevder uranaksjene er på laveste verdsettelse mot NAV siden
oppgangen startet i 2018. NAV kan ikke måles herfra, men frakoblingen mellom
aksje og metall kan:

| Papir | Forhold aksje/uranpris | Persentil i egen historikk | Historikk fra |
|---|---|---|---|
| Sprott Uranium Miners (URNM) | 0,42 | **13** | 2019-12 |
| Sprott Physical Uranium Trust | 0,29 | 65 | 2011-12 |
| **Cameco (CCJ)** | 0,73 | **89** | 2011-12 |

De brede gruvene støtter brevet. Cameco, det største og mest likvide navnet og
ett av bordets tre uranpapirer, gjør det ikke: forholdet har falt fra 1,42 i
april 2026 til 0,73, men snittet 2016 til 2020 var 0,33 til 0,42. Cameco er
fortsatt rundt dobbelt så dyr mot uranprisen som før oppgangen.

To forbehold: URNM har bare historikk fra desember 2019, så påstanden «siden
2018» kan ikke testes der, og referanserammen blir boomen 2021 til 2024.
Cameco eier nå Westinghouse, så forholdet forurenses av virksomhet som ikke er
uran.

## 4. Tilbudssiden: her er bordet enig med brevet

B2 er **73** med capex delt på avskrivninger på **1,18** (2025). Det er en av
de bedre tilbudsskårene på bordet, mot 0 for kobber og jernmalm, 49 for kull
og 63 for aluminium. Bordet sier altså at uranindustrien investerer lite i
forhold til hva den sliter ned.

Det er samme observasjon som ligger under brevets hovedargument: industrien
må skaffe 109 millioner pund årlig produksjon fra gruver som ikke er i drift
innen 2035, rundt 60 prosent av dagens industriproduksjon, og de regner at
det krever 112 dollar per pund om alt leveres på plan og 144 ved 80 prosent
leveringsgrad.

## 5. Resten av bordets uranskår

| Skår | Verdi |
|---|---|
| A rå | 8,6 |
| A detrendet | 28,1 |
| A rullerende | 9,2 |
| B2 | 73,0 |
| D | 42,1 |
| Port | åpen |
| Flagg / oppsikt | nei / nei |
| Trend | bekreftet opp, +14,2 % på 12 mnd |

Papirene: Cameco D 59,8 (ned 48,3 %), Energy Fuels D 42,1 (ned 75,7 %),
Sprott Physical D 22,4 (ned 19,0 %).

## Hva dette betyr praktisk

Bordet gir ikke grunnlag for å kjøpe uran som bunnkjøp. Det er ikke et
bunnkjøp i brevets framstilling heller: de argumenterer med insentivpris og
frakobling, ikke med at råvaren er billig mot sin egen historikk.

**Kjøper Frode uran, skjer det på brevets logikk og ikke på bordets.** Det bør
i så fall stå uttalt, slik at ingen senere leter etter støtte i bordet som
ikke finnes der. Av brevets tre bevis holder tilbudsargumentet mot bordets
data, kontraktspread-argumentet gjør det ikke, og aksjeargumentet avhenger av
om man kjøper de brede gruvene eller Cameco.

## Kjent svakhet i datagrunnlaget

Gjennomgangen 11.11.2026 punkt 11 noterte at uranraden i
`uran_futures_uke.csv` byttet fra futures til Sprott-spot 04.11, og at bruddet
burde stå som en egen kolonne (`kilde`) i fila, så en senere sonde ikke
blander de to. Det er ikke gjort. Det gjelder kontrollfila for ukesprisen, ikke
månedsserien som er brukt her, men bør rettes før noen kjører en sonde på
uranprisen.
