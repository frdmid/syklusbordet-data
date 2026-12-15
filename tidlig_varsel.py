# ---------------------------------------------------------------------------
# tidlig_varsel: hvor langt har nattsignalene kommet kl. 07:30?
#
# Frodes bestilling 02.12.2026: en e-post 07:30 hverdager, slik at han vet om
# han maa foelge med foer boersene aapner 09:00. Kjoeres av skyrutinen
# «Nattsignaler: tidlig varsel 07:30», ikke paa PCen, som er av til 08-09.
#
# Skriptet LESER bare. Det skriver ikke til databasen, ikke til repoet, og
# publiserer ingenting. Det regner signalene med de samme funksjonene som
# samleren (dram_dashbord.py), saa tallene er de samme som bordet viser.
#
# Vinduene er IKKE ferdige kl. 07:30. Perpvinduet lukkes 09:00, og det
# samme gjoer aluminiumsvinduet. Varselet sier bare hvor langt bevegelsen
# har kommet, og hvor langt det er igjen til grensen.
#
# KLASSENE, satt foer foerste kjoering:
#   OVER GRENSEN  bevegelsen er alt paa eller over grensen, i en av retningene
#   NAER GRENSEN  bevegelsen har kommet minst to tredeler av veien til
#                 grensen: 2,0 % for perpen (grense 3,0) og 1,07 % for
#                 aluminium (grense 1,6). Andelen og ikke et fast antall
#                 prosentpoeng, fordi grensene er ulike: et fast baand paa
#                 1,0 ville sagt «naer» for aluminium allerede ved 0,6 %,
#                 og varselet ville ropt ulv de fleste morgener.
#   LANGT UNNA    alt annet
# Shanghai-aluminium kom til 02.12.2026 med grense 1,0, altsaa naer fra
# 0,67 %. Kl. 07:30 er dagoekten i Shanghai i gang om vinteren (ferdig 08:00)
# og om sommeren (ferdig 09:00).
#
# Bare standardbiblioteket, som samleren.
# ---------------------------------------------------------------------------

import datetime as dt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dram_dashbord as D  # noqa: E402

NAER_ANDEL = 2 / 3


def tall(x, d=2, fortegn=True):
    s = f"{x:+.{d}f}" if fortegn else f"{x:.{d}f}"
    return s.replace(".", ",").replace("-", "−")


def les(s, naa):
    if s["kilde_type"] == "sina":
        # Shanghai (fra 02.12.2026): dagoekten gaar til 08:00 norsk vintertid
        # og 09:00 sommertid. Kursen er sanntidskursen, saa "siste kurs" er naa.
        _, n, start, slutt, ferdig = D.sina_natt(s["sina"], naa, s.get("fra", "2014-01-01"))
        return n, start, slutt, (naa if n is not None and not ferdig else slutt)
    if s["kilde_type"] == "hl":
        kilde = D.candles("1h", s["marked"])
    else:
        kilde = D.yahoo_timer_lang(s["marked"], "5d")
    n, start, slutt = D.natt_saa_langt(kilde, naa, s["ut_t"], s["inn_t"])
    i_vindu = [t for t in kilde if start.astimezone(dt.timezone.utc) <= t <= naa]
    sist = max(i_vindu).astimezone(D.OSLO) if i_vindu else None
    return n, start, slutt, sist


def klasse(n, grense):
    if n is None:
        return "MANGLER"
    if abs(n) >= grense:
        return "OVER GRENSEN"
    if abs(n) >= NAER_ANDEL * grense:
        return "NÆR GRENSEN"
    return "LANGT UNNA"


def main():
    naa = dt.datetime.now(D.OSLO)
    linjer, overskrift = [], []
    for s in D.SIGNALER:
        papirer = ", ".join(f"{r['fane']} ({r['papir']})" if r.get("fane") and r["fane"] != r["papir"]
                            else r["papir"] for r in D.REGLER if r["signal"] == s["id"])
        try:
            n, start, slutt, sist = les(s, naa)
        except Exception as e:  # en kilde som svarer daarlig skal ikke stoppe den andre
            linjer += [f"{s['navn']} ({s['marked']}): KILDEN SVARTE IKKE ({e}).",
                       f"   Styrer {papirer}.", ""]
            overskrift.append(f"{s['navn']} mangler")
            continue
        k = klasse(n, s["grense_pst"])
        g = tall(s["grense_pst"], 1, False)
        if n is None:
            linjer += [f"{s['navn']} ({s['marked']}): MANGLER tall for vinduet "
                       f"fra {start:%H:%M}.", f"   Styrer {papirer}.", ""]
            overskrift.append(f"{s['navn']} mangler")
            continue
        igjen = max(0.0, s["grense_pst"] - abs(n))
        retning = "opp" if n > 0 else "ned"
        linjer.append(f"{s['navn']} ({s['marked']}): {tall(n)} % siden "
                      f"{start:%d.%m %H:%M}.  {k}")
        if k == "OVER GRENSEN":
            linjer.append(f"   Grensen er {g} %, og bevegelsen er alt over den, "
                          f"retning {retning}. Vinduet lukkes {slutt:%H:%M}, "
                          f"så den kan krysse tilbake.")
        else:
            linjer.append(f"   Grensen er {g} %. Det mangler {tall(igjen, 2, False)} "
                          f"prosentpoeng i retning {retning} før den utløses. "
                          f"Vinduet lukkes {slutt:%H:%M}.")
        linjer.append(f"   Siste kurs i kilden: {sist:%H:%M}." if sist else
                      "   Ingen kurs i vinduet ennå.")
        linjer += [f"   Styrer {papirer}.", ""]
        if k != "LANGT UNNA":
            overskrift.append(f"{s['navn']} {k.lower()} ({tall(n)} %)")

    topp = ("Nattsignaler " + f"{naa:%H:%M}: " +
            ("; ".join(overskrift) if overskrift else "alle langt unna grensen"))
    print(topp)
    print()
    print("\n".join(linjer).rstrip())
    print()
    print("Tallene er ikke endelige. DRAM-perpen, CME-aluminium og Brent-perpen lukkes 09:00, Shanghai "
          "08:00 om vinteren og 09:00 om sommeren. Bordet får ferske tall fra "
          "morgenrutinen 08:45, og vakthunden sjekker 08:55.")


if __name__ == "__main__":
    main()
