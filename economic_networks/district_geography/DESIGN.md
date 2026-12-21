# Design | Is neighbour similarity in district count changes carried by testing or positivity?

Written 2026-12-21, before any spatial statistic was computed. Exploratory: the district change values themselves were already examined in `../denominator_feasibility/`, but their spatial arrangement has not been.

**Question.** Within Karnataka, do adjacent districts have more similar annual changes in reported dengue positives than non-adjacent ones? If so, is that similarity present in the change in samples tested, in the change in positivity, or in both? This connects the project's "connected places move together" outcome to the measurement finding that counts track testing volume.

**Units and data.** 30 district units on the geoBoundaries gbOpen IND ADM2 polygons (boundary year 2021, before the Vijayanagar split). BBMP is merged into Bengaluru Urban, and Vijayanagar 2023 into Ballari. Each unit has year-end samples T and positives P from `../denominator_feasibility/results/year_end_panel.csv`. Variables per transition t are dP = Δlog P, dT = Δlog T and dR = Δlog(P/T).

**Primary specification (fixed now).**
- Transitions ending 2019, 2020, 2021 and 2022.
- Weights: queen contiguity, with two districts as neighbours when their full-resolution polygons share more than 1 km of boundary (computed with a 50 m buffer), row-standardized. Every unit must have at least one neighbour.
- Statistic: Moran's I of each variable within each transition, which removes the statewide mean of that transition and with it shared annual shocks. The summary is the mean of the four transition I values.
- Inference: 9,999 random permutations of district labels (seed 20261222), applied identically across transitions so each district keeps its own series. Two-sided p-value from |I − permutation mean|.
- Holm adjustment across the three primary tests (dP, dT, dR).

**Secondary (descriptive, not used to rescue or reject the primary).**
- k = 4 nearest projected centroids instead of contiguity.
- Adding the 2023 transition.
- Per-transition I values.
- Mantel-type check: correlation of the pilot-style mean absolute pairwise gap with log centroid distance, with the same node permutations.
- Bivariate check: the correlation between a district's dP and its neighbours' mean dT, compared with neighbours' mean dR.

**Reading rules.** With 30 units and four transitions, power is low. A non-significant I means only "not detected". Clustering in dT but not dR would suggest that neighbour similarity in counts is carried by testing volume. Shared sentinel-laboratory referral, district administration and coordinated campaigns are then candidate channels, alongside shared illness, which still drives testing. Clustering in dR would be the more illness-like signal, though positivity is not a validated incidence measure either. Nothing here identifies transmission or economic effects.
