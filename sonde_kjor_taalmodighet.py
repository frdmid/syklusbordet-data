# ---------------------------------------------------------------------------
# sonde_kjor_taalmodighet: sier VARIGHETEN av en billig periode noe utover
# hvor billig den er?
#
# Frodes bestilling 26.12.2026: «Jeg hadde min beste avkastning i 2021 paa aa
# holde og trade toerrbulkaksjer som Golden Ocean og Star Bulk. Jeg var
# overbevist om at ratene var paa bunn og kunne vaere taalmodig med aa
# akkumulere paa lave nivaaer gjennom 2020. Kan du definere moensteret som var
# i toerrbulk i perioden foer oppgangen som en algoritme og teste om andre
# aksjer eller raavarer viser samme moenster naa.» Og: «Du kan tenke fritt fra
# syklusbordet.» Sonden foelger derfor ikke bordets A/B/C/D.
#
# HVA MOENSTERET FAKTISK VAR, maalt i shipping.json foer noe ble definert:
#   Kamsarmax ettaars timecharter, median per kvartal, og hva en femaaring
#   kostet som andel av en nybygg:
#     2020K2  9 750 usd/dag   0,79      2021K2  23 000   0,90
#     2020K3 11 500           0,78      2021K3  28 000   0,93
#     2020K4 11 075           0,83      2021K4  22 000   0,99
#   Raten ble 2,5 ganger hoeyere paa fire kvartaler. Og en nesten ny baat
#   kostet 78 prosent av en nybygg, altsaa ingen grunn til aa bestille nytt.
#   Det er mekanismen: ingen bestiller kapasitet, saa tilbudet kan ikke svare.
#
# DEN TESTBARE KJERNEN. Frode beskriver ikke bare at noe var billig. Han
# beskriver at det hadde VAERT billig lenge nok til at han rakk aa akkumulere
# gjennom et helt aar. En V-bunn gir ikke det vinduet. Paastanden som kan
# proeves er derfor: varigheten av den billige perioden baerer informasjon
# utover nivaaet. Det er det denne sonden proever, og bare det. Mekanismen
# (ordrebok, kontantkostnad, NAV-rabatt) kan ikke maales paa tvers av 66 aar
# og 18 raavarer, saa den staar som begrunnelse og ikke som variabel.
#
# DATA: serier/priser_mnd.csv, 18 raavarer, realpriser, 1960 til 2026.
#   Persentilen er UTVIDENDE og regnes bare paa data til og med maaneden selv,
#   med minst 120 maaneder historikk. Ingen fasit lekker inn.
#   Avkastningen framover er REAL, altsaa samme deflator som persentilen.
#
# TRE VARIANTER:
#   BILLIG   persentil <= 10 akkurat naa. Bare nivaa.
#   BASE     persentil <= 20 i minst 24 av de siste 30 maanedene. Bare varighet.
#   BEGGE    begge, altsaa billig naa OG lenge. Det Frode beskriver.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  BEGGE sin MEDIAN realavkastning 24 maaneder fram skal vaere minst 5
#       prosentpoeng hoeyere enn BILLIG sin. Er den ikke det, tilfoerer
#       varigheten ingenting, og svaret er nei uansett hvor pent resten ser ut.
#   K2  BEGGE skal ha minst 12 SKILTE EPISODER. En episode er sammenhengende
#       maaneder med signal, og to episoder i samme raavare teller som en hvis
#       det er under 12 maaneder mellom dem. Maanedstall er kraftig overlappende
#       og teller ikke som uavhengige observasjoner.
#   K3  Minst 60 prosent av raavarene som noen gang utloeser BEGGE, skal ha
#       positiv median 24 maaneder fram. Ellers er funnet baaret av faa navn.
#   K4  Delt paa tid: episoder med start foer 2005 og fra 2005. Begge halvdeler
#       skal ha positiv median 24 maaneder fram. Ellers er moensteret en
#       egenskap ved en epoke.
#   K5  Nedsiden: 25-persentilen av BEGGE sin avkastning 24 maaneder fram skal
#       vaere bedre enn 25-persentilen til alle maaneder. En taalmodig posisjon
#       maa taale at man tar feil.
#   Alle fem maa bestaa. Sonden endrer ingenting paa bordet.
# ---------------------------------------------------------------------------

import csv
import datetime as dt
import json
import os
import statistics as st
import sys
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")

ROT = os.path.dirname(os.path.abspath(__file__))

MIN_HIST = 120        # maaneder foer persentilen regnes
BILLIG_P = 10
BASE_P = 20
BASE_AV, BASE_I = 24, 30
HORISONTER = (12, 24, 36)
EP_GAP = 12           # maaneder mellom to episoder for at de skal telle skilt
KRAV_EP = 12


def les():
    """{segment: [(t, real)]} sortert paa tid."""
    ut = {}
    with open(os.path.join(ROT, "serier", "priser_mnd.csv"), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                v = float(r["real"])
            except (TypeError, ValueError):
                continue
            if v > 0:
                ut.setdefault(r["segment"], []).append((r["t"], v))
    return {k: sorted(v) for k, v in ut.items()}


def persentil(hist, v):
    """Andel av historikken som ligger UNDER v, i prosent. Lav = billig."""
    return 100.0 * sum(1 for x in hist if x < v) / len(hist)


def bygg(serier):
    """Per segment og maaned: persentil, baselengde og avkastning framover."""
    rader = []
    for seg, s in serier.items():
        verdier = [v for _, v in s]
        pers = [None] * len(s)
        for i in range(len(s)):
            if i >= MIN_HIST:
                pers[i] = persentil(verdier[:i + 1], verdier[i])
        for i in range(len(s)):
            if pers[i] is None:
                continue
            vindu = [pers[j] for j in range(max(0, i - BASE_I + 1), i + 1)
                     if pers[j] is not None]
            if len(vindu) < BASE_I:
                continue
            base = sum(1 for p in vindu if p <= BASE_P)
            rad = {"seg": seg, "t": s[i][0], "p": pers[i], "base": base}
            for h in HORISONTER:
                rad[f"f{h}"] = (100 * (verdier[i + h] / verdier[i] - 1)
                                if i + h < len(s) else None)
            rader.append(rad)
    return rader


def episoder(traff):
    """Sammenhengende maaneder i samme segment, med EP_GAP maaneders skille."""
    def mnd(t):
        a, b = t.split("-")
        return int(a) * 12 + int(b)
    ut = []
    for seg in sorted({r["seg"] for r in traff}):
        gj = None
        for r in sorted((x for x in traff if x["seg"] == seg), key=lambda x: x["t"]):
            if gj is None or mnd(r["t"]) - mnd(gj[-1]["t"]) > EP_GAP:
                gj = [r]
                ut.append(gj)
            else:
                gj.append(r)
    return ut


def oppsum(rader, h):
    v = [r[f"f{h}"] for r in rader if r.get(f"f{h}") is not None]
    if not v:
        return None
    v2 = sorted(v)
    return {"n": len(v), "median": round(st.median(v), 1),
            "snitt": round(sum(v) / len(v), 1),
            "p25": round(v2[len(v2) // 4], 1),
            "p75": round(v2[3 * len(v2) // 4], 1),
            "andel_positiv": round(100 * sum(1 for x in v if x > 0) / len(v), 1)}


def main():
    serier = les()
    print("=" * 96)
    print("TAALMODIGHETSMOENSTERET: sier VARIGHETEN noe utover NIVAAET?")
    print("=" * 96)
    print(f"{len(serier)} raavarer, realpriser. Persentil utvidende, minst "
          f"{MIN_HIST} mnd historikk.\n")

    rader = bygg(serier)
    grupper = {
        "ALLE maaneder (kontrollen)": lambda r: True,
        f"BILLIG  persentil <= {BILLIG_P}": lambda r: r["p"] <= BILLIG_P,
        f"BASE    <= {BASE_P} i {BASE_AV} av {BASE_I} mnd": lambda r: r["base"] >= BASE_AV,
        "BEGGE   billig naa OG lenge": lambda r: r["p"] <= BILLIG_P and r["base"] >= BASE_AV,
    }
    res = {}
    print(f"{'gruppe':<34}{'mnd':>7}" + "".join(f"{'median ' + str(h) + 'm':>13}"
                                                for h in HORISONTER))
    for nav, f in grupper.items():
        tr = [r for r in rader if f(r)]
        res[nav] = {"traff": tr, **{h: oppsum(tr, h) for h in HORISONTER}}
        linje = f"{nav:<34}{len(tr):>7}"
        for h in HORISONTER:
            o = res[nav][h]
            linje += f"{(o['median'] if o else float('nan')):>12.1f}%"
        print(linje)

    be = res["BEGGE   billig naa OG lenge"]
    bi = res[f"BILLIG  persentil <= {BILLIG_P}"]
    alle = res["ALLE maaneder (kontrollen)"]

    print(f"\n{'=' * 96}\nDETALJER, 24 MAANEDER FRAM")
    print(f"{'gruppe':<34}{'n':>7}{'median':>9}{'snitt':>9}{'p25':>9}{'p75':>9}{'pos':>8}")
    for nav in grupper:
        o = res[nav][24]
        if o:
            print(f"{nav:<34}{o['n']:>7}{o['median']:>8.1f}%{o['snitt']:>8.1f}%"
                  f"{o['p25']:>8.1f}%{o['p75']:>8.1f}%{o['andel_positiv']:>7.1f}%")

    eps = episoder(be["traff"])
    print(f"\nEPISODER I BEGGE: {len(eps)} skilte, over "
          f"{len({e[0]['seg'] for e in eps})} raavarer")
    print(f"{'raavare':<14}{'fra':<10}{'til':<10}{'mnd':>5}{'24m fram':>11}")
    for e in sorted(eps, key=lambda x: x[0]["t"]):
        f24 = [r["f24"] for r in e if r.get("f24") is not None]
        print(f"{e[0]['seg']:<14}{e[0]['t']:<10}{e[-1]['t']:<10}{len(e):>5}"
              f"{(st.median(f24) if f24 else float('nan')):>10.1f}%")

    # K3 per raavare
    per_seg = {}
    for e in eps:
        f24 = [r["f24"] for r in e if r.get("f24") is not None]
        per_seg.setdefault(e[0]["seg"], []).extend(f24)
    pos = [s for s, v in per_seg.items() if v and st.median(v) > 0]

    # K4 delt paa tid
    def del_tid(e):
        return "foer 2005" if e[0]["t"] < "2005" else "fra 2005"
    halv = {}
    for e in eps:
        halv.setdefault(del_tid(e), []).extend(
            [r["f24"] for r in e if r.get("f24") is not None])

    k1 = (be[24] and bi[24] and be[24]["median"] >= bi[24]["median"] + 5)
    k2 = len(eps) >= KRAV_EP
    k3 = len(per_seg) > 0 and 100 * len(pos) / len(per_seg) >= 60
    k4 = len(halv) == 2 and all(st.median(v) > 0 for v in halv.values() if v)
    k5 = be[24] and alle[24] and be[24]["p25"] > alle[24]["p25"]

    print(f"\n{'=' * 96}\nKRITERIENE")
    print(f"   K1 BEGGE minst 5 pp over BILLIG paa median 24m: "
          f"{'JA' if k1 else 'NEI'}  ({be[24]['median'] if be[24] else '?'} mot "
          f"{bi[24]['median'] if bi[24] else '?'})")
    print(f"   K2 minst {KRAV_EP} skilte episoder: {'JA' if k2 else 'NEI'}  ({len(eps)})")
    print(f"   K3 minst 60 % av raavarene positive: {'JA' if k3 else 'NEI'}  "
          f"({len(pos)} av {len(per_seg)})")
    for h, v in sorted(halv.items()):
        print(f"   K4 {h}: median {st.median(v):+.1f} % ({len(v)} mnd)" if v else
              f"   K4 {h}: ingen tall")
    print(f"   K4 begge halvdeler positive: {'JA' if k4 else 'NEI'}")
    print(f"   K5 nedsiden bedre enn alle maaneder: {'JA' if k5 else 'NEI'}  "
          f"(p25 {be[24]['p25'] if be[24] else '?'} mot {alle[24]['p25'] if alle[24] else '?'})")
    alle_ok = all((k1, k2, k3, k4, k5))
    print(f"\n   -> {'MOENSTERET BESTAAR' if alle_ok else 'MOENSTERET BESTAAR IKKE'}: "
          f"{'varigheten tilfoerer informasjon utover nivaaet' if alle_ok else 'se hvilket krav som feilet'}")

    # HVA SOM LIGNER NAA
    print(f"\n{'=' * 96}\nHVA SOM SER SLIK UT NAA (siste maaned i hver serie)")
    print(f"{'raavare':<14}{'maaned':<10}{'persentil':>11}{'base av 30':>12}{'utloest':>10}")
    naa = {}
    for seg, s in serier.items():
        r = [x for x in rader if x["seg"] == seg]
        if not r:
            continue
        x = max(r, key=lambda z: z["t"])
        naa[seg] = x
        ut = ("BEGGE" if x["p"] <= BILLIG_P and x["base"] >= BASE_AV else
              "base" if x["base"] >= BASE_AV else
              "billig" if x["p"] <= BILLIG_P else "nei")
        print(f"{seg:<14}{x['t']:<10}{x['p']:>10.1f}%{x['base']:>12}{ut:>10}")

    sti = os.path.join(ROT, "sonder", "taalmodighet.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"),
                   "laget_tz": "Europe/Oslo",
                   "krav": {"k1": k1, "k2": k2, "k3": k3, "k4": k4, "k5": k5,
                            "bestaar": alle_ok},
                   "grupper": {k: {str(h): v[h] for h in HORISONTER}
                               for k, v in res.items()},
                   "episoder": [{"seg": e[0]["seg"], "fra": e[0]["t"], "til": e[-1]["t"],
                                 "mnd": len(e),
                                 "f24_median": (round(st.median([r["f24"] for r in e
                                                if r.get("f24") is not None]), 1)
                                                if any(r.get("f24") is not None for r in e)
                                                else None)} for e in eps],
                   "naa": {s: {"t": x["t"], "p": round(x["p"], 1), "base": x["base"]}
                           for s, x in naa.items()}},
                  f, ensure_ascii=False, indent=1)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")


if __name__ == "__main__":
    main()
