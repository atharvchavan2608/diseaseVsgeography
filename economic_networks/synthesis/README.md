# Synthesis, iteration 1 (Dec 2026) | Economic ties, geography and reported dengue in India

**Question.** Do economically connected places in India show more similar changes in reported dengue once geography is accounted for?

**Bottom line.**
1. The apparent association between historical interstate migration and similar dengue trends is explained by geographic proximity. Once geography is controlled with proper network-aware inference, no specification shows a statistically distinguishable migration effect.
2. Where a testing denominator exists (Karnataka districts), changes in reported cases mostly reflect changes in testing volume. The geographic similarity in counts is carried by testing, not by test positivity.

Together these suggest that count-based "connected places move together" signals in Indian dengue surveillance are dominated by geography and health-system testing dynamics. The next iteration should use a denominator-aware outcome.

All results are retrospective analyses of public population aggregates. They are associations, not transmission or causal estimates.

## Data assembled

| Source | Use | Scale |
|---|---|---|
| Census of India 2011 D-02 (place of last residence) | two-way migrant stock as a proxy for economic ties | 27 state units, 351 pairs |
| NCVBDC annual dengue cases (2021–25); MoSPI EnviStats 2025 and parliamentary answers (2018–2025) | reported cases | state-year |
| geoBoundaries ADM1 / ADM2 polygons (DataMeet; Pathways/LGD) | geodesic distance, contiguity | 28 states; 30 Karnataka districts |
| ARTPARK standardized Karnataka dengue bulletins and original bulletins (ICTS archive) | samples tested and positives | district-day, 2017–2024 |
| Uttarakhand and Himachal Pradesh state documents, NHSRC compendium, a private-lab report | count corroboration, testing capacity | state |

Every source is cached with a SHA-256 manifest, access date, licence notes and a reproducible fetcher. Every analysis regenerates byte-identically, and 13 unit tests check the methods on known cases.

## Finding 1 | The state migration association is geography

**Design.** The outcome is the mean over annual transitions of |Δlog(1+cases)| between two states. The regressor is log(1 + two-way migrant stock), with additive state-endpoint fixed effects. The slope is reported per doubling of the stock; negative means more similar trends. Geography enters as border-hop categories, a natural cubic spline in log centroid distance, or both. Inference (`dyadic_inference.py`, added at wrap-up) uses dyadic-cluster-robust standard errors, which allow correlation between any pairs sharing a state, and a double-semi-partialling QAP permutation test with 9,999 node permutations.

| Window | No geography | Border hops | Distance spline | Spline + hops |
|---|---:|---:|---:|---:|
| 2018–2021 | −0.010 (p_QAP 0.34) | −0.042 (0.085) | −0.003 (0.89) | −0.032 (0.20) |
| 2021–2025 | **−0.052 (0.0002)** | −0.015 (0.41) | −0.032 (0.066) | −0.022 (0.24) |
| 2018–2025 | **−0.034 (0.0002)** | −0.027 (0.077) | −0.020 (0.15) | −0.026 (0.082) |
| 2018–2024 | **−0.030 (0.0008)** | −0.017 (0.31) | −0.008 (0.58) | −0.015 (0.36) |

Dyadic 95% intervals for 2018–2025: no geography −0.055 to −0.013; spline −0.063 to +0.023; spline + hops −0.063 to +0.011. Full results are in `results/state_dyadic_inference.csv`.

- Without geography, migration-linked states have strongly more similar dengue changes (dyadic z = −3.2). The association is real descriptively.
- With any geographic control, none of the 12 window-by-geography fits reaches p < 0.05 under QAP. One dyadic interval (2021–2025, spline) narrowly excludes zero (upper limit −0.001), with QAP p = 0.066. Given the grid of 12 fits, it does not survive a multiplicity correction.
- Network dependence matters. Dyadic standard errors are up to 2.2 times the naive independent-pair errors, so naive OLS would have overstated significance.
- Fragility points the same way. Single-state deletions flip signs (Uttarakhand, Himachal Pradesh, Arunachal Pradesh), and annual slopes change sign repeatedly (−0.089 to +0.043).
- Migration adds less than 1% of incremental in-sample fit after geography (partial R² 0.006).
- **Interpretation.** Migration stock is strongly spatially structured (residual SD of log ties falls from 1.48 to 0.71 after distance). The raw association is what a gravity-type confounder would produce. The geography-adjusted result is a failure to detect, not proof that ties never matter. With 27 states and seven transitions, a small effect cannot be excluded: the dyadic intervals allow about −0.06 to +0.02 per doubling.

## Finding 2 | Official counts are reproducible but not interchangeable

- **Overlaps agree.** The 72 overlapping 2021–22 cells and the 103 overlapping 2019–21 cells agree across releases.
- **Totals conflict.** EnviStats' printed 2019 total is 916 below its rows. Two releases give 101,192 and 124,493 for the 2018 national total. West Bengal 2019 appears as 0 in one release and 47,928 in another. Uttarakhand 2018 appears as 689 and 591, and Himachal Pradesh 2020 as 21 and 26.
- **Influential swings are corroborated.** Uttarakhand's 10,622 (2019) and 76 (2020) appear in several state documents. They are not extraction errors, so no defensible correction justifies dropping these states. Testing sites in Uttarakhand rose from 10 to 24 in 2020–21, but throughput is unknown.
- **The standardized Karnataka series has defects.** The 2023 samples field is zero from January to September (the original bulletin shows 6,548 samples on 14 February). On 29 April 2024 two districts' values are mislabelled. Early-January rows repeat the previous year's cumulative. Year-end snapshots reconcile with national totals for 2018 exactly, for 2019–22 within 1–3%, and for 2023 within 14%.

## Finding 3 | Reported changes travel with testing volume (Karnataka)

Δlog positives = Δlog samples + Δlog positivity, for 31 district units and 124 district-transitions over 2018–2022.

- Var(Δlog samples) is 1.05 times Var(Δlog positives), while positivity is 0.27 times (cluster bootstrap 0.20–0.38).
- Regressing Δlog positives on Δlog samples gives a slope of 0.85 (unit-cluster bootstrap 0.75–0.96), 0.74 with year effects, and a correlation of 0.87. Leave-one-out slopes range from 0.75 to 0.87.
- **State:** the 2020 fall in positives (−1.52 log points, about 4.6-fold) is matched by samples (−1.47); positivity changed only −0.05. Bengaluru city samples swing about eight-fold between years while positivity stays at 21–26%.
- Positivity is not mechanically fixed: within years it rises to 23–26% in monsoon months.

## Finding 4 | Neighbour similarity runs through testing, not positivity

The design was prespecified, with 30 Karnataka districts, contiguity weights, 2019–2022 transitions, 9,999 node permutations and Holm correction.

| Change in log … | Mean Moran's I | Holm p | 4-nearest | +2023 |
|---|---:|---:|---:|---:|
| positives | 0.22 | 0.0006 | 0.23 | 0.21 |
| samples tested | 0.15 | 0.007 | 0.16 | 0.14 |
| positivity | 0.02 | 0.34 | −0.05 | 0.04 |

- Binomial sampling noise is only 7% of the variance of positivity changes, so noise does not explain the null.
- A district's count change correlates 0.35 with its neighbours' testing change and 0.05 with their positivity change.
- Leave-one-district-out ranges preserve the pattern.

## What the evidence supports

1. Interstate migration ties do not show a detectable association with dengue trend similarity once geography is controlled with dependence-robust inference.
2. In the one state with denominators, count changes and their spatial similarity mostly reflect testing volume. Shared illness can drive testing, so this is not proof of artefact. But a count-only outcome cannot separate illness from health-system dynamics.
3. Methodologically, dyadic dependence, geographic confounding and surveillance measurement each independently change conclusions, and ignoring any of them would have produced a false positive.

## What it does not support

The evidence does not support any transmission, causal or individual-risk claim. It also cannot generalize the Karnataka results to India: they come from one state and public-sector bulletins, with IgM and NS1 positives summed and only five or six years. The 2011 migration stock is an old proxy for contemporary economic ties. All windows were inspected during discovery, and no held-out confirmation exists.

## Methods used

Source reconciliation and provenance auditing. Frisch–Waugh–Lovell residualization with endpoint fixed effects. Natural cubic splines. WGS84 geodesic and equal-area projected geometry with polygon contiguity. Dyadic-cluster-robust variance (Fafchamps–Gubert; Aronow–Samii–Assenova). MRQAP with double semi-partialling (Dekker et al. 2007). Moran's I with node permutation. Unit-cluster bootstrap. Holm multiplicity control. Leave-one-out influence diagnostics. Delta-method noise decomposition. Pre-registration-style design notes written before analysis.

## Next iteration (options, not commitments)

1. Test a contemporary tie measure (district social connectedness, transport links or trade) against positivity rather than counts.
2. Check whether sentinel-laboratory referral catchments explain testing co-movement.
3. Reframe the project around surveillance measurement: how testing shapes India's reported dengue geography.

Each would need new held-out data for confirmation.

## Reproduce

Run `python dyadic_inference.py` (about 30 s) and `python -m unittest test_dyadic` from this folder. This needs the geography-audit outputs. Folder-level commands are listed in each investigation's README.
