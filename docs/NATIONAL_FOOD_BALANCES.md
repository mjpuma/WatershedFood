# National food balance context and trade vulnerability

## Scope

The 12-basin pilot contains 282 wheat, maize and rice intersection rows. The archived spatial shares and SHEAF network diagnostics are retained unchanged. Network weights have not been established as physical quantities; the import-to-total-network-weight ratio is not import dependence.

The additive national food balance layer uses the same FAOSTAT area code as the existing production benchmark, with provisional territorial matches explicitly retained. It uses modern FAOSTAT Food Balances (2010–) item groups 2511 (wheat and products), 2514 (maize and products), 2807 (rice and products). These are not the QCL raw-crop item codes. Food balance quantities in 1000 metric tons are converted to metric tons. Rice balances must not be directly equated with raw paddy production in MapSPAM.

## Accounting

For national FBS production P, gross imports M, gross exports X, and reported domestic supply D:

- IDR excluding stock changes = M/(P+M-X).
- SSR excluding stock changes = P/(P+M-X).
- Gross imports / reported domestic supply = M/D.
- Net imports / reported domestic supply = (M-X)/D.
- Production / reported domestic supply = P/D.
- Exports / reported domestic supply = X/D.

All ratios are fractions, not percentages. D includes the source's treatment of stock changes. Nonpositive denominators and missing inputs yield undefined values; no clipping or inference of consumption origin. Import and self-sufficiency ratios may exceed one; re-exports complicate interpretation. The 2019–2021 ratios use totals over complete three-year windows; 2020 is reported separately to align with MapSPAM. Food and feed-specific import dependence require utilization/origin assumptions and are not inferred here.

## Run

Use the existing shared FAOSTAT directory if a dated modern FBS snapshot is already available. The production-only QCL extract is insufficient. Download the normalized FBS CSV from [FAOSTAT](https://www.fao.org/faostat/en/#data/FBS) if necessary, preserve it outside the repository, and record the date and checksum in the snapshot inventory before running.

```sh
python python/national_food_balances.py --self-test
# Set FBS to the absolute path to the audited normalized CSV.
python python/national_food_balances.py --source "$FBS" \
  --sha256 "$(shasum -a 256 "$FBS" | cut -d ' ' -f 1)" \
  --out results/national_food_balances
```

For subsequent reproduction use the previously recorded checksum rather than recomputing an expected checksum from a potentially changed source. The script retains source flags, extracts annual data (including FAOSTAT reporting aggregates, not a country-only panel), calculates complete-window ratios, joins the archived basin-country grain rows and writes hashes and join diagnostics. Inspect provisional territorial matches and missing balance components before interpreting results. Empirical execution is pending the source CSV. Do not overwrite the archived report.

## Benchmark plan

FAO's [Food Balance Sheets handbook](https://www.fao.org/4/x9892e/x9892e04.htm) defines conventional stock-excluding IDR and SSR. On [23 November 2026](https://www.fao.org/statistics/highlights-archive/highlights-detail/food-balance-sheets-2010-2024/en), FAO announced a 2010–2024 update including published import dependency, exports-to-supply and sourcing flexibility indicators. Verify their exact definitions before comparison. Preserve the older production snapshot separately from any newer FBS vintage.

The [Jameel Index methodology](https://jameelindex.mit.edu/methodology) covers eight commodity groups and five national indicators. For this project, compare import dependency and, in a subsequent bilateral-trade step, the number of suppliers needed to cover 80% of imports. Also calculate supplier HHI from verified quantities. Verify bilateral coverage, physical units, commodity equivalents, reporting direction, source version and mapping before comparison. Do not interpret unit-agnostic network weights as tons. The Jameel composite and country-level food/feed indicators cannot be directly equated to our three-grain gross ratios. Compare matched years, geography, commodity scope and raw definitions; correlation is a descriptive benchmark, not independent validation of shared FAOSTAT/Comtrade inputs.

Jameel data access and reuse permissions are unresolved. A [methodology preprint](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5296304) identifies a [Harvard Dataverse DOI](https://doi.org/10.7910/DVN/OP7JUL), but its contents and terms have not been verified. Do not redistribute Jameel data or scrape its dashboard pending review. It is not a model dependency.

## Interpretation

Compare basin share of national crop production against national balance context as separate axes. A nationally dominant basin in a largely self-sufficient country and one in an import-dependent country may face different replacement constraints. Neither ratio establishes food security, actual basin-to-market flows, import replacement capacity or realized shock outcomes. No types or categorical thresholds are assigned yet. FoodShockCascade, SHEAF and the frozen pilot remain unmodified.
