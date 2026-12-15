# ---------------------------------------------------------------------------
# sonde_kjor_23x5_etterkontroll: to kontroller skrevet ETTER at
# sonde_kjor_23x5.py var kjoert 15.12.2026 13:40. De er ikke kriterier, bare
# forklaring av resultatet, og endrer ingen dom i hovedsonden.
#
# Hvorfor: dag for dag viste at nesten alle treffene i vindu A og B baeres av
# EN dag, fredag 11.12.2026: natten foer falt SP500-perpen 1,80 prosent og
# Brent-perpen 3,65 prosent (vindu A), og Oslo fortsatte ned gjennom oekten
# (Equinor -4,90, TGS -5,50, DNB -2,26).
#   1) Korrelasjonen i hver treffcelle UTEN 11.12, altsaa paa fem dager.
#   2) Er det et moenster FOER 23/5 at Oslo fortsetter i oekten etter en stor
#      natt? Alle netter foer 05.12.2026 der signalet i vindu A var minst 2,0
#      prosent (Brent, XLE) eller 1,0 prosent (SP500) i absoluttverdi.
#      Fortegnsjustert oekt: oekten ganget med fortegnet paa signalet, saa et
#      positivt tall betyr at Oslo fortsatte i samme retning. Tidsreglene er
#      de samme som i hovedsonden, og funksjonene er gjenbrukt derfra.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sonde_kjor_23x5 import perp, oslo, signal, korr, ROT  # noqa: E402

FRA_11 = "2026-12-11"
GRENSER = {"BRENTOIL": 2.0, "XLE": 2.0, "SP500": 1.0}
PAPIRER = ["EQNR", "AKRBP", "VAR", "TGS", "DNB", "NHY", "FRO"]


def main():
    d = json.load(open(os.path.join(ROT, "sonder", "sonde_23x5.json"), encoding="utf-8"))
    print("1) Treffcellene uten fredag 11.12 (fem dager):")
    for c in d["celler"]:
        if c.get("mangler") or not c["treff"]:
            continue
        e = [x for x in c["etter"] if x["dato"] != FRA_11]
        r5 = korr([x["signal_pst"] for x in e], [x["okt_pst"] for x in e])
        print(f"   {c['maal']:6} {c['signal']:9} {c['vindu']}  r seks dager {c['r_etter']:+.2f}  "
              f"uten 11.12 {'  -  ' if r5 is None else f'{r5:+.2f}'}")

    print("\n2) Store netter FOER 23/5 (vindu A, til og med 04.12.2026):")
    P = {s: perp(s) for s in GRENSER}
    for m in PAPIRER:
        serie = oslo(m)
        for s, g in GRENSER.items():
            ut = []
            for i in range(1, len(serie)):
                (p, _, plukk), (dag, aap, lukk) = serie[i - 1], serie[i]
                if dag >= dt.date(2026, 12, 5):
                    break
                x = signal(P[s], p, dag, "A")
                if x is None or abs(100 * x) < g:
                    continue
                ut.append(math.copysign(1, x) * 100 * math.log(lukk / aap))
            if not ut:
                print(f"   {m:6} {s:9} ingen netter over {g} %")
                continue
            n = len(ut)
            snitt = sum(ut) / n
            sd = math.sqrt(sum((u - snitt) ** 2 for u in ut) / (n - 1)) if n > 1 else float("nan")
            t = snitt / (sd / math.sqrt(n)) if n > 1 and sd > 0 else float("nan")
            samme = sum(1 for u in ut if u > 0)
            print(f"   {m:6} {s:9} over {g} %: {n:3} netter, fortsatte {samme:3}, "
                  f"snitt fortegnsjustert oekt {snitt:+.2f} %, t {t:+.2f}")


if __name__ == "__main__":
    main()
