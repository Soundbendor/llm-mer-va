"""Readers for the release tables. `root` is the folder holding songs.csv, gpt_labels.csv, human_labels.csv and gpt_text.jsonl.gz
(the repository's data/ folder)."""
import gzip
import json
from pathlib import Path

import pandas as pd

DATASETS = ["amg1608", "deam", "deap", "deezer", "pmemo"]
METHODS = ["direct", "5words", "longform"]


def load_songs(root):
    return pd.read_csv(Path(root) / "songs.csv", dtype={"source_id": str, "msd_song_id": str, "msd_track_id": str})


def load_gpt_labels(root):
    return pd.read_csv(Path(root) / "gpt_labels.csv", dtype={"n_words_matched": "Int64"})


def load_human_labels(root):
    return pd.read_csv(Path(root) / "human_labels.csv", dtype={"source_id": str})


def load_gpt_text(root, method=None):
    """Yield one dict per song x method from gpt_text.jsonl.gz (or an unzipped gpt_text.jsonl), optionally one method."""
    p = Path(root) / "gpt_text.jsonl.gz"
    opener = (lambda: gzip.open(p, "rt", encoding="utf-8")) if p.exists() else \
        (lambda: open(Path(root) / "gpt_text.jsonl", encoding="utf-8"))
    with opener() as f:
        for line in f:
            rec = json.loads(line)
            if method is None or rec["method"] == method:
                yield rec


def wide(root):
    """One row per song: dataset, human valence/arousal, and <method>_valence/<method>_arousal for each GPT method."""
    s = load_songs(root)[["uid", "dataset"]]
    g = load_gpt_labels(root).pivot(index="uid", columns="method", values=["valence", "arousal"])
    g.columns = [f"{m}_{ax}" for ax, m in g.columns]
    h = load_human_labels(root)[["uid", "valence", "arousal"]].rename(
        columns={"valence": "human_valence", "arousal": "human_arousal"})
    return s.merge(g.reset_index(), on="uid", how="left").merge(h, on="uid", how="left")
