# Family Remittances to Paraguay by Country of Origin: Measuring a Monthly Central Bank Series

**Preliminary and exploratory research in progress.** Results are measurement exercises and descriptive statistics, can change, and are not an official statistic of any institution.

The views expressed are those of the author and do not necessarily reflect those of the Central Bank of Paraguay.

## Main finding

- Within Table 58, Spain is the main origin as the table records it: it leads in 214 of the 221 months; mean monthly share 51.5 % of the recorded total, 2008-01 to 2026-05 (51.6 % of the cumulative total; `results/01-estimate/resumen_origenes.csv`). The operational definition of origin in the table (how a transfer is assigned to a country, which channels are covered, how countries are reassigned retrospectively) was not verified against the BCP methodological note.
- The 14 origin columns add up to the published total in all 221 months.
- In this sample and with these variables, adding Spanish unemployment and USD/EUR to an AR(1) forecast of Spanish remittances does not lower the full-sample RMSE (137 months) under either window: 18.440 vs 18.405 log points with an expanding window and 18.612 vs 18.286 with a rolling window of at most 84 months. In 2020-2021 the extended model does have the lower RMSE with the expanding window. Retrospective, on revised data, not real time.
- The level nearly doubles in 2011 (ratio 1.85: July-December 2011 over July-December 2010, both from the one release used); the cause is not established.

![Monthly family remittances and origin shares](results/04-figure/remittances_total_and_origin_shares.png)

Figure built by `src/04-figure/figura_remesas.R` from `results/01-estimate/conciliacion_mensual.csv` and `results/01-estimate/participaciones_y_crecimientos.csv`.

## What it does

Part of a research programme on remittances and public finances; this version covers remittances only.

Version 1.2.0 (23 December 2026); what changed is in [`CHANGELOG.md`](CHANGELOG.md).

The brief itself is [`paper/note.pdf`](paper/note.pdf) (8 pages), with short slides in [`slides/slides.pdf`](slides/slides.pdf).

This is a **measurement and replication research brief on family remittances** recorded by the BCP. It rebuilds a set of measurement checks on Table 58 of the BCP statistical annex and one exploratory forecast. The public-finance questions of the research programme are a research agenda, described at the end but not reproduced in this version.

### Remittances (reproducible)

**Data.** Table 58 (*Remesas familiares*) of the BCP *Anexo Estadístico del Informe Económico*, release dated 2026-08-13: 15 series (14 origins plus the published total), monthly, 2008-01 to 2026-05 (221 months, 3,315 observations), in **thousand current US dollars** (sheet header, cell A10). The sheet describes the table as foreign-currency inflows (*ingreso de divisas*, cell A9). The labels `Preliminar` (all 3,315 rows) and `EUR` (the 1,105 rows of European origins) come from the metadata of the extract and are kept unchanged; the sheet supports USD (A10) and marks figures as preliminary only from the 2012 block (A65 "2012 1/", note A257). No deflation and no currency conversion are applied. Specification: [`docs/SPEC.md`](docs/SPEC.md).

**Reconciliation** (`results/01-estimate/conciliacion_mensual.csv`). In all 221 months the published total equals the sum of the 14 origin columns; the maximum absolute residual is 3.9e-10 thousand USD (floating-point representation).

**Origin as recorded.** Every result by origin refers to the origin as Table 58 records it. The operational definition of that origin (how a transfer is assigned to a country, which channels and remittance companies the table covers, and how countries are reassigned retrospectively between groups) was not verified against the BCP methodological note, which was not reviewed. "Spain is the main origin" holds within the table; it is not a statement about where remittances to Paraguay originate under any other definition.

**Composition by origin** (`results/01-estimate/resumen_origenes.csv`, `results/01-estimate/pesos_fijos.csv`). Mean of monthly shares of the recorded total over 2008-01 to 2026-05, and share in 2026-05:

| Origin | Mean share | Share in 2026-05 |
|---|---|---|
| Spain | 51.5 % | 55.5 % |
| United States | 20.8 % | 11.8 % |
| Argentina | 14.4 % | 16.7 % |

Spain, the United States and Argentina together account for 90.96 % of the 2008 total. Shares, the Herfindahl index (`results/01-estimate/concentracion.csv`) and fixed weights describe the recorded value under the origin grouping of the 2026-08-13 release. A BCP methodological note reportedly documents retrospective reclassification of countries between residual categories; that note has not been reviewed here, so changes in composition over time may partly reflect regrouping. `concentracion.csv` and `participaciones_y_crecimientos.csv` carry this label in column `rotulo`.

**Level jump of 2011: cause not established** (`results/02-break-2011/descripcion_salto_2011.csv`). The mean monthly flow goes from 27.0 to 49.8 million USD between the second half of 2010 and the second half of 2011, a ratio of about 1.85 (Spain 1.86, United States 2.12, Argentina 1.08). The ratio compares July-December 2011 with July-December 2010 within the one release used (2026-08-13); it says nothing about how earlier releases recorded those months. Whether the jump reflects a change in BCP coverage or method, or a real increase, is not established.

**Spain retrospective forecast** (`results/01-estimate/evaluacion_pareada.csv`, `results/01-estimate/pronosticos.csv`). Year-on-year log growth of remittances from Spain; AR(1) versus AR(1) plus the lagged 12-month change in Spanish unemployment (FRED LRHUTTTTESM156S) and lagged growth of USD/EUR (FRED DEXUSEU, monthly average). Expanding window, evaluation from 2015-01 to 2026-05 on 137 common months, with Table 58 from the release dated 2026-08-13. Each model is re-estimated every month on the earlier months, with at least 60 training months; the first forecast (2015-01) is estimated on the 71 months from 2009-02 to 2014-12.

| Model | RMSE (log points) | n |
|---|---|---|
| AR(1) with FRED predictors | 18.440 | 137 |
| AR(1) | 18.405 | 137 |
| Zero growth | 21.075 | 137 |
| Persistence | 21.270 | 137 |

In this sample and with these variables, adding the FRED predictors did not lower the full-sample RMSE (137 months) under either window evaluated: 18.440 against 18.405 for the AR with the expanding window, and 18.612 against 18.286 with the rolling window of at most 84 months (84 months from 2016-02; the first 13 forecasts, 2015-01 to 2016-01, use the 71 to 83 months available). The ordering changes with the episode: in 2020-2021 the AR with FRED predictors has the lower RMSE with the expanding window (27.881 against 28.092), but not with the rolling window (28.557 against 27.757; `results/01-estimate/evaluacion_pareada.csv`). The result is limited to this sample, these two variables and these windows; it supports no claim of superiority or equivalence, nor that the variables are irrelevant. Descriptive sensitivity of the difference (`results/03-loss-uncertainty/incertidumbre_perdida_espana.csv`; parameters fixed before running in `config/parity_tolerances.md`): mean difference in squared loss (AR with FRED minus AR) 1.28, 95 % paired moving-block bootstrap interval [−6.00, 7.33] (block 12 months, 9,999 replications, fixed seed), which contains zero. The bootstrap resamples blocks of losses already computed, without re-estimating the models, so its nominal coverage with recursively estimated nested models is not established. A Diebold–Mariano statistic with Newey–West variance (12 lags) is also written to that table as a contrast only; the models are nested, so a normal p-value would not be valid, and none is written. Ordering is by reference month: each forecast uses only rows dated before the target month (test `test_pronostico_orden_por_mes_de_referencia`), but the values are the current revised ones (Spanish unemployment is also seasonally adjusted by the publisher), and a one-month lag does not guarantee that a value, including the lagged remittance itself, had been published by then: **this is not a real-time exercise**.

### What this does not show
- No causal reading of remittances on consumption, poverty or public finances; there is no identification strategy. The forecast coefficients are associations.
- Origin as recorded: results by origin hold within Table 58; the definition of origin in the table was not verified against the BCP methodological note.
- Coverage and breaks: the 2011 level jump is unexplained, the origin grouping may have been revised retrospectively, and the sheet marks figures from 2012 on as preliminary.
- A single origin country in the forecast (Spain); no model for the United States or Argentina in this version.
- The forecast result was not tested against a training sample that starts after the 2011 level jump.
- Vintages: only one release of the BCP annex and the current FRED vintage are used; how the history changes between releases is not measured.

### Research agenda (described, not reproduced in v1)
- **Revisions of budget execution between published releases.** Question: how much the reported execution of the General Budget of the Nation (Presupuesto General de la Nación) changes between successive releases published by the Ministry of Economy and Finance (MEF). Planned data: public MEF execution releases at successive cut-off dates. Not in v1 because the aggregated input built from those releases is not available in this version.
- **Remittances and consumption**, using other tables of the BCP statistical annex.

No code, inputs or outputs of these pieces are included, and no figures from them are reported.

## Reproduce

```sh
sh run_all.sh          # rebuild + verification
sh run_all.sh --check  # verification only
bash paper/build.sh    # note.pdf and slides.pdf
```

Requirements: Python 3 (standard library only; tested with 3.9.6) and R (base R only, including the `png` device; tested with 4.5.1). If `latexmk` is on the path, `run_all.sh` also rebuilds the brief, which needs matplotlib and a TeX distribution with Beamer (see Research brief and slides below); without `latexmk` that step is skipped.

`sh run_all.sh` fetches the two FRED series if they are missing, rebuilds `results/01-estimate/`, `results/02-break-2011/`, `results/03-loss-uncertainty/incertidumbre_perdida_espana.csv`, `results/04-figure/remittances_total_and_origin_shares.png` and the research brief from `data/raw/`, then runs the tests (15). Two outputs can be kept as shipped instead of rebuilt, and the script says so when that happens: the parity table (regenerated only when `PARITY_REFERENCE` points to the reference extract, which is not shipped, and the FRED copies are present; if that step fails for any reason the script continues with the shipped table) and the brief PDFs (when `latexmk` is not available). `sh run_all.sh --check` runs the tests and then `src/common/seal.py --check` (no module manifest may be superseded, modified or missing).

**What each check establishes.** (i) *Hash validation*: every input in `data/raw/` must have the SHA-256 recorded in `config/sources.csv` (both commands; the two FRED copies only when present). This shows that the inputs are the files used, not that those files are correct. (ii) *Rebuild and re-estimation*: only `sh run_all.sh` without `--check` recomputes the outputs from the inputs, re-estimating the Spain forecast models when the FRED copies are present; the rebuilt files overwrite the shipped ones, so `git diff --stat -- results/ ':!results/*/manifest.json'` afterwards shows whether they are reproduced byte for byte (the manifests of the modules sealed again always change, because they record the commit and the date of the run; the parity manifest is kept when its table is not regenerated). Run it in a UTF-8 locale (for example `LC_ALL=en_US.UTF-8`): in the C locale R draws the accented letters of the figure's source note as byte codes. (iii) *Check of saved outputs*: the tests compare the files in `results/<module>/` with the values they record (row and date counts, reconciliation, the figures cited above), recompute the bootstrap from `results/01-estimate/pronosticos.csv` with its seed, and check that `paper/numbers.tex` is regenerated identically. With `--check`, exit status 0 therefore means that the inputs passed hash validation and the shipped outputs agree with the recorded values; it does not mean that the results were re-estimated.

**FRED series (not redistributed).** The two FRED series used by the Spain forecast are downloaded when the code runs and are not shipped, and no file in the repository contains their values or the predictors built from them: `src/01-estimate/analisis_remesas.R` reads the verified copies in `data/raw/` and computes the two predictors (`du_es`, the 12-month change in unemployment, and `g_eur`, the year-on-year log growth of USD/EUR) in memory. `results/01-estimate/panel_espana.csv` keeps only the remittances from Spain. `python3 src/common/download_fred.py` downloads the series and stores them only if their SHA-256 matches the copies used for the published results (`config/sources.csv`); `--verify` checks a copy you already have, and `--compare SERIES FILE` compares another copy with the recorded one, through the predictor built from each (it needs the recorded copy). FRED revises its series in place, so a later download normally differs. Without the recorded copies, `run_all.sh` rebuilds and tests everything else except the parity table, keeps the shipped forecast outputs and ends with **exit status 2** (partial verification: the forecast is neither re-estimated nor checked against the FRED inputs); 1 means a failure. One exception: with `--check`, a FRED copy that is present in `data/raw/` but differs from the recorded one ends with 1, because `seal.py --check` reports the modules that read it as superseded. The parity table `results/05-parity/paridad_referencia.csv` compares the inputs with the reference extract they were taken from (maximum difference 0); that reference is not shipped, so `run_all.sh` keeps the existing table unless a path is given in `PARITY_REFERENCE` and the FRED copies are present. If the annex xlsx is placed in `$FISCAL_DATA_DIR` (default `~/Data/paraguay-fiscal-remittances-research/`) or `data/raw/` (SHA-256 25818cb75022083e13cab48e773038b4f4c82557fa6e307ec50b428eefd9f0ae), a test also compares sheet CUADRO 58 with the extract cell by cell; otherwise it is reported as a declared skip.

### Research brief and slides
`bash paper/build.sh` rebuilds `paper/numbers.tex`, the figures, `paper/note.pdf` and `slides/slides.pdf` from the published CSVs in `results/<module>/`; nothing is estimated there and no estimate in the brief or the slides is typed by hand (a few fixed settings are, such as the minimum of 60 training months and the 13 first forecasts whose rolling window is shorter than 84 months). `make_numbers.py` stops if a published value contradicts one of the main statements the brief makes in words. Needs Python 3 with matplotlib, `latexmk` and a TeX distribution with Beamer; `run_all.sh` calls it when `latexmk` is available.

## Data

Only public series are used. Origins, SHA-256 values, licence, attribution and the status of each URL are in [`DATA_SOURCES.md`](DATA_SOURCES.md) and [`config/sources.csv`](config/sources.csv). The BCP extract is distributed with the repository under the BCP open-data licence (see Citation and licence); the FRED series are not. The BCP URL of the annex is declared there as pending: the BCP site refused automated access, so it has not been confirmed. The BCP annex and the FRED series are revised in place, so a fresh download need not reproduce the shipped files.

## Repository structure

- `config/`: `sources.csv` (SHA-256, publisher and URL status of every input) and `parity_tolerances.md` (tolerances and robustness parameters, fixed before running, except the tolerance of the optional xlsx check, set after the first comparison as the file says).
- `data/raw/`: input series (copies of public series; see below), plus the FRED copies (gitignored). The optional annex xlsx lives outside the repository, in `$FISCAL_DATA_DIR` (default `~/Data/paraguay-fiscal-remittances-research/`).
- `docs/SPEC.md`: specification.
- `config/modules.csv`: the modules, in run order. `results/<module>/`: one current package per module (`01-estimate`, `02-break-2011`, `03-loss-uncertainty`, `04-figure`, `05-parity`), each with a `manifest.json` that records the commit, code, inputs and outputs that produced it. The `commit` field names the development commit the package was sealed from; each public version is published as a single commit, so that commit is not in the public history, and the package is identified by the SHA-256 of its code, configuration, inputs and outputs in the same manifest. The reference extract read by `05-parity` is not shipped and its hash is not in that manifest. `results/logs/`: run logs (gitignored).
- `src/<module>/`: R and Python code, one folder per module; `src/common/`: download, extraction and sealing helpers. `tests/`: Python tests run by `run_all.sh`.
- `paper/`: the research brief (`note.tex`, `note.pdf`), `make_numbers.py` (writes `numbers.tex` from the published CSVs), `make_figures.py` (figures in `paper/figures/`) and `build.sh`. `slides/`: the slides (`slides.tex`, `slides.pdf`), which use the same numbers and figures.

## Citation and licence

The MIT licence (`LICENSE`) covers the code and the author's own text. It does not relicense the sources. The BCP extract in `data/raw/` (`series_mensual_cuadro58.csv`, Table 58 of the statistical annex), and the results derived from it, are distributed under the BCP's licence «Licencia de Uso de la Información y los Datos Abiertos Públicos propiedad del Estado Paraguayo» (<https://www.bcp.gov.py/es/web/institucional/w/licencia-de-uso-de-la-informaci%C3%B3n-p%C3%BAblica>), which permits use, transformation and redistribution with attribution (see `DATA_SOURCES.md`). Attribution: Banco Central del Paraguay, *Anexo Estadístico del Informe Económico*, Table 58 (*Remesas familiares*), release file dated 13 August 2026, extract compiled by the author. The two FRED series (OECD and Federal Reserve Board data, via FRED, Federal Reserve Bank of St. Louis) are downloaded when the code runs and are not redistributed. Cite with `CITATION.cff`.

*This repository is not an official publication or statistic of the Central Bank of Paraguay, of the Paraguayan State or of any other institution, and is not sponsored or endorsed by any of them; it is independent research using public data.*

## Use of AI tools

AI tools assisted with writing and reviewing the code and documentation. All reported results were verified against scripted outputs, and the analysis, interpretation and conclusions are the author's own.
