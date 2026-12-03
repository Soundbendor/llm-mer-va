"""Compute the README's tables from the release files.

Usage: python reproduce.py DATA_DIR [OUT_DIR]   (OUT_DIR: also write each table as CSV)
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_mer_va import load_songs, load_human_labels, wide
from llm_mer_va.tables import table5, table67, table8, table9

root = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else None
w = wide(root)
res = {"agreement_with_human": table8(w, human_mid={"deezer": 0.0}),
       "agreement_between_methods": table5(w),
       "means_valence": table67(w, "valence"), "means_arousal": table67(w, "arousal"),
       "songs_in_two_datasets": table9(load_songs(root), load_human_labels(root))}
pd.set_option("display.width", 200)
pd.set_option("display.precision", 3)
for k, t in res.items():
    print(f"\n== {k}\n{t.to_string(index=False)}")
    if out:
        out.mkdir(parents=True, exist_ok=True)
        t.to_csv(out / f"{k}.csv", index=False, float_format="%.4f")
