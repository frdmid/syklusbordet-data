# VIX- og VVIX-regimer mot kjente faktorer

Skrevet 05.12.2026 kl. 21:15 norsk tid av Claude Code-økten, FØR sonden er
kjørt.

## Bestilling

Frode 05.12.2026 rundt kl. 21:10: «Sjekk om ulike vvix vs vix regimer
påvirker ulike kjente faktorer i markedet».

## Design (låst før kjøring)

Alle detaljer står i toppen av `sonde_kjor_vvix_faktorer.py`. Kort:

- Faktorer: Fama og French daglig (marked, størrelse, verdi, lønnsomhet,
  investering) og momentum, januar 2007 til september 2026.
- Regimer: grensene fra regimepanelet, VIX 20 og VVIX 105, i fire celler:
  rolig, urolig (lav VIX, høy VVIX), spent (høy VIX, lav VVIX) og begge.
  Ingen nye grenser er valgt.
- Tid: regimet ved sluttkurs dagen før brukes for faktoravkastningen dagen
  etter.
- To kontraster per faktor, 12 tester: urolig mot rolig (VVIX når VIX er
  lav) og begge mot spent (VVIX når VIX er høy).
- Kriterier: minst 5 prosentpoeng per år, p under 0,05 mot sirkulært
  forskjøvet regimeserie, samme fortegn i 2007 til 2016 og 2017 til 2026,
  minst 5 episoder i hver celle i hver halvdel, og Benjamini-Hochberg på
  10 %.
- Episodene er talt før kjøring på VIX og VVIX alene. Urolig har bare 57
  dager i første halvdel (14 episoder), så K1 er tynn der.

Prioren er lav: VVIX holdt ikke mot råvaresignalet i november
(`sonde_kjor_vvix_sjokk`, `sonde_kjor_vvix_regime`).

## Resultat (kjørt 05.12.2026 21:15, ført 21:16)

**Ingen av de 12 testene holder.** Utdata: `sonder/vvix_faktorer.txt` og
`sonder/vvix_faktorer.csv`. 4 957 dager, januar 2007 til september 2026.

Nærmest kommer to tester i K2 (begge høye mot spent):

- Momentum: +33,7 prosentpoeng per år, p 0,009, samme fortegn i begge
  halvdeler, men stryker på Benjamini-Hochberg (grensen for den beste av 12
  er 0,0083). Det meste ligger i 2007 til 2016 (+65,7 mot +5,8).
  Kontrollert 21:16: tapet i «spent» (−16,7 per år) skyldes helt 2009, da
  momentum krakket mens VIX var høy og VVIX lav (uten 2009: −0,9). Uten
  2009 er forskjellen i K2 likevel rundt +18 per år, fordi «begge» har
  +17,0. 2009 forklarer altså omtrent halvparten. Momentumkrakket etter et
  fall er et kjent fenomen; resten er for svakt i 2017 til 2026 (+5,8) til
  å kalles en VVIX-effekt.
- Markedet: +25,8 per år, p 0,047, samme fortegn, stryker på BH.

K1 (lav VIX, høy VVIX mot rolig) gir ingenting: alle p over 0,14, og
fortegnet skifter mellom halvdelene for marked og lønnsomhet.

Beskrivende: i cellen «spent» taper momentum 16,7 per år; i «begge» er
markedspremien 35,9 per år. Begge er i tråd med kjent litteratur om
volatilitet og momentum, men skillet mellom spent og begge, altså VVIX, er
ikke robust. Konklusjon: VVIX gir ikke noe utover VIX for disse faktorene i
denne perioden, med de grensene panelet bruker.
