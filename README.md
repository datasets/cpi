<a className="gh-badge" href="https://datahub.io/core/cpi"><img src="https://badgen.net/badge/icon/View%20on%20datahub.io/orange?icon=https://datahub.io/datahub-cube-badge-icon.svg&label&scale=1.25" alt="badge" /></a>

Since 2010 consumer prices have risen 133% in India, 53% in the UK, 44% in the United States (to 2024) and 18% in Japan. Annual consumer price index for countries and economies, measured against **2010 = 100**. An index of 150 means consumer prices are 50% higher than in 2010; it does not mean annual inflation is 150%.

## Data

[World Bank World Development Indicators, indicator FP.CPI.TOTL](https://data.worldbank.org/indicator/FP.CPI.TOTL), sourced from the IMF's International Financial Statistics database. The source covers 1960 onward, with coverage varying by economy. Only published observations are included; missing values are not estimated. World Bank regional aggregates are absent from this indicator's nonempty observations.

`data/cpi.csv` contains `Country`, `Country Code`, `Year` and `CPI`. The source's country and economy names and codes are preserved. `archive/cpi-source.zip` preserves the most recently downloaded World Bank CSV bundle; `archive/source.json` records its URL, publication date and SHA-256 checksum. Monthly refreshes replace this archive; earlier versions remain in Git history.

## Preparation

```sh
python3 scripts/cpi2datapackage.py
python3 scripts/test_cpi.py
```

To reproduce the committed data without a download:

```sh
python3 scripts/cpi2datapackage.py --source archive/cpi-source.zip
```

The monthly workflow runs regression checks and the shared DataPressr data gate before committing data, source archive and metadata to main.

## Version 3 correction

Version 3.0.0 repairs [issue #12](https://github.com/datasets/cpi/issues/12). Earlier releases downloaded `FP.CPI.TOTL.ZG`, annual inflation in percent, while labelling it as a CPI index. The repaired data uses `FP.CPI.TOTL`, an index with **2010 = 100**, replacing the erroneous values rather than rebasing them. For example, the US observation for 2010 changes from about 1.64 (annual inflation) to 100 (CPI index).

The correction reduces observations from 11,547 to 9,284 because the index source has fewer nonempty economy/year observations than the inflation source. All 9,284 index observations are retained, across 192 economies and 1960–2025 in the source dated 11 November 2026. Column names remain unchanged; the schema now matches the existing `Country` column. Users needing annual inflation should use [the inflation indicator](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG).

## License and attribution

The processing code retains its existing GPL-3.0 license in `LICENSE`; the following terms apply to the data.

Source data: World Bank World Development Indicators, using IMF International Financial Statistics, indicator FP.CPI.TOTL. The [indicator page](https://data.worldbank.org/indicator/FP.CPI.TOTL) declares **[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)**. This package reshapes the source to one row per economy and year; it does not alter source values. Credit the World Bank and original provider and identify this reshaping when reusing the data. Version 3 corrects the previous PDDL metadata label to reflect the source's declared license.
