# Detailed results

Moved from the README in December 2026, text unchanged. Paths are given from the root of the repository.

## Remittances (reproducible)

**Data.** Table 58 (*Remesas familiares*) of the BCP *Anexo Estadístico del Informe Económico*, release dated 2026-08-13: 15 series (14 origins plus the published total), monthly, 2008-01 to 2026-05 (221 months, 3,315 observations), in **thousand current US dollars** (sheet header, cell A10). The sheet describes the table as foreign-currency inflows (*ingreso de divisas*, cell A9). The labels `Preliminar` (all 3,315 rows) and `EUR` (the 1,105 rows of European origins) come from the metadata of the extract and are kept unchanged; the sheet supports USD (A10) and marks figures as preliminary only from the 2012 block (A65 "2012 1/", note A257). No deflation and no currency conversion are applied. Specification: [`docs/SPEC.md`](../docs/SPEC.md).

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

## Research agenda (described, not reproduced in v1)
- **Revisions of budget execution between published releases.** Question: how much the reported execution of the General Budget of the Nation (Presupuesto General de la Nación) changes between successive releases published by the Ministry of Economy and Finance (MEF). Planned data: public MEF execution releases at successive cut-off dates. Not in v1 because the aggregated input built from those releases is not available in this version.
- **Remittances and consumption**, using other tables of the BCP statistical annex.

No code, inputs or outputs of these pieces are included, and no figures from them are reported.
