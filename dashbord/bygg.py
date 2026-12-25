# ---------------------------------------------------------------------------
# dashbord/bygg: setter sammen dashbord/data.json av filene i repoet
# (Frodes bestilling 12.11.2026, steg 3 i notater/2026-11-11_gjennomgang.md).
#
# HVORFOR. Dashbordet leser databasen sin, og databasen fylles av
# onsdagsrutinen: en spraakmodell som gjorde ETL etter tolv steg prosa. Den
# feilet 30.09.2026, og 04.11.2026 maatte Actions startes for haand. Denne
# filen samler ukens tall EN gang, i Actions, med de samme kravene rutinen
# hadde, slik at rutinen bare er en kopi.
#
# ENDRET 18.11.2026. Fra 12.11 leste dashbordet denne filen rett fra det
# offentlige repoet. Det virker ikke: en publisert artifact faar ikke hente
# fra noe eksternt nettsted (baade raw.githubusercontent og jsDelivr ga
# TypeError: Failed to fetch i den publiserte siden, altsaa sandkassens CSP).
# Hentingen er ute av index.html, og denne filen er i stedet KILDEN til
# onsdagsrutinens kopi: rutinen henter den med curl og skriver de 26
# segmentene og de ni markedsdokumentene til databasen med Artifact-databasen.
# Se notater/onsdagsrutine_prompt_2026-11-18.txt og notater/LOGG.md 18.11.
#
# ALU_TILBUD SKAL ALDRI HIT. marked/alu_tilbud er IAI-tall med vilkaar om
# personlig bruk, og repoet er offentlig. Dokumentet ligger bare i databasen
# og i data_privat/. Det staar en assert under; den skal ikke fjernes.
#
# SPERREN MOT GAMMEL KODE ER BEHOLDT. Rutinens punkt 5 sammenligner hver fil
# med dokumentet som alt ligger i databasen og legger tilbake felt som er
# falt bort, fordi en eldre arbeidsflyt en gang slettet instrumentlister usett.
# Denne filen gjor det samme mot FORRIGE dashbord/data.json, ellers ville
# sperren forsvinne naar databasen ikke lenger er hovedkilden.
#
# ROBUSTHET
#   - en fil som ikke bestaar kravene tas ikke inn; forrige versjon av det
#     dokumentet baeres videre, og grunnen staar i "avvist",
#   - bestaar for faa segmenter, skrives ingenting i det hele tatt,
#   - ingen nettkall, bare filer i repoet,
#   - skriver bare naar innholdet er endret,
#   - alt er pakket i try/except i kjor().
#
# Kalles fra shadow_challenger.kjor, sist, som kontekstmodulene.
# ---------------------------------------------------------------------------

import datetime as dt
import json
from zoneinfo import ZoneInfo

FIL = "dashbord/data.json"
OSLO = ZoneInfo("Europe/Oslo")
SKIP = ("ship_vlcc", "ship_suezmax", "ship_aframax", "ship_kamsarmax",
        "ship_ultramax", "ship_capesize", "ship_handysize")
# Dokumenter i samlingen marked som hentes fra repoet. alu_tilbud staar med
# vilje IKKE her, se toppen av fila.
MARKED = ("vix", "dollar", "endringer", "helse", "gass_b", "laks_biomasse",
          "regime", "uran_kontrakt", "handel", "indekser_d", "tilstand",
          "volpersentil", "tilbudsfrys", "aksjefrys")
# tilstand (23.12.2026, Frodes bestilling «Legg inn tilstandsindikatoren oeverst
# i dashbordet som kontekstfelt»): hvilket bein S&P, Oslo og gull staar i, paa to
# skalaer, fra kontekst_tilstand.py. Kontekst, ikke en skaar og ikke et signal.
# indekser_d (15.12.2026, Frodes bestilling «Lag en egen graf for indeksenes D i
# dashbordet. Historikk fra 1990»): D for S&P 500, Nasdaq-100 og Oslo fra
# kontekst_indekser_d.py, samme D som challenger_indekser_d_v1 bruker.
# volpersentil (25.12.2026, Frodes bestilling «Legg volatilitetspersentilen inn
# som kontekstfelt i dashbordet»): hvor urolig hver raavare er naa mot sin egen
# historikk, fra kontekst_volpersentil.py. Kontekst, ikke en skaar og ikke et
# signal. Feltet merker selv de seks raavarene der volatiliteten IKKE er
# vedvarende, og der tallet derfor ikke skal handles paa.
# tilbudsfrys (26.12.2026, Frodes bestilling «Legg inn som vakt» og «et eget
# felt i syklusbordet som varsler naar et shipping segment eller annen raavare
# beveger seg likt med moensteret som ga avkastning paa toerrbulk i 21 og tank i
# 22»): hvem staar billig OG med fryst tilbud samtidig, fra
# kontekst_tilbudsfrys.py. To foetter, og begge maa staa over 60. Kontekst, ikke
# en skaar og ikke et signal. Ankrene i feltet er toerrbulk 2020 og tank 2022,
# altsaa slik moensteret saa ut da det betalte.
# aksjefrys (26.12.2026, Frodes bestilling «Bygg aksjefeltet»): aksjebeinet i
# tilbudsfrysen, fra kontekst_aksjefrys.py. Hvilke selskaper staar i et fryst
# segment OG prises under sine egne eiendeler, maalt som EV mot driftsmidler
# med ETT tall-sett per selskap fra samme regnskap. Kontekst, ikke en skaar og
# ikke et signal. Feltet merker selv de aktivalette selskapene, der EV mot
# driftsmidler ikke kan sammenlignes med et riggselskaps.
FORBUDT = ("alu_tilbud",)
# Felt som skal baeres videre hvis de faller bort (rutinens punkt 5).
BEVAR_TOPP = ("ettersp", "cot", "trend", "rate", "rigg_b", "instrumenter")
BEVAR_SCORES = ("B", "B1", "B2", "B_forhold", "B_aar")
MIN_SEGMENTER = 20          # under dette skrives ingenting


def _tall(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def _fersk(dato, idag, dager=10):
    try:
        return (idag - dt.date.fromisoformat(str(dato)[:10])).days <= dager
    except Exception:
        return False


# ------------------------------------------------------------------ kravene
def krav_segment(sid, d):
    """Returnerer None hvis filen bestaar, ellers grunnen som tekst.
    Samme krav som onsdagsrutinens punkt 3."""
    if not isinstance(d, dict):
        return "ikke et objekt"
    s = d.get("series")
    if not isinstance(s, list) or len(s) < 6:
        return "series mangler eller har under 6 punkter"
    if not d.get("last_obs"):
        return "last_obs mangler"
    if not isinstance(d.get("instrumenter"), list) or not d["instrumenter"]:
        return "instrumenter mangler eller er tom"
    sc = d.get("scores") or {}
    if sid.startswith("ship_"):
        if not any(p.get("real") != p.get("nom") for p in s):
            return "ingen punkt har real forskjellig fra nom (deflatoren mangler)"
    else:
        for f in ("A", "Ad", "Ar"):
            if not _tall(sc.get(f)):
                return f"scores.{f} er ikke et tall"
    if sid == "laks":
        if not sc.get("observasjon") or sc.get("flagg"):
            return "laks skal ha observasjon sann og flagg usann"
        if not _tall((d.get("laks") or {}).get("margin")):
            return "laks.margin er ikke et tall"
    return None


def krav_kontekst(sid, d, idag_idx):
    """Segmenter som bygges av en kontekstmodul i roten, utenfor Championens
    frosne filer: gullgruvene (miners.json) og fra 09.12.2026 masse
    (masse.json). Samme krav for begge; meldingene er de samme som foer."""
    if not isinstance(d, dict) or d.get("id") != sid:
        return f"id er ikke {sid}"
    if not isinstance(d.get("series"), list) or len(d["series"]) < 6:
        return "series mangler eller har under 6 punkter"
    if not isinstance(d.get("instrumenter"), list) or not d["instrumenter"]:
        return "instrumenter mangler"
    sc = d.get("scores") or {}
    for f in ("A", "Ad", "Ar"):
        if not _tall(sc.get(f)):
            return f"scores.{f} er ikke et tall"
    if not sc.get("observasjon") or sc.get("flagg"):
        return f"{sid} skal ha observasjon sann og flagg usann"
    if str(d.get("laget", ""))[:10] != idag_idx:
        return f"laget {d.get('laget')} er ikke samme dato som index.json"
    return None


def krav_miners(d, idag_idx):
    return krav_kontekst("miners", d, idag_idx)


# Kontekstsegmentene, i den rekkefoelgen de legges i data.json.
KONTEKST_SEGMENTER = ("miners", "masse")


def krav_marked(mid, d, idag, idag_idx):
    """Samme krav som rutinens punkt 6b til 6l."""
    if not isinstance(d, dict):
        return "ikke et objekt"
    if d.get("id") != mid:
        return f"id er {d.get('id')!r}, ventet {mid!r}"
    if mid == "vix":
        if not _tall(d.get("verdi")):
            return "verdi er ikke et tall"
        return None if _fersk(d.get("t"), idag) else f"t {d.get('t')} er eldre enn 10 dager"
    if mid == "dollar":
        ok = [k for k in ("dxy", "usdnok")
              if isinstance(d.get(k), dict) and _tall(d[k].get("verdi")) and _fersk(d[k].get("t"), idag)]
        return None if ok else "verken dxy eller usdnok har ferskt tall"
    if mid == "endringer":
        return None if (d.get("uke") or {}).get("ny_dato") else "uke.ny_dato mangler"
    if mid == "helse":
        return None if isinstance(d.get("rader"), list) and d["rader"] else "rader er tom"
    # de ferske kontekstfilene: samme dato som index.json
    datokrav = {"gass_b": ("endring_12m_logpst",), "laks_biomasse": ("dB",),
                "regime": (), "uran_kontrakt": ("kontrakt", "spot"), "handel": (),
                "indekser_d": (), "tilstand": (), "volpersentil": (),
                "tilbudsfrys": (), "aksjefrys": ()}
    if mid in datokrav:
        for f in datokrav[mid]:
            if not _tall(d.get(f)):
                return f"{f} er ikke et tall"
        if mid == "gass_b" and not (_tall(d.get("B")) or d.get("B") is None):
            return "B er verken tall eller null"
        if mid == "laks_biomasse" and not (isinstance(d.get("serie"), list) and d["serie"]):
            return "serie er tom"
        if mid == "regime":
            if not isinstance(d.get("vekst"), dict) or not isinstance(d.get("sjokk"), dict):
                return "vekst eller sjokk er ikke objekter"
            if not (isinstance(d.get("serie"), list) and d["serie"]):
                return "serie er tom"
        if mid == "uran_kontrakt" and not (isinstance(d.get("serie"), list) and d["serie"]):
            return "serie er tom"
        if mid == "indekser_d":
            ind = d.get("indekser")
            if not (isinstance(ind, list) and ind and all(isinstance(x.get("serie"), list) and x["serie"]
                                                          for x in ind)):
                return "indekser mangler eller har tom serie"
        if mid == "handel":
            if not (isinstance(d.get("liste"), list) and len(d["liste"]) >= 10):
                return "liste har under 10 rader"
            if not d.get("evidens"):
                return "evidens mangler"
        if mid == "tilstand":
            mk = d.get("markeder")
            if not (isinstance(mk, list) and mk):
                return "markeder mangler eller er tom"
            for x in mk:
                for skala in ("syklus", "kort"):
                    if not isinstance(x.get(skala), dict) or not x[skala].get("retning"):
                        return f"{x.get('marked')} mangler {skala}"
        if mid == "volpersentil":
            rr = d.get("raavarer")
            if not (isinstance(rr, list) and len(rr) >= 10):
                return "raavarer mangler eller har under 10 rader"
            for x in rr:
                if not _tall(x.get("persentil")):
                    return f"{x.get('navn')} mangler persentil"
        if mid == "aksjefrys":
            rr = d.get("rader")
            if not (isinstance(rr, list) and len(rr) >= 8):
                return "rader mangler eller har under 8 linjer"
            for x in rr:
                if not x.get("ticker"):
                    return "en linje mangler ticker"
                # Et tall uten forankring er et tall fra blandede perioder.
                if x.get("ev_ppe") is not None and not x.get("forankret_paa"):
                    return f"{x.get('ticker')} har ev_ppe uten forankret_paa"
            u = d.get("utvalg")
            if not (isinstance(u, list) and len(u) >= 5):
                return "utvalg mangler eller har under 5 linjer"
            if [x.get("plass") for x in u] != list(range(1, len(u) + 1)):
                return "utvalget er ikke sammenhengende rangert fra 1"
            for x in u:
                if x.get("nivaa") not in (1, 2, 3, 4, 9):
                    return f"{x.get('ticker')} har ukjent nivaa {x.get('nivaa')!r}"
        if mid == "tilbudsfrys":
            rr = d.get("rader")
            if not (isinstance(rr, list) and len(rr) >= 8):
                return "rader mangler eller har under 8 linjer"
            for x in rr:
                if not _tall(x.get("raatall")):
                    return f"{x.get('navn')} mangler raatall"
                if x.get("tilstand") not in (
                        "begge føtter", "fryst, men ikke billig",
                        "billig, men tilbudet svarer", "ingen av delene",
                        "ufullstendig"):
                    return f"{x.get('navn')} har ukjent tilstand {x.get('tilstand')!r}"
        # kontekst_tilstand, volpersentil, tilbudsfrys og handel stempler med
        # «oppdatert», de andre med «laget».
        STEMPEL_OPPDATERT = ("handel", "tilstand", "volpersentil", "tilbudsfrys",
                             "aksjefrys")
        stempel = d.get("oppdatert") if mid in STEMPEL_OPPDATERT else d.get("laget")
        navn = "oppdatert" if mid in STEMPEL_OPPDATERT else "laget"
        if str(stempel or "")[:10] != idag_idx:
            return f"{navn} {stempel} er ikke samme dato som index.json"
    return None


# ------------------------------------------------------------------ bevaring
def bevar(ny, gml):
    """Legger tilbake felt som finnes i gml og mangler i ny. Returnerer
    listen over hva som ble baaret videre."""
    if not isinstance(gml, dict):
        return []
    tatt = []
    for f in BEVAR_TOPP:
        if f in gml and gml[f] not in (None, [], {}) and not ny.get(f):
            ny[f] = gml[f]
            tatt.append(f)
    s_ny, s_gml = ny.setdefault("scores", {}), gml.get("scores") or {}
    for f in BEVAR_SCORES:
        if _tall(s_gml.get(f)) and s_ny.get(f) is None:
            s_ny[f] = s_gml[f]
            tatt.append(f"scores.{f}")
    return tatt


# ------------------------------------------------------------------ bygg
def _les(lager, sti):
    try:
        t = lager.les(sti)[0]
        return json.loads(t) if t else None
    except Exception:
        return None


def bygg(lager, naa=None, note=print):
    naa_dt = naa or dt.datetime.now(OSLO)
    idag = naa_dt.date()
    idx = _les(lager, "index.json")
    if not idx or not idx.get("oppdatert"):
        raise RuntimeError("index.json mangler eller har ingen oppdatert")
    idag_idx = str(idx["oppdatert"])[:10]
    forrige = _les(lager, FIL) or {}
    f_seg = (forrige.get("segments") or {})
    f_mk = (forrige.get("marked") or {})

    segments, marked, avvist, bevart = {}, {}, [], []

    for sid in list(idx.get("segmenter") or []) + list(SKIP):
        d = _les(lager, f"segments/{sid}.json")
        grunn = "filen mangler" if d is None else krav_segment(sid, d)
        if grunn:
            avvist.append({"dok": f"segments/{sid}", "grunn": grunn,
                           "forrige_baaret_videre": sid in f_seg})
            if sid in f_seg:
                segments[sid] = f_seg[sid]
            continue
        tatt = bevar(d, f_seg.get(sid))
        if tatt:
            bevart.append({"dok": f"segments/{sid}", "felt": tatt})
        segments[sid] = d

    for ks in KONTEKST_SEGMENTER:
        mn = _les(lager, f"{ks}.json")
        grunn = "filen mangler" if mn is None else krav_kontekst(ks, mn, idag_idx)
        if grunn:
            avvist.append({"dok": f"segments/{ks}", "grunn": grunn,
                           "forrige_baaret_videre": ks in f_seg})
            if ks in f_seg:
                segments[ks] = f_seg[ks]
        else:
            segments[ks] = mn

    kilder = {"vix": "marked.json", "dollar": "dollar.json", "endringer": "endringer.json",
              "helse": "helse.json", "gass_b": "gass_b.json",
              "laks_biomasse": "laks_biomasse.json", "regime": "regime.json",
              "uran_kontrakt": "uran_kontrakt.json", "handel": "handel.json",
              "indekser_d": "indekser_d.json", "tilstand": "tilstand.json",
              "volpersentil": "volpersentil.json",
              # Lagt til 26.12.2026. Manglet foerst, og da ville kilder[mid]
              # gitt KeyError paa neste ukeskjoering, fordi id-ene var lagt i
              # MARKED uten oppslag her. Fanget ved aa kjoere hele bygg(), ikke
              # bare krav_marked, som var det eneste som var proevd.
              "tilbudsfrys": "tilbudsfrys.json",
              "aksjefrys": "aksjefrys.json"}
    for mid in MARKED:
        d = _les(lager, kilder[mid])
        grunn = "filen mangler" if d is None else krav_marked(mid, d, idag, idag_idx)
        if grunn:
            avvist.append({"dok": f"marked/{mid}", "grunn": grunn,
                           "forrige_baaret_videre": mid in f_mk})
            if mid in f_mk:
                marked[mid] = f_mk[mid]
            continue
        marked[mid] = d

    # Sperre: IAI-data skal aldri i et offentlig repo.
    for f in FORBUDT:
        assert f not in marked and f not in segments, \
            f"{f} skal aldri i {FIL}: IAI-tall til personlig bruk, repoet er offentlig"

    ekte = [s for s in segments.values() if (s.get("series") or [])]
    if len(ekte) < MIN_SEGMENTER:
        raise RuntimeError(f"bare {len(ekte)} segmenter bestod, under grensen {MIN_SEGMENTER}; "
                           "skriver ingenting")

    ut = {"id": "data", "laget": naa_dt.strftime("%Y-%m-%d %H:%M"),
          "laget_tz": "Europe/Oslo",
          "index_oppdatert": idx["oppdatert"],
          "ny_dato": ((marked.get("endringer") or {}).get("uke") or {}).get("ny_dato"),
          "om": ("Satt sammen av dashbord/bygg.py av filene i repoet. Onsdagsrutinen "
                 "kopierer den inn i dashbordets database; siden selv kan ikke hente "
                 "den (sandkassen stanser all ekstern henting, maalt 18.11.2026). "
                 "marked/alu_tilbud ligger ALDRI her (IAI-tall, personlig bruk) og "
                 "skrives bare for haand til databasen."),
          "antall": {"segments": len(segments), "marked": len(marked)},
          "avvist": avvist, "bevart": bevart,
          "segments": segments, "marked": marked}
    note(f"   bygg {FIL}: {len(segments)} segmenter, {len(marked)} markedsdokumenter, "
         f"{len(avvist)} avvist, {len(bevart)} bevart")
    for a in avvist:
        note(f"      avvist {a['dok']}: {a['grunn']}"
             + (" (forrige baaret videre)" if a["forrige_baaret_videre"] else " (INGEN forrige)"))
    for b in bevart:
        note(f"      bevart {b['dok']}: {', '.join(b['felt'])}")
    return ut


def kjor(lager, note=print, naa=None):
    try:
        ut = bygg(lager, naa, note)
        tekst = json.dumps(ut, ensure_ascii=False, separators=(",", ":")) + "\n"
        gml, sha = lager.les(FIL)
        if gml is None:
            lager.opprett(FIL, tekst)
        elif gml != tekst:
            lager.erstatt(FIL, tekst, sha)
        else:
            note(f"   bygg {FIL}: uendret")
            return
        note(f"   bygg {FIL}: skrevet ({len(tekst)} tegn)")
    except Exception as e:
        note(f"   bygg {FIL} feilet: {type(e).__name__}: {str(e)[:120]}")


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import shadow_oos as so
    rot = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ut = bygg(so.LokalLager(rot, rot))
    print(json.dumps({k: v for k, v in ut.items() if k not in ("segments", "marked")},
                     ensure_ascii=False, indent=1))
    if "--skriv" in sys.argv:
        p = os.path.join(rot, FIL)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(
            json.dumps(ut, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"\nskrev {FIL} ({os.path.getsize(p)} byte)")
