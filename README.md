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

This is a **measurement and replication research brief on family remittances** recorded by the BCP. It rebuilds a set of measurement checks on Table 58 of the BCP statistical annex and one exploratory forecast. The public-finance questions of the research programme are a research agenda, described in [`docs/RESULTS.md`](docs/RESULTS.md) but not reproduced in this version.

The measurement checks and the forecast, with their tables, are in [`docs/RESULTS.md`](docs/RESULTS.md).

### What this does not show
- No causal reading of remittances on consumption, poverty or public finances; there is no identification strategy. The forecast coefficients are associations.
- Origin as recorded: results by origin hold within Table 58; the definition of origin in the table was not verified against the BCP methodological note.
- Coverage and breaks: the 2011 level jump is unexplained, the origin grouping may have been revised retrospectively, and the sheet marks figures from 2012 on as preliminary.
- A single origin country in the forecast (Spain); no model for the United States or Argentina in this version.
- The forecast result was not tested against a training sample that starts after the 2011 level jump.
- Vintages: only one release of the BCP annex and the current FRED vintage are used; how the history changes between releases is not measured.

## Reproduce

```sh
sh run_all.sh          # rebuild + verification
sh run_all.sh --check  # verification only
bash paper/build.sh    # note.pdf and slides.pdf
```

Requirements: Python 3 and R (base packages); the brief also needs matplotlib, `latexmk` and a TeX distribution with Beamer. The two FRED series are not redistributed: `run_all.sh` downloads them and keeps them only if their SHA-256 matches. Without them the forecast is not re-estimated and the exit status is 2. What each check establishes is in [`docs/REPRODUCE.md`](docs/REPRODUCE.md).

## Data

Only public series are used. Origins, SHA-256 values, licence, attribution and the status of each URL are in [`DATA_SOURCES.md`](DATA_SOURCES.md) and [`config/sources.csv`](config/sources.csv). The BCP extract is distributed with the repository under the BCP open-data licence (see Citation and licence); the FRED series are not. The BCP URL of the annex is declared there as pending: the BCP site refused automated access, so it has not been confirmed. The BCP annex and the FRED series are revised in place, so a fresh download need not reproduce the shipped files.

## Repository structure

- `config/`: `sources.csv` (SHA-256, publisher and URL status of every input) and `parity_tolerances.md` (tolerances and robustness parameters, fixed before running, except the tolerance of the optional xlsx check, set after the first comparison as the file says).
- `data/raw/`: input series (copies of public series; see below), plus the FRED copies (gitignored). The optional annex xlsx is not in Git: it lives in `data/external/` (or `$FISCAL_DATA_DIR`).
- `docs/`: specification (`SPEC.md`), detailed results (`RESULTS.md`) and reproduction (`REPRODUCE.md`).
- `config/modules.csv`: the modules, in run order. `results/<module>/`: one current package per module (`01-estimate`, `02-break-2011`, `03-loss-uncertainty`, `04-figure`, `05-parity`), each with a `manifest.json` that records the commit, code, inputs and outputs that produced it. The `commit` field names the development commit the package was sealed from; each public version is published as a single commit, so that commit is not in the public history, and the package is identified by the SHA-256 of its code, configuration, inputs and outputs in the same manifest. The reference extract read by `05-parity` is not shipped and its hash is not in that manifest. `results/logs/`: run logs (gitignored).
- `src/<module>/`: R and Python code, one folder per module; `src/common/`: download, extraction and sealing helpers. `tests/`: Python tests run by `run_all.sh`.
- `paper/`: the research brief (`note.tex`, `note.pdf`), `make_numbers.py` (writes `numbers.tex` from the published CSVs), `make_figures.py` (figures in `paper/figures/`) and `build.sh`. `slides/`: the slides (`slides.tex`, `slides.pdf`), which use the same numbers and figures.

## Citation and licence

The MIT licence (`LICENSE`) covers the code and the author's own text. It does not relicense the sources. The BCP extract in `data/raw/` (`series_mensual_cuadro58.csv`, Table 58 of the statistical annex), and the results derived from it, are distributed under the BCP's licence «Licencia de Uso de la Información y los Datos Abiertos Públicos propiedad del Estado Paraguayo» (<https://www.bcp.gov.py/es/web/institucional/w/licencia-de-uso-de-la-informaci%C3%B3n-p%C3%BAblica>), which permits use, transformation and redistribution with attribution (see `DATA_SOURCES.md`). Attribution: Banco Central del Paraguay, *Anexo Estadístico del Informe Económico*, Table 58 (*Remesas familiares*), release file dated 13 August 2026, extract compiled by the author. The two FRED series (OECD and Federal Reserve Board data, via FRED, Federal Reserve Bank of St. Louis) are downloaded when the code runs and are not redistributed. Cite with `CITATION.cff`.

*This repository is not an official publication or statistic of the Central Bank of Paraguay, of the Paraguayan State or of any other institution, and is not sponsored or endorsed by any of them; it is independent research using public data.*

## Use of AI tools

AI tools assisted with writing and reviewing the code and documentation. All reported results were verified against scripted outputs, and the analysis, interpretation and conclusions are the author's own.
