# C1 for RA, protokoll_ad_regimer.md §6 og B4.
# Nullhypotesen: RA slaar ikke R0 ut over det klynging alene gir.
# Maalt: differansen RA minus R0 paa gruppenivaa, paa 400 blokk-bootstrap.
import datetime as dt
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
MINN, HORISONT, SIM, BLOKK = 60, 24, 400, 12
rng = np.random.default_rng(20261223)
GRUPPER = [["aluminium","kobber","sink"],["bly"],["brent","wti"],["gold"],["henryhub"],
           ["jernmalm"],["kakao"],["kull"],["laks"],["nikkel"],["oljeservice"],
           ["palmeolje"],["tinn"],["ttf"],["uran"]]

def r0(y, minn=MINN):
    y=np.asarray(y,float); n_tot=len(y); out=np.full(n_tot,np.nan); t=np.arange(n_tot,dtype=float)
    cy,cty=np.cumsum(y),np.cumsum(t*y)
    for i in range(minn-1,n_tot):
        n=i+1.0; St=n*(n-1)/2; Stt=(n-1)*n*(2*n-1)/6; nev=n*Stt-St*St
        if nev<=0: continue
        b=(n*cty[i]-St*cy[i])/nev; a=(cy[i]-b*St)/n
        r=y[:i+1]-(a+b*t[:i+1]); out[i]=1-(r<=r[i]).sum()/n
    return out*100

def ra(y, minn=MINN):
    y=np.asarray(y,float); out=np.full(len(y),np.nan)
    for i in range(minn-1,len(y)): out[i]=1-(y[:i+1]<=y[i]).sum()/(i+1)
    return out*100

def spearman(x,y,minobs=30):
    m=(~np.isnan(x))&(~np.isnan(y))
    if m.sum()<minobs: return np.nan
    a=pd.Series(x[m]).rank().values; b=pd.Series(y[m]).rank().values
    if np.std(a)==0 or np.std(b)==0: return np.nan
    return float(np.corrcoef(a,b)[0,1])

def agg(per):
    g=[]
    for grp in GRUPPER:
        v=[per[s] for s in grp if s in per and not np.isnan(per[s])]
        if v: g.append(float(np.mean(v)))
    return float(np.mean(g)) if g else np.nan

def diff_ra_r0(panel):
    lp=panel.values; n=len(panel)
    fram=np.full_like(lp,np.nan)
    if n>HORISONT: fram[:-HORISONT]=lp[HORISONT:]-lp[:-HORISONT]
    with np.errstate(invalid="ignore"): kurv=np.nanmean(fram,axis=1)
    mer=fram-kurv[:,None]
    pa,pr={},{}
    for j,seg in enumerate(panel.columns):
        y=panel[seg].dropna()
        if len(y)<MINN+HORISONT+30: continue
        idx=panel.index.get_indexer(y.index)
        sa=np.full(n,np.nan); sr=np.full(n,np.nan)
        sa[idx]=ra(y.values); sr[idx]=r0(y.values)
        pa[seg]=spearman(sa,mer[:,j]); pr[seg]=spearman(sr,mer[:,j])
    return agg(pa)-agg(pr)

d=pd.read_csv("serier/priser_mnd.csv")
panel=np.log(d.pivot_table(index="t",columns="segment",values="real").sort_index())
ekte=diff_ra_r0(panel)
print(f"C1 FOR RA, kjoert {dt.datetime.now(ZoneInfo('Europe/Oslo')):%d.%m.%Y %H:%M} norsk tid")
print(f"   Ekte differanse RA minus R0 paa gruppenivaa: {ekte:+.3f}".replace(".",","))
avk=panel.diff(); sim=[]
for s in range(SIM):
    kol={}
    for seg in panel.columns:
        y=panel[seg].dropna(); r=avk[seg].dropna().values
        if len(r)<BLOKK*3: continue
        nb=int(np.ceil(len(r)/BLOKK)); st=rng.integers(0,len(r)-BLOKK,nb)
        r0s=np.concatenate([r[x:x+BLOKK] for x in st])[:len(r)]
        ny=np.concatenate([[y.values[0]],y.values[0]+np.cumsum(r0s)])
        kol[seg]=pd.Series(ny,index=y.index[:len(ny)])
    v=diff_ra_r0(pd.DataFrame(kol).reindex(panel.index))
    if not np.isnan(v): sim.append(v)
    if (s+1)%100==0: print(f"      {s+1} av {SIM}")
sim=np.array(sim); lo,hi=np.percentile(sim,[5,95])
print(f"\n   Bootstrap: median {np.median(sim):+.3f}, 5 til 95 % {lo:+.3f} til {hi:+.3f} (n={len(sim)})".replace(".",","))
print(f"\n   B4: {'OPPFYLT, RA ligger utenfor' if (ekte<lo or ekte>hi) else 'IKKE OPPFYLT'}")
