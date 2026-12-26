# ---------------------------------------------------------------------------
# sonde_kjor_utflating: skal man vente til fallet i en syklisk aksje har
# flatet ut foer man kjoeper? (Frodes bestilling 26.12.2026: «Jeg oensker ikke
# aa ri en negativ trend feil vei men kan gjerne vaere med paa lange sideveis
# bevegelser», og «Ja, test inngangsregelen».)
#
# ALT UNDER ER SKREVET NED OG COMMITTET FOER KJOERING OG ENDRES IKKE ETTERPAA.
#
# KJENT FRA FOER: sonde_kjor_timing (24.09.2026) testet aa vente paa BEKREFTET
# trend (over 12 mnd siden og over 10 mnd snitt) etter raavareflagget. Det
# loente seg ikke. Her er regelen en annen: utflating paa dagskurs, foer noen
# trend er bekreftet, pluss delt kjoep og stopp.
#
# UNIVERS   Fast liste under, sykliske aksjer med kapasitet: rigg, oljeservice,
#           shipping, gruver, staal, kull, aluminium, skog, kjemi, byggevarer,
#           minne. Valgt etter bransje, ikke etter kurs. Yahoo har stort sett
#           bare selskaper som finnes i dag. SKJEVHETEN GAAR MOT REGELEN i
#           avkastning: konkursene, der stoppen ville reddet mest, mangler.
# TID       Yahoo 1d, justert sluttkurs. Baren er merket med aapningen; datoen
#           leses i boersens tidssone. Dagen i dag tas ikke med. Signalet er
#           ferdig ved boersslutt, og handelen skjer paa NESTE dags sluttkurs.
#           Bare dagsslutt brukes, saa sommertid paavirker ingenting.
# INNSLAG   Foerste dag kursen er halvert fra hoeyeste sluttkurs siste 504
#           handelsdager. Nytt innslag tidligst 504 dager etter forrige.
#           Krever 504 dager foer og 756 dager etter.
#
# REGLER, alle fra samme innslag, maalt fram til dag 756:
#   R0  kjoep alt ved innslaget
#   R1  kjoep alt foerste dag fallet har FLATET UT:
#         (a) laveste sluttkurs siste 252 dager er minst 40 dager gammel, og
#         (b) 50-dagerssnittet er ikke lavere enn for 10 dager siden.
#       Skjer det ikke innen 504 dager: kontanter hele veien.
#   R2  HELE REGELEN: en tredel ved utflating, resten naar kursen stenger over
#       hoeyeste sluttkurs mellom bunnen og utflatingen. Alt selges naar kursen
#       stenger mer enn 3 % under bunnen. Nytt kjoep naar R1 slaar til igjen.
#   Kontanter gir 0. Kostnad 0,3 % av belopet per handel.
#
# MAAL      Aarlig log-avkastning mot R0, og VERSTE PUNKT: laveste formue
#           underveis mot 1 krone ved innslaget. Enheten er kalenderaaret for
#           innslaget, fordi aksjene faller samtidig: median innen aaret, saa
#           snitt over aarene. Intervall: 5000 bootstrap-trekk av aar.
#
# KRITERIER
#   K1 RISIKO   verste punkt for R2 er minst 10 prosentpoeng bedre enn R0, og
#               90 %-intervallet er over 0.
#   K2 PRIS     R2 koster hoeyst 3 prosentpoeng i aaret mot R0 (snitt over aar).
#   K3 EVNE     R1 gir bedre avkastning enn aa vente like lenge tilfeldig:
#               ventetidene stokkes mellom innslagene, 2000 trekk, p < 0,10.
#   K4 HOLDBAR  K1 har samme fortegn foer 2009 og fra 2009.
# DOM
#   alle fire      -> regelen er et kjoepssignal
#   K1, K2 og K4   -> regelen demper tap, men finner ikke bunnen
#   ellers         -> regelen holder ikke
#   Trendstatus vises paa kortene uansett, med dommen ved siden av.
# Horisontene 252 og 504 vises, avgjoer ikke. Grensene 40, 50 og 3 % er satt
# paa skjoenn i samtalen foer testen; nabogrensene vises, avgjoer ikke.
# ---------------------------------------------------------------------------
import datetime as dt
import json
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import numpy as np

UT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sonder")
AKSJER = """RIG NE SDRL BORR VAL HP PTEN NBR TDW OII SLB HAL NOV WFRD HLX RES BKR
FTI SUBC.OL TGS.OL DOF.OL ODL.OL FRO GOGL SBLK DHT INSW STNG TNK NAT GNK DAC ZIM TK HAFNI.OL
MPCC.OL WAWI.OL HAUTO.OL MAERSK-B.CO HLAG.DE FCX SCCO TECK HBM CS.TO FM.TO LUN.TO BHP RIO VALE
GLEN.L AAL.L ANTO.L BOL.ST CLF S32.AX FMG.AX CDE HL SBSW IMP.JO VAL.JO NPH.JO THS.L NEM GOLD.TO KGC
CCJ X NUE STLD CMC MT SSAB-A.ST TKA.DE SZG.DE VOE.VI OUT1V.HE TX GGB SID PKX BTU ARLP HCC AMR
CNX AA CENX NHY.OL KALU WFG WEF.TO CFP.TO IFP.TO LPX WY RYAM MERC UPM.HE STERV.HE SCA-B.ST
HOLM-B.ST SUZ IP DOW LYB WLK OLN HUN TROX CC KRO CE EMN MEOH BAS.DE LXS.DE YAR.OL ELK.OL MOS NTR CF
ICL SDF.DE IBST.L FORT.L HEI.DE HOLN.SW CX EXP USLM MU WDC STX 000660.KS AMAT LRCX TEX TEREX CAT
CNH AGCO""".split()
VINDU, FOER, ETTER, MAKS = 252, 504, 756, 504
KOST, STOPP = 0.003, 0.97


def hent(t):
    u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=0"
         f"&period2={int(dt.datetime.now(dt.timezone.utc).timestamp())}&interval=1d")
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    for forsok in range(2):
        try:
            with urllib.request.urlopen(r, timeout=20) as f:
                x = json.load(f)["chart"]["result"][0]
            tz = ZoneInfo(x["meta"]["exchangeTimezoneName"])
            idag = dt.datetime.now(tz).date()
            ut = {}
            for s, c in zip(x["timestamp"], x["indicators"]["adjclose"][0]["adjclose"]):
                d = dt.datetime.fromtimestamp(s, tz).date()
                if c and c > 0 and d < idag:
                    ut[d] = c
            return t, sorted(ut), np.array([ut[d] for d in sorted(ut)])
        except Exception as e:                                    # noqa: BLE001
            feil = f"{type(e).__name__}"
    return t, None, feil


def flat(p, dager=40, snitt=50):
    """Per dag: er fallet flatet ut, og hvor (indeks) ligger bunnen."""
    n = len(p)
    ok, bunn = np.zeros(n, bool), np.zeros(n, int)
    cs = np.r_[0, np.cumsum(p)]
    sma = np.full(n, np.nan)
    sma[snitt - 1:] = (cs[snitt:] - cs[:-snitt]) / snitt
    for i in range(VINDU, n):
        v = p[i - VINDU + 1:i + 1]
        b = i - int(np.argmin(v[::-1]))          # siste gang bunnen ble satt
        bunn[i] = b
        ok[i] = i - b >= dager and sma[i] >= sma[i - 10]
    return ok, bunn


def innslag(p):
    ut, neste = [], FOER
    for i in range(FOER, len(p) - ETTER - 1):
        if i >= neste and p[i] <= 0.5 * p[i - FOER + 1:i + 1].max():
            ut.append(i)
            neste = i + FOER
    return ut


def kurve_vent(p, t, w, h=ETTER):
    """Formue fra dag t til t+h ved kjoep av alt etter w dager. w None: kontanter."""
    f = np.ones(h + 1)
    if w is not None and w + 1 <= h:
        k = t + w + 1
        f[w + 1:] = (1 - KOST) * p[k:t + h + 1] / p[k]
    return f


def kurve_regel(p, t, ok, bunn, h=ETTER, stopp=STOPP):
    """R2. Ordre settes paa dagens slutt og utfoeres paa neste slutt."""
    kont, ant, f, ordre = 1.0, 0.0, np.ones(h + 1), None
    trinn, lav, topp, handler = 0, None, None, 0
    for j in range(h + 1):
        i = t + j
        if ordre is not None:
            maal = ordre * (kont + ant * p[i])
            d = maal - ant * p[i]
            kont -= d + abs(d) * KOST
            ant += d / p[i]
            handler += 1
            ordre = None
        f[j] = kont + ant * p[i]
        if trinn == 0:
            if ok[i] and j <= MAKS:
                lav, topp = p[bunn[i]], p[bunn[i]:i + 1].max()
                ordre, trinn = 1 / 3, 1
        elif p[i] < stopp * lav:
            ordre, trinn = 0.0, 0
        elif trinn == 1 and p[i] > topp:
            ordre, trinn = 1.0, 2
    return f, handler


def aarssnitt(v, aar):
    v, aar = np.asarray(v, float), np.asarray(aar)
    return np.array([np.median(v[aar == a]) for a in np.unique(aar)])


def intervall(x, rng):
    b = x[rng.integers(0, len(x), (5000, len(x)))].mean(1)
    return np.percentile(b, [5, 95])


def main():
    rng = np.random.default_rng(26122026)
    with ThreadPoolExecutor(8) as ex:
        data = list(ex.map(hent, dict.fromkeys(AKSJER)))
    mangler = [d[0] for d in data if d[1] is None]
    E = []
    for t, dager, p in data:
        if dager is None or len(p) < FOER + ETTER + 2:
            continue
        # Kurssprang over 5 ganger paa en dag er datafeil eller emisjon Yahoo
        # ikke har justert; aksjen tas da ut i sin helhet og nevnes.
        if (np.abs(np.diff(np.log(p))) > np.log(5)).any():
            mangler.append(t + " (sprang)")
            continue
        ok, bunn = flat(p)
        for i in innslag(p):
            w = next((k for k in range(MAKS + 1) if ok[i + k]), None)
            E.append(dict(t=t, aar=dager[i].year, dato=str(dager[i]), p=p, i=i, ok=ok, bunn=bunn, w=w))
    aar = np.array([e["aar"] for e in E])
    print(f"SONDE UTFLATING. {len(set(e['t'] for e in E))} aksjer, {len(E)} innslag, "
          f"{len(np.unique(aar))} aar ({aar.min()} til {aar.max()}).")
    print("Ikke med:", ", ".join(mangler))
    w = [e["w"] for e in E]
    print(f"Ventetid til utflating: median {np.median([x for x in w if x is not None]):.0f} handelsdager. "
          f"Aldri innen 504: {sum(x is None for x in w)}.")

    def regel(navn, h, dg=40, sn=50, st=STOPP):
        fs, nh = [], []
        for e in E:
            if navn == "R0":
                f, k = kurve_vent(e["p"], e["i"], 0, h), 1
            elif navn == "R1":
                f, k = kurve_vent(e["p"], e["i"], e["w"], h), 1
            else:
                o, b = (e["ok"], e["bunn"]) if (dg, sn) == (40, 50) else e["alt"][(dg, sn)]
                f, k = kurve_regel(e["p"], e["i"], o, b, h, st)
            fs.append(f)
            nh.append(k)
        slutt = np.array([np.log(f[-1]) * 252 / h * 100 for f in fs])
        verst = np.array([(f.min() - 1) * 100 for f in fs])
        return slutt, verst, np.array([f[-1] for f in fs]), np.mean(nh)

    res = {}
    print("\nhorisont regel | sluttformue median  tap>30%  verste punkt median | mot R0 pp/aar [90 %]     verste punkt pp [90 %]  handler")
    for h in (252, 504, 756):
        r0 = regel("R0", h)
        for n in ("R0", "R1", "R2"):
            s, v, f, k = regel(n, h)
            ds, dv = aarssnitt(s - r0[0], aar), aarssnitt(v - r0[1], aar)
            cs, cv = intervall(ds, rng), intervall(dv, rng)
            res[f"{n}_{h}"] = dict(formue=float(np.median(f)), snittformue=float(f.mean()), tap30=float((f < .7).mean()),
                                   verst=float(np.median(v)), d=float(ds.mean()), d_ci=cs.tolist(),
                                   dv=float(dv.mean()), dv_ci=cv.tolist(), aar_bedre=int((ds > 0).sum()), n_aar=len(ds))
            print(f"   {h:4d}  {n}  | {np.median(f):5.2f} (snitt {f.mean():4.2f})  {100*(f<.7).mean():3.0f} %   {np.median(v):6.1f} % | "
                  f"{ds.mean():+5.1f} [{cs[0]:+5.1f} {cs[1]:+5.1f}] {(ds>0).sum()}/{len(ds)} aar  {dv.mean():+5.1f} [{cv[0]:+5.1f} {cv[1]:+5.1f}]  {k:.1f}")
    # K3: ventetidene stokkes mellom innslagene
    S = np.array([[np.log(kurve_vent(e["p"], e["i"], x)[-1]) * 100 / 3 for x in w] for e in E])
    V = np.array([[(kurve_vent(e["p"], e["i"], x).min() - 1) * 100 for x in w] for e in E])
    s0 = np.array([np.log(kurve_vent(e["p"], e["i"], 0)[-1]) * 100 / 3 for e in E])
    r = np.arange(len(E))
    ekte, ektev = aarssnitt(S[r, r] - s0, aar).mean(), aarssnitt(V[r, r], aar).mean()
    nul = []
    for _ in range(2000):
        q = rng.permutation(len(E))
        nul.append((aarssnitt(S[r, q] - s0, aar).mean(), aarssnitt(V[r, q], aar).mean()))
    nul = np.array(nul)
    p3, p3v = (nul[:, 0] >= ekte).mean(), (nul[:, 1] >= ektev).mean()
    print(f"\nR1 mot tilfeldig venting: {ekte:+.1f} mot {nul[:,0].mean():+.1f} pp/aar, p {p3:.3f}. "
          f"Verste punkt {ektev:.1f} mot {nul[:,1].mean():.1f} %, p {p3v:.3f} (vises)")
    # K4
    a, b = regel("R2", 756), regel("R0", 756)
    halv = [aarssnitt((a[1] - b[1])[m], aar[m]).mean() for m in (aar < 2009, aar >= 2009)]
    halvs = [aarssnitt((a[0] - b[0])[m], aar[m]).mean() for m in (aar < 2009, aar >= 2009)]
    print(f"Foer 2009: verste punkt {halv[0]:+.1f}, avkastning {halvs[0]:+.1f} pp/aar. Fra 2009: {halv[1]:+.1f} og {halvs[1]:+.1f}.")
    R = res["R2_756"]
    K = [R["dv"] >= 10 and R["dv_ci"][0] > 0, R["d"] >= -3, p3 < 0.10, halv[0] > 0 and halv[1] > 0]
    dom = ("kjoepssignal" if all(K) else "demper tap, men finner ikke bunnen" if K[0] and K[1] and K[3] else "holder ikke")
    print("K1 risiko", K[0], "| K2 pris", K[1], "| K3 evne", K[2], "| K4 holdbar", K[3], "\nDOM:", dom)
    # Naboene, vises
    for e in E:
        e["alt"] = {}
    for g in ((20, 50), (60, 50), (40, 100)):
        minne = {}
        for e in E:
            if e["t"] not in minne:
                minne[e["t"]] = flat(e["p"], *g)
            e["alt"][g] = minne[e["t"]]
    print("\nNabogrenser for R2, 756 dager (vises, avgjoer ikke):")
    for dg, sn, st in ((20, 50, .97), (60, 50, .97), (40, 100, .97), (40, 50, .90), (40, 50, 0.0)):
        s, v, f, k = regel("R2", 756, dg, sn, st)
        print(f"   {dg} dager, snitt {sn}, stopp {'ingen' if not st else f'{100-100*st:.0f} %'}: "
              f"{aarssnitt(s-b[0],aar).mean():+5.1f} pp/aar, verste punkt {aarssnitt(v-b[1],aar).mean():+5.1f}, tap>30% {100*(f<.7).mean():.0f} %")
    print("\nPer aar (innslag, R2 mot R0 pp/aar, verste punkt pp):")
    print("   " + "  ".join(f"{y}:{(aar==y).sum()} {np.median((a[0]-b[0])[aar==y]):+.0f}/{np.median((a[1]-b[1])[aar==y]):+.0f}" for y in np.unique(aar)))
    json.dump(dict(dom=dom, kriterier=[bool(k) for k in K], p_vent=float(p3), p_vent_verst=float(p3v), innslag=len(E),
                   aksjer=len(set(e["t"] for e in E)), resultater=res, halvdeler=[halv, halvs]),
              open(os.path.join(UT, "utflating.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
