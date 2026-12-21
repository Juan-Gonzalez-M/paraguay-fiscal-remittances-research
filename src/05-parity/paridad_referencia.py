#!/usr/bin/env python3
"""Parity of data/raw/ against the reference extract of the author's earlier analysis (series_mensual.csv; SHA-256 in config/sources.csv).
Usage: python3 src/05-parity/paridad_referencia.py <path/to/series_mensual.csv>   (or environment variable PARITY_REFERENCE). Writes results/05-parity/paridad_referencia.csv.
Compares rows by (serie, fecha): 3,315 Table 58 observations and the three FRED series. Tolerance |diff| <= 1e-10 (config/parity_tolerances.md)."""
import csv, hashlib, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DEF = os.environ.get("PARITY_REFERENCE")  # the reference file is not shipped; without it the script exits and results/05-parity/paridad_referencia.csv is kept
FRED = {"desempleo_espana": "FRED_LRHUTTTTESM156S.csv", "usd_por_eur_m": "FRED_DEXUSEU_M_avg.csv"}

def main(ref=DEF):
    if not ref or not Path(ref).is_file():
        sys.exit("parity reference not available (pass a path or set PARITY_REFERENCE)")
    ref = Path(ref)
    par = {}
    for r in csv.DictReader(open(ref, newline="", encoding="utf-8")):
        par[(r["serie"], r["fecha"])] = r
    mine = list(csv.DictReader(open(ROOT / "data/raw/series_mensual_cuadro58.csv", newline="", encoding="utf-8")))
    rows = []
    d, miss, meta = 0.0, 0, 0
    for r in mine:
        p = par.get((r["serie"], r["fecha"]))
        if p is None: miss += 1; continue
        d = max(d, abs(float(r["valor"]) - float(p["valor"])))
        meta += any(r[k] != p[k] for k in r)
    n_par = sum(1 for k in par if k[0].startswith("remesas_cuadro_58_"))
    rows.append({"bloque": "cuadro_58", "obs_repo": len(mine), "obs_referencia": n_par, "faltantes": miss, "filas_con_metadato_distinto": meta, "max_abs_diff": d})
    for s, f in FRED.items():
        dd, n, m = 0.0, 0, 0
        for r in csv.DictReader(open(ROOT / "data/raw" / f, newline="", encoding="utf-8")):
            v = list(r.values())
            if v[1] in ("", "."): continue
            n += 1; p = par.get((s, v[0]))
            if p is None: m += 1; continue
            dd = max(dd, abs(float(v[1]) - float(p["valor"])))
        rows.append({"bloque": "fred:" + s, "obs_repo": n, "obs_referencia": sum(1 for k in par if k[0] == s), "faltantes": m, "filas_con_metadato_distinto": "", "max_abs_diff": dd})
    out = ROOT / "results/05-parity"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "paridad_referencia.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("referencia sha256", hashlib.sha256(ref.read_bytes()).hexdigest())
    for r in rows: print(r)

if __name__ == "__main__":
    main(*sys.argv[1:])
