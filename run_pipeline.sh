#!/usr/bin/env bash
set -euo pipefail
TEX_BASENAME="${TEX_BASENAME:-Unified_Master_Monograph_2026_Final_Unified}"
LOG_FILE="${TEX_BASENAME}.log"
PYTHON_BIN="${PYTHON_BIN:-python3}"

require_file() {
  if [ ! -f "$1" ]; then
    echo "PIPELINE FAILED: Missing '$1'" >&2
    exit 1
  fi
}

echo "[0/6] Running errata_gate.py..."
require_file "errata_gate.py"
"${PYTHON_BIN}" errata_gate.py

echo "[1/6] Generating table1_audit.csv..."
require_file "audit_table1.py"
"${PYTHON_BIN}" audit_table1.py
require_file "table1_audit.csv"

echo "[2/6] Populating table1_populated.tex..."
require_file "update_latex_table.py"
"${PYTHON_BIN}" update_latex_table.py
require_file "table1_populated.tex"

echo "[3/6] Rendering damping_p10.png & verifying graph.png..."
require_file "plot_diagnostics.py"
"${PYTHON_BIN}" plot_diagnostics.py
require_file "damping_p10.png"
if [ ! -s "graph.png" ]; then
  if [ -f "assets/graph.png" ]; then
    cp "assets/graph.png" "graph.png"
  else
    echo "PIPELINE FAILED: Missing or empty 'graph.png' (place real landscape image in ./graph.png or ./assets/graph.png)." >&2
    exit 1
  fi
fi

echo "[4/6] Running preflight_check.py..."
require_file "preflight_check.py"
"${PYTHON_BIN}" preflight_check.py

echo "[5/6] Compiling PDF (2 passes)..."
require_file "${TEX_BASENAME}.tex"
pdflatex -interaction=nonstopmode -halt-on-error "${TEX_BASENAME}.tex"
pdflatex -interaction=nonstopmode -halt-on-error "${TEX_BASENAME}.tex"

echo "[6/6] Auditing LaTeX log..."
require_file "${LOG_FILE}"
if grep -nE "Undefined control sequence|LaTeX Error|Emergency stop" "${LOG_FILE}" >/dev/null; then
  echo "PIPELINE FAILED: Fatal LaTeX error detected." >&2
  exit 1
fi
if grep -nE "Citation .* undefined|Reference .* undefined" "${LOG_FILE}" >/dev/null; then
  echo "PIPELINE FAILED: Unresolved citation or reference." >&2
  exit 1
fi
OVERFULL_COUNT=$(grep -cE "Overfull \\hbox" "${LOG_FILE}" || true)
echo "PIPELINE PASSED (Overfull hbox lines: ${OVERFULL_COUNT})."
