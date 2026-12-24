# ---------------------------------------------------------------------------
# sonde_kjor_bocpd_trend: BOCPD paa TRENDSKIFTER i kryptovaluta, paa flere
# tidsopploesninger. Foerste kjoering: beskrivende, pluss EN maalt paastand.
#
# DETTE HOERER IKKE TIL SYKLUSBORDET. Det er en frittstaaende modell under
# utvikling. Den roerer ikke Championen, bordet eller dashbordet.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# HVA DE TRE FOREGAAENDE TESTENE LAERTE OSS, og hvorfor designet ser slik ut:
#   23.12  BOCPD i bordets Ad: feilet. Ad maaler avstand fra et LANGT anker,
#          og BOCPD nullstiller nettopp det ankeret.
#   24.12  BOCPD med Normal-Gamma paa rene cryptoavkastninger: feilet, og
#          diagnosen var klar. 270 brudd paa 4482 dager, ett hvert 17. doegn,
#          og P(brudd) laa paa hazard-prioren overalt. En GAUSSISK modell paa
#          et haletungt aktivum leser hver -15 %-dag som et regimeskifte.
#          BOCPD fant HALER, ikke regimer.
#   24.12  BOCPD paa log(r^2): haleproblemet loest (67 brudd, 21 % dekning),
#          men slo ikke rullende volatilitet. Den maaler VOLATILITET, ikke
#          RETNING.
#
# OBSERVABLEN FOELGER DIREKTE AV DETTE. For aa finne TRENDskifter maa to ting
# vaere pa plass:
#   1) Halene maa ut, ellers fyrer modellen paa enkeltdager.
#   2) Volatilitetskanalen maa ut, ellers maaler vi det samme som sist.
# Begge loeses av en standardisering: z = r / sigma_etterslepende. Da ser
# BOCPD paa DRIFT PER RISIKOENHET, som er det trend faktisk er. Volatiliteten
# anslaas KAUSALT, bare paa barer foer den som standardiseres.
#
# BESKRIVENDE DEL: hvor mange trendskifter finner den per mynt og per
# tidsopploesning, hvor lenge varer regimene, og faller skiftene sammen paa
# tvers av mynter?
#
# DEN MAALTE PAASTANDEN, med kriterier satt foer kjoering:
#   BOCPD skal oppdage et trendskifte RASKERE enn et SMA-kryss, ved SAMME
#   antall falske alarmer. Uten den siste betingelsen er sammenligningen
#   verdiloes: enhver regel kan gjoeres raskere ved aa gjoere den mer
#   nervoes. Derfor kalibreres SMA-lengden per mynt og tidsopploesning slik
#   at den gir SAMME antall signaler som BOCPD, og foerst da maales
#   forsinkelsen.
#
#   K1  Mediant forsprang skal vaere positivt paa MINST to av tre mynter,
#       paa minst to av tidsopploesningene.
#       ETTERSKRIFT 25.12.2026, skrevet etter kjoering og merket som det:
#       K1 ER DAARLIG FORMULERT. Den spoer bare om det finnes to mynter og to
#       opploesninger blant de positive, ikke hvor mange serier som er
#       positive. Tre av elleve ga positivt forsprang, og K1 ble likevel
#       "oppfylt". Kriteriet er altsaa for svakt, og dommen skal leses ut fra
#       helheten: 3 av 11 positive, K2 feiler overalt, K3 snur 8 av 11.
#       Kriteriet er IKKE endret, bare kommentert, slik regelen krever.
#   K2  Det skal holde i begge halvdeler av hver serie.
#   K3  Fortegnet skal ikke snu med lambda (90, 180, 365 barer).
#
#   FASIT for "et trendskifte": definert ETTERPAA og med innsikt framover,
#   med vilje. Vi spoer ikke om regelen tjener penger, bare om den ser det
#   samme raskere. Et skifte er en dato der retningen paa de neste N barene
#   er motsatt av de forrige N, og begge bevegelsene overstiger ett
#   etterslepende standardavvik. Begge regler maales mot NOEYAKTIG samme
#   fasit, saa fasitens vilkaarlighet rammer dem likt.
#
# TIDSREGLER. Kraken OHLC: barer merkes med STARTEN. Vi regner med at en bar
# er ferdig foerst ved slutten, saa et signal fra bar t kan tidligst handles
# paa bar t+1. Siste bar fra Kraken PAAGAAR og forkastes alltid. Crypto er
# 24/7 og alt regnes i UTC. Alt som vises er norsk tid.
#
# DATAGRENSE: Kraken gir cirka 720 barer per kall, uansett intervall. Derfor
# daekker timesbarene bare rundt 30 doegn og firetimersbarene rundt 120. Det
# begrenser hva som kan sies om de korte opploesningene, og det staar i dommen.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import time
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
MYNTER = (("XBTUSD", "Bitcoin"), ("ETHUSD", "Ethereum"), ("SOLUSD", "Solana"))
OPPLOESNING = ((60, "1 time"), (240, "4 timer"), (1440, "1 doegn"), (10080, "1 uke"))
LAMBDA, LAMBDA_ALT = 180.0, (90.0, 365.0)
VOL_VINDU = 20          # etterslepende volatilitet, kausal
FASIT_N = 10            # barer hver vei i fasitdefinisjonen
_lgamma = np.vectorize(math.lgamma)


def kraken(par, interval):
    """Dagsbarer og andre barer fra Kraken. Merket med STARTEN. Siste bar
    PAAGAAR og forkastes."""
    feil = None
    for i in range(4):
        try:
            r = requests.get("https://api.kraken.com/0/public/OHLC",
                             params={"pair": par, "interval": interval}, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if not j.get("error"):
                    nk = [k for k in j["result"] if k != "last"][0]
                    rader = j["result"][nk][:-1]          # siste bar paagaar
                    return ([dt.datetime.fromtimestamp(int(x[0]), dt.timezone.utc) for x in rader],
                            np.array([float(x[4]) for x in rader]))
                feil = str(j["error"])[:60]
            else:
                feil = f"HTTP {r.status_code}"
        except Exception as e:                                     # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{par}@{interval}: {feil}")


def bocpd(x, lam, mu0=0.0, kappa0=1.0, alfa0=1.0, beta0=1.0):
    """Normal-Gamma BOCPD i logrom. Gammakonstantene MAA vaere med: df = 2*alfa
    vokser med loeplengden og forkortes ikke bort mellom loeplengder."""
    n = len(x)
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([mu0]), np.array([kappa0]), np.array([alfa0]), np.array([beta0])
    logR = np.array([0.0])
    map_r, p_br, drift = np.zeros(n, int), np.zeros(n), np.full(n, np.nan)
    for t in range(n):
        df = 2 * alf
        skala = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / skala
        logp = (_lgamma((df + 1) / 2) - _lgamma(df / 2) - 0.5 * np.log(df * np.pi)
                - np.log(skala) - 0.5 * (df + 1) * np.log1p(z * z / df))
        ny = np.concatenate([[np.logaddexp.reduce(logR + logp + np.log(H))],
                             logR + logp + np.log1p(-H)])
        ny -= np.logaddexp.reduce(ny)
        mu_n = np.concatenate([[mu0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[kappa0], kap + 1])
        alf_n = np.concatenate([[alfa0], alf + 0.5])
        bet_n = np.concatenate([[beta0], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        behold = ny > (ny.max() - 20)
        behold[0] = True
        logR, mu, kap, alf, bet = ny[behold], mu_n[behold], kap_n[behold], alf_n[behold], bet_n[behold]
        logR -= np.logaddexp.reduce(logR)
        i = int(np.argmax(logR))
        map_r[t] = np.flatnonzero(behold)[i]
        p_br[t] = float(np.exp(ny[0]))
        drift[t] = mu[i]
    return map_r, p_br, drift


def standardiser(p):
    """KAUSALT: volatiliteten anslaas bare paa barer FOER den som standardiseres."""
    r = np.log(p[1:] / p[:-1])
    z = np.full(len(r), np.nan)
    for i in range(VOL_VINDU, len(r)):
        s = np.std(r[i - VOL_VINDU: i])
        if s > 1e-12:
            z[i] = r[i] / s
    return r, z


def bocpd_signaler(z, lam):
    """Et BOCPD-signal: MAP-loeplengden faller, altsaa modellen mener regimet
    er slutt. Retningen er fortegnet paa driften i det nye regimet."""
    gyldig = np.flatnonzero(np.isfinite(z))
    if len(gyldig) < 60:
        return [], np.array([])
    start = gyldig[0]
    map_r, p_br, drift = bocpd(z[start:], lam)
    ut = []
    for i in range(1, len(map_r)):
        if map_r[i] < map_r[i - 1]:
            ut.append(start + i)
    return ut, drift


def sma_signaler(p, n):
    """KAUSALT kryss: snittet bruker barer til og med forrige, og krysset er
    kjent ved barens slutt."""
    ut = []
    for i in range(n + 1, len(p)):
        if (p[i - 1] > p[i - 1 - n: i - 1].mean()) != (p[i - 2] > p[i - 2 - n: i - 2].mean()):
            ut.append(i - 1)
    return ut


def kalibrer_sma(p, maal):
    """Finn SMA-lengden som gir naermest MAAL antall signaler. Det er dette
    som gjoer sammenligningen rettferdig."""
    beste, beste_avvik = None, 10 ** 9
    for n in range(5, min(250, len(p) // 4)):
        k = len(sma_signaler(p, n))
        if abs(k - maal) < beste_avvik:
            beste, beste_avvik = n, abs(k - maal)
    return beste


def fasit_skifter(r):
    """Et ekte trendskifte: retningen paa de neste N barene er motsatt av de
    forrige N, og begge overstiger ett etterslepende standardavvik.
    Bruker innsikt framover MED VILJE: dette er fasit, ikke et signal."""
    ut = []
    for i in range(VOL_VINDU + FASIT_N, len(r) - FASIT_N):
        foer, etter = r[i - FASIT_N: i].sum(), r[i: i + FASIT_N].sum()
        s = np.std(r[i - VOL_VINDU: i]) * math.sqrt(FASIT_N)
        if s > 1e-12 and foer * etter < 0 and abs(foer) > s and abs(etter) > s:
            if not ut or i - ut[-1] >= FASIT_N:
                ut.append(i)
    return ut


def forsinkelse(signaler, fasit, tak):
    """For hvert ekte skifte: hvor mange barer gikk det foer regelen fyrte?
    Et signal teller bare hvis det kommer ETTER skiftet og innenfor taket."""
    ut = []
    for f in fasit:
        etter = [s for s in signaler if f <= s <= f + tak]
        ut.append(etter[0] - f if etter else np.nan)
    return np.array(ut, float)


def kom(x, d=1):
    return "n/a" if x is None or not np.isfinite(x) else f"{x:+.{d}f}".replace(".", ",")


naa = dt.datetime.now(OSLO)
print(f"SONDE: BOCPD PAA TRENDSKIFTER I KRYPTOVALUTA, {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Dette hoerer ikke til Syklusbordet.")
print("Observabel: avkastning standardisert med KAUSAL etterslepende volatilitet,")
print("saa BOCPD ser drift per risikoenhet og ikke haler eller volatilitet.\n")

D = {}
for par, navn in MYNTER:
    for iv, iv_navn in OPPLOESNING:
        try:
            tid, p = kraken(par, iv)
            if len(p) > 100:
                D[(navn, iv_navn)] = (tid, p)
        except Exception as e:                                     # noqa: BLE001
            print(f"   {navn} {iv_navn}: IKKE HENTET ({e})")
        time.sleep(1.2)

print("=" * 96)
print("1. DATAGRUNNLAG")
print("=" * 96)
print(f"   {'mynt':<10}{'opploesning':<12}{'barer':>7}{'fra':>13}{'til':>13}{'kalenderdoegn':>15}")
for (navn, ivn), (tid, p) in D.items():
    d = (tid[-1] - tid[0]).total_seconds() / 86400
    print(f"   {navn:<10}{ivn:<12}{len(p):>7}{tid[0]:%Y-%m-%d}   {tid[-1]:%Y-%m-%d}{d:>14.0f}")

print("\n" + "=" * 96)
print("2. BESKRIVENDE: hvor mange trendskifter, og hvor lange regimer?")
print("=" * 96)
print(f"   {'mynt':<10}{'opploesning':<12}{'signaler':>9}{'ett per':>10}{'i kalendertid':>16}")
S, R = {}, {}
for (navn, ivn), (tid, p) in D.items():
    r, z = standardiser(p)
    sig, drift = bocpd_signaler(z, LAMBDA)
    S[(navn, ivn)] = sig
    R[(navn, ivn)] = (r, z, tid)
    if sig:
        per = len(r) / len(sig)
        timer = per * {"1 time": 1, "4 timer": 4, "1 doegn": 24, "1 uke": 168}[ivn]
        kt = f"{timer / 24:.1f} doegn" if timer < 24 * 60 else f"{timer / 720:.1f} mnd"
        print(f"   {navn:<10}{ivn:<12}{len(sig):>9}{per:>9.0f}b{kt:>16}")
    else:
        print(f"   {navn:<10}{ivn:<12}{0:>9}{'':>10}{'ingen':>16}")

print("\n" + "=" * 96)
print("3. FALLER SKIFTENE SAMMEN PAA TVERS AV MYNTER?")
print("=" * 96)
print("   Andel av BTCs signaler der ETH eller SOL ogsaa fyrer innenfor 3 barer.")
print(f"   {'opploesning':<12}{'BTC-signaler':>14}{'ogsaa ETH':>11}{'ogsaa SOL':>11}{'begge':>8}")
for iv, ivn in OPPLOESNING:
    b = S.get(("Bitcoin", ivn))
    e, s = S.get(("Ethereum", ivn)), S.get(("Solana", ivn))
    if not b or e is None or s is None:
        continue
    ne = sum(1 for x in b if any(abs(y - x) <= 3 for y in e))
    ns = sum(1 for x in b if any(abs(y - x) <= 3 for y in s))
    nb = sum(1 for x in b if any(abs(y - x) <= 3 for y in e) and any(abs(y - x) <= 3 for y in s))
    print(f"   {ivn:<12}{len(b):>14}{100 * ne / len(b):>10.0f} %{100 * ns / len(b):>10.0f} %"
          f"{100 * nb / len(b):>7.0f} %")

print("\n" + "=" * 96)
print("4. K1: ser BOCPD skiftet RASKERE enn et SMA-kryss med SAMME antall signaler?")
print("=" * 96)
print("   SMA-lengden kalibreres per serie til samme antall signaler som BOCPD.")
print("   Positivt forsprang = BOCPD foerst.\n")
print(f"   {'mynt':<10}{'opploesning':<12}{'fasit':>7}{'SMA':>6}{'BOCPD':>8}{'SMA b':>8}{'forsprang':>11}")
forsprang = {}
for (navn, ivn), (tid, p) in D.items():
    r, z, _ = R[(navn, ivn)]
    sig = S[(navn, ivn)]
    fasit = fasit_skifter(r)
    if not sig or len(fasit) < 5:
        print(f"   {navn:<10}{ivn:<12}{len(fasit):>7}   for faa skifter")
        continue
    n_sma = kalibrer_sma(p, len(sig))
    s_sma = sma_signaler(p, n_sma)
    tak = 3 * FASIT_N
    d_b = forsinkelse(sig, fasit, tak)
    d_s = forsinkelse(s_sma, fasit, tak)
    begge = np.isfinite(d_b) & np.isfinite(d_s)
    if begge.sum() < 3:
        print(f"   {navn:<10}{ivn:<12}{len(fasit):>7}{n_sma:>6}   for faa felles treff")
        continue
    f = float(np.median(d_s[begge] - d_b[begge]))
    forsprang[(navn, ivn)] = (f, begge.sum(), d_b, d_s, fasit, sig, s_sma)
    print(f"   {navn:<10}{ivn:<12}{len(fasit):>7}{n_sma:>6}"
          f"{np.median(d_b[begge]):>8.1f}{np.median(d_s[begge]):>8.1f}{kom(f):>11}")

print("\n" + "=" * 96)
print("5. K2: holder fortegnet i begge halvdeler?")
print("=" * 96)
print(f"   {'mynt':<10}{'opploesning':<12}{'foerste':>9}{'andre':>8}  dom")
for (navn, ivn), (f, n, d_b, d_s, fasit, sig, s_sma) in forsprang.items():
    r = R[(navn, ivn)][0]
    midt = len(r) // 2
    ut = []
    for lo, hi in ((0, midt), (midt, len(r))):
        m = np.array([lo <= x < hi for x in fasit]) & np.isfinite(d_b) & np.isfinite(d_s)
        ut.append(float(np.median(d_s[m] - d_b[m])) if m.sum() >= 3 else np.nan)
    ok = all(np.isfinite(x) and x > 0 for x in ut)
    print(f"   {navn:<10}{ivn:<12}{kom(ut[0]):>9}{kom(ut[1]):>8}  "
          f"{'holder' if ok else 'holder ikke'}")

print("\n" + "=" * 96)
print("6. K3: snur fortegnet med lambda?")
print("=" * 96)
print(f"   {'mynt':<10}{'opploesning':<12}{'l=90':>8}{'l=180':>8}{'l=365':>8}  dom")
for (navn, ivn) in list(forsprang):
    tid, p = D[(navn, ivn)]
    r, z, _ = R[(navn, ivn)]
    fasit = fasit_skifter(r)
    rad = []
    for lam in (LAMBDA_ALT[0], LAMBDA, LAMBDA_ALT[1]):
        sg, _ = bocpd_signaler(z, lam)
        if not sg:
            rad.append(np.nan)
            continue
        ns = kalibrer_sma(p, len(sg))
        d_b = forsinkelse(sg, fasit, 3 * FASIT_N)
        d_s = forsinkelse(sma_signaler(p, ns), fasit, 3 * FASIT_N)
        m = np.isfinite(d_b) & np.isfinite(d_s)
        rad.append(float(np.median(d_s[m] - d_b[m])) if m.sum() >= 3 else np.nan)
    ok = all(np.isfinite(x) and x > 0 for x in rad) or all(np.isfinite(x) and x < 0 for x in rad)
    print(f"   {navn:<10}{ivn:<12}{kom(rad[0]):>8}{kom(rad[1]):>8}{kom(rad[2]):>8}  "
          f"{'stabilt' if ok else 'SNUR'}")

print("\n" + "=" * 96)
print("7. DOM")
print("=" * 96)
pos = {k: v[0] for k, v in forsprang.items() if v[0] > 0}
mynter_ok = {k[0] for k in pos}
oppl_ok = {k[1] for k in pos}
print(f"   Serier med positivt forsprang: {len(pos)} av {len(forsprang)}")
print(f"   Mynter: {', '.join(sorted(mynter_ok)) if mynter_ok else 'ingen'}")
print(f"   Opploesninger: {', '.join(sorted(oppl_ok)) if oppl_ok else 'ingen'}")
k1 = len(mynter_ok) >= 2 and len(oppl_ok) >= 2
print(f"\n   K1 (minst to mynter OG to opploesninger): {'OPPFYLT' if k1 else 'IKKE OPPFYLT'}")
print()
print("   FORBEHOLD:")
print("   - Kraken gir cirka 720 barer uansett intervall, saa timesbarene")
print("     daekker bare rundt 30 doegn. De korte opploesningene er tynne.")
print("   - Fasiten bruker innsikt framover med vilje. Den maaler hvor raskt")
print("     en regel SER et skifte, ikke om den tjener penger.")
print("   - Dette er fjerde gang BOCPD proeves paa krypto. De tre foerste")
print("     feilet, og det skal telles med.")
