#!/usr/bin/env python3
"""One-time extraction of the in-scope subset from the reference extract series_mensual.csv of the author's earlier analysis.
Keeps only rows whose `serie` starts with `remesas_cuadro_58_` (3,315 rows). Rows are copied byte-for-byte
(same header, same column order, same order); no value, label, unit or date is modified.
Usage: python3 src/common/extraer_insumos.py <path/to/series_mensual.csv> <dest.csv>"""
import hashlib, sys
src, dest = sys.argv[1], sys.argv[2]
with open(src, newline="", encoding="utf-8") as f:
    lines = [l for l in f.read().split("\n") if l]
out = [lines[0]] + [l for l in lines[1:] if l.split(",")[2].strip('"').startswith("remesas_cuadro_58_")]
with open(dest, "w", newline="", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
print(len(out) - 1, "rows", sha(src), sha(dest))
