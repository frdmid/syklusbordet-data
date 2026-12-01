# ---------------------------------------------------------------------------
# dram_dashbord: tallene til DRAM-bordet (Frodes bestilling 30.11.2026)
#
# Dashbordet skal hjelpe med KORTE handler, og Frode sier selv at han ikke er
# ekspert paa det. Derfor foelger forklaringen tallet: hva det er, hva man
# eventuelt gjoer, hva det koster, hva som kan gaa galt. Teksten staar paa
# siden, tallene her.
#
# EU-VARIANTEN ER DEN SOM GJELDER (Frodes valg 30.11.2026). To grunner:
#   1. Den amerikanske ETFen (Roundhill, ticker DRAM) er i praksis utilgjengelig
#      for en norsk privatkunde: EU krever noekkelinformasjonsdokument, og
#      amerikanske fond lager det ikke.
#   2. Informasjonen i nattbevegelsen spises opp av den europeiske formiddagen.
#      Maalt 30.11.2026 over 111 dager: vinduet 22:00 til 09:00 norsk tid
#      korrelerer +0,285 med den EUROPEISKE oekten og +0,022 med den
#      amerikanske. Naar New York aapner 15:30 er signalet borte.
# Instrumentet er derfor Defiance Memory UCITS ETF, ISIN IE000CEUZ052,
# Xetra-ticker DRAM.DE, og vinduet slutter naar Xetra aapner.
#
# TIDENE ER I NORSK TID, ikke UTC, fordi boersene flytter seg med sommertid.
# Vinduet er 22:00 (amerikansk stengning) til 09:00 (Xetra aapner).
#
# INGEN AVHENGIGHETER UTENOM STANDARDBIBLIOTEKET, med vilje: skriptet skal
# kunne kjoeres av en skyrutine som ikke har pandas installert.
#
# HVORFOR ET SKRIPT OG IKKE HENTING I SIDEN: en publisert artifact faar ikke
# hente fra noe eksternt nettsted (maalt 18.11.2026). Siden leser sin egen
# database, og dette skriptet fyller den.
#
# Kilder, begge offentlige: Hyperliquid (xyz:DRAM, timescandles, mark, orakel,
# funding) og Yahoo (DRAM.DE og DRAM).
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

PERP, DEX = "xyz:DRAM", "xyz"
ETF_EU, ETF_US = "DRAM.DE", "DRAM"
# De to registrerte reglene, med hver sin startdato og kostnad. Telleverket
# under foelger dem begge framover. Dette er hele poenget med bordet: uten
# en teller forblir "0 av 30" en paastand ingen kontrollerer.
REGLER = [
    {"id": "dram", "papir": "DRAM.DE", "navn": "Defiance Memory UCITS ETF",
     "boers": "Xetra", "start": "2026-11-30", "kost_pst": 0.25, "krav": 30,
     "i_utvalget": {"handler": 44, "treffrate": 70.5, "netto_snitt": 1.80, "p": 0.005}},
    {"id": "nod", "papir": "NOD.OL", "navn": "Nordic Semiconductor",
     "boers": "Oslo Boers", "start": "2026-12-01", "kost_pst": 0.073, "krav": 30,
     "i_utvalget": {"handler": 54, "treffrate": 59.3, "netto_snitt": 0.70, "p": 0.110}},
]
UT_TIME, INN_TIME = 22, 9            # norsk tid: amerikansk lukk, Xetra aapner
GRENSE_PST, KOST_PST = 3.0, 0.25
# Simuleringen nederst paa bordet. Beloepet er Frodes (10 000 euro per
# handel). Kostnaden var foerst et anslag paa 60 euro, men ble erstattet med
# den FAKTISKE 01.12.2026, da Frode oppga megler og status:
#   Nordnet Gold, kurtasje utenfor Norden 0,075 %, minimum 69 NOK.
#   0,075 % av 10 000 euro er 7,50 euro hver vei, altsaa 15 euro tur og retur.
#   Valutakonto paa Investeringskonto Zero (kun for Private Banking og Active
#   Trader) gjoer at han holder euro og slipper vekslingen paa 0,25 % hver
#   vei, som alene ville vaert 50 euro per handel.
# DETTE ER KURTASJE, IKKE HELE KOSTNADEN. Spreaden i papiret kommer i
# tillegg og er ikke maalt; dagsspennet er 4,25 % i median, saa den kan vaere
# betydelig. Derfor regnes ogsaa en variant med SIM_SPREAD_PST paa toppen,
# slik at bordet viser begge.
SIM_BELOP, SIM_KOST = 10000.0, 15.0
SIM_SPREAD_PST = 0.25
# Xetra lukker 17:30 norsk tid. Yahoo gir dagens bar FOER oekten er over,
# med "lukk" = kursen akkurat naa, og en slik dag er ikke en ferdig handel.
# Frode fant det 30.11.2026: simuleringen hadde regnet dagens aapne oekt
# som avsluttet. Alt som regnes, bruker derfor bare ferdige oekter.
STENGER = (17, 35)
OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


# Tre rutiner treffer de samme kildene hver dag, og 30.11.2026 svarte Yahoo
# 429 paa kveldsrutinens foerste forsoek. Uten gjentakelse faller hele
# kjoeringen da, og bordet staar paa gaarsdagens tall. Derfor tre forsoek
# med voksende pause. Vi gjentar bare paa det som gaar over av seg selv:
# 429, 5xx og nettverksfeil. En 404 er en feil i koden og skal falle straks.
FORSOEK, PAUSE = 3, (3, 9)


def _hent(url, kropp=None):
    data = json.dumps(kropp).encode() if kropp is not None else None
    hd = {"User-Agent": UA}
    if data:
        hd["Content-Type"] = "application/json"
    siste = None
    for i in range(FORSOEK):
        try:
            req = urllib.request.Request(url, data=data, headers=hd)
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            siste = e
            if e.code not in (429, 500, 502, 503, 504):
                raise
        except (urllib.error.URLError, TimeoutError) as e:
            siste = e
        if i < FORSOEK - 1:
            print(f"  {type(siste).__name__} fra {url.split('/')[2]}, "
                  f"nytt forsoek om {PAUSE[i]} s", file=sys.stderr)
            time.sleep(PAUSE[i])
    raise siste


def hl(kropp):
    return _hent("https://api.hyperliquid.xyz/info", kropp)


def candles(interval):
    na = int(dt.datetime.now(dt.timezone.utc).timestamp() * 1000)
    d = hl({"type": "candleSnapshot",
            "req": {"coin": PERP, "interval": interval, "startTime": 0, "endTime": na}})
    return {dt.datetime.fromtimestamp(x["t"] / 1000, dt.timezone.utc): float(x["c"]) for x in d}


def yahoo(sym):
    na = int(dt.datetime.now(dt.timezone.utc).timestamp())
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?period1=0&period2={na}&interval=1d")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        if q["close"][i] is None or q["open"][i] is None:
            continue
        ut.append({"dato": dt.datetime.fromtimestamp(ts, dt.timezone.utc).date().isoformat(),
                   "aapen": q["open"][i], "lukk": q["close"][i]})
    return ut


def ctx():
    d = hl({"type": "metaAndAssetCtxs", "dex": DEX})
    for i, x in enumerate(d[0].get("universe") or []):
        if x.get("name") == PERP:
            c = d[1][i]
            return {k: (float(c[k]) if c.get(k) is not None else None)
                    for k in ("markPx", "oraclePx", "dayNtlVlm", "openInterest", "funding")}
    raise RuntimeError(f"fant ikke {PERP}")


def natt_saa_langt(c1, naa):
    """Bevegelsen fra siste 22:00 norsk til siste hele time, i prosent."""
    start = naa.replace(hour=UT_TIME, minute=0, second=0, microsecond=0)
    if naa.hour < UT_TIME:
        start -= dt.timedelta(days=1)
    slutt = naa.replace(hour=INN_TIME, minute=0, second=0, microsecond=0)
    if slutt <= start:
        slutt += dt.timedelta(days=1)
    s_utc = start.astimezone(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
    etter = sorted(t for t in c1 if t >= s_utc and t <= min(naa, slutt).astimezone(dt.timezone.utc))
    if len(etter) < 2:
        return None, start, slutt
    return 100 * (c1[etter[-1]] / c1[etter[0]] - 1), start, slutt


def yahoo_timer(sym, dager=5):
    """Timeskurser for de siste dagene. Yahoo gir dem bare for et kort
    vindu tilbake, derfor range og ikke period1."""
    d = _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}"
              f"?range={dager}d&interval=1h")["chart"]["result"][0]
    q = d["indicators"]["quote"][0]
    ut = []
    for i, ts in enumerate(d["timestamp"]):
        c = q["close"][i]
        if c is None:
            continue
        ut.append((dt.datetime.fromtimestamp(ts, dt.timezone.utc), float(c)))
    return ut


def graf(c1, dager=5):
    """Perp og ETF i samme bilde, begge indeksert til 100 ved start, slik at
    40 dollar og 3,70 euro kan sammenlignes. x er timer fra start, saa
    hullene der Xetra er stengt blir staaende som hull og ikke strekkes ut.
    Nattvinduene foelger med, slik at siden kan skyggelegge dem: det er
    nettopp der perpen beveger seg alene."""
    etf = yahoo_timer(ETF_EU, dager)
    if not etf or not c1:
        return None
    start = etf[0][0]
    perp = [(t_utc, v) for t_utc, v in sorted(c1.items()) if t_utc >= start]
    if len(perp) < 2:
        return None
    b_etf, b_perp = etf[0][1], perp[0][1]
    slutt = max(etf[-1][0], perp[-1][0])

    def rader(serie, basis):
        return [[round((t_utc - start).total_seconds() / 3600, 2),
                 round(100 * v / basis, 2)] for t_utc, v in serie]

    # Nattvinduene i perioden, i timer fra start, samme akse som seriene.
    netter, d_no = [], start.astimezone(OSLO)
    d = d_no.replace(hour=UT_TIME, minute=0, second=0, microsecond=0)
    if d < d_no:
        d += dt.timedelta(days=1)
    while d <= slutt.astimezone(OSLO):
        a = (d - d_no).total_seconds() / 3600
        b = a + (24 - UT_TIME + INN_TIME)
        netter.append([round(a, 2), round(b, 2)])
        d += dt.timedelta(days=1)
    # Dagskiftene, ferdig merket, slik at siden ikke maa regne om tidssoner:
    # en leser i en annen sone skal se de norske datoene.
    navn = ["man", "tir", "ons", "tor", "fre", "lør", "søn"]
    dager_merke, m = [], d_no.replace(hour=0, minute=0, second=0, microsecond=0)
    while m <= slutt.astimezone(OSLO):
        timer = (m - d_no).total_seconds() / 3600
        if 0 <= timer <= (slutt - start).total_seconds() / 3600:
            dager_merke.append([round(timer, 2),
                                f"{navn[m.weekday()]} {m.day}.{m.month}."])
        m += dt.timedelta(days=1)
    # Signalene: ett per nattvindu. Bevegelsen regnes paa den INDEKSERTE
    # perpen, som gir samme prosent som paa raa pris. Merket settes ved
    # vinduets slutt, altsaa naar Xetra aapner og handelen ville skjedd.
    pverdi = {round(r[0]): r[1] for r in rader(perp, b_perp)}
    etf_t = [r[0] for r in rader(etf, b_etf)]
    signaler = []
    for a, b2 in netter:
        va, vb = pverdi.get(round(a)), pverdi.get(round(b2))
        if va is None or vb is None:
            continue
        # Bare netter som faktisk foelges av en oekt. Helgenetter kan ogsaa
        # bevege seg over grensen, men da finnes det ingen aapning aa kjoepe i,
        # og et merke der ville vaere en handel som aldri kunne gjoeres.
        if not any(b2 - 0.5 <= x <= b2 + 2 for x in etf_t):
            continue
        pst = 100 * (vb / va - 1)
        signaler.append({"t": b2, "pst": round(pst, 2),
                         "utloest": bool(abs(pst) >= GRENSE_PST),
                         "retning": "opp" if pst > 0 else "ned"})
    return {"start": start.astimezone(OSLO).strftime("%Y-%m-%d %H:%M"),
            "signaler": signaler,
            "dagmerker": dager_merke,
            "timer": round((slutt - start).total_seconds() / 3600, 2),
            "dager": dager, "perp_basis": round(b_perp, 2), "etf_basis": round(b_etf, 2),
            "perp": rader(perp, b_perp), "etf": rader(etf, b_etf), "natt": netter}


def trendregime(eu, dager=20):
    """Hvor ETFen staar mot sitt eget snitt for de foregaaende dagene.
    SAMME definisjon som i simuleringen, og punkt-i-tid: snittet regnes av
    dagene FOER den siste ferdige oekten, aldri med den selv."""
    lukk = [r["lukk"] for r in eu if r.get("lukk")]
    if len(lukk) < dager + 1:
        return None
    snitt = sum(lukk[-dager - 1:-1]) / dager
    sist = lukk[-1]
    return {"regime": "opp" if sist > snitt else "ned", "dager": dager,
            "snitt": round(snitt, 2), "sist": round(sist, 2),
            "avstand_pst": round(100 * (sist / snitt - 1), 1)}


def les_forrige():
    """Forrige utgave av dokumentet, som hukommelse. Rekkefoelgen er:
    en sti gitt paa kommandolinjen (rutinene gir dokumentet fra databasen,
    som er den eneste virkelig ferske kopien), ellers filen i repoet."""
    stier = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not stier:
        stier = [os.path.join(ROT, "dashbord", "dram_data.json")]
    for sti in stier:
        try:
            with open(sti, encoding="utf-8") as f:
                d = json.load(f)
            # Dokumentet fra databasen kan ligge pakket som {"data": {...}}.
            return d.get("data", d) if isinstance(d, dict) else {}
        except (OSError, ValueError):
            continue
    return {}


def husk(eu_hele, forrige):
    """Yahoo REVIDERER dagsbarene. Maalt 01.12.2026: mandagens bar var
    ferdig kl. 17:46, borte kl. 08:46 og tilbake kl. 15:00. Uten hukommelse
    gikk bordet fra 17 handler til 16 og tilbake. En dag som EN GANG er sett
    som ferdig, skal derfor aldri falle ut igjen.

    Ferske tall vinner alltid for en dag som finnes begge steder: en
    revisjon vi faktisk ser, er en rettelse vi skal ta imot. Det er bare
    dager som er BORTE vi holder paa."""
    gamle = {r["dato"]: r for r in (forrige.get("dager") or [])
             if isinstance(r, dict) and r.get("dato")}
    nye = {r["dato"]: r for r in eu_hele}
    hentet = [d for d in gamle if d not in nye]
    slaatt = {**gamle, **nye}
    ut = [slaatt[d] for d in sorted(slaatt)]
    return ut, hentet


def natt_per_dato(c1):
    """Nattbevegelsen per boersdag, 22:00 til 09:00 norsk tid. Samme
    utregning som i simuleringen, men brukt av telleverket ogsaa."""
    ut = {}
    for t_utc in sorted(c1):
        d_no = t_utc.astimezone(OSLO)
        if d_no.hour != UT_TIME:
            continue
        slutt = (d_no + dt.timedelta(days=1)).replace(hour=INN_TIME, minute=0,
                                                      second=0, microsecond=0)
        s_utc = slutt.astimezone(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
        if s_utc in c1:
            ut[slutt.date().isoformat()] = 100 * (c1[s_utc] / c1[t_utc] - 1)
    return ut


def teller(natt, dager, regel, naa):
    """Handlene regelen har utloest ETTER startdatoen sin. Dette er det
    eneste som teller mot kravet paa 30. In-sample-tallene gjoer ikke det,
    uansett hvor pene de er."""
    kost = regel["kost_pst"]
    liste = []
    for rad in dager:
        if rad["dato"] <= regel["start"]:
            continue
        n = natt.get(rad["dato"])
        if n is None or abs(n) < GRENSE_PST or not rad["aapen"] or not rad["lukk"]:
            continue
        retn = 1 if n > 0 else -1
        brutto = 100 * (rad["lukk"] / rad["aapen"] - 1) * retn
        liste.append({"dato": rad["dato"], "natt_pst": round(n, 2),
                      "retning": "opp" if retn > 0 else "ned",
                      "okt_pst": round(100 * (rad["lukk"] / rad["aapen"] - 1), 2),
                      "netto_pst": round(brutto - kost, 2),
                      "riktig": bool(brutto > 0)})
    n_h = len(liste)
    treff = sum(1 for x in liste if x["riktig"])
    netto = [x["netto_pst"] for x in liste]
    return {**{k: regel[k] for k in ("id", "papir", "navn", "boers", "start",
                                     "kost_pst", "krav", "i_utvalget")},
            "handler": n_h, "igjen": max(0, regel["krav"] - n_h),
            "treff": treff,
            "treffrate": round(100 * treff / n_h, 1) if n_h else None,
            "netto_snitt": round(sum(netto) / n_h, 2) if n_h else None,
            "netto_sum": round(sum(netto), 2) if n_h else 0.0,
            "handler_liste": liste[-10:]}


def ferdige(eu, naa):
    """Deler dagsserien i ferdige oekter og dagens, hvis den fortsatt gaar.
    Returnerer (ferdige, dagens eller None)."""
    if not eu:
        return eu, None
    if eu[-1]["dato"] == naa.date().isoformat() and (naa.hour, naa.minute) < STENGER:
        return eu[:-1], eu[-1]
    return eu, None


def simuler(c1, eu, dagens=None):
    """Bare lange handler: natten over grensen og opp, kjoep paa aapning,
    salg paa lukk samme dag. Dette er de SAMME dagene regelen ble funnet i,
    altsaa i utvalget. Det er ingen prognose."""
    natt = {}
    for t_utc in sorted(c1):
        d_no = t_utc.astimezone(OSLO)
        if d_no.hour != UT_TIME:
            continue
        slutt = (d_no + dt.timedelta(days=1)).replace(hour=INN_TIME, minute=0,
                                                      second=0, microsecond=0)
        s_utc = slutt.astimezone(dt.timezone.utc).replace(minute=0, second=0, microsecond=0)
        if s_utc in c1:
            natt[slutt.date().isoformat()] = 100 * (c1[s_utc] / c1[t_utc] - 1)
    # Trenden ved inngang: lukk i gaar mot snittet av de 20 foregaaende
    # dagene. Punkt-i-tid, altsaa bare dager FOER handelen, ellers maaler vi
    # med fasit i haanden.
    lukk = [r["lukk"] for r in eu]
    handler, sum_netto = [], 0.0
    for i, rad in enumerate(eu):
        n = natt.get(rad["dato"])
        if n is None or n < GRENSE_PST:          # bare lange
            continue
        if not rad["aapen"] or not rad["lukk"]:
            continue
        trend = None
        if i >= 21:
            snitt = sum(lukk[i - 21:i - 1]) / 20.0
            trend = "opp" if lukk[i - 1] > snitt else "ned"
        avk = rad["lukk"] / rad["aapen"] - 1
        brutto = SIM_BELOP * avk
        netto = brutto - SIM_KOST
        sum_netto += netto
        handler.append({"dato": rad["dato"], "natt_pst": round(n, 2), "trend": trend,
                        "okt_pst": round(100 * avk, 2), "brutto_eur": round(brutto),
                        "netto_eur": round(netto), "sum_eur": round(sum_netto)})
    # Dagens oekt, hvis den gaar enda: vist for seg og holdt UTENFOR alle
    # tallene under, fordi utfallet ikke finnes enda.
    aapen = None
    if dagens:
        n = natt.get(dagens["dato"])
        if n is not None and n >= GRENSE_PST and dagens["aapen"] and dagens["lukk"]:
            avk = dagens["lukk"] / dagens["aapen"] - 1
            aapen = {"dato": dagens["dato"], "natt_pst": round(n, 2),
                     "saa_langt_pst": round(100 * avk, 2),
                     "netto_eur": round(SIM_BELOP * avk - SIM_KOST)}
    if not handler:
        return {"antall": 0, "aapen": aapen}
    netto = [h["netto_eur"] for h in handler]
    treff = sum(1 for x in netto if x > 0)
    # Hvor mange er i pluss FOER kostnad, og hva blir summen hvis spreaden
    # koster like mye til. Begge staar paa bordet, saa kurtasjen alene ikke
    # leses som hele regningen.
    brutto = [h["brutto_eur"] for h in handler]
    sum_spread = sum(brutto) - len(handler) * (SIM_KOST + SIM_BELOP * SIM_SPREAD_PST / 100)
    # Uten den beste handelen. Samme kontroll som papirportefoeljen fikk med
    # «uten 2020» 16.11.2026: baeres summen av ett enkelt utfall, skal det
    # staa paa bordet og ikke i en fotnote.
    uten = sorted(netto)[:-1]
    return {"antall": len(handler), "treff": treff,
            "uten_beste_sum_eur": round(sum(uten)) if uten else 0,
            "uten_beste_snitt_eur": round(sum(uten) / len(uten)) if uten else 0,
            "belop_eur": SIM_BELOP, "kost_eur": SIM_KOST,
            "sum_eur": round(sum_netto), "snitt_eur": round(sum_netto / len(handler)),
            "median_eur": round(sorted(netto)[len(netto) // 2]),
            "beste_eur": max(netto), "verste_eur": min(netto),
            "treff_uten_kost": sum(1 for x in brutto if x > 0),
            "med_spread_sum_eur": round(sum_spread),
            "med_spread_kost_eur": round(SIM_KOST + SIM_BELOP * SIM_SPREAD_PST / 100),
            "spread_pst": SIM_SPREAD_PST,
            "trend": {k: {"antall": len(v), "treff": sum(1 for x in v if x > 0),
                          "sum_eur": round(sum(v)), "snitt_eur": round(sum(v) / len(v)),
                          "median_eur": round(sorted(v)[len(v) // 2])}
                      for k in ("opp", "ned")
                      for v in [[h["netto_eur"] for h in handler if h["trend"] == k]] if v},
            "fra": handler[0]["dato"], "til": handler[-1]["dato"],
            "handler": handler[-12:], "aapen": aapen,
            "kost_pst": round(100 * SIM_KOST / SIM_BELOP, 2)}


def kommando(natt, grense=GRENSE_PST):
    """Frodes bestilling 30.11.2026: en skriftlig ordre, ikke bare et tall.
    Bare den LANGE halvdelen er en kjoepsordre. Et signal NED er ikke et
    kjoep: der sier regelen shorting, som krever marginkonto og laan, og
    for Frode er svaret da at han ikke kjoeper."""
    if natt is None:
        return {"farge": "grå", "ordre": "Ingen ordre",
                "hvorfor": "Nattbevegelsen mangler. Kjør samleren på nytt."}
    if abs(natt) < grense:
        return {"farge": "rød", "ordre": "Ikke kjøp DRAM på åpning",
                "hvorfor": (f"Bevegelsen er {abs(natt):.2f} prosent, under grensen på "
                            f"{grense:.0f}. Regelen handler ikke i dag.")}
    if natt > 0:
        return {"farge": "grønn", "ordre": "Kjøp DRAM på åpning",
                "hvorfor": (f"Natten er +{natt:.2f} prosent, over grensen på {grense:.0f}. "
                            "Kjøp DRAM.DE i åpningsauksjonen 09:00 og selg i lukk 17:30. "
                            "Ingen posisjon over natten.")}
    return {"farge": "rød", "ordre": "Ikke kjøp DRAM på åpning",
            "hvorfor": (f"Natten er {natt:.2f} prosent, altså over grensen, men NED. "
                        "Regelen vil da være kort, ikke lang. Shorting krever marginkonto "
                        "og at papiret kan lånes; uten det gjør du ingenting i dag.")}


def bygg():
    naa = dt.datetime.now(OSLO)
    c1 = candles("1h")
    k = ctx()
    eu, us = yahoo(ETF_EU), yahoo(ETF_US)
    eu_hele, eu_dagens = ferdige(eu, naa)
    eu_hele, hentet_fram = husk(eu_hele, les_forrige())
    if hentet_fram:
        print(f"  hukommelsen holdt paa {len(hentet_fram)} dag(er) Yahoo ikke "
              f"hadde: {', '.join(hentet_fram)}", file=sys.stderr)
    natt, start, slutt = natt_saa_langt(c1, naa)
    # Telleverket for begge regler. NOD hentes bare for dette.
    n_dato = natt_per_dato(c1)
    nye = []
    for regel in REGLER:
        try:
            serie = eu_hele if regel["papir"] == ETF_EU else ferdige(yahoo(regel["papir"]), naa)[0]
            nye.append(teller(n_dato, serie, regel, naa))
        except Exception as e:
            nye.append({**{k: regel[k] for k in ("id", "papir", "navn", "start", "krav")},
                        "feil": f"{type(e).__name__}"})
    fund = k.get("funding")
    sti = os.path.join(ROT, "sonder", "dram_natt.json")
    sonde = json.load(open(sti, encoding="utf-8")) if os.path.exists(sti) else {}
    return {
        "id": "dram",
        "laget": naa.strftime("%Y-%m-%d %H:%M"),
        "laget_tz": "Europe/Oslo",
        "om": ("Tallene til DRAM-bordet, EU-varianten. Fylt av dram_dashbord.py. "
               "En publisert artifact faar ikke hente selv, saa alderen er alt siden er."),
        "perp": {"marked": PERP, "mark": k["markPx"], "orakel": k["oraclePx"],
                 "premie_pst": (None if not k.get("oraclePx") else
                                round(100 * (k["markPx"] / k["oraclePx"] - 1), 3)),
                 "doegnvolum_usd": k.get("dayNtlVlm"), "aapen_balanse": k.get("openInterest"),
                 "funding_time_pst": None if fund is None else round(100 * fund, 5),
                 "funding_aar_pst": None if fund is None else round(100 * fund * 24 * 365, 1)},
        "etf": {"ticker": ETF_EU, "navn": "Defiance Memory UCITS ETF", "isin": "IE000CEUZ052",
                "boers": "Xetra", "valuta": "EUR",
                "siste": round(eu_hele[-1]["lukk"], 2) if eu_hele else None,
                "dato": eu_hele[-1]["dato"] if eu_hele else None,
                "endr_dag_pst": (round(100 * (eu_hele[-1]["lukk"] / eu_hele[-2]["lukk"] - 1), 2)
                                 if len(eu_hele) > 1 else None),
                # Dagens kurs staar for seg, merket med at oekten gaar enda.
                "paagaar": (None if not eu_dagens else
                            {"dato": eu_dagens["dato"], "kurs": round(eu_dagens["lukk"], 2),
                             "fra_aapning_pst": round(100 * (eu_dagens["lukk"] / eu_dagens["aapen"] - 1), 2)
                             if eu_dagens["aapen"] else None,
                             "lukker": "17:30 norsk tid"}),
                "us_siste": round(us[-1]["lukk"], 2) if us else None},
        "natt": {"vindu": f"{UT_TIME}:00 til {INN_TIME:02d}:00 norsk tid",
                 "fra": start.strftime("%Y-%m-%d %H:%M"), "til": slutt.strftime("%Y-%m-%d %H:%M"),
                 "saa_langt_pst": None if natt is None else round(natt, 2),
                 "ferdig": bool(naa >= slutt),
                 "grense_pst": GRENSE_PST,
                 "utloest": None if natt is None else bool(abs(natt) >= GRENSE_PST),
                 "retning": None if natt is None else ("opp" if natt > 0 else "ned"),
                 "kommando": kommando(natt)},
        "trend": trendregime(eu_hele),
        # Hele serien av ferdige oekter foelger med dokumentet, slik at neste
        # kjoering kan bruke den som hukommelse. Rundt 120 rader i dag.
        "dager": eu_hele,
        "dager_fra_hukommelsen": hentet_fram,
        "nye_handler": nye,
        "graf": graf(c1),
        "simulering": simuler(c1, eu_hele, eu_dagens),
        "regel": {"versjon": "EU", "kost_pst": KOST_PST, "registrert": "2026-11-30",
                  "min_handler": 30,
                  "i_utvalget": (sonde.get("eu") or {}),
                  "handel": {"kjop": "Xetra-aapningen 09:00", "salg": "Xetra-lukk 17:30"}},
    }


if __name__ == "__main__":
    d = bygg()
    ut = os.path.join(ROT, "dashbord", "dram_data.json")
    with open(ut, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print(json.dumps(d["natt"], ensure_ascii=False))
    print(f"Skrevet {ut}")
