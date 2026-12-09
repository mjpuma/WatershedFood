# Food-system analysis

Run from the repository root. `audit_basin_geometries.py` supplies shared GRDC geometry utilities. `food_production.py`, `basin_country_overlay.py` and `national_mapspam_production.py` perform live MapSPAM aggregation. `rbfst_*` and national-context scripts produce structural diagnostics; `faostat_national_production.py` reads the audited local production snapshot.

Install `python/requirements.txt` for the live analysis. Most live workflows use network sources; historical artifact-dependent workflows stage their exact archived inputs using `scripts/stage_pilot_artifact.py`. The archived full report is independent of those live workflows. To use a newer source snapshot, create a new dated artifact manifest and rerun upstream and downstream steps explicitly. Do not silently substitute input data.

## National physical supply and trade context

`national_food_balances.py` adds an independent, checksum-controlled modern FAOSTAT FBS layer for the archived three-grain pilot. See [national food balances and benchmarking](../docs/NATIONAL_FOOD_BALANCES.md) for the methodology, run instructions and Jameel Index comparison plan. Empirical results are pending the dated input CSV.
