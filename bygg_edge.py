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


def bytt(s, merke, nytt):
    a, b = f"<!--{merke}-->", f"<!--/{merke}-->"
    i, j = s.index(a) + len(a), s.index(b)
    return s[:i] + nytt + s[j:]


def bygg(kilde=None):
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
    s = bytt(s, "TABELL", "\n" + tabell(rs) + "\n")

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
        s, rs, niv = bygg(gammel)
        naer = [z["r"]["ticker"] for z in rs if z["dom"] == "Nærmest"]
        if s != gammel:
            lager.erstatt(FIL, s, sha)
        note(f"   edge-siden: {'oppdatert' if s != gammel else 'uendret'}, "
             f"{len(rs)} aksjer, naermest: {', '.join(naer) or 'ingen'}. "
             f"Vakt: {niv}. Publiseres av onsdagsrutinen.")
    except Exception as e:                                        # noqa: BLE001
        note(f"   edge-siden feilet: {type(e).__name__}: {str(e)[:80]}")


def main():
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
