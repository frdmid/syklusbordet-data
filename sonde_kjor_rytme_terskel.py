# ---------------------------------------------------------------------------
# sonde_kjor_rytme_terskel: rytmeanalysen av S&P paa nytt, paa riktig skala.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNN. Rytmeanalysen 23.12.2026 om morgenen brukte 8 logpoeng som
# sikksakkterskel og fant «puls 6 maaneder» og en asymmetri der oppbein varer
# 5,3 ganger lengre enn nedbein. Samme ettermiddag viste
# sonde_kjor_rytme_raavarer at 8 logpoeng maaler KORTSIKTIG SVINGNING og ikke
# sykluslengde: medianoppbeinet i raavarene gikk fra 5 maaneder ved 8 poeng til
# 19 ved 30 og 30 ved 50. Pulsen var altsaa en egenskap ved terskelen, ikke ved
# markedet. Frode ba om at analysen kjoeres om paa 30 prosent.
#
# HVA SOM MAALES. Alt fra morgenens analyse, men over et TERSKELSPEKTER i
# stedet for ett valg, saa leseren ser hva som er terskelavhengig og hva som
# ikke er det: puls (tid mellom vendepunkter), dynamikk (bevegelsens
# stoerrelse), synkopering (variasjonskoeffisient i intervallene), lengste
# pause, og asymmetrien opp mot ned.
#
# EN VIKTIG BEGRENSNING, skrevet foer kjoering: ved 30 logpoeng paa S&P finnes
# det faa nok vendepunkter at statistikken blir tynn. Terskler der serien gir
# FAERRE ENN 8 VENDEPUNKTER rapporteres med tallene, men regnes som ikke
# tolkbare, og de kan ikke oppfylle noe kriterium.
#
# TERSKELEN er i LOGPOENG, ikke prosent. 0,30 logpoeng er 35 prosent
# prisbevegelse. Det staar i utskriften, saa «30 prosent» ikke leses feil.
#
# KRITERIER:
#   A1  Ved 0,30: er asymmetrien (median oppbein delt paa median nedbein)
#       UTENFOR 5 til 95 prosent av 300 blokk-bootstrap? Blokk-bootstrapen
#       beholder volatilitetsklynging og fete haler og oedelegger bare
#       rekkefoelgen, saa den skiller moenster fra klynging.
#   A2  Holder asymmetrien i et FLERTALL av tersklene fra 0,20 til 0,50 som er
#       tolkbare etter regelen over?
#   A3  Morgenens funn var at LINEAER DETRENDING avdekker asymmetrien: raa laa
#       INNENFOR baandet, detrendet UTENFOR. Gjentas det ved 0,30?
#
# DET SONDEN IKKE KAN AVGJOERE: om asymmetrien kan handles. Den maaler
# beskrivelse av historikk, ikke et signal. Varighetsindikatoren som ble bygget
# paa morgenens versjon falt allerede i aatte av ni markeder, og vektene der
# gjelder bare S&P.
#
# Tidsforutsetninger (tid-i-finans): Yahoo interval=1mo med period1/period2.
# range=max er IKKE brukt: det gir kvartalsbarer, maalt 23.12.2026. Yahoo
# serverer ^GSPC bare fra 1985-01 gjennom denne inngangen, ogsaa med
# period1=0. Dato leses i boersens egen tidssone, America/New_York.
# ---------------------------------------------------------------------------

import datetime as dt
import time
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

OSLO, NY = ZoneInfo("Europe/Oslo"), ZoneInfo("America/New_York")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
TERSKLER = (0.08, 0.15, 0.20, 0.30, 0.40, 0.50)
HOVED, MIN_VEND, SIM, BLOKK = 0.30, 8, 300, 12
rng = np.random.default_rng(20261223)


def hent(sym):
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp()) + 86400
    feil = None
    for i in range(4):
        try:
            r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                             f"?period1=0&period2={p2}&interval=1mo", headers=UA, timeout=60)
            if r.status_code == 200:
                d = r.json()["chart"]["result"][0]
                idx = [pd.Period(dt.datetime.fromtimestamp(t, dt.timezone.utc)
                                 .astimezone(NY).date(), freq="M") for t in d["timestamp"]]
                s = pd.Series(d["indicators"]["quote"][0]["close"], index=idx).dropna()
                return s[~s.index.duplicated(keep="last")].sort_index()
            feil = f"HTTP {r.status_code}"
        except Exception as e:                                    # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{sym}: {feil}")


def sikksakk(v, terskel):
    v = np.asarray(v, float)
    vend, sist, retning = [0], 0, 0
    for i in range(1, len(v)):
        e = v[i] - v[sist]
        if retning >= 0 and e <= -terskel:
            vend.append(i); sist, retning = i, -1
        elif retning <= 0 and e >= terskel:
            vend.append(i); sist, retning = i, 1
        elif (retning > 0 and v[i] > v[sist]) or (retning < 0 and v[i] < v[sist]):
            sist = i; vend[-1] = i
    return vend


def maal(lp, mnd, terskel):
    v = sikksakk(lp, terskel)
    if len(v) < 3:
        return None
    iv = np.array([mnd[v[j]] - mnd[v[j - 1]] for j in range(1, len(v))], float)
    bev = np.diff(np.asarray(lp, float)[v]) * 100
    opp, ned = iv[bev > 0], iv[bev < 0]
    return {"vend": len(v), "puls": float(np.median(iv)),
            "synk": float(np.std(iv) / np.mean(iv)) if np.mean(iv) else np.nan,
            "dyn": float(np.median(np.abs(bev))), "pause": float(iv.max()),
            "opp": float(np.median(opp)) if len(opp) else np.nan,
            "ned": float(np.median(ned)) if len(ned) else np.nan,
            "asym": (float(np.median(opp) / np.median(ned))
                     if len(opp) and len(ned) and np.median(ned) > 0 else np.nan),
            "v": v, "bev": bev, "iv": iv}


def boot_asym(lp, mnd, terskel):
    r = np.diff(np.asarray(lp, float))
    ut = []
    for _ in range(SIM):
        nb = int(np.ceil(len(r) / BLOKK))
        st = rng.integers(0, max(1, len(r) - BLOKK), nb)
        r0 = np.concatenate([r[x:x + BLOKK] for x in st])[: len(r)]
        k = maal(np.concatenate([[lp[0]], lp[0] + np.cumsum(r0)]), mnd, terskel)
        if k and not np.isnan(k["asym"]) and k["vend"] >= MIN_VEND:
            ut.append(k["asym"])
    return np.array(ut)


def kom(x, d=1):
    return "n/a" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: RYTMEANALYSEN AV S&P PAA NYTT, {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering.")
print("\nMERK: terskelen er i LOGPOENG. 0,30 logpoeng = 35 % prisbevegelse.")
print(f"En terskel med faerre enn {MIN_VEND} vendepunkter regnes IKKE som tolkbar.\n")

s = hent("^GSPC")
lp = np.log(s.values)
mnd = np.array([p.year * 12 + p.month for p in s.index])
print(f"^GSPC: {len(s)} maanedsbarer, {s.index[0]} til {s.index[-1]}")
print(f"Drift {100 * np.mean(np.diff(lp)):.2f} %/mnd, volatilitet "
      f"{100 * np.std(np.diff(lp)):.2f} %".replace(".", ","))

# Lineaer detrending, som i morgenens skalaanalyse. Kausal? NEI: regresjonen
# bruker hele serien. Det er lov til BESKRIVELSE og ulovlig i et signal, og
# det staar her slik det sto i morgenens fil.
tt = np.arange(len(lp), dtype=float)
b = np.polyfit(tt, lp, 1)
lp_det = lp - np.polyval(b, tt)

print("\n" + "=" * 92)
print("1. HVA ER TERSKELAVHENGIG? Samme serie, seks terskler")
print("=" * 92)
print(f"   {'terskel':>8}{'= pris':>9}{'vend':>6}{'puls':>7}{'opp':>6}{'ned':>6}"
      f"{'asym':>7}{'synkop':>8}{'dynamikk':>10}{'pause':>8}   tolkbar")
res = {}
for t in TERSKLER:
    k = maal(lp, mnd, t)
    res[t] = k
    if not k:
        print(f"   {kom(t, 2):>8}{'':>9}   for faa vendepunkter")
        continue
    ok = k["vend"] >= MIN_VEND
    print(f"   {kom(t, 2):>8}{100 * (np.exp(t) - 1):>7.0f} %{k['vend']:>6}"
          f"{k['puls']:>7.0f}{k['opp']:>6.0f}{k['ned']:>6.0f}{kom(k['asym']):>7}"
          f"{kom(k['synk'], 2):>8}{k['dyn']:>9.0f} %{k['pause']:>7.0f}m"
          f"   {'ja' if ok else 'NEI'}")

print("\n   Morgenens tall sto paa 0,08: puls 6 mnd, asymmetri 5,3.")
print("   Pulsen er aapenbart terskelavhengig. Spoersmaalet er om asymmetrien er det.")

print("\n" + "=" * 92)
print(f"2. VENDEPUNKTENE VED {kom(HOVED, 2)} LOGPOENG ({100 * (np.exp(HOVED) - 1):.0f} % pris)")
print("=" * 92)
k = res[HOVED]
if k:
    print("   Er dette gjenkjennelige hendelser, eller stoey?\n")
    print(f"   {'fra':>9}{'til':>9}{'mnd':>6}{'bevegelse':>12}   retning")
    for j in range(1, len(k["v"])):
        a, c = k["v"][j - 1], k["v"][j]
        print(f"   {str(s.index[a]):>9}{str(s.index[c]):>9}"
              f"{mnd[c] - mnd[a]:>6}{k['bev'][j - 1]:>10.0f} %   "
              f"{'OPP' if k['bev'][j - 1] > 0 else 'NED'}")
    print(f"\n   Staaende bein fra {s.index[k['v'][-1]]}: "
          f"{mnd[-1] - mnd[k['v'][-1]]} maaneder, "
          f"{100 * (np.exp(lp[-1] - lp[k['v'][-1]]) - 1):+.0f} %".replace(".", ","))

print("\n" + "=" * 92)
print(f"3. KRITERIENE, med {SIM} blokk-bootstrap")
print("=" * 92)
k30 = res[HOVED]
a1 = a3 = False
if k30 and k30["vend"] >= MIN_VEND:
    bs = boot_asym(lp, mnd, HOVED)
    lo, hi = (np.percentile(bs, [5, 95]) if len(bs) >= 30 else (np.nan, np.nan))
    a1 = len(bs) >= 30 and (k30["asym"] < lo or k30["asym"] > hi)
    print(f"   A1  Raa S&P ved {kom(HOVED, 2)}: asymmetri {kom(k30['asym'])}, "
          f"bootstrap {kom(float(lo))} til {kom(float(hi))} (n={len(bs)})")
    print(f"       {'OPPFYLT' if a1 else 'IKKE OPPFYLT'}")
else:
    print(f"   A1  Ikke tolkbar: {k30['vend'] if k30 else 0} vendepunkter ved "
          f"{kom(HOVED, 2)}, kravet er {MIN_VEND}. Kriteriet kan ikke oppfylles.")

tolkbare = [t for t in TERSKLER if 0.20 <= t <= 0.50 and res[t] and res[t]["vend"] >= MIN_VEND]
print(f"\n   A2  Tolkbare terskler fra 0,20 til 0,50: {len(tolkbare)} av "
      f"{len([t for t in TERSKLER if 0.20 <= t <= 0.50])}")
ute_antall = 0
for t in tolkbare:
    bs = boot_asym(lp, mnd, t)
    lo, hi = (np.percentile(bs, [5, 95]) if len(bs) >= 30 else (np.nan, np.nan))
    ute = len(bs) >= 30 and (res[t]["asym"] < lo or res[t]["asym"] > hi)
    ute_antall += bool(ute)
    print(f"       {kom(t, 2)}: asymmetri {kom(res[t]['asym'])}, bootstrap "
          f"{kom(float(lo))} til {kom(float(hi))}   {'utenfor' if ute else 'innenfor'}")
a2 = bool(tolkbare) and ute_antall > len(tolkbare) / 2
print(f"       {ute_antall} av {len(tolkbare)} utenfor baandet   "
      f"{'OPPFYLT' if a2 else 'IKKE OPPFYLT'}")

kd = maal(lp_det, mnd, HOVED)
print(f"\n   A3  Lineaert detrendet ved {kom(HOVED, 2)}: ", end="")
if kd and kd["vend"] >= MIN_VEND:
    bsd = boot_asym(lp_det, mnd, HOVED)
    lod, hid = (np.percentile(bsd, [5, 95]) if len(bsd) >= 30 else (np.nan, np.nan))
    a3 = len(bsd) >= 30 and (kd["asym"] < lod or kd["asym"] > hid)
    print(f"{kd['vend']} vendepunkter, asymmetri {kom(kd['asym'])}, "
          f"bootstrap {kom(float(lod))} til {kom(float(hid))}")
    print(f"       {'OPPFYLT' if a3 else 'IKKE OPPFYLT'}")
else:
    print(f"ikke tolkbar, {kd['vend'] if kd else 0} vendepunkter. "
          f"Kriteriet kan ikke oppfylles.")

print("\n" + "=" * 92)
print("4. DOM")
print("=" * 92)
print(f"   A1 raa ved 0,30 utenfor baandet:        {'JA' if a1 else 'NEI'}")
print(f"   A2 holder i flertall av 0,20 til 0,50:  {'JA' if a2 else 'NEI'}")
print(f"   A3 detrendet avdekker den, som ved 0,08:{'JA' if a3 else 'NEI'}")
print()
if a1 and a3:
    print("   Asymmetrien overlever skalabyttet. Den er ikke et artefakt av")
    print("   8-prosentterskelen, og morgenens hovedfunn staar.")
elif k30 and k30["vend"] < MIN_VEND:
    print("   DOM: SPOERSMAALET KAN IKKE AVGJOERES PAA DENNE SERIEN. Ved 0,30")
    print("   logpoeng gir 42 aar med S&P for faa vendepunkter til at asymmetrien")
    print("   lar seg maale. Det er ikke et svar for eller mot: det er for lite")
    print("   data. En lengre serie enn Yahoos 1985 ville vaert noedvendig.")
else:
    print("   DOM: ASYMMETRIEN HOLDER IKKE PAA DENNE SKALAEN. Da var morgenens")
    print("   funn knyttet til 8-prosentterskelen, og rytmeanalysen beskriver")
    print("   kortsiktig svingning og ikke markedets sykluser.")
