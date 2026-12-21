# Table 58 (BCP Anexo Estadistico) remittances: reconciliation, composition by origin, Spain retrospective forecast.
# Ported from the author's earlier analysis of the same table. Reads only CSV in data/raw/ (identified by SHA-256 in config/sources.csv); no DuckDB.
# Usage (from repo root): Rscript src/01-estimate/analisis_remesas.R [--sin-fred]
source('src/01-estimate/modelos.R')
inp <- 'data/raw'; out <- 'results/01-estimate'
dir.create(out, recursive = TRUE, showWarnings = FALSE)
save_csv <- function(d, name) write.csv(d, file.path(out, paste0(name, '.csv')), row.names = FALSE, na = '')
raw <- read.csv(file.path(inp, 'series_mensual_cuadro58.csv'), stringsAsFactors = FALSE)
stopifnot(nrow(raw) == 3315L, !anyDuplicated(paste(raw$serie, raw$fecha)), all(is.finite(raw$valor)), all(raw$frecuencia == 'mensual'),
          all(substr(raw$fecha, 9, 10) == '01'), all(raw$escala == 'thousands'))
prefix <- 'remesas_cuadro_58_'
remnames <- sort(unique(raw$serie)); stopifnot(length(remnames) == 15L, all(startsWith(remnames, prefix)))
# Published metadata labels Europe rows 'EUR'; the sheet header (CUADRO 58 A10) says thousands of US dollars. The analysis follows the header
# (no conversion is made). The override is recorded, not applied silently.
unit_tab <- aggregate(valor ~ serie + unidad, raw, length); names(unit_tab)[3] <- 'filas'
unit_tab$unidad_analitica <- 'USD'; unit_tab$evidencia <- 'CUADRO 58 A10: En miles de dolares'
save_csv(unit_tab, 'unidades_publicadas_vs_analiticas')
dates <- sort(unique(raw$fecha)); stopifnot(length(dates) == 221L, dates[1] == '2008-01-01', dates[221] == '2026-05-01',
          all(as_month(seq(month_index(dates[1]), month_index(dates[221]))) == dates))
d <- data.frame(fecha = dates); d$indice <- seq_len(nrow(d))
short <- sub(prefix, '', remnames, fixed = TRUE); short[short == 'total_otros'] <- 'total'
for (i in seq_along(remnames)) { z <- raw[raw$serie == remnames[i], ]; d[[short[i]]] <- z$valor[match(d$fecha, z$fecha)] }
components <- setdiff(short, 'total'); stopifnot(length(components) == 14L, all(is.finite(as.matrix(d[, c(components, 'total')]))), all(d$total > 0))

# 1. Reconciliation: 14 components = published total
rec <- data.frame(fecha = d$fecha, total = d$total, suma_componentes = rowSums(d[, components]), unidad = 'miles_USD')
rec$residual <- rec$total - rec$suma_componentes
rec$estado <- ifelse(abs(rec$residual) <= pmax(1e-8, abs(d$total) * 1e-12), 'conciliado', 'residual_publicado')
save_csv(rec, 'conciliacion_mensual')
cat(sprintf('conciliacion: meses=%d max|residuo|=%.3e no_conciliados=%d\n', nrow(rec), max(abs(rec$residual)), sum(rec$estado != 'conciliado')))

# 2. Composition by origin
shares <- as.matrix(d[, components]) / d$total
sharelong <- do.call(rbind, lapply(components, function(a) data.frame(fecha = d$fecha, origen = a, remesas_miles_usd = d[[a]],
  participacion = shares[, a], crecimiento_log_interanual_pp = growth_log(d[[a]]))))
# Shares and HHI depend on how the publisher groups origins in this release; a BCP methodological note reportedly documents retrospective
# reclassification between residual categories (note not reviewed in this repo). The label travels with the output; values are unchanged.
grouping_label <- 'describes recorded value under the origin grouping of the 2026-08-13 release; BCP reportedly reclassifies countries retrospectively (note not reviewed)'
sharelong$rotulo <- grouping_label
save_csv(sharelong, 'participaciones_y_crecimientos')
save_csv(data.frame(fecha = d$fecha, hhi = rowSums(shares^2), mayor_participacion = apply(shares, 1, max), rotulo = grouping_label), 'concentracion')
weights <- rbind(data.frame(base = '2008', origen = components, peso = fixed_weights(d, components)),
                 data.frame(base = '2008_2009', origen = components, peso = fixed_weights(d, components, '2009-12-01')))
save_csv(weights, 'pesos_fijos')
top3 <- c('europa_espana', 'america_del_norte_ee_uu', 'america_latina_argentina')
cat(sprintf('participacion Espana+EE.UU.+Argentina 2008: %.4f%%\n', 100 * sum(weights$peso[weights$base == '2008' & weights$origen %in% top3])))
save_csv(do.call(rbind, lapply(split(sharelong, sharelong$origen), function(z) data.frame(origen = z$origen[1], desde = min(z$fecha), hasta = max(z$fecha),
  participacion_media = mean(z$participacion), participacion_final = tail(z$participacion, 1), sd_crecimiento = sd(z$crecimiento_log_interanual_pp, na.rm = TRUE),
  no_positivos = sum(z$remesas_miles_usd <= 0),
  meses_lider = sum(shares[, z$origen[1]] >= apply(shares, 1, max)), meses_totales = nrow(z),
  participacion_acumulada = sum(z$remesas_miles_usd) / sum(d$total)))), 'resumen_origenes')

# Remittances from Spain (Table 58 only). No FRED data are written to results/01-estimate/: the FRED levels and the predictors built from
# them (du_es, g_eur) are computed below from the verified copies in data/raw/ when this script runs, and are not redistributed.
save_csv(d[, c('fecha', 'indice', 'europa_espana')], 'panel_espana')

# Without the FRED series (not redistributed; src/common/download_fred.py), stop here: sections 1-2 are rebuilt, the forecast outputs are kept.
if ('--sin-fred' %in% commandArgs(trailingOnly = TRUE)) {
  cat('--sin-fred: FRED series not available; Spain forecast outputs (coeficientes_HAC, diagnosticos_modelos, muestras_modelos, pronosticos, evaluacion_pareada) not rebuilt\n')
  quit(save = 'no', status = 0)
}

# 3. Spain retrospective forecast: AR(1) vs AR + external (FRED: Spanish unemployment change, USD/EUR growth)
fred <- function(f) { z <- read.csv(file.path(inp, f), stringsAsFactors = FALSE); setNames(as.numeric(z[[2]]), z[[1]]) }
ues <- fred('FRED_LRHUTTTTESM156S.csv'); eur <- fred('FRED_DEXUSEU_M_avg.csv')
d$u_es <- unname(ues[d$fecha]); d$eur <- unname(eur[d$fecha])
d$du_es <- d$u_es - lag_k(d$u_es, 12); d$g_eur <- growth_log(d$eur)
# The FRED levels (u_es, eur) and the predictors (12-month change, year-on-year log growth) exist only in memory during this run.
z <- d[, c('fecha', 'indice')]; z$y <- growth_log(d$europa_espana); z$ar <- lag_k(z$y); z$du_es <- lag_k(d$du_es); z$g_eur <- lag_k(d$g_eur)
external <- c('du_es', 'g_eur'); coefficients <- list(); diagnostics <- list(); samples <- list(); predictions <- list()
for (variant in c('base', 'HAC_amplio', 'sin_2020_2021', 'rezago_2')) {
  zz <- z; if (variant == 'rezago_2') for (a in external) zz[[a]] <- lag_k(zz[[a]])
  x <- cbind(intercepto = 1, ar = zz$ar, as.matrix(zz[, external, drop = FALSE]))
  keep <- is.finite(zz$y) & apply(x, 1, function(v) all(is.finite(v)))
  excluded <- ifelse(!keep, 'faltante_por_rezago_o_fuente', 'incluida')
  if (variant == 'sin_2020_2021') { covid <- substr(zz$fecha, 1, 4) %in% c('2020', '2021'); excluded[covid] <- 'sensibilidad_excluye_2020_2021'; keep <- keep & !covid }
  samples[[length(samples) + 1L]] <- data.frame(modelo = 'espana', variante = variant, fecha = zz$fecha, estado = excluded)
  bw <- if (variant == 'HAC_amplio') 24L else 12L
  fit <- ols_hac(zz$y[keep], x[keep, , drop = FALSE], zz$indice[keep], bw)
  diagnostics[[length(diagnostics) + 1L]] <- data.frame(modelo = 'espana', variante = variant, estado = fit$status, n = fit$n, bandwidth = bw,
    desde = if (any(keep)) min(zz$fecha[keep]) else NA_character_, hasta = if (any(keep)) max(zz$fecha[keep]) else NA_character_,
    rmse = if (fit$status == 'estimado') fit$rmse else NA_real_)
  if (fit$status == 'estimado') coefficients[[length(coefficients) + 1L]] <- data.frame(modelo = 'espana', variante = variant, termino = colnames(x),
    coeficiente = fit$coef, se_HAC = fit$se, limite_inferior = fit$lower, limite_superior = fit$upper, n = fit$n)
}
for (w in c(Inf, 84L)) {
  p <- forecast_ar(z, external, 60L, w, '2015-01-01'); p$modelo <- 'espana'; p$ventana <- if (is.infinite(w)) 'expansiva' else paste0('movil_', w)
  predictions[[length(predictions) + 1L]] <- p
}
save_csv(do.call(rbind, coefficients), 'coeficientes_HAC'); save_csv(do.call(rbind, diagnostics), 'diagnosticos_modelos'); save_csv(do.call(rbind, samples), 'muestras_modelos')
pred <- do.call(rbind, predictions); save_csv(pred, 'pronosticos')
metrics <- list()
for (w in unique(pred$ventana)) for (episode in c('todos', '2015_2019', '2020_2021', '2022_2026')) {
  p <- pred[pred$ventana == w, ]; keep <- apply(p[, c('observado', 'completo', 'ar', 'sin_crecimiento', 'persistencia')], 1, function(x) all(is.finite(x)))
  if (episode != 'todos') { b <- as.integer(strsplit(episode, '_')[[1]]); yy <- as.integer(substr(p$fecha, 1, 4)); keep <- keep & yy >= b[1] & yy <= b[2] }
  p <- p[keep, ]; if (!nrow(p)) next
  for (m in c('completo', 'ar', 'sin_crecimiento', 'persistencia')) metrics[[length(metrics) + 1L]] <- data.frame(modelo = 'espana', ventana = w, episodio = episode,
    benchmark = m, n = nrow(p), RMSE = sqrt(mean((p$observado - p[[m]])^2)), MAE = mean(abs(p$observado - p[[m]])), sesgo = mean(p[[m]] - p$observado))
}
metrics <- do.call(rbind, metrics); save_csv(metrics, 'evaluacion_pareada')
mm <- metrics[metrics$ventana == 'expansiva' & metrics$episodio == 'todos', ]
cat(sprintf('Espana expansiva n=%d RMSE completo=%.3f ar=%.3f persistencia=%.3f cero=%.3f\n', mm$n[1], mm$RMSE[mm$benchmark == 'completo'], mm$RMSE[mm$benchmark == 'ar'],
  mm$RMSE[mm$benchmark == 'persistencia'], mm$RMSE[mm$benchmark == 'sin_crecimiento']))
cat('Retrospective exercise on current-vintage data; not real-time, not causal. The RMSE difference is descriptive: no inference of superiority or equivalence (see results/03-loss-uncertainty/incertidumbre_perdida_espana.csv).\n')
