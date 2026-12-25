# ---------------------------------------------------------------------------
# sonde_kjor_utbyttefangst3: utbyttefangst der datoene FAKTISK er ex-datoer.
#
# KRITERIET STAAR HER, SKREVET FOER KJOERING, OG FLYTTES ALDRI.
#
# BAKGRUNN. Runde to (sonde_kjor_utbyttefangst2, 25.12.2026) slo fast at Yahoos
# utbyttedatoer for Oslo Boers ikke er paalitelige ex-datoer:
#   - bare 27,2 % av hendelsene har sitt stoerste enkeltdagsfall paa dag 0
#   - median fallforhold rho = 0,49, mot kravet 0,70 til 1,15
#   - 13,0 % av hendelsene med utbytte over 3 % hadde ingen nattbevegelse
#   - spredningen i rho INNAD i hvert papir er 0,74, altsaa per hendelse
# D1 og D2 feilet, og beslutningsregelen kalte det en datafeil, ikke et resultat.
#
# MEN: rho per papir viste at de stoerste navnene har riktige data.
#   EQNR.OL  rho 0,90 paa 63 hendelser
#   PLSV.OL  rho 0,86 paa 10
#   DNB.OL   rho 0,85 paa 22
# mens smaa og kvartalsbetalende navn ligger paa 0,00 (AHTS, BWO, KCC, NORAM).
#
# UTVALGET HER. Papirer med minst 8 hendelser og median rho mellom 0,70 og
# 1,15, altsaa der datoene beviselig oppfoerer seg som ex-datoer.
#
# AT DETTE UTVALGET ER KONSERVATIVT, OG HVORFOR DET ER VIKTIG. Per definisjon er
#     R = gap + y = y * (1 - rho)
# saa aa velge papirer med HOEY rho er aa velge papirer med LAV R. Utvalget gaar
# altsaa IMOT hypotesen, ikke med den. Det er grunnen til at utvelgelsen er
# forsvarlig: den kan ikke skape en kant som ikke finnes, bare skjule en som
# finnes. Hadde jeg valgt papirer med lav rho, ville jeg tilpasset meg fasiten.
#
# K6, SKREVET FOER KJOERING. Paa dette utvalget maales R minus papirets egen
# vanlige nattbevegelse, samme kvartal, med 2000 trekk som null, og deretter
# 0,20 % kostnad tur-retur. KRAV: positiv, over nullbaandets 95. persentil, og
# positiv i minst 60 % av aarene med minst 5 hendelser.
#
# BESLUTNINGSREGEL, SKREVET FOER KJOERING. Feiler K6, er svaret et rent nei:
# strategien betaler ikke engang der dataene er riktige. Holder K6, er svaret
# «bare paa de stoerste navnene, og bare saa tynt som tallet sier». Uansett
# utfall skal tallene fra runde én aldri brukes.
#
# Frodes filter staar: utbytte over 15 % av kursen er ute.
# ---------------------------------------------------------------------------

import pickle

import numpy as np
import pandas as pd

BUF = "/tmp/claude-0/s/879722809328/scratchpad/utbytte_raa.pkl"
MAKS_Y, MIN_EKTE_AAPNING = 0.15, 0.80
KURTASJE, SLIPPASJE = 0.0005, 0.0010
RHO_LAV, RHO_HOEY, MIN_N = 0.70, 1.15, 8
SIM = 2000
rng = np.random.default_rng(20261225)

with open(BUF, "rb") as f:
    RAA = pickle.load(f)
DATA = {s: v for s, v in RAA.items() if v[4] >= MIN_EKTE_AAPNING}

rader = []
for sym, (df, div, spl, navn, _) in DATA.items():
    dato, o, c = df.index, df["open"].values, df["close"].values
    pos = {d: i for i, d in enumerate(dato)}
    for d, bel in div.items():
        i = pos.get(d)
        if i is None:
            nxt = dato[dato >= d]
            if len(nxt) == 0:
                continue
            i = pos[nxt[0]]
        if i < 1 or i >= len(df) or any(abs((dato[i] - s).days) <= 5 for s in spl):
            continue
        cum, ope = float(c[i - 1]), float(o[i])
        if cum <= 0 or ope <= 0 or bel <= 0:
            continue
        y = bel / cum
        if y > MAKS_Y:
            continue
        gap = ope / cum - 1.0
        rader.append({"sym": sym, "navn": navn, "dato": dato[i], "aar": dato[i].year,
                      "kvartal": dato[i].quarter, "y": y, "gap": gap,
                      "R": gap + y, "rho": -gap / y})
H = pd.DataFrame(rader)

print("SONDE: UTBYTTEFANGST DER DATOENE FAKTISK ER EX-DATOER")
print("Kriteriet K6 staar oeverst i filen, skrevet foer kjoering.")
print("Utvalget gaar IMOT hypotesen, fordi R = y * (1 - rho).\n")

pp = H.groupby("sym")["rho"].agg(["size", "median"]).query(f"size >= {MIN_N}")
gode = pp[(pp["median"] >= RHO_LAV) & (pp["median"] <= RHO_HOEY)].index.tolist()
G = H[H["sym"].isin(gode)].copy()
print(f"1. UTVALG\n")
print(f"   {len(pp)} papirer med minst {MIN_N} hendelser")
print(f"   {len(gode)} har median rho mellom {RHO_LAV} og {RHO_HOEY}: datoene oppfoerer seg som ex-datoer")
print(f"   {len(G)} hendelser, {G['aar'].nunique()} aar ({G['aar'].min()} til {G['aar'].max()})")
print(f"\n   {'papir':<12}{'n':>5}{'median rho':>12}")
for s, r in pp.loc[gode].sort_values("size", ascending=False).iterrows():
    print(f"   {s:<12}{int(r['size']):>5}{r['median']:>12.2f}")

print(f"\n\n2. MAALINGEN\n")
print(f"   Median rho:                 {G['rho'].median():.2f}  "
      f"(kursen faller {100 * G['rho'].median():.0f} % av utbyttet)")
print(f"   Snitt utbytteprosent y:     {100 * G['y'].mean():.2f} %")
print(f"   Snitt R = y * (1 - rho):    {100 * G['R'].mean():.3f} %")
print(f"   Median R:                   {100 * G['R'].median():.3f} %")

VANLIG = {}
for sym in gode:
    df, div = DATA[sym][0], DATA[sym][1]
    g = df["open"].values[1:] / df["close"].values[:-1] - 1.0
    d = df.index[1:]
    exi = {dd + pd.Timedelta(days=k) for dd in div for k in (-1, 0, 1)}
    ok = ~pd.Series(d).isin(exi).values & np.isfinite(g) & (np.abs(g) < 0.5)
    VANLIG[sym] = (g[ok], pd.Series(d[ok]).dt.quarter.values)


def vanlig_for(sym, kvartal):
    g, kv = VANLIG[sym]
    m = g[kv == kvartal]
    return m if len(m) >= 5 else g


G["vanlig"] = [float(np.mean(vanlig_for(r["sym"], r["kvartal"]))) for _, r in G.iterrows()]
mer = (G["R"] - G["vanlig"]).values
print(f"   Papirenes vanlige natt:     {100 * G['vanlig'].mean():.3f} %")
print(f"   R minus vanlig natt:        {100 * mer.mean():.3f} %")

valg = [(r["sym"], r["kvartal"]) for _, r in G.iterrows()]
sim = np.empty(SIM)
for b in range(SIM):
    tr = [vanlig_for(s, k)[rng.integers(0, len(vanlig_for(s, k)))] for s, k in valg]
    sim[b] = (np.asarray(tr) - G["vanlig"].values).mean()
p95 = float(np.percentile(sim, 95))
print(f"   Null, {SIM} trekk:            95 % terskel {100 * p95:.3f} %, "
      f"baand {100 * np.percentile(sim, 2.5):.3f} til {100 * np.percentile(sim, 97.5):.3f}")

kost = 2 * KURTASJE + SLIPPASJE
netto = mer - kost
bs = rng.integers(0, len(netto), size=(4000, len(netto)))
lo, hi = np.percentile(netto[bs].mean(axis=1), [2.5, 97.5])
print(f"\n   Kostnad {100 * kost:.2f} % tur-retur")
print(f"   NETTO per handel:           {100 * netto.mean():.3f} %   "
      f"(95 % {100 * lo:.3f} til {100 * hi:.3f})")
print(f"   Andel positive:             {100 * (netto > 0).mean():.1f} %")

G["netto"] = netto
pa = G.groupby("aar")["netto"].agg(["mean", "size"]).query("size >= 5")
and_pos = float((pa["mean"] > 0).mean()) if len(pa) else 0.0
print(f"\n3. PER AAR (minst 5 hendelser)\n")
for aar, r in pa.iterrows():
    print(f"   {aar}  {int(r['size']):>3} hendelser  {100 * r['mean']:>7.2f} %")
print(f"\n   Positive aar: {100 * and_pos:.0f} % ({int((pa['mean'] > 0).sum())} av {len(pa)})")

k6 = mer.mean() > 0 and mer.mean() > p95 and lo > 0 and and_pos >= 0.60
print(f"\n\n4. DOMMEN, MOT K6 SKREVET FOER KJOERING\n")
print(f"   positiv etter kostnad:        {'JA' if netto.mean() > 0 else 'NEI'}")
print(f"   over nullbaandet:             {'JA' if mer.mean() > p95 else 'NEI'}")
print(f"   nedre 95 % over null:         {'JA' if lo > 0 else 'NEI'}")
print(f"   minst 60 % positive aar:      {'JA' if and_pos >= 0.60 else 'NEI'}")
print(f"\n   K6: {'BESTOD' if k6 else 'FEILET'}")
if k6:
    print("\n   Svaret er: bare paa de stoerste navnene, og bare saa tynt som")
    print(f"   tallet sier, {100 * netto.mean():.2f} % per handel foer skatt.")
else:
    print("\n   Svaret er et rent NEI: strategien betaler ikke engang der")
    print("   dataene er riktige.")
print("\n   Tallene fra runde én skal uansett aldri brukes.")
