"""Native and nested-grid crop diversity from MapSPAM reported harvested area.

Uses exact fractional basin overlap, weights by harvested area, and preserves
the distinction between missing support and reported zero quantities.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import geopandas as gpd
import rasterio
from rasterio.windows import Window, from_bounds
import shapely
from phase1_metrics import profile
from food_production import BASE, CROPS
from audit_basin_geometries import IDS, OUT as GEOM

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/"results/phase1"
SCALES = (1, 3, 6, 12)

def aggregate(h, r, c, factor):
    keys = np.column_stack((r//factor,c//factor))
    _, inv = np.unique(keys, axis=0, return_inverse=True)
    out = np.zeros((inv.max()+1, h.shape[1]))
    np.add.at(out, inv, h)
    assert np.allclose(h.sum(axis=0),out.sum(axis=0),rtol=1e-10,atol=1e-6)
    return out

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    reference = pd.read_csv(ROOT/"watershed_report/inputs/overlay/basin_crop_indicators.csv")
    rows, checks, spatial = [], [], []
    url = BASE+"spam2020-harvested_area-all.tif"
    with rasterio.open(url) as src:
        assert src.crs.to_epsg()==4326 and src.count==46
        names = {v:k for k,v in CROPS.items()}
        crops = [names.get(x,x) for x in src.descriptions]
        assert len(set(crops))==46
        for basin in IDS:
            if basin not in set(reference.basin): continue
            geom = gpd.read_file(GEOM/(basin+".geojson")).geometry.iloc[0]
            w = from_bounds(*geom.bounds,transform=src.transform).round_offsets().round_lengths()
            w = Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
            tr = src.window_transform(w)
            rr,cc = np.indices((int(w.height),int(w.width))).reshape(2,-1)
            xx,yy = tr.c+cc*tr.a,tr.f+rr*tr.e
            cells = shapely.box(xx,yy+tr.e,xx+tr.a,yy)
            inside = shapely.intersects(cells,geom)
            rr,cc,cells = rr[inside],cc[inside],cells[inside]
            frac = shapely.area(shapely.intersection(cells,geom,grid_size=0))/abs(tr.a*tr.e)
            assert np.all((frac>=-1e-8)&(frac<=1+1e-8))
            keep=frac>0
            rr,cc,frac=rr[keep],cc[keep],np.clip(frac[keep],0,1)
            h=np.zeros((len(rr),46))
            valid=np.zeros_like(h,dtype=bool)
            for i,crop in enumerate(crops):
                a=src.read(i+1,window=w,masked=True).astype("float64").filled(np.nan)[rr,cc]
                ok=np.isfinite(a)&(a>=-1e30)
                assert (a[ok]>=0).all()
                valid[:,i]=ok
                h[ok,i]=a[ok]*frac[ok]
            expected=reference[reference.basin==basin].set_index("crop").reindex(crops).harvested_area_ha.fillna(0).values
            actual=h.sum(axis=0)
            for crop,a,e in zip(crops,actual,expected):
                checks.append(dict(basin=basin,crop=crop,actual_ha=a,archived_ha=e,passed=bool(np.isclose(a,e,rtol=.001,atol=.01))))
            pd.DataFrame(checks).to_csv(OUT/"grid_area_closure.csv",index=False)
            assert all(z["passed"] for z in checks),basin
            r=rr+int(w.row_off); c=cc+int(w.col_off)
            positive=h.sum(axis=1)>0
            for factor in SCALES:
                z=aggregate(h,r,c,factor)
                for d in profile(z):
                    rows.append(dict(basin=basin,factor=factor,nominal_arcminutes=5*factor,positive_units=int((z.sum(axis=1)>0).sum()),**d))
            # Crop-specific spatial concentration: effective number of native cells,
            # not physical land area or spatial autocorrelation.
            for i,crop in enumerate(crops):
                v=h[:,i]
                spatial.append(dict(basin=basin,crop=crop,area_ha=v.sum(),positive_cells=int((v>0).sum()),
                                    valid_cells=int(valid[:,i].sum()),effective_cells=float(v.sum()**2/(v@v)) if v.sum()>0 else None))
            print(basin,"closure passed",flush=True)
        manifest=dict(url=url,transform=list(src.transform),shape=src.shape,crops=crops,scales=SCALES,
                      note="Globally aligned nested angular grid; not equal-area. NoData contributes no reported allocation, not observed zero.")
    pd.DataFrame(rows).to_csv(OUT/"grid_hill_profiles.csv",index=False)
    pd.DataFrame(spatial).to_csv(OUT/"crop_spatial_concentration.csv",index=False)
    (OUT/"grid_manifest.json").write_text(json.dumps(manifest,indent=2))

if __name__=="__main__": main()
