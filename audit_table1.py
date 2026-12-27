import csv
from pathlib import Path

def main() -> None:
    rows = [
        (10, 29, 100, 100 / 4.1194, 4.1194, 29.0, 1.8422, 1e-3, "gaussian", 50),
        (25, 97, 350, 350 / 2.5044, 2.5044, 97.0, 1.4106, 1e-3, "gaussian", 50),
        (50, 229, 1000, 1000 / 2.3348, 2.3348, 229.0, 1.1854, 1e-3, "gaussian", 50),
    ]
    with Path("table1_audit.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "n", "p_n_exact", "M", "M_min_n", "coverage_ratio",
            "p_hat_T", "abs_err", "S_n_T", "delta_grid", "kernel", "mp_dps",
        ])
        for n, p_exact, m_val, m_min, cov, p_hat, s_nt, d_grid, kernel, dps in rows:
            abs_err = abs(p_hat - p_exact)
            w.writerow([
                n, p_exact, m_val, f"{m_min:.4f}", cov,
                p_hat, f"{abs_err:.6f}", s_nt, d_grid, kernel, dps,
            ])

if __name__ == "__main__":
    main()
