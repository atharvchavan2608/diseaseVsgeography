# First pilot | State pairs and dengue

This pilot is frozen for comparison. The subsequent [surveillance audit and temporal extension](surveillance_audit/README.md) and the [continuous geography check](geography_audit/README.md) have separate code, sources and outputs. The geography check weakens the interpretation of a stable migration association. Later folders are the [Himalayan reporting audit](himalayan_reporting/README.md) and the [Karnataka denominator feasibility study](denominator_feasibility/README.md). The latter shows that, where samples tested are known, annual changes in reported counts largely track testing volume. The [district geography check](district_geography/README.md) adds that neighbouring districts share testing-volume changes but not detectably positivity changes.

## Inputs

- [Census of India 2011, D-02](https://censusindia.gov.in/nada/index.php/catalog/10743), Office of the Registrar General and Census Commissioner. The workbook records place of last residence and current enumeration. Take district 000, both residence types Total, persons, all durations. Each directed cell counts people enumerated in destination j who previously lived in i. Sum opposite directions. Reasons for moving are unrestricted. This is a historical stock, an imperfect proxy for economic ties. It includes non-work moves.
- [NCVBDC dengue situation](https://ncvbdc.mohfw.gov.in/index4.php?font=Normal&lang=1&level=0&lid=3715&linkid=431), Ministry of Health and Family Welfare. Use cases C, 2021-25. Exclude partial 2026. Published totals reconcile before exclusions. Keep the missing West Bengal 2025 count missing. Published counts reflect testing and reporting. No population denominators are used.
- Both public files retrieved 2026-12-21. See fetch.py for direct URLs and manifest.txt for SHA-256 hashes. Local copies for analysis. Redistribution rights have not been assessed. Do not publish raw files without checking terms.
- borders.csv is a provisional hand-coded undirected land-neighbor graph. Each edge is entered once. It approximates state geography and needs independent GIS verification. Use the 27 states on 2011 boundaries excluding Jammu and Kashmir, plus Delhi. Combine Andhra Pradesh and Telangana as a broad approximation to the old state. Exclude other union territories and omit West Bengal from estimation for incomplete reporting, retaining it as a geographic bridge. These choices give 27 analytical units. The graph ignores travel time, topography and state size.

## Estimand and checks

For each unordered pair compute the mean absolute difference between their annual changes in log(1 + reported cases), over four transitions. This measures similarity of relative changes. It is sensitive to small counts. It cannot determine direction, timing of spread, or individual risk.

Regress the gap on log(1 + two-way migrant stock), with a separate additive intercept per endpoint state, then add categorical shortest border-crossing distance. Equal weight per pair. Report the slope times log(2), the change in gap for a doubling of one plus the stock. Negative means more similar. Both specifications are descriptive. The graph may capture parts of economic connectivity itself. No adjustment yet for common weather, reporting or other pair-specific causes.

The 351 pairs share states. OLS independence-based significance tests would be misleading. Leave out one state or one annual change at a time to diagnose leverage. These ranges are not confidence intervals. A starting reference for inference is [Aronow, Samii and Assenova on dyadic variance](https://isps.yale.edu/resource/cluster-robust-variance-estimation-for-dyadic-data). Shared regional shocks and only 27 endpoints require further assessment before applying asymptotic methods.

## Outputs

cases.csv contains harmonized counts. migration_origin_by_destination.csv has origins as rows and destinations as columns. Its diagonal is a structural placeholder. pairs.csv has one row per pair, with year columns named by the end of each change. sensitivity.csv contains both models and deletions from the geography-adjusted model. All outputs live under results/ here. The entire window is exploratory.
