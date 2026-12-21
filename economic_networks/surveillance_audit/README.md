# Surveillance audit and temporal extension | 2026-12-21

Later handoff: the [continuous geography check](../geography_audit/README.md) qualifies this session's positive assessment. Earlier-year support largely disappears under continuous distance; the earlier result below is specific to the border-hop adjustment. The source audit and numerical results remain unchanged.

The extended series makes the negative descriptive association less dependent on the last year. It does not establish a migration effect. This investigation preserves the frozen pilot and uses the same 27 units, 351 pairs, historical migration stocks, endpoint effects and provisional border graph.

Run from the workspace root:

```powershell
python economic_networks/run.py
python economic_networks/surveillance_audit/run_audit.py
```

The audit additionally requires `pypdf==6.20.1` (the installed, tested version). Other dependencies are those of the pilot. Missing public PDFs can be fetched with `python economic_networks/surveillance_audit/fetch_sources.py`. Existing snapshots are never overwritten; changed checksums require review. Raw files and rendered pages are local caches excluded by this folder's `.gitignore`. Redistribution rights have not been assessed.

## Sources and transformations

All four PDFs were accessed and cached on 2026-12-21; SHA-256 hashes are in `manifest.txt`. Each reports aggregate counts, not population-standardized incidence. Different publications below largely reproduce the same NCVBDC reporting system: they provide release cross-checks, not independent measurements of illness.

| Publisher and release | Source URL | Use and caveats |
| --- | --- | --- |
| MoSPI, EnviStats India 2025, Statement 5.22, printed p.245 / PDF p.31 | https://www.mospi.gov.in/sites/default/files/reports_and_publication/statistical_publication/EnviStats/ES1_2025_Comp5.pdf | Visually transcribed all case columns to `envistats_transcription.csv`. The table is an image; pypdf extracts only its page heading. Use 2018–2020 for extension, 2021–2022 for overlap checks. The 2023 column ends on 17 September 2023 and is retained only for audit, never used as annual data. Preserve printed blanks and zeros without treating them as verified surveillance coverage. |
| MoHFW, Lok Sabha USQ 3255, 5 August 2022, Annexure I / PDF p.3 | https://sansad.in/getFile/loksabhaquestions/annex/179/AU3255.pdf?source=pqals | Automated pypdf extraction of 2019–2021 cases; visually checked the full page including Daman & Diu's unnumbered row. Delhi renamed NCT of Delhi. |
| MoHFW, Lok Sabha USQ 309, 21 July 2023, Annexure I / PDF p.3 | https://sansad.in/getFile/loksabhaquestions/annex/1712/AU309.pdf?source=pqals | Automated extraction and visual check of national totals. Documents different 2018–2019 totals from EnviStats. |
| MoHFW, Rajya Sabha USQ 1865, 16 December 2025, PDF p.2 | https://sansad.in/getFile/annex/269/AU1865_LZie7x.pdf?source=pqars | Automated cases/deaths extraction, visually checked all rows. Counts end in November 2025; compare releases to flag discrepancies, never substitute the whole partial year for annual 2025. West Bengal is explicitly not reported; Ladakh is zero in this release but blank in the pilot snapshot. |

The existing `../raw/dengue.html` remains the source for annual 2021–2025. Its footer dates partial 2026 to 28 February 2026. Retrieval date is not a claim that the page represents December surveillance. Andhra Pradesh and Telangana counts are summed to approximate the 2011 migration unit, as in the pilot. Other boundary and name decisions are unchanged.

## Executed audits

- All 72 overlapping 2021–2022 state/UT counts match the pilot snapshot exactly, before aggregation and exclusions.
- All 103 nonmissing 2019–2021 EnviStats cells outside West Bengal match the separate 2022 parliamentary release. This covers all analytical states. It checks transcription/release consistency, not completeness of surveillance. The 2018 state counts have visual checks and internal reconciliation, but no second state-level release check.
- EnviStats' 2019 rows sum to 157,315 while its printed total is 156,399: an internal difference of 916. Other printed column totals reconcile. Do not rescale state counts to force the 2019 total.
- EnviStats prints West Bengal 2019 as zero. The 2022 parliamentary release records 47,928; its full 2019 table sums to 205,243, exactly the 2023 parliamentary national total. Thus numerical zeros in a published table can conflict with a positive count in another release. West Bengal remains excluded from analysis. The 2018 national total is also different (101,192 versus 124,493); its state-level cause was not established here.
- The November 2025 table sums to its published 113,440 cases and 94 deaths. Arunachal Pradesh is the only numeric geographic row with a lower later 2025 case count: 412 versus 170. We cannot resolve whether this is correction, definition change or error. A targeted substitution of 412 leaves the fitted pilot slope unchanged to numerical precision. In both versions this state's final log change exceeds every other state's; the change in all its pair gaps is an additive endpoint term absorbed by the model. It therefore does not explain the pilot instability.

## Exploratory results

The target remains the difference in mean absolute annual log(1 + reported cases) change gaps per doubling of one plus migrant stock, conditional on endpoint effects and border-distance categories. Each selected transition receives equal weight. The eligible units and pair weights stay fixed. These are retrospective reported counts, not true incidence or contemporary travel.

| Outcome window | Transitions | Geography-adjusted slope | Single-state deletion range |
| --- | ---: | ---: | ---: |
| Earlier 2018–2021 | 3 | -0.04248 | -0.05707 to -0.02570 |
| Frozen pilot 2021–2025 | 4 | -0.01510 | -0.02957 to +0.00321 |
| Extended 2018–2025 | 7 | -0.02683 | -0.04136 to -0.01165 |
| Extended, omit 2024–2025 | 6 | -0.01655 | -0.03722 to -0.00196 |
| Extended, omit changes ending 2020 and 2021 | 5 | -0.02395 | -0.03969 to -0.00710 |

Negative means stronger ties accompany more similar changes. Annual adjusted slopes range from -0.08850 (ending 2025) to +0.03907 (ending 2022). Earlier geography adjustment strengthens the negative slope, whereas it weakens it in the pilot. This dependence on geography and period matters: a simple story that geography always explains away the association is unsupported.

The deletion ranges are leverage diagnostics, not confidence intervals. The earlier window includes pandemic disruption and low counts, while the longer window shares endpoints, reporting systems and serially dependent observations. Removing pandemic transitions is a sensitivity analysis, not a way to remove every pandemic effect. All windows were inspected as discovery data; no confirmatory design or held-out validation was used. No p-values or transmission claims are justified. The border graph is still unaudited, and additive endpoint effects cannot control pair-specific climate or reporting similarities.

Machine-readable evidence is in `results/`: annual and period slopes, extended cases, state changes, both extracted parliamentary state tables, total reconciliation differences and release comparisons. Runtime assertions check hashes, unique keys, totals, overlap counts, missingness, the pilot coefficient and the identity between the extended slope and the average annual slope. Re-running must reproduce these CSVs exactly.

## Search record and judgment

Searched NCVBDC/Sansad for 2025 dengue releases and longer annual tables, then searched the contradictory 2019 totals. Considered the NCVBDC December 2023–2024 epidemiological bulletin (`87076317391740140985.pdf`); inspection showed malaria measures, so it was not used for dengue. MoSPI browsing screenshots failed, direct download initially failed through the sandbox proxy, and ordinary text extraction could not read its image table; a permitted download and local Poppler rendering allowed visual verification. Parliamentary PDFs were downloaded and locally rendered. No browser-controlled application or external publication was used.

The negative association is worth retaining as a lead, with more temporal support than the first pilot alone. More regressions on the same graph are unlikely to settle interpretation. The most useful remaining uncertainty is whether the pattern survives independently verified, continuous geography (and reasonable climate similarity controls), because the current border-hop adjustment behaves differently across periods. Any future confirmatory claim requires a written design and genuinely uninspected evidence.
