"""Score words with the Warriner et al. (2013) norms, as the 5-word and long-form methods do.

The norms are not shipped (CC BY-NC-ND 3.0). Download Ratings_Warriner_et_al.csv (or BRM-emot-submit.csv) from
https://link.springer.com/article/10.3758/s13428-012-0314-x and pass its path.
Raw scores are means on the 1-9 scale; rescaled scores are (x - 1) / 8.
"""
import pandas as pd


class Lexicon:
    def __init__(self, path):
        w = pd.read_csv(path)
        w["Word"] = w["Word"].astype(str).str.lower()
        self.v = dict(zip(w["Word"], w["V.Mean.Sum"]))
        self.a = dict(zip(w["Word"], w["A.Mean.Sum"]))

    def score(self, words):
        """Mean (valence, arousal) on 1-9 over the words found in the lexicon, plus the count found."""
        vv = [self.v[x] for x in (str(t).lower() for t in words) if x in self.v]
        aa = [self.a[x] for x in (str(t).lower() for t in words) if x in self.a]
        if not vv:
            return float("nan"), float("nan"), 0
        return sum(vv) / len(vv), sum(aa) / len(aa), len(vv)

    @staticmethod
    def rescale(x):
        return (x - 1) / 8
