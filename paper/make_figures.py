#!/usr/bin/env python3
"""Draw paper/figures/*.pdf from the published CSVs of this repository.

Usage: python3 paper/make_figures.py
Inputs: results/01-estimate/conciliacion_mensual.csv, results/01-estimate/participaciones_y_crecimientos.csv and
results/01-estimate/pronosticos.csv. Nothing is estimated here: the figures plot published rows (the cumulative loss
difference is a running sum of published forecast errors). Needs matplotlib; standard library otherwise.
"""
import csv
import datetime as dt
import shutil
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("pdf")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import dates as mdates, font_manager, ticker  # noqa: E402

here = Path(__file__).resolve().parent
ROOT = here.parent
DER = ROOT / "results" / "01-estimate"
F = here / "figures"
F.mkdir(exist_ok=True)

plt.style.use(here / "style" / "pub.mplstyle")
BLUE, ORANGE, AQUA, GREY = "#0072B2", "#D55E00", "#009E73", "#BBBBBB"
INK, MUTED = "#1A1A1A", "#666666"
FULL = 6.5
META = {"CreationDate": None, "Creator": None, "Producer": None}


def rows(p):
    with Path(p).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


class TypoMinusFormatter(ticker.ScalarFormatter):
    def __call__(self, x, pos=None):
        s = super().__call__(x, pos)
        return "$-$" + s[1:] if s.startswith("-") else s


def save(fig, name):
    fig.savefig(F / name, metadata=META)
    plt.close(fig)


def month(s):
    return dt.date.fromisoformat(s[:10]) + dt.timedelta(days=14)


REC = sorted(rows(DER / "conciliacion_mensual.csv"), key=lambda r: r["fecha"])
assert all(r["unidad"] == "miles_USD" for r in REC)
SH = rows(DER / "participaciones_y_crecimientos.csv")
TOP = (("europa_espana", "Spain", BLUE), ("america_del_norte_ee_uu", "United States", ORANGE),
       ("america_latina_argentina", "Argentina", AQUA))


def share(origen):
    z = {r["fecha"]: 100 * float(r["participacion"]) for r in SH if r["origen"] == origen}
    return [z[r["fecha"]] for r in REC]


def fig_remittances(size, name, compact=False):
    """Top: monthly total (million USD), with the two half-years of the 2011 comparison. Bottom: origin shares."""
    x = [month(r["fecha"]) for r in REC]
    fig, (a, b) = plt.subplots(2, 1, figsize=size, sharex=True, height_ratios=[1.2, 1])
    for y0 in (2010, 2011):
        a.axvspan(dt.date(y0, 7, 1), dt.date(y0, 12, 31), color=GREY, alpha=0.35, lw=0)
    a.plot(x, [float(r["total"]) / 1000 for r in REC], color=INK, lw=1.0)
    a.set_ylabel("Million USD")
    a.set_ylim(bottom=0)
    a.text(dt.date(2011, 10, 1), a.get_ylim()[1] * 0.97, "2nd half of 2010 and of 2011", ha="left", va="top",
           color=MUTED, fontsize=7 if compact else 8)
    shares = [share(o) for o, _, _ in TOP]
    other = [100 - sum(v) for v in zip(*shares)]
    b.stackplot(x, *shares, other, colors=[c for _, _, c in TOP] + [GREY], lw=0,
                labels=[lab for _, lab, _ in TOP] + ["Other origins"])
    b.set_ylim(0, 100)
    b.set_ylabel("Share (%)")
    b.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0), borderaxespad=0.2,
             **({"fontsize": 7} if compact else {}))
    b.xaxis.set_major_locator(mdates.YearLocator(2))
    b.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    b.set_xlim(dt.date(2007, 12, 1), dt.date(2026, 7, 1))
    b.grid(axis="x", visible=False)
    a.grid(axis="x", visible=False)
    save(fig, name)


PR = sorted([r for r in rows(DER / "pronosticos.csv") if r["ventana"] == "expansiva"
             and all(r[c] not in ("", "NA") for c in ("observado", "completo", "ar"))], key=lambda r: r["fecha"])


def fig_forecast(size, name, compact=False):
    """Top: observed year-on-year growth of remittances from Spain and the two forecasts. Bottom: cumulative
    difference in squared loss (model with external predictors minus AR)."""
    x = [month(r["fecha"]) for r in PR]
    fig, (a, b) = plt.subplots(2, 1, figsize=size, sharex=True, height_ratios=[1.5, 1])
    a.plot(x, [float(r["observado"]) for r in PR], color=INK, lw=1.0, label="Observed")
    a.plot(x, [float(r["ar"]) for r in PR], color=BLUE, lw=0.9, label="AR(1)")
    a.plot(x, [float(r["completo"]) for r in PR], color=ORANGE, lw=0.9, ls="--",
           label="AR(1) with unemployment and USD/EUR")
    a.axhline(0, color=MUTED, lw=0.6)
    a.set_ylabel("Log points")
    a.yaxis.set_major_formatter(TypoMinusFormatter())
    a.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, borderaxespad=0.1, frameon=False,
             **({"fontsize": 7} if compact else {}))
    cum, s = [], 0.0
    for r in PR:
        o = float(r["observado"])
        s += (o - float(r["completo"])) ** 2 - (o - float(r["ar"])) ** 2
        cum.append(s / 1000)
    b.plot(x, cum, color=ORANGE, lw=1.0)
    b.axhline(0, color=MUTED, lw=0.6)
    b.set_ylabel("Cumulative\nloss diff. ($\\times 10^3$)")
    b.yaxis.set_major_formatter(TypoMinusFormatter())
    b.xaxis.set_major_locator(mdates.YearLocator(2))
    b.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    save(fig, name)


fig_remittances((FULL, 4.0), "fig_remittances.pdf")
fig_forecast((FULL, 3.8), "fig_forecast.pdf")
SANS = ["DejaVu Sans"]
kpse = shutil.which("kpsewhich")
if kpse:
    lm = subprocess.run([kpse, "lmsans10-regular.otf"], capture_output=True, text=True).stdout.strip()
    if lm and Path(lm).is_file():
        font_manager.fontManager.addfont(lm)
        SANS = [font_manager.FontProperties(fname=lm).get_name()] + SANS
SLIDE_RC = {"font.family": "sans-serif", "font.sans-serif": SANS, "pdf.fonttype": 3 if len(SANS) > 1 else 42,
            "mathtext.fontset": "stixsans", "axes.unicode_minus": False, "axes.formatter.use_mathtext": False,
            "font.size": 10, "axes.labelsize": 10, "axes.titlesize": 10, "xtick.labelsize": 9,
            "ytick.labelsize": 9, "legend.fontsize": 8}
with plt.rc_context(SLIDE_RC):
    fig_remittances((5.4, 1.85), "slides_remittances.pdf", compact=True)
    fig_forecast((5.4, 2.2), "slides_forecast.pdf", compact=True)
print(f"wrote figures to {F}")
