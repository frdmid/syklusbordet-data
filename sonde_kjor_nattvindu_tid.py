# ---------------------------------------------------------------------------
# sonde_kjor_nattvindu_tid: er nattvinduet maalt til 09:00 eller til 10:00?
#
# Funnet 02.12.2026 av Claude Code (skyoekten som eier Nattsignaler), under
# arbeidet med det brede soeket etter nattsignaler paa Oslo Boers.
#
# BAKGRUNN: baade Hyperliquid og Yahoo merker en timesbar med tidspunktet
# den AAPNER. Baren merket 08:00 UTC har sluttkurs 08:59:59 UTC. Kontrollert
# 02.12.2026: Hyperliquid oppgir selv t (start) og T (slutt) i hver bar, og
# for CL=F hos Yahoo er sluttkursen i timesbaren merket 08:00 lik sluttkursen
# i siste femminuttersbar foer 09:00 UTC.
#
# `natt_per_dato()` i dram_dashbord.py velger siste bar merket paa eller foer
# 09:00 norsk tid, altsaa baren som AAPNER 09:00 og har sluttkurs 10:00. Og
# vinduets start blir sluttkursen 23:00 og ikke 22:00. Vinduet som er maalt
# er dermed 23:00 til 10:00 (perpen) og 18:00 til 10:00 (aluminium), og den
# siste timen ligger INNE i oekten som handelen gjoer. Det er innsyn i
# fasiten: perpens bevegelse 09:00 til 10:00 og papirets bevegelse i samme
# time henger sammen, og regelen faar kreditt for det.
# Samme feil ser ut til aa ligge i sondene som fant reglene
# (sonde_kjor_dram_oslo.py, sonde_kjor_hydro_alu.py, sonde_kjor_leadlag_raavare.py
# og flere), og i telleverket, som bruker natt_per_dato() paa de nye handlene.
# Den levende avlesningen kl. 08:45 og 08:55 har den IKKE: der er siste bar
# ufullstendig, og sluttkursen er kursen i oeyeblikket.
#
# HVA SONDEN GJOER: maaler de fire registrerte reglene paa samme dager med
#   GAMMEL  vinduet slik natt_per_dato() regner det i dag
#   RIKTIG  samme funksjon, men hver bar merket med sluttidspunktet sitt
# Grense, kostnad, papir og dager er de samme. Bare tidsstempelet endres.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   Dette er en rettelse av en maaling, ikke en test av en hypotese, saa
#   ingenting forkastes automatisk. Men for hver regel staar det i svaret:
#   R1  om korrelasjonen faller med mer enn en tredel
#   R2  om netto snitt per handel faller under halvparten av det gamle
#   R3  om treffraten faller under 55 prosent
#   Treffer en regel to eller flere av R1 til R3, staar det i svaret at
#   grunnlaget for regelen i hovedsak var den ekstra timen.
#   Reglene og bordet endres IKKE av denne sonden. Det er Frodes valg.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import math
import os
import sys

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import dram_dashbord as D  # noqa: E402


def dagsbarer(sym):
    d = D._hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
                f"?range=5y&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    idag = dt.datetime.now(D.OSLO).date().isoformat()
    ut = {}
    for i, ts in enumerate(d["timestamp"]):
        o, c = q["open"][i], q["close"][i]
        if not o or not c:
            continue
        dato = dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat()
        if dato >= idag:
            continue
        ut[dato] = 100 * (c / o - 1)
    return ut


def korr(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx and syy else float("nan")


def maal(natt, okt, grense, kost):
    felles = sorted(set(natt) & set(okt))
    x = [natt[d] for d in felles]
    y = [okt[d] for d in felles]
    h = [(natt[d], okt[d]) for d in felles if abs(natt[d]) >= grense]
    br = [(1 if n > 0 else -1) * o for n, o in h]
    lange = [o for n, o in h if n > 0]
    nt = [b - kost for b in br]
    sd = (sum((v - sum(nt) / len(nt)) ** 2 for v in nt) / (len(nt) - 1)) ** 0.5 if len(nt) > 2 else 0
    return {"dager": len(felles), "korr": round(korr(x, y), 3), "handler": len(h),
            "treff": round(100 * sum(b > 0 for b in br) / len(br), 1) if br else None,
            "netto": round(sum(nt) / len(nt), 3) if nt else None,
            "t": round((sum(nt) / len(nt)) / (sd / len(nt) ** 0.5), 2) if sd else None,
            "lange": len(lange),
            "lange_netto": round(sum(o - kost for o in lange) / len(lange), 3) if lange else None}


if __name__ == "__main__":
    print("=" * 92)
    print("NATTVINDUET: GAMMELT TIDSSTEMPEL (bar merket med start) MOT RIKTIG (bar merket med slutt)")
    print("=" * 92)
    serier = {}
    for sig in D.SIGNALER:
        c1 = D.candles("1h") if sig["kilde_type"] == "hl" else D.yahoo_timer_lang(sig["marked"])
        riktig = {t + dt.timedelta(hours=1): v for t, v in c1.items()}
        serier[sig["id"]] = (sig, D.natt_per_dato(c1, sig["ut_t"], sig["inn_t"]),
                             D.natt_per_dato(riktig, sig["ut_t"], sig["inn_t"]))
        print(f"   {sig['navn']}: {len(c1)} timesbarer fra "
              f"{min(c1).astimezone(D.OSLO):%d.%m.%Y}")

    ut = {"laget": dt.datetime.now(D.OSLO).strftime("%Y-%m-%d %H:%M"), "regler": []}
    for r in D.REGLER:
        sig, gammel, riktig = serier[r["signal"]]
        okt = dagsbarer(r["papir"])
        # Samme dager i begge, saa forskjellen bare er tidsstempelet.
        felles = set(gammel) & set(riktig) & set(okt)
        g = maal({d: gammel[d] for d in felles}, okt, sig["grense_pst"], r["maalt_med_kost_pst"])
        k = maal({d: riktig[d] for d in felles}, okt, sig["grense_pst"], r["maalt_med_kost_pst"])
        # Hvor mye flytter den ekstra timen seg? Det er det som lekker.
        diff = [gammel[d] - riktig[d] for d in felles]
        r1 = (k["korr"] < g["korr"] * 2 / 3)
        r2 = (k["netto"] is None or g["netto"] is None or k["netto"] < g["netto"] / 2)
        r3 = (k["treff"] is None or k["treff"] < 55)
        print(f"\n{r['papir']} ({sig['navn']}, grense {sig['grense_pst']} %, "
              f"kost {r['maalt_med_kost_pst']} %), {len(felles)} felles dager")
        print(f"   {'':8} {'korr':>7} {'handler':>8} {'treff':>7} {'netto':>8} {'t':>6} "
              f"{'lange':>6} {'netto lange':>12}")
        for navn, m in (("gammel", g), ("riktig", k)):
            print(f"   {navn:8} {m['korr']:+7.3f} {m['handler']:8} "
                  f"{(m['treff'] or 0):6.1f} % {(m['netto'] or 0):+7.3f} % {(m['t'] or 0):+6.2f} "
                  f"{m['lange']:6} {(m['lange_netto'] or 0):+11.3f} %")
        print(f"   R1 korrelasjonen faller over en tredel: {'JA' if r1 else 'nei'}   "
              f"R2 netto under halvparten: {'JA' if r2 else 'nei'}   "
              f"R3 treff under 55 %: {'JA' if r3 else 'nei'}")
        if r1 + r2 + r3 >= 2:
            print("   -> grunnlaget for regelen var i hovedsak den ekstra timen")
        ut["regler"].append({"papir": r["papir"], "signal": sig["id"], "dager": len(felles),
                             "gammel": g, "riktig": k, "r1": r1, "r2": r2, "r3": r3,
                             "ekstra_time_sd": round((sum(v * v for v in diff) / len(diff)) ** 0.5, 3)})

    sti = os.path.join(ROT, "sonder", "nattvindu_tid.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ut, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
