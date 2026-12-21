# Economic connections and reported disease in India

**Active research question**  Do economically connected places show more similar changes in reported disease once geography is taken into account?

Start with [AGENTS.md](AGENTS.md) and the latest [run log](RUNLOG.md). A fresh assistant that reads repository instructions can resume with "Continue the active investigation". In other tools ask the assistant to read those files first. No assistant or external API is required for the baseline. No background job runs between sessions.

## Reproduce the pilot

From this root with Python 3.12, use the following PowerShell commands for a new environment.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r economic_networks/requirements.txt
.\.venv\Scripts\python.exe economic_networks/run.py
.\.venv\Scripts\python.exe -m unittest discover -s economic_networks
~~~

With the existing environment use python economic_networks/run.py and python -m unittest discover -s economic_networks. Run without optimization so assertions execute. Direct dependencies are pinned to the tested versions. Downloaded source snapshots (every `raw/` folder) are not in the repository, because their redistribution terms are unassessed. Run python economic_networks/fetch.py first, and each investigation folder's `fetch_sources.py` before its analysis. These scripts retrieve missing files only and verify them against the committed SHA-256 manifests. Live pages can change. A checksum mismatch requires review or recovery of the original snapshot. Do not blindly refresh the manifest.

See [pilot methods and data](economic_networks/README.md), [state pairs](economic_networks/results/pairs.csv) and [sensitivity analysis](economic_networks/results/sensitivity.csv). Earlier exploratory work is indexed in [ideas](ideas/README.md). Its inputs and scripts are unnecessary for this project.

## Iteration 1 wrap-up (start here)

The [synthesis](economic_networks/synthesis/README.md) consolidates all findings to date. With dyadic-robust and QAP inference, the state migration–dengue association is significant without geography (QAP p = 0.0002) but not under any geographic control (12 fits, smallest p = 0.066). In Karnataka, district count changes and their neighbour similarity mostly track testing volume, not positivity. Run `python economic_networks/synthesis/dyadic_inference.py`.

## Current investigation

The latest [district geography check](economic_networks/district_geography/README.md) finds that, across 30 Karnataka districts, neighbours' annual changes in reported positives cluster (mean Moran's I 0.22, Holm p = 0.0006), and so do changes in samples tested (0.15, p = 0.007). Positivity changes show no detectable clustering (0.02, p = 0.34), and the null is not explained by sampling noise. Geographic similarity in counts therefore shows up as similarity in testing volume. An economic-tie measure should be tested against a denominator-aware outcome, not counts alone. Run it with `python economic_networks/district_geography/run_spatial.py`, which reuses the geography-audit `_deps`.

The preceding [Karnataka denominator feasibility study](economic_networks/denominator_feasibility/README.md) finds one credible finer-scale panel with tested samples: ARTPARK's standardized district-day Karnataka bulletins. Its year-end totals reconcile with national counts for 2018–2022, and it has a documented 2023 denominator gap and 2024 label swaps. Across 124 district-year changes (2018–2022), change in log positives tracks change in log samples tested (slope 0.85, correlation 0.87), while positivity varies far less. The count-only outcome used by the state pilot therefore mixes illness with testing volume, at least in this state. No district-pair economic tie measure has been found yet. Run it with the commands in that folder's README.

The preceding [Himalayan reporting audit](economic_networks/himalayan_reporting/README.md) corroborates the main unusual state counts, documents changing testing capacity and two unresolved count discrepancies, and finds that a separate lab's positivity data do not justify a simple reporting-artefact explanation. It supplies no defensible correction of the series. Further regression refinement of the interstate annual migration-dengue pilot is paused; a credible finer-scale disease/testing panel should be established before more modelling.

The earlier [continuous geography check](economic_networks/geography_audit/README.md) weakens the migration-dengue lead. Earlier-year support largely disappears with continuous distance, the extended estimate depends on influential states and the last transition, and migration adds little descriptive fit after geography. The existing border graph agrees with the checked polygon source. These exploratory results do not yet support a robust independent economic-connection claim.

The earlier [surveillance audit and 2018–2025 extension](economic_networks/surveillance_audit/README.md) adds checked annual counts and documents conflicting official releases, a partial-year column and an inconsistent published total. All investigations preserve the frozen pilot.

Reproduce the pilot, then `python economic_networks/surveillance_audit/run_audit.py` (additional dependency: `pypdf==6.20.1`). The geography folder's README lists its additional GIS dependencies, preparation, analysis and verification commands. Its [comparison chart](economic_networks/geography_audit/results/geography_comparison.png) displays the geographic sensitivity.

The Himalayan source audit runs with `python economic_networks/himalayan_reporting/run_audit.py` using the existing surveillance-audit dependencies; it does not refit models.
