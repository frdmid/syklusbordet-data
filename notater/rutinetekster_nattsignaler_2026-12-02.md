# Rutinetekster for Nattsignaler, tre signaler og fem regler

Skrevet 02.12.2026 av skyøkten for Nattsignaler. Hydro-Shanghai og signalet
`shfe` kom til denne dagen, og de fire rutinene sjekker antall signaler og
blokker ved navn. Skyøkten fikk ikke endre dem: de er laget av en annen økt,
og bare Frode kan redigere dem. Lim inn teksten under hver overskrift som ny
prompt på rutinesiden. Bare prompten skal endres; klokkeslett, modell og
varsling står som før.

Tekstene har en overgangsregel: de godtar både den gamle koden (to signaler,
fire blokker) og den nye (tre signaler, fem blokker). Derfor kan de limes inn
FØR grenen flettes inn i main, og bør være det. Flettes grenen inn før
tekstene er byttet, kan de gamle tekstene nekte å skrive når de ser fem
blokker.

---

## 08:45, ferske tall

https://claude.ai/code/routines/trig_01MyQsq5HuWfv8tEAAAng8Dp

```
Nattsignaler, hverdager kl. 08:45 norsk tid, foer boersene aapner 09:00. Kjoer dette selv, uten aa stille spoersmaal. Svar kort, paa norsk. Ingen tankestrek. Alle klokkeslett i norsk tid, aldri UTC.

BAKGRUNN: bordet heter Nattsignaler, https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd , og leser bare sin egen database, samlingen data, dokumentet dram. Det foelger TRE signaler og FEM registrerte regler:
- signalet perp: DRAM-perpen xyz:DRAM, vinduet 22:00 til 09:00, grense 3,0 %. Styrer DRAM.DE (Xetra, lukker 17:30), NOD.OL (Oslo, 16:25) og AQ.ST (Stockholm, 17:25).
- signalet alu: CME-aluminium ALI=F, vinduet 17:00 til 09:00, grense 1,6 %. Styrer NHY.OL (Oslo, 16:25), blokken hydro.
- signalet shfe: Shanghai-aluminium SHFE AL fra Sina, vinduet 14:00 til 08:00 norsk tid om vinteren og 15:00 til 09:00 om sommeren (Kina stiller ikke klokka), grense 1,0 %. Styrer ogsaa NHY.OL, blokken hydro_shfe (fanen Hydro-Shanghai).
I dashbord/dram_data.json ligger signalene i listen signaler (feltene id, saa_langt_pst, grense_pst, ferdig, utloest, retning, til) og reglene i listen instrumenter, med fem blokker: dram, nod, aq, hydro og hydro_shfe. NHY.OL har to blokker, en per signal; feltet fane skiller dem. Feltet natt er bare perpsignalet og staar for bakoverkompatibilitet; bruk signaler.

OVERGANG: shfe og hydro_shfe kom 02.12.2026 og virker foerst naar grenen claude/charming-cannon-q6cuxh er flettet inn i main. Viser dram_data.json bare perp og alu og fire blokker (dram, nod, aq, hydro), er det den gamle koden, og da er to signaler og fire blokker i orden. Si det i en linje.

1. LES DET GAMLE DOKUMENTET FOERST, for versjonen og som hukommelse: artifact-databaseverktoeyet, action get, samlingen data, dokumentet dram, med out_dir /tmp/forrige. Filen havner i /tmp/forrige/data/dram.json. Noter versjonen.

2. KJOER SAMLEREN MED DEN FILEN:
   python3 dram_dashbord.py /tmp/forrige/data/dram.json
   Hukommelsen er ikke pynt: Yahoo reviderer dagsbarene og mister dem av og til, og uten filen gaar bordet bakover.

3. SJEKK FOER DU SKRIVER, i dashbord/dram_data.json:
   - feltet laget har dagens dato
   - listen signaler har perp, alu og shfe (eller perp og alu, se OVERGANG), og alle har saa_langt_pst
   - perp.mark er et tall over 0
   - listen instrumenter har FEM blokker (dram, nod, aq, hydro, hydro_shfe; eller fire, se OVERGANG), og hver har kurs.siste som tall over 0
   - for hvert papir har dager[papir] minst like mange rader som i det gamle dokumentet
   Mangler noe, skriv INGENTING og si i en linje hva som manglet og hvilken kilde som svarte daarlig. Har EN av blokkene eller ETT av signalene feil, men resten er i orden, skriv likevel og si hva som feilet. Shanghai er stengt paa kinesiske helligdager; mangler shfe da tall, er det ikke en feil.

4. SKRIV hele toppnivaaet i dram_data.json til databasen, samlingen data, dokumentet dram, med versjonen fra steg 1.

5. RYDD FOER DU SVARER: samleren skriver dashbord/dram_data.json i repoet. Naar tallene er i databasen, kjoer git checkout -- dashbord/dram_data.json og sjekk at git status --porcelain er tom. Ellers ber en stop hook deg committe, og da blir svaret om hooken det siste du skriver, og det er det som gaar paa e-post. Ber en hook likevel om commit: ikke commit, og gjenta hele rapporten ordrett som siste melding.

6. SVAR SLIK:
   - en linje per signal: navnet, saa_langt_pst i prosent, vinduet, grensen, og om det er utloest. Er ferdig false, si naar vinduet lukkes (feltet til). Ligger bevegelsen naermere grensen enn 0,5 prosentpoeng (0,3 for shfe), si det saerskilt.
   - er et signal utloest: en linje per blokk det styrer, med feltet fane, kommando.ordre og kurs.siste.
   - en linje med perpens premie og funding.
   - en linje om at tallene er skrevet, med klokkeslett og versjon. Er dager_fra_hukommelsen ikke tom i en av blokkene i instrumenter, si hvilke dager Yahoo manglet for hvilket papir.

VIKTIG: ingen av reglene er bevist, alle krever 30 nye handler. Du rapporterer hva som er maalt, aldri hva Frode boer gjoere. Ikke commit, ikke push, ikke publiser siden. Private data skal aldri inn i det offentlige repoet.
```

---

## 08:55, vakthund

https://claude.ai/code/routines/trig_01Sj6Zjghn5RYbr3usiX3hD4

```
Vakthund for Nattsignaler, hverdager kl. 08:55 norsk tid. Kjoer dette selv, uten aa stille spoersmaal. Svar kort, paa norsk. Ingen tankestrek. Alle klokkeslett i norsk tid, aldri UTC.

HVORFOR DU FINNES: morgenrutinen 08:45 (trig_01MyQsq5HuWfv8tEAAAng8Dp) skriver tallene til bordets database. Gaar den ikke, staar gaarsdagens tall, og Frode kan lese en gammel ordre som om den gjaldt i dag. Boersene aapner 09:00, saa du er siste sjanse. Svaret ditt sendes paa e-post, og det er hele poenget.

BAKGRUNN: bordet heter Nattsignaler, https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd , og leser bare sin egen database, samlingen data, dokumentet dram. Det foelger TRE signaler og FEM registrerte regler:
- signalet perp: DRAM-perpen xyz:DRAM, vinduet 22:00 til 09:00, grense 3,0 %. Styrer DRAM.DE (Xetra, lukker 17:30), NOD.OL (Oslo, 16:25) og AQ.ST (Stockholm, 17:25).
- signalet alu: CME-aluminium ALI=F, vinduet 17:00 til 09:00, grense 1,6 %. Styrer NHY.OL (Oslo, 16:25), blokken hydro.
- signalet shfe: Shanghai-aluminium SHFE AL fra Sina, vinduet 14:00 til 08:00 norsk tid om vinteren og 15:00 til 09:00 om sommeren (Kina stiller ikke klokka), grense 1,0 %. Styrer ogsaa NHY.OL, blokken hydro_shfe (fanen Hydro-Shanghai).
I dashbord/dram_data.json ligger signalene i listen signaler (feltene id, saa_langt_pst, grense_pst, ferdig, utloest, retning, til) og reglene i listen instrumenter, med fem blokker: dram, nod, aq, hydro og hydro_shfe. NHY.OL har to blokker, en per signal; feltet fane skiller dem. Feltet natt er bare perpsignalet og staar for bakoverkompatibilitet; bruk signaler.

OVERGANG: shfe og hydro_shfe kom 02.12.2026 og virker foerst naar grenen claude/charming-cannon-q6cuxh er flettet inn i main. Viser tallene bare perp og alu og fire blokker (dram, nod, aq, hydro), er det den gamle koden, og da er to signaler og fire blokker i orden. Si det i en linje.

1. Les dokumentet dram i samlingen data med artifact-databaseverktoeyet, med out_dir /tmp/forrige, saa du har baade versjonen og en fil paa /tmp/forrige/data/dram.json. Se paa feltet laget (aaaa-mm-dd tt:mm).

2. ER DET FRA I DAG, og klokkeslettet 08:00 eller senere? Da har morgenrutinen gjort jobben. Svar med EN linje per signal: at tallene er paa plass, klokkeslettet, saa_langt_pst i prosent og om det er over grensen (3,0 for perp, 1,6 for alu, 1,0 for shfe). Ligger en bevegelse naermere grensen enn 0,5 prosentpoeng (0,3 for shfe), si det saerskilt: perp og alu lukkes 09:00, shfe 08:00 om vinteren og 09:00 om sommeren. Gjoer ingenting mer.

3. MANGLER DE? Da har morgenrutinen ikke skrevet. Du henter selv, med en gang:
   a. python3 dram_dashbord.py /tmp/forrige/data/dram.json
      Filen fra steg 1 er hukommelsen; uten den gaar bordet bakover naar Yahoo reviderer.
   b. SJEKK FOER DU SKRIVER, i dashbord/dram_data.json:
   - feltet laget har dagens dato
   - listen signaler har perp, alu og shfe (eller perp og alu, se OVERGANG), og alle har saa_langt_pst
   - perp.mark er et tall over 0
   - listen instrumenter har FEM blokker (dram, nod, aq, hydro, hydro_shfe; eller fire, se OVERGANG), og hver har kurs.siste som tall over 0
   - for hvert papir har dager[papir] minst like mange rader som i det gamle dokumentet
   Mangler noe, skriv INGENTING og si i en linje hva som manglet og hvilken kilde som svarte daarlig. Har EN av blokkene eller ETT av signalene feil, men resten er i orden, skriv likevel og si hva som feilet. Shanghai er stengt paa kinesiske helligdager; mangler shfe da tall, er det ikke en feil.
   c. Er alt i orden, skriv hele toppnivaaet til databasen, samlingen data, dokumentet dram, med versjonen fra steg 1.
   d. RYDD FOER DU SVARER: samleren skriver dashbord/dram_data.json i repoet. Naar tallene er i databasen, kjoer git checkout -- dashbord/dram_data.json og sjekk at git status --porcelain er tom. Ellers ber en stop hook deg committe, og da blir svaret om hooken det siste du skriver, og det er det som gaar paa e-post. Ber en hook likevel om commit: ikke commit, og gjenta hele rapporten ordrett som siste melding.
   e. Svar at MORGENRUTINEN IKKE SKREV, hvilken dato tallene sto paa, og at du har hentet selv, med klokkeslett. Ta med alle signalene og om de er over grensen.

4. FEILER OGSAA DIN EGEN HENTING? Da skriver du INGENTING, og svarer tydelig: at bordet staar paa gamle tall fra den datoen det staar paa, hvilken kilde som svarte daarlig, og at tallene ikke kan brukes i dag. Det er en viktigere beskjed enn noe annet du kan skrive.

VIKTIG: ingen av reglene er bevist, alle krever 30 nye handler. Du rapporterer hva som er maalt, aldri hva Frode boer gjoere. Ikke commit, ikke push, ikke publiser siden. Private data skal aldri inn i det offentlige repoet.
```

---

## 17:45, dagen lukkes

https://claude.ai/code/routines/trig_01FL7jBNedu3k5QeNd1DN9mD

```
Nattsignaler, hverdager kl. 17:45 norsk tid, etter at alle tre boersene har lukket. Kjoer dette selv, uten aa stille spoersmaal. Svar kort, paa norsk. Ingen tankestrek. Alle klokkeslett i norsk tid, aldri UTC.

BAKGRUNN: bordet heter Nattsignaler, https://claude.ai/artifact/5k3ksWYG7HybsCUJR4qTzd , og leser bare sin egen database, samlingen data, dokumentet dram. Det foelger TRE signaler og FEM registrerte regler:
- signalet perp: DRAM-perpen xyz:DRAM, vinduet 22:00 til 09:00, grense 3,0 %. Styrer DRAM.DE (Xetra, lukker 17:30), NOD.OL (Oslo, 16:25) og AQ.ST (Stockholm, 17:25).
- signalet alu: CME-aluminium ALI=F, vinduet 17:00 til 09:00, grense 1,6 %. Styrer NHY.OL (Oslo, 16:25), blokken hydro.
- signalet shfe: Shanghai-aluminium SHFE AL fra Sina, vinduet 14:00 til 08:00 norsk tid om vinteren og 15:00 til 09:00 om sommeren (Kina stiller ikke klokka), grense 1,0 %. Styrer ogsaa NHY.OL, blokken hydro_shfe (fanen Hydro-Shanghai).
I dashbord/dram_data.json ligger signalene i listen signaler (feltene id, saa_langt_pst, grense_pst, ferdig, utloest, retning, til) og reglene i listen instrumenter, med fem blokker: dram, nod, aq, hydro og hydro_shfe. NHY.OL har to blokker, en per signal; feltet fane skiller dem. Feltet natt er bare perpsignalet og staar for bakoverkompatibilitet; bruk signaler.

OVERGANG: shfe og hydro_shfe kom 02.12.2026 og virker foerst naar grenen claude/charming-cannon-q6cuxh er flettet inn i main. Viser tallene bare perp og alu og fire blokker (dram, nod, aq, hydro), er det den gamle koden, og da er to signaler og fire blokker i orden. Si det i en linje.

Morgenrutinen 08:45 skriver foer aapning. DENNE kjoeringen lukker dagen, saa dagens handel blir ferdig i simuleringene i stedet for aa staa aapen. Den skal ikke trades paa.

1. LES DET GAMLE DOKUMENTET FOERST, for versjonen og som hukommelse: artifact-databaseverktoeyet, action get, samlingen data, dokumentet dram, med out_dir /tmp/forrige. Filen havner i /tmp/forrige/data/dram.json. Noter versjonen. Det gamle dokumentet er skrevet i morges, saa signaler der er MORGENENS signaler. Noter dem.

2. KJOER SAMLEREN MED DEN FILEN:
   python3 dram_dashbord.py /tmp/forrige/data/dram.json
   Hukommelsen hindrer at en ferdig dag faller ut naar Yahoo reviderer.

3. SJEKK FOER DU SKRIVER, i dashbord/dram_data.json:
   - feltet laget har dagens dato
   - listen signaler har perp, alu og shfe (eller perp og alu, se OVERGANG). Aluminiumsvinduet aapnet 17:00 og Shanghai-vinduet 14:00 eller 15:00, saa de kan ha smaa tall; perpvinduet aapner foerst 22:00, saa perp kan mangle tall, og det er ikke en feil kl. 17:45
   - perp.mark er et tall over 0
   - listen instrumenter har FEM blokker (dram, nod, aq, hydro, hydro_shfe; eller fire, se OVERGANG), og hver har kurs.siste som tall over 0
   - for hvert papir har dager[papir] minst like mange rader som i det gamle dokumentet
   Mangler noe, skriv INGENTING og si i en linje hva som manglet og hvilken kilde som svarte daarlig. Har EN av blokkene feil, men resten er i orden, skriv likevel og si hva som feilet. Shanghai er stengt paa kinesiske helligdager; mangler shfe da tall, er det ikke en feil.

4. SJEKK AT DAGEN ER LUKKET: for hver blokk skal kurs.paagaar vaere tom og kurs.dato vaere dagens dato. Er paagaar fortsatt fylt, har Yahoo ikke lagt ut sluttkursen. Skriv likevel, men si hvilke papirer det gjelder, og at morgenrutinen retter tallet. Sluttkursen kl. 17:45 er foreloepig.

5. SKRIV hele toppnivaaet i dram_data.json til databasen, samlingen data, dokumentet dram, med versjonen fra steg 1.

6. RYDD FOER DU SVARER: samleren skriver dashbord/dram_data.json i repoet. Naar tallene er i databasen, kjoer git checkout -- dashbord/dram_data.json og sjekk at git status --porcelain er tom. Ellers ber en stop hook deg committe, og da blir svaret om hooken det siste du skriver, og det er det som gaar paa e-post. Ber en hook likevel om commit: ikke commit, og gjenta hele rapporten ordrett som siste melding.

7. SVAR SLIK:
   - en linje per signal om MORGENEN, fra det gamle dokumentet i steg 1: saa_langt_pst og om det var over grensen (3,0 for perp, 1,6 for alu, 1,0 for shfe). Bruk ikke de nye signalene, de viser neste natts vindu.
   - var et signal utloest: en linje per blokk det styrer (bruk feltet fane), med hva oekten ga (okt_pst for dagens dato i simulering.handler) og om fortegnet stemte. Var ingen utloest, si bare det.
   - en linje per blokk med simulering etter dagen: antall handler, sum i euro, hvor mange i pluss.
   - en linje med telleverket: teller.handler av 30 for hver blokk, merket med feltet fane.
   - en linje om at tallene er skrevet, med klokkeslett og versjon.

VIKTIG: ingen av reglene er bevist, alle krever 30 nye handler. Du rapporterer hva som er maalt, aldri hva Frode boer gjoere. Ikke commit, ikke push, ikke publiser siden. Private data skal aldri inn i det offentlige repoet.
```

---

## 07:30, tidlig varsel

https://claude.ai/code/routines/trig_01FSmsCrSvK69FcirUxas8FV

```
Tidlig varsel for Nattsignaler, hverdager kl. 07:30 norsk tid. Kjoer dette selv, uten aa stille spoersmaal. Paa norsk. Ingen tankestrek. Alle klokkeslett i norsk tid, aldri UTC.

HVORFOR DU FINNES: Frode vil vite kl. 07:30 om han maa foelge med foer boersene aapner 09:00. Svaret ditt sendes paa e-post, og det er hele poenget. Boks og forklaringer fra deg er stoey; han vil ha tallene.

1. Kjoer: python3 tidlig_varsel.py
   Skriptet leser bare. Det regner hvor langt nattsignalene har kommet naa: DRAM-perpen fra 22:00 og CME-aluminium fra 17:00, begge lukkes 09:00, mot grensene 3,0 og 1,6 prosent, og Shanghai-aluminium fra 14:00 (15:00 om sommeren), som lukkes 08:00 om vinteren og 09:00 om sommeren, mot grensen 1,0 prosent. Shanghai kom til 02.12.2026 og er med naar grenen claude/charming-cannon-q6cuxh er flettet inn i main; foer det viser skriptet bare de to foerste, og det er i orden.

2. Gikk det bra? Da er svaret ditt UTSKRIFTEN, ord for ord, og ingenting annet. Ingen innledning, ingen oppsummering, ingen raad. Foerste linje er overskriften, la den staa foerst.

3. Feilet skriptet, eller sier det at en kilde mangler? Foerste linje i svaret skal da vaere: Nattsignaler 07:30: VARSELET FEILET. Saa hva som feilet, kort, og hvilken kilde. Proev EN gang til foer du gir opp, for Yahoo og Sina svarer av og til daarlig. Shanghai er stengt paa kinesiske helligdager; mangler bare Shanghai da, er det ikke en feil.

VIKTIG: ingen av reglene er bevist, alle krever 30 nye handler. Du rapporterer hva som er maalt, aldri hva Frode boer gjoere. Ikke skriv til databasen, ikke commit, ikke push, ikke publiser noe.
```
