# District geography | Do neighbouring districts share testing or positivity changes?

**Question.** In Karnataka, adjacent districts have more similar annual changes in reported dengue positives than random pairs. Is that similarity carried by changes in samples tested or by changes in positivity? This links the project's "connected places move together" outcome to the [denominator finding](../denominator_feasibility/README.md) that counts track testing volume. The design was fixed in [DESIGN.md](DESIGN.md) before any spatial statistic was computed. All work is exploratory, because the underlying change values had already been examined.

**Answer.** Changes in reported positives cluster clearly among neighbours, and so do changes in samples tested. No clustering in positivity changes was detected, and that is not because positivity is noisier. In this panel, geographic similarity in reported counts shows up as similarity in testing volume.

## Source

geoBoundaries gbOpen India ADM2, boundary ID `IND-ADM2-76128533`, snapshot `1c423398…`. The upstream sources are Pathways Data Pvt. Ltd. and lgdirectory.gov.in, under the Open Data Commons ODbL 1.0 licence (attribution and share-alike apply to derived databases). The represented boundary year is 2021, with source update 19 Jan 2023 and geoBoundaries build 2 Nov 2026. Accessed 2026-12-21. The full-resolution GeoJSON is 48.6 MB, and its hashes are in `manifest.txt`. The file has 735 features, while the metadata reports 736 units; this does not affect Karnataka. `raw/` is git-ignored, and `fetch_sources.py` downloads missing files only.

**Selection and join.** The 30 Karnataka districts were identified by area overlap with the verified state polygon from `../geography_audit` (each at least 97.9% inside). They were joined to the panel's LGD district IDs through a reviewed table of older English names (for example Gulbarga → Kalaburagi 538 and Shimoga → Shivamogga 547). "Bijapur" also names a Chhattisgarh district; the join assertion caught this, and the Karnataka shape ID is pinned. The boundaries predate the Vijayanagar split, which matches the panel's merged Ballari unit. BBMP is merged into Bengaluru Urban. All geometries are valid, and every projected centroid lies inside its polygon (India-centred Lambert equal-area; WGS84 geodesic distances).

**Adjacency.** 66 pairs share more than 1 km of boundary; the smallest shared boundary is 3.77 km, and no pair touches for 1 km or less. Neighbour counts range from 1 to 7. Spot checks match known geography: within Karnataka, Bidar touches only Kalaburagi; Kodagu touches Dakshina Kannada, Hassan and Mysuru; and Yadgir touches Vijayapura, Kalaburagi and Raichur. Edges to neighbouring states are not part of the within-state graph.

## Results (`run_spatial.py`)

The primary specification is the mean over the 2019–2022 transitions of Moran's I, with row-standardized contiguity weights. Inference uses 9,999 node permutations that keep each district's series intact. Moran's I is computed per transition, so statewide annual shocks are removed.

| Change in log … | Mean I | Permutation 95% range | Two-sided p | Holm (3 tests) | 4-nearest I | Adding 2023 I | Gap–distance Mantel r |
|---|---:|---:|---:|---:|---:|---:|---:|
| positives | 0.220 | −0.146 to 0.092 | 0.0002 | 0.0006 | 0.228 | 0.213 | 0.246 |
| samples tested | 0.147 | −0.148 to 0.090 | 0.0036 | 0.0072 | 0.163 | 0.136 | 0.201 |
| positivity | 0.022 | −0.150 to 0.088 | 0.34 | 0.34 | −0.054 | 0.039 | 0.020 |

Per transition (ending 2019–2022), I for positives is 0.48, 0.18, −0.06 and 0.27; for samples 0.40, 0.16, −0.21 and 0.24; and for positivity 0.10, 0.09, 0.03 and −0.14. The year ending 2021 shows no count clustering and negative sample clustering, so the pattern is not uniform over time. In a descriptive bivariate check, a district's change in positives correlates 0.35 with its neighbours' mean change in samples and 0.05 with their mean change in positivity, using transition-demeaned values pooled over 120 district-transitions.

![neighbour similarity](results/neighbour_similarity.png)

**Checks added after seeing the results** (`sampling_noise_share.csv`, `leave_one_district_out.csv`):
- Positivity could have shown no clustering simply because small-count noise swamps it. Delta-method binomial sampling variance is 7.1% of the observed variance of positivity changes (2.5% for positives), so sampling noise does not explain the null.
- Dropping one district at a time (and any district left without a within-state neighbour) gives ranges of 0.18–0.26 for positives, 0.085–0.19 for samples (lowest without Kolar) and −0.02 to 0.06 for positivity.

Tests in `test_spatial.py` check Moran's I on a path graph (a smooth trend clusters, an alternating pattern disperses, and the statistic is invariant to location and scale) and the Holm adjustment.

## Interpretation

Neighbouring districts tend to see their reported counts rise and fall together, and the same holds for testing volume. Their positivity changes do not detectably co-move. Several channels can produce testing co-movement, and these data cannot rank them:
- **Shared illness.** A regional outbreak brings more febrile patients, and so more tests, across neighbouring districts.
- **Shared testing infrastructure.** Sentinel-laboratory referral networks, kit supply, divisional administration and coordinated campaigns.
- **Shared care-seeking or reporting shocks.** 2020 is an example.

Shared illness would also predict some co-movement in positivity if testing were not perfectly scaled to fever. Its absence is mild evidence against a pure-illness reading, but it is not decisive. Positivity is not a validated incidence measure, and the denominator mixes suspected cases chosen by local clinical practice.

**Implication.** Within the one state with denominators, spatial similarity in reported dengue counts is expressed through testing volume. Any economic-connection signal in count-change similarity, including the state pilot's migration association, could run through shared health-system and testing dynamics rather than shared transmission. A tie measure should therefore be tested against positivity or another denominator-aware outcome, not counts alone.

## Limitations

The unit is the district, with 30 units and four or five transitions, so power is low; a null for positivity means "not detected". Within-state edges ignore cross-border neighbours in Goa, Maharashtra, Telangana, Andhra Pradesh, Tamil Nadu and Kerala. The analysis uses public-sector bulletins only, sums IgM and NS1 positives, and includes BBMP within Bengaluru Urban. The leave-one-out ranges and noise checks were added after the results were seen. Moran's I with row-standardization is one standard choice; inference is permutation-based, not asymptotic.

## Reproduce

Requires the `../geography_audit/_deps` Shapely 2.1.2 and pyproj 3.7.2, plus pandas and NumPy, and the panel from `../denominator_feasibility` (`python decompose.py`). From this folder, run `python fetch_sources.py` (if `raw/` is absent), `python run_spatial.py` (about 40 s) and `python -m unittest test_spatial`. Outputs regenerate byte-identically.
