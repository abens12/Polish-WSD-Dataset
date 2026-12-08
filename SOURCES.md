# Polish WSD gold data: sources

**Dataset:** WSD Polish Datasets (CLARIN-PL, Wrocław University of Science and Technology), https://huggingface.co/datasets/clarin-knext/wsd_polish_datasets

- Sense inventory: plWordNet 4.5 (http://plwordnet.pwr.wroc.pl/wordnet/). Links to Princeton WordNet 3.0 and BabelNet 4.0 were added automatically through plWordNet's interlingual mapping. Only `mapping_relation = synonymy` is an exact equivalent.
- Annotation: manual, "2+1" (two annotators plus an adjudicator), inter-annotator agreement > 0.6 PSA; professional linguists of CLARIN-PL; tools WordNet-Loom and Inforex. Tokenisation and tagging: MorphoDiTa. Multi-word expressions: Corpus2-MWE (only MWEs present in plWordNet).
- Full-text annotation in all corpora except KPWr (partial).
- Definitions (`senses/plwn45_senses.jsonl`): plWordNet 4.5 database dump `wordnet_work_4_5_sanitized.zip`, CLARIN-PL repository, http://hdl.handle.net/11321/834 (plWordNet licence; redistributed with CLARIN-PL's permission).
- Known limitations (dataset card): plWordNet may lack some senses; novel senses were not marked; some corpora are biased towards the most frequent senses.

## Licences
| corpus | licence |
|---|---|
| KPWr, KPWr-100, Walenty | CC BY-SA 4.0 |
| Sherlock | CC BY 4.0 |
| Składnica | GNU GPL 3 |
| WikiGLEX, EmoGLEX (GLEX) | plWordNet licence, http://plwordnet.pwr.wroc.pl/wordnet/licence |

## Papers to cite
- **Benchmark:** Janz, A., Dziob, A., Oleksy, M., & Baran, J. (2022). A Unified Sense Inventory for Word Sense Disambiguation in Polish. *Computational Science – ICCS 2022*, LNCS 13351, pp. 682–689. https://doi.org/10.1007/978-3-031-08754-7_70
- **KPWr-100, Składnica, SPEC (Sherlock):** Janz, A., Chlebus, J., Dziob, A., & Piasecki, M. (2020). Results of the PolEval 2020 Shared Task 3: Word Sense Disambiguation. *Proc. PolEval 2020 Workshop*, pp. 65–77.
- **KPWr:** Broda, B., Marcińczuk, M., Maziarz, M., Radziszewski, A., & Wardyński, A. (2012). KPWr: Towards a Free Corpus of Polish. *Proc. LREC 2012*.
- **Składnica (sense layer):** Hajnicz, E. (2014). Lexico-Semantic Annotation of Składnica Treebank by means of PLWN Lexical Units. *Proc. 7th Global WordNet Conference*, pp. 23–31. https://aclanthology.org/W14-0104/
- **Walenty (semantic layer):** Hajnicz, E., Andrzejczuk, A., & Bartosiak, T. (2016). Semantic Layer of the Valence Dictionary of Polish Walenty. *Proc. LREC 2016*, pp. 2625–2632.
- **GLEX / EmoGLEX:** Janz, A., Kocoń, J., Piasecki, M., & Zaśko-Zielińska, M. (2017). plWordNet as a basis for large emotive lexicons of Polish. *Proc. LTC 2017*, pp. 189–193.
- **plWordNet:** Maziarz, M., Piasecki, M., Rudnicka, E., Szpakowicz, S., & Kędzia, P. (2016). plWordNet 3.0 – a Comprehensive Lexical-Semantic Resource. *Proc. COLING 2016*, pp. 2259–2268. https://aclanthology.org/C16-1213/
- **plWordNet ↔ WordNet mapping:** Rudnicka, E., Witkowski, W., & Piasecki, M. (2021). A (Non)-Perfect Match: Mapping plWordNet onto PrincetonWordNet. *Proc. GWC 2021*, pp. 137–146. https://aclanthology.org/2021.gwc-1.16/

## Repeated sentences

Some sentences occur in more than one corpus, mainly because KPWr-100 is drawn from KPWr.
`build_splits.py` keeps each sentence once, processing the test corpora first, so shared sentences stay
in test. The number removed per corpus is in `manifest.csv` (`repeated_sentences_removed`).

