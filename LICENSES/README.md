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

## Sense inventory (definitions)

| Licence file | Source | Data file |
|---|---|---|
| [`plWordNet.txt`](plWordNet.txt) | plWordNet 4.5 | `senses/plwn45_senses.jsonl` |

`senses/plwn45_senses.jsonl` contains the Polish definitions of plWordNet 4.5 senses
(CLARIN-PL repository, handle 11321/834). plWordNet 4.5 is under the plWordNet licence, on the same terms as
plWordNet 4.2, whose text is in [`plWordNet.txt`](plWordNet.txt). CLARIN-PL confirmed this and gave permission to
redistribute the definitions in December 2026, on condition that the full licence and copyright notice are
included and that plWordNet and CLARIN-PL are credited.

**Credit:** plWordNet, © Wrocław University of Science and Technology (formerly Wrocław University of Technology),
distributed by CLARIN-PL.

## Modification notice

All data files in this repository's releases are **modified versions** of the original corpora
(Hugging Face, `clarin-knext/wsd_polish_datasets`, downloaded 2026-12-07).
They were modified by Abess Benissmail in December 2026 (release v1.0 on 2026-12-07, v1.1 on 2026-12-07) as follows:

- sentences without any labelled word were removed;
- the format was simplified;
- each labelled word's character span was added;
- in `splits/`, sentences repeated across corpora were kept only once.

The sense labels themselves are unchanged. Each modified file is distributed under the same licence as the
corpus it comes from.

**Credit:** CLARIN-PL, Wrocław University of Science and Technology, and the authors listed in
[`../SOURCES.md`](../SOURCES.md).

## Licences of the source texts

The licences above are the ones CLARIN-PL gives for each annotated corpus. Some corpora are built from texts
published elsewhere, which may have licences of their own. For example, WikiGLEX contains sentences from Polish
Wikipedia, whose text is normally under CC BY-SA. The licence labels here repeat CLARIN-PL's exactly. If you reuse
the sentences outside this dataset, also check the licence of their original source.

The combined files that `build_splits.py` creates (`instances.tsv`, `senses.jsonl`) mix corpora under
different licences. They are therefore not distributed here: build them locally, and follow each corpus's licence
when you use them.
