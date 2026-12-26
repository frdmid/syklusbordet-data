# ---------------------------------------------------------------------------
# sonde_kjor_utflating_status: er trendstatus en nyttig INDIKASJON?
# Frodes presisering 26.12.2026: «Jeg trenger ingen strenge regler for denne
# strategien, men indikasjoner paa timing som unngaar aa kjoepe i fortsatt
# nedgang trend er bra».
#
# UTFORSKENDE. Skrevet ETTER at sonde_kjor_utflating falt paa egne kriterier,
# og redder ikke regelen der. Samme aksjer, samme data, samme tidsbehandling.
#
# UTVALG  Hver 21. handelsdag en aksje staar minst 40 % under toppen siste 504
#         dager (saa nedtrykt som kandidatene paa listen). Kjoep neste slutt.
# STATUS  FALLER  bunnen siste 252 dager er under 40 dager gammel OG
#                 50-dagerssnittet er lavere enn for 10 dager siden
#         DELVIS  ett av de to
#         FLATET  ingen av dem
# MAAL    andelen som paa 126 dager faller minst 20 % under kjoepskursen, og
#         avkastningen etter 126 og 252 dager. Like mye vekt paa hvert
#         kalenderaar som har alle tre statusene (minst 5 av hver).
#         Intervallet er 90 %, bootstrap paa aar.
# FEIL FUNNET ETTER FOERSTE KJOERING: vekten paa kalenderaar gir skjevhet mot
#   FLATET. Innen et aar som 2008 er FLATET ofte vaaren foer krasjet og FALLER
#   hoesten ved bunnen, saa sammenligningen kjenner aarets forloep. Tabellene
#   staar, men svaret leses av de to under («UTEN AARSSKJEVHET»):
#   SAMLET      alle maalinger likt, bootstrap der hele aar trekkes sammen
#   SAMME MND   FALLER mot FLATET innen samme kalendermaaned (minst 3 av hver)
# Skrives ogsaa delt paa aksjens svingninger, siden urolige aksjer faller
# oftere 20 % uansett trend.
# ---------------------------------------------------------------------------
from concurrent.futures import ThreadPoolExecutor
import json
import os
import numpy as np
import sonde_kjor_utflating as u

rng = np.random.default_rng(1)
with ThreadPoolExecutor(8) as ex:
    data = list(ex.map(u.hent, dict.fromkeys(u.AKSJER)))
R, par = [], []
for t, d, p in data:
    if d is None or len(p) < 760 or (np.abs(np.diff(np.log(p))) > np.log(5)).any():
        continue
    ok, b = u.flat(p)
    n50 = np.convolve(p, np.ones(50) / 50, "valid")
    lr = np.r_[0, np.diff(np.log(p))]
    for i in range(504, len(p) - 253, 21):
        if p[i] > 0.6 * p[i - 503:i + 1].max():
            continue
        ny, ned = i - b[i] < 40, n50[i - 49] < n50[i - 59]
        k = p[i + 1]
        R.append((d[i].year, int(ny) + int(ned), p[i + 1:i + 128].min() / k - 1 <= -.2,
                  100 * (p[i + 127] / k - 1), 100 * (p[i + 253] / k - 1), lr[i - 62:i + 1].std() * 252 ** .5 * 100, d[i].year * 12 + d[i].month - 1))
    for i in u.innslag(p):
        w = next((q for q in range(505) if ok[i + q]), None)
        par.append((d[i].year, w, p[i + 1] / p[i + w + 1]))
R = np.array(R, float)
navn = {0: "FLATET", 1: "DELVIS", 2: "FALLER"}


def tabell(X, tittel):
    aar = [y for y in np.unique(X[:, 0]) if all(((X[:, 0] == y) & (X[:, 1] == s)).sum() >= 5 for s in navn)]
    print(f"\n{tittel}: {len(X)} maalinger, {len(aar)} aar med alle tre")
    M = {s: np.array([[X[(X[:, 0] == y) & (X[:, 1] == s), 2].mean() * 100] +
                      [np.median(X[(X[:, 0] == y) & (X[:, 1] == s), c]) for c in (3, 4)] for y in aar]) for s in navn}
    ut = {}
    for s in navn:
        m = X[X[:, 1] == s]
        print(f"   {navn[s]}  n {len(m):5d}  faller 20 % til: {M[s][:,0].mean():4.1f} % (alle {100*m[:,2].mean():.1f})  "
              f"126 d {M[s][:,1].mean():+5.1f} %  252 d {M[s][:,2].mean():+5.1f} %")
        ut[navn[s]] = dict(n=len(m), videre_fall=M[s][:, 0].mean(), a126=M[s][:, 1].mean(), a252=M[s][:, 2].mean())
    D = M[2] - M[0]
    B = D[rng.integers(0, len(D), (5000, len(D)))].mean(1)
    lo, hi = np.percentile(B, [5, 95], axis=0)
    print("   FALLER minus FLATET: " + ", ".join(f"{x} {D[:,j].mean():+.1f} [{lo[j]:+.1f} {hi[j]:+.1f}]" for j, x in
                                               enumerate(("videre fall pp", "126 d", "252 d"))) +
          f". Mer videre fall i {(D[:,0]>0).sum()} av {len(D)} aar")
    ut["forskjell"] = dict(snitt=D.mean(0).tolist(), lav=lo.tolist(), hoy=hi.tolist(), aar=len(D), aar_mer_fall=int((D[:, 0] > 0).sum()))
    return ut


ut = {"alle": tabell(R, "ALLE")}
for nv, m in (("foer 2009", R[:, 0] < 2009), ("fra 2009", R[:, 0] >= 2009)):
    ut[nv] = tabell(R[m], nv)
q = np.quantile(R[:, 5], [1 / 3, 2 / 3])
for j, nv in enumerate(("rolige", "middels", "urolige")):
    ut[nv] = tabell(R[np.digitize(R[:, 5], q) == j], f"SVINGNINGER, {nv}")
print("\nUTEN AARSSKJEVHET, FALLER minus FLATET")
for nv, m in (("alle", R[:, 0] > 0), ("foer 2009", R[:, 0] < 2009), ("fra 2009", R[:, 0] >= 2009),
              ("uten 2008", R[:, 0] != 2008), ("uten 2008 og 2020", ~np.isin(R[:, 0], (2008, 2020)))):
    X = R[m]
    A = np.unique(X[:, 0])
    T = np.array([[[((X[:, 0] == y) & (X[:, 1] == s)).sum(), X[(X[:, 0] == y) & (X[:, 1] == s), 2].sum(),
                    np.log1p(np.maximum(X[(X[:, 0] == y) & (X[:, 1] == s), 4], -99) / 100).sum()] for s in (0, 2)] for y in A])
    def d(Z):
        Z = Z.sum(-3)
        return np.stack([100 * (Z[..., 1, j] / Z[..., 1, 0] - Z[..., 0, j] / Z[..., 0, 0]) for j in (1, 2)], -1)
    B = d(T[rng.integers(0, len(A), (5000, len(A)))])
    lo, hi = np.percentile(B, [5, 95], axis=0)
    e = d(T)
    W = []
    for mn in np.unique(X[:, 6]):
        g = X[X[:, 6] == mn]
        f0, f2 = g[g[:, 1] == 0], g[g[:, 1] == 2]
        if min(len(f0), len(f2)) >= 3:
            W.append((mn // 12, 100 * (f2[:, 2].mean() - f0[:, 2].mean()), np.median(f2[:, 4]) - np.median(f0[:, 4])))
    W = np.array(W)
    G = np.array([W[W[:, 0] == y, 1:].mean(0) for y in np.unique(W[:, 0])])
    gl, gh = np.percentile(G[rng.integers(0, len(G), (5000, len(G)))].mean(1), [5, 95], axis=0)
    print(f"   {nv:18s} SAMLET videre fall {e[0]:+.1f} pp [{lo[0]:+.1f} {hi[0]:+.1f}], 252 d snitt log {e[1]:+.1f} [{lo[1]:+.1f} {hi[1]:+.1f}]"
          f" | SAMME MND ({len(W)} mnd) videre fall {G[:,0].mean():+.1f} [{gl[0]:+.1f} {gh[0]:+.1f}], 252 d {G[:,1].mean():+.1f} [{gl[1]:+.1f} {gh[1]:+.1f}]")
    ut["uten_skjevhet_" + nv] = dict(samlet=e.tolist(), samlet_lav=lo.tolist(), samlet_hoy=hi.tolist(), mnd=G.mean(0).tolist(), mnd_lav=gl.tolist(), mnd_hoy=gh.tolist())
P = np.array(par, float)
print(f"\nKONTROLL av R1 i hovedsonden: kurs ved innslag delt paa kurs ved utflating, median {np.median(P[:,2]):.2f}, "
      f"billigere aa vente i {100*(P[:,2]>1).mean():.0f} % av innslagene. Etter aar: " +
      " ".join(f"{y:.0f}:{np.median(P[P[:,0]==y,2]):.2f}" for y in np.unique(P[:, 0]) if (P[:, 0] == y).sum() >= 10))
json.dump(ut, open(os.path.join(u.UT, "utflating_status.json"), "w"), indent=1)
