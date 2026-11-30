# ---------------------------------------------------------------------------
# sonde_kjor_halvleder: kan halvledere bli et segment paa bordet
#
# Frodes bestilling 30.11.2026, etter spoersmaalet om metodikken kan foelge
# halvledere eller AI compute som raavarer.
#
# ===========================================================================
# KRITERIENE, SKREVET FOER MAALING
# ===========================================================================
# Sonden foelger samme form som sonde_kjor_laks (24.09.2026): K1 prisserien,
# K2 skaarene, K3 papirene, K4 signalet, K5 tilbudssiden. Den endrer
# ingenting paa bordet.
#
# K1 PRISSERIEN. Amerikansk produsentpris for halvledere, FRED-serien
#    PCU334413334413 (Semiconductor and Related Device Manufacturing),
#    maanedlig fra januar 1967, gratis og automatiserbar. Samme type kilde
#    som oljeservice kom inn paa 29.09.2026. Deflateres med CPIAUCSL til
#    dagens nivaa, som resten av bordet.
#    VIKTIG FORBEHOLD, skrevet foer maaling: dette er HELE naeringen og ikke
#    minnebrikker. DRAM og NAND er de ekte raavarene i sektoren, mens
#    logikkbrikker er forhandlede kontrakter og differensierte produkter,
#    altsaa naermere kalium enn kobber. En DRAM-spesifikk PPI finnes ikke
#    gratis; den naermeste underserien, PCU3344133344131, er
#    «Integrated Circuit Packages» og ikke minne. Sonden maaler derfor den
#    brede serien og spoer om den er god nok, i stedet for aa late som den
#    er en minnepris.
#    Krav: minst 240 maaneder, og siste observasjon hoeyst tre maaneder
#    gammel.
#
# K2 SKAARENE. Raa A er ventet UBRUKELIG her, og det er en prediksjon og
#    ikke en unnskyldning i etterkant: halvlederprisen faller strukturelt
#    (serien staar paa under 30 mot 100 i basisaaret), og bordets egen
#    forklaring sier at en serie med fallende realpris faar stigende raa
#    persentil av seg selv, uten at noe syklisk skjer. Sonden maaler hvor
#    mange maaneder raa A ligger over 80 for aa vise det med tall.
#    Krav for aa gaa videre: detrendet A maa skille syklusene. Konkret, og
#    valgt foer maaling: detrendet A skal ha vaert 80 eller hoeyere i minst
#    tre av de fem kjente nedturene i naeringen (2001-02, 2008-09, 2015-16,
#    2019, 2022-23), og i under 25 % av alle maanedene. Treffer den ikke
#    syklusene, er serien feil maal paa noe syklisk, og segmentet faller.
#
# K3 PAPIRENE. Bordets faste krav: minst 72 maaneder i vinduet fra 2016-01,
#    og korrelasjon i maanedsendringer paa 0,30 eller mer BAADE raatt (r) og
#    etter at verdensindeksen er trukket ut (rm). Det siste kravet er det som
#    luker ut papirer som bare foelger markedet, og det er avgjoerende her:
#    halvlederaksjer er en stor del av verdensindeksen selv.
#    Maales i dollar, som resten av instrumenttesten.
#    Kandidater, valgt foer maaling fordi de er de mest minnetunge og mest
#    omsatte: MU (Micron), 000660.KS (SK Hynix), 005930.KS (Samsung),
#    WDC (Western Digital), STX (Seagate). INTC og TSM er med som KONTRAST,
#    ikke som kandidater: de er logikk, og de skal etter hypotesen i K1
#    foelge serien svakere.
#    Krav: minst TO kandidater maa bestaa baade r og rm. Ellers faller
#    segmentet, slik urea og fiskemel falt.
#
# K4 SIGNALET. Beskrivende. Etter maaneder med detrendet A over 80 maales
#    den likt vektede kurven av de papirene som besto K3, 12 og 24 maaneder
#    fram, mot MSCI World (IWDA.L) i dollar. Klynger med 12 maaneders pause.
#    Skrevet foer maaling: dette KAN IKKE etablere et flagg. Med under fem
#    klynger er beste mulige p i en ensidig fortegnstest for svak, og
#    papirene har kort historikk i forhold til serien. Tallene er grunnlag
#    for Frodes vurdering, ikke et signal.
#
# K5 TILBUDSSIDEN B. Ikke maalt her, med vilje. B er investeringer delt paa
#    avskrivninger og krever regnskapstall fra SEC for Micron, Western
#    Digital og Seagate, pluss koreanske tall som ikke ligger i SEC.
#    Sonden sier bare om det er verdt aa gjoere, og hvorfor: minnesyklusen
#    ER kapasitetssyklusen, saa B er trolig sterkere her enn for de fleste
#    segmentene paa bordet.
#
# SAMLET KRITERIUM, SATT NAA: segmentet foreslaas for Frode bare hvis K1, K2
# og K3 alle bestaar. Bestaar de, er neste steg B fra SEC og deretter en
# Challenger med egen startdato, ikke et flagg paa bordet. Faller ett av
# dem, legges forslaget bort, og tersklene skal ikke flyttes for aa redde
# det.
#
# AI COMPUTE er vurdert og IKKE maalt her. Prisindeksene for GPU-timer
# (SemiAnalysis, Silicon Data) starter i 2023, spriker mellom kilder og
# ligger bak betalingsmur. Det er samme dom som tankratene fikk: for kort
# til persentil, staar som kontekst. En GPU-time er dessuten ikke fungibel
# over generasjoner, saa kvalitetsjusteringen er verre enn for halvledere.
# ===========================================================================

import io
import json
import os
import time
import warnings

import numpy as np
import pandas as pd
import requests

warnings.filterwarnings("ignore")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
PPI = "PCU334413334413"
KPI = "CPIAUCSL"
KAND = {"MU": "Micron", "000660.KS": "SK Hynix", "005930.KS": "Samsung",
        "WDC": "Western Digital", "STX": "Seagate"}
KONTRAST = {"INTC": "Intel (logikk)", "TSM": "TSMC (logikk)"}
VINDU_FRA = "2016-01"
NF_MIN, TERSKEL_R = 72, 0.30
A_GRENSE, PAUSE = 80, 12
NEDTURER = {"2001-02": ("2001-01", "2002-12"), "2008-09": ("2008-06", "2009-12"),
            "2015-16": ("2015-01", "2016-12"), "2019": ("2019-01", "2019-12"),
            "2022-23": ("2022-06", "2023-12")}
ROT = os.path.dirname(os.path.abspath(__file__))


def get(url, headers=UA):
    """headers=None for FRED. Maalt 30.11.2026: FRED svarer 200 paa under et
    sekund uten egen User-Agent, men lar forespoerselen henge til tidsavbrudd
    naar den har en nettleser-UA. Yahoo trenger motsatt sin UA. Nettverksfeil
    fanges og proeves paa nytt, ikke bare statuskoder."""
    sist = None
    for i in range(4):
        try:
            r = requests.get(url, headers=headers, timeout=60)
            if r.status_code in (429, 502, 503):
                time.sleep(4 * (i + 1))
                continue
            return r
        except requests.RequestException as e:
            sist = e
            time.sleep(4 * (i + 1))
    raise RuntimeError(f"kilden svarte ikke: {type(sist).__name__ if sist else 'statuskode'}")


def fred(sid):
    r = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", headers=None)
    d = pd.read_csv(io.StringIO(r.text))
    d.columns = ["t", "v"]
    d = d[d.v != "."]
    s = pd.Series(d.v.astype(float).values, index=pd.PeriodIndex(d.t, freq="M"))
    return s[~s.index.duplicated(keep="last")].sort_index()


def yahoo(sym):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
            f"?period1=0&period2={int(time.time())}&interval=1mo"
            f"&events=div%7Csplit&includeAdjustedClose=true").json()
    res = r["chart"]["result"][0]
    tz = (res.get("meta") or {}).get("exchangeTimezoneName") or "UTC"
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert(tz).to_period("M")
    adj = (res["indicators"].get("adjclose") or [{}])[0].get("adjclose")
    if not adj:
        adj = res["indicators"]["quote"][0]["close"]
    s = pd.Series(adj, index=idx).dropna()
    s = s[s > 0]
    return s[~s.index.duplicated(keep="last")], (res.get("meta") or {}).get("currency")


def pct_utvidende(s):
    """Persentil mot alt som var kjent til og med maaneden, som paa bordet.
    Hoey verdi = lav pris."""
    ut = []
    for i in range(len(s)):
        h = s.iloc[:i + 1]
        ut.append(100.0 * (h < s.iloc[i]).sum() / len(h) if len(h) > 1 else np.nan)
        ut[-1] = 100.0 - ut[-1] if not np.isnan(ut[-1]) else np.nan
    return pd.Series(ut, index=s.index)


def pct_rullende(s, aar=10):
    n = aar * 12
    ut = []
    for i in range(len(s)):
        h = s.iloc[max(0, i - n + 1):i + 1]
        ut.append(100.0 - 100.0 * (h < s.iloc[i]).sum() / len(h) if len(h) > 1 else np.nan)
    return pd.Series(ut, index=s.index)


RES = {}
print("=" * 78)
print("sonde_kjor_halvleder: kan halvledere bli et segment paa bordet")
print("Kriteriene K1 til K5 staar i toppen av fila, skrevet foer maaling.")
print("=" * 78)

# ------------------------------------------------------------------- K1
print("\nK1. PRISSERIEN")
ppi, kpi = fred(PPI), fred(KPI)
felles = ppi.index.intersection(kpi.index)
real = (ppi[felles] / kpi[felles] * float(kpi[felles].iloc[-1])).dropna()
print(f"   {PPI}: {len(ppi)} mnd, {ppi.index[0]} til {ppi.index[-1]}")
print(f"   nominell indeks: {float(ppi.iloc[0]):.1f} -> {float(ppi.iloc[-1]):.1f} "
      f"({100*(float(ppi.iloc[-1])/float(ppi.iloc[0])-1):+.0f} %)")
print(f"   realpris (KPI-deflatert): {float(real.iloc[0]):.1f} -> {float(real.iloc[-1]):.1f} "
      f"({100*(float(real.iloc[-1])/float(real.iloc[0])-1):+.0f} %)")
k1 = len(real) >= 240
print(f"   K1 {'BESTAAR' if k1 else 'FALLER'}: {len(real)} maaneder, krav 240")
RES["K1"] = {"n": len(real), "bestaar": bool(k1)}

# ------------------------------------------------------------------- K2
print("\nK2. SKAARENE")
A = pct_utvidende(real)
ln = np.log(real.astype(float))
trend = pd.Series(np.polyval(np.polyfit(np.arange(len(ln)), ln.values, 1), np.arange(len(ln))),
                  index=ln.index)
Ad = pct_utvidende(np.exp(ln - trend))
Ar = pct_rullende(real)
over80 = int((A >= 80).sum())
print(f"   raa A over 80 i {over80} av {len(A)} maaneder ({100*over80/len(A):.0f} %)"
      f"   <- den strukturelle fellen, som ventet")
print(f"   detrendet A naa {float(Ad.iloc[-1]):.1f}, rullende A naa {float(Ar.iloc[-1]):.1f},"
      f" raa A naa {float(A.iloc[-1]):.1f}")
traff = {}
for navn, (a, b) in NEDTURER.items():
    bit = Ad[(Ad.index >= pd.Period(a, "M")) & (Ad.index <= pd.Period(b, "M"))]
    traff[navn] = bool((bit >= A_GRENSE).any())
    topp = float(bit.max()) if len(bit) else float("nan")
    print(f"   {navn:8} detrendet A toppet paa {topp:5.1f}   {'TRAFF' if traff[navn] else 'bommet'}")
andel = 100.0 * float((Ad >= A_GRENSE).sum()) / len(Ad)
k2 = sum(traff.values()) >= 3 and andel < 25
print(f"   detrendet A over {A_GRENSE} i {andel:.0f} % av maanedene, krav under 25")
print(f"   K2 {'BESTAAR' if k2 else 'FALLER'}: traff {sum(traff.values())} av 5 nedturer, krav 3")
RES["K2"] = {"raa_over80_pst": round(100*over80/len(A), 1), "traff": traff,
             "andel_over": round(andel, 1), "bestaar": bool(k2)}

# ------------------------------------------------------------------- K3
print("\nK3. PAPIRENE (dollar, vindu fra " + VINDU_FRA + ")")
verden, _ = yahoo("IWDA.L")
r_ppi = np.log(real.astype(float)).diff()
rad, best = [], []
for tk, navn in list(KAND.items()) + list(KONTRAST.items()):
    try:
        s, val = yahoo(tk)
    except Exception as e:
        print(f"   {tk:10} {navn:22} FEILET {type(e).__name__}")
        continue
    if val and val.upper() != "USD":
        kurs = {"KRW": "KRW=X"}.get(val.upper())
        if kurs:
            fx, _ = yahoo(kurs)
            s = (s / fx.reindex(s.index)).dropna()
        else:
            print(f"   {tk:10} {navn:22} valuta {val}, ingen kurs, hoppet over")
            continue
    d = pd.concat({"p": np.log(s).diff(), "r": r_ppi, "w": np.log(verden).diff()}, axis=1).dropna()
    d = d[d.index >= pd.Period(VINDU_FRA, "M")]
    if len(d) < 24:
        print(f"   {tk:10} {navn:22} {len(d):4} mnd, for kort")
        continue
    r = float(np.corrcoef(d.p, d.r)[0, 1])
    rp = d.p - np.polyval(np.polyfit(d.w, d.p, 1), d.w)
    rr = d.r - np.polyval(np.polyfit(d.w, d.r, 1), d.w)
    rm = float(np.corrcoef(rp, rr)[0, 1])
    kand = tk in KAND
    ok = kand and len(d) >= NF_MIN and r >= TERSKEL_R and rm >= TERSKEL_R
    if ok:
        best.append(tk)
    print(f"   {tk:10} {navn:22} {len(d):4} mnd   r {r:+.3f}   rm {rm:+.3f}   "
          f"{'BESTAAR' if ok else ('kontrast' if not kand else 'faller')}")
    rad.append({"ticker": tk, "navn": navn, "nf": len(d), "r": round(r, 3), "rm": round(rm, 3),
                "kandidat": kand, "bestaar": bool(ok)})
k3 = len(best) >= 2
print(f"   K3 {'BESTAAR' if k3 else 'FALLER'}: {len(best)} kandidater besto, krav 2")
RES["K3"] = {"papirer": rad, "bestaatt": best, "bestaar": bool(k3)}

# ------------------------------------------------------------------- K4
print("\nK4. SIGNALET (beskrivende, avgjoer ingenting)")
if not best:
    print("   ingen papirer besto K3, ingenting aa maale")
else:
    kurs = {}
    for tk in best:
        s, val = yahoo(tk)
        if val and val.upper() != "USD":
            fx, _ = yahoo({"KRW": "KRW=X"}[val.upper()])
            s = (s / fx.reindex(s.index)).dropna()
        kurs[tk] = s
    sig = [t for t in Ad.index if Ad.get(t, 0) >= A_GRENSE]
    kl = []
    for t in sig:
        if not kl or (t.year * 12 + t.month) - (kl[-1][-1].year * 12 + kl[-1][-1].month) > PAUSE:
            kl.append([t])
        else:
            kl[-1].append(t)
    felles_start = max(s.index[0] for s in kurs.values())
    kl = [k for k in kl if k[0] >= felles_start]
    print(f"   {len(sig)} signalmaaneder, {len(kl)} klynger, hvorav "
          f"{len(kl)} etter at papirene finnes ({felles_start})")
    for k in kl:
        t0 = k[0]
        for h in (12, 24):
            t1 = t0 + h
            enk = [float(s.loc[t1] / s.loc[t0] - 1) * 100 for s in kurs.values()
                   if t0 in s.index and t1 in s.index]
            if len(enk) < 2 or t0 not in verden.index or t1 not in verden.index:
                print(f"   {t0} {h:2} mnd: ikke modnet")
                continue
            kv = float(np.mean(enk))
            w = float(verden.loc[t1] / verden.loc[t0] - 1) * 100
            print(f"   {t0} {h:2} mnd: kurv {kv:+7.1f} %   mot world {kv - w:+7.1f} pp")
    RES["K4"] = {"signalmaaneder": len(sig), "klynger": [str(k[0]) for k in kl]}

# ------------------------------------------------------------------- K5
print("\nK5. TILBUDSSIDEN B: ikke maalt her, se kriteriet i toppen.")

# ----------------------------------------------- tillegg, beskrivende
# LAGT TIL 30.11.2026 ETTER at hovedresultatet var lest, og merket som det.
# Kriteriene i toppen er ikke endret, og dette avgjoer ingenting.
# Frodes spoersmaal: PPI-en er kvalitetsjustert, altsaa pris per ytelse. Kan
# vi gange den med ytelsen per brikke og faa noe naermere pris per fysisk
# enhet, og dermed en brukbar A?
#
# Svaret er nei, og grunnen er aritmetisk foer den er empirisk:
#   d log(pris per ytelse * ytelse) = d log(PPI) + d log(ytelse)
# En glatt proxy legger en naer konstant til maanedsendringene, og
# korrelasjon er invariant under aa legge til en konstant. K3, som er det
# bindende kravet, kan derfor IKKE endres av en slik proxy. Detrendet A kan
# flytte seg litt hvis profilen har en knekk, siden en knekk ikke er en ren
# lineaer trend i logrommet, men en knekk er en engangsendring og ikke en
# syklus.
# To profiler proeves: konstant 30 % i aaret, og en knekt profil med 40 % til
# 2015 og 10 % etter, som speiler at nodeskaleringen bremset.
print("\n" + "=" * 78)
print("TILLEGG, beskrivende: kan en ytelsesproxy redde segmentet?")
print("Lagt til etter at hovedresultatet var lest. Avgjoer ingenting.")
print("=" * 78)
aar_fra_start = np.array([(x.year + (x.month - 1) / 12) - real.index[0].year for x in real.index])
knekk = 2015 - real.index[0].year
PROFIL = {
    "0 som den er": np.zeros(len(real)),
    "A 30 %/aar": np.log(1.30) * aar_fra_start,
    "B 40 % til 2015, 10 % etter": np.where(
        aar_fra_start <= knekk, np.log(1.40) * aar_fra_start,
        np.log(1.40) * knekk + np.log(1.10) * (aar_fra_start - knekk)),
}
print(f"   {'profil':30} {'treff':>6} {'over 80':>8} "
      + " ".join(f"{tk+' r':>8} {tk+' rm':>9}" for tk in ("MU", "WDC")))
for navn, just in PROFIL.items():
    ln2 = np.log(real.astype(float)) + just
    s2 = pd.Series(np.exp(ln2), index=real.index)
    tr2 = pd.Series(np.polyval(np.polyfit(np.arange(len(ln2)), ln2.values, 1), np.arange(len(ln2))),
                    index=ln2.index)
    Ad2 = pct_utvidende(pd.Series(np.exp(ln2 - tr2), index=ln2.index))
    treff2 = sum(1 for a, b in NEDTURER.values()
                 if (Ad2[(Ad2.index >= pd.Period(a, "M")) & (Ad2.index <= pd.Period(b, "M"))] >= A_GRENSE).any())
    over2 = 100.0 * float((Ad2 >= A_GRENSE).sum()) / len(Ad2)
    tall = []
    for tk in ("MU", "WDC"):
        try:
            s, _ = yahoo(tk)
        except Exception:
            tall += ["   -", "    -"]
            continue
        d2 = pd.concat({"p": np.log(s).diff(), "r": np.log(s2).diff(),
                        "w": np.log(verden).diff()}, axis=1).dropna()
        d2 = d2[d2.index >= pd.Period(VINDU_FRA, "M")]
        r2 = float(np.corrcoef(d2.p, d2.r)[0, 1])
        rp2 = d2.p - np.polyval(np.polyfit(d2.w, d2.p, 1), d2.w)
        rr2 = d2.r - np.polyval(np.polyfit(d2.w, d2.r, 1), d2.w)
        tall += [f"{r2:+.3f}", f"{float(np.corrcoef(rp2, rr2)[0, 1]):+.3f}"]
    print(f"   {navn:30} {str(treff2)+'/5':>6} {over2:7.0f} % "
          + " ".join(f"{x:>8}" if i % 2 == 0 else f"{x:>9}" for i, x in enumerate(tall)))
print("   Korrelasjonene staar stille i tredje desimal, som aritmetikken sier.")
print("   Den knekte profilen flytter detrendet A litt, men en knekk er en")
print("   engangsendring og ikke en syklus. Bare en ytelses- eller")
print("   mengdeserie med EGEN syklisk variasjon ville vaere ny informasjon,")
print("   og det er da ikke lenger en proxy, men data vi ikke har.")

print("\n" + "=" * 78)
print("SAMLET")
print("=" * 78)
print(f"   K1 prisserien {'bestaar' if k1 else 'faller'}")
print(f"   K2 skaarene   {'bestaar' if k2 else 'faller'}")
print(f"   K3 papirene   {'bestaar' if k3 else 'faller'}")
if k1 and k2 and k3:
    print("   ALLE TRE BESTAAR. Verdt aa foreslaa for Frode: neste steg er B fra")
    print("   SEC, og deretter en Challenger med egen startdato. Ikke et flagg.")
else:
    print("   MINST ETT FALLER. Forslaget legges bort, og tersklene flyttes ikke.")

with open(os.path.join(ROT, "sonder", "halvleder.json"), "w", encoding="utf-8") as f:
    json.dump(RES, f, ensure_ascii=False, indent=1)
print("\nLagret sonder/halvleder.json")
