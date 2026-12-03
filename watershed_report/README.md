# Watershed–national food systems: exploratory pilot archive

2 December 2026. 12 basins; 46 crop categories; 282 grain intersection rows.

## Reproduce
Create a Python environment (the analysis used Python 3.13), install requirements.txt, then run `python analyze.py` and `python build_report.py` in this directory. Inputs are the compact, original workflow artifacts and the checksum-verified local FAOSTAT extract; source global rasters and bulk FAOSTAT are not included. No network access is needed for these two commands.

## Contents
- `inputs/`: compact inputs and source manifests; `world_display.geojson` is a simplified Natural Earth display-only background copied from the installed pyogrio fixture.
- `tables/`: integrated rows, basin summaries, threshold sensitivity, national agreement, global partition closure, screening and Spearman results.
- `figures/`: 37 figures in PNG and vector PDF (figure titles/definitions in `tables/figure_index.json`).
- `Watersheds_Food_Systems_Research_Report.pdf`: 46-page report.
- `analysis.log`: results and diagnostics.
- `SHA256SUMS.txt`: checksums of the archived files.

## Scientific scope
MapSPAM describes modeled agricultural allocations, not a census. Spatial shares use the same boundary geometry and source raster; FAOSTAT reporting-territory matches remain provisional. The 100 kt reporting screen is exploratory, not a vulnerability threshold. Trade weights are unit-agnostic, not physical trade or measured basin-to-market flows. Empirical exceedance curves describe the selected sample, not annual risk. Population is modeled. No global representativeness, causal effects, actual food insecurity or intervention efficacy are claimed.

## Source workflow IDs
CMIP_RiverBasin runs: 46996661865 national MapSPAM; 46938867254 bridge; 46786755986 full crop overlay; 46935462345 atlas; 46965302172 trade context; 46967249825 USDA benchmark.

AgriMate–SHEAF was not modified. Repository separation has not been executed.
