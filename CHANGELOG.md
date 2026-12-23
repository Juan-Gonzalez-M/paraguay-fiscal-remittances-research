# Changelog

All numbers cited in `README.md` are copied from the output files named next to them. The status of the repository remains **preliminary**.

## v1.2.0 (2026-12-23)

Shorter slides and more precise wording in the Research Brief. No estimate, table value, figure or input changed.

- Slides: a shorter version (8 main slides and 5 in the appendix, plus a divider) replaces the previous one. The motivation slide and the former closing slide are gone (the conclusion now closes the talk), the table of shares appears only in the appendix, and the full table of forecast errors is now there too. The longer version remains in the Git history (v1.1.4).
- Research Brief, wording corrected in eight points:
  - it documents "what the published table contains and where its level jumps" (before, "how the series is built and where it breaks"), because the compiler's methodology was not reviewed;
  - Spain is "the main recorded origin" (before, "throughout"), because Argentina leads in 7 of the 221 months;
  - the rolling window is of at most 84 months, and the first 13 forecasts use fewer (before, "84 months"); the slides say "at most 84 months" too;
  - with the expanding window the two forecasts are usually close, with some larger gaps, mostly in 2015 (before, "stay close throughout");
  - the autoregressions have a lower RMSE than the naive benchmarks over the 137 months together, but not in 2015-2019;
  - whether the forecasts could have been made in real time "was not assessed" (before, they could not have been), because the dates on which each value was published were not checked; the slides say the same, and `docs/SPEC.md` now says "not a real-time exercise" (before, "not a forecast available at the time");
  - the small rise for Argentina in 2011 is limited to the two half-years compared, because its figures in late 2010 are uneven; the slides say the same;
  - it cites this version of the repository (before, 1.1.1).
- `paper/style/pub.mplstyle` goes back to the font the published figures were drawn with (v1.1.4 had changed the file without redrawing them), so `paper/build.sh` reproduces the shipped figures; the rest of `paper/style/` stays at style 1.1. Both PDFs were rebuilt.
- README: version and date, and which fixed settings are typed in the text of the brief, and that `make_numbers.py` checks the main statements in words, not all of them.
- `CITATION.cff`: version 1.2.0.

## v1.1.4 (2026-12-20)

Layout, packaging and documentation only. No estimate, result or number changed, and the PDFs were not rebuilt: the Research Brief still cites version 1.1.1 of this repository in its references.

- One folder per module in `src/` and `results/` (`01-estimate`, `02-break-2011`, `03-loss-uncertainty`, `04-figure`, `05-parity`), listed in `config/modules.csv`; inputs moved from `data/inputs/` to `data/raw/`; scripts changed only in the paths they read and write.
- Each module's outputs carry a `manifest.json` written by `src/common/seal.py`; `sh run_all.sh --check` also runs `python3 src/common/seal.py --check`.
- The optional annex xlsx is read from `$FISCAL_DATA_DIR` (default outside the repository) first, and from `data/raw/` if it is not there.
- README sections follow the common order (Main finding, What it does, Reproduce, Data, Repository structure); the one-line note on AI tools is replaced by a closing "Use of AI tools" section.
- `paper/style/` and `slides/style/` updated to style 1.1 with a `VERSION` file; the PDFs were built with the previous style and are unchanged.
- The figure was redrawn by `src/04-figure/figura_remesas.R` in its new folder; it differs from the previous file only by anti-aliasing (2,454 pixels, at most one grey level). The README says to run the code in a UTF-8 locale, since in the C locale R writes the accented letters of the source note as byte codes.
- README: the rebuild check excludes the module manifests, which always record the commit and date of the run, and names `results/<module>/` instead of the old folders.
- README: the `commit` field of the manifests names a development commit that is not in the public history; the package is identified by its hashes.
- `run_all.sh`: when the parity table is not regenerated, its shipped manifest is kept instead of being sealed again with the current inputs.
- README and `docs/SPEC.md`: the rolling window is of at most 84 months; the first 13 forecasts (2015-01 to 2016-01) use the 71 to 83 months available, as the code always did. The brief and slides, not rebuilt, still say "84-month rolling window". The README says that the tolerance of the optional xlsx check was set after the first comparison, as `config/parity_tolerances.md` already did.
- README: the requirements say that the brief rebuild, which `run_all.sh` runs when `latexmk` is available, needs matplotlib and LaTeX. `DATA_SOURCES.md` and `docs/SPEC.md`: headers name the version they were updated in, only `data/raw/*.xlsx` is described as gitignored, and `$FISCAL_DATA_DIR` is named as the preferred place for the xlsx.
- README and `run_all.sh` header: with `--check`, a FRED copy that is present but differs from the recorded one ends with exit status 1, not 2, because `seal.py --check` reports the modules that read it as superseded. Behaviour unchanged.
- README and `docs/SPEC.md`: only Spanish unemployment is described as seasonally adjusted; README: only the manifests of modules sealed again change after a rebuild; `DATA_SOURCES.md`: the parity script also takes the reference extract as an argument.
- `CITATION.cff`: version 1.1.4.

## v1.1.3 (2026-12-04)

Wording only: the opening of the summary and of the first slide says more directly what the brief documents. No figures, tables or results change.

## v1.1.2 (2026-12-04)

- Note only: references start on a new page and nothing follows them; no text,
  number, table, figure or claim changed.

## v1.1.1 (2026-12-04)

### Changed
- Presentation only: the abstract of the Research Brief opens with the question and keeps two figures, with the full-sample RMSE comparison still stated in the summary, the forecast section and the conclusion; the Research Brief runs as connected paragraphs, without run-in headings or labelled lists; the slides are lighter (a message title with a figure, a table or up to three short points), keep their caveats in the source line of each slide, end with a closing slide, and move the construction details, the full composition table, the forecast specification, the 2020-2021 rows, the bootstrap interval and the forecast figure to an appendix (A1-A3) reached by buttons, each with a button back; no number, table, figure or claim changed.

## v1.1.0 (2026-12-04)

### Added
- **Preliminary Research Brief** (`paper/note.tex`, `paper/note.pdf`) and **slides** (`slides/slides.tex`, `slides/slides.pdf`): measurement of the monthly remittance series by origin (reconciliation, composition, the 2011 level jump) and the Spain forecast check. No new results: every number is a macro written by `paper/make_numbers.py` from the published CSVs, which stops if a value contradicts a statement of the text; figures by `paper/make_figures.py`; build with `bash paper/build.sh`.
- `src/download_fred.py`: downloads the two FRED series and stores them only if their SHA-256 matches the recorded copies; `--verify` and `--compare`.
- `tests/test_brief_numbers.py` (3 tests: `numbers.tex` regenerated identically, every macro used is defined, the PDFs exist); 15 tests in total after the removal below.

### Changed
- After a third external review: `config/parity_tolerances.md` and this changelog no longer cite results of the removed historical comparison; `run_all.sh` and the README state which outputs a full run can keep as shipped instead of rebuilding (the parity table, regenerated only with `PARITY_REFERENCE` and the FRED copies and kept if that step fails, and the brief PDFs without `latexmk`); `DATA_SOURCES.md` says the same. No number changes.
- The FRED series are no longer redistributed (`data/inputs/FRED_*.csv` gitignored; SHA-256 kept in `config/sources.csv`). Without them, `run_all.sh` and `run_all.sh --check` verify everything else and end with exit status 2 (partial verification); `src/analisis_remesas.R --sin-fred` rebuilds everything except the Spain forecast.
- `run_all.sh` builds the brief when `latexmk` is available.
- `config/sources.csv`: column `parent_sha256` renamed `reference_sha256`; notes rewritten. Wording of `DATA_SOURCES.md`, `docs/SPEC.md`, `config/parity_tolerances.md`, code comments and the README. No data or result changes.
- After an external review: (1) brief, slides, README and `docs/SPEC.md` state that every result by origin refers to the origin as Table 58 records it, whose operational definition was not verified against the BCP methodological note; (2) the forecast conclusion is limited to "in this sample and with these variables, adding them does not lower the aggregate RMSE", the brief and slides show the 84-month rolling window (18.612 vs 18.286) and the 2020-2021 result (27.881 vs 28.092, expanding window), the first training cut (71 months, to 2014-12), the minimum of 60 and the release date (2026-08-13); (3) `data/derived/panel_espana.csv` no longer contains the FRED levels (`u_es`, `eur`): `src/analisis_remesas.R` joins them from the verified copies when it runs and writes only the transformed predictors `du_es` and `g_eur`; `src/download_fred.py --compare` compares through those predictors; (4) the 2011 ratio is described as July-December over July-December within one release, and the README no longer compares the transcribed historical figures with the series (they stay in the repository, marked as not checked and not interpreted); (5) `results/tables/incertidumbre_perdida_espana.csv` drops the column `dm_p_bilateral_normal` (a normal p-value is not valid for nested models) and its label describes the bootstrap as a descriptive sensitivity without re-estimation; test `test_pronostico_sin_fuga` renamed `test_pronostico_orden_por_mes_de_referencia` and extended to check the first training cut and the minimum of 60 months. No number changes: all other files in `data/derived/` and `results/tables/` are identical byte for byte, and the retained columns of `panel_espana.csv` are identical.
- After a further external review: (1) `data/derived/panel_espana.csv` no longer contains the FRED predictors `du_es` and `g_eur` either: `src/analisis_remesas.R` computes them in memory from the verified FRED copies when it runs and writes the panel (remittances from Spain only) also without FRED; `src/download_fred.py --compare` now compares a copy with the recorded one (which it needs) through the predictor built from each; (2) `DATA_SOURCES.md` and the README document the BCP open-data licence of the Table 58 extract, its attribution and a notice that the repository is not an official publication, and state that the FRED series are downloaded when the code runs and not redistributed; the README states what each check establishes (hash validation, rebuild and re-estimation, check of saved outputs) and that exit status 0 of `run_all.sh --check` does not mean that the results were re-estimated; (3) the abstract, summary and conclusion of the brief and the slides state the full-sample RMSE (137 months) under both windows (18.440 vs 18.405 expanding, 18.612 vs 18.286 rolling) instead of an unspecified aggregate error, and the slide describes the bootstrap interval as a descriptive sensitivity whose nominal coverage is not established; (4) the historical official figures transcribed from two earlier documents, which were not checked against the originals, and their comparisons with the series are removed (`data/inputs/cifras_oficiales_historicas.csv`, `data/derived/cifras_oficiales_vs_serie.csv`, `data/derived/crecimiento_publicado_vs_actual.csv`, the corresponding part of `src/salto_2011.py`, test `test_cifras_historicas`, and their rows in `config/sources.csv` and `DATA_SOURCES.md`); no number in the brief, the slides or the README depended on them. No number changes: every remaining file in `data/derived/` and `results/tables/` is identical byte for byte, and the retained columns of `panel_espana.csv` are identical.

## v1.0.0 (2026-12-01)

### Added
- **Table 58 remittances** (`src/analisis_remesas.R`, `src/salto_2011.py`, `data/derived/`, `docs/SPEC.md`): reconciliation of the published total with the 14 origin columns (221 months, maximum residual 3.9e-10 thousand USD), composition by origin, Herfindahl index and fixed weights, the 2011 level jump (ratio 1.85, cause not established) and a comparison with historical official figures transcribed from earlier documents (removed in v1.1.0, see above).
- **Spain retrospective forecast** on the current vintage: AR(1) versus AR(1) with lagged FRED predictors, expanding window, 137 common months (RMSE 18.440 with FRED predictors versus 18.405 for the AR(1); no improvement). Not a real-time exercise.
- **Forecast-loss uncertainty** (`src/incertidumbre_perdida.py`, `results/tables/incertidumbre_perdida_espana.csv`): paired moving-block bootstrap of the squared-loss difference (block 12, 9,999 replications, fixed seed) and a Diebold–Mariano contrast with Newey–West variance (12 lags); parameters fixed before running. The 95 % interval [−6.00, 7.33] contains zero. Additive: no existing output changes.
- Label `rotulo` on `concentracion.csv` and `participaciones_y_crecimientos.csv`: shares and concentration describe the recorded value under the origin grouping of the 2026-08-13 release (possible retrospective regrouping by the publisher; methodological note not reviewed). Numeric columns unchanged.
- Optional cell-by-cell check of the annex xlsx (`src/cuadro58_xlsx.py`), reported as a declared skip when the file is absent.
- **Figure** (`src/figura_remesas.R`, `results/figures/remittances_total_and_origin_shares.png`): monthly total and origin shares; base R, called from `run_all.sh` (not from `--check`). `data/derived/resumen_origenes.csv` gains columns `meses_lider`, `meses_totales` and `participacion_acumulada` (source of "214 of 221 months" and "51.6 %" in the README); existing columns unchanged.
- `run_all.sh` (rebuild and `--check`), 13 tests, `config/sources.csv`, `config/parity_tolerances.md`, `DATA_SOURCES.md` (with FRED attribution; terms of use not verified), `README.md`, `CITATION.cff`, `LICENSE`, `CHANGELOG.md`.

### Changed relative to the source analyses
- Inputs are CSV files with recorded SHA-256 instead of a database; values, labels and dates are copied unchanged (parity: maximum difference 0 on 3,315 Table 58 observations and both FRED series).
- The 2011 level-jump text reports the second-half ratio (1.85) only.
- The parity script no longer has a default path to the reference file; it takes a path argument or `PARITY_REFERENCE`.
- Before release: the README is framed as a measurement and replication brief; the forecast result is stated as a descriptive RMSE ordering that changes with window and episode, and the Diebold–Mariano p-value is no longer cited; the 2011 document comparison is pending verification against the public PDF; `Preliminar` and `EUR` are described as labels from the metadata of the extract. Files renamed to `docs/SPEC.md`, `src/paridad_referencia.py` and `results/tables/paridad_referencia.csv`; no figure changes.

### Not included
- Revisions of budget execution between published releases, and remittances and consumption: described in `README.md`, not reproduced.
- Forecast models for the United States and Argentina, other annex tables, IMF series and any causal design.
- The annex xlsx (`data/raw/`, gitignored) and run logs (`results/logs/`, gitignored).
