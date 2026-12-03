# ---------------------------------------------------------------------------
# sonde_kjor_nattsok_kina_kontroll: er de kinesiske kandidatene bare vestlige
# priser sett gjennom Kina?
#
# Oppfoelging 02.12.2026 av sonde_kjor_nattsok_oslo.py, der familie 3
# (kinesiske futures, dagsbarens aapning til lukk) ga ni kandidater, med
# Shanghai-aluminium mot Hydro paa t 8,17. Familie 3 kunne bare kontrolleres
# for CSI 300-futuren, fordi vestlige timesbarer bare rekker 730 dager.
#
# PROBLEMET: dagsbaren for kinesiske raavarer begynner med nattoekten kl.
# 21:00 Beijing kvelden foer, altsaa 14:00 norsk vintertid og 15:00
# sommertid. Den spenner dermed over Oslos ettermiddag, hele den amerikanske
# oekten og natten. En kinesisk oljekontrakt i det vinduet er i stor grad
# Brent. Da er funnet det samme som raavaresonden 01.12 alt viste, og ikke
# noe nytt eller obskurt.
#
# TESTEN: paa de dagene der baade kinesiske dagsbarer og vestlige timesbarer
# finnes (rundt to aar), regresseres aksjens oekt paa det kinesiske signalet
# OG paa
#   IF     CSI 300-futuren i samme dagsbar (som i hovedsoeket)
#   ES=F   amerikanske aksjefutures
#   TVILLING  naermeste vestlige kontrakt: AL mot ALI=F og HG=F, olje- og
#          petrokjemikontraktene (SC, LU, FU, PF, PP, TA, BU) mot BZ=F,
#          statsobligasjonene (TF, TS) mot ZN=F, jernmalm (I) mot HG=F.
# Vestlige serier maales i SAMME vindu som den kinesiske dagsbaren: fra
# 21:00 Beijing forrige boersdag til 15:00 Beijing paa dagen. Kontrakter uten
# nattoekt (TF, TS) begynner 09:30 Beijing, og der er vinduet tilsvarende.
#
# KRITERIENE, SKREVET FOER KJOERING (flyttes ikke etterpaa):
#   C1  Det kinesiske signalet maa beholde |t| >= 2 med samme fortegn etter
#       at IF, ES=F og tvillingen er regnet bort. Bestaar det, inneholder den
#       kinesiske kontrakten noe de vestlige ikke har, og kandidaten er
#       «kinesisk». Bestaar det ikke, er den «vestlig sett gjennom Kina».
#   Til sammenligning rapporteres t for det kinesiske signalet paa de samme
#   dagene UTEN tvilling og ES (bare IF), saa man ser hvor mye som forsvinner
#   av tvillingen og hvor mye av at perioden er kortere.
#   Ingenting registreres. Kandidater som bestaar C1 er hypoteser.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import sys
import warnings

import numpy as np
import pandas as pd
from zoneinfo import ZoneInfo

warnings.filterwarnings("ignore")
ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import sonde_kjor_nattsok_oslo as S  # noqa: E402

BJ = ZoneInfo("Asia/Shanghai")
KANDIDATER = [("AL", "NHY"), ("LU", "BNOR"), ("PF", "SUBC"), ("SC", "ODL"),
              ("TF", "NHY"), ("TS", "NHY"), ("PF", "TGS"), ("PP", "TGS"), ("I", "NHY")]
TVILLING = {"AL": ["ALI=F", "HG=F"], "LU": ["BZ=F"], "PF": ["BZ=F"], "SC": ["BZ=F"],
            "PP": ["BZ=F"], "TF": ["ZN=F"], "TS": ["ZN=F"], "I": ["HG=F"]}
UTEN_NATT = {"TF", "TS"}


def vindu(serie, datoer, start_bj):
    """Fra start_bj Beijing forrige boersdag (eller samme dag, for kontrakter
    uten nattoekt) til 15:00 Beijing paa dagen. Siste sluttkurs paa eller foer
    hvert punkt, hoeyst 3 timer foer."""
    idx = serie.index.as_unit("ns").asi8
    v = serie.values
    ut = np.full(len(datoer), np.nan)
    for i in range(1, len(datoer)):
        d0, d1 = datoer[i - 1], datoer[i]
        if start_bj[0] < 12:
            a = dt.datetime(d1.year, d1.month, d1.day, *start_bj, tzinfo=BJ)
        else:
            a = dt.datetime(d0.year, d0.month, d0.day, *start_bj, tzinfo=BJ)
        b = dt.datetime(d1.year, d1.month, d1.day, 15, 0, tzinfo=BJ)
        a, b = pd.Timestamp(a).value, pd.Timestamp(b).value
        ia = np.searchsorted(idx, a, side="right") - 1
        ib = np.searchsorted(idx, b, side="right") - 1
        if ia < 0 or ib <= ia or a - idx[ia] > 3 * 3600e9 or b - idx[ib] > 3 * 3600e9:
            continue
        ut[i] = 100 * (v[ib] / v[ia] - 1)
    return ut


if __name__ == "__main__":
    print("=" * 96)
    print("KINESISKE KANDIDATER MOT VESTLIGE TVILLINGER I SAMME VINDU")
    print("=" * 96)
    osebx = S.yahoo_dag("OSEBX.OL")
    idag = pd.Timestamp(dt.datetime.now(S.OSLO).date())
    kal = osebx.index[(osebx.index < idag) & (osebx.index >= idag - pd.Timedelta(days=725))]
    d = list(kal)
    vest = {s: S.yahoo_timer(s) for s in {"ES=F"} | {x for v in TVILLING.values() for x in v}}
    kina = {s: S.sina_dag(s) for s in {k for k, _ in KANDIDATER} | {"IF"}}
    aksjer = {a: S.yahoo_dag(a + ".OL") for a in {a for _, a in KANDIDATER}}
    IF = S.klipp(kina["IF"].reindex(kal).values[:, None])[:, 0]
    ut = []
    print(f"   {len(d)} boersdager fra {d[0]:%d.%m.%Y}\n")
    print(f"   {'signal':6} {'aksje':6} {'t bare IF':>10} {'t med alt':>10} "
          f"{'t ES':>7} {'t tvilling':>24}  C1")
    for sig, a in KANDIDATER:
        start = (9, 30) if sig in UTEN_NATT else (21, 0)
        x = S.klipp(kina[sig].reindex(kal).values[:, None])[:, 0]
        df = aksjer[a]
        y = S.klipp((100 * (df.close / df.open - 1)).reindex(kal).mask(lambda s: s.abs() > 40)
                    .values[:, None])[:, 0]
        es = S.klipp(vest["ES=F"].pipe(vindu, d, start)[:, None])[:, 0]
        tv = [S.klipp(vindu(vest[s], d, start)[:, None])[:, 0] for s in TVILLING[sig]]
        # samme dager i begge regresjonene
        alle = np.column_stack([x, IF, es] + tv)
        g = ~np.isnan(y) & ~np.isnan(alle).any(axis=1)
        _, t0, n0 = S.ols_t(np.where(g, y, np.nan), np.column_stack([x, IF]))
        A = np.column_stack([np.ones(g.sum()), alle[g]])
        b, *_ = np.linalg.lstsq(A, y[g], rcond=None)
        e = y[g] - A @ b
        s2 = (e @ e) / (len(e) - A.shape[1])
        se = np.sqrt(s2 * np.diag(np.linalg.inv(A.T @ A)))
        t = b / se
        t_x, t_es, t_tv = float(t[1]), float(t[3]), [float(v) for v in t[4:]]
        hel = next(p["t_partiell"] for p in json.load(open(os.path.join(ROT, "sonder", "nattsok_oslo.json"),
                                                            encoding="utf-8"))["familier"]["F3"]["kandidater"]
                   if p["signal"] == sig and p["aksje"] == a)
        c1 = abs(t_x) >= 2 and np.sign(t_x) == np.sign(hel)
        tvs = ", ".join(f"{s} {v:+.2f}" for s, v in zip(TVILLING[sig], t_tv))
        print(f"   {sig:6} {a:6} {t0:+10.2f} {t_x:+10.2f} {t_es:+7.2f} {tvs:>24}  "
              f"{'kinesisk' if c1 else 'vestlig sett gjennom Kina'}")
        ut.append({"signal": sig, "aksje": a, "dager": int(g.sum()), "t_hele_perioden": hel,
                   "t_bare_if": round(t0, 2), "t_med_alt": round(t_x, 2), "t_es": round(t_es, 2),
                   "t_tvilling": dict(zip(TVILLING[sig], [round(v, 2) for v in t_tv])),
                   "c1": bool(c1)})
    sti = os.path.join(ROT, "sonder", "nattsok_kina_kontroll.json")
    with open(sti, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"laget": dt.datetime.now(S.OSLO).strftime("%Y-%m-%d %H:%M"),
                   "dager": len(d), "kandidater": ut}, f, ensure_ascii=False, indent=1)
    print(f"\nLagret {os.path.relpath(sti, ROT)}")
