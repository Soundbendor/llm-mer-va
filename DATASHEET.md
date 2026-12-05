# Datasheet: LLM-MER-VA 23k

Following Gebru et al., "Datasheets for Datasets" (2021).

## Motivation
- **Purpose.** To test whether a large language model can supply valence and arousal labels for songs, to ease the shortage
  of labeled data in music emotion recognition. The labels sit beside existing human labels for the same songs, so they can
  be compared.
- **Creators.** Janita Aamir and Patrick J. Donnelly, Soundbendor Lab, Oregon State University.

## Composition
- **Instances.** 22,968 songs: AMG1608 1,608, DEAM 1,802, DEAP 120, Deezer 18,644 and PMEmo 794. That's every song in the
  five source datasets as used in the paper. For each song there are three GPT labelings and, for 22,941 songs, the source
  dataset's song-level labels.
- **What a record holds.**
  - Artist and title, plus Deezer and MSD identifiers.
  - Valence and arousal from each method, with the model's text.
  - No audio or personal data. The model's text occasionally quotes a line of lyrics.
- **Missing values.** Three AMG1608 songs have no title and no GPT labels: their titles were lost in AMG1608's own song
  list (see the README's Changes). Every other song has all three GPT labels. 906 (905 paragraphs, 1 direct) come from a
  variant prompt that asks for an educated inference instead of `None` (`prompt_variant` `infer`). 27 PMEmo songs have no
  static annotation in PMEmo, so they have no human label.
- **Duplicates.** 296 artist–title pairs appear in more than one source dataset (594 rows, flagged `in_multiple_datasets`).
- **Splits.** None, apart from Deezer's official train/validation/test split, carried in `deezer_split`.
- **Errors and noise.** The labels are model outputs and may be wrong. The reasons can contain invented facts, including
  invented lyrics.

## Collection
- **How.** For each song and method, one chat completion request through the OpenAI Batch API, given the title and artist
  from the source dataset's metadata. The prompts (`prompts/`) are the paper's, filled with the exact title and artist
  strings of the paper's run.
- **Model and settings** (`prompts/settings.json`): `gpt-4o-mini-2024-07-18`, temperature 1, `max_tokens` 1024; system
  prompt "You have knowledge in music emotion. Your responses are short and to the point."
- **Date.** December 2026. Answers of `None` were asked again with the same prompt; those still `None` were asked once with
  the `_infer` variant prompts. In 1.0.1 (2026-12-04), 32 AMG1608 songs whose titles AMG1608 had cut off at a comma
  were labeled again with the full title (`prompt_variant` `corrected_title`).
- **Relation to the paper.** The paper used GPT-3.5 (2024) with the same prompts. This release re-labels every song with
  `gpt-4o-mini` for better song coverage.
- **Lexicon scoring.** Words are looked up in Warriner et al. (2013) (`V.Mean.Sum`, `A.Mean.Sum`), following the paper.
  - `5words`: each word takes its Warriner value, or for a word missing from the norms the value of the WordNet synonym
    the paper's pipeline used for it, or is skipped. The per-word values are stored in `gpt_text.jsonl.gz`.
  - `longform`: stop words are dropped, each remaining word is mapped to its Warriner lemma, and the matches are averaged.
    `matched_words` lists the lemmas in alphabetical order.
- **Human subjects.** No new data were collected from people.

## Preprocessing
- Responses parsed as JSON.
- Rescaling uses fixed endpoints (see README). Human labels are joined to songs by source ID.
- Not released: the raw API responses.

## Uses
- **Intended.** Comparing LLM and human emotion labels; weak or auxiliary supervision for MER; studying how LLM knowledge of
  songs varies with popularity.
- **Not intended.** Treating the labels as ground truth; inferring listeners' emotions; any commercial use (CC BY-NC).
- **Risks.**
  - Popular, English-language songs are better known to the model, so label quality varies with popularity and language.
  - DEAM's royalty-free tracks are often unknown to the model: 804 of its paragraphs come from the `infer` prompt, and its
    labels agree least with the human labels.

## Distribution
- **License.** Data CC BY-NC 4.0, code MIT. The source datasets' labels keep their own terms and citations. The Warriner
  values are CC BY-NC-ND 3.0, with attribution.
- **OpenAI terms.** The outputs were generated with OpenAI's API; OpenAI's terms don't allow using them to train models
  that compete with OpenAI's.

## Maintenance
- Maintained by the Soundbendor Lab (Patrick J. Donnelly). Errata are recorded in the README.
- Version 1.0.1.
