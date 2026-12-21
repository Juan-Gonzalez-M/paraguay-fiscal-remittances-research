# Parity tolerances (fixed before running, 2026-12-01)

Reference: the reference extract `series_mensual.csv` of the author's earlier analysis (not shipped; SHA-256 in `config/sources.csv`) and the results reported in that analysis.

- Table 58: |diff| <= 1e-10 for the 3,315 observations versus the tracked `series_mensual.csv` (rows `remesas_cuadro_58_*`); 221 months.
- Reconciliation (14 components = total): residual <= 1e-9 thousand USD.
- Optional sheet-level check (xlsx in `data/raw/`, gitignored), sheet CUADRO 58 versus the extract: |diff| <= 1e-9. This tolerance was set after the first comparison (observed maximum 4.8e-10, floating-point representation of the spreadsheet values), not before.
- 2011 level jump: ratio = 1.85 (2 decimals).
- Spain + United States + Argentina share of 2008 value: 90.96 % (2 decimals).
- Spain retrospective forecast, year-on-year growth, expanding window, common rows: RMSE full model 18.440 vs AR 18.405 (3 decimals).
- Historical official figures: removed in v1.1.0 (a transcription not checked against the original documents); no result depends on them and no comparison with them is reported.

Nothing is adjusted to make a comparison pass; a difference is investigated and reported.

## Forecast-loss uncertainty (robustness; parameters fixed before the first run, 2026-12-01)

Additive: no existing figure changes. Output `results/03-loss-uncertainty/incertidumbre_perdida_espana.csv`, script `src/03-loss-uncertainty/incertidumbre_perdida.py`.

- Loss differential: d_t = e_full,t^2 - e_AR,t^2 on the 137 common rows of the expanding-window Spain forecast (`results/01-estimate/pronosticos.csv`); d > 0 means the AR with FRED predictors loses more.
- Paired moving-block bootstrap (non-circular; time indices are resampled, so each month keeps its pair of errors): block length 12 months (year-on-year growth errors overlap 12 months), 9,999 replications, seed 20261201 (Python `random.Random`; block start = floor(U * (n - 12 + 1))), 12 blocks truncated to 137 observations. 95 % percentile interval of the mean of d (linear interpolation between order statistics).
- Diebold-Mariano contrast: Newey-West (Bartlett) long-run variance with 12 lags, autocovariances divided by n, statistic mean(d) / sqrt(LRV / n), two-sided normal p-value. The models are nested, so the DM statistic is not asymptotically normal under the null; it is reported only as a contrast.
  *Note added 2026-12-04 (v1.1.0, after an external review; parameters unchanged):* the normal p-value is not valid for nested models and is no longer written to the output; the statistic is kept as a contrast. The bootstrap resamples blocks of losses already computed without re-estimating the models, so its interval is read as a descriptive sensitivity whose nominal coverage is not established.
- Reproducibility: re-running with the same seed must give identical values (|diff| <= 1e-12, serialisation).
