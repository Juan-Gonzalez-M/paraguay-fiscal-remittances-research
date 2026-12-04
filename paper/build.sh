#!/usr/bin/env bash
# Build the research brief and the slides from the published CSVs (data/derived/, results/tables/).
# Usage (from anywhere):  paper/build.sh
#   make_numbers.py writes paper/numbers.tex; make_figures.py draws paper/figures/. Nothing is estimated here.
#   Compilation logs go to $LOGDIR (default: a fresh temporary directory); auxiliary files are removed.
#   Needs Python 3 with matplotlib, latexmk and a TeX distribution with Beamer.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(dirname "$here")"
logdir="${LOGDIR:-$(mktemp -d)}"
mkdir -p "$logdir"
logdir="$(cd "$logdir" && pwd)"
if [ "$#" -ge 1 ]; then echo "paper/build.sh takes no arguments" >&2; exit 2; fi
python3 "$here/make_numbers.py"
python3 "$here/make_figures.py"

build() {  # $1 = directory, $2 = basename
  ( cd "$1" && latexmk -pdf -interaction=nonstopmode -halt-on-error "$2.tex" > "$logdir/$2.latexmk.log" 2>&1 ) || {
    echo "LaTeX build of $2 failed; see $logdir/$2.latexmk.log and $1/$2.log" >&2; exit 1; }
  cp "$1/$2.log" "$logdir/$2.log"
  if grep -E "undefined|Undefined" "$1/$2.log" > /dev/null; then
    echo "Undefined references or citations in $2; see $logdir/$2.log" >&2; exit 1; fi
  ( cd "$1" && latexmk -c "$2.tex" > /dev/null 2>&1 && rm -f "$2.bbl" "$2.nav" "$2.snm" "$2.vrb" )
}
build "$here" note
build "$repo/slides" slides
echo "Built $here/note.pdf and $repo/slides/slides.pdf (logs: $logdir)"
