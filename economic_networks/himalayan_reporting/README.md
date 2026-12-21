# Himalayan reporting audit | 2026-12-21

The influential states' sharp dengue swings cannot simply be dismissed as transcription mistakes. State sources corroborate the main counts, but document changing testing capacity and geographically concentrated vulnerability. Two smaller official count disagreements remain unresolved. An independently operated laboratory reports a decrease in Uttarakhand positivity in 2024, so a purely administrative explanation is also unproven. We cannot separate changing illness from changing ascertainment using these aggregate sources.

This is a source investigation, not another migration model. It does not restore the weakened migration-dengue claim. No prior counts, geographic measurements or regression results were changed. All observations remain discovery evidence; there is no independent validation or confirmatory test.

## Reproduce and evidence

From the workspace root:

```powershell
python economic_networks/himalayan_reporting/fetch_sources.py
python economic_networks/himalayan_reporting/run_audit.py
```

Dependencies: those of the existing surveillance audit (`pypdf==6.20.1`, pandas, NumPy, requests, BeautifulSoup). The source fetcher downloads only missing files and checks the reviewed manifest. Six downloaded sources and the manually transcribed laboratory rates have SHA-256 checksums in `manifest.txt`. PDFs, HTML snapshots, extracted text and rendered pages are ignored local caches under `raw/`. License/redistribution permissions have not been established; no raw publication is authorized by this investigation.

Outputs in `results/`:

- `plan_case_comparison.csv`: eight state-year comparisons, including both discrepancies.
- `testing_centre_counts.csv`: the state NHM page's dated testing-centre counts.
- `lab_surveillance_comparison.csv`: the lab's eight selected state/UT rate pairs alongside national reported counts. It is not a harmonized disease panel.

The plan tables were extracted with pypdf and visually checked on complete rendered pages, including column headers and surrounding geographic context. The HP letter is image-only: both pages were visually checked rather than treating empty text extraction as empty content. NHSRC's two-page account was read and visually checked. HTML rates were checked against the cached publisher text, with article publication metadata inspected. Runtime assertions check hashes, unique years/names, table widths, expected discrepancies, the NHM testing-centre statement, NHSRC numeric cross-reference and all manually entered rates. A second run reproduces all three CSVs byte-for-byte.

## Source register

All accessed 2026-12-21. All observations are retrospective public aggregates. Publications largely repeat the same government reporting stream unless explicitly identified as laboratory data; repetition is not independent measurement of illness.

| Source / publisher | URL and vintage | Observation, access and transformation |
| --- | --- | --- |
| Uttarakhand NHM, NVBDCP webpage | https://nhm.uk.gov.in/division/national-vector-borne-disease-control-programme/ | Undated webpage with explicitly labelled 2019-2021 cases and 2020-2021 testing centres. Parse HTML; preserve data vintage rather than treating retrieval date as an update of surveillance. Cached `uttarakhand_nhm.html`. |
| Uttarakhand health department / NCDC, state climate-health action plan | https://ncdc.mohfw.gov.in/uploads/pdf/state31.pdf | Planning document hosted by NCDC; 2017-2021 VBD table, printed p.49 / PDF p.57. Extract only dengue cases for common 2018-2021 years. Cached `uttarakhand_plan.pdf`. The enclosing plan is not a disease microdataset and does not give annual dengue samples tested. |
| Himachal Pradesh health department / NCDC, state climate-health action plan | https://ncdc.mohfw.gov.in/uploads/pdf/state10.pdf | 2018-2021 VBD table and sentinel-site discussion, printed p.43 / PDF p.51. Extract dengue column. Cached `himachal_plan.pdf`. Older indexed January-2025 path returned HTTP 404; this working URL was found and separately downloaded, not silently assumed identical to the indexed file. |
| NHM Himachal Pradesh, Mission Director letter | https://nhm.hp.gov.in/storage/app/media/uploaded-files/letter-regarding-dengue-cases-reported-on-ihip-and-measures-to-be-taken-2.pdf | Stamp dated 15 September 2023. Two-page operational response to rising IHIP reports, including diagnostic supplies and timely laboratory reporting. Cached `himachal_letter_2023.pdf`. Instructions establish an expressed operational concern, not measured stockouts, compliance, reporting loss or a change in surveillance definition. |
| NHSRC / NHM, Fostering Resilience best-practices compendium | https://nhsrcindia.org/sites/default/files/2025-02/Best%20Practices%20CTB%20Final.pdf | Hosted under February 2025; Uttarakhand dengue campaign, printed pp.93-94 / PDF pp.95-96. Reports 4,320 ELISA-positive cases labelled 2023 and 10,622 labelled 2019, while surrounding programme discussion uses fiscal years. Used only as numeric/assay context, not as a separately harmonized annual series or causal evaluation. Cached `nhsrc_best_practices.pdf`. |
| Thyrocare, laboratory-authored blog | https://blog.thyrocare.com/dengue-prevalence-in-india-a-perspective/ | Metadata publication 16 January 2025. Reports 2023-2024 positivity among its tested patients/samples; not population prevalence. Tests mix rapid and ELISA methods, with about two-thirds ELISA overall. Its 2024 state summary mentions excluding states with fewer than 250 samples; applicability to every year/comparison is not specified. State-year denominators, assay-stratified counts, referral geography, deduplication and stable coverage are not supplied. Manually transcribed eight selected pairs to `thyrocare_transcription.csv`. Cached `thyrocare.html`. This source is operationally separate from NCVBDC but is a commercial, non-peer-reviewed, selected testing population. |

The existing frozen NCVBDC snapshot and audited extended counts are comparators. Their source definitions and known incomplete West Bengal coverage are unchanged. The private-lab table retains West Bengal's rates but suppresses its reported-case percentage comparison, because its annual surveillance coverage is incomplete. Chandigarh is labelled outside the 27-unit project universe. There is no silent expansion of the model population.

## Findings

**Most major counts recur in state sources.** Uttarakhand's NHM page and state action plan repeat 10,622 (2019), 76 (2020), and 738 (2021). The plan's common-year table matches our series in three of four years; 2018 is 591 versus 689. Himachal's plan matches 4,672 (2018), 344 (2019), and 349 (2021); 2020 is 26 versus 21. Thus six of eight common state-year cells agree, with two unresolved disagreements. We have no basis to choose the plan counts as corrections. Small numerical disagreement is different from evidence that the much larger swings are artefacts.

**Testing access changed, but the size of ascertainment change is unknown.** Uttarakhand NHM reports 10 functional dengue testing centres in 2020 and 24 in 2021, a 2.4-fold site-count increase. That is not a 2.4-fold increase in diagnostic throughput, coverage, ascertainment or illness. There are no matched annual tested-sample counts here. The 2023 HP letter requests adequate kits, functioning diagnostics and prompt reporting. It does not quantify missed cases. These sources support taking surveillance seriously; they cannot quantify or correct its bias.

**Whole-state geography remains an approximation.** Uttarakhand's plan identifies Dehradun, Haridwar, Nainital and Udham Singh Nagar as more vulnerable VBD districts than the hill districts. This is a vulnerability statement, not a count-based share of dengue burden. Himachal's plan describes seven sentinel sites and explicitly explains the foothill placement of four sites by environmental similarities to Punjab and Haryana. These statements make a single state-area centroid an incomplete representation of surveillance/risk geography. They do not justify moving coordinates to outcome-selected locations. Likewise, the plans' assertions linking migration or climate to disease are not treated as identified causal evidence for our hypothesis.

**Independent testing evidence gives a limited contrary signal.** The lab article reports Uttarakhand positivity falling from 34.3% to 18.5% in 2023-2024, a 15.8 percentage-point decrease. The NCVBDC count falls from 4,320 to 494 (88.6%). Both move downward, which is compatible with a real decrease among tested people; changing selection and assay mix could also change positivity. Their magnitudes have different denominators and cannot be equated. This does not establish a population-incidence decline or rule out reporting loss.

The same selected lab article reports Punjab positivity rising from 12.35% to 31.5%, while NCVBDC counts fall from 13,687 to 6,260 (54.3%). Chandigarh also has opposite directions. These are reasons to avoid interchangeable use of positivity and reported counts, not proof that either system is wrong. The eight selected examples were chosen for publication by the lab; no sign-agreement test or countrywide generalization is warranted.

The laboratory write-up does not reconcile its overall 2024 positivity (17.63%) with its two stated age-group positivity rates (39.46% under 40, 25.14% over 40). Without subgroup denominators and definitions, the discrepancy cannot be resolved. The article also leaves the role of IgG versus acute-infection results unclear. We therefore give it limited weight and do not use it to validate, normalize or replace NCVBDC data. No confidence intervals are calculated without state-year counts.

NHSRC describes a substantial dengue campaign and attributes a reduction to it. This is a programme account comparing two years, without a counterfactual design. We corroborate its numerical reference and ELISA label but do not adopt its causal success claim or mix its fiscal-year discussion into our calendar-year analysis.

## Consequential searches, failures and scope

Searched the exact unusual counts, testing volume/capacity and district concentration for both states. This found state sources, the 2023 HP operational letter, the private-lab report and contrary press coverage. One April 2025 press account stated more than 3,000 Uttarakhand cases in 2024, whereas another September 2025 account repeated 494; neither is used to replace the official series. A working primary district-year dengue testing panel for both states was not obtained in this search.

An IDSP outbreak-only paper was considered (https://jpmsonline.com/article/mapping-outbreaks-in-the-mountains-a-five-year-epidemiological-surveillance-analysis-of-communicable-disease-outbreaks-in-himachal-pradesh-india-1060/). Outbreak events and cases attached to those events are a different observation universe from all annual dengue reports; outbreak zeros must not fill annual surveillance gaps. The paper also has inconsistent all-disease 2024 totals between its prose and table, so it was not promoted as a replacement data source. No data from it were imported.

A district-authored Kangra study was located through PubMed (https://pubmed.ncbi.nlm.nih.gov/38933797/): its abstract describes tested suspects and positives over 2017-2022. This is a feasible example of a denominator-aware district source, but only the abstract was reviewed here, and no data were extracted or used in the analysis. It does not supply a multi-state panel. The indexed HP plan download returned 404 before the working NCDC URL was found. Direct web opening of the lab page failed, but its public HTML downloaded successfully. Six complete relevant PDF pages were rendered and inspected; no external contact, publication or person-level extraction occurred.

## Research decision

Do not label the Himalayan observations erroneous and remove them to obtain a preferred result. Do not correct cases by the number of testing sites. We cannot attribute the state-count swings to transmission, testing, reporting, climate, control campaigns or migration from the evidence available here.

Pause further regression refinement of the interstate annual migration-dengue pilot. Its geographical sensitivity is unresolved, and this audit provides neither a corrected outcome series nor evidence that reporting artefacts alone explain it. The useful remaining uncertainty is whether a stable finer-scale panel can pair tested suspects and confirmed positives with compatible geography and economic connections. Source feasibility should precede further modelling; a smaller credible regional study may be more informative than a larger state-pair regression. The next investigation may pursue that or another better-measured connection, without committing to a final project.
