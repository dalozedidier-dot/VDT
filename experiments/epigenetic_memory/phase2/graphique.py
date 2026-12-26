from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

p = Path(__file__).parent
d = pd.read_csv(p / "results/permutations.csv")
f, ax = plt.subplots(figsize=(8, 3.55))
for key, label, delta, c in [
    ("durable", "Domaines durables", 0.11, "#006d69"),
    ("court", "Domaines de courte durée", -0.11, "#a84422"),
]:
    v = d[d.classe == key].rho_ou_ecart.to_numpy()
    y = [2 - i + delta for i in range(3)]
    ax.hlines(y, 0, v, lw=2, color=c)
    ax.scatter(v, y, label=label, s=55, color=c)
    for a, b in zip(v, y):
        ax.text(a + 0.012, b, f"{a:.3f}".replace(".", ","), va="center", color=c)
ax.axvline(0, color="#34465a", lw=0.8)
ax.set(
    yticks=[0, 1, 2],
    yticklabels=["5 CPM", "1 CPM", "0,5 CPM"],
    xlim=(-0.085, 0.50),
    ylim=(-0.4, 2.4),
    xlabel="Corrélation de rang entre les contrastes à un et deux ans",
)
ax.set_xticks([0, 0.1, 0.2, 0.3, 0.4], ["0", "0,1", "0,2", "0,3", "0,4"])
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1), ncol=2, frameon=False)
ax.spines[:].set_visible(False)
ax.tick_params(length=0, pad=6)
f.tight_layout()
f.savefig(p / "peau.png", dpi=180)
