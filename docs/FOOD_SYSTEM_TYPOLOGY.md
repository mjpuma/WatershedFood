# River Basin Food-System Typology (RBFST)

**Research protocol v0.5 — 2 December 2026.** Proposed framework; no empirical types assigned. This consolidated protocol supersedes v0.1–v0.4. It distinguishes directly estimated agricultural structure, conditional production–demand balances, national food-system context, and observed or scenario-based flows.

**MapSPAM-based estimand (2 December 2026):** Agricultural characterization describes the published spatial allocations of MapSPAM 2020 v2r2, not an independent census of actual cultivation. Sum only valid reported quantities, weighted by basin overlap. An absent crop allocation contributes no reported quantity to the aggregate and to the fixed 46-category composition; this is an accounting convention, not an assertion that NoData is observed zero or that the crop is absent in reality. Preserve original masks and reported-allocation support separately. A basin with no reported positive harvested area has undefined diversity. Yield remains undefined at zero reported harvested area. Numerical verification is complete for the full-inventory conservation checks and original harvested-area conversion; source uncertainty and independent spatial validation remain limitations, not prerequisites for descriptive MapSPAM-based analysis. See [verification record](MAPSPAM_VERIFICATION.md).

## 1. Objective and first principles

A river basin is a hydrologically defined spatial unit, not necessarily a closed food economy. Agricultural production occurs within its boundaries, but consumption, storage, trade, processing and institutional access may extend beyond them. A transboundary basin participates in multiple national food systems.

The RBFST describes how basins **produce food commodities, potentially provision populations, depend on external supply, and buffer disruptions**. It does not infer actual trade from a production surplus or food insecurity from climate exposure. Climate-model performance is an application of the typology, not an input into its construction.

Three dimensions are kept distinct:

- **A — Provisioning:** production, potential self-provisioning, realized local and external supply where observable.
- **B — Buffering:** inventories, network replacement capacity, biophysical redundancy, institutional and economic access.
- **C — Structural modifiers:** crop composition, irrigation, livelihoods, growth, spatial concentration and jurisdictional structure.

The initial result is a vector of indicators, not a composite score or predetermined set of types.

## 2. Spatial, temporal and commodity definitions

| Symbol | Definition | Unit |
|---|---|---|
| $b$ | River basin | identifier |
| $n$ | National jurisdiction | identifier |
| $r=(b,n)$ | Basin–country intersection | identifier |
| $i$ | Native raster cell | identifier |
| $c$ | Primary crop or harmonized commodity | identifier |
| $t$ | Reference year or reporting interval | year |
| $u$ | Utilization category: food, feed, seed, processing/other, losses | identifier |
| $A(G)$ | Area of geometry $G$ | ha or km², explicitly specified |
| $N_r$ | Resident population | persons |
| $P_{r,c,t}$ | Production during interval | t yr⁻¹ for annual data |
| $H_{r,c,t}$ | Harvested area during interval | ha yr⁻¹ (annual harvested hectares) |
| $S_{r,c,t}$ | Commodity stock at a specified instant | t |

Define the intersection of basin polygon $B_b$ and jurisdiction polygon $C_n$:

$$
R_{bn}=B_b\cap C_n.
$$

For a nonoverlapping country partition, including an unassigned boundary residual $R_{b0}$,

$$
B_b=\bigcup_{n\geq0}R_{bn},
\qquad A(R_{bn}\cap R_{bm})=0 \quad(n\ne m).
$$

The pilot uses 12 research basins; Yenisei is an engineering control only. Composite basins and provisional watershed definitions are documented in [BASIN_INVENTORY.md](BASIN_INVENTORY.md). Overlapping basin definitions must not be added as though they were a global partition. Future global aggregation requires a nonoverlapping inventory and explicit outside-basin territory.

The structural reference is circa 2020 (MapSPAM 2020 v2r2). Historical climate evaluation uses 1980–2004. The structural snapshot is **not** a reconstruction of food systems during the climate reference period. Year alignment and discrepancies between sources must be recorded.

Commodity accounting uses consistent primary commodity equivalents (e.g., avoid adding raw paddy and milled rice without conversion). Annual production and utilization are flows; inventory is a stock. Throughout the annual equations, flow rates in t yr⁻¹ are integrated over one reporting year when combined with stock changes in tonnes.

## 3. Spatial extraction of extensive quantities

Let $X_{i,c,t}$ denote a cell total (production in tonnes per reporting year, harvested hectares per reporting year, or population in persons). For region $R$ define the overlap weight

$$
f_{i,R}=\frac{A(G_i\cap R)}{A(G_i)}, \qquad 0\le f_{i,R}\le1.
$$

The allocated extensive total is

$$
X_{R,c,t}=\sum_{i\in V_{c,t}} f_{i,R} X_{i,c,t},
$$

where $V_{c,t}$ is the set of valid raster cells. This assumes uniform allocation of the cell total within its footprint; it does not resolve subcell crop locations. It is a sum, not an area-weighted mean. Fill values are excluded and are not treated as observed zeros.

The conceptual area operator is physical area. The current MapSPAM pilot implements fractions in native geographic-coordinate cell geometry (planar longitude–latitude coverage), an approximation to physical within-cell area fractions. Equal-area or geodesic sensitivity is required before claiming exact physical fractions. Polygon inventory areas use EPSG:6933.

Geographic partition closure and crop-total closure are separate checks:

$$
\sum_{n\ge0}f_{i,R_{bn}}=f_{i,B_b},
\qquad
\sum_{n\ge0}X_{R_{bn},c,t}=X_{B_b,c,t}.
$$

For the pilot, the absolute cell-fraction tolerance is $10^{-8}$ and the aggregate numerical acceptance criterion is

$$
\left|\sum_n X_{R_{bn}}-X_{B_b}\right|
\le 0.01+0.001|X_{B_b}|,
$$

in the native quantity unit. These are numerical checks, not estimates of data uncertainty. No rescaling of country fractions to force closure. Retain unassigned residuals and report source, geometry version, coordinate precision, mask, raster transform and valid-cell coverage. The four-crop and full 46-category overlays passed numerical conservation.

A coverage diagnostic on the native raster is

$$
K_{R,c,t}=\frac{\sum_{i\in V_{c,t}} f_{i,R}}{\sum_i f_{i,R}}.
$$

$K$ is a dimensionless valid-cell-equivalent fraction, not a physical land-area fraction. For agricultural quantities, K measures reported allocation support, not completeness of actual cultivation. An empty valid-cell sum is zero reported quantity, with a separate no-support flag. This convention is restricted to MapSPAM allocation accounting; it does not apply to unknown population, demand, stocks or other variables.

## 4. Direct agricultural characterization (initial feasible layer)

For each region, crop and reference year, extract total production $P$, total harvested area $H$, and irrigated production $P^{irr}$.

| Indicator | Equation | Unit / interpretation |
|---|---|---|
| Production | $P_{r,c}$ | t yr⁻¹ |
| Harvested area | $H_{r,c}$ | ha yr⁻¹ |
| Yield | $Y_{r,c}=P_{r,c}/H_{r,c}$ | t ha⁻¹ of harvested area |
| Irrigated production share | $I^P_{r,c}=P^{irr}_{r,c}/P_{r,c}$ | fraction, 0–1 |
| Irrigated harvested-area share (when extracted) | $I^H_{r,c}=H^{irr}_{r,c}/H_{r,c}$ | fraction, 0–1 |
| Production per resident | $p_{r,c}=1000 P_{r,c}/N_r$ | kg person⁻¹ yr⁻¹ |
| Share of national crop production | $s^P_{r,c}=P_{r,c}/P_{n,c}$ | fraction, if consistent source and spatial support |

A zero denominator gives an undefined ratio, not zero. Require compatible masks, units, dates and commodity definitions for numerator and denominator. Irrigated production share is not irrigated land share. Harvested area can exceed physical cropland because of multiple cropping. Annual crop yields are production divided by harvested area, not averages of cell-level yields.

National production shares should use the same spatial product aggregated nationally (including outside-basin areas); FAOSTAT totals provide a separate comparison. Do not silently equate inconsistent national totals.

For a specified crop set $\mathcal C$, define harvested-area shares and specialization:

$$
h_{r,c}=\frac{H_{r,c}}{\sum_{k\in\mathcal C}H_{r,k}},\qquad
HHI^H_r=\sum_{c\in\mathcal C}h_{r,c}^2,\qquad
D^H_r=\frac{1}{HHI^H_r}.
$$

$HHI^H$ is dimensionless (from $1/|\mathcal C|$ to 1 when total harvested area is positive); $D^H$ is the effective number of equally represented crop categories. Report the crop universe and avoid comparing indices calculated over inconsistent sets. Production-mass shares can be reported separately, but cross-crop wet-mass comparisons do not represent nutritional importance.

### 4.1 Within- and between-jurisdiction crop diversity

Partition each basin into nonoverlapping basin–country intersections, including the unassigned geographic residual. For each positive-area intersection let $H_r=\sum_c H_{r,c}$, $w_r=H_r/\sum_s H_s$, and $p_{r,c}=H_{r,c}/H_r$, using the fixed 46-category MapSPAM accounting universe. Exclude zero-area units from the weighted mean (their local diversity is undefined). Define $\bar p_c=\sum_r w_r p_{r,c}$. The order-two Hill partition is

$
D_\alpha=\left(\sum_r w_r\sum_c p_{r,c}^2\right)^{-1},\quad
D_\gamma=\left(\sum_c\bar p_c^2\right)^{-1},\quad
D_\beta=D_\gamma/D_\alpha.
$

Alpha is the inverse weighted mean local concentration, not the arithmetic mean of local effective crop counts. Gamma is pooled basin diversity. Beta measures compositional differentiation, not independently functioning supply regions. For unequal weights it depends on both composition and relative harvested area; it equals one for identical local crop shares and need not equal the jurisdiction count for disjoint crops.

The additive concentration identity provides a direct interpretation and numerical test:

$
D_\alpha^{-1}-D_\gamma^{-1}
=\sum_r w_r\sum_c(p_{r,c}-\bar p_c)^2\geq0.
$

Report each jurisdiction's harvested-area weight, local diversity, dominant crop and contribution to the right-hand side. Retain the geographic residual in the primary calculation and report an assigned-only sensitivity. A basin without positive reported harvested area has undefined diversity. Compare pooled gamma against independently extracted basin totals, subject to numerical closure tolerance. Validate identical compositions, disjoint compositions, unequal weights and zero-area units with synthetic cases. This is a jurisdiction-scale descriptive partition, not within-field biodiversity, an independent climate-risk measure, trade connectivity or resilience. Subbasin and regular-grid partitions may be assessed later because spatial partition choice affects alpha and beta.

**Pilot result (2 December 2026):** [Diversity partition run 46891356294](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46891356294) passed all synthetic and closure checks. Nile alpha = 5.717354, beta = 2.240438, gamma = 12.809376; assigned-only beta = 2.236381. The next highest beta in the purposive 12-basin sample is Ganges–Brahmaputra–Meghna (1.265828). Egypt accounts for 8.97% of reported Nile harvested area (local diversity 7.160104), compared with Sudan 37.23%, Ethiopia 16.55%, Uganda 14.92%. Jurisdiction differentiation is substantial but does not establish functional exchange, redundancy or resilience. The jurisdiction partition is scale dependent; single-country basins have beta near one by construction. See [derived artifact](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46891356294/artifacts/15609965130).

With a documented primary-product energy conversion $e_c$ (kcal kg⁻¹), potential gross crop energy production is

$$
E^{pot}_r=1000\sum_{c\in\mathcal C}e_cP_{r,c}
\quad [\mathrm{kcal\,yr^{-1}}],
\qquad
e^{pot}_r=\frac{E^{pot}_r}{365N_r}
\quad [\mathrm{kcal\,person^{-1}\,day^{-1}}].
$$

This is potential gross production energy under a stated conversion convention, **not edible food availability or actual intake**. Moisture, milling, feed, industrial use, seed, losses and nonedible fractions matter. Do not count both a primary commodity and its processed derivatives. Livestock, fisheries (notably Mekong fisheries), and noncrop foods remain distinct omissions.

## 5. Commodity mass balance and potential provisioning

For each region and commodity let $M^d,M^x$ denote domestic and international inbound flows; $E^d,E^x$ domestic and international outbound flows; $U^u$ utilization by use; $L$ losses not already included in utilization; and $S^o,S^z$ opening and closing stocks.

Integrated over a one-year reporting interval, all terms in the following identity are tonnes:

$$
P+M^d+M^x+S^o
=\sum_u U^u+L+E^d+E^x+S^z.
$$

Define annual demand/utilization on an explicitly matched primary-equivalent basis,

$$
D=\sum_u U^u+L,\qquad \Delta S=S^z-S^o,
$$

where the utilization categories exclude losses if $L$ is separate. Processing flows must be reconciled to avoid duplicate counting. Then

$$
P-D=(E^d+E^x)-(M^d+M^x)+\Delta S.
$$

A positive production–demand balance is not evidence of gross exports; even net outward flow requires knowledge of stock change. Unknown flows or stocks remain unknown.

For an observed or explicitly estimated annual demand, define

$$
Q_{r,c}=\frac{P_{r,c}}{D_{r,c}},\qquad
B_{r,c}=P_{r,c}-D_{r,c}.
$$

$Q$ is dimensionless and may exceed one; $B$ is t per year. $Q>1$ indicates potential surplus relative to the specified demand, $Q<1$ potential deficit, and $Q=1$ balance. These are not realized trade roles. Classify potential surplus or deficit only if a defensible uncertainty interval for $Q$ excludes one. Otherwise report indeterminate; $D=0$ is undefined.

### 5.1 Estimating subnational demand

If national utilization $U^u_{n,c}$ is known but subnational utilization is not, define a nonnegative proxy $Z^u_{r,c}$ and allocate over a **complete partition of the national territory**, including outside-basin residual:

$$
\widehat U^u_{r,c}
=U^u_{n,c}\frac{Z^u_{r,c}}{\sum_{j\subset n}Z^u_{j,c}},
\qquad
\sum_{r\subset n}\widehat U^u_{r,c}=U^u_{n,c}.
$$

| Use | Candidate proxy | Important qualification |
|---|---|---|
| Human food | Resident population | Assumes homogeneous per-capita use nationally |
| Feed | Livestock/feed-demand estimates | Population is not a feed-demand proxy |
| Seed | Relevant planted/harvested area and seed rates | Crop and management specific |
| Processing/industry | Processing capacity or throughput | Requires evidence of industrial location |
| Losses | Appropriate supply-chain or production proxy | Distinguish stage and avoid double counting |

A missing proxy or zero proxy denominator leaves that utilization component unresolved. A food-only demand ratio must be labeled food-only, not total self-provisioning. Propagate allocation uncertainty; do not describe modeled demand as measured basin consumption.

## 6. Realized provisioning and flow topology (optional evidence)

When origin-traced data exist, let $F_{ij,c}$ denote annual flow from origin node $i$ to destination node $j$ in primary commodity tonnes per year. Nodes include basin–country intersections and outside-basin territories. Here $i,j$ denote flow nodes, not raster cells. For a region $R$ represented by node set $\mathcal R$, external inflow and outflow are

$$
M_{R,c}=\sum_{i\notin\mathcal R}\sum_{j\in\mathcal R}F_{ij,c},
\qquad
E_{R,c}=\sum_{i\in\mathcal R}\sum_{j\notin\mathcal R}F_{ij,c}.
$$

Flows internal to the basin cancel in the net basin account, including flows crossing national borders within the basin. Gross international and domestic flows are classified at the intersection level first. Transit and re-exports must not be attributed to local agricultural production.

| Indicator | Definition | Unit |
|---|---|---|
| External provisioning | Basin-origin supply to destinations outside basin / basin production | fraction |
| Domestic external provisioning | Region-origin supply to outside-basin destinations in same nation / region production | fraction |
| International external provisioning | Region-origin supply to outside-basin destinations in other nations / region production | fraction |
| External dependence | Externally originated supply used within region / total region utilization | fraction |
| Local food provisioning | Locally originated food used within region / region food utilization | fraction |

For example, let $F^{orig}_{ij,c}$ track original production rather than transit, and let $U^{ext}_{R,c}$ denote region utilization attributable to external origin. Then

$$
\eta^{out}_{R,c}=\frac{\sum_{i\in\mathcal R,j\notin\mathcal R}F^{orig}_{ij,c}}{P_{R,c}},
\qquad
\eta^{dep}_{R,c}=\frac{U^{ext}_{R,c}}{D_{R,c}}.
$$

The intended shares lie in $[0,1]$ with consistent origin, time and utilization accounting; stock carryover or inconsistent origin attribution can invalidate that interpretation. Gross exports divided by production and gross imports divided by utilization are separate proxies that may exceed one. National imports and exports constrain possible flows but do not identify basin flows. Observed flows and optimized feasible flows must be maintained as separate data layers. Actual subnational trade is **not a prerequisite** for the initial structural typology.

## 7. Buffering and redundancy

### 7.1 Inventory buffering

For accessible stock $S^{acc}_{r,c}$ (t) and relevant annual utilization $D_{r,c}$ (t yr⁻¹):

$$
T^{acc}_{r,c}=\frac{365S^{acc}_{r,c}}{D_{r,c}}
\quad [\mathrm{days}].
$$

This assumes average daily utilization and a specified accessible inventory. Access depends on release authority, policy, location, logistics and purchasing power. Total physical inventory is not necessarily accessible emergency inventory.

For national closing stock $S^z_{n,c}$, the contextual indicator is

$$
T^{nat}_{n,c}=\frac{365S^z_{n,c}}{D_{n,c}}.
$$

National stock-to-use days measure inventory adequacy, not basin stocks or guaranteed emergency coverage. Do not spatially allocate national reserves or assume cross-border access. Stock variation is not a stock level. Zero utilization makes either ratio undefined.

### 7.2 Network replacement capacity

For a defined disruption scenario $\omega$ and time horizon $\tau$, let $L^{shock}_{r,c}(\omega,\tau)$ be lost supply (t) and $R^{feas}_{r,c}(\omega,\tau)$ feasible replacement supply (t):

$$
\mathcal R^{net}_{r,c}(\omega,\tau)
=\frac{\min(R^{feas}_{r,c},L^{shock}_{r,c})}{L^{shock}_{r,c}}.
$$

The dimensionless fraction lies between zero and one when loss is positive. Feasibility requires supplier capacity, transport, competing demand, trade and policy constraints. Distinguish replacement available to basin residents from replacement supplied by the basin to others. This is a counterfactual scenario metric, not observed resilience.

### 7.3 Biophysical redundancy

For feasible additional production $\Delta P^{feas}_{r,c}(\tau)$ expressed as an annualized quantity over a specified mobilization horizon,

$$
\mathcal R^{bio}_{r,c}(\tau)=\frac{\Delta P^{feas}_{r,c}(\tau)}{D_{r,c}}.
$$

This dimensionless ratio may exceed one. Potential intensification or expansion must respect attainable yields, land and sustainable water constraints, competing uses, mobilization time, and protected/high-conservation-value land exclusions under the sustainability scenario. Avoid double counting intensification and expansion on the same land. Potential biophysical capacity is not automatically available supply.

Institutional/economic access is a separate dimension (release policy, transport access, affordability, etc.), not a quantity of food. No addition of inventory days, replacement fractions and biophysical ratios without an explicit dynamic allocation model.

## 8. Multiple national contexts within a transboundary basin

Each basin–country–commodity intersection retains national production, imports, exports, utilization, stocks and policy attributes. National trade orientation may be described by

$$
m_{n,c}=\frac{M^x_{n,c}}{D_{n,c}},\qquad
x_{n,c}=\frac{E^x_{n,c}}{P_{n,c}}.
$$

These gross ratios may exceed one. Preserve both; countries may import and export the same commodity. They do not identify the corresponding basin portion's actual trade role.

Within a basin define resident and crop-production weights:

$$
w^N_{bn}=\frac{N_{bn}}{\sum_m N_{bm}},\qquad
w^P_{bn,c}=\frac{P_{bn,c}}{\sum_m P_{bm,c}}.
$$

Both are dimensionless fractions when denominators are positive. Unassigned geographic residuals must be included in the support and separately identified; unknown population or production is not zero.

For national contextual variable $z_{n,c}$ and specified weights $w$, let $\mathcal V$ denote jurisdictions with known indicator values. Define coverage and conditional weighted mean:

$$
K^z_{b,c}=\sum_{n\in\mathcal V}w_{bn,c},
\qquad
\bar z_{b,c}=\frac{\sum_{n\in\mathcal V}w_{bn,c}z_{n,c}}{K^z_{b,c}}.
$$

If $K^z=0$, the mean is undefined. Report missing weight $1-K^z$ and the original jurisdiction-specific values. The mean has the units of $z$. Population weighting describes resident context; production weighting describes agricultural context. A weighted national stock-to-use ratio is **not** a pooled basin stock-to-use ratio, and national stocks must never be counted repeatedly across basins.

Candidate heterogeneity measures (not calibrated thresholds):

$$
J^{eff}_{b}=\frac{1}{\sum_n w_{bn}^2},
\qquad
\sigma^z_{b,c}
=\left[\frac{\sum_{n\in\mathcal V}w_{bn,c}(z_{n,c}-\bar z_{b,c})^2}{K^z_{b,c}}\right]^{1/2}.
$$

$J^{eff}$ is an effective number of jurisdictions for a complete normalized jurisdiction weight vector; do not treat an unassigned residual as a nation. $\sigma^z$ has the units of $z$. Opposing potential provisioning balances can also be reported as a vector of intersection-level $Q$ and $B$. Jurisdiction count and dispersion do not measure border friction or causal vulnerability.

## 9. Other structural modifiers and livelihood dependence

Report independently, where evidence exists:

| Indicator | Equation | Unit |
|---|---|---|
| Agricultural employment share | Agricultural employed persons / all employed persons | fraction |
| Agricultural income share | Agricultural income / total income, matched population and period | fraction |
| Own-production consumption share | Own-produced food consumed / all food consumed, matched mass or energy basis | fraction |
| Production growth | $(P_{t_2}/P_{t_1})^{1/(t_2-t_1)}-1$ | yr⁻¹ (annualized fractional growth) |
| Cropland expansion | $(A^{crop}_{t_2}-A^{crop}_{t_1})/(t_2-t_1)$ | ha yr⁻¹ |

Growth requires positive initial production, comparable dates and sources; cropland expansion concerns physical land area, not harvested area. Employment, income and own-consumption measures require suitable subnational data. Transport access and production scale can be retained as separate measured descriptors. Do not combine these with provisioning or buffering scores without justified weights.

## 10. Evidence, uncertainty and classification

| Tier | Evidence |
|---|---|
| A | Directly observed, spatially compatible quantity, flow or inventory |
| B | Spatially modeled production/population or documented allocation |
| C | National institutional or commodity context |
| U | Unknown or unresolved |

Each indicator requires a definition, unit, numerator, denominator, reference period, spatial support, commodity basis, source and version, allocation method, missingness flag, and uncertainty where available. A precise numerical extraction of modeled data does not confer tier A status.

Represent each basin by a multidimensional profile

$$
\mathbf x_b=(\mathbf a_b,\mathbf b_b,\mathbf c_b),
$$

with provisioning $\mathbf a_b$, buffering $\mathbf b_b$, and structural modifiers $\mathbf c_b$. Keep crop and country dimensions where meaningful. Unknown entries remain unknown. The initial profile may consist largely of structural indicators and national context; actual flows, inventories and resilience scenarios are optional extensions.

No empirical classifications have been assigned. Derive candidate archetypes only after evaluating indicator identifiability, scaling, uncertainty, missingness, sensitivity to thresholds and an expanded nonoverlapping basin population. Preserve mixed and indeterminate classifications. Do not cluster the purposive 12-basin pilot and claim universal types. Validate against independent evidence and relevant literature. Do not use CMIP error or hazard metrics to define the types.

### Population integration protocol (2 December 2026)

Use the European Commission JRC GHS-POP R2023A 2020 epoch, geographic WGS84 30 arc-second release V1.0, as the primary modeled residential population source. The grid stores persons per cell. The initial Mollweide 1 km implementation encountered projection-induced topology problems in boundary residuals; the geographic release preserves the audited MapSPAM basin–country partition without polygon reprojection. This is a native-resolution count aggregation, not a raster resampling.

For each region, sum reported population counts multiplied by the native geographic cell overlap fraction. Geographic-coordinate overlap approximates physical within-cell area fraction; record this limitation and compare with an equal-area population product in a subsequent sensitivity analysis. Preserve explicit zero population, honor intrinsic raster masks, exclude nonfinite values and the documented -200 sentinel if encountered, and reject unexpected negative values. A region with no valid support has undefined reported population. Retain valid-cell-equivalent support separately.

Require independent basin versus intersection population closure (absolute tolerance 1 person plus relative tolerance 0.001) and valid-cell-equivalent closure (absolute tolerance 1 cell equivalent plus relative tolerance 0.001). For anomalous exactextract coverage ratios, independently intersect native raster cell polygons and recompute extensive counts; do not normalize fractions to force closure. Report tiny denominator coverage diagnostics separately. These numerical tolerances are not population uncertainty intervals.

Compute crop production and harvested area per resident only for positive reported population, preserving support and uncertainty flags. These measures describe production relative to residents, not actual consumption, self-sufficiency or food access. The population integration workflow [run 46934153172](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46934153172) completed successfully on 2 December 2026, with all 12 basin population, support, and native-cell partition closure checks passing. The archived [population artifact](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46934153172/artifacts/15635662309) contains per-basin, per-intersection and crop-per-resident outputs. Reported basin populations (millions, rounded): Amazon 34.17; Colorado 13.35; Danube 77.91; Ganges–Brahmaputra–Meghna 780.53; Indus 237.26; La Plata 116.74; Mekong 62.16; Mississippi 82.92; Murray–Darling 2.23; Nile 294.83; Yellow 133.91; Zambezi 50.62. All basin-to-intersection differences were less than 0.000001 person in floating-point arithmetic. These are modeled residential population estimates, not validated observed census totals or food demand.

## 11. Implementation and application

| Stage | Output | Status |
|---|---|---|
| 1 | 12 research basins × four crops (wheat, maize, rice, soybean); production, harvested area, irrigated production | Numerical validation passed |
| 2 | All crop categories actually available in MapSPAM metadata, same basins | Numerical validation passed; descriptive indicators authorized |
| 3 | Population and national commodity-context joins; explicit country-code crosswalk, disputed-territory convention and outside-basin residual | Planned |
| 4 | Expanded basin inventory, empirical typology and sensitivity analysis | Planned |
| 5 | Optional origin-traced flows, inventories, dietary context, structural network descriptors | Future research |

The World Food Map may inform national dietary relevance via a documented commodity crosswalk; national food lists do not establish quantities consumed or basin-level diets. The GIUH analogy is preserved separately in [GIUH_RESEARCH_NOTE.md](https://github.com/mjpuma/CMIP_RiverBasin/blob/archive/pre-watershed-split-2026-12-02/docs/GIUH_RESEARCH_NOTE.md), not a required component.

For the historical CMIP evaluation, compare matched model families, with CMIP7 availability treated as preliminary. Crop-location-weighted seasonal climate metrics can supplement conventional basin-area-weighted statistics when appropriate, but climate hazards alone do not establish production losses or food insecurity. The [focused ERL manuscript plan](https://github.com/mjpuma/CMIP_RiverBasin/blob/archive/pre-watershed-split-2026-12-02/docs/ERL_RESEARCH_PLAN.md) governs manuscript scope; this protocol is a broader research framework.

## 12. Data sources and validation requirements

- [MapSPAM 2020 v2r2](https://cgiar-climate-data-hub.github.io/catalog/spam2020/): modeled production, harvested area, yield and technology.
- [CROPGRIDS](https://doi.org/10.1038/s41597-024-03247-7): product comparison, not independent ground truth.
- [FAOSTAT](https://www.fao.org/faostat/): national production, trade and food balances; stock variation is not inventory.
- [FAO GIEWS CCBS](https://www.fao.org/giews/data-tools/en): national cereal closing stocks and utilization.
- GRDC basin polygons and Natural Earth country boundaries; record versions, hashes, territorial convention and spatial closure.
- Population, subnational flows, livelihood, inventory and dietary data releases remain to be selected or verified.

Before empirical classification, validate geometry and raster conservation, compare agricultural source products, evaluate unit and commodity consistency, document uncertainty, and test scale and classification stability. Keep publication claims within the evidence actually available.

## Literature and novelty audit (preliminary, not systematic)
- Fader et al. 2016, https://doi.org/10.1088/1748-9326/11/5/055008 : national standby biophysical redundancy from land, water and yield gaps; extend to basins.
- Seekell et al. 2017, https://pmc.ncbi.nlm.nih.gov/articles/PMC7430509/ : national resilience, biophysical capacity and diversity.
- Kinnunen et al. 2020, https://doi.org/10.1038/s43016-020-0060-7 : optimized foodsheds, not observed flows; adapt allocation to fixed hydrological units.
- Kummu et al. 2020, https://doi.org/10.1016/j.gfs.2020.100360 : national diversity and trade dependence.
- Fridman et al. 2021, https://doi.org/10.1016/j.gloenvcha.2021.102276 : functional agricultural regions and interregional sustainability, closest typology comparator.
- Marshall et al. 2021, https://doi.org/10.3389/fsufs.2021.746512 : national structural transition typology.
- Munia et al. 2018, https://doi.org/10.5194/hess-22-2795-2018 : transboundary subbasin dependency regimes, water rather than food.
- Porkka et al. 2016, https://doi.org/10.1088/1748-9326/11/1/015001 : food production units and water-constrained potential self-sufficiency; directly relevant spatial precedent.
Searches on 2026-12-01: river basin food system typology food self sufficiency trade reserves biophysical redundancy Kummu Fader functional regions foodsheds; river basins food production consumption self sufficiency classification typology basin scale food trade virtual water global river basins. No exact integrated framework identified in returned results; no priority claim warranted. Next review citation chains, food production unit boundaries, subnational trade and reserves studies.
