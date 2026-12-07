# Polish-WSD-Dataset

# Polish WSD: train/test splits from the WSD Polish Datasets

Ready-to-use Polish word sense disambiguation (WSD) data, built from the seven manually
sense-annotated corpora of the CLARIN-PL **WSD Polish Datasets** (Janz et al., 2022).
All corpora are annotated against **plWordNet 4.5**, with links to Princeton WordNet 3.0 and BabelNet 4.0.

This repository reorganises the original release into:
- one clean file per corpus;
- a train/test split with repeated sentences removed;
- a table of all labelled words;
- a sense-centred file (each plWordNet sense with its example sentences).

Every labelled word has its exact character span in the sentence.

## Contents

```
corpora/        one file per corpus (sentences with at least one labelled word)
splits/
  train.jsonl   Składnica, WikiGLEX, EmoGLEX, Walenty, KPWr
  test.jsonl    KPWr-100, Sherlock
instances.tsv   one row per labelled word, with corpus, split and character span
senses.jsonl    one entry per plWordNet sense, with all its example sentences
manifest.csv    counts and licence per corpus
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

**`splits/*.jsonl`, `corpora/*.jsonl`:** one sentence per line.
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

## Licences

Each corpus keeps its original licence (see the table above and `manifest.csv`).
Składnica is GPL-3, and WikiGLEX and EmoGLEX are under the
[plWordNet licence](http://plwordnet.pwr.wroc.pl/wordnet/licence).
Check these before redistributing or using the data commercially.

## Citation

If you use this data, cite the original benchmark:

> Janz, A., Dziob, A., Oleksy, M., & Baran, J. (2022). A Unified Sense Inventory for Word Sense
> Disambiguation in Polish. *Computational Science – ICCS 2022*, LNCS 13351, pp. 682–689.
> https://doi.org/10.1007/978-3-031-08754-7_70

plus the papers of the individual corpora you use (listed in `SOURCES.md`).
