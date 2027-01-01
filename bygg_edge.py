# ---------------------------------------------------------------------------
# bygg_edge: fyller tallene i dashbord/edge.html fra feltenes egne JSON-filer.
#
# Bestilt av Frode 26.12.2026: «Ja, legg den inn i ukekjeden.»
#
# HVA DEN IKKE GJOER: den publiserer ikke. Ukekjeden er Python i GitHub Actions
# og har ingen artifact-verktoey. Den holder KILDEN i repoet oppdatert, akkurat
# som dashbord/index.html, og publisering er en egen handling.
#
# RANGERINGEN VAR EN VURDERING DA SIDEN BLE SKREVET. Her maa den vaere
# reproduserbar, saa vilkaarene er kodet eksplisitt under. Det er samme fire
# vilkaar som staar paa siden, pluss gjeld, som er et krav til selskapet og ikke
# til situasjonen. Et selskap faar ett poeng per oppfylt vilkaar.
# ---------------------------------------------------------------------------

import datetime as dt
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))
SIDE = os.path.join(ROT, "dashbord", "edge.html")
FIL = "dashbord/edge.html"      # lager-sti, repo-relativ som i dashbord/bygg

LANG_FRYS_MND = 48          # fire aar: da er taalmodighet verdt noe
BILLIG_EV_PPE = 1.30
BILLIG_PB = 1.10
LAV_GJELD = 0.40
LITE_GAATT = 3.0

# Leveringstid per segment, i maaneder. Samme tall som kontekst_aksjefrys.
LEVERING = {"rigg_dyp": 60, "rigg_grunt": 30, "rigg_land": 6,
            "aluminium": 36, "jernmalm": 48, "kull": 24}
SEGNAVN = {"rigg_dyp": "Dypt vann", "rigg_grunt": "Grunt vann",
           "rigg_land": "Land", "aluminium": "Aluminium",
           "jernmalm": "Jernmalm", "kull": "Kull"}

# Forhold som tallene ikke fanger. Holdes for haand og dateres.
MERKNAD = {"RIG": ("Fusjon", "2026-12-26",
                   "balansen er foer Valaris-fusjonen 01.12.2026"),
           "OII": ("Eier lite", "2026-12-26",
                   "driftsmidler er bare 16 prosent av eiendelene")}


def _les(navn):
    with open(os.path.join(ROT, "marked", navn), encoding="utf-8") as f:
        return json.load(f)


def _n(x, des=2):
    """Norsk tall med komma. None blir en tankestrek-fri strek."""
    if not isinstance(x, (int, float)):
        return "&ndash;"
    return f"{x:.{des}f}".replace(".", ",")


def vurder(r, segmenter):
    """Teller oppfylte vilkaar. Returnerer poeng og hva som mangler."""
    sid = r.get("segment")
    seg = segmenter.get(sid, {})
    lev = LEVERING.get(sid)
    ev, pb = r.get("ev_ppe"), r.get("pb")
    gj, x = r.get("gjeldsandel"), r.get("x_fra_bunn")

    vilkaar = {
        "begge føtter": seg.get("tilstand") == "begge føtter",
        "lang frys": bool(lev and lev >= LANG_FRYS_MND),
        "billig mot eiendeler": bool(
            (isinstance(ev, (int, float)) and ev < BILLIG_EV_PPE)
            or (isinstance(pb, (int, float)) and pb < BILLIG_PB)),
        "lav gjeld": bool(isinstance(gj, (int, float)) and gj < LAV_GJELD),
        "lite gått": bool(isinstance(x, (int, float)) and x < LITE_GAATT),
    }
    poeng = sum(vilkaar.values())
    mangler = [k for k, v in vilkaar.items() if not v]
    return poeng, vilkaar, mangler


def dom(r, poeng, mangler):
    """Kort merkelapp. Haandplukket merknad gaar foran det avledede."""
    if r["ticker"] in MERKNAD:
        return MERKNAD[r["ticker"]][0], ""
    if poeng >= 4:
        return "Nærmest", "ja"
    if "lang frys" in mangler:
        # Skill mellom ingen frys i det hele tatt (landrigg, seks maaneder) og
        # en frys som er ekte, men for kort til at taalmodighet lonner seg
        # (jackups, to og et halvt aar). «Ingen frys» paa jackups overdrev.
        lev = LEVERING.get(r.get("segment")) or 0
        return ("Ingen frys" if lev <= 12 else "For kort frys"), "nei"
    if "begge føtter" in mangler:
        return "Tilbudet svarer", "nei"
    if "lite gått" in mangler:
        return "Alt gått", "nei"
    if "billig mot eiendeler" in mangler:
        return "Ikke billig", "nei"
    return "Delvis", ""


def rader():
    a, t, v = _les("aksjefrys.json"), _les("tilbudsfrys.json"), _les("vakt_dypt_vann.json")
    segmenter = {s["id"]: s for s in t["rader"]}
    ut = []
    for r in a["rader"]:
        if r.get("tilstand") == "ufullstendig" or not r.get("segment"):
            continue
        poeng, vilkaar, mangler = vurder(r, segmenter)
        d, art = dom(r, poeng, mangler)
        ut.append({"r": r, "poeng": poeng, "dom": d, "art": art,
                   "lev": LEVERING.get(r["segment"])})
    # Flest oppfylte vilkaar foerst, deretter billigst mot eiendeler.
    ut.sort(key=lambda z: (-z["poeng"], z["r"].get("ev_ppe") or 99))
    return ut[:10], a, v


def _lev_tekst(m):
    if not m:
        return "&ndash;"
    return f"{m // 12} år" if m >= 12 and m % 12 == 0 else f"{m} mnd"


def tabell(rs):
    linjer = []
    for z in rs:
        r, nr = z["r"], z["poeng"]
        pil = "pil-1" if nr >= 4 else "pil-2" if nr == 3 else "pil-3"
        naer = ' class="rad-naer"' if z["dom"] == "Nærmest" else ""
        lapp = ("lapp lapp-ja" if z["art"] == "ja"
                else "lapp lapp-nei" if z["art"] == "nei" else "lapp")
        gj, x = r.get("gjeldsandel"), r.get("x_fra_bunn")
        gj_s = (f'<span class="mot">{_n(gj)}</span>'
                if isinstance(gj, (int, float)) and gj >= LAV_GJELD else _n(gj))
        x_s = _n(x, 1) + "&times;" if isinstance(x, (int, float)) else "&ndash;"
        if isinstance(x, (int, float)):
            x_s = (f'<span class="god">{x_s}</span>' if x < 2.0
                   else f'<span class="mot">{x_s}</span>' if x >= 10 else x_s)
        linjer.append(
            f'      <tr{naer}>\n'
            f'        <td class="tic"><span class="pil {pil}"></span>{r["ticker"]}</td>\n'
            f'        <td>{SEGNAVN.get(r["segment"], r["segment"])}</td>'
            f'<td>{_n(r.get("pb"))}</td><td>{_n(r.get("ev_ppe"))}</td>\n'
            f'        <td>{gj_s}</td><td>{x_s}</td><td>{_lev_tekst(z["lev"])}</td>\n'
            f'        <td><span class="{lapp}">{z["dom"]}</span></td>\n'
            f'      </tr>')
    return "\n".join(linjer)


# ------------------------------------------------------------------ LISTEN
# Fra 26.12.2026 (Frodes bestilling «lag listen på nytt», med tekstfelt per
# aksje og port C). Rekkefoelge, dom og tekst staar i edge_liste.json og er
# vurdert for haand. Tallene hentes fra Yahoo her, med ÉN definisjon for alle,
# fordi flere av selskapene ikke rapporterer til SEC. Gjeld er forpliktelser
# delt paa eiendeler. Den gamle tabellen delte paa forpliktelser pluss
# markedsverdi, mens siden sa «andel av eiendeler».
LISTE = os.path.join(ROT, "edge_liste.json")
YF = ("StockholdersEquity", "TotalAssets", "TotalLiabilitiesNetMinorityInterest",
      "NetPPE", "CashAndCashEquivalents", "TotalDebt", "OrdinarySharesNumber",
      "InterestExpense")
# Betalte renter er alt trukket i driften (US GAAP, eller IFRS der de vises
# der). For de andre trekkes renten fra, som i c_manuell.port_fra. Ikke lest i
# rapporten for UPM, Tharisa og Ibstock, men der endrer det ikke porten.
RENTER_I_DRIFT = {"BWY.L", "SDRL", "NE", "RIG", "WFG", "WLK", "OLN", "OHN", "BORR", "VALE",
                  "NOL.OL"}


def _hent(u):
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(r, timeout=25) as f:
        return json.load(f)


def _kurs(t, sporring):
    return _hent(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?{sporring}"
                 )["chart"]["result"][0]


def _fx(fra, til):
    """Hvor mye én enhet av fra er verdt i til. GBp er pence."""
    del_ = 100 if fra == "GBp" else 1
    fra = "GBP" if fra == "GBp" else fra
    if fra == til:
        return 1 / del_
    return _kurs(f"{fra}{til}=X", "range=5d&interval=1d")["meta"]["regularMarketPrice"] / del_


def port_c(kont, drift, rente, gjeld, ek, i_drift):
    """Samme regel som c_manuell.port_fra: hvor mange kvartaler kontantene
    holder hvis det verste helaaret kommer igjen. Forskjellen er at kontantene
    her er fra siste kvartal, ikke siste aarsrapport."""
    fri = drift - (0 if i_drift else rente or 0)
    kv = None if fri >= 0 else round(kont / (-fri / 4), 1)
    ng = (gjeld - kont) / ek if ek and ek > 0 and gjeld is not None else None
    if kv is None or (kv >= 16 and (ng is None or ng < 1.5)):
        port = "åpen"
    else:
        port = "trang" if kv >= 8 else "stengt"
    if port == "åpen" and ng is not None and ng > 3:
        port = "trang"
    return port, kv


def trend(d):
    """Indikasjon paa om fallet har flatet ut, fra dagsbarer. Samme to
    kjennetegn som i sonde_kjor_utflating_status.py. En advarsel mot aa kjoepe
    midt i et fall, ikke et kjoepssignal: regelen falt i sonden."""
    tz = ZoneInfo(d["meta"]["exchangeTimezoneName"])
    idag = dt.datetime.now(tz).date()
    r = [(dt.datetime.fromtimestamp(t, tz).date(), c) for t, c in
         zip(d["timestamp"], d["indicators"]["adjclose"][0]["adjclose"]) if c]
    r = [z for z in r if z[0] < idag]              # dagen i dag er ikke ferdig
    p = [c for _, c in r]
    if len(p) < 252:
        raise ValueError("for faa dagskurser til trend")
    aar = p[-252:]
    alder = aar[::-1].index(min(aar))
    snitt = lambda o: sum(p[len(p) - o - 50:len(p) - o]) / 50
    ny, ned = alder < 40, snitt(0) < snitt(10)
    return {"status": "faller fortsatt" if ny and ned else "blandet" if ny or ned else "flatet ut",
            "bunn_dager": alder, "snitt_faller": ned, "mnd3_pst": round(100 * (p[-1] / p[-64] - 1)),
            "over_bunn_pst": round(100 * (p[-1] / min(aar) - 1)), "dato": f"{r[-1][0]:%d.%m.%Y}"}


def trend_html(t):
    n, m = t["bunn_dager"], t["mnd3_pst"]
    bunn = ("Ny årsbunn siste handelsdag" if n == 0 else
            f"Årsbunnen er {n} handelsdag{'er' if n > 1 else ''} gammel")
    ord_ = "og" if (n < 40) == t["snitt_faller"] else "men"
    kl = {"flatet ut": " lapp-ja", "faller fortsatt": " lapp-nei"}.get(t["status"], "")
    bev = "Uendret" if m == 0 else f"{'Opp' if m > 0 else 'Ned'} {abs(m)} %"
    return (f'<p class="port"><span class="lapp{kl}">Trend: {t["status"]}</span> {bunn}, {ord_} '
            f'50-dagerssnittet {"faller" if t["snitt_faller"] else "faller ikke"}. {bev} på tre måneder, '
            f'{t["over_bunn_pst"]} % over årsbunnen.</p>')


# Tre opplysningslinjer paa hvert kort, bestilt av Frode 31.12.2026 etter
# Marhelm-modellen. De er opplysninger og IKKE krav: de teller ikke i vilkaarene.
KF = ("trailingFreeCashFlow", "trailingInterestPaidCFF", "trailingCashDividendsPaid",
      "annualOrdinarySharesNumber", "quarterlyOrdinarySharesNumber")


def penger(x, mv, aksjer):
    """Fri kontantstroem og utbytte siste tolv maaneder, og endring i antall
    aksjer paa et aar. mv er boersverdien i regnskapsvaluta.

    Renter som foeres under finansiering (IFRS) trekkes fra, ellers ser trelast
    bedre ut enn riggene. «kontant_fast» i edge_liste.json gaar foran Yahoo saa
    lenge den er minst like ny; den er lest i rapporten."""
    naa_s = int(dt.datetime.now(OSLO).timestamp())
    r = _hent("https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/"
              f"timeseries/{x['ticker']}?type={','.join(KF)}&period1=1600000000"
              f"&period2={naa_s}")["timeseries"]["result"]
    v = {}
    for rad in r:
        n = rad["meta"]["type"][0]
        v[n] = {p["asOfDate"]: p["reportedValue"]["raw"] for p in rad.get(n) or [] if p}
    fcf = v.get("trailingFreeCashFlow") or {}
    dato = max(fcf, default="")
    fri = fcf.get(dato)
    if fri is not None:
        fri -= abs(v.get("trailingInterestPaidCFF", {}).get(dato, 0))
    utb = abs(v.get("trailingCashDividendsPaid", {}).get(dato, 0))
    fa = x.get("kontant_fast")
    if fa and fa["dato"] >= dato:
        dato, fri, utb = fa["dato"], 1e6 * fa["fri"], 1e6 * fa["utbytte"]
    if fri is None:
        raise ValueError("mangler fri kontantstroem")
    ant = {**v.get("annualOrdinarySharesNumber", {}), **v.get("quarterlyOrdinarySharesNumber", {})}
    if fa and "aksjer_pst" in fa and fa["dato"] == dato:
        return {"fri_pst": round(100 * fri / mv, 1), "utbytte_pst": round(100 * utb / mv, 1),
                "aksjer_pst": fa["aksjer_pst"], "dato": dato}
    siste = max(ant)
    maal = dt.date.fromisoformat(siste) - dt.timedelta(days=365)
    avstand = lambda d: abs((dt.date.fromisoformat(d) - maal).days)
    foer = min(ant, key=avstand)
    if avstand(foer) > 100:
        raise ValueError("mangler antall aksjer for et aar siden")
    return {"fri_pst": round(100 * fri / mv, 1), "utbytte_pst": round(100 * utb / mv, 1),
            "aksjer_pst": round(100 * (aksjer / ant[foer] - 1), 1), "dato": dato}


def penger_html(x):
    k = x["tall"].get("penger")
    if not k:
        return ""
    f, u, a = k["fri_pst"], k["utbytte_pst"], k["aksjer_pst"]
    netto = round(u - a, 1)
    pst = lambda z: ("minus " if z < 0 else "") + _n(abs(z), 1) + " %"
    rod = lambda s, paa: f'<span class="mot">{s}</span>' if paa else s
    dato = dt.date.fromisoformat(k["dato"])
    aks = ("uendret antall aksjer" if abs(a) < 0.05 else
           f"{_n(abs(a), 1)} % {'flere' if a > 0 else 'færre'} aksjer")
    return (f'<li><b>Fri kontantstrøm:</b> {rod(pst(f), f < 0)} av børsverdien, tolv måneder til '
            f'{dato:%d.%m.%Y}.{" " + x["kontant_note"] if x.get("kontant_note") else ""}</li>\n'
            f'      <li><b>Til aksjonærene:</b> {rod(pst(netto), netto < 0)} netto. '
            f'{"Utbytte " + pst(u) if u else "Ikke utbytte"}, og {aks} på ett år.'
            f'{" " + x["aksjer_note"] if x.get("aksjer_note") else ""}</li>')


def neste_html(x):
    """En utloeser som er passert, merkes, saa den ikke blir staaende stille."""
    u = x.get("neste")
    if not u:
        return ""
    gammel = dt.date.fromisoformat(u["dato"]) < dt.datetime.now(OSLO).date()
    lapp = ' <span class="lapp lapp-nei">Passert, må fornyes</span>' if gammel else ""
    return (f'<li><b>Neste utløser:</b> {u["naar"]}{"" if u["sikker"] else " (ventet)"}.{lapp} '
            f'{u["hva"]}</li>')


def tall(x):
    """Ferske tall for en aksje. Kaster ved feil; kalleren beholder de gamle."""
    t = x["ticker"]
    naa_s = int(dt.datetime.now(OSLO).timestamp())
    m = _kurs(t, f"period1=1514764800&period2={naa_s}&interval=1mo")
    d = _kurs(t, "range=2y&interval=1d")
    typer = ",".join(p + f for p in ("annual", "quarterly") for f in YF)
    r = _hent("https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/"
              f"timeseries/{t}?type={typer}&period1=1600000000&period2={naa_s}"
              )["timeseries"]["result"]
    v, val = {}, None
    for rad in r:
        n = rad["meta"]["type"][0]
        f = n.replace("quarterly", "").replace("annual", "")
        # Renten er alltid et helaar, som i regelen for port C.
        if f == "InterestExpense" and n.startswith("quarterly"):
            continue
        for p in rad.get(n) or []:
            if p and p["asOfDate"] > v.get(f, ("",))[0]:
                v[f] = (p["asOfDate"], p["reportedValue"]["raw"])
                if f == "TotalAssets":
                    val = p["currencyCode"]
    g = {f: b for f, (_, b) in v.items()}
    dato = v["TotalAssets"][0]
    kont = g.get("CashAndCashEquivalents", 0)
    ek, ei, fo = g["StockholdersEquity"], g["TotalAssets"], g["TotalLiabilitiesNetMinorityInterest"]
    ppe, gj, kont_ev = g["NetPPE"], g.get("TotalDebt"), kont
    fa = x.get("fast")
    if fa and fa["dato"] > dato:
        ek, ei, fo, ppe, kont, kont_ev, gj = (1e6 * fa[k] for k in (
            "egenkapital", "eiendeler", "forpliktelser", "ppe", "kontanter",
            "kontanter_ev", "gjeld"))
        dato, val = fa["dato"], fa["valuta"]
        # Etter en emisjon er antall aksjer hos Yahoo ogsaa for gammelt.
        g["OrdinarySharesNumber"] = fa.get("aksjer", g["OrdinarySharesNumber"])
    kurs, kval = m["meta"]["regularMarketPrice"], m["meta"]["currency"]
    mv = kurs * _fx(kval, val) * g["OrdinarySharesNumber"]
    c = [p for p in m["indicators"]["quote"][0]["close"] if p]
    q = d["indicators"]["quote"][0]
    oms = sorted(a * b for a, b in zip(q["close"][-22:], q["volume"][-22:]) if a and b)
    port, kv = port_c(kont, 1e6 * x["verste_drift_m"], abs(g.get("InterestExpense", 0)),
                      gj, ek, t in RENTER_I_DRIFT)
    try:
        pen = penger(x, mv, g["OrdinarySharesNumber"])
    except Exception:                                             # noqa: BLE001
        pen = (x.get("tall") or {}).get("penger")      # behold de gamle, de er datert
    return {"kurs": kurs, "valuta": kval, "penger": pen, "pb": round(mv / ek, 2),
            "ev_ppe": round((mv + fo - kont_ev) / ppe, 2), "gjeldsandel": round(fo / ei, 2),
            "x_fra_bunn": round(kurs / min(c), 1), "port_c": port, "kvartaler": kv,
            "trend": trend(d),
            "omsetning_musd": round(oms[len(oms) // 2] * _fx(kval, "USD") / 1e6, 1),
            "balanse": dato, "hentet": f"{dt.datetime.now(OSLO):%d.%m.%Y}"}


def antall_vilkaar(x):
    t = x["tall"]
    return sum((x["begge_foetter"], x["lang_frys"],
                t["ev_ppe"] < BILLIG_EV_PPE or t["pb"] < BILLIG_PB,
                t["gjeldsandel"] < LAV_GJELD, t["x_fra_bunn"] < LITE_GAATT))


def tall_ny_ticker(x):
    """Som tall(), men proever «ticker_gammel» saa lenge den nye tickeren ikke
    gir komplette tall. Ved en fusjon kommer kursen flere dager foer resten."""
    try:
        return tall(x)
    except Exception:                                             # noqa: BLE001
        if not x.get("ticker_gammel"):
            raise
        return tall(dict(x, ticker=x["ticker_gammel"]))


def liste(note=print):
    """HTML for listen, og JSON-en med friske tall."""
    with open(LISTE, encoding="utf-8") as f:
        d = json.load(f)
    ut = []
    # Fire om gangen: 16 aksjer etter tur tok over 20 sekunder.
    with ThreadPoolExecutor(4) as e:
        jobber = [e.submit(tall_ny_ticker, x) for x in d["aksjer"]]
    for nr, (x, jobb) in enumerate(zip(d["aksjer"], jobber), 1):
        try:
            x["tall"] = jobb.result()
        except Exception as e:                                    # noqa: BLE001
            note(f"   edge-listen: {x['ticker']} beholdt gamle tall: "
                 f"{type(e).__name__}: {str(e)[:60]}")
            if not x.get("tall"):
                continue
        t, n = x["tall"], antall_vilkaar(x)
        rod = lambda s, paa: f'<span class="mot">{s}</span>' if paa else s
        kl = {"åpen": "lapp-ja", "stengt": "lapp-nei"}.get(t["port_c"], "")
        hvorfor = ("positiv drift også i verste år, " + str(x["verste_aar"])
                   if t["kvartaler"] is None else
                   f"kassen holder {_n(t['kvartaler'], 1)} kvartaler i et år som {x['verste_aar']}")
        merk = f' {x["port_note"]}' if x.get("port_note") else ""
        ml = t["omsetning_musd"]
        bal = dt.date.fromisoformat(t["balanse"])
        art = {"ja": " lapp-ja", "nei": " lapp-nei"}.get(x["art"], "")
        if x.get("neste") and x["neste"]["dato"] < f"{dt.datetime.now(OSLO):%Y-%m-%d}":
            note(f"   edge-listen: utloeseren for {x['ticker']} er passert, maa fornyes")
        ut.append(f"""  <article class="aksje{' aksje-naer' if x['dom'] == 'Nærmest' else ''}">
    <header><span class="plass">{nr}</span>
      <h3>{x['navn']} <small>{x['ticker'].split('.')[0]} · {x['segment']}</small></h3>
      <span class="lapp{art}">{x['dom']}</span></header>
    <dl>
      <div><dt>Vilkår</dt><dd>{n} av 5</dd></div>
      <div><dt>P/B</dt><dd>{_n(t['pb'])}</dd></div>
      <div><dt>EV/PPE</dt><dd>{'Gjelder ikke' if x.get('uten_ppe') else _n(t['ev_ppe'])}</dd></div>
      <div><dt>Gjeld</dt><dd>{rod(_n(t['gjeldsandel']), t['gjeldsandel'] >= LAV_GJELD)}</dd></div>
      <div><dt>Fra bunn</dt><dd>{rod(_n(t['x_fra_bunn'], 1) + '&times;', t['x_fra_bunn'] >= LITE_GAATT)}</dd></div>
      <div><dt>Omsatt per dag</dt><dd>{rod(_n(ml, 1 if ml < 10 else 0) + ' mill. $', ml < 1)}</dd></div>
    </dl>
    <p>{x['hvorfor']}</p>
    {trend_html(t['trend']) if t.get('trend') else ''}
    <p class="port"><span class="lapp {kl}">Port C {t['port_c']}</span> {hvorfor[0].upper() + hvorfor[1:]}.{merk}</p>
    <ul>
      {penger_html(x)}
      {neste_html(x)}
      <li><b>Gjeld:</b> {x['gjeld']}</li>
      <li><b>Likviditet:</b> {x['likviditet']}</li>
      <li><b>Soliditet:</b> {x['soliditet']}</li>
      <li><b>Følg med på:</b> {x['utloeser']}</li>
    </ul>
    <p class="liten">Kurs {_n(t['kurs'])} {t['valuta'].replace('GBp', 'pence')}. Balanse per {bal:%d.%m.%Y}.</p>
  </article>""")
    hode = (f'  <p class="liten tekst">Rekkefølge og tekst vurdert {d["vurdert"]}. '
            f'Tallene hentet {d["aksjer"][0]["tall"]["hentet"]}.</p>\n')
    return hode + "\n".join(ut), json.dumps(d, ensure_ascii=False, indent=1) + "\n"


def bytt(s, merke, nytt):
    a, b = f"<!--{merke}-->", f"<!--/{merke}-->"
    i, j = s.index(a) + len(a), s.index(b)
    return s[:i] + nytt + s[j:]


LISTE_NY = {}


def bygg(kilde=None, note=print):
    """kilde er sidens HTML. None betyr les fra disk. Teksten maa inn utenfra
    fordi kjeden skriver gjennom lageret, ikke til disk."""
    rs, a, v = rader()
    naa = dt.datetime.now(OSLO)
    neste = (naa.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
    MND = ["", "januar", "februar", "mars", "april", "mai", "juni", "juli",
           "august", "september", "oktober", "november", "desember"]

    s = kilde if kilde is not None else open(SIDE, encoding="utf-8").read()
    forankret = a.get("forankret_paa") or "30.09.2026"
    s = bytt(s, "FORANKRING",
             f"Tall forankret {forankret}. Sist oppdatert "
             f"{naa:%d.%m.%Y}. Siden oppdateres månedlig.")
    h, LISTE_NY["json"] = liste(note)
    s = bytt(s, "TABELL", "\n" + h + "\n")

    niv, d = v.get("nivaa"), v.get("dom", "")
    klasse = "god" if niv == "rolig" else "mot"
    snitt = v["signal1_dagrater"].get("snitt_endring_pst")
    reakt = [k for k in v["signal2_reaktiveringer"]["kilder"] if k.get("treff")]
    s = bytt(s, "VAKT",
             f'\n  <p>Status nå: <span class="{klasse}">{niv}</span>. '
             f'Omsetningen per rigg for Noble og Seadrill '
             f'{"steg" if (snitt or 0) >= 0 else "falt"} '
             f'{_n(abs(snitt), 1) if snitt is not None else "&ndash;"} prosent i '
             f'snitt siste kvartal mot året før. '
             f'{"Reaktiveringer meldt, se kilden." if reakt else "Ingen reaktiveringer meldt."}'
             f'</p>\n  ')
    s = bytt(s, "NESTE",
             f"<b>Oppdateres månedlig.</b> Neste oppdatering "
             f"{MND[neste.month]} {neste.year}.")
    return s, rs, niv


def skriv():
    """Skriver til disk. Brukes naar filen kjoeres for haand."""
    gammel = open(SIDE, encoding="utf-8").read()
    s, rs, niv = bygg(gammel)
    if s != gammel:
        open(SIDE, "w", encoding="utf-8").write(s)
    return rs, niv, s != gammel


def kjor(lager, note=print):
    """Kalt fra ukekjeden. Skriver bare KILDEN i repoet; publisering er en
    egen handling, fordi kjeden ikke har artifact-verktoey."""
    try:
        # Les gjennom lageret, ikke fra disk: i GitHub Actions er det lageret
        # som committer. En skriving til disk alene ville blitt borte.
        gammel, sha = lager.les(FIL)
        if gammel is None:
            note(f"   edge-siden: {FIL} finnes ikke i lageret, ikke skrevet")
            return
        s, rs, niv = bygg(gammel, note)
        d = json.loads(LISTE_NY["json"])["aksjer"]
        naer = [x["ticker"] for x in d if x["dom"] == "Nærmest"]
        # De friske tallene lagres, saa neste uke har noe aa falle tilbake paa.
        gl, lsha = lager.les("edge_liste.json")
        if gl is not None and gl != LISTE_NY["json"]:
            lager.erstatt("edge_liste.json", LISTE_NY["json"], lsha)
        if s != gammel:
            lager.erstatt(FIL, s, sha)
        note(f"   edge-siden: {'oppdatert' if s != gammel else 'uendret'}, "
             f"{len(d)} aksjer, naermest: {', '.join(naer) or 'ingen'}. "
             f"Vakt: {niv}. Publiseres av onsdagsrutinen.")
    except Exception as e:                                        # noqa: BLE001
        note(f"   edge-siden feilet: {type(e).__name__}: {str(e)[:80]}")


def main():
    if "--bare-listen" in sys.argv:
        # Naar marked/ mangler, som i en fersk klone: bare listen fornyes.
        h, j = liste()
        s = bytt(open(SIDE, encoding="utf-8").read(), "TABELL", "\n" + h + "\n")
        open(SIDE, "w", encoding="utf-8").write(s)
        open(LISTE, "w", encoding="utf-8").write(j)
        print("EDGE-LISTEN fornyet")
        return
    rs, niv, endret = skriv()
    print(f"EDGE-SIDEN: {'oppdatert' if endret else 'uendret'}  "
          f"(vakt: {niv})")
    print(f"\n{'#':<3}{'tic':<6}{'segment':<13}{'poeng':>6}{'P/B':>7}"
          f"{'EV/PPE':>8}{'gjeld':>7}{'xbunn':>7}  dom")
    for i, z in enumerate(rs, 1):
        r = z["r"]
        f = lambda k, d=2: (f"{r[k]:.{d}f}" if isinstance(r.get(k), (int, float)) else "-")
        print(f"{i:<3}{r['ticker']:<6}{SEGNAVN.get(r['segment'],'')[:12]:<13}"
              f"{z['poeng']:>4}/5{f('pb'):>7}{f('ev_ppe'):>8}"
              f"{f('gjeldsandel'):>7}{f('x_fra_bunn',1):>7}  {z['dom']}")
    print(f"\nSkrevet {SIDE}")
    print("MERK: kjeden publiserer ikke. Siden maa publiseres for haand.")


if __name__ == "__main__":
    main()
