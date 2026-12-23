# TILLEGG til sonde_kjor_ad_port: samme sammenligning, men med MAKROKLYNGE som
# enhet, slik Championens egen begrunnelse i priser.py gjorde det. Sonden min
# telte episoder PER SEGMENT, som er feil enhet: naar aluminium, kobber og sink
# flagger i samme kvartal, er det EN makrohendelse, ikke tre.
import numpy as np
import pandas as pd

MINN, HORISONT, TERSKEL, KLYNGE_MND = 60, 24, 80.0, 6


def pct_raa(y, minn=MINN):
    y = np.asarray(y, float); out = np.full(len(y), np.nan)
    for i in range(minn - 1, len(y)):
        out[i] = 1 - (y[: i + 1] <= y[i]).sum() / (i + 1)
    return out * 100


def pct_det(y, minn=MINN):
    y = np.asarray(y, float); n_tot = len(y)
    out = np.full(n_tot, np.nan); t = np.arange(n_tot, dtype=float)
    cy, cty = np.cumsum(y), np.cumsum(t * y)
    for i in range(minn - 1, n_tot):
        n = i + 1.0
        St = n * (n - 1) / 2; Stt = (n - 1) * n * (2 * n - 1) / 6
        nev = n * Stt - St * St
        if nev <= 0:
            continue
        b = (n * cty[i] - St * cy[i]) / nev
        a = (cy[i] - b * St) / n
        r = y[: i + 1] - (a + b * t[: i + 1])
        out[i] = 1 - (r <= r[i]).sum() / n
    return out * 100


d = pd.read_csv("serier/priser_mnd.csv")
panel = np.log(d.pivot_table(index="t", columns="segment", values="real").sort_index())
lp = panel.values; n = len(panel)
fram = np.full_like(lp, np.nan)
fram[:-HORISONT] = lp[HORISONT:] - lp[:-HORISONT]
with np.errstate(invalid="ignore"):
    kurv = np.nanmean(fram, axis=1)
mer = 100 * (fram - kurv[:, None])
mndnr = np.array([int(str(p)[:4]) * 12 + int(str(p)[5:7]) for p in panel.index])

inn = {"PA": [], "PK": []}
andel = {"PA": {}, "PK": {}}
for j, seg in enumerate(panel.columns):
    y = panel[seg].dropna()
    if len(y) < MINN + HORISONT + 12:
        continue
    idx = panel.index.get_indexer(y.index)
    A = np.full(n, np.nan); Ad = np.full(n, np.nan)
    A[idx] = pct_raa(y.values); Ad[idx] = pct_det(y.values)
    porter = {"PA": A >= TERSKEL, "PK": (A >= TERSKEL) & (Ad >= TERSKEL)}
    gyldig = ~np.isnan(A)
    for navn, p in porter.items():
        andel[navn][seg] = 100 * p[gyldig].mean()
        pm = p & (~np.isnan(mer[:, j]))
        for i in range(n):
            if pm[i] and (i == 0 or not p[i - 1]):
                inn[navn].append((int(mndnr[i]), seg, float(mer[i, j])))

print("ANDEL AV MAANEDENE PORTEN STAAR AAPEN (Championens innvending)")
print(f"   {'segment':<13}{'PA':>8}{'PK':>8}")
for seg in sorted(andel["PA"], key=lambda s: -andel["PA"][s])[:6]:
    print(f"   {seg:<13}{andel['PA'][seg]:>7.0f} %{andel['PK'][seg]:>7.0f} %")
print(f"   {'SNITT':<13}{np.mean(list(andel['PA'].values())):>7.0f} %"
      f"{np.mean(list(andel['PK'].values())):>7.0f} %")

print(f"\nMAKROKLYNGER (innganger innen {KLYNGE_MND} mnd = EN hendelse)")
print(f"   {'port':<6}{'segm.episoder':>15}{'makroklynger':>14}"
      f"{'klyngemedian':>15}{'andel over 0':>15}")
for navn in ("PA", "PK"):
    v = sorted(inn[navn])
    klynger, naa = [], []
    for mnr, seg, m in v:
        if naa and mnr - naa[0][0] > KLYNGE_MND:
            klynger.append(naa); naa = []
        naa.append((mnr, seg, m))
    if naa:
        klynger.append(naa)
    km = [float(np.median([x[2] for x in kl])) for kl in klynger]
    print(f"   {navn:<6}{len(v):>15}{len(klynger):>14}{np.median(km):>14.1f} %"
          f"{100 * np.mean([x > 0 for x in km]):>14.0f} %")
