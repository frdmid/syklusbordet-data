# Protokoll: regimeforankret detrending i Ad

**Registrert 23.12.2026. Kriteriene under er skrevet FØR første kjøring og
flyttes ikke etterpå.** Endres noe her etter at en kjøring er gjort, skal
endringen stå som et eget datert tillegg nederst, ikke som en rettelse i
teksten over.

Bestilt av Frode 23.12.2026, etter at `sonde_kjor_regimeforankret_ad.py` viste
at en enkel regimeforankret detrending fjerner metningen i oljeservice, Ad fra
98 til 30, men ikke endret noen segmenters dom i dag.

---

## 1. Hva som undersøkes, og hva som ikke gjør det

**Undersøkes:** om måten realprisen detrendes på kan styrke eksisterende
signaler eller finne nye for de 18 råvaresegmentene.

**Undersøkes ikke:** Championen. De 16 fryste kodefilene fra 07.10.2026 endres
ikke av denne protokollen, uansett utfall. Viser en regel seg bedre, blir den
en Challenger med egen startdato, eller en egen modell med egne regler.

Frode presiserte 23.12.2026 at undersøkelser ikke trenger å tilfredsstille
bordets regler, og at vi kan bygge en annen modell hvis vi finner noe. Denne
protokollen er derfor ikke bundet til bunnsonen, terskelen på 80 eller kravet
om to komponenter. Den er bundet til å ikke lure oss selv.

---

## 2. Test null: predikerer Ad noe i det hele tatt?

**Dette kjøres først, alene, og avgjør om resten er verdt å gjøre.**

Bordets bevisgrunnlag er flaggbasert, og det er sju makroklynger på 40 år. Som
kontinuerlig skår har Ad derimot omtrent 8 700 segmentmåneder. Hvis dagens Ad
ikke har prediktiv kraft som skår, er det å sammenligne detrendingsvarianter å
sammenligne nyanser av ingenting.

Test null består dersom **R0** (dagens metode, definert i §3) oppfyller alle
tre:

- **T0a** Gjennomsnittlig rangkorrelasjon på gruppenivå mot primærmålet i §4
  er minst **+0,10**, med forventet fortegn: høy Ad betyr billig, altså høyere
  avkastning framover.
- **T0b** Det holder i **begge** halvdelene av segmentsplitten i §5.
- **T0c** Det ligger utenfor 5 til 95 prosent av kontroll C1 i §6.

Faller test null, stopper undersøkelsen der, og det er i seg selv et resultat
verdt å loggføre: bordets Ad fungerer da som flaggkomponent eller ikke i det
hele tatt, men ikke som skår.

---

## 3. Regelfamilien, lukket

**Fem regler, ikke flere. Parametrene under er fastsatt nå og justeres ikke
etter at resultater er sett.** Kommer det en sjette idé underveis, hører den
hjemme i en ny protokoll med egen startdato, ikke i denne.

| Regel | Beskrivelse | Parametre |
|---|---|---|
| **R0** | Dagens metode. `expanding_pct_detrend`: rett linje på hele det voksende vinduet, persentil av residualet. | `minn = 60` |
| **RA** | Ingen detrending. Rå A, persentil av realprisen selv. **Gulvet.** | `minn = 60` |
| **R1** | Rullende 20 års vindu, ellers som R0. | `vindu = 240`, `minn = 60` |
| **R2** | Regimeforankret, kontrollkartregel. Brudd når residualet overstiger K ganger regimets egen residualspredning. Kaldstart under 36 måneder faller tilbake på R0. | `K = 3,0`, `min_regime = 36` |
| **R3** | Bayesiansk online changepoint detection. Hasard `1/λ`, gaussisk observasjonsmodell på førstedifferansen av log realpris. Persentilen regnes på vinduet gitt av MAP-løpelengden. Kaldstart som R2. | `λ = 120` (prior forventet regimelengde 10 år), `min_regime = 36` |

**RA er med med vilje.** Predikerer rå A like godt som enhver Ad, er hele
detrendingsapparatet pynt. Det er et mulig utfall og skal kunne rapporteres.

`K = 3,0` er valgt som midtverdien av de tre som ble prøvd 23.12.2026, ikke
fordi den ga det beste resultatet. `λ = 120` er valgt fordi ti år er en rimelig
forventet regimelengde for råvaresykler, før noe er målt.

Alle regler er **kausale**: bare data til og med t. Ingen sentrert glidende
snitt, ingen trendlinje tilpasset på framtiden, ingen sikksakk med fasit.

---

## 4. Primærmålet

**Rangkorrelasjon (Spearman) mellom skåren ved måned t og
MERavkastningen 24 måneder fram.**

**Meravkastning, ikke råavkastning.** Avkastningen måles som differansen mot
den likevektede kurven av alle 18 segmenter som starter i **samme
kalendermåned**. Dette er ikke et tillegg, det er selve definisjonen, og
grunnen står i loggen: midtgruppesonden samme dag ga +5,4 prosent i rå
avkastning og så overbevisende ut, helt til kurven i de samme månedene ga
+7,5. Hele fortrinnet var kalenderklynging. Den feilen skal ikke gjentas.

**Aggregering, i denne rekkefølgen:** per segment, så gjennomsnitt innen hver
gruppe fra §5, så gjennomsnitt på tvers av grupper. Det hindrer at segmenter
med lang historikk dominerer.

**Sekundærmål**, rapporteres alltid, avgjør aldri:
- Desilspenn: meravkastning i øverste mot nederste desil av skåren.
- Horisontene 12 og 36 måneder.
- **Metningsdiagnose:** andel måneder med skår over 95, og lengste
  sammenhengende strekk over 95, per segment per regel. Dette er en diagnose,
  ikke en prestasjonstest, og kan ikke alene avgjøre valg av regel.

---

## 5. Splittene, og gruppestrukturen

### Gruppene, målt 23.12.2026

Median parvis korrelasjon mellom segmentenes månedlige realprisendringer er
**0,12**. Effektivt antall uavhengige segmenter er **10,3** av 18 målt som
deltakende antall. Ved parvis korrelasjon over 0,50 faller de i **15 grupper**:

| Gruppe | Segmenter |
|---|---|
| G1 | aluminium, kobber, sink |
| G2 | brent, wti (korrelasjon 0,91) |
| G3 til G15 | bly, gold, henryhub, jernmalm, kakao, kull, laks, nikkel, oljeservice, palmeolje, tinn, ttf, uran |

**Treff telles per gruppe, aldri per segment.** «Virker for 11 av 15 grupper»
er en gyldig setning. «Virker for 13 av 18 segmenter» er det ikke, fordi brent
og wti i praksis er én observasjon.

### Segmentsplitten, som er hovedsplitten

Grupper sorteres alfabetisk etter første medlem. Oddetallsplasser blir
**sett A** (der regelen velges), partallsplasser blir **sett B** (der den
bekreftes). Tildelingen er bestemt nå, av rekkefølgen alene, og ikke av
resultater, og skrives ut her så den ikke kan gli senere:

| Sett | Grupper | Segmenter |
|---|---|---|
| **A**, der regelen velges | 8 | aluminium, kobber, sink / brent, wti / henryhub / kakao / laks / oljeservice / tinn / uran |
| **B**, der den bekreftes | 7 | bly / gold / jernmalm / kull / nikkel / palmeolje / ttf |

Sett A har 11 segmenter og sett B har 7, fordi de to flermedlemsgruppene begge
havnet på oddetallsplass. Det er ujevnt, men det er utfallet av en regel satt
før resultatene, og rettes ikke.

Dette er en sterkere test enn en tidssplitt, fordi den tester nøyaktig det
spørsmålet som skal besvares: om **samme regel virker på en annen råvare**.

### Tidssplitten, som er sjekk nummer to

Skille ved 2000-01. Begge halvdeler rapporteres for hver regel.

---

## 6. Kontrollene

**C1, blokk-bootstrap per segment.** 400 replikater, blokker på 12 måneder,
trukket med tilbakelegging fra segmentets egen avkastningsserie. Dette bevarer
segmentets fete haler og volatilitetsklynging, men ødelegger rekkefølgen.
Regelen kjøres på nytt på hver replikat. Ligger den ekte verdien innenfor 5 til
95 prosent, måler vi klynging og ikke prediksjon.

**C2, kalenderkontrollen.** Bakt inn i primærmålet som meravkastning, se §4.

---

## 7. Beslutningsreglene, skrevet før kjøring

**Test null** avgjøres av T0a, T0b og T0c i §2. Faller den, stopper
undersøkelsen.

**En regel foretrekkes framfor R0** bare dersom **alle fire** holder:

- **B1** Gjennomsnittlig rangkorrelasjon på gruppenivå overstiger R0 sin med
  minst **0,03** i sett A.
- **B2** Det samme gjelder i sett B, altså der regelen ikke ble valgt.
- **B3** Det gjelder i begge halvdeler av tidssplitten.
- **B4** Det ligger utenfor 5 til 95 prosent av C1.

**Oppfylles B1 til B4** er regelen en **hypotese, ikke et signal**. Den
registreres som Challenger med egen startdato og testes framover. Championen
endres ikke.

**Oppfylles de ikke** forkastes regelen, og det skrives ned, også når den var
min egen idé.

**Hvis RA vinner** rapporteres det like tydelig som ethvert annet utfall: da er
detrendingen uten verdi som skår, og det er en viktigere konklusjon enn hvilken
variant som er nest best.

---

## 8. Hva vi realistisk kan svare på

Med rundt ti effektivt uavhengige segmenter og to splitter kan denne
protokollen sannsynligvis avgjøre:

- om Ad har prediktiv kraft som kontinuerlig skår i det hele tatt
- om regimeforankring fjerner metningen
- om detrending i det hele tatt slår rå A

Den kan sannsynligvis **ikke** avgjøre om R3 slår R2 med noen få prosent. Den
forskjellen vil drukne i støy. Det står her for at utfallet ikke skal leses som
en skuffelse når det kommer.

---

## 9. Hva som ikke gjøres

- K eller λ justeres ikke etter at resultater er sett.
- Regler legges ikke til etter at resultater er sett.
- Primærmålet endres ikke underveis.
- Treff telles ikke per segment.
- De 16 fryste Championen-filene og alt under `shadow/` røres ikke.
- Ingen regel tas i bruk på bordet på grunnlag av denne protokollen alene.

---

## 10. Gjennomføring

Én fil, `sonde_kjor_ad_regimer.py`, med denne protokollen gjengitt i hodet.
Resultat til `sonder/sonde_kjor_ad_regimer.txt`. Navnet føres i
`sonder_ferdige.txt`. Test null kjøres og rapporteres **før** §3 til §7
kjøres, slik at rekkefølgen er etterprøvbar i loggen.
