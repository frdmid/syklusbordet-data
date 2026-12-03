# ---------------------------------------------------------------------------
# tidskontroll: er tiden riktig? (Frodes bestilling 02.12.2026)
#
# «Tid er ofte helt vesentlig i finans, saa vi kan ikke ha feil som skyldes
# slurv med tid som faktor.» Bakgrunnen er feilen funnet samme dag: begge
# kildene merket timesbaren med STARTEN, saa «kursen 09:00» i alle maalinger
# var kursen 10:00, og grunnlaget for to av fire regler var i hovedsak den
# ekstra timen (sonde_kjor_nattvindu_tid.py). Under arbeidet med kontrollen ble
# det funnet tre feil til av samme slag (se loggen 02.12.2026).
#
# KJOERES: foer hver endring i kode som leser kurser, vinduer eller datoer,
# foer hver publisering av Nattsignaler, og av skyrutinen hver mandag.
#   python3 tidskontroll.py              alt, med nett
#   python3 tidskontroll.py --uten-nett  bare de lokale proevene
# Foerste linje er alltid «TIDSKONTROLL: OK», «TIDSKONTROLL: ADVARSEL» eller
# «TIDSKONTROLL: FEIL». Utgangskoden er 1 ved feil.
#
# HVA DEN PROEVER:
#   A  KILDENE: hvilket tidspunkt merker hver kilde barene sine med? Maales
#      paa ekte data hver gang, for en kilde kan endre seg uten varsel.
#   B  VINDUENE i samleren, paa kunstige serier der svaret er kjent, for
#      hver overgang mellom sommer- og vintertid fra i fjor til om to aar,
#      i Oslo, New York og (der det gjelder) Beijing, som ikke har sommertid.
#   C  KALENDEREN: neste overganger, og ukene der USA og Europa har ulik
#      sommertid, slik at «amerikansk stengning» ikke er 22:00 norsk tid.
#   D  KODEN: kjente feilmoenstre, som tidspunkter uten tidssone.
#
# Bare standardbiblioteket, som samleren.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import re
import sys

ROT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROT)
import dram_dashbord as D  # noqa: E402
from zoneinfo import ZoneInfo  # noqa: E402

OSLO, NY, BJ, UTC = D.OSLO, ZoneInfo("America/New_York"), D.BJ, dt.timezone.utc
FEIL, ADV, OK = [], [], []


def sjekk(navn, betingelse, detalj=""):
    (OK if betingelse else FEIL).append(f"{navn}" + (f": {detalj}" if detalj and not betingelse else ""))
    return betingelse


def advar(tekst):
    ADV.append(tekst)


# ------------------------------------------------------------------ kalender
def overganger(tz, fra, til):
    """Tidspunktene (UTC) der utc-avstanden i tz endrer seg, fra og til (datoer)."""
    ut, t = [], dt.datetime.combine(fra, dt.time(0), UTC)
    slutt = dt.datetime.combine(til, dt.time(0), UTC)
    forrige = t.astimezone(tz).utcoffset()
    while t < slutt:
        t2 = t + dt.timedelta(hours=1)
        o = t2.astimezone(tz).utcoffset()
        if o != forrige:
            ut.append((t2, forrige, o))
            forrige = o
        t = t2
    return ut


def handelsdager_rundt(tz, fra, til):
    """Datoene rundt hver overgang: fredag foer, mandag etter, og dagene
    mellom, der feil typisk dukker opp."""
    dager = set()
    for t, _, _ in overganger(tz, fra, til):
        d = t.astimezone(tz).date()
        for k in range(-3, 4):
            dager.add(d + dt.timedelta(days=k))
    return sorted(dager)


# ------------------------------------------------------------------ B: vinduer
def kunstig_serie(fra, til):
    """Timesbarer merket med SLUTTEN, verdi 1 overalt. Proevene setter
    egne verdier paa de tidspunktene som skal treffes."""
    s, t = {}, dt.datetime.combine(fra, dt.time(0), UTC)
    while t <= dt.datetime.combine(til, dt.time(0), UTC):
        s[t] = 1.0
        t += dt.timedelta(hours=1)
    return s


def proev_natt_per_dato(dager):
    """Hver morgen skal vinduet gaa fra ut_t dagen foer til inn_t paa dagen,
    norsk veggklokke, uansett om klokka er stilt i natt. Serien har verdi 2
    akkurat i slutten og 1 akkurat i starten, og andre verdier timen foer og
    etter, saa et vindu som bommer med en time gir feil tall."""
    for ut_t, inn_t, navn in ((22, 9, "perp"), (17, 9, "aluminium")):
        bom = []
        for dag in dager:
            start, slutt = D.nattvindu(dag, ut_t, inn_t)
            s = kunstig_serie(dag - dt.timedelta(days=3), dag + dt.timedelta(days=2))
            su, eu = start.astimezone(UTC), slutt.astimezone(UTC)
            for t, v in ((su - dt.timedelta(hours=1), 9.0), (su + dt.timedelta(hours=1), 7.0),
                         (eu - dt.timedelta(hours=1), 3.0), (eu + dt.timedelta(hours=1), 5.0)):
                s[t] = v
            s[su], s[eu] = 1.0, 2.0
            n = D.natt_per_dato(s, ut_t, inn_t).get(dag.isoformat())
            if n is None or abs(n - 100.0) > 1e-9:
                bom.append(f"{dag} ga {n}")
            # Veggklokka: start og slutt staar paa ut_t og inn_t i norsk tid.
            if (start.hour, slutt.hour) != (ut_t, inn_t):
                bom.append(f"{dag} vindu {start:%H:%M} til {slutt:%H:%M}")
        sjekk(f"B1 natt_per_dato, {navn}, {len(dager)} dager rundt overgangene", not bom,
              "; ".join(bom[:5]))


def proev_saa_langt():
    """Avlesningen foer vinduet er ferdig: baren som paagaar er merket med
    naa, og den skal vaere med."""
    for naa in (dt.datetime(2026, 12, 3, 8, 45, tzinfo=OSLO),
                dt.datetime(2027, 3, 29, 8, 45, tzinfo=OSLO),   # mandag etter sommertid
                dt.datetime(2026, 10, 26, 8, 45, tzinfo=OSLO)):  # mandag etter vintertid
        s = kunstig_serie(naa.date() - dt.timedelta(days=3), naa.date() + dt.timedelta(days=1))
        s = {t: v for t, v in s.items() if t <= naa.astimezone(UTC)}
        start, _ = D.nattvindu(naa.date(), 22, 9)
        s[start.astimezone(UTC)] = 1.0
        s[naa.astimezone(UTC)] = 3.0                        # baren som paagaar
        n, st, sl = D.natt_saa_langt(s, naa, 22, 9)
        sjekk(f"B2 natt_saa_langt {naa:%d.%m.%Y %H:%M} tar med baren som paagaar",
              n is not None and abs(n - 200.0) < 1e-9 and st == start, f"fikk {n}, start {st}")


def proev_slutt():
    t = dt.datetime(2026, 12, 3, 7, 0, tzinfo=UTC)
    sjekk("B3 _slutt merker en ferdig bar med slutten",
          D._slutt(t, dt.timedelta(hours=1), t + dt.timedelta(hours=3)) == t + dt.timedelta(hours=1))
    naa = t + dt.timedelta(minutes=45)
    sjekk("B3 _slutt merker baren som paagaar med naa",
          D._slutt(t, dt.timedelta(hours=1), naa) == naa)


def proev_medgaatt():
    """timer_mellom skal gi medgaatt tid, ikke veggklokke."""
    for a, b, timer in ((dt.datetime(2027, 3, 27, 22, tzinfo=OSLO), dt.datetime(2027, 3, 28, 9, tzinfo=OSLO), 10),
                        (dt.datetime(2026, 10, 24, 22, tzinfo=OSLO), dt.datetime(2026, 10, 25, 9, tzinfo=OSLO), 12),
                        (dt.datetime(2026, 12, 2, 22, tzinfo=OSLO), dt.datetime(2026, 12, 3, 9, tzinfo=OSLO), 11)):
        sjekk(f"B4 timer_mellom {a:%d.%m.%Y} gir {timer} timer", abs(D.timer_mellom(a, b) - timer) < 1e-9,
              f"fikk {D.timer_mellom(a, b)}")
    # Grafens nattskygger: slutten minus starten skal vaere medgaatt tid.
    start = dt.datetime(2027, 3, 26, 9, tzinfo=OSLO).astimezone(UTC)
    slutt = dt.datetime(2027, 3, 31, 9, tzinfo=OSLO).astimezone(UTC)
    for a, b in D.nattvinduer(start, slutt, 22, 9):
        s0 = D.legg_til_timer(start, a).astimezone(OSLO)
        e0 = D.legg_til_timer(start, b).astimezone(OSLO)
        sjekk(f"B5 grafens nattskygge {s0:%d.%m %H:%M} til {e0:%d.%m %H:%M} paa veggklokka",
              (s0.hour, e0.hour) == (22, 9), f"{s0} til {e0}")


def proev_sina():
    """Shanghai: Beijing har ikke sommertid, saa vinduet flytter seg en time
    i norsk tid. Og dagsbaren for D begynner kvelden foer: under nattoekten
    hoerer kursen til NESTE handelsdag."""
    for dag, start_t, slutt_t in ((dt.date(2027, 3, 26), 14, 8),    # fredag, vinter
                                  (dt.date(2027, 3, 29), 14, 9),    # mandag: start fredag vinter, slutt sommer
                                  (dt.date(2027, 3, 30), 15, 9),    # sommer
                                  (dt.date(2026, 10, 26), 15, 8),   # mandag: start fredag sommer, slutt vinter
                                  (dt.date(2026, 10, 27), 14, 8)):  # vinter
        s, e = D.sina_vindu(dag)
        sjekk(f"B6 sina_vindu {dag} er {start_t}:00 til {slutt_t:02d}:00 norsk tid",
              (s.hour, e.hour) == (start_t, slutt_t) and e.date() == dag,
              f"fikk {s:%d.%m %H:%M} til {e:%d.%m %H:%M}")
    sjekk("B6 sina_vindu mandag starter fredag kveld",
          D.sina_vindu(dt.date(2026, 12, 7))[0].date() == dt.date(2026, 12, 4))

    # sina_natt med kunstige svar fra Sina. Dagsbarer for D-1, D og D+1
    # (D+1 paagaar), sanntid aapning 100 og siste 104.
    def lag(dag):
        f, n = D._forrige_handelsdag(dag), D._neste_handelsdag(dag)
        kline = [{"d": f.isoformat(), "o": "100", "c": "101"},
                 {"d": dag.isoformat(), "o": "100", "c": "102"},
                 {"d": n.isoformat(), "o": "100", "c": "103"}]
        felt = ["AL", "150000", "100"] + ["0"] * 5 + ["104"] + ["0"] * 8 + [n.isoformat()]

        def falsk(url, koding="utf-8"):
            if "getDailyKLine" in url:
                return "var _AL0=(" + json.dumps(kline) + ");"
            return 'var hq_str_nf_AL0="' + ",".join(felt) + '";'
        return falsk

    ekte = D._hent_tekst
    try:
        tilfeller = [
            # (dag D, naa i norsk tid, ventet saa_langt, ventet per[D], D+1 i per?, ferdig, slutt)
            (dt.date(2026, 12, 3), dt.datetime(2026, 12, 3, 7, 30, tzinfo=OSLO), 4.0, 4.0, False, False, 8),
            (dt.date(2026, 12, 3), dt.datetime(2026, 12, 3, 8, 45, tzinfo=OSLO), 2.0, 2.0, False, True, 8),
            (dt.date(2026, 12, 3), dt.datetime(2026, 12, 3, 17, 45, tzinfo=OSLO), 4.0, 2.0, False, False, 8),
            (dt.date(2027, 6, 16), dt.datetime(2027, 6, 16, 8, 55, tzinfo=OSLO), 4.0, 4.0, False, False, 9),
            (dt.date(2027, 6, 16), dt.datetime(2027, 6, 16, 9, 5, tzinfo=OSLO), 2.0, 2.0, False, True, 9),
        ]
        # Dagsbaren for D er ikke lagt ut ennå (målt 03.12.2026 kl. 08:48),
        # men sanntiden sier at økten D er stengt: D skal tas fra sanntiden.
        def lag_sen(dag):
            f = D._forrige_handelsdag(dag)
            kline = [{"d": f.isoformat(), "o": "100", "c": "101"}]
            felt = ["AL", "150000", "100"] + ["0"] * 5 + ["99"] + ["0"] * 8 + [dag.isoformat()]

            def falsk(url, koding="utf-8"):
                if "getDailyKLine" in url:
                    return "var _AL0=(" + json.dumps(kline) + ");"
                return 'var hq_str_nf_AL0="' + ",".join(felt) + '";'
            return falsk
        D._hent_tekst = lag_sen(dt.date(2026, 12, 3))
        per, saa, st, sl, ferdig = D.sina_natt("AL0", dt.datetime(2026, 12, 3, 8, 48, tzinfo=OSLO))
        sjekk("B7 sina_natt 03.12.2026 08:48: dagsbaren mangler, sanntiden brukes",
              abs(per.get("2026-12-03", -99) - (-1.0)) < 1e-9 and ferdig,
              f"per[D] {per.get('2026-12-03')}, ferdig {ferdig}")
        for dag, naa, v_saa, v_d, neste_med, v_ferdig, v_slutt in tilfeller:
            D._hent_tekst = lag(dag)
            per, saa, st, sl, ferdig = D.sina_natt("AL0", naa)
            n = D._neste_handelsdag(dag).isoformat()
            ok = (saa is not None and abs(saa - v_saa) < 1e-9
                  and abs(per.get(dag.isoformat(), -99) - v_d) < 1e-9
                  and (n in per) == neste_med and ferdig == v_ferdig and sl.hour == v_slutt)
            sjekk(f"B7 sina_natt {naa:%d.%m.%Y %H:%M}", ok,
                  f"saa_langt {saa}, per[D] {per.get(dag.isoformat())}, D+1 med {n in per}, "
                  f"ferdig {ferdig}, slutt {sl:%H:%M}")
    finally:
        D._hent_tekst = ekte


def proev_ferdige():
    eu = [{"dato": "2026-12-03", "aapen": 1, "lukk": 1}]
    sjekk("B8 ferdige: dagens bar er ikke ferdig 17:00",
          D.ferdige(eu, dt.datetime(2026, 12, 3, 17, 0, tzinfo=OSLO))[1] is not None)
    sjekk("B8 ferdige: dagens bar er ferdig 17:40",
          D.ferdige(eu, dt.datetime(2026, 12, 3, 17, 40, tzinfo=OSLO))[1] is None)


# ------------------------------------------------------------------ A: kilder
def proev_kilder():
    import urllib.request
    # A1 Hyperliquid oppgir selv start (t) og slutt (T).
    try:
        na = int(dt.datetime.now(UTC).timestamp() * 1000)
        d = D.hl({"type": "candleSnapshot", "req": {"coin": D.PERP, "interval": "1h",
                                                    "startTime": na - 6 * 3600 * 1000, "endTime": na}})
        x = d[-2]
        sjekk("A1 Hyperliquid: timesbaren varer fra t til T", x["T"] - x["t"] == 3600 * 1000 - 1,
              f"T-t = {x['T'] - x['t']}")
        c = D.candles("1h")
        t_slutt = dt.datetime.fromtimestamp(x["t"] / 1000, UTC) + dt.timedelta(hours=1)
        sjekk("A1 candles() merker baren med slutten (t + 1 time)", c.get(t_slutt) == float(x["c"]),
              f"{t_slutt} -> {c.get(t_slutt)} mot {x['c']}")
    except Exception as e:
        FEIL.append(f"A1 Hyperliquid svarte ikke: {e}")
    # A2 Yahoo: sluttkursen i timesbaren merket X skal vaere lik sluttkursen i
    # siste femminuttersbar foer X + 1 time.
    for sym in ("CL=F", "ALI=F"):
        try:
            t60 = D._hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2d&interval=60m")["chart"]["result"][0]
            t5 = D._hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2d&interval=5m")["chart"]["result"][0]
            c5 = dict(zip(t5["timestamp"], t5["indicators"]["quote"][0]["close"]))
            treff = bom = 0
            for ts, c in zip(t60["timestamp"][:-1], t60["indicators"]["quote"][0]["close"][:-1]):
                siste = [c5[k] for k in sorted(c5) if ts <= k < ts + 3600 and c5[k] is not None]
                if c is None or not siste:
                    continue
                if abs(siste[-1] - c) < 1e-6:
                    treff += 1
                else:
                    bom += 1
            sjekk(f"A2 Yahoo {sym}: timesbaren er merket med starten (sluttkursen er fra timen etter)",
                  treff >= 3 and bom <= treff / 5, f"{treff} treff, {bom} bom")
            lang = D.yahoo_timer_lang(sym, "2d")
            ts, c = t60["timestamp"][-3], t60["indicators"]["quote"][0]["close"][-3]
            sjekk(f"A2 yahoo_timer_lang {sym} merker baren med slutten",
                  c is None or lang.get(dt.datetime.fromtimestamp(ts, UTC) + dt.timedelta(hours=1)) == float(c))
        except Exception as e:
            ADV.append(f"A2 Yahoo {sym} svarte ikke: {e}")
    # A3 Sina: kvartersbaren merket 15:00 Beijing har samme sluttkurs som dagsbaren.
    try:
        kv = D._jsonp(D._hent_tekst("https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_AL0_15="
                                    "/InnerFuturesNewService.getFewMinLine?symbol=AL0&type=15"))
        dag = D._jsonp(D._hent_tekst("https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_AL0="
                                     "/InnerFuturesNewService.getDailyKLine?symbol=AL0"))
        dc = {x["d"][:10]: x["c"] for x in dag}
        par = [(x["d"][:10], x["c"]) for x in kv if x["d"].endswith("15:00:00")]
        like = sum(1 for d0, c in par if dc.get(d0) == c)
        sjekk("A3 Sina: kvartersbaren merket 15:00 er dagens sluttkurs (merket med slutten)",
              par and like >= len(par) - 1, f"{like} av {len(par)}")
    except Exception as e:
        ADV.append(f"A3 Sina svarte ikke: {e}")


# ------------------------------------------------------------------ C: kalender
def kalender(idag):
    linjer = []
    til = idag + dt.timedelta(days=400)
    for navn, tz in (("Oslo", OSLO), ("New York", NY)):
        for t, a, b in overganger(tz, idag, til)[:2]:
            retning = "sommertid" if b > a else "vintertid"
            # Bare norsk tid i det som vises (Frodes beslutning 02.12.2026).
            linjer.append(f"   {navn}: {retning} fra {t.astimezone(OSLO):%d.%m.%Y kl. %H:%M} norsk tid")
    # Uker der avstanden New York til Oslo ikke er 6 timer.
    t, ulik, start = dt.datetime.combine(idag, dt.time(12), UTC), [], None
    while t.date() < til:
        avst = (t.astimezone(OSLO).utcoffset() - t.astimezone(NY).utcoffset()).total_seconds() / 3600
        if avst != 6 and start is None:
            start = (t.date(), avst)
        if avst == 6 and start is not None:
            ulik.append((start[0], t.date() - dt.timedelta(days=1), start[1]))
            start = None
        t += dt.timedelta(days=1)
    for a, b, avst in ulik:
        linjer.append(f"   USA og Europa ulik sommertid {a:%d.%m.%Y} til {b:%d.%m.%Y}: New York er "
                      f"{avst:.0f} timer bak Oslo. Amerikansk stengning er da {16 + avst:.0f}:00 og "
                      f"ikke 22:00 norsk tid, og New York aapner {9.5 + avst:.1f}".replace(".5", ":30")
                      + " norsk tid.")
    neste = [t for tz in (OSLO, NY) for t, _, _ in overganger(tz, idag, idag + dt.timedelta(days=14))]
    if neste:
        advar("En overgang mellom sommer- og vintertid kommer innen 14 dager "
              f"({', '.join(f'{t:%d.%m.%Y}' for t in neste)}). Sjekk vinduene paa bordet dagen etter.")
    return linjer


# ------------------------------------------------------------------ D: koden
MOENSTRE = [
    (r"utcfromtimestamp\(|utcnow\(", "tidspunkt uten tidssone (utcfromtimestamp/utcnow)"),
    (r"datetime\.now\(\)|dt\.datetime\.now\(\)(?!\.)", "datetime.now() uten tidssone"),
    (r"date\.today\(\)", "date.today() er maskinens tidssone, ikke boersens"),
    (r"range=max[^\"']*interval=1d|interval=1d[^\"']*range=max", "Yahoo range=max gir maanedsbarer"),
    (r"\.floor\([\"']h[\"']\)", "floor til hel time: sjekk at baren ikke er merket med starten"),
]
PRODUKSJON = ["dram_dashbord.py", "tidlig_varsel.py", "tidskontroll.py"]


def proev_koden():
    funn_prod, funn_sonde = [], []
    filer = PRODUKSJON + sorted(f for f in os.listdir(ROT) if f.startswith("sonde_kjor_") and f.endswith(".py"))
    for fil in filer:
        try:
            linjer = open(os.path.join(ROT, fil), encoding="utf-8").read().splitlines()
        except OSError:
            continue
        for i, l in enumerate(linjer, 1):
            # Hopp over kommentarer og kontrollens egne moenstre og meldinger.
            if l.lstrip().startswith("#") or "(r\"" in l or "re.search(" in l \
                    or "merket med starten" in l:
                continue
            for m, hva in MOENSTRE:
                if re.search(m, l):
                    (funn_prod if fil in PRODUKSJON else funn_sonde).append(f"{fil}:{i} {hva}")
            # Timesbar fra Hyperliquid brukt med starttiden.
            if re.search(r"x\[[\"']t[\"']\]", l) and not re.search(r"_slutt|hours=1|T[\"']\]", l):
                (funn_prod if fil in PRODUKSJON else funn_sonde).append(
                    f"{fil}:{i} Hyperliquid-bar merket med starten (x['t'] uten + 1 time)")
    for f in funn_prod:
        FEIL.append(f"D {f}")
    if funn_sonde:
        advar(f"D {len(funn_sonde)} mulige tidsfeil i eldre sonder (ikke produksjon). De som "
              "maalte regler paa bordet er alt maalt paa nytt. Foerste: " + "; ".join(funn_sonde[:4]))


# ------------------------------------------------------------------ hoved
def main():
    uten_nett = "--uten-nett" in sys.argv
    idag = dt.datetime.now(OSLO).date()
    dager = handelsdager_rundt(OSLO, idag - dt.timedelta(days=400), idag + dt.timedelta(days=800))
    proev_natt_per_dato(dager)
    proev_saa_langt()
    proev_slutt()
    proev_medgaatt()
    proev_sina()
    proev_ferdige()
    if not uten_nett:
        proev_kilder()
    proev_koden()
    kal = kalender(idag)

    status = "FEIL" if FEIL else "ADVARSEL" if ADV else "OK"
    print(f"TIDSKONTROLL: {status}  ({len(OK)} bestått, {len(FEIL)} feil, {len(ADV)} advarsler"
          f"{', uten nett' if uten_nett else ''}), {dt.datetime.now(OSLO):%d.%m.%Y %H:%M} norsk tid")
    if FEIL:
        print("\nFEIL:")
        for f in FEIL:
            print(f"   {f}")
    if ADV:
        print("\nADVARSLER:")
        for a in ADV:
            print(f"   {a}")
    print("\nKALENDER:")
    print("\n".join(kal))
    print(f"\nBestått: {len(OK)} prøver, blant dem vinduene på {len(dager)} dager rundt "
          "overgangene mellom sommer- og vintertid.")
    sys.exit(1 if FEIL else 0)


if __name__ == "__main__":
    main()
