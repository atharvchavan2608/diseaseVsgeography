# Denominator feasibility | Karnataka district dengue testing panel

**Question.** Is there a credible finer-scale panel that reports both tested samples and positives (the gap left by the [Himalayan reporting audit](../himalayan_reporting/README.md))? If so, what does the denominator reveal about the count-only outcome used in the state pilot?

**Short answer.** Yes for one state. The ARTPARK standardized Karnataka series gives district-day cumulative samples and positives. Its year-end snapshots reconcile with the national annual series for 2018–2022, and four original bulletins confirm the extraction. In this panel, annual changes in reported positives mostly track changes in the number of samples tested. Positivity varies much less. A count-only outcome therefore cannot separate illness from testing volume here. No district-pair economic tie measure is available yet.

The audit part of this folder was built in a session that stopped before documentation. The next session re-ran it, reproduced it byte-for-byte and documented it, then added the decomposition (`decompose.py`, design in [DESIGN_decomposition.md](DESIGN_decomposition.md)).

## Sources (all accessed 2026-12-21; hashes in `manifest.txt`)

- **ARTPARK public data, dataset 0015, "Karnataka Dengue Daily Summary Data (2017–2024)"**, pinned to GitHub commit `9d940e60a9ba680d5ad69eddd81d28b83ce43f47` of `dsih-artpark/publicdata`. The CSV has 76,114 rows and 28 columns, keyed by district and report date, with cumulative and daily suspected, tested, IgM-positive, NS1-positive, total-positive and death counts. Its stated upstream is the Karnataka Health and Family Welfare Commissionerate's daily reports. The dataset page warns that "discrepancies in the data are expected". The repository LICENSE is GPL-3.0, a software licence; terms for the data itself are not stated separately. Local use only. Do not redistribute the raw CSV without clarifying.
- **Original Karnataka "Daily Report of Dengue" bulletins** (Joint Director NVBDCP, Karnataka) for 14 Feb 2023, 26 Oct 2023, 23 Apr 2024 and 29 Apr 2024, as archived on the ICTS Dengue data portal (`dataportal.icts.res.in`). The column labelled "tested" in the standardized data is the bulletin's "Blood sample collected". Bengaluru city (BBMP) appears as a separate row outside the district total. The bulletins have no explicit licence.
- `raw/*.txt` and `raw/*-1.png` are local text extractions and page renderings made for visual checks. They are derived files, not hashed.
- The frozen Census D-02 workbook was re-read for district detail. It has only district code 000 for Karnataka, so there is no district migration network (`results/migration_granularity.json`).

`fetch_sources.py` downloads missing files only and verifies hashes. `raw/` is git-ignored.

## Audit findings (`audit_karnataka.py`, `check_bulletins.py`, `plot_audit.py`)

- Units: 30 districts plus BBMP through 2022. Vijayanagar appears separately from 2023 and is merged into Ballari for annual work. There were no exact duplicate rows. 143 unit-dates (286 rows, all in 2024, Bengaluru Urban and Gadag) carry conflicting values and are excluded. 150 `#REF!` spreadsheet tokens became missing.
- Every year's early-January rows carry the previous year's cumulative. Annual totals must use 31 December snapshots, never within-year maxima. After 1 March, only one unit-year exceeds its year-end value, by one case (`results/year_end_revision_check.csv`).
- State year-end positives versus NCVBDC: 2018 exact; 2019–2022 short by 136–269 (1–3%); 2023 short by 2,761 (14%) (`results/terminal_state_reconciliation.csv`).
- **2023 denominator gap:** from 1 January to about 11 September 2023, the standardized `tested` field is zero while positives accumulate. The original 14 Feb 2023 bulletin shows 6,548 samples (6,036 district + 512 BBMP); this was checked visually. On that date the standardized data matches the bulletin for only 1 of 32 rows. It matches 32/32 on 26 Oct 2023 and 23 Apr 2024. On 29 Apr 2024 the standardized data assigns Bengaluru Rural's values to Bengaluru Urban and Yadgir's to Gadag (28/32 match) (`results/bulletin_comparison.csv`, `results/denominator_gap_2023.png`). Monthly 2023 positivity is therefore available only from September.
- 2024 ends on 28 August. 2017 has 204 report dates and no national comparison. Both are excluded from annual analysis.

## Decomposition (`decompose.py`; exploratory)

The panel uses year-end samples T and positives P for 31 units, 2018–2022 (four transitions, n = 124). By identity, Δlog P = Δlog T + Δlog positivity.

| | 2018–2022 | adding 2023 | BBMP merged into Bengaluru Urban |
|---|---:|---:|---:|
| Var(Δlog T) / Var(Δlog P) | 1.05 | 1.03 | 1.06 |
| Var(Δlog positivity) / Var(Δlog P) | 0.27 (bootstrap 0.20–0.38) | 0.28 | 0.27 |
| 2 Cov / Var(Δlog P) | −0.32 | −0.31 | −0.34 |
| Slope of Δlog P on Δlog T | 0.85 (0.75–0.96) | 0.85 | 0.84 |
| …with transition fixed effects | 0.74 | 0.75 | 0.71 |
| Correlation | 0.87 | 0.86 | 0.87 |

Intervals are 2,000-draw unit-cluster bootstrap percentiles. They are approximate with 31 clusters and shared annual shocks. Leave-one-transition-out slopes range from 0.75 to 0.86, and leave-one-unit-out slopes from 0.81 to 0.87. Each transition separately gives slopes of 0.59 (2019), 0.84, 0.81 and 0.88 (2022).

State totals: samples 28.1k → 84.9k → 19.6k → 49.7k → 82.4k → 127.8k (2018–2023), positives 4.4k → 16.9k → 3.7k → 7.2k → 9.6k → 16.5k. Positivity was 16%, 20%, 19%, 14%, 12% and 13%. The 2020 fall in positives (−1.52 log points, about 4.6-fold) is matched by samples (−1.47). Positivity moved only −0.05. In 2021–2022 samples grew faster than positives, and positivity fell. BBMP samples swing about eight-fold between years while its positivity stays at 21–26%.

Positivity can move within a year. Month-end state increments peak at 23–26% in June–October of 2018–2020, against 8.7–21.6% in January–May of those years. One anomalous August 2018 value of 3.3% is kept. The 2021 peak is 20%, and no 2022 month exceeds 16% (`results/state_monthly_increments.csv`, `results/seasonal_positivity_summary.csv`). Nine of 72 monthly increments are missing or negative because of revisions and were not imputed. The within-year correlation between monthly log samples and positivity is positive in 2018, 2019 and 2021 and negative in 2020 and 2022, so no stable seasonal relation is claimed.

![positives vs samples](results/positives_vs_samples.png)

**Reading.** In this panel most of the variation in annual count change appears as variation in testing volume. Positivity varies less and partly offsets it. This does **not** mean the count changes are artefacts. Testing volume responds to febrile illness, so more dengue can mean more tests. It also responds to reporting coverage, such as how many labs and sites feed the bulletin, to care-seeking (2020) and to programme effort. The data cannot separate these channels. The negative covariance has at least two explanations. Testing may expand into lower-probability patients. Alternatively, recording error in samples enters log positivity with the opposite sign; Bengaluru Urban's 2018 figures of 26 samples and 25 positives suggest that such errors exist. The monthly variation shows that positivity is not mechanically fixed. That makes the near-flat 2019→2020 annual positivity, during a 4.6-fold count fall, worth noting. It is equally consistent with a real incidence fall in which testing scaled with fever, and with a contraction in testing or reporting. Positivity alone is not a validated incidence index.

**Implication for the project.** The state pilot's outcome is the change in log reported cases. In the one state where a denominator is available, that quantity behaves mainly as a change in testing volume. Pairwise similarity of count changes may therefore partly reflect similar shifts in testing, health-system disruption or reporting, and economically linked places can share those too. This is one state, a public-sector reporting stream and six years; national generalisation is unwarranted.

## Limitations

The public-sector bulletin scope relative to private labs is unknown. IgM and NS1 positives are summed, and the IgM share may vary. Bulletin samples may differ from distinct persons tested. District boundaries changed (Vijayanagar). This is exploratory work on data already glimpsed, with no held-out confirmation.

## Reproduce

From `economic_networks/denominator_feasibility/`: `python fetch_sources.py` (only if `raw/` is absent), then `python audit_karnataka.py`, `python check_bulletins.py` (needs `pypdf`), `python check_migration.py`, `python plot_audit.py`, `python decompose.py`, and `python -m unittest test_decompose`. All outputs regenerate byte-identically. The large row-level files `results/audited_report_rows.csv` and `results/flagged_rows.csv` are git-ignored.
