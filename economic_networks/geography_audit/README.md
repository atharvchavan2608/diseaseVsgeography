# Continuous geography check | 2026-12-21

Follow-up: the [Himalayan reporting audit](../himalayan_reporting/README.md) corroborates the main unusual counts, documents surveillance/geographic limitations and supplies no corrected outcome series. Further refinement of this state-pair model is paused pending better measurement feasibility.

This check weakens the previous interpretation that earlier years provide stable additional support for a migration association. That support largely disappears when geographic separation is measured continuously. The full-period slope remains negative, but its additional descriptive fit is small and sensitive to period and influential states. The border graph agrees with this polygon source, so no graph correction was made.

The [exploratory design](DESIGN.md) was written before fitting the new geography models. All dengue observations had already been inspected: this is not independent validation.

## Reproduce

From the workspace root, after reproducing the pilot and surveillance audit:

```powershell
python economic_networks/geography_audit/fetch_sources.py
python economic_networks/geography_audit/prepare_geography.py
python economic_networks/geography_audit/run_geography.py
python -m unittest discover -s economic_networks/geography_audit
```

Dependencies are pinned in `requirements.txt`. In this session Shapely 2.1.2 and pyproj 3.7.2 were installed only under ignored `_deps/`, which the preparation script adds to its import path. Existing NumPy, pandas, SciPy 1.15.2 and Matplotlib 3.10.1 were reused. A normal environment install of this requirements file is also supported but was not tested in a clean environment. Local package installation required resetting inherited permissions on that dependency folder so sandboxed Python could read it.

Public snapshots are cached in ignored `raw/` and verified by `manifest.txt`; no files are silently refreshed. The polygon fetch URL pins the reviewed content snapshot. The metadata endpoint is mutable: if its checksum changes, recover the original local snapshot or review a separately versioned source. Do not bypass the check.

## Source, vintage and audit

Publisher: geoBoundaries gbOpen, using DataMeet India community boundaries. Downloaded 2026-12-21. Boundary ID: `IND-ADM1-93758946`. Metadata build date: 6 November 2026; source update date: 11 November 2024. Metadata calls the reference year 2011, but actual features include Telangana, Ladakh and the merged Dadra and Nagar Haveli and Daman and Diu. We do not treat this as a literal 2011 boundary file.

- [Downloaded metadata endpoint](https://www.geoboundaries.org/api/current/gbOpen/IND/ADM1/).
- [Pinned full-resolution polygon snapshot](https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/IND/ADM1/geoBoundaries-IND-ADM1.geojson).
- [Upstream DataMeet description and caveats](https://projects.datameet.org/maps/states/).
- License: [CC BY 2.5 India](https://creativecommons.org/licenses/by/2.5/in/), as specified by this boundary's metadata and upstream state page. Attribution: DataMeet Community Maps Project, distributed through geoBoundaries. The repository's general license is not substituted for this dataset's specific license.

The upstream page warns about positional shifts, some incorrect/missing state labels, pre-delimitation boundaries for some states, and Telangana labelling in an older version. These polygons are an independently sourced geographic measurement, not authoritative ground truth. No official boundary certification or independent second polygon source was used.

The snapshot has 36 unique named features, all valid; no repairs were required. We joined by reviewed names rather than ISO labels (the source labels Mizoram `IN-MA`). Rename Delhi to NCT of Delhi; union Andhra Pradesh and Telangana; select the pilot's 28 geographic units, including West Bengal only as a bridge. The outcome remains the same 27 analytical units and 351 pairs. Jammu and Kashmir, Ladakh and the other union territories remain outside the analytical universe. All 28 projected area centroids lie inside their respective geometries. The merged Andhra Pradesh polygon is approximately 275,236 km2; its centroid is about 79.56 E, 16.59 N. A diagnostic map was visually inspected for labels, locations and the AP union.

Across all 378 geographic pairs, the pilot has 53 undirected edges. Exactly those 53 pairs have polygons within 1 km, and their shared boundary lengths all exceed 1 km (smallest: Himachal Pradesh-Uttar Pradesh, 2.23 km). No selected-unit polygon overlaps were found. This provides source-based corroboration of the graph; it cannot establish fine boundary accuracy. No border-hop values were changed.

`polygon_pairs.csv` records full-resolution proximity and shared-boundary checks. Its bounding-box distance is explicitly a lower bound, not a true polygon distance or travel measure. Early attempts to compute exact all-pair polygon distances were too slow and were interrupted. The final implementation uses Shapely's efficient full-resolution `dwithin` threshold predicate; centroid distance estimates do not depend on that optimization.

## Measurements and methods

Observation: an unordered pair of analytical states. Eligible population: the pilot's retrospective aggregate units, with AP and Telangana combined to approximate the 2011 migration unit and West Bengal excluded for incomplete dengue reporting. Target: difference in average absolute annual log(1 + reported dengue cases) change gaps per doubling of one plus two-way 2011 migrant stock, conditional on the specified geography and endpoint effects. There are no population denominators, actual-incidence estimates, contemporary mobility measurements or causal transmission estimates.

Polygon operations use a WGS84 Lambert azimuthal equal-area projection centered at 22 N, 80 E, in meters. Area centroids are transformed back to longitude/latitude, then pair separation is calculated by `pyproj.Geod(ellps='WGS84').inv` in kilometers. This avoids calculating planar centroids or distances in geographic degrees. A second location measure uses projected representative interior points; these are arbitrary interior points, not population centers. Neither measure describes roads, transport costs, population-weighted separation or topographic barriers.

All models use the same pair set and additive endpoint indicators. Compare: endpoint only; frozen hop categories; log centroid distance; a natural cubic spline in log distance; spline plus hop categories; spline in interior-point distance. Spline knots were fixed, without looking at the new estimates, at the 0, 1/3, 2/3 and 1 distance quantiles. SciPy natural cubic cardinal basis columns span the smooth; one column is omitted because endpoint indicators already span a constant. Three distance terms allow modest curvature without selecting complexity to restore a result. Deletion fits retain the full-pair knot locations. See `spline_knots.json`.

Method references: [GeoPandas on planar operations and projected CRS](https://geopandas.org/en/stable/getting_started/introduction.html), [pyproj geodesic inverse calculation](https://pyproj4.github.io/pyproj/stable/api/geod.html), [SciPy natural cubic spline boundary conditions](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.CubicSpline.html), [regression spline basis explanation](https://patsy.readthedocs.io/en/latest/spline-regression.html), and [Shapely threshold-distance predicate](https://shapely.readthedocs.io/en/stable/reference/shapely.dwithin.html). Patsy was consulted but not installed or used; SciPy constructs the specified basis.

No independence-based standard errors or p-values are reported. Shared endpoints, spatial structure and serial dependence remain. Single-state and single-transition deletions diagnose leverage; their ranges are not confidence intervals. Trying multiple geography definitions and inspecting these same observations does not validate a preferred specification.

## Results

Values are slopes per doubling of one plus migrant stock; negative means more similar reported changes.

| Geography adjustment | Earlier 2018-2021 | Pilot 2021-2025 | Extended 2018-2025 | Extended, omit last transition |
| --- | ---: | ---: | ---: | ---: |
| Border-hop categories | -0.04248 | -0.01510 | -0.02683 | -0.01655 |
| Log centroid distance | -0.00153 | -0.02596 | -0.01549 | -0.00401 |
| Curved centroid distance | -0.00314 | -0.03225 | -0.01977 | -0.00822 |
| Curved distance + border hops | -0.03166 | -0.02198 | -0.02613 | -0.01508 |
| Curved interior-point distance | -0.00122 | -0.03611 | -0.02116 | -0.01147 |

The earlier negative slope is approximately zero with either continuous-distance form, but returns when border-hop categories are added. Border topology and metric distance are capturing different pair structure; this does not identify which is the sufficient adjustment. Both can be defensible geographic summaries. Their disagreement means the earlier negative association cannot be described as robust to geography.

In the full-period curved-distance model, single-state deletion slopes range from -0.02777 to -0.00083; omitting Uttarakhand yields -0.00083, almost zero. In that model without the last transition, the range is -0.02137 to +0.00786; omitting Uttarakhand, Himachal Pradesh or Arunachal Pradesh gives a positive slope. Even with all years, the simpler log-distance model reverses on a state deletion (maximum +0.00290). Thus the apparently stable sign in the previous handoff was specific to the border-hop adjustment.

The curved-distance annual slopes change sign repeatedly: -0.02825 (ending 2019), -0.02388 (2020), +0.04271 (2021), -0.02192 (2022), +0.01308 (2023), -0.03105 (2024), -0.08908 (2025). Under this measure the reversal is not confined to the transition ending 2022, as it was in the hop model.

Migration's in-sample partial R-squared, relative to the endpoint-and-curved-distance model, is 0.00624 (0.624% of remaining squared variation) over the full period and 0.00092 (0.092%) without the final transition. The earlier period's value is 0.000058 (0.0058%). These are descriptive incremental fit measures, not out-of-sample performance, proportions of actual disease explained or tests of significance. The residual standard deviation of log migrant stock falls from 1.4803 with endpoints alone to 0.7145 with the distance spline: distance accounts for much of the remaining tie variation.

Outputs: `model_comparison.csv`, `state_deletions.csv`, `annual_slopes.csv` and `analytical_pairs.csv`; source/join evidence in `feature_audit.csv`, `state_locations.csv`, `centroid_pairs.csv`, `polygon_pairs.csv` and `graph_discrepancies.csv`. `geography_comparison.png` displays all specified adjusted estimates; `centroid_audit.png` checks the geographic inputs. Frozen pilot and surveillance-audit source/data files are not modified.

Verification: both new unit tests pass (WGS84 distance units/projection round trip, and known synthetic coefficient recovery plus endpoint symmetry); all four pilot tests still pass. Re-running the model reproduces its four CSVs and knot JSON byte-for-byte. The five geographic input CSVs and all 15 prior pilot/audit result CSVs remained unchanged during that rerun. The code also checks matrix rank, the residualization identity and recovery of the prior endpoint/hop coefficients in all four windows. Both saved diagnostic images were visually inspected.

## Judgment and remaining uncertainty

Downgrade the migration-dengue claim. It is premature to build a confirmatory project around an association that is small after continuous geography, depends on period and influential states, and changes materially across plausible geographic controls. There is a negative recent-period descriptive pattern worth documenting, but the longer history does not supply stable corroboration under the alternative geography.

No rainfall or temperature data were added in this session. Weather remains a plausible shared cause, along with reporting intensity, uneven surveillance, low-count log changes, pandemic effects and the mismatch between historical migration and current movement. Adding many weather specifications to preserve a weak coefficient would be unhelpful. A useful next investigation would audit the influential Himalayan reporting histories or assess whether a more direct contemporary economic connection can be measured at compatible resolution; either may provide a stronger basis for choosing a project. Those are options, not a required sequence. Any confirmatory study needs a written design and genuinely uninspected evidence.
