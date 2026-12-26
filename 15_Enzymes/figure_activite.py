"""Depuis 15_Enzymes, après extraire.py et validation.py. Matplotlib 3.11.1."""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def figure(root):
    d = pd.read_csv(root / "aller_retour.csv")
    p = pd.read_csv(root / "previsions.csv")
    p = p[(p.serie == "aller_retour") & (p.variante == 0)].reset_index(drop=True)
    assert len(p) == 17 and np.allclose(p.rt, 60 / 13)
    windows = []
    for (_, g), row in zip(
        d.groupby(d.Nd_mM.ne(d.Nd_mM.shift()).cumsum()), p.itertuples(), strict=True
    ):
        end = g.t_min.iloc[-1]
        z = g[g.t_min >= end - 5].Tr_uM
        assert np.isclose(g.Nd_mM.iloc[0], row.Nd)
        assert np.isclose(z.mean(), row.Tr, equal_nan=True)
        assert z.count() == row.valides and len(z) == row.attendues
        assert (z.count() >= 0.8 * len(z)) == row.retenu
        windows.append(end - 2.5)
    x = np.array(windows)
    ok = p.retenu.to_numpy()
    assert p.loc[~ok, "palier"].tolist() == [4, 13]
    residual = (p.Tr - p.cinetique)[ok]
    print(
        "MAE, RMSE, max",
        residual.abs().mean(),
        np.sqrt((residual**2).mean()),
        residual.max(),
    )
    ink, teal, red, gray = "#13364b", "#00766c", "#ba471b", "#657181"
    plt.rcParams.update(
        {
            "font.size": 11,
            "text.color": ink,
            "axes.labelcolor": ink,
            "xtick.color": ink,
            "ytick.color": ink,
            "axes.spines.right": False,
            "axes.spines.top": False,
            "axes.spines.left": False,
            "axes.spines.bottom": False,
        }
    )
    f, (a, b, c) = plt.subplots(
        3,
        1,
        figsize=(10, 7.35),
        sharex=True,
        gridspec_kw={"height_ratios": [1, 2.4, 1.35]},
    )
    f.subplots_adjust(left=0.085, right=0.983, top=0.93, bottom=0.105, hspace=0.61)
    for ax, title in zip(
        (a, b, c),
        [
            "A    Néodyme à l’entrée (mM)",
            "B    Trypsine (µM)",
            "C    Résidu (µM)   ·   mesure moyenne moins prévision",
        ],
    ):
        ax.set_title(
            title,
            loc="left",
            fontsize=12.5,
            fontweight="bold",
            color=ink,
            pad=30 if ax is b else 8,
        )
        ax.tick_params(length=0, pad=6)
        ax.grid(axis="y", color="#dce5e9", lw=0.8)
        ax.set_axisbelow(True)
        ax.set_xlim(-2, 546)
        for t in x[~ok]:
            ax.axvspan(t - 2.5, t + 2.5, color="#e1e5eb", zorder=-1)
    a.step(d.t_min, d.Nd_mM, where="post", color=ink, lw=2)
    a.set(yticks=[0, 0.3, 0.7], yticklabels=["0", "0,3", "0,7"], ylim=(-0.03, 0.82))
    b.plot(d.t_min, d.Tr_uM, color="#9abac1", lw=0.85, label="Mesures brutes")
    b.plot(d.t_min, d.lissage_uM, color=teal, lw=1.6, label="Lissage du dépôt")
    b.scatter(
        x[ok],
        p.Tr[ok],
        s=43,
        facecolor="white",
        edgecolor=ink,
        lw=1.7,
        zorder=5,
        label="Moyenne mesurée",
    )
    b.scatter(
        x[ok], p.cinetique[ok], s=36, marker="D", color=red, zorder=4, label="Prévision"
    )
    b.scatter(
        x[~ok],
        p.cinetique[~ok],
        s=65,
        marker="x",
        color=gray,
        lw=2,
        zorder=6,
        label="Prévision exclue",
    )
    b.set(ylim=(-3, 82), yticks=[0, 20, 40, 60, 80])
    b.legend(
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=5,
        frameon=False,
        fontsize=10,
        columnspacing=1.15,
        handlelength=1.45,
        handletextpad=0.45,
    )
    c.axhline(0, color=ink, lw=1)
    c.vlines(x[ok], 0, residual, color=teal, lw=2)
    c.scatter(x[ok], residual, color=teal, s=32, zorder=3)
    for t, r in zip(x[~ok], p[~ok].itertuples()):
        c.text(
            t,
            14,
            f"{r.valides}/{r.attendues}",
            ha="center",
            fontsize=10,
            color=gray,
            bbox=dict(facecolor="white", edgecolor="none", pad=1),
        )
    c.set(
        ylim=(-6, 23),
        yticks=[-5, 0, 10, 20],
        xticks=np.arange(0, 541, 60),
        xlabel="Temps (min)",
    )
    f.savefig(root / "Figure_activite.png", dpi=220)
    plt.close(f)


if __name__ == "__main__":
    figure(Path(__file__).resolve().parent)
