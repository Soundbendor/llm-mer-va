"""Draw the README figures (light and dark versions) from the release files.

Usage: python figures/make_figures.py DATA_DIR [OUT_DIR]   (needs matplotlib)
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from llm_mer_va import wide  # noqa: E402
from llm_mer_va.stats import pearson  # noqa: E402

DATA = Path(sys.argv[1])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent
NAMES = {"amg1608": "AMG1608", "deam": "DEAM", "deap": "DEAP", "deezer": "Deezer", "pmemo": "PMEmo"}
METHODS = [("direct", "Direct"), ("5words", "Five words"), ("longform", "Long form")]

THEMES = {
    "light": dict(surface="#ffffff", text="#191919", muted="#666666", grid="#e6e6e6",
                  series=["#257de0", "#f47230", "#00b894", "#f2a600"],
                  ramp=["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]),
    "dark": dict(surface="#0d1117", text="#efefef", muted="#9c9c9c", grid="#30363d",
                 series=["#338ced", "#e76624", "#00a888", "#d28e05"],
                 ramp=["#0d1117", "#0e3d7e", "#1757ac", "#2370cd", "#519ced", "#b6d5f8"]),
}

w = wide(DATA)


def style(t):
    plt.rcParams.update({
        "figure.facecolor": t["surface"], "axes.facecolor": t["surface"], "savefig.facecolor": t["surface"],
        "text.color": t["text"], "axes.labelcolor": t["muted"], "xtick.color": t["muted"], "ytick.color": t["muted"],
        "axes.edgecolor": t["grid"], "axes.titlecolor": t["text"], "font.size": 10, "axes.titlesize": 11,
        "axes.titleweight": "bold", "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    })


def agreement(t, mode):
    """Grouped bars: Pearson r with the human labels, per dataset and method."""
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
    ds = list(NAMES)[::-1]
    y = np.arange(len(ds))
    h = 0.26
    for ax, axis in zip(axes, ("valence", "arousal")):
        for k, (m, label) in enumerate(METHODS):
            r = [pearson(w[w.dataset == d][f"{m}_{axis}"], w[w.dataset == d][f"human_{axis}"])[0] for d in ds]
            ax.barh(y + (1 - k) * h, r, height=h - 0.04, color=t["series"][k], label=label, zorder=2)
        ax.set_yticks(y, [NAMES[d] for d in ds])
        ax.set_xlim(0, 0.8)
        ax.set_title(axis.capitalize(), loc="left")
        ax.grid(axis="x", color=t["grid"], lw=0.8, zorder=0)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Pearson r with the human labels")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, labelcolor=t["text"])
    fig.tight_layout(rect=(0, 0, 1, 0.9), w_pad=3)
    fig.savefig(OUT / f"agreement_{mode}.png", dpi=160)
    plt.close(fig)


def distributions(t, mode):
    """Share of songs per value: the two lexicon methods and the human labels (Deezer left out: standardized scale).
    The direct answers take only a few values; the valence-arousal plane shows them."""
    x = w[w.dataset != "deezer"]
    bins = np.linspace(0, 1, 41)
    mid = (bins[:-1] + bins[1:]) / 2
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    series = METHODS[1:] + [("human", "Human")]
    for ax, axis in zip(axes, ("valence", "arousal")):
        for k, (m, label) in enumerate(series, start=1):
            v = x[f"{m}_{axis}"].dropna()
            c, _ = np.histogram(v.clip(0, 1), bins=bins)
            ax.plot(mid, c / c.sum(), color=t["series"][k], lw=2, label=label,
                    ls="-", solid_capstyle="round")
        ax.set_title(axis.capitalize(), loc="left")
        ax.set_xlim(0, 1)
        ax.set_xlabel(f"{axis} (0–1)")
        ax.grid(axis="y", color=t["grid"], lw=0.8)
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    axes[0].set_ylabel("Share of songs")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=3, labelcolor=t["text"])
    fig.tight_layout(rect=(0, 0, 1, 0.9), w_pad=3)
    fig.savefig(OUT / f"distributions_{mode}.png", dpi=160)
    plt.close(fig)


def plane(t, mode):
    """Where songs fall in the valence-arousal plane: GPT direct labels vs. human labels (Deezer left out)."""
    x = w[w.dataset != "deezer"]
    cmap = LinearSegmentedColormap.from_list("seq", t["ramp"])
    edges = np.linspace(-0.025, 1.025, 22)  # cells centered on the 0.05 steps the model answers in
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.1), sharey=True)
    hs = []
    for ax, (m, label) in zip(axes, (("direct", "GPT-4o-mini (direct)"), ("human", "Human"))):
        v, a = x[f"{m}_valence"], x[f"{m}_arousal"]
        ok = v.notna() & a.notna()
        H, _, _ = np.histogram2d(v[ok], a[ok], bins=[edges, edges])
        hs.append((ax, H / H.sum(), label, int(ok.sum())))
    vmax = max(H.max() for _, H, _, _ in hs)
    for ax, H, label, n in hs:
        im = ax.imshow(H.T, origin="lower", extent=(-0.025, 1.025, -0.025, 1.025), cmap=cmap, vmin=0, vmax=vmax, aspect="equal")
        ax.axhline(0.5, color=t["muted"], lw=0.8, ls=":")
        ax.axvline(0.5, color=t["muted"], lw=0.8, ls=":")
        ax.set_title(label, loc="left")
        ax.set_xlabel("Valence")
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_ylabel("Arousal")
    cb = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.02)
    cb.ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    cb.set_label("Share of songs", color=t["muted"])
    cb.outline.set_visible(False)
    fig.savefig(OUT / f"va_plane_{mode}.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


for mode, t in THEMES.items():
    style(t)
    agreement(t, mode)
    distributions(t, mode)
    plane(t, mode)
print("wrote", sorted(p.name for p in OUT.glob("*.png")))
