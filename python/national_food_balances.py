"""National grain supply context from a dated FAOSTAT Food Balances (2010-) CSV.

Run from repository root:
  python python/national_food_balances.py --source /path/to/normalized.csv --sha256 HASH --out results/national_food_balances
  python python/national_food_balances.py --self-test

No modification of the archived pilot or SHEAF/FoodShockCascade inputs.
See https://www.fao.org/faostat/en/#data/FBS and
https://www.fao.org/4/x9892e/x9892e04.htm for source and ratio definitions.
Jameel methodology: https://jameelindex.mit.edu/methodology.
"""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

CROPS = {2511: "wheat", 2514: "maize", 2807: "rice"}
ELEMENTS = {5511: "production", 5611: "imports", 5911: "exports", 5301: "domestic_supply"}
YEARS = [2019, 2020, 2021]
KEY = ["fao_code", "crop", "year"]
FIELDS = list(ELEMENTS.values())
COLS = ["Area Code", "Area", "Item Code", "Item", "Element Code", "Year", "Unit", "Value", "Flag"]


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def extract(source):
    chunks = []
    for q in pd.read_csv(source, encoding="utf-8-sig", chunksize=250000, usecols=COLS):
        q = q[q["Year"].isin(YEARS) & q["Item Code"].isin(CROPS)
              & q["Element Code"].isin(ELEMENTS)].copy()
        chunks.append(q)
    q = pd.concat(chunks, ignore_index=True)
    if q.empty or not q.Unit.eq("1000 t").all():
        raise ValueError("Empty extraction or unexpected FBS units")
    if set(q["Item Code"]) != set(CROPS) or set(q["Year"]) != set(YEARS):
        raise ValueError("Incomplete crop/year coverage; require modern FBS including rice 2807")
    if q.duplicated(["Area Code", "Item Code", "Year", "Element Code"]).any():
        raise ValueError("Duplicate source keys")
    q["crop"] = q["Item Code"].map(CROPS)
    q["element"] = q["Element Code"].map(ELEMENTS)
    q = q.rename(columns={"Area Code": "fao_code", "Area": "fbs_area", "Year": "year"})
    q["quantity_t"] = pd.to_numeric(q.Value, errors="raise") * 1000
    q.loc[q.Flag.eq("M"), "quantity_t"] = np.nan
    if q.quantity_t.lt(0).any() or np.isinf(q.quantity_t).any():
        raise ValueError("Negative or infinite supply/trade quantities")
    return q


def annual(q):
    p = q.pivot(index=KEY, columns="element", values="quantity_t").reindex(columns=FIELDS)
    flags = q.pivot(index=KEY, columns="element", values="Flag").reindex(columns=FIELDS)
    p.columns = [f"{c}_t" for c in FIELDS]
    flags.columns = [f"{c}_flag" for c in FIELDS]
    names = q[KEY + ["fbs_area"]].drop_duplicates()
    if names.duplicated(KEY).any():
        raise ValueError("Conflicting FAOSTAT area labels")
    return ratios(p.join(flags).reset_index().merge(names, on=KEY, validate="one_to_one"))


def ratios(p):
    p = p.copy()
    prod, imp, exp, supply = [p[f"{c}_t"] for c in FIELDS]
    denom = prod + imp - exp
    p["apparent_supply_excluding_stocks_t"] = denom
    p["idr_excluding_stocks"] = imp / denom.where(denom.gt(0))
    p["ssr_excluding_stocks"] = prod / denom.where(denom.gt(0))
    p["gross_import_to_domestic_supply"] = imp / supply.where(supply.gt(0))
    p["net_import_to_domestic_supply"] = (imp - exp) / supply.where(supply.gt(0))
    p["production_to_domestic_supply"] = prod / supply.where(supply.gt(0))
    p["exports_to_domestic_supply"] = exp / supply.where(supply.gt(0))
    p["missing_balance_component"] = p[[f"{c}_t" for c in FIELDS]].isna().any(axis=1)
    p["idr_above_one"] = p.idr_excluding_stocks.gt(1)
    p["nonpositive_apparent_supply"] = denom.le(0)
    p["nonpositive_reported_supply"] = supply.le(0)
    # Ratios may exceed one (e.g., re-exports); do not clip.
    # These are gross accounting ratios, not traced domestic consumption shares.
    return p


def window(annual_rows):
    cols = [f"{c}_t" for c in FIELDS]
    p = annual_rows.groupby(["fao_code", "crop"], as_index=False)[cols].sum(min_count=3)
    p = ratios(p)
    # Report 3-year totals; ratios of totals equal ratios of complete means.
    p["window"] = "2019-2021 totals"
    return p


def attach(pilot, a, w):
    if pilot.duplicated(["intersection_id", "crop"]).any():
        raise ValueError("Pilot must contain unique intersection/crop rows")
    pilot = pilot.copy()
    pilot["fao_code"] = pd.to_numeric(pilot.fao_code, errors="raise").astype("Int64")
    a = a[a.year.eq(2020)].drop(columns="year")
    a = a.rename(columns={c: "fbs2020_" + c for c in a if c not in ["fao_code", "crop"]})
    w = w.rename(columns={c: "fbs2019_2021_" + c for c in w if c not in ["fao_code", "crop"]})
    p = pilot.merge(a, on=["fao_code", "crop"], how="left", validate="many_to_one", indicator="_fbs_match")
    p = p.merge(w, on=["fao_code", "crop"], how="left", validate="many_to_one")
    p["fbs_join_status"] = np.select(
        [p.is_residual, p.fao_code.isna(), p._fbs_match.eq("left_only")],
        ["unassigned_boundary", "missing_fao_code", "no_fbs_match"],
        default="provisional_territorial_match")
    # Keep cross-source ratios alongside spatial shares, never multiply paddy
    # production by milled-product balance ratios to infer realized food flows.
    for c in p.columns:
        if c.startswith(("fbs2020_", "fbs2019_2021_")):
            p.loc[p.is_residual, c] = np.nan
    return p.drop(columns="_fbs_match")


def self_test():
    p = pd.DataFrame({"production_t": [80, 100, 0, np.nan, 0],
                      "imports_t": [40, 60, 0, 1, 20],
                      "exports_t": [20, 120, 0, 0, 10],
                      "domestic_supply_t": [110, 40, 0, 1, 10]})
    r = ratios(p)
    assert np.isclose(r.idr_excluding_stocks.iloc[0], .4)
    assert np.isclose(r.ssr_excluding_stocks.iloc[0], .8)
    assert np.isclose(r.gross_import_to_domestic_supply.iloc[0], 40/110)
    assert r.idr_above_one.iloc[1] and np.isclose(r.idr_excluding_stocks.iloc[1], 1.5)
    assert pd.isna(r.idr_excluding_stocks.iloc[2])
    assert pd.isna(r.idr_excluding_stocks.iloc[3])
    assert np.isclose(r.idr_excluding_stocks.iloc[4], 2)
    a = pd.concat([p.iloc[[0]].assign(fao_code=1, crop="wheat", year=y) for y in YEARS])
    assert np.isclose(window(a).idr_excluding_stocks.iloc[0], .4)
    assert pd.isna(window(a.iloc[:2]).idr_excluding_stocks.iloc[0])
    print("PASS: synthetic ratios, re-exports, zero/missing denominators and complete windows")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--sha256")
    parser.add_argument("--pilot", type=Path, default=Path("watershed_report/tables/integrated_grain_rows.csv"))
    parser.add_argument("--out", type=Path, default=Path("results/national_food_balances"))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.source or not args.sha256:
        parser.error("--source and --sha256 are required for empirical runs")
    digest = sha256(args.source)
    if digest != args.sha256.lower():
        raise ValueError("Source checksum mismatch")
    q = extract(args.source)
    a = annual(q)
    w = window(a)
    p = attach(pd.read_csv(args.pilot), a, w)
    args.out.mkdir(parents=True, exist_ok=True)
    paths = {"source_grain_extract.csv": q, "annual_balances.csv": a,
             "three_year_balances.csv": w, "basin_country_supply_context.csv": p}
    for name, frame in paths.items():
        frame.to_csv(args.out/name, index=False)
    manifest = {"source": args.source.name, "source_sha256": digest,
                "pilot_sha256": sha256(args.pilot), "years": YEARS, "item_codes": CROPS,
                "element_codes": ELEMENTS, "quantity_unit": "metric tons",
                "rice_basis": "FBS rice and products; not MapSPAM raw paddy",
                "annual_rows_including_aggregates": len(a),
                "pilot_rows": len(p), "join_status": p.fbs_join_status.value_counts().to_dict(),
                "missing_balance_components": int(a.missing_balance_component.sum()),
                "idr_above_one": int(a.idr_above_one.sum()),
                "outputs": {name: sha256(args.out/name) for name in paths},
                "note": "Provisional national context only. Not Jameel scores or observed basin food flows."}
    (args.out/"manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    print(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
