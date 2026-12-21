#!/usr/bin/env python3
"""2011 level jump of Table 58 remittances (descriptive; cause not established).
Ported from the author's earlier analysis (2011 break, section 1). Stdlib only; reads data/raw/series_mensual_cuadro58.csv.
Writes results/02-break-2011/descripcion_salto_2011.csv. Usage: python3 src/02-break-2011/salto_2011.py"""
import csv, math, statistics
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
P = "remesas_cuadro_58_"
ORIG = {"total": P + "total_otros", "espana": P + "europa_espana", "ee_uu": P + "america_del_norte_ee_uu", "argentina": P + "america_latina_argentina"}

def load():
    s = {}
    for r in csv.DictReader(open(ROOT / "data/raw/series_mensual_cuadro58.csv", newline="", encoding="utf-8")):
        s.setdefault(r["serie"], {})[r["fecha"][:7]] = float(r["valor"])
    return s

def mean_window(x, a, b):
    return statistics.fmean(v for k, v in x.items() if a <= k <= b)

def main():
    s = load(); out = ROOT / "results/02-break-2011"; out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, serie in ORIG.items():
        x = {k: v / 1000 for k, v in s[serie].items()}  # millions of USD per month
        a, b, c = mean_window(x, "2010-07", "2010-12"), mean_window(x, "2011-07", "2011-12"), mean_window(x, "2013-01", "2013-12")
        g = {k: 100 * (math.log(v) - math.log(x[f"{int(k[:4]) - 1}{k[4:]}"])) for k, v in x.items() if f"{int(k[:4]) - 1}{k[4:]}" in x}
        g1 = [v for k, v in g.items() if "2011-04" <= k <= "2012-03"]; g2 = [v for k, v in g.items() if "2013-01" <= k <= "2024-12"]
        rows.append({"serie": name, "media_mensual_2010-07_2010-12": a, "media_mensual_2011-07_2011-12": b, "media_mensual_2013-01_2013-12": c,
                     "razon_2011H2_2010H2": b / a, "crec_interanual_medio_2011-04_2012-03": statistics.fmean(g1),
                     "crec_interanual_medio_2013_2024": statistics.fmean(g2), "sd_crec_2013_2024": statistics.stdev(g2)})
    with open(out / "descripcion_salto_2011.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(f"{r['serie']}: razon 2011H2/2010H2 = {r['razon_2011H2_2010H2']:.4f}; media 2010H2 {r['media_mensual_2010-07_2010-12']:.1f} -> 2011H2 {r['media_mensual_2011-07_2011-12']:.1f} (millones USD/mes)")

if __name__ == "__main__":
    main()
