# Figure: monthly family remittances (Table 58 total) and origin shares. Base R only (png device).
# Reads results/01-estimate/conciliacion_mensual.csv and results/01-estimate/participaciones_y_crecimientos.csv; writes results/04-figure/remittances_total_and_origin_shares.png.
# Usage (from repo root): Rscript src/04-figure/figura_remesas.R
out <- 'results/04-figure'; dir.create(out, recursive = TRUE, showWarnings = FALSE)
rec <- read.csv('results/01-estimate/conciliacion_mensual.csv', stringsAsFactors = FALSE)
sh <- read.csv('results/01-estimate/participaciones_y_crecimientos.csv', stringsAsFactors = FALSE)
stopifnot(all(rec$unidad == 'miles_USD'), nrow(rec) == 221L)
x <- as.Date(rec$fecha)
get <- function(o) { z <- sh[sh$origen == o, ]; stopifnot(identical(z$fecha, rec$fecha)); 100 * z$participacion }
es <- get('europa_espana'); us <- get('america_del_norte_ee_uu'); ar <- get('america_latina_argentina')
oth <- 100 - es - us - ar; stopifnot(all(oth > -1e-9))
cols <- c(Spain = '#0072B2', 'United States' = '#D55E00', Argentina = '#009E73', 'All other origins' = '#BBBBBB')
png(file.path(out, 'remittances_total_and_origin_shares.png'), width = 1600, height = 1100, res = 200)
layout(matrix(1:2, ncol = 1), heights = c(0.56, 0.44))
xl <- range(x) + c(-45, 45)
yrs <- seq(as.Date('2008-01-01'), as.Date('2026-01-01'), by = '2 years')
# Panel A
par(mar = c(0.6, 6.4, 4.4, 1), cex = 0.62, las = 1, mgp = c(4.6, 0.7, 0))
plot(x, rec$total, type = 'n', xaxt = 'n', yaxt = 'n', xlab = '', ylab = 'Thousand current US dollars', xaxs = 'i', xlim = xl, ylim = c(0, max(rec$total) * 1.12))
usr <- par('usr')
for (s in list(c('2010-07-01', '2010-12-01'), c('2011-07-01', '2011-12-01'))) rect(as.Date(s[1]), usr[3], as.Date(s[2]), usr[4], col = '#E6E6E6', border = NA)
abline(h = pretty(c(0, max(rec$total))), col = '#EEEEEE'); lines(x, rec$total, col = '#222222', lwd = 1.2)
axis(2, at = pretty(c(0, max(rec$total))), labels = format(pretty(c(0, max(rec$total))), big.mark = ',', scientific = FALSE, trim = TRUE))
axis(1, at = yrs, labels = FALSE); box()
text(as.Date('2012-04-01'), usr[4] * 0.97, adj = c(0, 1), cex = 0.95,
     labels = '2011 level jump (ratio 1.85, H2 2011 / H2 2010):\ncause not established')
mtext('Family remittances recorded by the BCP, 2008-01 to 2026-05', side = 3, line = 2.2, adj = 0, font = 2, cex = 1.15)
mtext('A. Monthly total', side = 3, line = 0.1, adj = 0, cex = 0.95)
# Panel B
par(mar = c(6.4, 6.4, 3.4, 1), cex = 0.62)
plot(x, rep(NA, length(x)), xaxt = 'n', xlab = '', ylab = 'Share of recorded total (%)', xaxs = 'i', xlim = xl, ylim = c(0, 100), yaxs = 'i')
lay <- cbind(es, us, ar, oth); cum <- t(apply(lay, 1, cumsum)); lo <- cbind(0, cum[, 1:3])
for (j in 1:4) polygon(c(x, rev(x)), c(cum[, j], rev(lo[, j])), col = cols[j], border = NA)
axis(1, at = yrs, labels = format(yrs, '%Y')); box()
par(xpd = NA)
legend(par('usr')[2] - 15, 100 + diff(par('usr')[3:4]) * 0.025, legend = names(cols), fill = cols, horiz = TRUE, xjust = 1, yjust = 0, bty = 'n', cex = 0.95, border = NA)
par(xpd = FALSE)
mtext('B. Composition by origin', side = 3, line = 1.4, adj = 0, cex = 0.95)
src <- paste('Source: BCP, Anexo Estadístico del Informe Económico, Table 58 (release 2026-08-13); foreign-currency inflows, thousand current USD, not deflated.',
             'Figures from 2012 on marked preliminary by the publisher. Origin grouping as in the 2026-08-13 release (possible retrospective regrouping). Shaded: 2010 H2 and 2011 H2.')
mtext(paste(strwrap(src, 145), collapse = '\n'), side = 1, line = 4.2, adj = 0, cex = 0.58, col = '#444444')
invisible(dev.off())
cat('figure written:', file.path(out, 'remittances_total_and_origin_shares.png'), '\n')
