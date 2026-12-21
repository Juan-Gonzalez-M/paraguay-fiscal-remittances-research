#!/usr/bin/env python3
"""Fetch or verify the two FRED series used by the Spain retrospective forecast (not redistributed).

  LRHUTTTTESM156S  Harmonised unemployment rate, Spain, monthly (OECD via FRED)  -> data/raw/FRED_LRHUTTTTESM156S.csv
  DEXUSEU          US dollars per euro, monthly average of the daily series     -> data/raw/FRED_DEXUSEU_M_avg.csv

Both files are gitignored and must match the SHA-256 recorded in config/sources.csv (the copies used for the
published results). A copy you already have is accepted if it has the same SHA-256: place it at that path and run
with --verify. FRED revises series and appends observations in place, so a later download normally has a different
SHA-256: the script then says so and stores nothing (it never substitutes a different vintage). The values used
are not redistributed, so a new download can be compared with them only by someone who has the recorded copy
(--compare).

  python3 src/common/download_fred.py --verify            only check the files already present (no network access)
  python3 src/common/download_fred.py                     download what is missing or different, then verify
  python3 src/common/download_fred.py --compare SERIES FILE
        compare another copy of SERIES (LRHUTTTTESM156S or DEXUSEU; FRED/ALFRED CSV or FRED API JSON) with the
        recorded copy in data/raw/ (which must be present with the recorded SHA-256), through the predictor the
        forecast uses (du_es, the 12-month change in unemployment, or g_eur, the year-on-year log growth of USD/EUR),
        in the months of the remittance panel where it is defined; tolerance 1e-10; no network access, nothing is
        stored. No file of the repository contains the FRED levels or these predictors.

Without the recorded copies, run_all.sh rebuilds and checks everything except the Spain forecast and ends with a
partial-verification status (exit 2).
"""
import csv
import datetime as dt
import hashlib
import io
import json
import math
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "config" / "sources.csv"
PANEL = ROOT / "results" / "01-estimate" / "panel_espana.csv"
TOL = 1e-10
# series id -> (local file, download URL, predictor built from it by src/01-estimate/analisis_remesas.R)
SERIES = {
    "LRHUTTTTESM156S": ("data/raw/FRED_LRHUTTTTESM156S.csv",
                        "https://fred.stlouisfed.org/graph/fredgraph.csv?id=LRHUTTTTESM156S", "du_es"),
    "DEXUSEU": ("data/raw/FRED_DEXUSEU_M_avg.csv",
                "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXUSEU&fq=Monthly&fam=avg", "g_eur"),
}

WITHOUT_FRED = """\
What depends on FRED: the two series enter only the Spain retrospective forecast (lagged 12-month change in
Spanish unemployment and lagged growth of USD/EUR, computed in memory when src/01-estimate/analisis_remesas.R runs; neither the
FRED levels nor these predictors are shipped). They determine results/01-estimate/coeficientes_HAC.csv,
diagnosticos_modelos.csv, muestras_modelos.csv, pronosticos.csv and evaluacion_pareada.csv;
results/03-loss-uncertainty/incertidumbre_perdida_espana.csv is computed from pronosticos.csv.
Nothing else reads FRED: the reconciliation, the composition by origin, the 2011 level jump and the figure
come only from the BCP extract. Without the recorded copies, run_all.sh rebuilds and
checks everything else, keeps the shipped forecast outputs and ends with a partial-verification status."""

ALFRED = """A dated vintage can be taken from ALFRED (archival FRED). The retrieval date of the recorded copies was not
recorded; the monthly USD/EUR file ends with an empty 2026-09 row, which suggests a download in September 2026
(not verified). With the recorded copy in data/raw/, `python3 src/common/download_fred.py --compare SERIES FILE` tells
whether a candidate copy gives the same predictors; the rebuild itself still requires the recorded copies (same
SHA-256)."""


def sha(b):
    return hashlib.sha256(b).hexdigest()


def expected():
    with SOURCES.open(newline="", encoding="utf-8") as f:
        rows = {r["file_name"]: r["sha256"] for r in csv.DictReader(f)}
    return {s: (rel, url, col, rows[rel]) for s, (rel, url, col) in SERIES.items()}


def leer_serie(body):
    """Values by month from a FRED/ALFRED CSV (date column + one value column) or FRED API JSON."""
    text = body.decode("utf-8-sig")
    if text.lstrip().startswith("{"):
        pares = [(o["date"], o["value"]) for o in json.loads(text)["observations"]]
    else:
        r = csv.reader(io.StringIO(text))
        next(r)
        pares = [(x[0], x[1]) for x in r if len(x) >= 2]
    out = {}
    for d, v in pares:
        try:
            out[dt.date.fromisoformat(d.strip()[:10]).replace(day=1).isoformat()] = float(v)
        except ValueError:
            continue  # "" or "." = missing in FRED files
    return out


def transformar(f, col):
    """The predictor built by src/01-estimate/analisis_remesas.R from the monthly levels: 12-month difference (du_es) or
    100 x 12-month log difference (g_eur)."""
    out = {}
    for m, v in f.items():
        d = dt.date.fromisoformat(m)
        base = f.get(d.replace(year=d.year - 1).isoformat())
        if base is None:
            continue
        if col == "du_es":
            out[m] = v - base
        elif v > 0 and base > 0:
            out[m] = 100 * (math.log(v) - math.log(base))
    return out


def meses_panel():
    """Months of the remittance panel (results/01-estimate/panel_espana.csv), where the predictors enter the forecast."""
    with PANEL.open(newline="", encoding="utf-8") as fh:
        return [r["fecha"] for r in csv.DictReader(fh)]


def comparar(body, serie):
    """(months compared, max |diff|, mismatches) of the predictor built from `body` against the one built from the
    recorded copy in data/raw/ (verified by SHA-256), in the panel months where the recorded predictor is defined."""
    rel, _, col, want = expected()[serie]
    rec = (ROOT / rel).read_bytes()
    if sha(rec) != want:
        raise ValueError("%s does not have the recorded SHA-256" % rel)
    usado, f = transformar(leer_serie(rec), col), transformar(leer_serie(body), col)
    n, dmax, malos = 0, 0.0, []
    for m in meses_panel():
        pub, nuevo = usado.get(m), f.get(m)
        if pub is None:
            continue  # first year of the panel: no 12-month lag inside the sample
        if nuevo is None:
            malos.append((m, pub, nuevo))
            continue
        n += 1
        dmax = max(dmax, abs(nuevo - pub))
        if abs(nuevo - pub) > TOL:
            malos.append((m, pub, nuevo))
    return n, dmax, malos


def informe_comparacion(body, serie, origen):
    n, dmax, malos = comparar(body, serie)
    if malos:
        print("%s: %s differs from the values used in %d month(s) (first: %s); this copy does not reproduce the "
              "forecast inputs." % (origen, serie, len(malos), malos[0]), file=sys.stderr)
        return False
    print("%s: %s equals the values used in all %d months (max |diff| %.1e <= %g)."
          % (origen, serie, n, dmax, TOL), file=sys.stderr)
    return True


def main():
    if sys.argv[1:2] == ["--compare"]:
        if len(sys.argv) != 4 or sys.argv[2] not in SERIES:
            sys.exit("usage: python3 src/common/download_fred.py --compare {%s} FILE" % ",".join(SERIES))
        rel = SERIES[sys.argv[2]][0]
        if not (ROOT / rel).is_file():
            sys.exit("--compare needs the recorded copy %s (SHA-256 in config/sources.csv): the FRED values used are not "
                     "redistributed, so there is nothing else to compare with." % rel)
        try:
            ok = informe_comparacion(Path(sys.argv[3]).read_bytes(), sys.argv[2], sys.argv[3])
        except ValueError as e:
            sys.exit("--compare: %s" % e)
        sys.exit(0 if ok else 1)
    verify_only = "--verify" in sys.argv[1:]
    bad, mismatch = [], False
    for s, (rel, url, _, want) in expected().items():
        path = ROOT / rel
        if path.is_file() and sha(path.read_bytes()) == want:
            print("ok", rel)
            continue
        if verify_only:
            state = "different SHA-256" if path.is_file() else "missing"
            print("FRED series %s: %s (%s); expected SHA-256 %s" % (s, rel, state, want), file=sys.stderr)
            bad.append(rel)
            continue
        req = urllib.request.Request(url, headers={"User-Agent": "research-replication-downloader"})
        try:
            body = urllib.request.urlopen(req, timeout=120).read()
        except OSError as e:
            print("FRED series %s: download failed (%s)" % (s, e), file=sys.stderr)
            bad.append(rel)
            continue
        if sha(body) != want:
            mismatch = True
            print("FRED series %s: the download has SHA-256 %s, not %s (the copy used for the published results). "
                  "FRED revises and extends its series in place. Not stored." % (s, sha(body), want), file=sys.stderr)
            print("Current FRED download: not compared with the values used, which are not redistributed "
                  "(with the recorded copy at hand, use --compare).", file=sys.stderr)
            bad.append(rel)
            continue
        path.write_bytes(body)
        print("ok (downloaded)", rel)
    if bad:
        print("\nMissing or different FRED series: %s." % ", ".join(bad), file=sys.stderr)
        print("Download with `python3 src/common/download_fred.py`, or place a copy with the SHA-256 recorded in "
              "config/sources.csv at that path." if not mismatch else
              "Place a copy of the recorded vintage (same SHA-256, config/sources.csv) at that path.",
              file=sys.stderr)
        if mismatch:
            print(ALFRED, file=sys.stderr)
        print(WITHOUT_FRED, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
