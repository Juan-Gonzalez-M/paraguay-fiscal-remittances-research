#!/bin/sh
# Rebuild the Table 58 / FRED outputs and the Research Brief from data/raw/ and the published CSVs, then run the tests.
# Usage: sh run_all.sh            (fetch the FRED series if missing, rebuild results/01-estimate/ + loss-uncertainty table + figure
#                                  + brief, then tests; needs Rscript and python3; the brief also needs matplotlib and LaTeX)
#        sh run_all.sh --check    (tests only, nothing is re-estimated: validates the SHA-256 of the inputs and checks the shipped
#                                  results/<module>/ and paper/numbers.tex against the values the tests record)
# The two FRED series are not redistributed: src/common/download_fred.py fetches them, or verifies a local copy (same SHA-256).
# Without them, everything that does not depend on FRED is still rebuilt and tested; the Spain forecast outputs are kept
# as shipped and the script ends with exit status 2 (partial verification).
# Optional: if the Anexo xlsx (SHA 25818cb7...) is in $FISCAL_DATA_DIR (default ~/Data/paraguay-fiscal-remittances-research/) or data/raw/,
# tests also compare sheet CUADRO 58 with the extract.
# After a full rebuild with all tests passing, src/common/seal.py writes results/<module>/manifest.json; --check runs
# `seal.py --check` after the tests and fails (exit 1) if a module is superseded, modified or missing.
# Exit status: 1 = failure. 0 without --check = inputs validated (SHA-256), outputs rebuilt and all tests passed (two exceptions, kept
# as shipped and reported: the parity table, regenerated only with PARITY_REFERENCE and the FRED copies, and kept if that
# step fails for any reason; and the brief PDFs without latexmk); 0 with --check =
# inputs validated and the tests passed on the shipped outputs (no rebuild). 2 = as 0, except that the FRED inputs were not
# validated and the Spain forecast was neither rebuilt nor tested against them (FRED missing or different). Exception: with --check,
# a FRED copy present in data/raw/ that differs from the recorded one ends with 1 (seal.py --check reports the modules
# that read it as superseded).
set -eu
cd "$(dirname "$0")"

partial() {
  cat >&2 <<'EOF'

PARTIAL VERIFICATION. The FRED series are missing or differ from the recorded copies (see above), so the Spain
retrospective forecast was not rebuilt and the SHA-256 of the two FRED inputs was not checked (results/01-estimate/:
coeficientes_HAC.csv, diagnosticos_modelos.csv, muestras_modelos.csv, pronosticos.csv, evaluacion_pareada.csv
are the shipped files). Everything else listed above was rebuilt and/or tested and passed.
Exit status 2.
EOF
  exit 2
}

if [ "${1:-}" = "--check" ]; then
  if python3 src/common/download_fred.py --verify; then
    python3 -m unittest discover -s tests -v
    python3 src/common/seal.py --check
  else
    echo "run_all.sh --check: FRED series missing or different; running every test that does not need them" >&2
    SIN_FRED=1 python3 -m unittest discover -s tests -v
    python3 src/common/seal.py --check
    partial
  fi
else
  if python3 src/common/download_fred.py; then
    Rscript src/01-estimate/analisis_remesas.R
    fred=1
  else
    echo "run_all.sh: FRED series missing or different; rebuilding everything except the Spain forecast" >&2
    Rscript src/01-estimate/analisis_remesas.R --sin-fred
    fred=0
  fi
  python3 src/02-break-2011/salto_2011.py
  python3 src/03-loss-uncertainty/incertidumbre_perdida.py
  Rscript src/04-figure/figura_remesas.R   # figure: base R png device (needs a working png device; not run by --check)
  par=1
  python3 src/05-parity/paridad_referencia.py || { par=0; echo "paridad_referencia: not regenerated (reference extract or FRED copies missing, or the step failed); shipped results/05-parity/paridad_referencia.csv kept"; }
  if command -v latexmk >/dev/null 2>&1; then
    bash paper/build.sh   # Research Brief and slides (numbers and figures from the published CSVs); needs matplotlib and LaTeX
  else
    echo "latexmk not found: Research Brief not rebuilt" >&2
  fi
  if [ "$fred" = 1 ]; then
    python3 -m unittest discover -s tests -v
    keep=""; if [ "$par" = 0 ] && [ -f results/05-parity/manifest.json ]; then keep=$(mktemp); cp results/05-parity/manifest.json "$keep"; fi
    python3 src/common/seal.py   # only after a full rebuild with every test passing: one manifest per module (config/modules.csv)
    if [ -n "$keep" ]; then mv "$keep" results/05-parity/manifest.json; echo "05-parity: table not regenerated, shipped manifest kept" >&2; fi
  else
    SIN_FRED=1 python3 -m unittest discover -s tests -v
    partial
  fi
fi
