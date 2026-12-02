# ---------------------------------------------------------------------------
# Tester for shadow_oos.py (punkt 46 og 47 i dokumentet). Kjoeres lokalt mot
# dagens filer i repoet, uten nett og uten aa skrive til repoet:
#
#   python test_shadow_oos.py
#
# Alt skrives til en midlertidig mappe. Testene virker ogsaa med pytest.
# ---------------------------------------------------------------------------

import datetime as dt
import glob, json, os, shutil, tempfile

os.environ["KONTEKST_AV"] = "1"     # ingen nettkall til kontekstfilene i testene (07.10.2026)
import shadow_oos as so
import shadow_utfall as su          # fase 2, utfallene (12.11.2026)
import shadow_protokoll as sp       # avgjoerelsesreglene (02.12.2026)

ROT = os.path.dirname(os.path.abspath(__file__))
UTC = dt.timezone.utc


def _naa(d, kl="06:40:00"):
    return dt.datetime.fromisoformat(f"{d} {kl}").replace(tzinfo=UTC)


# Det shadow selv skriver, leses aldri fra repoet: der ligger de ekte
# kjoeringene fra 07.10.2026, og testene skal starte fra tom logg.
# Ekte Challengere i repoet holdes ogsaa utenfor (rettet 07.10.2026): ellers
# kjoerer testene dem naar de spoler fram til deres startdato, med nettkall.
SKJULT = (so.HENDELSER, so.UTFALL, so.MANIFEST, "shadow/snapshots/", "shadow/inndata/",
          "config/challengers/", "shadow/raadata/")


def _skjult(sti):
    sti = sti.replace("\\", "/")
    return any(sti == s or (s.endswith("/") and (sti + "/").startswith(s)) for s in SKJULT)


class TestLager(so.LokalLager):
    """Som LokalLager, men ser ikke repoets egne shadow-utdata."""

    def _sti(self, sti):
        u = os.path.join(self.ut, sti)
        return u if os.path.exists(u) or _skjult(sti) else os.path.join(self.inn, sti)

    def liste(self, mappe):
        if not _skjult(mappe):
            return super().liste(mappe)
        p = os.path.join(self.ut, mappe)
        return sorted(f for f in os.listdir(p) if os.path.isfile(os.path.join(p, f))) if os.path.isdir(p) else []


def _lager():
    """Testlageret faar sin egen Champion-config med start 07.10.2026 (samme
    regler og kode som i repoet), saa testdatoene staar fast uansett hvilken
    Champion som er i drift (12.10.2026: v1.1 fra 14.10)."""
    ut = tempfile.mkdtemp(prefix="shadow_test_")
    l = TestLager(ROT, ut)
    k = so.lag_konfig(ROT, "test", created_at="2026-10-05", effective_from="2026-10-07")
    l._skriv(so.KONFIG, json.dumps(k, ensure_ascii=False, indent=1) + "\n")
    l._skriv(so.REGISTER, so.til_csv([{"model_id": so.MODELL, "created_at": "2026-10-05",
                                       "effective_from": "2026-10-07", "parent_model": None, "status": "champion",
                                       "specification_hash": k["metadata"]["specification_hash"],
                                       "code_commit": "test", "data_schema_version": so.SCHEMA,
                                       "config_file": so.KONFIG, "notes": "test"}], so.F_REGISTER))
    return l


def _osebx(tk):
    kurs = {"OSEBX.OL": (2067.06, "NOK"), "IWDA.L": (146.98, "USD"), "NOKUSD=X": (0.1043, "USD")}
    k, v = kurs.get(tk, (None, None))
    return {"kurs": k, "valuta": v, "kursdato": "2026-10-05", "utbytte": []}


def _kjor(lager, d, kl="06:40:00", oppdatert=None):
    """Kjoerer som om prisinnhentingen gikk samme dag (eller paa `oppdatert`)."""
    idx = json.loads(_les(lager, "index.json"))
    idx["oppdatert"] = f"{oppdatert or d} 06:27:00"
    lager._skriv("index.json", json.dumps(idx, ensure_ascii=False))
    return so.kjor(lager, ROT, naa=_naa(d, kl), run_event="test", note=lambda *a: None, kursfunk=_osebx)


def _les(lager, sti):
    return lager.les(sti)[0]


def _dato_med_alle_data():
    """Snapshotdato for test_no_future_data, utledet fra dataene i repoet.

    De andre testene pinner 2026-10-07, og det er riktig for dem: de maaler
    reglene, og da maa datoen staa fast. Denne testen maaler noe annet, at
    ingenting i snapshotet er fra ETTER snapshotdatoen, og da maa datoen ligge
    paa eller etter de ferskeste dataene i repoet. Med en fast dato i fortiden
    feiler den saa snart innhentingen har gaatt noen ganger til: den brakk
    11.11.2026, da skipssegmentene fikk last_obs 2026-11, altsaa en maaned
    etter 2026-10-07. Det var dataene som var ferske, ikke shadow som skrev
    fremtid (funnet 11.11.2026, rettet 12.11.2026).

    Datoen er den foerste onsdagen paa eller etter det ferskeste av:
      - foerste dag i den nyeste observasjonsmaaneden i segments/ (segmentrader
        har last_obs som maaned, og testen sammenligner maaned mot maaned), og
      - den nyeste kursdatoen i logg/kurser_uke.csv (instrumentrader har full
        dato).
    Onsdag fordi shadow-uken starter der (so.UKEDAG_START).
    """
    nyeste = "0000-01-01"
    for f in sorted(glob.glob(os.path.join(ROT, "segments", "*.json"))):
        with open(f, encoding="utf-8") as fh:
            lo = json.load(fh).get("last_obs")
        if lo:
            nyeste = max(nyeste, lo[:7] + "-01")
    k = os.path.join(ROT, "logg", "kurser_uke.csv")
    if os.path.exists(k):
        with open(k, encoding="utf-8") as fh:
            for r in so.fra_csv(fh.read()):
                if r.get("kursdato"):
                    nyeste = max(nyeste, r["kursdato"][:10])
    d = dt.date.fromisoformat(nyeste)
    return d + dt.timedelta(days=(so.UKEDAG_START - d.weekday()) % 7)


def _endre_segment(lager, sid, fn):
    d = json.loads(_les(lager, f"segments/{sid}.json"))
    fn(d)
    lager._skriv(f"segments/{sid}.json", json.dumps(d, ensure_ascii=False))


def test_ikke_foer_start():
    l = _lager()
    assert _kjor(l, "2026-10-06") is None
    assert l.liste(so.SNAP_MAPPE) == []
    assert _les(l, so.MANIFEST) is None


def test_uken_starter_onsdag():
    assert so.periodenokkel(dt.date(2026, 10, 7)) == "2026-W41"      # onsdag
    assert so.periodenokkel(dt.date(2026, 10, 12)) == "2026-W41"     # mandag etter
    assert so.periodenokkel(dt.date(2026, 10, 13)) == "2026-W41"     # tirsdag etter
    assert so.periodenokkel(dt.date(2026, 10, 14)) == "2026-W42"
    l = _lager()
    assert _kjor(l, "2026-10-07") == "ok"
    # kjoering for haand mandag tar ikke plassen til onsdag 14.10
    assert _kjor(l, "2026-10-12", "10:00:00", oppdatert="2026-10-12") == "hoppet_over"
    assert _kjor(l, "2026-10-14") == "ok"
    assert l.liste(so.SNAP_MAPPE) == ["2026-W41.csv", "2026-W42.csv"]


def test_venter_paa_onsdagsoppdateringen():
    l = _lager()
    # onsdag, men prisene er fra forrige uke: ingenting skrives
    assert _kjor(l, "2026-10-07", "05:00:00", oppdatert="2026-09-30") == "venter"
    assert l.liste(so.SNAP_MAPPE) == []
    assert _kjor(l, "2026-10-07") == "ok"
    man = so.fra_csv(_les(l, so.MANIFEST))
    assert [m["status"] for m in man] == ["venter_paa_onsdagsoppdatering", "ok"]
    assert so.kontroller(l) == []


def test_snapshots_are_immutable():
    l = _lager()
    assert _kjor(l, "2026-10-07") == "ok"
    sti = f"{so.SNAP_MAPPE}/2026-W41.csv"
    foer = _les(l, sti)
    assert foer and len(so.fra_csv(foer)) > 50
    # ny kjoering samme uke, med endrede tall: snapshotet skal staa
    _endre_segment(l, "kobber", lambda d: d["scores"].update(A=99.9))
    assert _kjor(l, "2026-10-08", "12:00:00") == "hoppet_over"
    assert _les(l, sti) == foer
    # neste uke: ny fil, den gamle uendret
    assert _kjor(l, "2026-10-14") == "ok"
    assert _les(l, sti) == foer
    assert so.kontroller(l) == []
    man = so.fra_csv(_les(l, so.MANIFEST))
    assert [m["status"] for m in man] == ["ok", "hoppet_over_uke_finnes", "ok"]
    # manipulert gammelt snapshot skal oppdages
    l._skriv(sti, foer.replace(so.MODELL, "champion_vX", 1))
    assert any("snapshot endret" in a for a in so.kontroller(l))


def test_hendelser_kan_ikke_skrives_om():
    l = _lager()
    _kjor(l, "2026-10-07")
    _kjor(l, "2026-10-14")
    t = _les(l, so.HENDELSER)
    l._skriv(so.HENDELSER, t + "")       # uendret er ok
    assert so.kontroller(l) == []
    linjer = t.splitlines(keepends=True)
    if len(linjer) > 1:
        l._skriv(so.HENDELSER, linjer[0] + "".join(linjer[2:]))
        assert any("hendelser endret" in a for a in so.kontroller(l))


def test_legg_til_er_bare_tillegg():
    l = _lager()
    so.legg_til_rader(l, "shadow/x.csv", ["a", "b"], [{"a": 1, "b": None}])
    so.legg_til_rader(l, "shadow/x.csv", ["a", "b"], [{"a": 2, "b": True}])
    assert _les(l, "shadow/x.csv") == "a,b\n1,\n2,true\n"
    try:
        so.legg_til_rader(l, "shadow/x.csv", ["a", "c"], [{"a": 3, "c": 1}])
        assert False, "skulle feilet paa ny overskrift"
    except RuntimeError:
        pass
    try:
        l.opprett("shadow/x.csv", "noe annet")
        assert False, "opprett skulle feilet"
    except so.FinnesAllerede:
        pass


def test_no_future_data():
    l = _lager()
    d = _dato_med_alle_data()                      # se _dato_med_alle_data
    _kjor(l, d.isoformat())
    rader = so.fra_csv(_les(l, f"{so.SNAP_MAPPE}/{so.periodenokkel(d)}.csv"))
    assert rader, f"ingen rader i snapshotet for {so.periodenokkel(d)}"
    for r in rader:
        sd = r["snapshot_date"]
        assert r["available_from"] <= sd
        if r["observation_date"]:
            assert r["observation_date"][:7] <= sd[:7] and r["observation_date"][:10] <= sd, r["snapshot_id"]
        if r["price_date"]:
            assert r["price_date"] <= sd


def test_null_er_ikke_null():
    l = _lager()
    _kjor(l, "2026-10-07")
    rader = so.fra_csv(_les(l, f"{so.SNAP_MAPPE}/2026-W41.csv"))
    seg = {r["segment"]: r for r in rader if r["level"] == "segment"}
    assert all(r["S"] == "" for r in seg.values())                 # S er ikke operativ
    assert all(r["strong_candidate"] == "" for r in seg.values())
    assert seg["ship_vlcc"]["A_raw"] == ""
    assert "S" in seg["brent"]["missing_fields"]
    ref = {r["instrument"]: r for r in rader if r["level"] == "benchmark"}
    assert sorted(ref) == ["IWDA.L", "OSEBX.OL"]
    assert ref["OSEBX.OL"]["currency"] == "NOK" and ref["IWDA.L"]["currency"] == "USD"
    assert ref["IWDA.L"]["instrument_price"] == "146.98"


def test_c_stengt_er_ikke_kjoepbar():
    l = _lager()
    _kjor(l, "2026-10-07")
    for r in so.fra_csv(_les(l, f"{so.SNAP_MAPPE}/2026-W41.csv")):
        if r["level"] != "instrument":
            continue
        if r["C_status"] == "stengt":
            assert r["instrument_eligible"] == "false" and r["reason_if_not_eligible"] == "C stengt"
        elif r["inverse"] == "false":
            assert r["instrument_eligible"] == "true", r["snapshot_id"]      # ogsaa ukjent C


def test_reproduserbar():
    """Punkt 47: samme inndata, kode og konfig gir samme snapshot."""
    l = _lager()
    idx = json.loads(_les(l, "index.json"))
    segs = [json.loads(_les(l, f"segments/{s}.json")) for s in idx["segmenter"] + so.SKIP]
    inn = {"index": idx, "segmenter": segs, "kurser": [], "helse": json.loads(_les(l, "helse.json"))}
    a = so.til_csv(so.bygg_snapshot(inn, dt.date(2026, 10, 7), "2026-10-07 06:40:00", "r", []), so.F_SNAP)
    b = so.til_csv(so.bygg_snapshot(inn, dt.date(2026, 10, 7), "2026-10-07 06:40:00", "r", []), so.F_SNAP)
    assert so.sha256(a) == so.sha256(b)


def test_bunnsone_episode_og_c_exit():
    """Kunstig bunnsone i nikkel: inngang, fortsettelse, C-stenging, utgang,
    og at en ny bunnsone innen tolv maaneder ikke blir ny episode."""
    l = _lager()
    _kjor(l, "2026-10-07")
    seg0 = json.loads(_les(l, "segments/nikkel.json"))
    tk = next(i["ticker"] for i in seg0["instrumenter"] if not i.get("omvendt"))

    def inn(d):
        d["scores"].update(flagg=True, oppsikt=False, A=85.0, Ad=82.0)
        d["series"][-1]["flagg"] = True
        for i in d["instrumenter"]:
            if i["ticker"] == tk:
                i["port"] = "aapen"
    _endre_segment(l, "nikkel", inn)
    _kjor(l, "2026-10-14")
    _endre_segment(l, "nikkel", lambda d: [i.update(port="stengt") for i in d["instrumenter"] if i["ticker"] == tk])
    _kjor(l, "2026-10-21")

    def ut(d):
        d["scores"].update(flagg=False)
        d["series"][-1]["flagg"] = False
    _endre_segment(l, "nikkel", ut)
    _kjor(l, "2026-10-28")
    _endre_segment(l, "nikkel", inn)
    _kjor(l, "2026-11-04")
    h = [x for x in so.fra_csv(_les(l, so.HENDELSER)) if x["segment"] == "nikkel"]
    ev = [(x["event_date"], x["event"]) for x in h]
    assert ("2026-10-14", "bottom_zone_enter") in ev
    assert ("2026-10-14", "hypothetical_entry") in ev
    assert ("2026-10-21", "bottom_zone_continue") in ev
    assert ("2026-10-21", "C_forced_exit") in ev
    assert ("2026-10-28", "bottom_zone_exit") in ev
    assert ("2026-11-04", "bottom_zone_reentry_no_new_episode") in ev
    assert sum(1 for x in h if x["event"] == "hypothetical_entry") == 1
    e = next(x for x in h if x["event"] == "hypothetical_entry")
    assert e["macro_cluster_id"] == "cluster_2026_10" and e["investable_signal"] == "true"
    assert int(e["n_instruments"]) >= int(e["n_eligible"]) >= 1
    assert so.kontroller(l) == []


def test_klynge_regnes_fra_foerste_inngang():
    """Innganger dag 0, 147 og 287: kjedet ville gitt én klynge (140 dager
    mellom de to siste). Regelen fra klyngens foerste inngang gir to."""
    l = _lager()
    _kjor(l, "2026-10-07")

    def flagg(paa):
        def fn(d):
            d["scores"].update(flagg=paa, oppsikt=False)
            d["series"][-1]["flagg"] = paa
        return fn
    for sid, inn, ut in (("nikkel", "2026-10-14", "2026-10-21"), ("sink", "2027-03-10", "2027-03-17"),
                         ("kakao", "2027-07-28", "2027-08-04")):
        _endre_segment(l, sid, flagg(True))
        _kjor(l, inn)
        _endre_segment(l, sid, flagg(False))
        _kjor(l, ut)
    e = {x["segment"]: x["macro_cluster_id"] for x in so.fra_csv(_les(l, so.HENDELSER))
         if x["event"] == "hypothetical_entry"}
    assert e == {"nikkel": "cluster_2026_10", "sink": "cluster_2026_10", "kakao": "cluster_2027_07"}, e
    assert so.kontroller(l) == []


def test_kodeendring_merkes():
    k = json.loads(open(os.path.join(ROT, so.KONFIG), encoding="utf-8").read())
    assert so.kodeavvik(k, ROT) == [], "kodefilene i repoet er endret etter frysing"
    tmp = tempfile.mkdtemp(prefix="shadow_kode_")
    for f in so.KODEFILER:
        shutil.copy(os.path.join(ROT, f), tmp)
    with open(os.path.join(tmp, "priser.py"), "a", encoding="utf-8") as f:
        f.write("\n# endring\n")
    assert so.kodeavvik(k, tmp) == ["priser.py"]


TERSKEL75 = '''
def snapshot(champion_rader, kontekst):
    ut = []
    for r in champion_rader:
        r = dict(r)
        if r["level"] == "segment" and r["observation_only"] != "true" and r["A_raw"] and r["A_detrended"]:
            bz = float(r["A_raw"]) >= 75 and float(r["A_detrended"]) >= 75
            r["bottom_zone"] = bz
            r["watch"] = float(r["A_raw"]) >= 75 and not bz
        ut.append(r)
    return ut
'''


def _challenger(l, kode=TERSKEL75, eff="2026-10-14", cid="challenger_test_terskel75"):
    import shadow_challenger as sc
    p = os.path.join(tempfile.mkdtemp(prefix="shadow_ch_"), "regel.py")
    open(p, "w", encoding="utf-8").write(kode)
    spes = {"id": cid, "effective_from": eff, "hypothesis": "lavere terskel gir flere og like gode episoder",
            "changed_variables": ["bunnsone terskel 75"], "unchanged_variables": ["alt annet"],
            "primary_endpoint": "24m", "expected_direction": "lik eller hoeyere", "decision_rule": "test",
            "modul": p}
    return sc.registrer(ROT, spes, dt.date(2026, 10, 5), l)


def test_challenger_egen_gren():
    import shadow_challenger as sc
    l = _lager()
    k = _challenger(l)
    for eff in ("2026-10-15", "2026-09-30"):            # torsdag, og en onsdag som har vaert
        try:
            _challenger(l, eff=eff, cid="challenger_x")
            assert False, f"skulle feilet for {eff}"
        except ValueError:
            pass
    try:
        _challenger(l)
        assert False, "samme id to ganger"
    except so.FinnesAllerede:
        pass
    _kjor(l, "2026-10-07")
    assert l.liste("shadow/snapshots/challenger_test_terskel75") == []        # foer startdato
    champ = _les(l, f"{so.SNAP_MAPPE}/2026-W41.csv")
    _kjor(l, "2026-10-14")
    assert l.liste("shadow/snapshots/challenger_test_terskel75") == ["2026-W42.csv"]
    assert _les(l, f"{so.SNAP_MAPPE}/2026-W41.csv") == champ

    def lav(d):
        d["scores"].update(A=77.0, Ad=78.0, flagg=False, oppsikt=False)
    _endre_segment(l, "nikkel", lav)
    _kjor(l, "2026-10-21")
    h = so.fra_csv(_les(l, so.HENDELSER))
    ch = {(x["segment"], x["event"]) for x in h if x["model_version"] == k["model"]["id"]}
    cp = {(x["segment"], x["event"]) for x in h if x["model_version"] == so.MODELL}
    assert ("nikkel", "hypothetical_entry") in ch and ("nikkel", "hypothetical_entry") not in cp
    assert so.kontroller(l) == []
    assert so.kontroller(l, modell=k["model"]["id"], konfigsti=f"{sc.MAPPE}/{k['model']['id']}.json") == []


def test_challenger_feil_rammer_ikke_champion():
    l = _lager()
    _challenger(l, kode="def snapshot(r, k):\n    raise RuntimeError('feil i regelen')\n")
    _kjor(l, "2026-10-07")
    assert _kjor(l, "2026-10-14") == "ok"
    assert l.liste(so.SNAP_MAPPE) == ["2026-W41.csv", "2026-W42.csv"]
    assert so.kontroller(l) == []


def test_config_og_register():
    l = so.LokalLager(ROT, ROT)
    k = json.loads(_les(l, so.KONFIG))
    assert so.spesifikasjonshash(k) == k["metadata"]["specification_hash"]
    reg = {r["model_id"]: r for r in so.fra_csv(_les(l, so.REGISTER))}
    assert reg[so.MODELL]["specification_hash"] == k["metadata"]["specification_hash"]
    assert k["model"]["effective_from"] == "2026-10-14" and k["model"]["parent_model"] == "champion_v1_0"
    assert "champion_v1_0" in reg                      # forrige Champion staar i registeret
    assert not so.kodeavvik(k, ROT), "frosne kodefiler avviker fra config"


# ---------------------------------------------------------------- fase 2, utfall
# Tester for shadow_utfall.py (12.11.2026), med kjente tall saa svaret kan
# regnes for haand. Protokollen som bruker tallene staar i
# notater/champion_evaluering.md.
#
#   TEST.OL    NOK, usd_per_enhet 0,10 (10 NOK per USD)
#              100 -> 110 med utbytte 5 -> 120, altsaa
#              andeler *= 1 + 5/110 og avkastning = 1,0454545 * 1,20 - 1
#   TEST.TO    CAD, 50 i begge ender, usd_per_enhet 0,72 -> 0,80,
#              altsaa 0,1111111 bare av valutaen
#   TEST.DEAD  NOK, serien slutter foer modning, saa den er avnotert
U_SIGNAL = dt.date(2025, 1, 8)
U_MOD3 = su.pluss_mnd(U_SIGNAL, 3)
U_NAA = dt.datetime(2025, 5, 1, 12, tzinfo=su.OSLO)
U_UKE_S = so.periodenokkel(U_SIGNAL)
U_UKE_M = so.periodenokkel(U_MOD3)
U_KURS = [
    (U_UKE_S, "2025-01-08", "TEST.OL", 100, "NOK", "2025-01-07", 0, 0.10),
    (U_UKE_S, "2025-01-08", "TEST.TO", 50, "CAD", "2025-01-07", 0, 0.72),
    (U_UKE_S, "2025-01-08", "TEST.DEAD", 200, "NOK", "2025-01-07", 0, 0.10),
    ("2025-W07", "2025-02-12", "TEST.OL", 110, "NOK", "2025-02-11", 5, 0.10),
    ("2025-W07", "2025-02-12", "TEST.TO", 50, "CAD", "2025-02-11", 0, 0.72),
    ("2025-W07", "2025-02-12", "TEST.DEAD", 190, "NOK", "2025-02-11", 0, 0.10),
    (U_UKE_M, "2025-04-09", "TEST.OL", 120, "NOK", "2025-04-08", 0, 0.10),
    (U_UKE_M, "2025-04-09", "TEST.TO", 50, "CAD", "2025-04-08", 0, 0.80),
]
U_PAPIRER = (("TEST.OL", True), ("TEST.TO", True), ("TEST.DEAD", True))
U_FELT = ["uke", "dato", "ticker", "segmenter", "kurs", "valuta", "kursdato",
          "utbytte", "usd_per_enhet"]


def _u_kursfil():
    linjer = [",".join(U_FELT)]
    for uke, dato, tk, kurs, val, kd, ub, upe in U_KURS:
        linjer.append(",".join(str(x) for x in
                               (uke, dato, tk, "brent", kurs, val, kd, ub, upe)))
    return chr(10).join(linjer) + chr(10)


def _u_snapshot(uke, ref_kurs, papirer):
    rader = [{"snapshot_id": "x|" + uke + "|brent|" + tk, "snapshot_date": "2025-01-08",
              "iso_week": uke, "model_version": so.MODELL, "segment": "brent",
              "instrument": tk, "level": "instrument", "currency": "NOK",
              "instrument_price": "100",
              "instrument_eligible": "true" if kjop else "false"}
             for tk, kjop in papirer]
    rader.append({"snapshot_id": "x|" + uke + "|-|IWDA.L", "snapshot_date": "2025-01-08",
                  "iso_week": uke, "model_version": so.MODELL, "segment": "",
                  "instrument": "IWDA.L", "level": "benchmark", "currency": "USD",
                  "instrument_price": str(ref_kurs)})
    return so.til_csv(rader, so.F_SNAP)


def _u_lager(papirer=U_PAPIRER, ref_s=100, ref_m=110, med_modning=True):
    l = _lager()
    l._skriv(so.HENDELSER, so.til_csv([{
        "event_id": "e1", "model_version": so.MODELL, "event_date": U_SIGNAL.isoformat(),
        "iso_week": U_UKE_S, "segment": "brent", "instrument": "",
        "event": "hypothetical_entry", "snapshot_id": "x", "run_id": "r1",
        "episode_id": "ep1", "new_episode": "true", "macro_cluster_id": "k1",
        "commodity_signal": "true", "investable_signal": "true"}], so.F_EVENT))
    l._skriv(so.UTFALL, ",".join(so.F_OUTCOME) + chr(10))
    l._skriv(su.KURSER, _u_kursfil())
    l._skriv("shadow/snapshots/" + so.MODELL + "/" + U_UKE_S + ".csv",
             _u_snapshot(U_UKE_S, ref_s, papirer))
    if med_modning:
        l._skriv("shadow/snapshots/" + so.MODELL + "/" + U_UKE_M + ".csv",
                 _u_snapshot(U_UKE_M, ref_m, papirer))
    return l


def _naer(a, b, tol=1e-5):
    return a is not None and abs(a - b) < tol


def test_utfall_regnestykket():
    """Utbytte reinvestert, valuta regnet om, segmentet likt vektet."""
    nye = su.utfall(_u_lager(), U_NAA, note=lambda *a: None)
    assert {r["horizon"] for r in nye} == {3}, "bare 3 mnd skal vaere modnet"
    pap = {r["instrument"]: r for r in nye if r["instrument"]}
    assert _naer(pap["TEST.OL"]["instrument_return"], (1 + 5 / 110) * 1.20 - 1), \
        pap["TEST.OL"]["instrument_return"]
    assert _naer(pap["TEST.TO"]["instrument_return"], 0.80 / 0.72 - 1), \
        pap["TEST.TO"]["instrument_return"]
    seg = [r for r in nye if not r["instrument"]][0]
    ventet = ((1 + 5 / 110) * 1.20 - 1 + 0.80 / 0.72 - 1 + (190 / 200 - 1)) / 3
    assert _naer(seg["portfolio_return"], ventet), seg["portfolio_return"]
    assert _naer(seg["benchmark_return"], 0.10), seg["benchmark_return"]
    assert _naer(seg["excess_return"], ventet - 0.10, 1e-4), seg["excess_return"]
    assert seg["portfolio_id"] == "k1"


def test_utfall_avnotert():
    """Et papir som slutter aa handles faar status, ikke et gjettet tall."""
    nye = su.utfall(_u_lager(), U_NAA, note=lambda *a: None)
    d = [r for r in nye if r["instrument"] == "TEST.DEAD"][0]
    assert d["outcome_status"] == "avnotert" and d["delisting"] == "true", d
    seg = [r for r in nye if not r["instrument"]][0]
    assert seg["outcome_status"] == "delvis", seg["outcome_status"]


def test_utfall_bare_modne():
    """Foer horisonten er modnet skrives ingenting, aldri et delvis tall."""
    assert su.utfall(_u_lager(), dt.datetime(2025, 2, 1, tzinfo=su.OSLO),
                     note=lambda *a: None) == []


def test_utfall_idempotent():
    """Samme kjoering to ganger legger ikke til rader paa nytt."""
    l = _u_lager()
    su.kjor(l, note=lambda *a: None, naa=U_NAA)
    n1 = len(so.fra_csv(_les(l, so.UTFALL)))
    su.kjor(l, note=lambda *a: None, naa=U_NAA)
    assert n1 > 0 and len(so.fra_csv(_les(l, so.UTFALL))) == n1


def test_utfall_ingen_kjoepbare():
    """Ingen kjoepbare papirer er et resultat, ikke manglende data."""
    nye = su.utfall(_u_lager(papirer=(("TEST.OL", False),)), U_NAA, note=lambda *a: None)
    assert len(nye) == 1 and nye[0]["outcome_status"] == "ingen_kjopbare", nye


def test_utfall_referanse_mangler():
    """Mangler referansen, staar meravkastningen tom i stedet for aa gjettes."""
    nye = su.utfall(_u_lager(med_modning=False), U_NAA, note=lambda *a: None)
    seg = [r for r in nye if not r["instrument"]][0]
    assert seg["benchmark_return"] is None and seg["excess_return"] is None, seg


def test_utfall_bare_tillegg():
    """Overskriften staar, filen slutter med linjeskift, og en feil kaster ikke."""
    l = _u_lager()
    su.kjor(l, note=lambda *a: None, naa=U_NAA)
    t = _les(l, so.UTFALL)
    assert t.split(chr(10))[0] == ",".join(so.F_OUTCOME)
    assert t.endswith(chr(10))

    class Daarlig:
        def les(self, sti):
            raise RuntimeError("nede")

    meld = []
    su.kjor(Daarlig(), note=meld.append)
    assert any("feilet" in m for m in meld), meld


# --------------------------------------------------------------- protokollen
# Tester for shadow_protokoll.py (02.12.2026): avgjoerelsesreglene i avsnitt 5
# av notater/champion_evaluering.md. Radene lages for haand, fordi
# shadow/shadow_outcomes.csv er tom og skal vaere det til foerste inngang.


def _p_rad(klynge, mer, seg="jernmalm", hor=24, modnet="2028-11-01", inngang="hypothetical_entry",
           status="ok", papir=""):
    return {"event_id": f"{so.MODELL}|2026-11-01|{seg}|-|{inngang}", "model_version": so.MODELL,
            "segment": seg, "instrument": papir, "portfolio_id": klynge, "signal_date": "2026-11-01",
            "horizon": str(hor), "maturity_date": modnet,
            "excess_return": "" if mer is None else str(mer), "outcome_status": status}


def _p_klynger(mer_per_klynge, hor=24):
    """En rad per klynge, modningsdatoene i samme rekkefoelge som listen."""
    return [_p_rad(f"k{i + 1}", m, hor=hor, modnet=f"20{28 + i}-11-01")
            for i, m in enumerate(mer_per_klynge)]


def test_protokoll_klyngen_er_snittet_og_d95_er_utenfor():
    """Klyngen er snittet av segmentene, og d95-inngangene teller ikke."""
    rader = [_p_rad("k1", 0.10, seg="jernmalm"), _p_rad("k1", 0.30, seg="henryhub"),
             _p_rad("k9", -0.50, seg="kull", inngang="hypothetical_entry_d95")]
    ks = sp.klynger(rader)
    assert len(ks) == 1, [k["id"] for k in ks]
    assert abs(ks[0]["meravkastning"] - 0.20) < 1e-9, ks[0]
    assert ks[0]["segmenter"] == ["henryhub", "jernmalm"]


def test_protokoll_varsel_ved_tre_men_ikke_forkastet():
    """Tre klynger med negativ median gir varsel, og forkaster ingenting."""
    d = sp.dom(sp.klynger(_p_klynger([-0.05, -0.02, 0.01])))
    assert d["varsel"] is True and d["status"] == "ikke avgjort", d
    assert any("5a" in b for b in d["begrunnelse"]), d["begrunnelse"]


def test_protokoll_forkastet_naar_begge_kravene_holder():
    """Fem klynger, negativ median og hoeyst en som slo: forkastet."""
    d = sp.dom(sp.klynger(_p_klynger([-0.20, -0.10, -0.05, -0.02, 0.03])))
    assert d["status"] == "forkastet", d
    assert d["slo_fem"] == 1 and d["median_fem"] < 0, d


def test_protokoll_ikke_forkastet_naar_bare_ett_krav_holder():
    """Negativ median er ikke nok: to av fem som slo, og regelen staar."""
    d = sp.dom(sp.klynger(_p_klynger([-0.20, -0.10, -0.05, 0.02, 0.03])))
    assert d["status"] == "ikke avgjort" and d["slo_fem"] == 2, d


def test_protokoll_bestaatt_krever_bade_antall_og_stoerrelse():
    """Fem av seks som slo OG median minst 10 prosentpoeng."""
    god = sp.dom(sp.klynger(_p_klynger([0.30, 0.25, 0.20, 0.15, 0.12, -0.05])))
    assert god["status"] == "bestaatt", god
    assert any("ikke «bevist»" in b.lower() for b in god["begrunnelse"]), god["begrunnelse"]
    # samme antall, men medianen er for liten
    smaa = sp.dom(sp.klynger(_p_klynger([0.09, 0.08, 0.07, 0.06, 0.05, -0.01])))
    assert smaa["status"] == "ikke avgjort" and smaa["slo_seks"] == 5, smaa


def test_protokoll_reglene_brukes_paa_de_foerste_n():
    """En god sjette klynge opphever ikke forkastingen fra de fem foerste."""
    d = sp.dom(sp.klynger(_p_klynger([-0.20, -0.10, -0.05, -0.02, 0.03, 0.90])))
    assert d["status"] == "forkastet", d
    assert d["median_alle"] is not None and d["median_alle"] > d["median_fem"], d


def test_protokoll_uten_kjoepbart_papir_staar_i_nevneren():
    """Klyngen telles, men den har ingen avkastning og ingen plass i medianen."""
    rader = _p_klynger([0.10, 0.20]) + [_p_rad("k3", None, status="ingen_kjopbare", modnet="2030-11-01")]
    d = sp.dom(sp.klynger(rader))
    assert d["n_modne"] == 3 and d["n_med_tall"] == 2 and d["n_uten_kjopbart"] == 1, d
    assert abs(d["median_alle"] - 0.15) < 1e-9, d


def test_protokoll_sekundaere_avgjoer_ingenting():
    """3, 6 og 12 maaneder regnes, men dommen leser bare 24."""
    rader = _p_klynger([-0.40, -0.40, -0.40, -0.40, -0.40], hor=12)
    assert sp.dom(sp.klynger(rader))["status"] == "ikke avgjort"
    assert sp.sekundaert(rader)[12]["n"] == 5


def test_protokoll_skriver_ingenting_og_feiler_pent():
    """Modulen leser bare. En kilde som er nede gir en melding, ikke et kast."""
    l = _u_lager()
    foer = sorted(glob.glob(os.path.join(l.ut, "**", "*"), recursive=True))
    meld = []
    sp.kjor(l, note=meld.append)
    assert sorted(glob.glob(os.path.join(l.ut, "**", "*"), recursive=True)) == foer
    assert any("EVALUERINGSPROTOKOLLEN" in m for m in meld), meld

    class Daarlig:
        def les(self, sti):
            raise RuntimeError("nede")

    meld2 = []
    sp.kjor(Daarlig(), note=meld2.append)
    assert any("kunne ikke leses" in m for m in meld2), meld2


if __name__ == "__main__":
    feil = 0
    for navn, f in sorted(globals().items()):
        if navn.startswith("test_") and callable(f):
            try:
                f()
                print(f"OK    {navn}")
            except Exception as e:
                feil += 1
                print(f"FEIL  {navn}: {type(e).__name__}: {e}")
    print(f"\n{feil} feil")
    raise SystemExit(1 if feil else 0)
