# Design note | Do reported-count changes reflect positivity or testing volume?

Written 2026-12-21 before computing the decomposition. Exploratory: the year-end totals were glimpsed while checking the panel (BBMP positivity looked flat while samples swung), so nothing here is confirmatory or held out.

**Question.** In the Karnataka district panel, how much of the year-to-year change in reported dengue positives is matched by change in samples tested, and how much by change in test positivity? This bears on the state pilot, whose outcome is change in log reported cases with no denominator.

**Observation.** Year-end (31 December) cumulative `tested` (bulletin label: blood samples collected) and `positive.total` (IgM ELISA + NS1) per reporting unit, from the ARTPARK standardized CSV. Positivity = positives / samples. These are reporting aggregates of the public-sector surveillance system, not incidence.

**Window.** Primary 2018-2022 (four transitions): state year-end positives reconcile with NCVBDC within 3%. Secondary adds 2023 (2023 year-end samples were checked against the October bulletin, but positives fall 14% below NCVBDC). 2017 and 2024 excluded: 2017 has 204 report dates and no national comparison; 2024 ends in August.

**Units.** 30 district units plus BBMP (Bengaluru city corporation, reported separately from Bengaluru Urban district). Vijayanagar (separate only in 2023) is merged into Ballari. Main analysis keeps BBMP as its own unit; sensitivity merges it into Bengaluru Urban. A check confirms each unit's year-end value is not below a later-in-year value by more than a small revision (the January carryover rows are excluded from that check by requiring dates from 1 March).

**Quantities.** For unit d, transition t: dP = Δlog positives, dT = Δlog samples, dR = Δlog positivity, so dP = dT + dR exactly. Report (a) Var(dT)/Var(dP), Var(dR)/Var(dP), 2Cov/Var(dP); (b) OLS slope of dP on dT, with and without transition fixed effects; (c) the same at state level; (d) leave-one-transition-out and leave-one-unit-out ranges; (e) a unit-cluster bootstrap (2,000 draws, seed fixed) for the slope, recognizing that 31 clusters and shared annual shocks make this approximate.

**Seasonal check.** If positivity responds to incidence at all, it should rise in peak transmission months. Using state-level month-end snapshots where all units report, compute monthly increments of samples and positives and monthly positivity, and the within-year association between log monthly samples and positivity. Negative increments (revisions) are kept visible, not imputed.

**What would change the reading.** Annual slope near 1 with dR variance small means count changes are carried by sample volume. That cannot say whether sample volume tracks illness (more febrile patients) or reporting coverage (more labs). Seasonal positivity variation would show positivity can move, making flat annual positivity more suggestive of coverage/selection changes; flat seasonal positivity would suggest testing is effectively restricted to probable cases and positivity is uninformative.
