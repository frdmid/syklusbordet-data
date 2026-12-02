# ---------------------------------------------------------------------------
# sonde_kjor_hydro_begge: når slår begge Hydro-signalene ut samtidig, og hva
# gir de handlene mot dagene der bare ett av dem gjør det?
#
# Frodes spørsmål 02.12.2026: «Se på hvor ofte begge hydro signaler slår ut
# samtidig. Og hvordan de handlene leverer mot de som bare har signal fra lme
# eller shanghai.» Merk: det første signalet er CME-aluminium (ALI=F), ikke
# LME. LME finnes ikke gratis.
#
# TID (skrevet før kjøring, etter skillen tid-i-finans):
#   CME-aluminium: Yahoo timesbarer, merket med STARTEN hos kilden og
#     omregnet til slutten i samleren (_slutt()). Vinduet er 17:00 dagen før
#     til 09:00 norsk tid, med natt_per_dato() fra dram_dashbord.py.
#   Shanghai-aluminium: Sina dagsbarer, åpning til lukk. Vinduet er 14:00
#     dagen før til 08:00 norsk tid om vinteren og 15:00 til 09:00 om
#     sommeren (Kina stiller ikke klokka); mandag starter fredag. Bare ferdige
#     dagsbarer, med sina_natt() fra dram_dashbord.py.
#   Begge er ferdige senest 09:00 norsk tid, når Oslo åpner. Hydro kjøpes i
#   åpningsauksjonen 09:00 og selges i sluttauksjonen 16:25. Bare ferdige
#   økter, ikke dagens.
#   De to vinduene overlapper (17:00 til 08:00), så signalene henger sammen;
#   det er en del av det som måles.
#
# PERIODEN: dagene der begge finnes. CME-timesbarene hos Yahoo rekker bare
# rundt 730 dager tilbake, så perioden er fra juli 2024. Det er kort.
#
# HVA SOM MÅLES (skrevet før kjøring; dette er en beskrivelse, ikke en test
# av en regel, og ingenting registreres eller endres):
#   For hver handelsdag: CME utløst (|CME| >= 1,6) og Shanghai utløst
#   (|SHFE| >= 1,0). Fire grupper:
#     BEGGE, SAMME RETNING     begge utløst og peker samme vei
#     BEGGE, MOT HVERANDRE     begge utløst og peker hver sin vei
#     BARE CME                 bare CME utløst
#     BARE SHANGHAI            bare Shanghai utløst
#   For hver gruppe: antall, antall per år, treffrate, netto snitt og median
#   per handel etter 0,073 % (Nordnet Gold i Norden), t-verdi, og det samme
#   for bare lange handler (det Frode kan gjøre uten marginkonto). Retningen
#   er signalets egen: i BEGGE, SAMME RETNING er den felles; i BEGGE, MOT
#   HVERANDRE rapporteres utfallet både etter Shanghai og etter CME.
#   Er en gruppe under 15 handler, står det at den er for liten til å si noe.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import dram_dashbord as D  # noqa: E402

GRENSE_CME, GRENSE_SHFE, KOST, FOR_FAA = 1.6, 1.0, 0.073, 15


def stat(rader, retn_fn, bare_lange=False):
    br = []
    for r in rader:
        retn = retn_fn(r)
        if bare_lange and retn < 0:
            continue
        br.append(retn * r["okt"])
    if not br:
        return {"handler": 0}
    nt = [b - KOST for b in br]
    n = len(nt)
    snitt = sum(nt) / n
    sd = (sum((x - snitt) ** 2 for x in nt) / (n - 1)) ** 0.5 if n > 1 else 0
    return {"handler": n, "treff": round(100 * sum(b > 0 for b in br) / n, 1),
            "netto": round(snitt, 3), "median": round(sorted(nt)[n // 2], 3),
            "t": round(snitt / (sd / math.sqrt(n)), 2) if sd else None,
            "sum": round(sum(nt), 2)}


def linje(navn, s, aar):
    if not s["handler"]:
        return f"   {navn:34} ingen handler"
    liten = "  (for få til å si noe)" if s["handler"] < FOR_FAA else ""
    return (f"   {navn:34} {s['handler']:4} ({s['handler'] / aar:4.1f}/år)  treff {s['treff']:5.1f} %  "
            f"netto {s['netto']:+6.3f} %  median {s['median']:+6.3f} %  t {s['t'] if s['t'] is not None else float('nan'):+5.2f}"
            f"{liten}")


if __name__ == "__main__":
    naa = dt.datetime.now(D.OSLO)
    cme = D.natt_per_dato(D.yahoo_timer_lang("ALI=F"), 17, 9)
    shfe, *_ = D.sina_natt("AL0", naa, "2014-01-01")
    hydro = {r["dato"]: 100 * (r["lukk"] / r["aapen"] - 1)
             for r in D.ferdige(D.yahoo("NHY.OL"), naa)[0] if r["aapen"] and r["lukk"]}
    dager = sorted(set(cme) & set(shfe) & set(hydro))
    aar = (dt.date.fromisoformat(dager[-1]) - dt.date.fromisoformat(dager[0])).days / 365.25
    print("=" * 100)
    print("HYDRO: CME-ALUMINIUM OG SHANGHAI-ALUMINIUM, HVER FOR SEG OG SAMMEN")
    print("=" * 100)
    print(f"   {len(dager)} handelsdager med begge signalene og en ferdig Hydro-økt, "
          f"{dager[0]} til {dager[-1]} ({aar:.1f} år)")
    xs, ys = [cme[d] for d in dager], [shfe[d] for d in dager]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    korr = (sum((a - mx) * (b - my) for a, b in zip(xs, ys))
            / math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys)))
    print(f"   Korrelasjon mellom de to nattbevegelsene: {korr:+.3f}")

    grupper = {"begge_samme": [], "begge_mot": [], "bare_cme": [], "bare_shfe": [], "ingen": []}
    for d in dager:
        c, s = abs(cme[d]) >= GRENSE_CME, abs(shfe[d]) >= GRENSE_SHFE
        r = {"dato": d, "cme": cme[d], "shfe": shfe[d], "okt": hydro[d]}
        if c and s:
            grupper["begge_samme" if (cme[d] > 0) == (shfe[d] > 0) else "begge_mot"].append(r)
        elif c:
            grupper["bare_cme"].append(r)
        elif s:
            grupper["bare_shfe"].append(r)
        else:
            grupper["ingen"].append(r)
    n_cme = len(grupper["begge_samme"]) + len(grupper["begge_mot"]) + len(grupper["bare_cme"])
    n_shfe = len(grupper["begge_samme"]) + len(grupper["begge_mot"]) + len(grupper["bare_shfe"])
    print(f"\n1. HVOR OFTE")
    print(f"   CME utløst {n_cme} dager ({n_cme / aar:.1f}/år), Shanghai utløst {n_shfe} dager "
          f"({n_shfe / aar:.1f}/år)")
    print(f"   Begge samme dag: {len(grupper['begge_samme']) + len(grupper['begge_mot'])}, "
          f"av dem {len(grupper['begge_samme'])} i samme retning og {len(grupper['begge_mot'])} "
          f"mot hverandre")
    if n_cme:
        print(f"   Når CME slår ut, slår Shanghai også ut i "
              f"{100 * (len(grupper['begge_samme']) + len(grupper['begge_mot'])) / n_cme:.0f} % av dagene")
    if n_shfe:
        print(f"   Når Shanghai slår ut, slår CME også ut i "
              f"{100 * (len(grupper['begge_samme']) + len(grupper['begge_mot'])) / n_shfe:.0f} % av dagene")

    sgn = lambda x: 1 if x > 0 else -1  # noqa: E731
    res = {}
    print(f"\n2. HVA HANDLENE GA (Hydro 09:00 til 16:25, netto etter {KOST} %)")
    print("   Begge retninger:")
    for navn, key, fn in (("Begge, samme retning", "begge_samme", lambda r: sgn(r["shfe"])),
                          ("Bare CME", "bare_cme", lambda r: sgn(r["cme"])),
                          ("Bare Shanghai", "bare_shfe", lambda r: sgn(r["shfe"])),
                          ("Begge, mot hverandre, fulgt Shanghai", "begge_mot", lambda r: sgn(r["shfe"])),
                          ("Begge, mot hverandre, fulgt CME", "begge_mot", lambda r: sgn(r["cme"]))):
        s = stat(grupper[key], fn)
        res[navn] = {"alle": s, "lange": stat(grupper[key], fn, True)}
        print(linje(navn, s, aar))
    print("   Bare lange handler:")
    for navn in res:
        print(linje(navn, res[navn]["lange"], aar))
    print("   Til sammenligning, hver regel alene slik den står på bordet:")
    alle_cme = grupper["begge_samme"] + grupper["begge_mot"] + grupper["bare_cme"]
    alle_shfe = grupper["begge_samme"] + grupper["begge_mot"] + grupper["bare_shfe"]
    for navn, rader, fn in (("CME-regelen (alle dens dager)", alle_cme, lambda r: sgn(r["cme"])),
                            ("Shanghai-regelen (alle dens dager)", alle_shfe, lambda r: sgn(r["shfe"]))):
        res[navn] = {"alle": stat(rader, fn), "lange": stat(rader, fn, True)}
        print(linje(navn, res[navn]["alle"], aar) + "   | lange: " +
              f"{res[navn]['lange']['handler']} hdl, {res[navn]['lange'].get('netto', 0):+.3f} %")
    print("\n   Dagene der begge slo ut i samme retning:")
    for r in grupper["begge_samme"]:
        print(f"   {r['dato']}  CME {r['cme']:+5.2f} %  Shanghai {r['shfe']:+5.2f} %  "
              f"Hydro {r['okt']:+5.2f} %  netto {sgn(r['shfe']) * r['okt'] - KOST:+5.2f} %")

    ut = {"laget": naa.strftime("%Y-%m-%d %H:%M"), "dager": len(dager), "fra": dager[0],
          "til": dager[-1], "aar": round(aar, 2), "korr_signalene": round(korr, 3),
          "antall": {k: len(v) for k, v in grupper.items()}, "resultat": res,
          "begge_samme_dager": grupper["begge_samme"]}
    sti = os.path.join(ROT, "sonder", "hydro_begge.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
