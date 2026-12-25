# ---------------------------------------------------------------------------
# sonde_kjor_utbyttefangst: kjoep dagen foer ex-utbytte, salg paa aapningen
# ex-dagen, norske aksjer. Frodes bestilling 25.12.2026.
#
# KRITERIENE STAAR HER, SKREVET FOER KJOERING, OG FLYTTES ALDRI.
#
# HYPOTESEN. Paa ex-dagen skal kursen i teorien falle med utbyttet. Faller den
# MINDRE, tjener den som eier aksjen over natten differansen: han faar utbyttet
# og taper mindre enn utbyttet i kurs. Internasjonalt er dette maalt mange
# ganger, og fallet er typisk 70 til 90 prosent av utbyttet.
#
# MAALET. For hver utbyttehendelse:
#   cum_close = raa sluttkurs siste handelsdag FOER ex-dagen
#   ex_open   = raa AAPNINGSKURS paa ex-dagen
#   y         = utbytte / cum_close                       (utbytteprosenten)
#   gap       = (ex_open - cum_close) / cum_close         (nattbevegelsen)
#   R         = gap + y                                   (strategiens brutto)
# Teorien sier gap = -y, altsaa R = 0. Fallforholdet rho = -gap / y er 1 i
# teorien og under 1 hvis kursen faller mindre enn utbyttet.
#
# RAA KURSER, IKKE JUSTERTE. Yahoos adjclose har allerede trukket ut utbyttet,
# saa den ville gitt null per konstruksjon. Sonden bruker indicators.quote:
# open og close uten justering. Splitt i naerheten av ex-dagen oedelegger
# maalingen, saa hendelser innen 5 dager fra en splitt kastes.
#
# TID (skillen tid-i-finans). Yahoo 1d for .OL er merket med AAPNINGEN, og
# datoen leses i boersens egen sone, Europe/Oslo, ikke UTC. Oslo Boers har
# aapningsauksjon 09:00 og sluttauksjon 16:20 norsk tid, saa baade cum_close og
# ex_open er auksjonskurser: en ordre «paa slutt» og «paa aapning» kan faktisk
# handles til dem. Ingenting i maalingen kommer fra fasiten: utbyttet og
# cum_close er kjent foer kjoepet, ex_open er det vi selger til.
#
# DATAKONTROLL FOER ALT ANNET.
#   D1 Er Yahoos utbyttedato virkelig EX-datoen? Den kan vaere betalingsdato
#      eller registreringsdato. Maales, ikke antas: fallforholdet rho maales paa
#      dag-1, dag 0 og dag+1. Er Yahoos dato ex-datoen, ligger fallet paa dag 0.
#      KRAV: median rho paa dag 0 skal vaere naermere 1,0 enn paa dag-1 og
#      dag+1, og |gap| skal vaere stoerst paa dag 0. Feiler dette, STOPPER
#      sonden: da er datoene ikke ex-datoer, og alt annet er meningsloest.
#   D2 Er aapningskursen ekte? Mange OSE-papirer har ingen aapningshandel, og
#      Yahoo rapporterer da forrige slutt. KRAV: et papir er med bare hvis
#      aapningen er forskjellig fra forrige slutt paa minst 80 % av dagene.
#      Papirer under det kastes, med antall oppgitt.
#
# KRITERIER, ALLE SKREVET FOER KJOERING:
#   K1 UTVALG. Minst 200 hendelser etter D1 og D2, fra minst 30 papirer og
#      minst 10 aar. Under det rapporteres sonden som for liten til aa svare.
#   K2 BRUTTO. Gjennomsnittlig R > 0, og null-baandet skal ikke daekke 0.
#   K3 KONTROLL, og dette er den avgjoerende. Nullhypotesen er IKKE at R = 0,
#      men at ex-dagens natt ikke skiller seg fra papirets ANDRE netter.
#      For hver hendelse trekkes en tilfeldig natt fra SAMME papir i SAMME
#      kvartal uten utbytte, 2000 trekk. KRAV: R minus papirets vanlige
#      nattbevegelse skal vaere positiv og over nullbaandets 95. persentil.
#      Dette er noedvendig fordi Oslo Boers har en kjent positiv nattdrift:
#      uten denne kontrollen maaler sonden driften og kaller den en strategi.
#   K4 KOSTNADER. 0,05 % kurtasje per side (Nordnet-nivaa) og 0,10 % slippasje,
#      til sammen 0,20 % tur-retur, trekkes fra. KRAV: fortsatt positiv.
#   K5 ROBUSTHET. Skal holde i minst 60 % av aarene, og skal ikke forsvinne naar
#      de 5 prosent stoerste utbytteprosentene tas ut.
#
# BESLUTNINGSREGEL, SKREVET FOER KJOERING. Strategien er forsvarlig aa bruke
# bare hvis D1, D2, K1, K3, K4 og K5 alle holder. Holder K2 men ikke K3, er
# funnet nattdrift og ikke utbyttefangst, og svaret er nei. Holder K3 men ikke
# K4, finnes effekten men ikke pengene, og svaret er ogsaa nei.
#
# SKATT staar UTENFOR kriteriene, fordi den avhenger av Frodes egen situasjon,
# men den rapporteres: i Norge skattlegges utbytte og aksjegevinst med samme
# effektive sats (37,84 % i 2026, oppjustert alminnelig inntekt), saa et tapt
# kursfall og et mottatt utbytte motvirker hverandre omtrent krone for krone.
# Det gjoer utbyttefangst omtrent skattenoeytralt for en privatperson utenfor
# ASK, til forskjell fra land der utbytte skattlegges haardere enn gevinst.
# Innenfor fritaksmetoden (aksjeselskap) er utbyttet naesten skattefritt mens
# kurstapet ikke er fradragsberettiget, og da er fangst skattemessig ugunstig.
# Dette er en opplysning, ikke et raad, og satsene boer kontrolleres.
# ---------------------------------------------------------------------------

import io
import sys
import time

import numpy as np
import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (research script)"}
OSLO = "Europe/Oslo"
KURTASJE, SLIPPASJE = 0.0005, 0.0010      # per side, og tur-retur
MIN_HENDELSER, MIN_PAPIRER, MIN_AAR = 200, 30, 10
MIN_EKTE_AAPNING = 0.80
SIM = 2000
rng = np.random.default_rng(20261225)


def yahoo_raa(sym):
    """Raa OHLC i Europe/Oslo-datoer, pluss utbytte- og splitthendelser.
    IKKE justerte kurser: adjclose har alt trukket ut utbyttet."""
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
            # Yahoo 1d er merket med aapningen; les datoen i boersens sone.
            idx = (pd.to_datetime(res["timestamp"], unit="s", utc=True)
                   .tz_convert(OSLO).normalize().tz_localize(None))
            df = pd.DataFrame({"open": q.get("open"), "close": q.get("close"),
                               "volum": q.get("volume")}, index=idx)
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


def baand(x, p=(2.5, 97.5)):
    return float(np.percentile(x, p[0])), float(np.percentile(x, p[1]))


def bootstrap_snitt(v, n=4000):
    v = np.asarray(v, float)
    m = rng.integers(0, len(v), size=(n, len(v)))
    return baand(v[m].mean(axis=1))


print("SONDE: UTBYTTEFANGST PAA NORSKE AKSJER")
print("Kjoep dagen foer ex-utbytte, salg paa aapningen ex-dagen.")
print("Kriteriene staar oeverst i filen, skrevet foer kjoering.\n")

# --------------------------------------------------------------- 1. univers
print("1. UNIVERS\n")
r = requests.post("https://live.euronext.com/en/pd_es/data/stocks/download?mics=XOSL%2CMERK%2CXOAS",
                  data={"args[initialLetter]": "", "args[fe_type]": "csv",
                        "args[fe_decimal_separator]": ".", "args[fe_date_format]": "d/m/Y"},
                  headers=UA, timeout=60)
liste = pd.read_csv(io.StringIO(r.content.decode("utf-8-sig")), sep=";", skiprows=[1, 2, 3])
liste = liste[liste["Currency"].isin(["NOK", "USD", "EUR"]) & liste["Symbol"].notna()]
print(f"   Euronext-listen: {len(liste)} papirer")

DATA, kastet_aapning, uten_utbytte = {}, [], 0
for k, (_, rad) in enumerate(liste.iterrows()):
    sym = str(rad["Symbol"]).strip().replace(" ", "-") + ".OL"
    ut = yahoo_raa(sym)
    time.sleep(0.2)
    if ut is None:
        continue
    df, div, spl = ut
    if len(df) < 250 or not div:
        if len(df) >= 250:
            uten_utbytte += 1
        continue
    # D2: er aapningskursen ekte, eller bare forrige slutt?
    ekte = float((df["open"].values[1:] != df["close"].values[:-1]).mean())
    if ekte < MIN_EKTE_AAPNING:
        kastet_aapning.append((sym, ekte))
        continue
    DATA[sym] = (df, div, spl, str(rad["Name"]), ekte)
    if (k + 1) % 50 == 0:
        print(f"   ... {k + 1} av {len(liste)} forsoekt, {len(DATA)} med utbytte og ekte aapning")

print(f"\n   {len(DATA)} papirer med utbyttehistorikk og ekte aapningskurs")
print(f"   {uten_utbytte} papirer hadde nok historikk men ingen utbytter")
print(f"   D2: {len(kastet_aapning)} papirer kastet fordi aapningen oftest er lik forrige slutt")
for s, e in sorted(kastet_aapning, key=lambda x: x[1])[:5]:
    print(f"      {s}: ekte aapning bare {100 * e:.0f} % av dagene")
if not DATA:
    sys.exit("Ingen papirer igjen. Sonden stopper.")

# ------------------------------------------------------- 2. D1: er dato ex?
print("\n\n2. DATAKONTROLL D1: ER YAHOOS UTBYTTEDATO VIRKELIG EX-DATOEN?\n")
print("   Fallforholdet rho = -gap / y maales paa dag-1, dag 0 og dag+1.")
print("   Er datoen ex-datoen, ligger fallet paa dag 0 og rho naermest 1,0.\n")


def hendelser(forskyv=0):
    """Hendelser med rho og R, der ex-dagen forskyves `forskyv` handelsdager."""
    ut = []
    for sym, (df, div, spl, navn, _) in DATA.items():
        dato = df.index
        pos = {d: i for i, d in enumerate(dato)}
        for d, bel in div.items():
            i = pos.get(d)
            if i is None:                      # utbyttedato uten handelsdag
                nxt = dato[dato >= d]
                if len(nxt) == 0:
                    continue
                i = pos[nxt[0]]
            i += forskyv
            if i < 1 or i >= len(df):
                continue
            if any(abs((dato[i] - s).days) <= 5 for s in spl):
                continue
            cum = float(df["close"].iloc[i - 1])
            ope = float(df["open"].iloc[i])
            if cum <= 0 or ope <= 0 or bel <= 0:
                continue
            y = bel / cum
            if y > 0.30:                       # 30 % «utbytte» er en kapitalnedsettelse
                continue
            gap = ope / cum - 1.0
            ut.append({"sym": sym, "navn": navn, "dato": dato[i], "aar": dato[i].year,
                       "kvartal": dato[i].quarter, "i": i, "y": y, "gap": gap,
                       "R": gap + y, "rho": -gap / y if y > 0 else np.nan})
    return pd.DataFrame(ut)


H = {k: hendelser(k) for k in (-1, 0, 1)}
print(f"   {'forskyvning':<14}{'n':>7}{'median rho':>13}{'snitt |gap|':>14}")
for k in (-1, 0, 1):
    h = H[k]
    if h.empty:
        print(f"   {('dag ' + str(k)):<14}{0:>7}")
        continue
    print(f"   {('dag ' + ('%+d' % k if k else '0')):<14}{len(h):>7}"
          f"{h['rho'].median():>13.2f}{100 * h['gap'].abs().mean():>13.2f} %")

h0, hm, hp = H[0], H[-1], H[1]
d1_rho = abs(h0["rho"].median() - 1) < min(abs(hm["rho"].median() - 1), abs(hp["rho"].median() - 1))
d1_gap = h0["gap"].abs().mean() > max(hm["gap"].abs().mean(), hp["gap"].abs().mean())
print(f"\n   rho naermest 1,0 paa dag 0:   {'JA' if d1_rho else 'NEI'}")
print(f"   stoerst |gap| paa dag 0:      {'JA' if d1_gap else 'NEI'}")
if not (d1_rho and d1_gap):
    print("\n   D1 FEILET: Yahoos utbyttedato er ikke ex-datoen.")
    print("   Sonden stopper. Alt annet ville vaert meningsloest.")
    sys.exit(0)
print("\n   D1 BESTOD: datoen oppfoerer seg som en ex-dato.")

H = h0
print(f"\n   Utvalg: {len(H)} hendelser, {H['sym'].nunique()} papirer, "
      f"{H['aar'].nunique()} aar ({H['aar'].min()} til {H['aar'].max()})")
k1 = len(H) >= MIN_HENDELSER and H["sym"].nunique() >= MIN_PAPIRER and H["aar"].nunique() >= MIN_AAR
print(f"   K1 UTVALG: {'BESTOD' if k1 else 'FEILET'}")

# ------------------------------------------------------------ 3. K2 brutto
print("\n\n3. K2: BRUTTO, FOER KOSTNADER\n")
R = H["R"].values
lo, hi = bootstrap_snitt(R)
print(f"   Median fallforhold rho:        {H['rho'].median():.2f}  "
      f"(1,00 = kursen faller noeyaktig med utbyttet)")
print(f"   Snitt utbytteprosent y:        {100 * H['y'].mean():.2f} %")
print(f"   Snitt nattbevegelse gap:       {100 * H['gap'].mean():.2f} %")
print(f"   Snitt R = gap + y:             {100 * R.mean():.3f} %   "
      f"(95 % {100 * lo:.3f} til {100 * hi:.3f})")
print(f"   Median R:                      {100 * np.median(R):.3f} %")
print(f"   Andel positive:                {100 * (R > 0).mean():.1f} %")
k2 = R.mean() > 0 and lo > 0
print(f"\n   K2: {'BESTOD' if k2 else 'FEILET'}")

# -------------------------------------------------- 4. K3 kontroll, nattdrift
print("\n\n4. K3: KONTROLL MOT PAPIRETS ANDRE NETTER\n")
print("   Oslo Boers har en kjent positiv nattdrift. Uten denne kontrollen")
print("   maaler sonden driften og kaller den en strategi.\n")

VANLIG = {}
for sym, (df, div, spl, navn, _) in DATA.items():
    g = (df["open"].values[1:] / df["close"].values[:-1] - 1.0)
    d = df.index[1:]
    exi = set()
    for dd in div:
        for off in (-1, 0, 1):
            exi.add(dd + pd.Timedelta(days=off))
    ok = ~pd.Series(d).isin(exi).values & np.isfinite(g) & (np.abs(g) < 0.5)
    VANLIG[sym] = (g[ok], pd.Series(d[ok]).dt.quarter.values)

vanlig_snitt = []
for _, rad in H.iterrows():
    g, kv = VANLIG.get(rad["sym"], (np.array([]), np.array([])))
    m = g[kv == rad["kvartal"]] if len(g) else g
    if len(m) < 5:
        m = g
    vanlig_snitt.append(np.mean(m) if len(m) else np.nan)
H = H.assign(vanlig=vanlig_snitt)
Hk = H.dropna(subset=["vanlig"])
mer = (Hk["R"] - Hk["vanlig"]).values
print(f"   Papirenes vanlige nattbevegelse: {100 * Hk['vanlig'].mean():.3f} % i snitt")
print(f"   R minus vanlig natt:             {100 * mer.mean():.3f} %")

sim = np.empty(SIM)
for b in range(SIM):
    trekk = []
    for _, rad in Hk.iterrows():
        g, kv = VANLIG[rad["sym"]]
        m = g[kv == rad["kvartal"]] if len(g) else g
        if len(m) < 5:
            m = g
        trekk.append(m[rng.integers(0, len(m))] if len(m) else 0.0)
    trekk = np.asarray(trekk)
    sim[b] = (trekk - Hk["vanlig"].values).mean()
p95 = float(np.percentile(sim, 95))
print(f"   Null (tilfeldig natt, {SIM} trekk):  95 % terskel {100 * p95:.3f} %, "
      f"baand {100 * np.percentile(sim, 2.5):.3f} til {100 * np.percentile(sim, 97.5):.3f}")
k3 = mer.mean() > 0 and mer.mean() > p95
print(f"\n   K3: {'BESTOD' if k3 else 'FEILET'}")

# ----------------------------------------------------------- 5. K4 kostnader
print("\n\n5. K4: ETTER KOSTNADER\n")
kost = 2 * KURTASJE + SLIPPASJE
netto = mer - kost
lo4, hi4 = bootstrap_snitt(netto)
print(f"   Kurtasje 2 x {100 * KURTASJE:.2f} % + slippasje {100 * SLIPPASJE:.2f} % "
      f"= {100 * kost:.2f} % tur-retur")
print(f"   Netto per handel:              {100 * netto.mean():.3f} %   "
      f"(95 % {100 * lo4:.3f} til {100 * hi4:.3f})")
print(f"   Andel positive etter kostnad:  {100 * (netto > 0).mean():.1f} %")
k4 = netto.mean() > 0 and lo4 > 0
print(f"\n   K4: {'BESTOD' if k4 else 'FEILET'}")

# ----------------------------------------------------------- 6. K5 robusthet
print("\n\n6. K5: ROBUSTHET\n")
Hk = Hk.assign(mer=mer, netto=netto)
per_aar = Hk.groupby("aar")["netto"].agg(["mean", "size"])
pos_aar = (per_aar["mean"] > 0).mean()
print(f"   {'aar':<7}{'n':>6}{'netto':>10}")
for aar, rad in per_aar.iterrows():
    print(f"   {aar:<7}{int(rad['size']):>6}{100 * rad['mean']:>9.2f} %")
print(f"\n   Positive aar: {100 * pos_aar:.0f} % ({int((per_aar['mean'] > 0).sum())} av {len(per_aar)})")

gr = Hk["y"].quantile(0.95)
uten_topp = Hk[Hk["y"] <= gr]
print(f"   Uten de 5 % stoerste utbytteprosentene (over {100 * gr:.1f} %): "
      f"{100 * uten_topp['netto'].mean():.3f} % paa {len(uten_topp)} hendelser")
k5 = pos_aar >= 0.60 and uten_topp["netto"].mean() > 0
print(f"\n   K5: {'BESTOD' if k5 else 'FEILET'}")

# ---------------------------------------------------------------- 7. dommen
print("\n\n7. DOMMEN, MOT BESLUTNINGSREGELEN SKREVET FOER KJOERING\n")
for navn, v in (("K1 utvalg", k1), ("K2 brutto", k2), ("K3 kontroll", k3),
                ("K4 kostnader", k4), ("K5 robusthet", k5)):
    print(f"   {navn:<16}{'BESTOD' if v else 'FEILET'}")
if k1 and k3 and k4 and k5:
    print("\n   ALLE KRAV HOLDER. Strategien er forsvarlig aa bruke.")
elif k2 and not k3:
    print("\n   NEI. K2 holder, men K3 feiler: det som er maalt er Oslo Boers'")
    print("   nattdrift, ikke utbyttefangst. Samme penger finnes ved aa eie")
    print("   hva som helst over natten, uten aa lete etter ex-datoer.")
elif k3 and not k4:
    print("\n   NEI. Effekten finnes, men ikke pengene: kostnadene spiser den.")
else:
    print("\n   NEI. Minst ett krav feiler, se listen over.")

print("\n\n8. STOERSTE OG MINSTE ENKELTHENDELSER (kontroll for aapenbare datafeil)\n")
for tittel, d in (("Stoerst R", Hk.nlargest(5, "R")), ("Minst R", Hk.nsmallest(5, "R"))):
    print(f"   {tittel}:")
    for _, x in d.iterrows():
        print(f"      {x['dato'].date()}  {x['sym']:<12}y {100 * x['y']:>5.1f} %  "
              f"gap {100 * x['gap']:>7.1f} %  R {100 * x['R']:>7.1f} %")
