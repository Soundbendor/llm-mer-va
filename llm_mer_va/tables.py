"""The analysis tables (the paper's Tables 5-9), computed from a wide per-song frame.

`w` needs columns: dataset, {direct,5words,longform}_{valence,arousal}, human_{valence,arousal}.
`human_mid` maps dataset -> quadrant midpoint of the human labels (default 0.5).
"""
import re
from itertools import combinations

import numpy as np
import pandas as pd

from .load import DATASETS
from .stats import pearson, quadrant_agreement

PAIRS = [("5words", "longform"), ("5words", "direct"), ("longform", "direct")]


def _q(g, a, b, mid_a=0.5, mid_b=0.5):
    return quadrant_agreement(g[f"{a}_valence"], g[f"{a}_arousal"], g[f"{b}_valence"], g[f"{b}_arousal"], mid_a, mid_b)


def table5(w):
    rows = []
    for d in DATASETS:
        g = w[w.dataset == d]
        r = {"dataset": d}
        for a, b in PAIRS:
            k = f"{a}_vs_{b}"
            r[f"{k}_aro"] = pearson(g[f"{a}_arousal"], g[f"{b}_arousal"])[0]
            r[f"{k}_val"] = pearson(g[f"{a}_valence"], g[f"{b}_valence"])[0]
            r[f"{k}_quad"], r[f"{k}_n"] = _q(g, a, b)
        rows.append(r)
    return pd.DataFrame(rows)


def table67(w, axis):
    """Mean and SD per dataset and method (axis = 'arousal' -> Table 6, 'valence' -> Table 7)."""
    rows = []
    for d in DATASETS:
        g = w[w.dataset == d]
        r = {"dataset": d}
        for m in ("direct", "5words", "longform", "human"):
            x = g[f"{m}_{axis}"].dropna()
            r[f"{m}_mean"], r[f"{m}_sd"] = x.mean(), x.std(ddof=1)
        rows.append(r)
    return pd.DataFrame(rows)


def table8(w, human_mid=None):
    human_mid = human_mid or {}
    rows = []
    for d in DATASETS:
        g = w[w.dataset == d]
        r = {"dataset": d}
        for m in ("direct", "5words", "longform"):
            r[f"{m}_aro"], _ = pearson(g[f"{m}_arousal"], g["human_arousal"])
            r[f"{m}_val"], r[f"{m}_n"] = pearson(g[f"{m}_valence"], g["human_valence"])
            r[f"{m}_quad"], _ = _q(g, m, "human", 0.5, human_mid.get(d, 0.5))
        rows.append(r)
    return pd.DataFrame(rows)


def squash(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower())


def table9(songs, human):
    """Pearson r between datasets' human labels for songs (artist + title) found in more than one dataset."""
    s = songs.assign(key=songs.artist.map(squash) + "|" + songs.title.map(squash)).merge(
        human[["uid", "valence", "arousal"]], on="uid")
    s = s.groupby(["key", "dataset"], as_index=False)[["valence", "arousal"]].mean()
    rows = []
    for a, b in combinations(DATASETS, 2):
        j = s[s.dataset == a].merge(s[s.dataset == b], on="key", suffixes=("_a", "_b"))
        ra, n = pearson(j.arousal_a, j.arousal_b)
        rv, _ = pearson(j.valence_a, j.valence_b)
        rows.append({"pair": f"{a}-{b}", "n": n, "r_aro": ra, "r_val": rv})
    return pd.DataFrame(rows)
