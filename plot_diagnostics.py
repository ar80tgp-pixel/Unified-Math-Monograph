from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

g = np.linspace(0, 2, 200)
plt.figure(figsize=(6, 3))
plt.plot(g, np.exp(-(g**2)/2), label="Gaussian")
plt.plot(g, np.sinc(g), label="Lanczos")
plt.legend()
plt.tight_layout()
plt.savefig("damping_p10.png", dpi=150)
assert Path("damping_p10.png").stat().st_size > 0
