# ---------------------------------------------------------------------------
# sonde_kjor_alu_hverdag: aluminiumshullene paa hverdager
#
# Frodes bestilling 15.12.2026: "Rett aluminiumshullene paa hverdager."
#
# PROBLEMET (funnet 15.12.2026): CME-aluminium (ALI=F hos Yahoo) har tynn
# handel om natten, og Yahoo lager ingen timesbar for en time uten handel.
# natt_per_dato() krever at sluttkursen er fra hoeyst tre timer foer 09:00
# (_naermeste, timer=3). I dag var siste bar foer 09:00 den som sluttet 03:00,
# saa dagen fikk ikke tall, og Hydro-fanen sa "Ingen ordre ... Kjoer samleren
# paa nytt". Siden 08.12 har signalet tall bare 2 av 6 dager. Signalkortet
# viste likevel et tall, fordi natt_saa_langt() bruker SISTE kurs i vinduet
# uansett alder. Kortet og ordren regnet altsaa ulikt.
#
# RETTINGEN SOM PROEVES: sluttkursen blir siste kurs INNE I vinduet (etter
# 17:00 og paa eller foer 09:00), uansett hvor gammel, akkurat som
# natt_saa_langt(). En time uten handel er en time uten ny pris, og siste
# handel er da beste kurs. Startkursen beholder tretimersgrensen, slik at
# mandagene fortsatt mangler (Frodes beslutning 07.12.2026: mandagsvinduet
# utvides ikke).
#
# TIDSREGLER (skillen tid-og-tidssoner, tidskontroll.py kjoert foerst):
#   Yahoo merker timesbaren med STARTEN; yahoo_timer_lang() merker den med
#   slutten via _slutt(). En bar som slutter 03:00 dekker 02:00 til 03:00.
#   Sluttkursen maa vaere merket paa eller foer 09:00 norsk tid, altsaa kjent
#   foer Oslo-auksjonen. Det sjekkes med assert for hver dag.
#   Vinduet er veggklokke Europe/Oslo via nattvindu(). Oslo-oekten er Yahoo
#   dagsbar NHY.OL, dato i norsk tid, bare ferdige oekter.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   K1  Antall dager med tall, gammel og ny utregning, per ukedag. Mandager
#       skal fortsatt ha 0 med ny utregning; ellers er rettingen feil.
#   K2  Rettingen innfoeres hvis regelen (grense 1,6, bare lange, kostnad
#       0,073 %) med NY utregning paa hele historikken har netto snitt per
#       handel minst +0,20 % og treffrate minst 55 %. Til sammenligning
#       registreringen: 31 handler, 61,3 %, +0,35 %. Bestaar den ikke, endres
#       ingenting, og Frode faar tallene.
#   K3  De gjenvunne dagene alene rapporteres: hvor mange, hvor gammel
#       sluttkursen var, og hvordan de lange handlene blant dem gikk. Ingen
#       krav, fordi de er faa.
#   K4  Handler etter regelens startdato 01.12.2026 som kommer til med ny
#       utregning, listes. De teller mot kravet paa 30 hvis rettingen innfoeres.
# ---------------------------------------------------------------------------

import datetime as dt
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dram_dashbord as D  # noqa: E402

UTC = dt.timezone.utc
GRENSE, KOST = 1.6, 0.073


def gammel(sortert, dag):
    st, sl = D.nattvindu(dag, 17, 9)
    a = D._naermeste(sortert, st.astimezone(UTC))
    b = D._naermeste(sortert, sl.astimezone(UTC))
    return None if not (a and b) else (100 * (b / a - 1), None)


def ny(sortert, dag):
    st, sl = D.nattvindu(dag, 17, 9)
    a = D._naermeste(sortert, st.astimezone(UTC))
    inne = [(t, v) for t, v in sortert if st.astimezone(UTC) < t <= sl.astimezone(UTC)]
    if not a or not inne:
        return None
    t, b = inne[-1]
    assert t <= sl.astimezone(UTC), "sluttkursen er etter 09:00"
    return 100 * (b / a - 1), (sl.astimezone(UTC) - t).total_seconds() / 3600


def regel(rader):
    lange = [r for r in rader if r["n"] >= GRENSE]
    if not lange:
        return "0 handler"
    netto = [r["okt"] - KOST for r in lange]
    treff = sum(1 for r in lange if r["okt"] > 0)
    h = len(lange)
    p = sum(math.comb(h, i) for i in range(treff, h + 1)) / 2 ** h
    return (f"{h} handler, treff {100 * treff / h:.1f} %, netto snitt {sum(netto) / h:+.2f} %, "
            f"sum {sum(netto):+.1f} %, p {p:.3f}")


def main():
    serie = D.yahoo_timer_lang("ALI=F")
    sortert = sorted(serie.items())
    naa = dt.datetime.now(D.OSLO)
    nhy, _ = D.ferdige(D.yahoo("NHY.OL"), naa)
    foerste = sortert[0][0].astimezone(D.OSLO).date() + dt.timedelta(days=1)
    dager = [r for r in nhy if r["dato"] >= foerste.isoformat()]
    print(f"ALI=F timesbarer {len(sortert)} fra {sortert[0][0].astimezone(D.OSLO):%d.%m.%Y}, "
          f"NHY-dager {len(dager)} fra {dager[0]['dato']} til {dager[-1]['dato']}")

    G, N, gjenvunnet = [], [], []
    per_ukedag = {}
    for r in dager:
        dag = dt.date.fromisoformat(r["dato"])
        okt = 100 * (r["lukk"] / r["aapen"] - 1)
        g, n = gammel(sortert, dag), ny(sortert, dag)
        u = per_ukedag.setdefault(dag.weekday(), [0, 0, 0])
        u[0] += 1
        if g:
            u[1] += 1
            G.append({"dato": r["dato"], "n": g[0], "okt": okt})
        if n:
            u[2] += 1
            N.append({"dato": r["dato"], "n": n[0], "okt": okt, "alder": n[1]})
            if not g:
                gjenvunnet.append(N[-1])

    navn = ["man", "tir", "ons", "tor", "fre"]
    print("\nK1 dager med tall per ukedag (Oslo-dager, gammel, ny):")
    for k in sorted(per_ukedag):
        print(f"   {navn[k]}: {per_ukedag[k][0]:3} dager, gammel {per_ukedag[k][1]:3}, ny {per_ukedag[k][2]:3}")
    endret = sum(1 for a in G for b in N if a["dato"] == b["dato"] and abs(a["n"] - b["n"]) > 1e-9)
    print(f"   dager der begge har tall men ulikt tall: {endret}")

    print("\nK2 regelen, grense 1,6, bare lange, kostnad 0,073 %:")
    print("   gammel utregning:", regel(G))
    print("   ny utregning:    ", regel(N))

    print(f"\nK3 gjenvunne dager: {len(gjenvunnet)}")
    if gjenvunnet:
        alder = sorted(x["alder"] for x in gjenvunnet)
        print(f"   sluttkursens alder ved 09:00: median {alder[len(alder) // 2]:.0f} t, "
              f"maks {alder[-1]:.0f} t")
        print("   regelen paa dem alene:", regel(gjenvunnet))
        aar = {}
        for x in gjenvunnet:
            aar[x["dato"][:7]] = aar.get(x["dato"][:7], 0) + 1
        print("   per maaned:", ", ".join(f"{k} {v}" for k, v in sorted(aar.items())[-8:]))

    print("\nK4 handler etter 01.12.2026 med ny utregning:")
    for x in N:
        if x["dato"] > "2026-12-01":
            ny_dag = x in gjenvunnet
            print(f"   {x['dato']}: natt {x['n']:+.2f} %, oekt {x['okt']:+.2f} %"
                  f"{'  (gjenvunnet)' if ny_dag else ''}{'  HANDEL' if x['n'] >= GRENSE else ''}")


if __name__ == "__main__":
    main()
