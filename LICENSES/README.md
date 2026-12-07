# Licences of the data

The code in this repository (`build_splits.py`) is under the MIT licence (see [`../LICENSE`](../LICENSE)).

The data keeps the licence of the corpus it comes from. Each file below covers the corpora listed next to it.

A corpus has the same file name in `corpora/` and in `splits/train/` or `splits/test/`.

| Licence file | Corpora | Data files (in `corpora/` and `splits/<split>/`) |
|---|---|---|
| [`GPL-3.0.txt`](GPL-3.0.txt) | Składnica | `skladnica.jsonl` |
| [`plWordNet.txt`](plWordNet.txt) | WikiGLEX, EmoGLEX | `wikiglex.jsonl`, `emoglex.jsonl` |
| [`CC-BY-SA-4.0.txt`](CC-BY-SA-4.0.txt) | Walenty, KPWr, KPWr-100 | `walenty.jsonl`, `kpwr.jsonl`, `kpwr-100.jsonl` |
| [`CC-BY-4.0.txt`](CC-BY-4.0.txt) | Sherlock | `sherlock.jsonl` |

All corpora are annotated against plWordNet 4.5, which is under the plWordNet licence.

**Changes made to the original data** (Hugging Face, `clarin-knext/wsd_polish_datasets`):
sentences without any labelled word were removed, the format was simplified, and each labelled word's
character span was added. In `splits/`, sentences repeated across corpora were also kept only once.
The sense labels themselves are unchanged.

**Credit:** CLARIN-PL, Wrocław University of Science and Technology, and the authors listed in
[`../SOURCES.md`](../SOURCES.md).

The combined files that `build_splits.py` creates (`instances.tsv`, `senses.jsonl`) mix corpora under
different licences. They are therefore not distributed here: build them locally, and follow each corpus's licence
when you use them.
