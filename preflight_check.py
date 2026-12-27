import csv, math, re, sys
from pathlib import Path

REQUIRED_COLS = [
    "n", "p_n_exact", "M", "M_min_n", "coverage_ratio",
    "p_hat_T", "abs_err", "S_n_T", "delta_grid", "kernel", "mp_dps",
]
FINITE_FLOAT_COLS = [
    "M", "M_min_n", "coverage_ratio", "p_hat_T", "abs_err", "S_n_T", "delta_grid",
]
REQUIRED_TEX_TOKENS = [r"\rhobar", r"\Res", "table1_populated.tex", "damping_p10.png", "graph.png"]
FORBIDDEN_CLAIM_PATTERNS = [
    r"\bwe\s+prove\s+the\s+riemann\s+hypothesis\b",
    r"\bunconditional\s+proof\s+of\s+rh\b",
    r"\bindependent\s+prime\s+oracle\b",
    r"\bproves?\s+rh\s+unconditionally\b",
]

def strip_code_and_comments(text: str) -> str:
    no_lst = re.sub(r"\\begin\{lstlisting\}.*?\\end\{lstlisting\}", "", text, flags=re.S)
    cleaned = [re.split(r"(?<!\\)%", line, maxsplit=1)[0] for line in no_lst.splitlines()]
    return "\n".join(cleaned)

def check_table_fragment(path: Path, errors: list[str]) -> None:
    if not path.exists() or path.stat().st_size == 0:
        errors.append(f"Missing or empty table fragment: {path}")
        return
    txt = path.read_text(encoding="utf-8", errors="replace")
    if r"\begin{tabular}" not in txt or r"\end{tabular}" not in txt:
        errors.append(f"{path} missing tabular environment")
    for line in txt.splitlines():
        if "&" in line and r"\\" in line and not line.lstrip().startswith("%"):
            cols = len(line.split("&"))
            if cols != 6:
                errors.append(f"{path} column mismatch (expected 6, got {cols}): {line.strip()}")
    low = txt.lower()
    for pat in FORBIDDEN_CLAIM_PATTERNS:
        if re.search(pat, low):
            errors.append(f"Forbidden claim pattern in {path}: {pat}")

def check_csv(csv_path: Path, errors: list[str]) -> None:
    if not csv_path.exists():
        errors.append(f"Missing CSV: {csv_path}")
        return
    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            errors.append(f"Empty CSV header: {csv_path}")
            return
        missing = [c for c in REQUIRED_COLS if c not in reader.fieldnames]
        if missing:
            errors.append(f"Missing CSV columns: {missing}")
            return
        rows = list(reader)
        if not rows:
            errors.append(f"No data rows in {csv_path}")
            return
        for idx, row in enumerate(rows, start=2):
            for col in REQUIRED_COLS:
                val = (row.get(col) or "").strip()
                if not val or val.lower() in {"nan", "inf", "-inf", "null", "none", "tbd"}:
                    errors.append(f"{csv_path}:{idx} invalid {col}='{val}'")
            for fcol in FINITE_FLOAT_COLS:
                try:
                    fval = float((row.get(fcol) or "").strip())
                    if not math.isfinite(fval):
                        errors.append(f"{csv_path}:{idx} non-finite {fcol}")
                except ValueError:
                    errors.append(f"{csv_path}:{idx} non-numeric {fcol}")
            try:
                if float((row.get("coverage_ratio") or "0").strip()) <= 0.0:
                    errors.append(f"{csv_path}:{idx} coverage_ratio must be > 0")
            except ValueError:
                pass
            try:
                dps = int(float((row.get("mp_dps") or "0").strip()))
                if dps < 30:
                    errors.append(f"{csv_path}:{idx} mp_dps={dps} below 30")
            except ValueError:
                errors.append(f"{csv_path}:{idx} non-numeric mp_dps")

def check_artifacts(base: Path, errors: list[str]) -> None:
    check_table_fragment(base / "table1_populated.tex", errors)
    for name in ("damping_p10.png", "graph.png"):
        p = base / name
        if not p.exists() or p.stat().st_size == 0:
            errors.append(f"Missing or empty artifact: {name}")

def check_tex(tex_path: Path, errors: list[str]) -> None:
    if not tex_path.exists():
        errors.append(f"Missing TeX file: {tex_path}")
        return
    raw = tex_path.read_text(encoding="utf-8", errors="replace")
    for tok in REQUIRED_TEX_TOKENS:
        if tok not in raw:
            errors.append(f"Missing required TeX token: {tok}")
    body = strip_code_and_comments(raw).lower()
    for pat in FORBIDDEN_CLAIM_PATTERNS:
        if re.search(pat, body):
            errors.append(f"Forbidden claim pattern matched: {pat}")

def main() -> int:
    base = Path(".")
    errors: list[str] = []
    check_csv(base / "table1_audit.csv", errors)
    check_artifacts(base, errors)
    check_tex(base / "Unified_Master_Monograph_2026_Final_Unified.tex", errors)
    if errors:
        print("PREFLIGHT FAILED:")
        for err in errors:
            print("-", err)
        return 1
    print("PREFLIGHT PASSED.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
