# Polish WSD: train/test splits from the WSD Polish Datasets

Ready-to-use Polish word sense disambiguation (WSD) data, built from the seven manually
sense-annotated corpora of the CLARIN-PL **WSD Polish Datasets** (Janz et al., 2022).
All corpora are annotated against **plWordNet 4.5**, with links to Princeton WordNet 3.0 and BabelNet 4.0.

This repository reorganises the original release into:
- one clean file per corpus;
- a train/test split with repeated sentences removed;
- a table of all labelled words;
- a sense-centred file (each plWordNet sense with its example sentences);
- a sense inventory: all plWordNet 4.5 senses of every labelled lemma, with their Polish definitions.

Every labelled word has its exact character span in the sentence.

## Quick start

There are two ways to get the data.

**1. Download the train/test splits (v1.2).** The
[latest release](https://github.com/abens12/Polish-WSD-Dataset/releases/latest) has
`polish-wsd-v1.2.zip`, with the train and test splits, the per-corpus files, the plWordNet 4.5 sense inventory
with definitions, their licences and `manifest.csv`.

**2. Or build everything yourself:**

```bash
python build_splits.py
```

This downloads the original corpora from Hugging Face (about 180 MB, once) and writes everything to `data/`.
It needs only Python 3.8+ and takes under a minute. `instances.tsv` and `senses.jsonl` are available only this way,
because they combine corpora under different licences (see [Licences](#licences)).

To also build the sense inventory with definitions (downloads plWordNet 4.5, about 375 MB, once):

```bash
python build_senses.py
```

Each split is a folder with one file per corpus, so that every file keeps a single licence.
Load a split by reading all its files:

```python
import glob, json

def load(split, folder="data/splits"):
    return [json.loads(line) for f in sorted(glob.glob(f"{folder}/{split}/*.jsonl"))
            for line in open(f, encoding="utf-8")]

train, test = load("train"), load("test")
```

## Contents

Repository:
```
build_splits.py   downloads the corpora and builds everything below
build_senses.py   downloads plWordNet 4.5 and builds senses/
SOURCES.md        papers and licences of the corpora
LICENSES/         full licence texts of the data, and which corpus uses which
CITATION.cff      how to cite
```

Output (`data/`):
```
raw/            original downloads, unchanged
corpora/        one file per corpus (sentences with at least one labelled word)
splits/         repeated sentences removed; one file per corpus
  train/        skladnica, wikiglex, emoglex, walenty, kpwr (.jsonl)
  test/         kpwr-100, sherlock (.jsonl)
instances.tsv   one row per labelled word, with corpus, split and character span
senses.jsonl    one entry per plWordNet sense, with all its example sentences
manifest.csv    counts and licence per corpus
checksums.txt   SHA-256 of the downloaded files
senses/
  plwn45_senses.jsonl   all plWordNet 4.5 senses of every labelled lemma, with definitions
```

## Statistics

| | Sentences | Labelled words | Distinct senses |
|---|---|---|---|
| Train | 39,420 | 160,630 | 32,074 |
| Test | 2,341 | 17,084 | 6,957 |
| **Total** | **41,761** | **177,714** | **33,817** |

| Corpus | Split | Text type | Sentences | Labelled words | Licence |
|---|---|---|---|---|---|
| Składnica | train | treebank sentences | 9,086 | 40,643 | GNU GPL 3 |
| WikiGLEX | train | Wikipedia | 2,328 | 21,045 | plWordNet licence |
| EmoGLEX | train | emotive vocabulary | 6,211 | 39,732 | plWordNet licence |
| Walenty | train | valence-dictionary examples | 12,965 | 46,227 | CC BY-SA 4.0 |
| KPWr | train | mixed genres (partly annotated) | 8,830 | 12,983 | CC BY-SA 4.0 |
| KPWr-100 | test | mixed genres (fully annotated) | 1,753 | 13,316 | CC BY-SA 4.0 |
| Sherlock | test | fiction | 588 | 3,768 | CC BY 4.0 |

- 2,402 test instances (14%) have a sense that never occurs in train.
- 13,780 labelled words are multi-word expressions (e.g. *starać się*).

## How the data was prepared

1. **Source:** the original files from Hugging Face,
   [`clarin-knext/wsd_polish_datasets`](https://huggingface.co/datasets/clarin-knext/wsd_polish_datasets).
2. **Unlabelled sentences:** sentences without any labelled word were removed.
3. **Character spans:** each labelled word or multi-word expression was located in the sentence text
   (start and end offsets). All 177,714 spans were found.
4. **Split:** the test set has only fully annotated corpora of different genres (KPWr-100, Sherlock),
   and all other corpora are used for training. **This split is ours.** The authors suggest
   GLEX + Składnica for training and the rest for testing, but that gives a test set of 43% of the data.
5. **Repeated sentences:** a sentence that appears more than once was kept only once. Test corpora were
   processed first, so the sentences KPWr-100 shares with KPWr (it is drawn from KPWr) stay in test
   and are removed from train.

## File formats

**`splits/<split>/*.jsonl`, `corpora/*.jsonl`:** one sentence per line.
```json
{"id": "sherlock.00121821.s0000", "corpus": "sherlock", "split": "test",
 "text": "Zatem to pani siostra o niego prosiła?",
 "tokens": [{"form": "Zatem", "lemma": "zatem", "pos": "conj", "ctag": "conj"}, ...],
 "instances": [{"id": "sherlock.00121821.s0000.t000", "token_indices": [2],
                "target": "pani", "target_span": [9, 13], "lemma": "pani", "pos": "noun",
                "multiword": false, "sense": "pani.3.n",
                "plwn_lex_id": "...", "plwn_syn_id": "...",
                "pwn_syn_id": "06341431-n", "bn_syn_id": "bn:00056181n",
                "mapping_relation": "synonymy"}]}
```

**`instances.tsv`:** the same labels, one row per labelled word:
`instance_id, sentence_id, corpus, split, lemma, pos, multiword, target, start, end, sense,
plwn_lex_id, plwn_syn_id, pwn_syn_id, bn_syn_id, mapping_relation, sentence`.

**`senses.jsonl`:** one plWordNet sense per line, with its lemma, part of speech, IDs, and
`examples` (sentence text, target span, corpus, split).

Sense labels look like `pani.3.n`: lemma *pani*, sense 3, noun.

**`senses/plwn45_senses.jsonl`:** one plWordNet 4.5 sense per line. For every lemma and part of speech
labelled in the corpora, *all* its senses are listed (also those never used in the corpora), so a system can
choose between them.
```json
{"sense": "zamek.2.n", "lemma": "zamek", "pos": "n", "variant": 2, "plwn_id": 11021,
 "definition": "mechanizm lub urządzenie do zamykania np. drzwi, szuflad, walizek.",
 "definition_source": "lexical unit", "in_corpora": 9}
```
`sense` matches the corpora's labels (matched without regard to case: the corpora write some proper nouns in
lower case, e.g. `kalisz.1.n`). `plwn_id` is the plWordNet lexical unit ID. `definition` is the unit's own
definition, or else its synset's, or `null` when plWordNet has none. `in_corpora` counts the labelled words with
this sense.

| | Candidate senses | With a definition |
|---|---|---|
| All senses of the labelled lemmas | 60,872 | 73% |
| Senses used in the corpora | 33,746 | 72% |

80% of train and 73% of test labelled words have a definition for their correct sense. 14 senses used in the
corpora (21 labelled words) are not in plWordNet 4.5; they are listed with `plwn_id: null`.

## Links to WordNet and BabelNet

The WordNet 3.0 and BabelNet IDs were added automatically by plWordNet's interlingual mapping. They are
**not always exact equivalents**. `mapping_relation` gives the link type:

| Relation | Share |
|---|---|
| synonymy | 52.6% |
| hypernymy | 32.1% |
| partial synonymy | 7.4% |
| none | 4.0% |
| hyponymy | 3.9% |

For cross-lingual evaluation, use only `synonymy` links or report the others separately.

## Data version

The statistics above were obtained from the Hugging Face files with these SHA-256 checksums.
After a build, compare them with `data/checksums.txt`. If they differ, the source data has changed.

```
44fd10cc417524aee9feec9544601f618ea2c3d8fdf335e82f8e485eb44be192  skladnica_sentences.jsonl
152e3a76f7ada65c4d6a02bba540ad8b17910345adaf1e07fc2c438475630043  wikiglex_sentences.jsonl
91cf8679547d3584173cd66c3be3206e4736eac03cb11a4c9e123a820b7be45a  emoglex_sentences.jsonl
a167708f8ff9b78cf43827f9a5dca9c0c142b780a5179393f7d8af4c42140ec0  walenty_sentences.jsonl
9b148963c3c5d32f31f2eb9f0d0a6e393d8a16e5113c66347625b696e539ca61  kpwr_sentences.jsonl
af4b67789cc5a44b26c86135166253046cdd0c0f76e2512022f2ee9153691c5f  kpwr-100_sentences.jsonl
0970150e8cdf62a82d52bbe646c1faffeaee9c28a5f8473d19ca6691fed2c3a8  sherlock_sentences.jsonl
```

## Licences

- **Code** (`build_splits.py`): MIT, see [`LICENSE`](LICENSE).
- **Data:** each corpus keeps its original licence. The full texts, and which corpus uses which, are in
  [`LICENSES/`](LICENSES/README.md):
  - Składnica: GNU GPL 3;
  - WikiGLEX, EmoGLEX: [plWordNet licence](LICENSES/plWordNet.txt);
  - Walenty, KPWr, KPWr-100: CC BY-SA 4.0;
  - Sherlock: CC BY 4.0.
- **Sense inventory** (`senses/plwn45_senses.jsonl`): definitions from plWordNet 4.5, under the
  [plWordNet licence](LICENSES/plWordNet.txt), redistributed with the permission of CLARIN-PL.
- **Release zip:** the splits, the corpora and the sense inventory, with one licence per file.
- **Combined files:** `instances.tsv` and `senses.jsonl` mix corpora whose licences cannot be merged into one
  (GPL-3 and CC BY-SA), so they are not distributed. Build them with `build_splits.py`.

Check these licences before redistributing or using the data commercially.

## Citation

If you use this data, cite the original benchmark:

> Janz, A., Dziob, A., Oleksy, M., & Baran, J. (2022). A Unified Sense Inventory for Word Sense
> Disambiguation in Polish. *Computational Science – ICCS 2022*, LNCS 13351, pp. 682–689.
> https://doi.org/10.1007/978-3-031-08754-7_70

plus the papers of the individual corpora you use (listed in `SOURCES.md`), and plWordNet if you use the
definitions (Maziarz et al., 2016; see `SOURCES.md`).
