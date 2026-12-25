# ---------------------------------------------------------------------------
# sonde_kjor_utbyttefangst4: utbyttefangst med VERIFISERTE ex-datoer.
#
# KRITERIENE STAAR HER, SKREVET FOER KJOERING, OG FLYTTES ALDRI.
#
# HVA SOM SKJEDDE FOER. Runde to konkluderte med at Yahoos utbyttedatoer for
# Oslo Boers ikke var ex-datoer, fordi bare 27,2 % av hendelsene hadde sitt
# stoerste enkeltdagsfall paa dag 0 og median fallforhold rho var 0,49.
# **DEN KONKLUSJONEN VAR FEIL.** Kontroll mot en uavhengig kilde
# (stockanalysis.com, som oppgir ex-dato, registreringsdato og betalingsdato
# hver for seg) viste for EQNR, BWO, KCC, AHTS, HSHP og NORAM:
#   - 0 av 20 ekte ex-datoer manglet i Yahoo, for hvert eneste papir
#   - gjennomsnittlig avvik 0,00 dager for EQNR over 19 hendelser
#   - beloepene stemmer
# Yahoos datoer er altsaa riktige. Det var min egen adjclose-metode som bommet
# med 1 til 3 dager, ikke kilden.
#
# HVA LAVT rho FAKTISK BETYR. rho = -gap/y har y i nevneren. BWO betaler 1,5 %
# kvartalsvis; nattstoeyen i en shippingaksje er 2 til 3 %. Da er rho stoey
# delt paa stoey, og medianen havner naer 0 uten at noe er galt med dataene.
# De papirene som fikk «riktig» rho i runde tre, var i hovedsak de som betaler
# STORE aarlige utbytter, der utbyttet er stoerre enn stoeyen.
#
# DERFOR MAA JEG RETTE NOE JEG SA I RUNDE TRE. Jeg skrev at utvalget paa hoey
# rho var konservativt, fordi R = y * (1 - rho). Det holder bare naar y er den
# samme. Utvalget traff ogsaa papirer med STOR y, og stor y trekker R opp.
# Utvalget var altsaa ikke entydig konservativt, slik jeg paastod.
#
# HVA SOM MANGLET I RUNDE TRE, OG SOM ER HELE POENGET HER. Runde tre krevde at
# minst 60 % av aarene var positive. Det bestod med 74 %, mens hele effekten
# laa i 2021 til 2024: uten de aarene +0,10 % med baand som dekker null, og i
# 2025 og 2026 -0,19 %. Et krav om «andel positive aar» fanger ikke en effekt
# som er konsentrert i én episode, fordi mange smaa positive aar teller likt
# med faa store. Derfor er kravet her et annet, og det er skrevet foer kjoering.
#
# UTVALGET HER. Hele materialet, siden datoene er verifisert. Frodes filter
# staar: utbytte over 15 % av kursen er ute. I tillegg MIN_Y: bare hendelser
# der utbyttet er minst 1 % av kursen. Det er ikke en utvelgelse paa utfallet,
# men paa noe som er kjent FOER handelen, siden utbyttet er annonsert paa
# forhaand. Grunnen: forventet brutto er omtrent 0,19 * y, saa under 1 % kan
# handelen ikke engang i teorien betale 0,20 % i kostnader.
#
# KRITERIER, ALLE SKREVET FOER KJOERING:
#   V1 DATOER. Minst 25 papirer kontrolleres mot stockanalysis. KRAV: minst
#      90 % av de ekte ex-datoene finnes i Yahoo med 0 dagers avvik. Feiler
#      V1, stopper sonden og rapporterer datafeil.
#   K1 UTVALG. Minst 200 hendelser, 30 papirer, 10 aar.
#   K2 KONTROLL. R minus papirets egen vanlige nattbevegelse, samme kvartal,
#      2000 trekk som null. KRAV: positiv og over nullbaandets 95. persentil.
#   K3 KOSTNADER. 0,20 % tur-retur. KRAV: positiv, nedre 95 % over null.
#   K4 STABILITET, DET AVGJOERENDE KRAVET. For hvert mulige sammenhengende
#      firaarsvindu fjernes det vinduet, og resten maales. KRAV: selv naar det
#      BESTE firaarsvinduet er fjernet, skal netto vaere positiv med nedre
#      95 % over null. Dette er kravet runde tre manglet.
#   K5 NYERE TID. Siste fem aar (2022 til 2026) positiv.
#
# BESLUTNINGSREGEL, SKREVET FOER KJOERING. **K4 avgjoer.** Feiler K4, er funnet
# en episode og ikke en strategi, uansett hvor sterke K2, K3 og K5 er, og
# svaret til Frode er nei. Holder K4, er det et funn som taaler at den beste
# perioden tas bort, og da er svaret ja med den stoerrelsen tallet viser.
#
# TID (skillen tid-i-finans). Yahoo 1d for .OL er merket med AAPNINGEN, lest i
# Europe/Oslo. Oslo Boers har aapningsauksjon 09:00 og sluttauksjon 16:20 norsk
# tid, saa cum_close og ex_open er auksjonskurser en ordre faktisk kan treffe.
# Raa kurser, aldri adjclose, som alt har trukket ut utbyttet. Ex-datoene fra
# stockanalysis er kalenderdatoer for Oslo Boers, uten tidssone.
# ---------------------------------------------------------------------------

import datetime as dt
import pickle
import re
import sys
import time
import urllib.request

import numpy as np
import pandas as pd

UA = {"User-Agent": "Mozilla/5.0 (research script)"}
BUF = "/tmp/claude-0/s/879722809328/scratchpad/utbytte_raa.pkl"
MAKS_Y, MIN_Y, MIN_EKTE_AAPNING = 0.15, 0.01, 0.80
KURTASJE, SLIPPASJE = 0.0005, 0.0010
KOST = 2 * KURTASJE + SLIPPASJE
MIN_HENDELSER, MIN_PAPIRER, MIN_AAR = 200, 30, 10
V1_PAPIRER, V1_ANDEL = 25, 0.90
VINDU_AAR, SIM = 4, 2000
rng = np.random.default_rng(20261225)

with open(BUF, "rb") as f:
    RAA = pickle.load(f)
DATA = {s: v for s, v in RAA.items() if v[4] >= MIN_EKTE_AAPNING}

print("SONDE: UTBYTTEFANGST MED VERIFISERTE EX-DATOER")
print("Kriteriene staar oeverst i filen, skrevet foer kjoering.")
print("K4 avgjoer: taaler funnet at den beste firaarsperioden fjernes?\n")


def hendelser(data, maks_y=MAKS_Y, min_y=0.0):
    ut = []
    for sym, (df, div, spl, navn, _) in data.items():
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
            if y > maks_y or y < min_y:
                continue
            gap = ope / cum - 1.0
            ut.append({"sym": sym, "navn": navn, "dato": dato[i], "aar": dato[i].year,
                       "kvartal": dato[i].quarter, "y": y, "gap": gap,
                       "R": gap + y, "rho": -gap / y})
    return pd.DataFrame(ut)


# ------------------------------------------------------------------ V1
print("1. V1: ER YAHOOS UTBYTTEDATOER EKTE EX-DATOER?\n")
print("   Uavhengig kilde: stockanalysis.com, som oppgir ex-dato,")
print("   registreringsdato og betalingsdato hver for seg.\n")


def fasit(tick):
    try:
        h = urllib.request.urlopen(urllib.request.Request(
            f"https://stockanalysis.com/quote/osl/{tick}/dividend/",
            headers=UA), timeout=40).read().decode("utf-8", "replace")
    except Exception:
        return None
    t = h[h.find("<table"):]
    t = t[:t.find("</table>")]
    out = {}
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
        c = [re.sub(r"<[^>]+>", "", x).strip()
             for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(c) >= 2:
            try:
                out[dt.datetime.strptime(c[0], "%b %d, %Y").date()] = c[1]
            except ValueError:
                pass
    return out


H_alle = hendelser(DATA)
rangert = H_alle.groupby("sym").size().sort_values(ascending=False)
treff = bom = sjekket = 0
detalj = []
for sym in rangert.index[:35]:
    f = fasit(sym.replace(".OL", ""))
    time.sleep(0.4)
    if not f:
        continue
    # Yahoo-datoene i mellomlageret er pandas Timestamp, fasiten er date.
    # Uten denne omregningen bommer sammenligningen alltid, og V1 feiler paa
    # en feil i koden i stedet for paa kilden. Det skjedde i foerste kjoering.
    yd = {pd.Timestamp(x).normalize() for x in DATA[sym][1]}
    ekte = [pd.Timestamp(x) for x in f
            if dt.date(2000, 1, 1) <= x <= dt.date(2026, 12, 20)]
    if not ekte:
        continue
    t = sum(1 for x in ekte if x in yd)
    treff += t
    bom += len(ekte) - t
    sjekket += 1
    detalj.append((sym, len(ekte), t))
    if sjekket >= V1_PAPIRER + 5:
        break
andel = treff / max(treff + bom, 1)
print(f"   {'papir':<12}{'ekte ex-datoer':>16}{'funnet i Yahoo':>16}")
for sym, n, t in detalj:
    print(f"   {sym:<12}{n:>16}{t:>16}{'' if t == n else '   <-- avvik'}")
print(f"\n   {sjekket} papirer kontrollert, {treff + bom} ex-datoer")
print(f"   Funnet i Yahoo med 0 dagers avvik: {treff} = {100 * andel:.1f} %")
print(f"   Kravet skrevet foer kjoering: minst {100 * V1_ANDEL:.0f} %, "
      f"minst {V1_PAPIRER} papirer")
v1 = andel >= V1_ANDEL and sjekket >= V1_PAPIRER
print(f"   V1: {'BESTOD' if v1 else 'FEILET'}")
if not v1:
    sys.exit("\nV1 feilet. Datoene er ikke til aa stole paa, og sonden stopper her.")

# ------------------------------------------------------------------ utvalg
H = hendelser(DATA, min_y=MIN_Y)
print(f"\n\n2. UTVALG\n")
print(f"   Alle hendelser med y <= {100 * MAKS_Y:.0f} %:           {len(H_alle)}")
print(f"   ... av dem med y >= {100 * MIN_Y:.0f} % (handlbare):    {len(H)}")
print(f"   {H['sym'].nunique()} papirer, {H['aar'].nunique()} aar "
      f"({H['aar'].min()} til {H['aar'].max()})")
print(f"   Median rho: {H['rho'].median():.2f}, snitt y: {100 * H['y'].mean():.2f} %")
k1 = (len(H) >= MIN_HENDELSER and H["sym"].nunique() >= MIN_PAPIRER
      and H["aar"].nunique() >= MIN_AAR)

# vanlige netter per papir, for kontrollen
VANLIG = {}
for sym in H["sym"].unique():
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


H["vanlig"] = [float(np.mean(vanlig_for(r["sym"], r["kvartal"]))) for _, r in H.iterrows()]
H["netto"] = H["R"] - H["vanlig"] - KOST


def ci(v, n=4000):
    v = np.asarray(v, float)
    if len(v) < 10:
        return float("nan"), float("nan")
    b = rng.integers(0, len(v), size=(n, len(v)))
    return tuple(np.percentile(v[b].mean(axis=1), [2.5, 97.5]))


print(f"\n\n3. K2 OG K3: ER DET NOE DER I DET HELE TATT?\n")
mer = (H["R"] - H["vanlig"]).values
print(f"   Snitt R:                    {100 * H['R'].mean():.3f} %")
print(f"   Papirenes vanlige natt:     {100 * H['vanlig'].mean():.3f} %")
print(f"   R minus vanlig natt:        {100 * mer.mean():.3f} %")
valg = list(zip(H["sym"], H["kvartal"]))
sim = np.empty(SIM)
for b in range(SIM):
    tr = [vanlig_for(s, k)[rng.integers(0, len(vanlig_for(s, k)))] for s, k in valg]
    sim[b] = (np.asarray(tr) - H["vanlig"].values).mean()
p95 = float(np.percentile(sim, 95))
k2 = mer.mean() > 0 and mer.mean() > p95
print(f"   Null, {SIM} trekk:            95 % terskel {100 * p95:.3f} %")
print(f"   K2: {'BESTOD' if k2 else 'FEILET'}")
lo, hi = ci(H["netto"].values)
k3 = H["netto"].mean() > 0 and lo > 0
print(f"\n   Netto etter {100 * KOST:.2f} % kostnad:  {100 * H['netto'].mean():.3f} % "
      f"(95 % {100 * lo:.3f} til {100 * hi:.3f})")
print(f"   Andel positive:             {100 * (H['netto'] > 0).mean():.1f} %")
print(f"   K3: {'BESTOD' if k3 else 'FEILET'}")

print(f"\n\n4. PER AAR\n")
pa = H.groupby("aar")["netto"].agg(["size", "mean"])
for aar, r in pa.iterrows():
    stolpe = "#" * min(int(abs(100 * r["mean"]) * 6), 40)
    print(f"   {aar}  {int(r['size']):>3} hendelser  {100 * r['mean']:>7.2f} %  "
          f"{'' if r['mean'] >= 0 else '-'}{stolpe}")

print(f"\n\n5. K4: TAALER FUNNET AT DEN BESTE PERIODEN FJERNES?\n")
aar_min, aar_maks = int(H["aar"].min()), int(H["aar"].max())
rader = []
for start in range(aar_min, aar_maks - VINDU_AAR + 2):
    slutt = start + VINDU_AAR - 1
    inne = H["aar"].between(start, slutt)
    uten = H[~inne]
    if len(uten) < 50:
        continue
    l, h = ci(uten["netto"].values)
    rader.append({"vindu": f"{start}-{slutt}", "n_vindu": int(inne.sum()),
                  "i_vindu": 100 * H[inne]["netto"].mean(),
                  "uten": 100 * uten["netto"].mean(), "lo": 100 * l, "hi": 100 * h})
T = pd.DataFrame(rader).sort_values("i_vindu", ascending=False)
print(f"   {'fjernet vindu':<14}{'n':>5}{'i vinduet':>12}{'uten vinduet':>14}{'95 % baand':>20}")
for _, r in T.iterrows():
    print(f"   {r['vindu']:<14}{int(r['n_vindu']):>5}{r['i_vindu']:>11.2f} %"
          f"{r['uten']:>13.2f} %   {r['lo']:>6.2f} til {r['hi']:>6.2f}")
verst = T.iloc[0]
k4 = verst["uten"] > 0 and verst["lo"] > 0
print(f"\n   Beste firaarsvindu: {verst['vindu']}, {verst['i_vindu']:.2f} % i vinduet")
print(f"   Uten det vinduet:   {verst['uten']:.2f} % "
      f"(95 % {verst['lo']:.2f} til {verst['hi']:.2f})")
print(f"   Kravet skrevet foer kjoering: positiv med nedre 95 % over null")
print(f"   K4: {'BESTOD' if k4 else 'FEILET'}")

ny = H[H["aar"] >= 2022]
lo5, hi5 = ci(ny["netto"].values)
k5 = len(ny) >= 30 and ny["netto"].mean() > 0 and lo5 > 0
print(f"\n\n6. K5: SISTE FEM AAR\n")
print(f"   2022 til 2026, {len(ny)} hendelser: {100 * ny['netto'].mean():.3f} % "
      f"(95 % {100 * lo5:.3f} til {100 * hi5:.3f})")
print(f"   K5: {'BESTOD' if k5 else 'FEILET'}")

print(f"\n\n7. DOMMEN, MOT KRITERIENE SKREVET FOER KJOERING\n")
for navn, v in (("V1 datoer", v1), ("K1 utvalg", k1), ("K2 kontroll", k2),
                ("K3 kostnader", k3), ("K4 STABILITET", k4), ("K5 nyere tid", k5)):
    print(f"   {navn:<18}{'BESTOD' if v else 'FEILET'}")
print()
if not k4:
    print("   K4 avgjoer, og den feiler. Funnet er en EPISODE, ikke en strategi:")
    print("   det forsvinner naar den beste firaarsperioden tas bort.")
    print("   SVARET ER NEI.")
elif all((v1, k1, k2, k3, k4, k5)):
    print(f"   ALLE KRAV HOLDER, K4 inkludert. Netto {100 * H['netto'].mean():.2f} % per")
    print(f"   handel foer skatt, og det taaler at beste periode fjernes.")
else:
    print("   K4 holder, men et annet krav feiler. Se listen over.")
