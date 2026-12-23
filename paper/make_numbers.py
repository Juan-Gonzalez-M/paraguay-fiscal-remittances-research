#!/usr/bin/env python3
"""Write paper/numbers.tex (LaTeX macros) from the published CSVs of this repository.

Usage: python3 paper/make_numbers.py
Every estimate reported in paper/note.tex and slides/slides.tex is a macro defined here (table bodies included).
Inputs: results/01-estimate/conciliacion_mensual.csv, resumen_origenes.csv, pesos_fijos.csv,
evaluacion_pareada.csv, results/02-break-2011/descripcion_salto_2011.csv and results/03-loss-uncertainty/incertidumbre_perdida_espana.csv.
Nothing is estimated here: the script looks values up, counts rows and rounds. It fails if a looked-up row is
missing or not unique, or if a published value contradicts one of the main statements the brief makes in words.
Standard library only.
"""
import csv
import datetime as dt
from pathlib import Path

here = Path(__file__).resolve().parent
ROOT = here.parent
DER = ROOT / "results" / "01-estimate"
TAB = ROOT / "results" / "03-loss-uncertainty"
out = []


def rows(p):
    with Path(p).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def one(rs, **kw):
    x = [r for r in rs if all(r[k] == v for k, v in kw.items())]
    if len(x) != 1:
        raise SystemExit(f"expected one row for {kw}, got {len(x)}")
    return x[0]


def num(x, d=1):
    v = float(x)
    s = f"{abs(v):,.{d}f}".replace(",", "{,}")
    if v < 0 and float(s.replace("{,}", "")) != 0:
        return "\\ensuremath{-}" + s
    return s


def mac(name, value):
    if not name.isalpha():
        raise SystemExit(f"bad macro name {name}")
    out.append(f"\\newcommand{{\\{name}}}{{{value}}}")


def need(cond, msg):
    if not cond:
        raise SystemExit(f"published value contradicts the text: {msg}")


def month_name(s):
    return dt.date.fromisoformat(s[:10]).strftime("%B %Y")


# ---------------------------------------------------------------- reconciliation (src/01-estimate/analisis_remesas.R, section 1)
rec = rows(DER / "conciliacion_mensual.csv")
need(all(r["unidad"] == "miles_USD" for r in rec), "values are in thousand US dollars")
fechas = sorted(r["fecha"] for r in rec)
mac("NMonths", len(rec))
mac("FirstMonth", month_name(fechas[0]))
mac("LastMonth", month_name(fechas[-1]))
mac("NReconciled", sum(r["estado"] == "conciliado" for r in rec))
need(all(r["estado"] == "conciliado" for r in rec), "the origins add up to the published total in every month")
mres = max(abs(float(r["residual"])) for r in rec)
mant, expo = f"{mres:.1e}".split("e")
mac("MaxResidual", f"\\ensuremath{{{mant}\\times 10^{{{int(expo)}}}}}")
need(mres < 1e-6, "the residual is a floating-point remainder, far below the rounding of the published figures")

# ---------------------------------------------------------------- composition by origin (section 2)
ro = {r["origen"]: r for r in rows(DER / "resumen_origenes.csv")}
mac("NOrigins", len(ro))
TOP = (("Spain", "europa_espana"), ("US", "america_del_norte_ee_uu"), ("Arg", "america_latina_argentina"))
for k, o in TOP:
    r = ro[o]
    need(int(r["meses_totales"]) == len(rec), f"{o} covers every month")
    mac(k + "Mean", num(100 * float(r["participacion_media"])))
    mac(k + "Cum", num(100 * float(r["participacion_acumulada"])))
    mac(k + "Last", num(100 * float(r["participacion_final"])))
    mac(k + "Lead", int(r["meses_lider"]))
rest = [r for o, r in ro.items() if o not in dict((o, k) for k, o in TOP)]
mac("NOtherOrigins", len(rest))
mac("OtherMean", num(100 * sum(float(r["participacion_media"]) for r in rest)))
mac("OtherCum", num(100 * sum(float(r["participacion_acumulada"]) for r in rest)))
mac("OtherLast", num(100 * sum(float(r["participacion_final"]) for r in rest)))
mac("OtherLead", sum(int(r["meses_lider"]) for r in rest))
need(sum(int(r["meses_lider"]) for r in ro.values()) == len(rec), "one leading origin per month")
es = ro["europa_espana"]
need(int(es["meses_lider"]) >= 0.95 * len(rec), "Spain leads in almost every month")
need(0.45 <= float(es["participacion_media"]) <= 0.55 and 0.45 <= float(es["participacion_acumulada"]) <= 0.55,
     "Spain accounts for about half of the recorded total")
need(max(ro, key=lambda o: float(ro[o]["participacion_media"])) == "europa_espana", "Spain has the largest mean share")
need(sorted(ro, key=lambda o: -float(ro[o]["participacion_media"]))[:3] == [o for _, o in TOP],
     "Spain, the United States and Argentina are the three largest origins by mean share")
pf = [r for r in rows(DER / "pesos_fijos.csv") if r["base"] == "2008" and r["origen"] in dict((o, 1) for _, o in TOP)]
need(len(pf) == 3, "2008 weights of the three main origins")
mac("TopThreeShareFirstYear", num(100 * sum(float(r["peso"]) for r in pf), 2))
need(sum(float(r["peso"]) for r in pf) > 0.85, "the three main origins account for most of the 2008 total")
us, ar = ro["america_del_norte_ee_uu"], ro["america_latina_argentina"]
need(int(es["meses_lider"]) + int(ar["meses_lider"]) == len(rec), "Argentina leads in the months Spain does not")
us08 = float(one(pf, origen="america_del_norte_ee_uu")["peso"])
need(float(us["participacion_final"]) < float(us["participacion_media"]) < us08,
     "the weight of the United States has fallen over the period (2008 weight > mean share > last share)")
need(all(float(r["participacion_final"]) > float(r["participacion_media"]) for r in (es, ar)),
     "Spain and Argentina ended the period above their mean shares")

# ---------------------------------------------------------------- 2011 level jump (src/02-break-2011/salto_2011.py)
sj = rows(ROOT / "results" / "02-break-2011" / "descripcion_salto_2011.csv")
for k, s in (("Total", "total"), ("Spain", "espana"), ("US", "ee_uu"), ("Arg", "argentina")):
    r = one(sj, serie=s)
    mac("Jump" + k + "Before", num(r["media_mensual_2010-07_2010-12"]))
    mac("Jump" + k + "After", num(r["media_mensual_2011-07_2011-12"]))
    mac("Jump" + k + "Ratio", num(r["razon_2011H2_2010H2"], 2))
rt = float(one(sj, serie="total")["razon_2011H2_2010H2"])
need(1.75 <= rt < 2.0, "the total nearly doubles between the second halves of 2010 and 2011")
need(float(one(sj, serie="argentina")["razon_2011H2_2010H2"]) < 1.2 < float(one(sj, serie="espana")["razon_2011H2_2010H2"]),
     "the jump is concentrated in Spain and the United States, not Argentina")
need(float(one(sj, serie="ee_uu")["razon_2011H2_2010H2"]) > 1.2, "the jump is large for the United States")

# ---------------------------------------------------------------- Spain retrospective forecast (section 3)
ev = rows(DER / "evaluacion_pareada.csv")
MOD = (("Ext", "completo"), ("Ar", "ar"), ("Zero", "sin_crecimiento"), ("Pers", "persistencia"))
WIN = (("Exp", "expansiva"), ("Roll", "movil_84"))
EPI = (("All", "todos"), ("Covid", "2020_2021"))
for wk, w in WIN:
    for ek, e in EPI:
        for mk, m in MOD:
            mac("Rmse" + mk + wk + ek, num(one(ev, modelo="espana", ventana=w, episodio=e, benchmark=m)["RMSE"], 3))
for ek, e in EPI:
    ns = {one(ev, modelo="espana", ventana=w, episodio=e, benchmark=m)["n"] for _, w in WIN for _, m in MOD}
    need(len(ns) == 1, f"common evaluation rows in episode {e}")
    mac("NEval" + ek, ns.pop())
rolling = sorted({r["ventana"] for r in ev} - {"expansiva"})
need(rolling == ["movil_84"], "one rolling window, labelled movil_84")
mac("RollMonths", rolling[0].split("_")[1])
rm = lambda w, e, m: float(one(ev, modelo="espana", ventana=w, episodio=e, benchmark=m)["RMSE"])
need(rm("expansiva", "todos", "completo") > rm("expansiva", "todos", "ar"),
     "adding the external predictors does not lower the RMSE of the AR (expanding window, all months)")
need(rm("movil_84", "todos", "completo") > rm("movil_84", "todos", "ar"), "same with the rolling window")
need((rm("expansiva", "2020_2021", "completo") < rm("expansiva", "2020_2021", "ar"))
     != (rm("movil_84", "2020_2021", "completo") < rm("movil_84", "2020_2021", "ar")),
     "in 2020-2021 the ordering depends on the window")
for _, w in WIN:
    need(max(rm(w, "todos", "completo"), rm(w, "todos", "ar")) < min(rm(w, "todos", "sin_crecimiento"), rm(w, "todos", "persistencia")),
         "both AR models beat zero growth and persistence over all months")
pr = [r for r in rows(DER / "pronosticos.csv") if r["ventana"] == "expansiva" and r["completo"] not in ("", "NA")]
mac("EvalFirst", month_name(min(r["fecha"] for r in pr)))
mac("EvalLast", month_name(max(r["fecha"] for r in pr)))
first = min(pr, key=lambda r: r["fecha"])
mac("EvalTrainFirstN", first["n_train"])
mac("EvalTrainFirstEnd", month_name(first["max_label"]))
need(all(int(r["n_train"]) >= 60 for r in rows(DER / "pronosticos.csv") if r["estado"] == "estimado_retrospectivo"),
     "every forecast is estimated on at least sixty months")
need(rm("expansiva", "2020_2021", "completo") < rm("expansiva", "2020_2021", "ar"),
     "in 2020-2021 the extended model has the lower RMSE with the expanding window")

lu = one(rows(TAB / "incertidumbre_perdida_espana.csv"), modelo="espana", ventana="expansiva")
mac("LossMean", num(lu["media_dif_perdida_cuadratica"], 2))
mac("LossLo", num(lu["ic95_inferior"], 2))
mac("LossHi", num(lu["ic95_superior"], 2))
mac("LossN", lu["n"])
mac("BootBlock", lu["bootstrap_bloque"])
mac("BootReps", num(lu["bootstrap_replicas"], 0))
need(lu["n"] == one(ev, modelo="espana", ventana="expansiva", episodio="todos", benchmark="ar")["n"],
     "the loss difference uses the same months as the RMSE table")
need(float(lu["ic95_inferior"]) < 0 < float(lu["ic95_superior"]) and lu["ic_contiene_cero"] == "True",
     "the 95% interval of the loss difference includes zero")
need(float(lu["media_dif_perdida_cuadratica"]) > 0, "the mean loss difference is positive (the extended model loses slightly more)")

(here / "numbers.tex").write_text("% Generated by paper/make_numbers.py from the CSVs of this repository. Do not edit.\n"
                                  + "\n".join(out) + "\n", encoding="utf-8")
print(f"paper/numbers.tex: {len(out)} macros")
