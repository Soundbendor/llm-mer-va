"""Statistics used in the paper: Pearson r and four-quadrant agreement."""
import numpy as np

# Quadrant cut-off per label scale. Every GPT label and every human label is on [0, 1] (midpoint 0.5) except the
# Deezer human labels, which are the official standardized values (midpoint 0).
MIDPOINT = {"default": 0.5, "deezer_human": 0.0}


def _ok(*cols):
    m = np.ones(len(cols[0]), bool)
    for c in cols:
        m &= np.isfinite(np.asarray(c, float))
    return m


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    m = _ok(x, y)
    return (float(np.corrcoef(x[m], y[m])[0, 1]) if m.sum() > 2 else float("nan")), int(m.sum())


def quadrant_agreement(v1, a1, v2, a2, mid1=0.5, mid2=0.5):
    """Share of songs whose (valence, arousal) fall in the same circumplex quadrant under both labelings.

    A value at the midpoint counts as high.
    """
    v1, a1, v2, a2 = (np.asarray(c, float) for c in (v1, a1, v2, a2))
    m = _ok(v1, a1, v2, a2)
    q1 = (v1[m] >= mid1) * 2 + (a1[m] >= mid1)
    q2 = (v2[m] >= mid2) * 2 + (a2[m] >= mid2)
    return (float((q1 == q2).mean()) if m.any() else float("nan")), int(m.sum())
