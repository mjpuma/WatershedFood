"""Offline Phase 1 pilot; writes supplementary figures without altering archived report."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from phase1_metrics import profile, concentration, ORDERS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/phase1"
INPUT = ROOT/"watershed_report/inputs/overlay"

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(INPUT/"basin_crop_indicators.csv")
    x = pd.read_csv(INPUT/"intersection_crops.csv")
    x = x[(x.variable=="harvested_area") & (x.technology=="all")]
    assert not d.duplicated(["basin","crop"]).any()
    assert not x.duplicated(["basin","intersection_id","crop"]).any()
    crops = sorted(d.crop.unique())
    assert len(crops)==46 and d.basin.nunique()==12
    profiles, ranks, summary = [], [], []
    fig, axs = plt.subplots(4,3,figsize=(14,18),layout="constrained")
    fig2, ax2 = plt.subplots(figsize=(10,6),layout="constrained")
    fig3, ax3 = plt.subplots(figsize=(10,6),layout="constrained")
    for ax, (basin, g) in zip(axs.flat, d.groupby("basin")):
        a = g.set_index("crop").reindex(crops).harvested_area_ha.fillna(0)
        h = x[x.basin==basin].pivot(index="intersection_id",columns="crop",values="value").reindex(columns=crops)
        assert h.notna().all().all() and np.allclose(h.sum(),a,rtol=.001,atol=.01)
        p = a.sort_values(ascending=False)/a.sum()
        p = p[p>0]
        cum = p.cumsum()
        name = basin.replace("_"," ").title()
        s = concentration(a.values)
        summary.append(dict(basin=basin,area_ha=a.sum(),**s))
        for row in profile(h.values):
            profiles.append(dict(basin=basin,scale="jurisdiction",**row))
        for i,(crop,share) in enumerate(p.items()):
            ranks.append(dict(basin=basin,crop=crop,rank=i+1,area_ha=a[crop],share=share,cumulative=cum.iloc[i]))
        n=s["n90"]
        shown=p.iloc[:n]
        ax.barh(shown.index[::-1],100*shown.values[::-1])
        ax.set_xlim(0,65)
        ax.set_title(f"{name} | {n} crops to 90%")
        ax.set_xlabel("Share of harvested area (%)")
        ax2.plot(np.arange(1,len(p)+1),100*cum,label=name)
        pooled=profile(a.values[None,:])
        ax3.plot(range(len(ORDERS)),[z["gamma"] for z in pooled],marker="o",label=name)
    ax2.axhline(90,ls="--",color="gray")
    ax2.set(xlabel="Number of ranked crop categories",ylabel="Cumulative harvested area (%)",ylim=(0,101))
    ax3.set(xticks=range(len(ORDERS)),xticklabels=["0","1","2","4","∞"],xlabel="Hill order",ylabel="Effective crop categories")
    for ax in (ax2,ax3): ax.legend(ncol=2,fontsize=8)
    for f,name in [(fig,"15_ranked_composition"),(fig2,"15b_cumulative_concentration"),(fig3,"15c_hill_profiles")]:
        f.savefig(OUT/(name+".png"),dpi=200); f.savefig(OUT/(name+".pdf")); plt.close(f)
    pd.DataFrame(profiles).to_csv(OUT/"jurisdiction_hill_profiles.csv",index=False)
    pd.DataFrame(ranks).to_csv(OUT/"ranked_crop_composition.csv",index=False)
    pd.DataFrame(summary).to_csv(OUT/"concentration_summary.csv",index=False)
    print(pd.DataFrame(summary).to_string(index=False))

if __name__=="__main__": main()
