ERRATA_CHECKS = {
    "k24_5_13_retracted": (5**3 + 24) != (13**2),
    "k24_1_5_valid": (1**3 + 24) == (5**2),
    "k24_10_32_valid": (10**3 + 24) == (32**2),
}
assert all(ERRATA_CHECKS.values()), f"Errata check failed: {ERRATA_CHECKS}"
print("ERRATA GATE PASSED.")
