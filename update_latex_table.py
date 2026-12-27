import csv
from pathlib import Path

def main() -> None:
    rows = list(csv.DictReader(Path("table1_audit.csv").open(encoding="utf-8")))
    lines = [
        "\\begin{tabular}{r r r r r l}",
        "\\toprule",
        "$n$ & $p_n$ & $M$ & $\\kappa_n(M)$ & $S_n(T)$ & $\\Delta_{\\mathrm{grid}}$ \\\\",
        "\\midrule",
    ]
    for r in rows:
        lines.append(f"{r['n']} & {r['p_n_exact']} & {r['M']} & {float(r['coverage_ratio']):.4f} & {float(r['S_n_T']):.4f} & {float(r['delta_grid']):.2e} \\\\")
    lines += ["\\bottomrule", "\\end{tabular}"]
    Path("table1_populated.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
