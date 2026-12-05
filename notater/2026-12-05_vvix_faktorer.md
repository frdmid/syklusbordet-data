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
