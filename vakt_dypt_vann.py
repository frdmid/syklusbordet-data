# ---------------------------------------------------------------------------
# vakt_dypt_vann: vokter de to tingene som kan drepe dypt vann-casen.
#
# Bestilt av Frode 26.12.2026, etter at han sa at jeg hadde gatt meg bort i
# kompleksitet: «Jeg søker ikke det perfekte, men de beste casene vi kan finne
# for det som er min edge.» Vakten er derfor liten med vilje. To signaler, én
# dom, ingen skaaring.
#
# CASEN DEN VOKTER: ingen har bestilt et boreskip siden 2014, leveringstiden er
# fem aar, og nybygg krever over 720 000 dollar dagen mot 480 til 550 000 i
# markedet. Tilbudet KAN ikke svare. To ting kan likevel velte det:
#
#   1. DAGRATENE BREKKER. Under rundt 400 000 dollar dagen lenge betyr at selv
#      stablede rigger kommer tilbake med tap, og da hjelper ikke frysen.
#   2. REAKTIVERINGER. Fem til ti kaldstablede boreskip tilbake i drift gir nytt
#      tilbud UTEN at noen bestiller noe. Det er den stille maaten frysen tiner.
#
# KRITERIER, SKREVET FOER FOERSTE KJOERING:
#   Signal 1 maales som omsetning per rigg per kvartal, aar mot aar. Dagraten
#   selv finnes ikke i noen maskinlesbar kilde jeg naar; omsetning = dagrate
#   ganger utnyttelse ganger flaate, saa omsetning per rigg er dagraten gjennom
#   utnyttelsen. Terskel: fall over 15 prosent = ADVARSEL, over 25 = ALARM.
#   Et fall paa 20 prosent svarer omtrent til 550 000 ned mot 440 000.
#   Signal 2 maales IKKE fra regnskapene. Det ble proevd: Noble og Borr
#   rapporterer ingen capex-tagg i XBRL i det hele tatt, og Seadrill bare for
#   andre kvartal. Reaktiveringskostnad er nettopp det Noble og Seadrill ville
#   hatt, saa en capex-basert maaling ville maalt de to som ikke rapporterer.
#   I stedet leses selskapenes egne nyhetssider etter ordene under. Det er en
#   grovere kilde, og det staar i svaret.
#
# HVORFOR NOBLE OG SEADRILL BAERER SIGNAL 1, IKKE TRANSOCEAN:
#   Transocean fullfoerte Valaris-oppkjoepet 01.12.2026. Fra fjerde kvartal
#   2026 er omsetningen to selskapers, mens fjoraaret er ett, saa aar mot aar
#   maaler fusjonen og ikke dagraten. RIG rapporteres derfor for seg, med det
#   forbeholdet, til fire kvartaler er gaatt.
#
# KJOERES: python3 -X utf8 vakt_dypt_vann.py
# Skriver marked/vakt_dypt_vann.json og en kort dom paa skjermen.
# ---------------------------------------------------------------------------

import datetime as dt
import gzip
import json
import os
import re
import sys
import time
import urllib.request
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kontekst_aksjefrys import _kontakt            # noqa: E402

OSLO = ZoneInfo("Europe/Oslo")
ROT = os.path.dirname(os.path.abspath(__file__))

FALL_ADVARSEL, FALL_ALARM = 15.0, 25.0

# Flaatetall pinnet ned 26.12.2026. Noble og Seadrill er kontrollert mot
# selskapenes egne tabeller; Transocean er etter fusjonen, fra selskapets egen
# melding: 33 boreskip, 7 semier, 28 jackupper.
# 68 for RIG gjelder ETTER fusjonen. Omsetningen for tredje kvartal 2026 er
# foer, saa per-rigg-tallet for RIG ville blitt foer delt paa etter. Flaaten
# for Transocean alene er ikke pinnet ned, og derfor utelates per-rigg for RIG
# heller enn aa vises feil. Prosentendringen er gyldig: samme selskap i begge
# periodene.
FLAATE = {"RIG": 68, "NE": 30, "SDRL": 15, "BORR": 31}
FLAATE_GJELDER_FRA = {"RIG": "2026-12-01"}

# CIK slaas ALLTID opp fra SECs eget register. Hardkodet fra hukommelsen
# 26.12.2026 ga Reliance Inc. for RIG og Golub Capital for BORR, altsaa helt
# andre selskaper, og tallene saa plausible ut. Aldri igjen.
BAERER = ("NE", "SDRL")          # rene aar-mot-aar, ingen selskapshendelse
EGET_SVAR = ("RIG",)             # rapporteres for seg, se forbeholdet over

OMS_TAGS = ("RevenueFromContractWithCustomerExcludingAssessedTax",
            "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues")

NYHETER = {"Transocean": "https://www.deepwater.com/news"}
ORD = ("reactivat", "returning to service", "return to service",
       "out of cold stack", "recommission")


def _hent(url, ua, timeout=40, json_svar=True):
    r = urllib.request.Request(url, headers={"User-Agent": ua,
                                             "Accept-Encoding": "gzip, deflate"})
    with urllib.request.urlopen(r, timeout=timeout) as f:
        d = f.read()
    if d[:2] == b"\x1f\x8b":
        d = gzip.decompress(d)
    return json.loads(d) if json_svar else d.decode("utf-8", "replace")


def cik_oppslag(ua, tickere):
    """Slaar opp CIK i SECs eget register. Aldri hardkodet."""
    t = _hent("https://www.sec.gov/files/company_tickers.json", ua)
    ut = {}
    for v in t.values():
        if v["ticker"] in tickere:
            ut[v["ticker"]] = str(v["cik_str"]).zfill(10)
    return ut


def kvartalsomsetning(cik, ua):
    """Kvartalsvis omsetning. FERSKESTE serie vinner, ikke den lengste: den
    feilen ga Transocean en serie som stoppet i 2018."""
    beste = None
    for tag in OMS_TAGS:
        try:
            d = _hent(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik}"
                      f"/us-gaap/{tag}.json", ua)
        except Exception:                                          # noqa: BLE001
            time.sleep(0.15)
            continue
        kv = set()
        for x in d.get("units", {}).get("USD", []):
            if not x.get("start") or not x.get("end"):
                continue
            n = (dt.date.fromisoformat(x["end"])
                 - dt.date.fromisoformat(x["start"])).days
            if 80 <= n <= 100:
                kv.add((x["end"], x["val"]))
        time.sleep(0.15)
        if kv and (beste is None or max(kv)[0] > max(beste)[0]):
            beste = kv
    return sorted(beste) if beste else []


def aar_mot_aar(kv):
    """Siste kvartal mot samme kvartal i fjor, i prosent."""
    if len(kv) < 2:
        return None
    siste_d, siste_v = kv[-1]
    maal = dt.date.fromisoformat(siste_d) - dt.timedelta(days=365)
    kand = [(d, v) for d, v in kv
            if abs((dt.date.fromisoformat(d) - maal).days) <= 20]
    if not kand:
        return None
    fjor_d, fjor_v = kand[-1]
    return {"siste": siste_d, "siste_musd": round(siste_v / 1e6),
            "fjor": fjor_d, "fjor_musd": round(fjor_v / 1e6),
            "endring_pst": round(100 * (siste_v / fjor_v - 1), 1)}


def reaktiveringer(ua):
    """Leter etter reaktiveringsord paa selskapenes egne nyhetssider."""
    ut = []
    for navn, url in NYHETER.items():
        try:
            s = _hent(url, ua, 30, json_svar=False).lower()
        except Exception as e:                                     # noqa: BLE001
            ut.append({"kilde": navn, "naadd": False,
                       "merknad": f"siden svarte ikke ({type(e).__name__})"})
            continue
        treff = sorted({o for o in ORD if o in s})
        ut.append({"kilde": navn, "naadd": True, "treff": treff,
                   "merknad": ("ingen reaktiveringsord paa siden" if not treff
                               else f"fant {', '.join(treff)}, les siden selv")})
    return ut


def bygg():
    ua = _kontakt()
    cik = cik_oppslag(ua, set(FLAATE))
    rader, mangler = {}, []
    for tic in list(BAERER) + list(EGET_SVAR):
        if tic not in cik:
            mangler.append(f"{tic}: fant ingen CIK i SECs register")
            continue
        kv = kvartalsomsetning(cik[tic], ua)
        a = aar_mot_aar(kv)
        if not a:
            mangler.append(f"{tic}: ingen sammenlignbare kvartaler")
            continue
        fra = FLAATE_GJELDER_FRA.get(tic)
        if fra and a["siste"] < fra:
            a["per_rigg_musd"] = a["per_rigg_fjor_musd"] = None
            a["per_rigg_mangler"] = (
                f"flaatetallet {FLAATE[tic]} gjelder fra {fra}, men kvartalet er "
                f"foer. Prosentendringen staar, per-rigg utelates")
        else:
            a["per_rigg_musd"] = round(a["siste_musd"] / FLAATE[tic], 1)
            a["per_rigg_fjor_musd"] = round(a["fjor_musd"] / FLAATE[tic], 1)
        a["cik"] = cik[tic]
        rader[tic] = a

    b = [rader[t]["endring_pst"] for t in BAERER if t in rader]
    snitt = round(sum(b) / len(b), 1) if b else None
    if snitt is None:
        dom, niv = "kan ikke avgjoeres: ingen tall", "ukjent"
    elif snitt <= -FALL_ALARM:
        dom, niv = f"ALARM: omsetningen faller {abs(snitt):.1f} prosent", "alarm"
    elif snitt <= -FALL_ADVARSEL:
        dom, niv = f"ADVARSEL: omsetningen faller {abs(snitt):.1f} prosent", "advarsel"
    elif snitt < 0:
        dom, niv = (f"rolig: omsetningen faller {abs(snitt):.1f} prosent, under "
                    f"terskelen paa {FALL_ADVARSEL:.0f}"), "rolig"
    else:
        dom, niv = f"rolig: omsetningen stiger {snitt:.1f} prosent", "rolig"

    naa = dt.datetime.now(OSLO)
    return {
        "id": "vakt_dypt_vann",
        "navn": "Vakt: det som kan drepe dypt vann-casen",
        "oppdatert": naa.strftime("%Y-%m-%d %H:%M"),
        "oppdatert_tz": "Europe/Oslo",
        "nivaa": niv,
        "dom": dom,
        "signal1_dagrater": {
            "baerere": list(BAERER), "snitt_endring_pst": snitt,
            "terskel_advarsel": -FALL_ADVARSEL, "terskel_alarm": -FALL_ALARM,
            "rader": rader,
            "om": ("omsetning per rigg er dagraten gjennom utnyttelsen. "
                   "Transocean staar utenfor snittet fordi Valaris-fusjonen "
                   "01.12.2026 gjoer aar mot aar til en maaling av fusjonen"),
        },
        "signal2_reaktiveringer": {
            "kilder": reaktiveringer(ua),
            "om": ("grov kilde: ord paa selskapenes nyhetssider. Capex fra SEC "
                   "ble proevd og forkastet, fordi Noble og Borr ikke "
                   "rapporterer noen capex-tagg i XBRL"),
        },
        "mangler": mangler,
        "kilde": "SEC XBRL for omsetning, selskapenes nyhetssider for reaktiveringer",
    }


def kjor(lager, note=print):
    """Kalt fra kjeden i shadow_challenger. Avhenger ikke av de andre feltene.
    Dommen gaar til note(), altsaa til ukeloggen, saa den naar Frode uten at
    vakten maa staa paa dashbordet."""
    try:
        d = bygg()
        if not d["signal1_dagrater"]["rader"]:
            note("   vakt dypt vann: ingen tall, ikke skrevet")
            return
        tekst = json.dumps(d, ensure_ascii=False, indent=1) + "\n"
        t, sha = lager.les("vakt_dypt_vann.json")
        if t is None:
            lager.opprett("vakt_dypt_vann.json", tekst)
        elif t != tekst:
            lager.erstatt("vakt_dypt_vann.json", tekst, sha)
        # Et nivaa over rolig skal vaere lett aa se i loggen.
        merke = "" if d["nivaa"] == "rolig" else "  <-- SE PAA DENNE"
        note(f"   vakt dypt vann: {d['dom']}{merke}")
        for k in d["signal2_reaktiveringer"]["kilder"]:
            if k.get("treff"):
                note(f"   vakt dypt vann: reaktiveringsord funnet hos "
                     f"{k['kilde']}  <-- SE PAA DENNE")
    except Exception as e:                                        # noqa: BLE001
        note(f"   vakt dypt vann feilet: {type(e).__name__}: {str(e)[:80]}")


def main():
    d = bygg()
    print(f"VAKT DYPT VANN: {d['dom']}")
    s1 = d["signal1_dagrater"]
    print(f"\nSIGNAL 1, dagrater (snitt {s1['baerere']}: "
          f"{s1['snitt_endring_pst']:+.1f} %):")
    for tic, r in s1["rader"].items():
        merk = "  (utenfor snittet, fusjon)" if tic in EGET_SVAR else ""
        if r.get("per_rigg_musd") is None:
            print(f"   {tic:<5}{r['siste']}  {r['siste_musd']:>5,} musd samlet mot "
                  f"{r['fjor_musd']:>5,} i fjor  {r['endring_pst']:>+6.1f} %{merk}")
            print(f"        per rigg utelatt: {r['per_rigg_mangler']}")
        else:
            print(f"   {tic:<5}{r['siste']}  {r['per_rigg_musd']:>5.1f} musd per rigg "
                  f"mot {r['per_rigg_fjor_musd']:>5.1f} i fjor  "
                  f"{r['endring_pst']:>+6.1f} %{merk}")
    print("\nSIGNAL 2, reaktiveringer:")
    for k in d["signal2_reaktiveringer"]["kilder"]:
        print(f"   {k['kilde']}: {k['merknad']}")
    if d["mangler"]:
        print("\nMANGLER:")
        for m in d["mangler"]:
            print(f"   {m}")
    os.makedirs(os.path.join(ROT, "marked"), exist_ok=True)
    with open(os.path.join(ROT, "marked", "vakt_dypt_vann.json"), "w",
              encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("\nSkrevet marked/vakt_dypt_vann.json")


if __name__ == "__main__":
    main()
