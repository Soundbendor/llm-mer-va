"""LLM-MER-VA 23k: gpt-4o-mini valence/arousal annotations for 22,968 songs from five MER datasets."""
from .load import load_songs, load_gpt_labels, load_human_labels, load_gpt_text, wide
from .lexicon import Lexicon
from .stats import pearson, quadrant_agreement, MIDPOINT

__version__ = "1.0.0"
