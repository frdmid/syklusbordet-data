# ---------------------------------------------------------------------------
# sonde_kjor_simulering_200k: hva om Frode hadde hatt bordet fra januar 2018?
#
# Frodes spoersmaal 09.12.2026: "Kan vi simulere at jeg hadde hatt dette
# dashbordet fra januar 2018 og jeg hadde kjoept paa alle signaler (bare
# foerste signal) og solgt etter 24 mnd. Hvert kjoep paa NOK 200000. Hva
# ville totalt gevinst vaert i dag og hva er CAGR."
#
# DETTE ER EN SIMULERING, IKKE EN TEST. Ingen regel registreres eller
# endres. Tallene er i utvalget, og skjevhetene under trekker alle i bordets
# favoer.
#
# FORUTSETNINGENE, satt foer kjoering:
#   SIGNAL     Championens bunnsone, raa A og detrendet A begge minst 80, slik
#              den staar i bordets maanedsserie per segment (dashbord/data.json).
#              Skaarene er regnet punkt-i-tid, saa ingen maaned ser fremover.
#              Observasjonssegmentene (laks, oljeservice, gullgruver) har ikke
#              flagg og er ute, som i bordets egen papirportefoelje.
#   BARE FOERSTE SIGNAL: en ny episode krever mer enn 12 maaneder siden forrige
#              flaggmaaned (Championens regel, kontekst_handel._episoder).
#   INNGANG    to varianter, begge rapporteres:
#                REALISTISK: utgangen av maaneden ETTER flaggmaaneden. Prisen for
#                  maaned t er et maanedssnitt som publiseres tidlig i t+1, saa
#                  det er det tidligste flagget kunne vaert sett og handlet.
#                BORDETS: utgangen av flaggmaaneden, slik papirportefoeljen paa
#                  bordet regner. Den ser omtrent en uke frem.
#   BELOEP     200 000 kroner per signal, fordelt likt paa segmentets kjoepbare
#              papirer (ikke de omvendte) som hadde kurs ved inngang.
#   UTGANG     24 maaneder etter inngang. Posisjoner som fortsatt er aapne,
#              verdsettes til siste kurs i dag.
#   AVKASTNING utbyttejustert (Yahoo adjclose), regnet om til kroner.
#   KOSTNAD    0,25 prosent per side, altsaa 0,5 prosent tur og retur: kurtasje
#              og valutapaaslag samlet, et grovt anslag for Nordnet.
#   CAGR       (1) pengevektet aarlig avkastning (XIRR) paa de faktiske
#              kontantstroemmene, som er det riktige maalet naar pengene settes
#              inn til ulike tider; (2) samme kontantstroemmer i MSCI World
#              (IWDA.L) og OSEBX, til sammenligning; (3) median aarlig
#              avkastning per handel.
#
# SKJEVHETENE, som maa staa ved siden av tallene:
#   1. Papirene er valgt i september 2026, paa korrelasjon i 2016 til 2026.
#      Det er aa vite hvilke papirer som fulgte raavaren, og det hjelper.
#   2. Bunnsoneregelen ble testet paa 2011 til 2026 (p 0,014 over sju
#      klynger), saa 2018 til 2026 ligger inne i perioden den ble valgt paa.
#   3. 2020: mange segmenter flagget i koronakrakket og steg kraftig etterpaa.
#      Bordets egen portefoelje viser at medianen faller fra +60 til +33 prosent
#      uten 2020. Sonden rapporterer derfor ogsaa uten innganger i 2020.
# ---------------------------------------------------------------------------

import datetime as dt
import io
import json
import os
import sys

import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import kontekst_handel as kh  # noqa: E402  samme episoder, kurver og kurser som bordet

OSLO = ZoneInfo("Europe/Oslo")
FRA = pd.Period("2018-01", "M")
BELOP = 200_000
HOLD = 24
KOST_SIDE = 0.0025


def xirr(strommer):
    """strommer: liste av (dato, beloep). Pengevektet aarlig avkastning."""
    d0 = min(d for d, _ in strommer)
    t = np.array([(d - d0).days / 365.25 for d, _ in strommer])
    v = np.array([b for _, b in strommer], dtype=float)
    f = lambda r: np.sum(v / (1 + r) ** t)
    lo, hi = -0.99, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def dato(p, idag):
    """Siste dag i maaned p, men aldri etter i dag."""
    d = p.to_timestamp(how="end").date()
    return min(d, idag)


def simuler(segmenter, forsinkelse, uten_aar=None, note=print):
    idag = dt.datetime.now(OSLO).date()
    naa = pd.Period(idag.strftime("%Y-%m"), "M")
    world, osebx = kh._mnd(kh._yahoo(kh.WORLD)), kh._mnd(kh._yahoo(kh.OSEBX))
    handler = []
    for s in segmenter:
        if (s.get("scores") or {}).get("observasjon"):
            continue
        fl = [(pd.Period(r["t"], "M"), bool(r.get("flagg"))) for r in s.get("series") or []]
        pap = [i["ticker"] for i in s.get("instrumenter") or [] if i.get("handlbar") and not i.get("omvendt")]
        if not pap:
            continue
        starter = [t + forsinkelse for t in kh._episoder(fl)]
        starter = [t for t in starter if t >= FRA and t <= naa and (uten_aar is None or t.year != uten_aar)]
        if not starter:
            continue
        K = kh._kurv(pap, note)
        for t0 in starter:
            if t0 not in K.index:
                continue
            med = [c for c in K.columns if np.isfinite(K.loc[t0, c])]
            if not med:
                continue
            t1 = min(t0 + HOLD, naa)
            rel = float((K[med].loc[t1] / K[med].loc[t0]).mean())
            ut = BELOP * (1 - KOST_SIDE) * rel * (1 - KOST_SIDE)
            bw = float(world[t1] / world[t0]) if t0 in world.index and t1 in world.index else None
            bo = float(osebx[t1] / osebx[t0]) if t0 in osebx.index and t1 in osebx.index else None
            handler.append({"segment": s["id"], "navn": s.get("name"), "inngang": str(t0),
                            "utgang": str(t1), "aapen": t0 + HOLD > naa, "papirer": med,
                            "inn_dato": dato(t0, idag), "ut_dato": dato(t1, idag),
                            "verdi": ut, "gevinst": ut - BELOP,
                            "avk_pst": 100 * (ut / BELOP - 1),
                            "world_verdi": None if bw is None else BELOP * bw,
                            "osebx_verdi": None if bo is None else BELOP * bo})
    handler.sort(key=lambda h: (h["inngang"], h["segment"]))
    return handler


def oppsummer(handler, tittel):
    if not handler:
        print(f"\n{tittel}: ingen handler")
        return None
    inn = BELOP * len(handler)
    verdi = sum(h["verdi"] for h in handler)
    gev = verdi - inn
    st = [(h["inn_dato"], -BELOP) for h in handler] + [(h["ut_dato"], h["verdi"]) for h in handler]
    irr = xirr(st)
    w = [h for h in handler if h["world_verdi"] is not None]
    o = [h for h in handler if h["osebx_verdi"] is not None]
    irr_w = xirr([(h["inn_dato"], -BELOP) for h in w] + [(h["ut_dato"], h["world_verdi"]) for h in w]) if w else None
    irr_o = xirr([(h["inn_dato"], -BELOP) for h in o] + [(h["ut_dato"], h["osebx_verdi"]) for h in o]) if o else None
    per_aar = []
    for h in handler:
        aar = max((h["ut_dato"] - h["inn_dato"]).days / 365.25, 1 / 12)
        per_aar.append(100 * ((h["verdi"] / BELOP) ** (1 / aar) - 1))
    # Kapital bundet samtidig: hoeyeste antall aapne posisjoner i noen maaned.
    mnd = pd.period_range(min(pd.Period(h["inngang"], "M") for h in handler),
                          max(pd.Period(h["utgang"], "M") for h in handler), freq="M")
    samtidig = max(sum(1 for h in handler if pd.Period(h["inngang"], "M") <= m < pd.Period(h["utgang"], "M")
                       or (h["aapen"] and pd.Period(h["inngang"], "M") <= m)) for m in mnd)
    print(f"\n{tittel}")
    print("-" * 104)
    print(f"   {len(handler)} handler, {sum(h['aapen'] for h in handler)} fortsatt aapne")
    print(f"   satt inn {inn:>12,.0f} kr   verdi i dag {verdi:>12,.0f} kr   gevinst {gev:>+12,.0f} kr "
          f"({100 * gev / inn:+.1f} %)")
    print(f"   pengevektet aarlig avkastning (XIRR): {100 * irr:+.1f} %")
    if irr_w is not None:
        print(f"   samme kontantstroemmer i MSCI World: {100 * irr_w:+.1f} %   i OSEBX: "
              f"{'' if irr_o is None else f'{100 * irr_o:+.1f} %'}")
    print(f"   median aarlig avkastning per handel: {np.median(per_aar):+.1f} %   "
          f"positive handler: {sum(h['gevinst'] > 0 for h in handler)} av {len(handler)}")
    print(f"   hoeyst {samtidig} posisjoner aapne samtidig, altsaa {samtidig * BELOP:,.0f} kr bundet paa det meste")
    return {"handler": len(handler), "aapne": sum(h["aapen"] for h in handler), "satt_inn": round(inn),
            "verdi": round(verdi), "gevinst": round(gev), "gevinst_pst": round(100 * gev / inn, 1),
            "xirr_pst": round(100 * irr, 1),
            "xirr_world_pst": None if irr_w is None else round(100 * irr_w, 1),
            "xirr_osebx_pst": None if irr_o is None else round(100 * irr_o, 1),
            "median_aarlig_pst": round(float(np.median(per_aar)), 1),
            "positive": int(sum(h["gevinst"] > 0 for h in handler)), "maks_samtidig": samtidig}


if __name__ == "__main__":
    d = json.load(io.open(os.path.join(ROT, "dashbord", "data.json"), encoding="utf-8"))
    segmenter = list((d.get("segments") or {}).values())
    print("=" * 104)
    print("200 000 KR PAA HVERT FOERSTE SIGNAL FRA JANUAR 2018, SOLGT ETTER 24 MAANEDER")
    print(f"data.json laget {d.get('laget')}")
    print("=" * 104)
    stille = lambda *a: None
    res = {"laget": dt.datetime.now(OSLO).strftime("%Y-%m-%d %H:%M"), "belop": BELOP,
           "kost_per_side": KOST_SIDE, "varianter": {}}
    for navn, fors, uten in (("REALISTISK: inngang ved utgangen av maaneden etter flagget", 1, None),
                             ("BORDETS: inngang ved utgangen av flaggmaaneden", 0, None),
                             ("REALISTISK, UTEN INNGANGER I 2020", 1, 2020)):
        h = simuler(segmenter, fors, uten, note=stille)
        if fors == 1 and uten is None:
            print("\n   HANDLENE (realistisk inngang)")
            for x in h:
                wv = x["world_verdi"]
                wtekst = "" if wv is None else f"{100 * (wv / BELOP - 1):+6.1f} %"
                aapen = " (aapen)" if x["aapen"] else "         "
                print(f"   {x['inngang']} til {x['utgang']}{aapen}  {x['navn'][:26]:26} "
                      f"{x['avk_pst']:+7.1f} %  {x['gevinst']:>+10,.0f} kr   World {wtekst}")
            res["handler"] = [{k: (str(v) if isinstance(v, dt.date) else v) for k, v in x.items()} for x in h]
        res["varianter"][navn] = oppsummer(h, navn)
    ut = os.path.join(ROT, "sonder", "simulering_200k.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(f"\nLagret {ut}")
