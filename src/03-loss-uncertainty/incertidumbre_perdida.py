#!/usr/bin/env python3
"""Uncertainty of the squared-loss difference between the AR with FRED predictors and the AR (Spain retrospective forecast, expanding window).
Additive robustness: reads results/01-estimate/pronosticos.csv, writes results/03-loss-uncertainty/incertidumbre_perdida_espana.csv; no existing output changes.
Parameters fixed before the first run (config/parity_tolerances.md): paired moving-block bootstrap, block 12, 9,999 replications, seed 20261201;
Diebold-Mariano contrast with Newey-West variance, 12 lags. The models are nested, so DM is not asymptotically normal under the null: its normal
p-value is not valid here and is not written (the statistic is kept as a descriptive contrast only). The bootstrap resamples blocks of losses already
computed, without re-estimating the models, so the interval is a descriptive sensitivity; its nominal coverage with recursively estimated nested
models is not established. Descriptive: no claim of superiority, equivalence or real-time performance. Stdlib only. Usage: python3 src/03-loss-uncertainty/incertidumbre_perdida.py"""
import csv, math, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
BLOCK, REPS, SEED, NW_LAGS = 12, 9999, 20261201, 12
COLS = ("observado", "completo", "ar", "sin_crecimiento", "persistencia")

def loss_differential(path=ROOT / "results/01-estimate/pronosticos.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["ventana"] == "expansiva"]
    keep = [r for r in rows if all(r[c] not in ("", "NA") and math.isfinite(float(r[c])) for c in COLS)]
    keep.sort(key=lambda r: r["fecha"])
    d = [(float(r["observado"]) - float(r["completo"])) ** 2 - (float(r["observado"]) - float(r["ar"])) ** 2 for r in keep]
    return d, keep[0]["fecha"], keep[-1]["fecha"]

def quantile7(x, p):
    s = sorted(x); h = (len(s) - 1) * p; lo = math.floor(h)
    return s[lo] + (h - lo) * (s[min(lo + 1, len(s) - 1)] - s[lo])

def block_bootstrap(d, block=BLOCK, reps=REPS, seed=SEED):
    n = len(d); rng = random.Random(seed); nb = math.ceil(n / block); means = []
    for _ in range(reps):
        x = []
        for _ in range(nb):
            s = int(rng.random() * (n - block + 1)); x.extend(d[s:s + block])
        means.append(sum(x[:n]) / n)
    return means

def diebold_mariano(d, lags=NW_LAGS):
    n = len(d); m = sum(d) / n; e = [v - m for v in d]
    gamma = [sum(e[t] * e[t - k] for t in range(k, n)) / n for k in range(lags + 1)]
    lrv = gamma[0] + 2 * sum((1 - k / (lags + 1)) * gamma[k] for k in range(1, lags + 1))
    stat = m / math.sqrt(lrv / n)
    return stat, math.erfc(abs(stat) / math.sqrt(2)), lrv

def main():
    d, desde, hasta = loss_differential(); n = len(d); m = sum(d) / n
    means = block_bootstrap(d); lo, hi = quantile7(means, 0.025), quantile7(means, 0.975)
    stat, p, lrv = diebold_mariano(d)
    row = {"modelo": "espana", "ventana": "expansiva", "desde": desde, "hasta": hasta, "n": n,
           "media_dif_perdida_cuadratica": m, "bootstrap_bloque": BLOCK, "bootstrap_replicas": REPS, "semilla": SEED,
           "ic95_inferior": lo, "ic95_superior": hi, "ic_contiene_cero": lo <= 0 <= hi,
           "dm_rezagos_newey_west": NW_LAGS, "dm_varianza_largo_plazo": lrv, "dm_estadistico": stat,
           "rotulo": "descriptive sensitivity (losses resampled, models not re-estimated; coverage not established); nested models: DM statistic as contrast only, no p-value; current vintage, not real time; d>0 means AR with FRED loses more"}
    out = ROOT / "results/03-loss-uncertainty"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "incertidumbre_perdida_espana.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerow(row)
    print(f"n={n} mean d={m:.4f} block-bootstrap 95% [{lo:.4f}, {hi:.4f}] contains 0: {lo <= 0 <= hi}; DM(NW {NW_LAGS})={stat:.3f} (contrast only)")
    return row

if __name__ == "__main__":
    main()
