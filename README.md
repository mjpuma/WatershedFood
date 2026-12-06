<p align="center">
  <img src="Watershed%20Food%20Systems%20Emblem.png" alt="Watershed Food Systems emblem" width="320">
</p>

# WatershedFood

Research software for watershed–national agricultural accounting, irrigation, population, and international food-system context.

**Research status:** exploratory 12-basin structural pilot, not a validated hazard or food-insecurity model.

- [46-page pilot report](watershed_report/Watersheds_Food_Systems_Research_Report.pdf) and [reproduction instructions](watershed_report/README.md)
- [Full methodology](docs/FOOD_SYSTEM_TYPOLOGY.md), [MapSPAM verification](docs/MAPSPAM_VERIFICATION.md), [historical pilot record](docs/RBFST_PILOT_RESULTS_REPORT.md)
- [Integrated grain data](watershed_report/tables/integrated_grain_rows.csv), [figure index](watershed_report/tables/figure_index.json)
- [Migration and lineage](MIGRATION.md)
- [Climate research companion repository](https://github.com/mjpuma/CMIP_RiverBasin)

## Reproduce the archived pilot offline

Use Python 3.13. Create a virtual environment, install `watershed_report/requirements.txt`, verify `watershed_report/SHA256SUMS.txt`, then run `python watershed_report/analyze.py` and `python watershed_report/build_report.py`. The original archived files remain available from Git history; use a temporary copy for reruns. No bulk FAOSTAT or global raster download is required for this reproduction.

The live source workflows are manually dispatched. Historical workflow dependencies have been replaced with checksum-verified, frozen pilot artifacts, not new-run outputs. See [Python documentation](python/README.md) before refreshing source data. For raw FAOSTAT use `FAOSTAT_DATA_DIR` and `FAOSTAT_SNAPSHOT` (default 2026-11-19). AgriMate and SHEAF are not modified.

## FoodNutritionDB energy reporting

The [FoodNutritionDB reporter](https://github.com/mjpuma/FoodNutritionDB/blob/fe397b5b00f0402e2688efc5798130115d51447d/docs/model-energy-reporting.md#watershedfood) adds illustrative kcal equivalents to a new CSV without changing the watershed model or its outputs. From this repository, with FoodNutritionDB checked out alongside it:

```sh
python ../FoodNutritionDB/scripts/report_model_energy.py watershed \
  watershed_report/tables/integrated_grain_rows.csv watershed_energy.csv \
  --paddy-scenario watershed_rice_pilot
```

This named scenario supplies U.S. and Cambodian paddy-to-milled recovery factors. Unsupported rows are retained with a reason, not a zero.

See [Research Model Connections](https://mjpuma.github.io/model-connections.html) for the cross-project map.
