# ---------------------------------------------------------------------------
# sonde_kjor_bocpd_posterior: KAN posterioren i det hele tatt samle seg paa
# kryptodata? Den billige testen som skal avgjoere om BOCPD-sporet legges ned.
#
# DETTE HOERER IKKE TIL SYKLUSBORDET.
#
# ALT UNDER ER SKREVET NED FOER KJOERING OG FLYTTES ALDRI ETTERPAA
#
# BAKGRUNNEN. Markedsaggregatet 25.12.2026 ga P(brudd) = 0,0056 ved bruddene,
# altsaa NOEYAKTIG hazard-prioren 1/180, paa alle tre opploesninger.
#
# HVA DET BETYR MATEMATISK, og det maa staa her fordi det styrer designet:
# hvis prediktivfordelingen er LIK for alle loeplengder, blir
#   P(r=0) = H / (H + (1-H)) = H
# noeyaktig. P(brudd) = prioren betyr altsaa at ingen loeplengde forklarer
# observasjonen bedre enn noen annen. Avlesningen er dermed meningsfull, MEN
# den maa kontrolleres mot et kjent brudd foer den kan brukes som bevis.
#
# TRE NIVAAER, og rekkefoelgen er hele poenget:
#   NIVAA 1  SYNTETISK med et aapenbart brudd. Virker ikke dette, er det
#            implementasjonen eller avlesningen min som er feil, og INGEN
#            konklusjon om krypto kan trekkes.
#   NIVAA 2  EKTE kryptodata SPLEISET: en sterk oppgangsperiode etterfulgt av
#            en sterk nedgangsperiode, hver standardisert med sin egen
#            volatilitet saa bare driften skiller dem. Bruddet finnes da ved
#            KONSTRUKSJON. Klarer BOCPD ikke dette, klarer den ingenting paa
#            krypto.
#   NIVAA 3  EKTE kryptodata som den er.
#
# KRITERIENE:
#   C1  Syntetisk, 3 standardavviks nivaaskifte: P(brudd) skal overstige
#       10x prioren innen 5 barer etter det ekte bruddet.
#   C2  Spleiset ekte krypto: P(brudd) skal overstige 3x prioren innen
#       10 barer etter spleisen.
#   C3  Ekte krypto: rapporter hoeyeste P(brudd) og andelen barer over 2x.
#
#   RETTET 25.12.2026 ETTER FOERSTE KJOERING, og aarsaken staar i docstringen
#   til bocpd_pb: P(r=0) er ALLTID noeyaktig lik hazard-prioren, uansett
#   data. Det er en algebraisk identitet, ikke et funn. C1 feilet derfor paa
#   et syntetisk 3 sd-skifte, altsaa paa noe som umulig kan vaere
#   uoppdagbart. Stoerrelsen er byttet til P(r <= 5), massen paa «tidlig i et
#   nytt regime», og terskelene er satt om til 50 % for C1 og 30 % for C2.
#   Kriterienes INNHOLD er det samme: skal en positiv kontroll med et
#   aapenbart brudd gi utslag, og gir et konstruert brudd i ekte krypto
#   utslag? Bare maaleenheten er rettet, og rettelsen staar her.
#
#   TOLKNING, bestemt paa forhaand:
#     C1 feiler            -> min feil, ingen konklusjon om krypto
#     C1 ok, C2 feiler     -> BOCPD finner ikke engang et konstruert
#                             regimeskifte i krypto. Sporet legges ned.
#     C1 og C2 ok, C3 tom  -> metoden virker, men krypto har ikke slike
#                             regimer paa denne tidsskalaen. Annen konklusjon.
#
# DEN VIKTIGSTE MAALINGEN er likevel ikke et kriterium, men et TALL:
# hvor stort er driftskiftet i krypto, maalt i standardavvik per bar? Et
# nivaaskifte paa d standardavvik krever i stoerrelsesorden 1/d^2
# observasjoner foer det kan skilles fra stoey. Er d rundt 0,05, trengs
# rundt 400 barer, og da er problemet en grense i signal mot stoey og ikke
# en svakhet ved BOCPD. Det tallet avgjoer om noen online-detektor i det hele
# tatt kan loese oppgaven.
#
# ROBUST VARIANT: standardiserte avkastninger vinsorisert paa +/- 2,5. Det er
# en ERLIG forenkling og ikke en ekte Student-t-modell: den beholder
# Normal-Gamma-konjugasjonen og demper halene. Det staar slik i dommen.
#
# TIDSREGLER. Kraken-barer merkes med STARTEN, siste bar paagaar og forkastes.
# Alt regnes i UTC, alt som vises er norsk tid.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import time
from zoneinfo import ZoneInfo

import numpy as np
import requests

OSLO = ZoneInfo("Europe/Oslo")
LAMBDA = 180.0
VOL_VINDU = 20
VINSOR = 2.5
rng = np.random.default_rng(20261225)
_lg = np.vectorize(math.lgamma)


def kraken(par, iv=1440):
    feil = None
    for i in range(4):
        try:
            r = requests.get("https://api.kraken.com/0/public/OHLC",
                             params={"pair": par, "interval": iv}, timeout=60)
            if r.status_code == 200:
                j = r.json()
                if not j.get("error"):
                    nk = [k for k in j["result"] if k != "last"][0]
                    rader = j["result"][nk][:-1]
                    return ([dt.datetime.fromtimestamp(int(x[0]), dt.timezone.utc).date()
                             for x in rader],
                            np.array([float(x[4]) for x in rader]))
                feil = str(j["error"])[:50]
            else:
                feil = f"HTTP {r.status_code}"
        except Exception as e:                                     # noqa: BLE001
            feil = type(e).__name__
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{par}: {feil}")


def bocpd_pb(x, lam, mu0=0.0, kappa0=1.0, alfa0=1.0, beta0=1.0, kort=5):
    """RETTET 25.12.2026 etter at den positive kontrollen feilet.

    FEILEN: foerste versjon leste av P(r=0). Den er ALLTID noeyaktig lik
    hazard-prioren, uansett data, og det er en algebraisk identitet:
        log_brudd = S + log H,  sum_vekst = S + log(1-H),  S = logsumexp(logR+logp)
        normalisert: P(r=0) = H / (H + (1-H)) = H
    Begge grenene vekter med SAMME prediktiv, saa massen paa r=0 forkortes
    til prioren. Avlesningen maalte altsaa ingenting. Det felte baade C1 her
    og K2 i markedsaggregatet 25.12.

    RETTELSEN: les av P(r <= kort), altsaa massen paa «vi er tidlig i et nytt
    regime». I stasjonaere data skal den ligge lavt. Etter et ekte brudd skal
    den stige mot 1 i lopet av faa barer. Det er den stoerrelsen som faktisk
    baerer bevis."""
    H = 1.0 / lam
    mu, kap, alf, bet = np.array([mu0]), np.array([kappa0]), np.array([alfa0]), np.array([beta0])
    logR = np.array([0.0])
    lengder = np.array([0])
    pb = np.zeros(len(x))
    for t in range(len(x)):
        df = 2 * alf
        sk = np.sqrt(bet * (kap + 1) / (alf * kap))
        z = (x[t] - mu) / sk
        lp = (_lg((df + 1) / 2) - _lg(df / 2) - .5 * np.log(df * np.pi) - np.log(sk)
              - .5 * (df + 1) * np.log1p(z * z / df))
        ny = np.concatenate([[np.logaddexp.reduce(logR + lp + np.log(H))], logR + lp + np.log1p(-H)])
        ny -= np.logaddexp.reduce(ny)
        mu_n = np.concatenate([[mu0], (kap * mu + x[t]) / (kap + 1)])
        kap_n = np.concatenate([[kappa0], kap + 1])
        alf_n = np.concatenate([[alfa0], alf + .5])
        bet_n = np.concatenate([[beta0], bet + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))])
        l_n = np.concatenate([[0], lengder + 1])
        k = ny > (ny.max() - 20)
        k[0] = True
        logR, mu, kap, alf, bet = ny[k], mu_n[k], kap_n[k], alf_n[k], bet_n[k]
        lengder = l_n[k]
        logR -= np.logaddexp.reduce(logR)
        m = lengder <= kort
        pb[t] = float(np.exp(np.logaddexp.reduce(logR[m]))) if m.any() else 0.0
    return pb


def standardiser(r):
    z = np.full(len(r), np.nan)
    for i in range(VOL_VINDU, len(r)):
        s = np.std(r[i - VOL_VINDU: i])
        if s > 1e-12:
            z[i] = r[i] / s
    return z


def rapport(navn, x, lam=LAMBDA, brudd=None, vindu=10):
    """Avlesning av P(r <= 5), altsaa massen paa «tidlig i et nytt regime».
    Grunnlinjen i stasjonaere data er omtrent 6/lam = 3 %."""
    pb = bocpd_pb(x, lam)
    ut = {
        "maks": float(np.max(pb)),
        "median": float(np.median(pb)),
        "andel_over_30": float(np.mean(pb > 0.30)),
        "andel_over_50": float(np.mean(pb > 0.50)),
    }
    if brudd is not None:
        vind = pb[brudd: brudd + vindu]
        ut["ved_brudd"] = float(np.max(vind)) if len(vind) else np.nan
    return ut, pb


def linje(navn, d, ekstra=""):
    v = d.get("ved_brudd")
    s = f"{100 * v:>11.0f} %" if v is not None and np.isfinite(v) else f"{'':>13}"
    print(f"   {navn:<30}{100 * d['maks']:>8.0f} %{s}{100 * d['median']:>9.1f} %"
          f"{100 * d['andel_over_50']:>9.1f} %  {ekstra}")


naa = dt.datetime.now(OSLO)
print(f"SONDE: KAN POSTERIOREN SAMLE SEG? {naa:%d.%m.%Y %H:%M} norsk tid")
print("Kriteriene sto i filen foer kjoering. Hoerer ikke til Syklusbordet.")
print(f"Prioren er 1/{LAMBDA:.0f} = {1 / LAMBDA:.4f}. Alt maales som multiplum av den.\n".replace(".", ","))

HODE = (f"   {'serie':<30}{'maks':>10}{'ved brudd':>13}{'median':>11}{'over 50 %':>11}"
        f"\n   {'':<30}{'P(r<=5)':>10}{'P(r<=5)':>13}")

print("=" * 96)
print("1. NIVAA 1: SYNTETISK MED KJENT BRUDD. Virker avlesningen i det hele tatt?")
print("=" * 96)
print(HODE)
n, br = 600, 300
for navn, (d_skift, v_skift) in (("nivaaskifte 3 sd", (3.0, 1.0)),
                                 ("nivaaskifte 1 sd", (1.0, 1.0)),
                                 ("nivaaskifte 0,25 sd", (0.25, 1.0)),
                                 ("nivaaskifte 0,05 sd", (0.05, 1.0)),
                                 ("volatilitet 1 til 4", (0.0, 4.0))):
    x = rng.standard_normal(n)
    x[br:] = x[br:] * v_skift + d_skift
    d, _ = rapport(navn, x, brudd=br, vindu=5)
    linje(navn, d)
c1 = None
x = rng.standard_normal(n)
x[br:] += 3.0
d3, _ = rapport("c1", x, brudd=br, vindu=5)
c1 = d3["ved_brudd"] > 0.50
print(f"\n   C1 (3 sd gir over 10x prioren innen 5 barer): "
      f"{'OPPFYLT' if c1 else 'IKKE OPPFYLT'}")
if not c1:
    print("   Da er det min implementasjon eller avlesning som svikter, og")
    print("   INGEN konklusjon om krypto kan trekkes av denne sonden.")

print("\n" + "=" * 96)
print("2. HVOR STORT ER DRIFTSKIFTET I KRYPTO, MAALT I STANDARDAVVIK PER BAR?")
print("=" * 96)
print("   Dette er sondens viktigste tall. Et skifte paa d sd krever rundt")
print("   1/d^2 barer foer det kan skilles fra stoey.\n")
SER = {}
for par, navn in (("XBTUSD", "Bitcoin"), ("ETHUSD", "Ethereum"), ("SOLUSD", "Solana")):
    try:
        tid, p = kraken(par)
        r = np.log(p[1:] / p[:-1])
        SER[navn] = (tid[1:], r, standardiser(r))
    except Exception as e:                                         # noqa: BLE001
        print(f"   {navn}: IKKE HENTET ({e})")
    time.sleep(1.2)

print(f"   {'mynt':<12}{'barer':>7}{'beste opp':>12}{'beste ned':>12}"
      f"{'driftskifte d':>16}{'barer, 3 sigma':>17}")
SPLEIS = {}
for navn, (tid, r, z) in SER.items():
    L = 60
    best_opp = max(range(len(r) - L), key=lambda i: r[i:i + L].sum())
    best_ned = min(range(len(r) - L), key=lambda i: r[i:i + L].sum())
    z_opp = z[best_opp: best_opp + L]
    z_ned = z[best_ned: best_ned + L]
    z_opp = z_opp[np.isfinite(z_opp)]
    z_ned = z_ned[np.isfinite(z_ned)]
    if len(z_opp) < 30 or len(z_ned) < 30:
        continue
    d_opp, d_ned = float(np.mean(z_opp)), float(np.mean(z_ned))
    d = abs(d_opp - d_ned)
    SPLEIS[navn] = (z_opp, z_ned, d)
    # RETTET: foerste versjon skrev 1/d^2, som er atskillelse paa ETT sigma.
    # For aa SKILLE et skifte fra stoey med rimelig sikkerhet trengs rundt
    # (3/d)^2 barer. Maalt forsinkelse i praksis staar i loggen 25.12.
    print(f"   {navn:<12}{len(r):>7}{d_opp:>11.3f}{d_ned:>12.3f}{d:>16.3f}"
          f"{9 / d ** 2 if d > 1e-9 else float('inf'):>16.0f}")

print("\n" + "=" * 96)
print("3. NIVAA 2: SPLEISET EKTE KRYPTO. Bruddet finnes ved KONSTRUKSJON.")
print("=" * 96)
print("   Beste oppgangsperiode etterfulgt av beste nedgangsperiode, hver")
print("   standardisert med sin egen volatilitet, saa bare driften skiller.\n")
print(HODE)
c2 = {}
for navn, (z_opp, z_ned, d) in SPLEIS.items():
    x = np.concatenate([z_opp, z_ned])
    dd, _ = rapport(navn, x, brudd=len(z_opp), vindu=10)
    c2[navn] = dd["ved_brudd"] > 0.30
    linje(f"{navn} spleiset", dd, f"d = {d:.2f}".replace(".", ","))
    xv = np.clip(x, -VINSOR, VINSOR)
    dv, _ = rapport(navn, xv, brudd=len(z_opp), vindu=10)
    linje(f"{navn} spleiset, vinsorisert", dv)
ok2 = all(c2.values()) if c2 else False
print(f"\n   C2 (P(r<=5) over 30 % innen 10 barer etter spleisen, alle mynter): "
      f"{'OPPFYLT' if ok2 else 'IKKE OPPFYLT'}")

print("\n" + "=" * 96)
print("4. NIVAA 3: EKTE KRYPTO SOM DEN ER")
print("=" * 96)
print(HODE)
for navn, (tid, r, z) in SER.items():
    zz = z[np.isfinite(z)]
    d, _ = rapport(navn, zz)
    linje(navn, d)
    dv, _ = rapport(navn, np.clip(zz, -VINSOR, VINSOR))
    linje(f"{navn}, vinsorisert", dv)

print("\n" + "=" * 96)
print("5. DOM")
print("=" * 96)
print(f"   C1 syntetisk 3 sd        : {'JA' if c1 else 'NEI'}")
print(f"   C2 spleiset ekte krypto  : {'JA' if ok2 else 'NEI'}")
print()
if not c1:
    print("   DOM: MIN FEIL. Avlesningen virker ikke engang paa et aapenbart")
    print("   syntetisk brudd. Ingen konklusjon om krypto kan trekkes.")
elif not ok2:
    print("   DOM: BOCPD finner ikke engang et regimeskifte som er lagt inn i")
    print("   ekte kryptodata ved konstruksjon. Sporet boer legges ned.")
    print("   Se driftskiftet d i punkt 2 for hvorfor: er d lite, er dette en")
    print("   grense i signal mot stoey som ingen online-detektor kommer rundt.")
else:
    print("   DOM: metoden KAN samle posterioren paa krypto. Da er de fem")
    print("   negative testene utsagn om krypto, ikke om BOCPD, og det er en")
    print("   annen konklusjon enn anbefalingen 25.12.")
print()
print("   FORBEHOLD:")
print("   - Den vinsoriserte varianten er en forenkling, ikke en ekte")
print("     Student-t-modell. Den beholder konjugasjonen og demper halene.")
print("   - Spleisen velger den BESTE opp- og nedgangsperioden, altsaa det")
print("     mest gunstige tilfellet som finnes i dataene. Klarer BOCPD ikke")
print("     det, klarer den ikke noe mildere heller.")
