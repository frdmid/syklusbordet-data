# ---------------------------------------------------------------------------
# sonde_kjor_datokontroll_regler: ligger regelens avkastning paa den dagen
# regelen sier, og i den oekten regelen faktisk kan handle?
#
# Frodes bestilling 25.12.2026: «Kontroller de andre reglene.» Bakgrunnen er
# feilen som ble funnet samme dag i utbyttefangsten: der laa hele kursfallet
# paa cum-dagen og ikke om natten i aarene 2021 til 2024, fordi utbyttedatoen
# var en dag for sein i begge kildene. Fire sonderunder maalte uten aa se det,
# fordi ingen av dem spurte HVOR I TID effekten laa.
#
# Dette er den samme kontrollen, oversatt til nattsignalene. Et nattsignal har
# ingen bevaringslov slik et utbytte har, saa spoersmaalet stilles i to deler:
#
#   DEL EN, HVOR LIGGER SAMVARIASJONEN I TID? Signalet maales mot fire
#   vinduer i papiret, og bare ett av dem kan regelen handle:
#     oekt_m1  forrige dags oekt, aapning til lukk. Ligger FOER signalvinduet
#              aapner (22:00 for perpen, 17:00 for aluminium), saa signalet
#              kan ikke forklare den. Samvariasjon her betyr at signalet og
#              papiret deler en felles drivkraft fra dagen foer, ikke at
#              signalet varsler noe.
#     gap      lukk forrige dag til AAPNING paa dagen. Dette er bevegelsen
#              regelen IKKE faar: kjoepet skjer i aapningen. Er samvariasjonen
#              stoerst her, er signalet brukt opp foer handelen begynner.
#     oekt_0   aapning til lukk paa dagen. DETTE ER HANDELEN.
#     oekt_p1  dagen etter. Samvariasjon her er i seg selv ikke feil, men hvis
#              den er like stor, er tidfestingen av regelen vilkaarlig.
#
#   DEL TO, PLACEBO-FORSKYVNING. Regelen maales i sin helhet, med terskel,
#   retning og kostnad, men handelsdagen flyttes til -2, -1, 0, +1 og +2
#   boersdager. Dag 0 er regelen slik den er registrert. Dag -1 og -2 er
#   umulige: der handles det foer signalet finnes. Gir de like mye, maaler
#   regelen noe annet enn den tror.
#
# TID (skillen tid-i-finans): timesbarene fra Hyperliquid og Yahoo er merket
# med tidspunktet baren AAPNER, og dram_dashbord.natt_per_dato haandterer det
# allerede, rettet 02.12.2026 av sonde_kjor_nattvindu_tid.py. Denne sonden
# bruker samme funksjon, saa vinduet er 22:00 til 09:00 (perp), 17:00 til
# 09:00 (aluminium og Brent) og sina_vindu() for Shanghai. Dagsbarene fra
# Yahoo er merket med AAPNINGEN, og datoen leses i Europe/Oslo, ikke i UTC.
# Ingen dag som paagaar tas med: siste dato droppes alltid.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   Dette er en kontroll av en maaling, ikke en test av en hypotese. Ingen
#   regel forkastes automatisk, og verken reglene eller bordet endres av
#   sonden. Men for hver regel svares det paa fire krav:
#   K1  Er |korrelasjonen| mot oekt_0 stoerst av de tre oektene
#       (oekt_m1, oekt_0, oekt_p1)? NEI er alvorlig: da ligger samvariasjonen
#       ikke i oekten regelen handler.
#   K2  Er |korrelasjonen| mot gap mindre enn 1,5 ganger den mot oekt_0?
#       NEI betyr at mesteparten av bevegelsen er tatt i aapningen, altsaa
#       foer regelen kan kjoepe. Regelen er da ikke gal, men den fanger en
#       liten rest av en stoerre bevegelse.
#   K3  Er netto per handel paa dag -1 under halvparten av dag 0?
#       NEI er alvorlig: da tjener en umulig handel like mye.
#   K4  Er treffraten paa dag 0 hoeyest av de fem forskyvningene?
#   En regel som feiler K1 eller K3 meldes som FEILDATERT. En regel som bare
#   feiler K2 meldes som at effekten i hovedsak ligger i aapningen. En regel
#   som bare feiler K4 meldes som svakt tidfestet.
#   STYRKEN RAPPORTERES SAERSKILT: med under 60 handler paa dag 0 kan ingen
#   av kravene avgjoere noe, og regelen meldes som FOR FAA HANDLER. Bare
#   hydro_shfe har nok handler til at kravene betyr noe.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import dram_dashbord as D  # noqa: E402

SKIFT = (-2, -1, 0, 1, 2)
MIN_HANDLER = 60


def dagsbarer(sym, fra="2013-01-01"):
    """{dato: (aapning, lukk)} og datoene i rekkefoelge. Raa kurser.

    period1, ikke range=max: Yahoo gir maanedsbarer for range=max med 1d.
    Datoen leses i Europe/Oslo, ikke i UTC, slik skillen krever. Dagen i dag
    droppes: oekten kan paagaa, og lukk er da kursen akkurat naa.
    """
    p1 = int(dt.datetime.fromisoformat(fra).replace(tzinfo=dt.timezone.utc).timestamp())
    p2 = int(dt.datetime.now(dt.timezone.utc).timestamp())
    d = D._hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                f"?period1={p1}&period2={p2}&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    idag = dt.datetime.now(D.OSLO).date()
    ut = {}
    for i, ts in enumerate(d["timestamp"]):
        o, c = q["open"][i], q["close"][i]
        if not o or not c or o <= 0 or c <= 0:
            continue
        dato = dt.datetime.fromtimestamp(ts, dt.timezone.utc).astimezone(D.OSLO).date()
        if dato >= idag:
            continue
        ut[dato.isoformat()] = (float(o), float(c))
    return ut, sorted(ut)


def korr(x, y):
    n = len(x)
    if n < 3:
        return float("nan")
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else float("nan")


def vinduer(barer, datoer, dato):
    """De fire vinduene rundt `dato`, i prosent. None der data mangler."""
    try:
        i = datoer.index(dato)
    except ValueError:
        return None
    ut = {}
    o0, c0 = barer[datoer[i]]
    ut["oekt_0"] = 100 * (c0 / o0 - 1)
    if i >= 1:
        o1, c1 = barer[datoer[i - 1]]
        ut["oekt_m1"] = 100 * (c1 / o1 - 1)
        ut["gap"] = 100 * (o0 / c1 - 1)
    if i + 1 < len(datoer):
        o2, c2 = barer[datoer[i + 1]]
        ut["oekt_p1"] = 100 * (c2 / o2 - 1)
    return ut


def handel_ved_skift(natt, barer, datoer, skift, grense, kost):
    """Regelen i sin helhet, men handelen flyttet `skift` boersdager."""
    br = []
    for dato, n in natt.items():
        if abs(n) < grense:
            continue
        try:
            i = datoer.index(dato) + skift
        except ValueError:
            continue
        if not (0 <= i < len(datoer)):
            continue
        o, c = barer[datoer[i]]
        br.append((1 if n > 0 else -1) * 100 * (c / o - 1) - kost)
    if not br:
        return {"handler": 0, "treff": None, "netto": None, "t": None}
    m = sum(br) / len(br)
    sd = (sum((v - m) ** 2 for v in br) / (len(br) - 1)) ** 0.5 if len(br) > 2 else 0
    return {"handler": len(br), "treff": round(100 * sum(b > 0 for b in br) / len(br), 1),
            "netto": round(m, 3), "t": round(m / (sd / len(br) ** 0.5), 2) if sd else None}


def main():
    print("=" * 94)
    print("DATOKONTROLL AV DE SEKS REGLENE: ligger avkastningen der regelen sier?")
    print("=" * 94)
    naa = dt.datetime.now(dt.timezone.utc)
    serier = {}
    for sig in D.SIGNALER:
        try:
            if sig["kilde_type"] == "sina":
                per = D.sina_natt(sig["sina"], naa, fra=sig.get("fra", "2014-01-01"))[0]
            else:
                c1 = (D.candles("1h") if sig["kilde_type"] == "hl"
                      else D.yahoo_timer_lang(sig["marked"]))
                per = D.natt_per_dato(c1, sig["ut_t"], sig["inn_t"])
            serier[sig["id"]] = per
            print(f"   {sig['navn']:22} {len(per):5} dager, fra {min(per)}")
        except Exception as e:
            print(f"   {sig['navn']:22} KILDEN SVARTE IKKE: {type(e).__name__} {e}")
            serier[sig["id"]] = {}

    ut = {"laget": dt.datetime.now(D.OSLO).strftime("%Y-%m-%d %H:%M"),
          "om": "Datokontroll etter utbyttefeilen 25.12.2026", "regler": []}

    for r in D.REGLER:
        sig = next(s for s in D.SIGNALER if s["id"] == r["signal"])
        natt = serier.get(r["signal"]) or {}
        if not natt:
            continue
        barer, datoer = dagsbarer(r["papir"], fra=sig.get("fra", "2013-01-01"))
        grense, kost = sig["grense_pst"], r["maalt_med_kost_pst"]

        # DEL EN: hvor ligger samvariasjonen?
        par = {k: ([], []) for k in ("oekt_m1", "gap", "oekt_0", "oekt_p1")}
        for dato, n in natt.items():
            v = vinduer(barer, datoer, dato)
            if not v:
                continue
            for k, (xs, ys) in par.items():
                if k in v:
                    xs.append(n)
                    ys.append(v[k])
        kk = {k: korr(xs, ys) for k, (xs, ys) in par.items()}
        felles = len(par["oekt_0"][0])

        # DEL TO: placebo-forskyvning
        sk = {s: handel_ved_skift(natt, barer, datoer, s, grense, kost) for s in SKIFT}

        n0 = sk[0]
        faa = (n0["handler"] or 0) < MIN_HANDLER
        o = {k: abs(kk[k]) for k in kk if kk[k] == kk[k]}
        k1 = o.get("oekt_0", 0) >= max(o.get("oekt_m1", 0), o.get("oekt_p1", 0))
        k2 = o.get("gap", 0) < 1.5 * o.get("oekt_0", 1e-9)
        nm1, nn0 = sk[-1]["netto"], n0["netto"]
        k3 = (nn0 is None or nm1 is None or nn0 <= 0 or nm1 < nn0 / 2)
        tr = [sk[s]["treff"] for s in SKIFT if sk[s]["treff"] is not None]
        k4 = n0["treff"] is not None and tr and n0["treff"] >= max(tr)

        print(f"\n{'=' * 94}\n{r['papir']} ({sig['navn']}, grense {grense} %, kost {kost} %), "
              f"{felles} felles dager, {n0['handler']} handler paa dag 0")
        print(f"   DEL EN, korrelasjon mot signalet:")
        for k, nav in (("oekt_m1", "forrige dags oekt (umulig)"), ("gap", "gapet (utenfor regelen)"),
                       ("oekt_0", "OEKTEN REGELEN HANDLER"), ("oekt_p1", "dagen etter")):
            v = kk.get(k, float("nan"))
            print(f"      {nav:30} {v:+7.3f}" + ("   <-- stoerst" if o and
                  abs(v) == max(o.values()) else ""))
        print(f"   DEL TO, handelsdagen flyttet:")
        print(f"      {'skift':>7} {'handler':>8} {'treff':>8} {'netto':>9} {'t':>7}")
        for s in SKIFT:
            m = sk[s]
            merk = "   <-- regelen" if s == 0 else ("   umulig" if s < 0 else "")
            print(f"      {s:>+7} {m['handler']:>8} "
                  f"{(m['treff'] if m['treff'] is not None else float('nan')):>7.1f} % "
                  f"{(m['netto'] if m['netto'] is not None else float('nan')):>+8.3f} % "
                  f"{(m['t'] if m['t'] is not None else float('nan')):>+7.2f}{merk}")
        print(f"   K1 oekten er stoerst: {'ja' if k1 else 'NEI'}    "
              f"K2 gapet under 1,5x: {'ja' if k2 else 'NEI'}    "
              f"K3 dag -1 under halve: {'ja' if k3 else 'NEI'}    "
              f"K4 treff hoeyest paa dag 0: {'ja' if k4 else 'NEI'}")
        if faa:
            dom = f"FOR FAA HANDLER ({n0['handler']} av {MIN_HANDLER}), kravene avgjoer ingenting"
        elif not k1 or not k3:
            dom = "FEILDATERT: avkastningen ligger ikke der regelen sier"
        elif not k2:
            dom = "Effekten ligger i hovedsak i AAPNINGEN, ikke i oekten regelen handler"
        elif not k4:
            dom = "Svakt tidfestet: en forskjoevet dag treffer like ofte"
        else:
            dom = "Bestaar: avkastningen ligger i oekten regelen handler, paa riktig dag"
        print(f"   -> {dom}")
        ut["regler"].append({"id": r["id"], "papir": r["papir"], "signal": sig["id"],
                             "dager": felles, "korr": {k: (round(v, 3) if v == v else None)
                                                       for k, v in kk.items()},
                             "skift": {str(s): sk[s] for s in SKIFT},
                             "k1": k1, "k2": k2, "k3": k3, "k4": k4,
                             "for_faa": faa, "dom": dom})

    sti = os.path.join(ROT, "sonder", "datokontroll_regler.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1)
    print(f"\n{'=' * 94}\nLagret {os.path.relpath(sti, ROT)}")


if __name__ == "__main__":
    main()
