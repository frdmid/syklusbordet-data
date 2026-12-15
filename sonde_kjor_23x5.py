# ---------------------------------------------------------------------------
# sonde_kjor_23x5: har nye eller endrede nattsignaler fra USA til Oslo
# oppstaatt etter at amerikanske boerser gikk over til 23/5-handel?
#
# Frodes bestilling 15.12.2026: "Er ute etter lead-lag signaler som har
# oppstaatt eller endret seg siden innfoeringen av 23/5." Og: "Jeg vil senke
# kravet til antall observasjoner. Per naa er 7 netter 100% av tilfeller. Det
# vi finner i den perioden antar jeg vil vaere en edge i en kort periode til
# alle finner ut av det. Jeg vil utnytte edge naa."
#
# REGIMET: Nasdaq og NYSE Arca startet nattoekten soendag 06.12.2026 kl. 21:00
# New York-tid, altsaa natt til mandag 07.12 kl. 03:00 norsk tid. Nattoekten
# er 21:00 til 04:00 New York-tid, 03:00 til 10:00 norsk tid om vinteren.
# ETTER-perioden er Oslo-dagene 07.12 til og med 14.12.2026, seks dager.
# 15.12 er ikke med: Oslo-oekten paagaar naar sonden skrives.
#
# DETTE ER EN SCREENING PAA SEKS DAGER, IKKE EN REGISTRERINGSSONDE. Frode har
# bevisst senket kravet til antall observasjoner. Sonden kan ikke bevise noe.
# Det den KAN, er aa si om de seks dagene skiller seg fra en vanlig uke foer
# 23/5. Det er derfor hovedkontrollen er placebouker: samme maaling paa hver
# sammenhengende seksdagersperiode foer 06.12. Gir en vanlig uke like mange
# treff som 23/5-uka, er treffene stoey.
#
# KILDER OG TIDSREGLER (skillen tid-og-tidssoner, tidskontroll.py kjoert
# foerst 15.12.2026 13:37: ADVARSEL bare for eldre sonder, 0 feil):
#   Signal: Hyperliquid xyz-perper, timesbarer. candleSnapshot merker baren
#     med STARTEN; her merkes hver bar med slutten via _slutt() fra
#     dram_dashbord.py. Kursen "09:00" er sluttkursen i baren 08:00 til 09:00.
#     Yahoo har IKKE den nye nattoekten (maalt 15.12.2026: null kurser mellom
#     02:00 og 10:00 norsk tid for SPY, NVDA, MU og AA), saa perpene er eneste
#     gratis kilde. De handles doegnet rundt baade foer og etter 06.12.
#   Vindu A, hele natten: 17:00 norsk tid paa forrige Oslo-dag til 09:00. Starter
#     etter Oslo-stengning 16:25, saa ingenting Oslo alt har sett er med.
#   Vindu B, nattoekten: 03:00 til 09:00 samme dag. Dette er delen 23/5 har
#     endret: foer 06.12 var det ingen offisiell amerikansk aksjehandel da.
#   Vinduene er veggklokke i Europe/Oslo, laget med datetime.combine. Ingen
#     overgang til eller fra sommertid ligger i perioden (neste er 28.03.2027).
#   Signalet er ferdig 09:00, samme sekund som Oslo-auksjonen. Det er samme
#     regel som bordets tre signaler.
#   Maal: Oslo-OEKTEN (lukk delt paa aapning samme dag), den delen man kan
#     handle etter signalet. Gapet (aapning delt paa forrige lukk) rapporteres
#     ogsaa, fordi det viser om Oslo priser natten inn i aapningen. Yahoo
#     dagsbarer, dato lest i norsk tid.
#
# CELLENE, SPESIFISERT FOER KJOERING:
#   Signaler (10): SP500, XYZ100, SMH, MU, NVDA, DRAM, BRENTOIL, XLE, COPPER, GOLD
#   Maal (20): NOD, NHY, EQNR, AKRBP, VAR, KOG, ELK, NEL, SCATC, DNB, YAR, TEL,
#     FRO, MOWI, ORK, NSKOG, BORR, SUBC, TGS, AUTO (alle .OL)
#   200 celler per vindu, 400 i alt.
#   Forhaandsparene, der det finnes en oekonomisk grunn:
#     NOD mot SMH, MU, NVDA og DRAM. NHY mot COPPER. EQNR, AKRBP og VAR mot
#     BRENTOIL og XLE. NEL og SCATC mot XYZ100. BORR, SUBC og TGS mot BRENTOIL.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  TREFF i en celle: korrelasjonen mellom signalet og Oslo-oekten de seks
#       dagene etter 23/5 ligger blant de 2,5 prosent hoeyeste eller laveste
#       av alle seksdagersperioder foer 06.12 i samme celle, OG |r| er minst
#       0,80. Begge deler, fordi en ekstrem persentil med r 0,3 ikke er et
#       signal, og r 0,8 er vanlig paa seks punkter.
#   K2  PLACEBO: samme K1 brukt paa hver seksdagersperiode foer 06.12 gir en
#       fordeling av antall treff i en vanlig uke. 23/5-uka teller bare som
#       annerledes hvis antall treff er over 95-persentilen i den fordelingen.
#       Ellers er treffene det man venter av stoey, og det skal staa.
#   K3  Et treff i et FORHAANDSPAR veier tyngre enn et treff andre steder.
#   K4  HANDELBART: treffet maa vaere i oekten, ikke bare i gapet. Og den lange
#       siden maa baere: snittet av Oslo-oekten de dagene signalet var positivt
#       maa vaere positivt for en positiv sammenheng (Daqo-laerdommen
#       07.12.2026: maal den lange halvdelen med en gang).
#   K5  SAMLET REGIMESKIFTE, uavhengig av enkeltceller: helningen b fra
#       oekten mot SP500-natten (vindu A) samlet over alle 20 papirene, og det
#       samme for gapet. Steg gapets b og falt oektens, priser Oslo natten
#       bedre inn i aapningen etter 23/5, og da blir det MINDRE aa hente, ikke
#       mer. Sammenlignes med samme tall i placebouker.
#   K6  Sonden registrerer ingenting og endrer ikke bordet. Seks dager er
#       ingen dokumentasjon. Et treff som bestaar K1 til K4 er en kandidat
#       Frode kan velge aa foelge, og som maa maales paa nytt etter hvert som
#       nettene kommer.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dram_dashbord import hl, _hent, _slutt, _naermeste, OSLO  # noqa: E402

UTC = dt.timezone.utc
SIGNALER = ["SP500", "XYZ100", "SMH", "MU", "NVDA", "DRAM", "BRENTOIL", "XLE", "COPPER", "GOLD"]
MAAL = ["NOD", "NHY", "EQNR", "AKRBP", "VAR", "KOG", "ELK", "NEL", "SCATC", "DNB", "YAR",
        "TEL", "FRO", "MOWI", "ORK", "NSKOG", "BORR", "SUBC", "TGS", "AUTO"]
FORHAAND = {("NOD", "SMH"), ("NOD", "MU"), ("NOD", "NVDA"), ("NOD", "DRAM"), ("NHY", "COPPER"),
            ("EQNR", "BRENTOIL"), ("EQNR", "XLE"), ("AKRBP", "BRENTOIL"), ("AKRBP", "XLE"),
            ("VAR", "BRENTOIL"), ("VAR", "XLE"), ("NEL", "XYZ100"), ("SCATC", "XYZ100"),
            ("BORR", "BRENTOIL"), ("SUBC", "BRENTOIL"), ("TGS", "BRENTOIL")}
START_23x5 = dt.date(2026, 12, 7)
SISTE_DAG = dt.date(2026, 12, 14)
N = 6
ROT = os.path.dirname(os.path.abspath(__file__))


def perp(coin):
    naa = dt.datetime.now(UTC)
    na = int(naa.timestamp() * 1000)
    fra = int((naa - dt.timedelta(days=215)).timestamp() * 1000)
    d = hl({"type": "candleSnapshot", "req": {"coin": "xyz:" + coin, "interval": "1h",
                                              "startTime": fra, "endTime": na}})
    rad = sorted((_slutt(dt.datetime.fromtimestamp(x["t"] / 1000, UTC), dt.timedelta(hours=1), naa),
                  float(x["c"])) for x in d)
    # Bare ferdige barer: en bar som paagaar er merket med naa.
    return [(t, c) for t, c in rad if t < naa]


def oslo(sym):
    fra = int(dt.datetime(2025, 1, 1, tzinfo=UTC).timestamp())
    na = int(dt.datetime.now(UTC).timestamp())
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.OL"
              f"?period1={fra}&period2={na}&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        if q["open"][i] is None or q["close"][i] is None:
            continue
        dato = dt.datetime.fromtimestamp(ts, UTC).astimezone(OSLO).date()
        if dato > SISTE_DAG:
            continue  # paagaaende oekt er ikke med
        ut.append((dato, q["open"][i], q["close"][i]))
    return ut


def kl(dato, time):
    return dt.datetime.combine(dato, dt.time(time), OSLO).astimezone(UTC)


def signal(serie, forrige, dag, vindu):
    slutt = _naermeste(serie, kl(dag, 9), timer=1)
    start = _naermeste(serie, kl(forrige, 17) if vindu == "A" else kl(dag, 3), timer=1)
    if slutt is None or start is None:
        return None
    return math.log(slutt / start)


def korr(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx <= 0 or syy <= 0:
        return None
    return sxy / math.sqrt(sxx * syy)


def helning(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    return None if sxx <= 0 else sum((a - mx) * (b - my) for a, b in zip(x, y)) / sxx


def persentil(verdi, fordeling):
    if not fordeling:
        return None
    return 100.0 * sum(1 for v in fordeling if v < verdi) / len(fordeling)


def main():
    print("Henter perper ...", file=sys.stderr)
    P = {s: perp(s) for s in SIGNALER}
    print("Henter Oslo ...", file=sys.stderr)
    O = {m: oslo(m) for m in MAAL}

    # rader[(maal, vindu)] = liste av (dato, {signal: verdi}, oekt, gap)
    rader = {}
    for m, serie in O.items():
        for vindu in "AB":
            ut = []
            for i in range(1, len(serie)):
                (p, _, plukk), (d, aap, lukk) = serie[i - 1], serie[i]
                sig = {s: signal(P[s], p, d, vindu) for s in SIGNALER}
                ut.append((d, sig, math.log(lukk / aap), math.log(aap / plukk)))
            rader[(m, vindu)] = ut

    celler = []
    placebo_treff = {}  # (startdato, vindu) -> antall treff
    placebo_celler = {}  # (startdato, vindu) -> antall celler med data den uka
    for (m, vindu), ut in rader.items():
        for s in SIGNALER:
            r = [(d, sg[s], okt, gap) for d, sg, okt, gap in ut if sg[s] is not None]
            foer = [x for x in r if x[0] < dt.date(2026, 12, 5)]
            etter = [x for x in r if START_23x5 <= x[0] <= SISTE_DAG]
            if len(etter) != N or len(foer) < 40:
                celler.append({"maal": m, "signal": s, "vindu": vindu, "mangler": True,
                               "n_foer": len(foer), "n_etter": len(etter)})
                continue
            vinduer = []
            for i in range(len(foer) - N + 1):
                blokk = foer[i:i + N]
                rr = korr([b[1] for b in blokk], [b[2] for b in blokk])
                if rr is not None:
                    vinduer.append((blokk[0][0], rr))
            fordeling = [v for _, v in vinduer]
            xs, ys, gs = [e[1] for e in etter], [e[2] for e in etter], [e[3] for e in etter]
            r_etter = korr(xs, ys)
            pct = persentil(r_etter, fordeling) if r_etter is not None else None
            treff = (r_etter is not None and abs(r_etter) >= 0.80 and pct is not None
                     and (pct >= 97.5 or pct <= 2.5))
            for start, rv in vinduer:
                placebo_celler[(start, vindu)] = placebo_celler.get((start, vindu), 0) + 1
                pv = persentil(rv, fordeling)
                if abs(rv) >= 0.80 and (pv >= 97.5 or pv <= 2.5):
                    placebo_treff[(start, vindu)] = placebo_treff.get((start, vindu), 0) + 1
                else:
                    placebo_treff.setdefault((start, vindu), 0)
            lang = [y for x, y in zip(xs, ys) if x > 0]
            kort = [y for x, y in zip(xs, ys) if x <= 0]
            celler.append({
                "maal": m, "signal": s, "vindu": vindu, "forhaand": (m, s) in FORHAAND,
                "n_foer": len(foer), "n_placebouker": len(fordeling),
                "r_foer_hele": korr([f[1] for f in foer], [f[2] for f in foer]),
                "b_foer_hele": helning([f[1] for f in foer], [f[2] for f in foer]),
                "r_etter": r_etter, "persentil": pct, "b_etter": helning(xs, ys),
                "r_gap_etter": korr(xs, gs),
                "r_gap_foer": korr([f[1] for f in foer], [f[3] for f in foer]),
                "okt_naar_signal_opp_pst": 100 * sum(lang) / len(lang) if lang else None,
                "okt_naar_signal_ned_pst": 100 * sum(kort) / len(kort) if kort else None,
                "n_opp": len(lang), "treff": treff,
                "etter": [{"dato": e[0].isoformat(), "signal_pst": 100 * e[1],
                           "okt_pst": 100 * e[2], "gap_pst": 100 * e[3]} for e in etter],
            })

    # K2: placebofordelingen per vindu. Bare uker der alle cellene finnes.
    k2 = {}
    for vindu in "AB":
        ok = [c for c in celler if c["vindu"] == vindu and not c.get("mangler")]
        # Bare uker der ALLE cellene har data, ellers blir placebo for lav.
        tall = sorted(v for (st, vv), v in placebo_treff.items()
                      if vv == vindu and placebo_celler.get((st, vv)) == len(ok))
        treff = sum(1 for c in ok if c["treff"])
        p95 = tall[int(0.95 * (len(tall) - 1))] if tall else None
        k2[vindu] = {"celler": len(ok), "treff_23x5": treff, "placebo_snitt":
                     sum(tall) / len(tall) if tall else None, "placebo_p95": p95,
                     "placebo_uker": len(tall), "andel_uker_med_minst_like_mange":
                     sum(1 for t in tall if t >= treff) / len(tall) if tall else None}

    # K5: samlet helning, oekt og gap mot SP500-natten (vindu A), alle papirene.
    def samlet(fra, til, felt):
        xs, ys = [], []
        for m in MAAL:
            for d, sg, okt, gap in rader[(m, "A")]:
                if fra <= d <= til and sg["SP500"] is not None:
                    xs.append(sg["SP500"])
                    ys.append(okt if felt == "okt" else gap)
        return helning(xs, ys) if len(xs) > 10 else None

    datoer = sorted({d for d, *_ in rader[("EQNR", "A")] if d < dt.date(2026, 12, 5)})
    k5 = {}
    for felt in ("okt", "gap"):
        etter = samlet(START_23x5, SISTE_DAG, felt)
        plac = [samlet(datoer[i], datoer[i + N - 1], felt) for i in range(len(datoer) - N + 1)]
        plac = [p for p in plac if p is not None]
        k5[felt] = {"b_etter": etter, "b_foer_hele": samlet(datoer[0], datoer[-1], felt),
                    "persentil": persentil(etter, plac), "placebouker": len(plac)}

    ut = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "k2": k2, "k5": k5,
          "celler": celler}
    with open(os.path.join(ROT, "sonder", "sonde_23x5.json"), "w", encoding="utf-8") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1, default=str)

    def f(x, d=2):
        return "  -  " if x is None else f"{x:+.{d}f}"

    print(f"SONDE 23/5, laget {ut['laget']} norsk tid. Etter: {START_23x5} til {SISTE_DAG}, {N} Oslo-dager.")
    for v in "AB":
        k = k2[v]
        print(f"\nK2 vindu {v}: {k['treff_23x5']} treff av {k['celler']} celler. Placebouker: "
              f"snitt {k['placebo_snitt']:.1f}, 95-persentil {k['placebo_p95']}, "
              f"{100 * k['andel_uker_med_minst_like_mange']:.0f} % "
              f"av {k['placebo_uker']} uker hadde minst like mange.")
    for felt in ("okt", "gap"):
        k = k5[felt]
        print(f"K5 {felt}: b mot SP500-natten etter 23/5 {f(k['b_etter'])}, foer {f(k['b_foer_hele'])}, "
              f"persentil {f(k['persentil'], 0)} av {k['placebouker']} placebouker")
    print("\nTreff og forhaandspar (r = korrelasjon med Oslo-oekten, pct = persentil mot uker foer):")
    print(f"{'maal':6} {'signal':9} V  F  {'r etter':>8} {'pct':>5} {'r foer':>7} {'b etter':>8} "
          f"{'r gap e':>8} {'r gap f':>8} {'oekt opp':>9} {'oekt ned':>9} n_opp  treff")
    for c in sorted((c for c in celler if not c.get("mangler") and (c["treff"] or c["forhaand"])),
                    key=lambda c: (not c["treff"], c["vindu"], c["maal"])):
        print(f"{c['maal']:6} {c['signal']:9} {c['vindu']}  {'*' if c['forhaand'] else ' '}  "
              f"{f(c['r_etter']):>8} {f(c['persentil'], 0):>5} {f(c['r_foer_hele']):>7} "
              f"{f(c['b_etter']):>8} {f(c['r_gap_etter']):>8} {f(c['r_gap_foer']):>8} "
              f"{f(c['okt_naar_signal_opp_pst']):>9} {f(c['okt_naar_signal_ned_pst']):>9} "
              f"{c['n_opp']:>5}  {'TREFF' if c['treff'] else ''}")
    mangler = [c for c in celler if c.get("mangler")]
    if mangler:
        print(f"\nMangler data ({len(mangler)} celler): " + ", ".join(
            sorted({f"{c['signal']} (foer {c['n_foer']}, etter {c['n_etter']})" for c in mangler})))


if __name__ == "__main__":
    main()
