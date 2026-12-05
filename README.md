# LLM-MER-VA 23k

**Valence and arousal labels from a large language model for 22,968 songs, set beside the human labels for the same songs.**

Labeled music emotion data is scarce: human ratings are slow and expensive, and the public datasets are small and use
different scales. LLM-MER-VA 23k asks a different source. GPT-4o-mini was given only each song's title and artist, and
labeled the song's emotion three ways:
- with numbers;
- with five words;
- with a short paragraph.

The songs come from five widely used music emotion recognition (MER) datasets, so every GPT label can be checked against
the original human (or tag-derived) label.

| | |
|---|---|
| Songs | 22,968: AMG1608 1,608 · DEAM 1,802 · DEAP 120 · Deezer 18,644 · PMEmo 794 |
| Labelings per song | 3 (direct numbers, five words, paragraph), 68,904 in all |
| Human labels | 22,941 song-level valence/arousal means, aligned by ID |
| Model | `gpt-4o-mini-2024-07-18`, December 2026 |
| Text | The model's reasons, five words and paragraphs |
| Scale | Valence and arousal on [0, 1] |
| License | Data CC BY-NC 4.0 · code MIT |

The dataset accompanies the paper below. If you use it, please cite the paper:

> Janita Aamir and Patrick J. Donnelly. "Addressing Dataset Scarcity in Music Emotion Recognition with LLMs."
> *Artificial Intelligence in Music, Sound, Art and Design (EvoMUSART 2026)*, LNCS 16523, pp. 3–20.
> doi:[10.1007/978-3-032-24350-8_1](https://doi.org/10.1007/978-3-032-24350-8_1)

> **Note:** the paper used GPT-3.5. This release re-labels every song with `gpt-4o-mini`, using the paper's prompts, for
> better song coverage. The numbers here therefore differ from the paper's.

The prompts, song lists and method were created by Janita Aamir at Oregon State University's Soundbendor Lab.

**Data:** everything is in [`data/`](data/) (27 MB).

### An example: "My Generation" by The Who (AMG1608)

| Method | Valence | Arousal | What the model said |
|---|---|---|---|
| Direct | 0.40 | 0.80 | "The energetic and aggressive musical style, along with the driving rhythm, leads to a high arousal…" |
| Five words | 0.49 | 0.60 | *rebellious, defiant, youthful, angry, empowering* |
| Paragraph | 0.59 | 0.49 | "…embodies youthful defiance, frustration, and a profound sense of identity. Its raw energy and anthemic chorus…" |
| **Human (AMG1608)** | **0.68** | **0.80** | |

## Contents

All files are in [`data/`](data/).

| File | Rows | What it holds |
|---|---|---|
| `songs.csv` | 22,968 | `uid` (`<dataset>:<source_id>`), dataset, source ID, artist and title, the exact strings sent to the model (`prompt_artist`, `prompt_title`), MSD IDs and split for Deezer, `in_multiple_datasets` |
| `gpt_labels.csv` | 68,904 | One row per song × method: `valence`, `arousal` on [0, 1], the raw values, `n_words_matched`, `prompt_variant` |
| `human_labels.csv` | 22,941 | Song-level means from the source datasets, rescaled to [0, 1] (Deezer: official values), plus the raw values |
| `gpt_text.jsonl.gz` | 68,904 | The model's text: reasons, the five words with their norm values, the paragraph and its matched words (alphabetical) |
| `prompts/` | 7 | The prompt templates (`{title}`, `{artist}`), their `_infer` variants, and `settings.json` (model, system prompt, temperature, `max_tokens`) |

Source IDs: AMG1608 row index in `AMG1608_meanannotations.csv` (0-based), DEAM `song_id`, DEAP `Online_id`, Deezer
`dzr_sng_id`, PMEmo `musicId`. 27 PMEmo songs have no static annotation, so they have no human label.
`prompt_variant` is `original`, `infer` (see below) or `corrected_title` (see [Changes](#changes)).

## The three methods

Each song and method was one request to `gpt-4o-mini-2024-07-18` (OpenAI Batch API, December 2026), at temperature 1 and
with the system prompt "You have knowledge in music emotion. Your responses are short and to the point." The prompts in
`prompts/` ask for a JSON answer.

| Method | The model returns | Label |
|---|---|---|
| `direct` | valence and arousal on 0–1, with reasons | as returned |
| `5words` | five emotion words, with reasons | mean Warriner et al. (2013) norm of the five words, rescaled (x−1)/8 |
| `longform` | a paragraph (at most 512 words), with reasons | mean Warriner norm of the paragraph's content words, rescaled (x−1)/8 |

Every song has all three labels, except three AMG1608 songs whose titles are unknown (see [Changes](#changes)).

**Songs the model doesn't know.** The prompts tell the model to answer `None` when it doesn't know the song. Those
requests were repeated, and 906 answers that stayed `None` (905 of them paragraphs, 804 for DEAM) were asked once more with
a variant prompt (`prompts/*_infer.txt`): "If you do not have exact information about the song, make an educated inference
based on the artist's typical themes, vocal style and musical composition, and on the song's title." These rows have
`prompt_variant` `infer`.

**Lexicon scoring** follows the paper. Each of the five words takes its Warriner valence and arousal; a word missing from
the norms takes the value of the WordNet synonym the paper's pipeline used for it, or is skipped (`n_words_matched`). A
paragraph's stop words are dropped and each remaining word is mapped to its Warriner lemma; the label is the mean over the
words found. The per-word values and matched lemmas are in `gpt_text.jsonl.gz`.

## Scales

Every label is rescaled with the fixed endpoints of its scale, so a value means the same thing in every dataset:

| Labels | Raw scale | Rescaled |
|---|---|---|
| GPT `direct` | 0–1 | as is |
| GPT `5words`, `longform` | Warriner 1–9 | (x−1)/8 |
| AMG1608 | −1 to 1 | (x+1)/2 |
| DEAM, DEAP | 1–9 | (x−1)/8 |
| PMEmo | 0–1 | as is |
| Deezer | standardized (official) | **not rescaled** (the official values, centered near 0) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/distributions_dark.png">
  <img alt="Distributions of the five-word, long-form and human valence and arousal labels; the long-form scores sit in a narrow band" src="figures/distributions_light.png">
</picture>

The lexicon methods sit in a narrow band (long-form arousal SD 0.02–0.03). Averaging many words pulls every score toward the middle
of the norms. They correlate with the human labels nearly as well as the direct estimates, but their absolute values and
quadrants aren't comparable to the other labels. Standardize them within a dataset if you need relative scores.

## Results

All tables come from `python reproduce.py data`. To explore every song interactively, comparing the model's label with the
human one, see the **GPT vs. human listeners** tab of the
[Hot 100 Emotion Explorer](https://hot100-emotion.streamlit.app/?tab=GPT+vs.+human+listeners).

### Agreement with the human labels
Pearson r between the GPT labels and the source dataset's labels.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/agreement_dark.png">
  <img alt="Bar chart of Pearson r between GPT and human labels, by dataset and method, for valence and arousal" src="figures/agreement_light.png">
</picture>

| Dataset | Direct val. | Direct aro. | Five words val. | Five words aro. | Long form val. | Long form aro. |
|---|---|---|---|---|---|---|
| AMG1608 | 0.637 | 0.711 | 0.566 | 0.520 | 0.586 | 0.491 |
| DEAM | 0.104 | 0.287 | 0.141 | 0.258 | 0.123 | 0.259 |
| DEAP | 0.659 | 0.668 | 0.545 | 0.594 | 0.555 | 0.538 |
| Deezer | 0.436 | 0.321 | 0.382 | 0.276 | 0.399 | 0.261 |
| PMEmo | 0.413 | 0.267 | 0.318 | 0.149 | 0.305 | 0.149 |

The model agrees best with AMG1608 and DEAP, whose songs are mostly well-known recordings, and least with DEAM, whose tracks
are mostly royalty-free music it can't know.

### Where the songs fall
The direct answers come in steps of 0.1 (99.8%) and cluster just around the middle, where the human labels spread
out along the valence–arousal diagonal (AMG1608, DEAM, DEAP and PMEmo; Deezer's labels are on another scale).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/va_plane_dark.png">
  <img alt="Heatmaps of songs in the valence-arousal plane: GPT direct labels on a coarse grid, human labels spread along the diagonal" src="figures/va_plane_light.png">
</picture>

### Quadrant agreement with the human labels
Share of songs placed in the same valence–arousal quadrant as the human label (midpoint 0.5; 0 for Deezer's standardized
labels). Use the direct labels for this: the lexicon scores sit in a narrow band around the middle of the norms, so their
quadrants mostly reflect that band.

| Dataset | Direct | Five words | Long form |
|---|---|---|---|
| AMG1608 | 0.606 | 0.442 | 0.155 |
| DEAM | 0.320 | 0.254 | 0.135 |
| DEAP | 0.567 | 0.467 | 0.333 |
| Deezer | 0.409 | 0.330 | 0.194 |
| PMEmo | 0.473 | 0.330 | 0.077 |

### Agreement between methods
Pearson r between the three labelings of the same songs. Valence agrees well across methods; arousal less so.

| Dataset | Words–paragraph val. | Words–paragraph aro. | Words–direct val. | Words–direct aro. | Paragraph–direct val. | Paragraph–direct aro. |
|---|---|---|---|---|---|---|
| AMG1608 | 0.827 | 0.652 | 0.805 | 0.688 | 0.828 | 0.658 |
| DEAM | 0.735 | 0.604 | 0.738 | 0.614 | 0.753 | 0.610 |
| DEAP | 0.832 | 0.745 | 0.863 | 0.779 | 0.859 | 0.725 |
| Deezer | 0.791 | 0.585 | 0.797 | 0.619 | 0.798 | 0.566 |
| PMEmo | 0.774 | 0.555 | 0.789 | 0.576 | 0.773 | 0.496 |

### Means and SDs
Mean (SD) per dataset and method.

| Dataset | Direct val. | Direct aro. | Five words val. | Five words aro. | Long form val. | Long form aro. | Human val. | Human aro. |
|---|---|---|---|---|---|---|---|---|
| AMG1608 | 0.52 (0.20) | 0.56 (0.16) | 0.60 (0.14) | 0.48 (0.07) | 0.61 (0.05) | 0.43 (0.03) | 0.55 (0.14) | 0.57 (0.18) |
| DEAM | 0.54 (0.15) | 0.54 (0.12) | 0.62 (0.11) | 0.45 (0.07) | 0.62 (0.04) | 0.42 (0.03) | 0.49 (0.15) | 0.48 (0.16) |
| DEAP | 0.50 (0.23) | 0.59 (0.18) | 0.57 (0.16) | 0.48 (0.08) | 0.60 (0.06) | 0.43 (0.03) | 0.54 (0.14) | 0.47 (0.13) |
| Deezer | 0.50 (0.18) | 0.53 (0.13) | 0.58 (0.13) | 0.45 (0.06) | 0.60 (0.05) | 0.42 (0.02) | −0.07 (1.06) | 0.20 (0.96) |
| PMEmo | 0.56 (0.18) | 0.61 (0.13) | 0.62 (0.14) | 0.48 (0.06) | 0.61 (0.05) | 0.44 (0.02) | 0.60 (0.16) | 0.62 (0.19) |

Deezer's human labels are the official standardized values, not on [0, 1].

## Using the data

```bash
pip install -r requirements.txt
python reproduce.py data             # the tables above
python figures/make_figures.py data  # the figures (needs matplotlib)
```

```python
from llm_mer_va import wide, load_gpt_text
w = wide("data")          # one row per song: GPT labels by method, human labels
w[w.dataset == "deam"][["direct_valence", "human_valence"]].corr()
```

`llm_mer_va.Lexicon` scores words with the Warriner norms. The norms aren't included (CC BY-NC-ND 3.0); download them from
the article's supplementary material.

## Caveats

- **These are model outputs, not human judgments.** They may be wrong, and the reasons may be invented, including lyrics
  attributed to the wrong song. The text is released as the model wrote it and occasionally quotes a lyric line.
- **The model doesn't know every song.** It saw only the title and artist, so for songs it doesn't know the labels reflect
  those alone. `prompt_variant` `infer` marks songs it said it didn't know, but other labels can be guesses too. This
  matters most for DEAM, whose tracks are mostly royalty-free.
- **One sample per song and method,** at temperature 1: a re-run gives different answers.
- **OpenAI's terms.** The labels and text were generated with OpenAI's API. OpenAI's terms don't allow using them to train
  models that compete with OpenAI's.

## Changes

**1.0.1 (2026-12-04): AMG1608 song names.** AMG1608's own song list breaks names that contain a comma, and 1.0.0 carried
those errors into `songs.csv` and the prompts.
- 32 titles were cut off at their first comma (for example `"Poor` for Warren Zevon's "Poor, Poor Pitiful Me"). Their
  full titles are restored, and the songs were labeled again with the full title (`prompt_variant` `corrected_title`).
- Three artist names contain a comma (Peter, Paul & Mary; 10,000 Maniacs; Lambert, Hendricks & Ross), and the rest of the
  name overwrote the title. The artist is restored; the title is unknown, so `title` and the GPT labels are blank.
- Stray quotation marks (6 songs) and AMG1608's doubled apostrophes (`Don''t`) are fixed in `artist` and `title`.
  `prompt_artist` and `prompt_title` keep the strings the model was given.
- `in_multiple_datasets` is recomputed from the fixed names: 4 more AMG1608 songs match Deezer songs.

AMG1608's results change by at most 0.005; the other datasets are unchanged.

## License

- **Data:** CC BY-NC 4.0 (`LICENSE-DATA`).
- **Code:** MIT (`LICENSE`).

The human labels come from the source datasets: cite them, and follow their terms (DEAP is distributed under an end-user
license agreement). The per-word values in `gpt_text.jsonl.gz` are Warriner et al. norms (CC BY-NC-ND 3.0), included with
attribution.

## Citation

Cite the paper (above) and this dataset (`CITATION.cff`), plus the source datasets you use:

- **AMG1608:** Y.-A. Chen, Y.-H. Yang, J.-C. Wang, H. Chen. "The AMG1608 dataset for music emotion recognition." ICASSP 2015.
- **DEAM:** A. Aljanaki, Y.-H. Yang, M. Soleymani. "Developing a benchmark for emotional analysis of music." *PLOS ONE*
  12(3), 2017.
- **DEAP:** S. Koelstra et al. "DEAP: A database for emotion analysis using physiological signals." *IEEE Trans. Affective
  Computing* 3(1), 2012.
- **Deezer:** R. Delbouys, R. Hennequin, F. Piccoli, J. Royo-Letelier, M. Moussallam. "Music mood detection based on audio
  and lyrics with deep neural net." ISMIR 2018.
- **PMEmo:** K. Zhang, H. Zhang, S. Li, C. Yang, L. Sun. "The PMEmo dataset for music emotion recognition." ICMR 2018.
- **Warriner norms:** A. B. Warriner, V. Kuperman, M. Brysbaert. "Norms of valence, arousal, and dominance for 13,915
  English lemmas." *Behavior Research Methods* 45(4), 2013.

## Contact

Patrick J. Donnelly, Soundbendor Lab, Oregon State University (https://www.soundbendor.org).
