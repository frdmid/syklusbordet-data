# ---------------------------------------------------------------------------
# sonde_kjor_utbyttefangst2: utbyttefangst paa norske aksjer, andre runde.
#
# KRITERIENE STAAR HER, SKREVET FOER KJOERING, OG FLYTTES ALDRI.
#
# HVORFOR RUNDE TO. Runde én (sonde_kjor_utbyttefangst, 25.12.2026) bestod ALLE
# sine fem kriterier, med netto 1,22 % per handel mot et nullbaand paa 0,10 %.
# Jeg tror likevel ikke paa det, og grunnen staar i sondens egen seksjon 8:
#   VEND.OL   utbytte 27,5 % av kursen, nattbevegelse  +0,4 %
#   YAR.OL    utbytte 14,6 %,            nattbevegelse  +0,5 %
#   HAUTO.OL  utbytte 18,7 %,            nattbevegelse  +1,3 %
# En aksje som deler ut en fjerdedel av verdien aapner ikke flatt dagen etter.
# Og median fallforhold rho var 0,49, mot 0,7 til 0,9 i internasjonal
# litteratur. Mistanken: for deler av utvalget er Yahoos utbyttedato IKKE
# ex-datoen, men registrerings- eller betalingsdato. Da har fallet alt skjedd,
# mens sonden likevel krediterer hele utbyttet. Det ville laget en kant av
# ingenting.
#
# D1-KRAVET I RUNDE ÉN VAR FOR SVAKT. Det spurte bare hvilken av dag-1, dag 0 og
# dag+1 som laa NAERMEST 1,0. Dag 0 vant med 0,49, og det bestod. Men 0,49 er
# ikke i naerheten av 1,0, og en median paa 0,49 er nettopp det en BLANDING ville
# gitt: halvparten riktige datoer med rho naer 1, halvparten gale med rho naer 0.
#
# FRODES FILTER, 25.12.2026: «Fjern tilfeller hvor mer enn 15% av selskapets
# verdi utbetales som utbytte.» Lagt inn som MAKS_Y. Slike utbetalinger er
# kapitalnedsettelser og likvidasjonsutbytter, ikke vanlig utbytte. Merk at
# filteret ikke loeser datoproblemet: Yara sto paa 14,6 %, altsaa under grensen.
#
# NYTT I RUNDE TO:
#   A. MELLOMLAGRING av raa Yahoo-data, saa kontrollene kan kjoeres om igjen
#      uten aa hente 286 papirer paa nytt.
#   B. HVOR LIGGER FALLET? For hver hendelse soekes det i et vindu paa +/-10
#      handelsdager etter dagen med det stoerste ENKELTDAGSFALLET. Ligger
#      Yahoos dato riktig, er svaret dag 0. Dette er en DIAGNOSE, og brukes
#      ikke til aa flytte datoen og deretter maale kanten: det ville vaert aa
#      tilpasse seg fasiten.
#   C. rho PER PAPIR, ikke bare samlet. Er blandingen MELLOM papirer, kan de
#      gode beholdes. Er den INNAD i papirer, er dataene ubrukelige.
#   D. FORDELINGEN av rho, for aa se om den er todelt.
#
# KRITERIER, ALLE SKREVET FOER KJOERING:
#   D1 (STRAMMET) Median rho paa dag 0, for hendelser med y <= 15 %, skal ligge
#      mellom 0,70 og 1,15. Det er intervallet internasjonal litteratur finner,
#      og et ex-fall kan ikke vaere stoerre enn utbyttet uten at noe annet
#      skjer. Lavere median betyr at datoene ikke er ex-datoer.
#   D2 Andelen «umulige» hendelser, altsaa y over 3 % med nattbevegelse under
#      0,5 %, skal vaere under 10 %. Over det er dataene ikke til aa stole paa.
#   K1 UTVALG. Minst 200 hendelser, 30 papirer, 10 aar.
#   K2 BRUTTO. Snitt R > 0 med nullbaandet utenfor 0.
#   K3 KONTROLL mot papirets andre netter, samme kvartal, 2000 trekk.
#      KRAV: R minus vanlig natt over nullbaandets 95. persentil.
#   K4 KOSTNADER. 0,20 % tur-retur trukket fra. KRAV: fortsatt positiv.
#   K5 ROBUSTHET. Positiv i minst 60 % av aarene.
#
# BESLUTNINGSREGEL, SKREVET FOER KJOERING. **D1 og D2 avgjoer alt.** Feiler en
# av dem, rapporteres sonden som en DATAFEIL og ikke som et resultat, uansett
# hvor pene K2 til K5 ser ut. Det var nettopp feilen i runde én: kriteriene
# maalte strategien foer de hadde slaatt fast at dataene var ekte. Holder D1 og
# D2, gjelder K1 til K5 som i runde én.
#
# TID (skillen tid-i-finans). Yahoo 1d for .OL er merket med AAPNINGEN, lest i
# Europe/Oslo. Oslo Boers har aapningsauksjon 09:00 og sluttauksjon 16:20 norsk
# tid, saa cum_close og ex_open er auksjonskurser som kan handles. Raa kurser,
# ikke adjclose, som alt har trukket ut utbyttet.
# ---------------------------------------------------------------------------

import io
import os
import pickle
import sys
import time

import numpy as np
import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (research script)"}
OSLO = "Europe/Oslo"
BUF = "/tmp/claude-0/s/879722809328/scratchpad/utbytte_raa.pkl"
MAKS_Y = 0.15                 # Frodes filter, 25.12.2026
KURTASJE, SLIPPASJE = 0.0005, 0.0010
MIN_HENDELSER, MIN_PAPIRER, MIN_AAR = 200, 30, 10
MIN_EKTE_AAPNING = 0.80
D1_LAV, D1_HOEY = 0.70, 1.15
D2_MAKS_UMULIG = 0.10
SIM = 2000
rng = np.random.default_rng(20261225)


def yahoo_raa(sym):
    for i in range(3):
        try:
            j = requests.get(
                f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                f"?period1=946684800&period2={int(time.time())}&interval=1d"
                f"&events=div%7Csplit", headers=UA, timeout=30).json()
            res = (j.get("chart") or {}).get("result")
            if not res or "timestamp" not in res[0]:
                return None
            res = res[0]
            q = res["indicators"]["quote"][0]
            idx = (pd.to_datetime(res["timestamp"], unit="s", utc=True)
                   .tz_convert(OSLO).normalize().tz_localize(None))
            df = pd.DataFrame({"open": q.get("open"), "close": q.get("close"),
                               "low": q.get("low"), "high": q.get("high")}, index=idx)
            df = df[(df["open"] > 0) & (df["close"] > 0)].dropna(subset=["open", "close"])
            df = df[~df.index.duplicated(keep="last")].sort_index()
            ev = res.get("events") or {}
            div = {(pd.Timestamp(v["date"], unit="s", tz="UTC").tz_convert(OSLO)
                    .normalize().tz_localize(None)): float(v["amount"])
                   for v in (ev.get("dividends") or {}).values() if v.get("amount")}
            spl = {(pd.Timestamp(v["date"], unit="s", tz="UTC").tz_convert(OSLO)
                    .normalize().tz_localize(None))
                   for v in (ev.get("splits") or {}).values()}
            return df, div, spl
        except Exception:
            time.sleep(2 * (i + 1))
    return None


def hent_alt():
    if os.path.exists(BUF):
        with open(BUF, "rb") as f:
            d = pickle.load(f)
        print(f"   Mellomlager: {len(d)} papirer lest fra disk")
        return d
    r = requests.post("https://live.euronext.com/en/pd_es/data/stocks/download"
                      "?mics=XOSL%2CMERK%2CXOAS",
                      data={"args[initialLetter]": "", "args[fe_type]": "csv",
                            "args[fe_decimal_separator]": ".",
                            "args[fe_date_format]": "d/m/Y"}, headers=UA, timeout=60)
    liste = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig")), sep=";", skiprows=[1, 2, 3])
    liste = liste[liste["Currency"].isin(["NOK", "USD", "EUR"]) & liste["Symbol"].notna()]
    print(f"   Euronext-listen: {len(liste)} papirer, henter ...")
    D = {}
    for k, (_, rad) in enumerate(liste.iterrows()):
        sym = str(rad["Symbol"]).strip().replace(" ", "-") + ".OL"
        ut = yahoo_raa(sym)
        time.sleep(0.2)
        if ut is None:
            continue
        df, div, spl = ut
        if len(df) < 250 or not div:
            continue
        ekte = float((df["open"].values[1:] != df["close"].values[:-1]).mean())
        D[sym] = (df, div, spl, str(rad["Name"]), ekte)
        if (k + 1) % 75 == 0:
            print(f"      {k + 1} av {len(liste)}, {len(D)} med utbytte")
    os.makedirs(os.path.dirname(BUF), exist_ok=True)
    with open(BUF, "wb") as f:
        pickle.dump(D, f)
    print(f"   {len(D)} papirer hentet og lagret")
    return D


def baand(x, p=(2.5, 97.5)):
    return float(np.percentile(x, p[0])), float(np.percentile(x, p[1]))


def bootstrap_snitt(v, n=4000):
    v = np.asarray(v, float)
    if len(v) == 0:
        return float("nan"), float("nan")
    m = rng.integers(0, len(v), size=(n, len(v)))
    return baand(v[m].mean(axis=1))


print("SONDE: UTBYTTEFANGST PAA NORSKE AKSJER, RUNDE TO")
print("Kriteriene staar oeverst i filen, skrevet foer kjoering.")
print(f"Frodes filter: hendelser med utbytte over {100 * MAKS_Y:.0f} % av kursen er ute.\n")

print("1. DATA\n")
RAA = hent_alt()
DATA = {s: v for s, v in RAA.items() if v[4] >= MIN_EKTE_AAPNING}
print(f"   {len(RAA)} papirer med utbytte, {len(DATA)} med ekte aapningskurs "
      f"(over {100 * MIN_EKTE_AAPNING:.0f} % av dagene)")
if not DATA:
    sys.exit("Ingen papirer igjen.")


def hendelser(forskyv=0, maks_y=MAKS_Y):
    ut = []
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
            i += forskyv
            if i < 1 or i >= len(df):
                continue
            if any(abs((dato[i] - s).days) <= 5 for s in spl):
                continue
            cum, ope = float(c[i - 1]), float(o[i])
            if cum <= 0 or ope <= 0 or bel <= 0:
                continue
            y = bel / cum
            if y > maks_y:
                continue
            # B. hvor ligger det stoerste enkeltdagsfallet i +/-10 dager?
            a, b = max(1, i - 10), min(len(df), i + 11)
            fall = c[a:b] / c[a - 1:b - 1] - 1.0
            hvor = int(np.argmin(fall)) + a - i if b > a else 0
            gap = ope / cum - 1.0
            ut.append({"sym": sym, "navn": navn, "dato": dato[i], "aar": dato[i].year,
                       "kvartal": dato[i].quarter, "y": y, "gap": gap, "R": gap + y,
                       "rho": -gap / y, "fall_dag": hvor,
                       "stoerste_fall": float(np.min(fall)) if b > a else np.nan})
    return pd.DataFrame(ut)


print("\n\n2. D1 (STRAMMET): LIGGER FALLET PAA YAHOOS DATO, OG ER DET STORT NOK?\n")
H = {k: hendelser(k) for k in (-1, 0, 1)}
print(f"   {'forskyvning':<14}{'n':>7}{'median rho':>13}{'snitt |gap|':>14}")
for k in (-1, 0, 1):
    h = H[k]
    print(f"   {('dag ' + ('%+d' % k if k else '0')):<14}{len(h):>7}"
          f"{h['rho'].median():>13.2f}{100 * h['gap'].abs().mean():>13.2f} %")
H = H[0]
med = float(H["rho"].median())
print(f"\n   Median rho paa dag 0, med Frodes filter: {med:.2f}")
print(f"   Kravet skrevet foer kjoering:            {D1_LAV:.2f} til {D1_HOEY:.2f}")
d1 = D1_LAV <= med <= D1_HOEY
print(f"   D1: {'BESTOD' if d1 else 'FEILET'}")

print("\n\n3. D2: HVOR MANGE HENDELSER ER FYSISK UMULIGE?\n")
stor = H[H["y"] > 0.03]
umulig = stor[stor["gap"].abs() < 0.005]
and_um = len(umulig) / max(len(stor), 1)
print(f"   Utbytte over 3 % av kursen:              {len(stor)} hendelser")
print(f"   ... av dem med nattbevegelse under 0,5 %: {len(umulig)} = {100 * and_um:.1f} %")
print(f"   Kravet skrevet foer kjoering:             under {100 * D2_MAKS_UMULIG:.0f} %")
d2 = and_um < D2_MAKS_UMULIG
print(f"   D2: {'BESTOD' if d2 else 'FEILET'}")

print("\n\n4. FORDELINGEN AV rho: ÉN KLYNGE ELLER TO?\n")
kv = [-9, -0.2, 0.2, 0.5, 0.8, 1.2, 9]
nav = ["under -0,2", "-0,2 til 0,2 (intet fall)", "0,2 til 0,5", "0,5 til 0,8",
       "0,8 til 1,2 (som teorien)", "over 1,2"]
print(f"   {'rho':<28}{'n':>6}{'andel':>8}")
for a, b, n in zip(kv[:-1], kv[1:], nav):
    m = int(((H["rho"] >= a) & (H["rho"] < b)).sum())
    print(f"   {n:<28}{m:>6}{100 * m / len(H):>7.1f} %")

print("\n\n5. HVOR LIGGER DET STOERSTE FALLET I VINDUET?\n")
print(f"   {'dag':<8}{'n':>6}{'andel':>8}   (0 = Yahoos dato er riktig)")
vt = H["fall_dag"].value_counts().sort_index()
for dag in sorted(vt.index):
    if abs(dag) <= 3 or vt[dag] / len(H) > 0.03:
        print(f"   {('%+d' % dag if dag else '0'):<8}{vt[dag]:>6}{100 * vt[dag] / len(H):>7.1f} %")
print(f"\n   Paa dag 0: {100 * (H['fall_dag'] == 0).mean():.1f} %")

print("\n\n6. rho PER PAPIR: ER BLANDINGEN MELLOM ELLER INNAD I PAPIRER?\n")
pp = H.groupby("sym").agg(n=("rho", "size"), median_rho=("rho", "median"),
                          spredning=("rho", "std")).query("n >= 8")
print(f"   {len(pp)} papirer med minst 8 hendelser")
print(f"   Papirer med median rho under 0,3:  {int((pp['median_rho'] < 0.3).sum())}")
print(f"   ... mellom 0,3 og 0,7:             {int(((pp['median_rho'] >= 0.3) & (pp['median_rho'] < 0.7)).sum())}")
print(f"   ... over 0,7 (som teorien):        {int((pp['median_rho'] >= 0.7).sum())}")
print(f"   Median spredning INNAD i papirer:  {pp['spredning'].median():.2f}")
print("   Er spredningen innad stor, er blandingen per hendelse, ikke per papir,")
print("   og da kan ingen utvelgelse av «gode» papirer redde sonden.\n")
print(f"   {'papir':<12}{'n':>5}{'median rho':>12}")
for s, r in pp.sort_values("median_rho").head(6).iterrows():
    print(f"   {s:<12}{int(r['n']):>5}{r['median_rho']:>12.2f}")
print("   ...")
for s, r in pp.sort_values("median_rho").tail(4).iterrows():
    print(f"   {s:<12}{int(r['n']):>5}{r['median_rho']:>12.2f}")

if not (d1 and d2):
    print("\n\n7. DOMMEN, MOT BESLUTNINGSREGELEN SKREVET FOER KJOERING\n")
    print(f"   D1 {'BESTOD' if d1 else 'FEILET'}, D2 {'BESTOD' if d2 else 'FEILET'}.")
    print("   Beslutningsregelen sier at dette er en DATAFEIL og ikke et resultat.")
    print("   Strategien er IKKE maalt, og tallene fra runde én skal ikke brukes.")
    print("   Det som trengs er ex-datoer fra en uavhengig kilde, ikke Yahoos.")
    R = H["R"].values
    print(f"\n   Til opplysning, og dette er ALTSAA IKKE ET RESULTAT:")
    print(f"      snitt R med Frodes filter: {100 * R.mean():.3f} % paa {len(H)} hendelser")
    print(f"      median rho:                {med:.2f}")
    sys.exit(0)

print("\n\n7. K2 TIL K5\n")
R = H["R"].values
lo, hi = bootstrap_snitt(R)
print(f"   Snitt R: {100 * R.mean():.3f} % (95 % {100 * lo:.3f} til {100 * hi:.3f}), "
      f"n = {len(H)}")
k1 = len(H) >= MIN_HENDELSER and H["sym"].nunique() >= MIN_PAPIRER and H["aar"].nunique() >= MIN_AAR
k2 = R.mean() > 0 and lo > 0

VANLIG = {}
for sym, (df, div, spl, navn, _) in DATA.items():
    g = df["open"].values[1:] / df["close"].values[:-1] - 1.0
    d = df.index[1:]
    exi = {dd + pd.Timedelta(days=o) for dd in div for o in (-1, 0, 1)}
    ok = ~pd.Series(d).isin(exi).values & np.isfinite(g) & (np.abs(g) < 0.5)
    VANLIG[sym] = (g[ok], pd.Series(d[ok]).dt.quarter.values)


def vanlig_for(sym, kvartal):
    g, kv = VANLIG.get(sym, (np.array([]), np.array([])))
    m = g[kv == kvartal] if len(g) else g
    return m if len(m) >= 5 else g


H = H.assign(vanlig=[np.mean(vanlig_for(r["sym"], r["kvartal"])) if len(vanlig_for(r["sym"], r["kvartal"])) else np.nan
                     for _, r in H.iterrows()]).dropna(subset=["vanlig"])
mer = (H["R"] - H["vanlig"]).values
sim = np.empty(SIM)
for b in range(SIM):
    tr = [vanlig_for(r["sym"], r["kvartal"])[rng.integers(0, len(vanlig_for(r["sym"], r["kvartal"])))]
          for _, r in H.iterrows()]
    sim[b] = (np.asarray(tr) - H["vanlig"].values).mean()
p95 = float(np.percentile(sim, 95))
k3 = mer.mean() > 0 and mer.mean() > p95
print(f"   R minus vanlig natt: {100 * mer.mean():.3f} %, null 95 % {100 * p95:.3f} %")

netto = mer - (2 * KURTASJE + SLIPPASJE)
lo4, _ = bootstrap_snitt(netto)
k4 = netto.mean() > 0 and lo4 > 0
print(f"   Netto etter kostnader: {100 * netto.mean():.3f} % (95 % nedre {100 * lo4:.3f})")

H = H.assign(netto=netto)
pa = H.groupby("aar")["netto"].mean()
k5 = (pa > 0).mean() >= 0.60
print(f"   Positive aar: {100 * (pa > 0).mean():.0f} %")

print("\n\n8. DOMMEN\n")
for navn, v in (("D1 datoer", d1), ("D2 umulige", d2), ("K1 utvalg", k1),
                ("K2 brutto", k2), ("K3 kontroll", k3), ("K4 kostnader", k4),
                ("K5 robusthet", k5)):
    print(f"   {navn:<16}{'BESTOD' if v else 'FEILET'}")
print("\n   " + ("ALLE KRAV HOLDER." if all((d1, d2, k1, k2, k3, k4, k5))
                 else "MINST ETT KRAV FEILER. Strategien er ikke forsvarlig."))
