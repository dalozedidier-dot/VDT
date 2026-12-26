from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).parent
d = pd.read_csv(root / "results/peau_commune.csv")
fig, ax = plt.subplots(figsize=(8, 3.8))
for i, (k, g) in enumerate(d.groupby("groupe", sort=False)):
    mid = g[g.seuil == 1].iloc[0].RMS
    ax.hlines(3 - i, g.RMS.min(), g.RMS.max(), lw=6, color="#81c9bd")
    ax.scatter(mid, 3 - i, s=75, color="#006D69", zorder=3)
    ax.text(
        g.RMS.max() + 0.025,
        3 - i,
        f"{mid:.3f}".replace(".", ","),
        va="center",
        color="#14354b",
        fontsize=12,
    )
ax.set_yticks(range(4), ["Blessure + 12 h", "Blessure + 6 h", "Jour 30", "Jour 6"])
ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1], ["0", "0,2", "0,4", "0,6", "0,8", "1"])
ax.set(
    xlim=(0, 1.14),
    ylim=(-0.6, 3.6),
    xlabel="Distance quadratique moyenne sur les profils logarithmiques",
)
ax.spines[:].set_visible(False)
ax.tick_params(length=0, pad=7, labelsize=11)
ax.grid(axis="x", color="#d9e3e5")
ax.set_axisbelow(True)
fig.tight_layout()
fig.savefig(root / "peau.png", dpi=180)
