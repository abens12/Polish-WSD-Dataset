"""Build the Polish WSD train/test splits from the CLARIN-PL WSD Polish Datasets.

Usage:
    python build_splits.py                # writes everything to ./data
    python build_splits.py --out my_dir   # another output folder

Steps:
    1. Download the 7 original corpora from Hugging Face (once; skipped if already there).
    2. Keep only sentences with at least one labelled word, and find each labelled word's character span.
    3. Split: KPWr-100 and Sherlock are test, all other corpora are train.
    4. Remove repeated sentences (test first, so sentences shared by KPWr-100 and KPWr stay in test).
    5. Write corpora/, splits/train/ and splits/test/ (one file per corpus, so each file keeps a single
       licence), instances.tsv, senses.jsonl, manifest.csv and checksums.txt.

Only the Python standard library is needed (Python 3.8+).
"""
import argparse, csv, hashlib, json, re, shutil, time, urllib.request
from collections import Counter
from pathlib import Path

HF_BASE = "https://huggingface.co/datasets/clarin-knext/wsd_polish_datasets/resolve/main/data"

CORPORA = {   # name: (split, licence)
    "skladnica": ("train", "GNU GPL 3"),
    "wikiglex":  ("train", "plWordNet licence"),
    "emoglex":   ("train", "plWordNet licence"),
    "walenty":   ("train", "CC BY-SA 4.0"),
    "kpwr":      ("train", "CC BY-SA 4.0"),
    "kpwr-100":  ("test",  "CC BY-SA 4.0"),
    "sherlock":  ("test",  "CC BY 4.0"),
}
SPLITS = ["train", "test"]


# ---------------------------------------------------------------- download

def download(url, dest, retries=2):
    """Download url to dest, unless dest already exists."""
    if dest.exists() and dest.stat().st_size > 0:
        print(f"  already here  {dest.name}")
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "polish-wsd-build/1.0"})
            with urllib.request.urlopen(req, timeout=600) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f, length=1 << 20)
            tmp.rename(dest)
            print(f"  downloaded    {dest.name} ({dest.stat().st_size / 1e6:.1f} MB)")
            return
        except Exception as e:
            tmp.unlink(missing_ok=True)
            if attempt == retries:
                raise IOError(f"could not download {url}: {e}")
            time.sleep(3)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- reading

def char_spans(text, forms):
    """Start and end of each token in the sentence text (None if a token is not found)."""
    spans, pos = [], 0
    for f in forms:
        k = text.find(f, pos)
        if k < 0:
            spans.append(None)
            continue
        spans.append((k, k + len(f)))
        pos = k + len(f)
    return spans

def read_corpus(raw_dir, name):
    """One record per labelled sentence, with each labelled word's token positions and character span."""
    split = CORPORA[name][0]
    with open(raw_dir / f"{name}_sentences.jsonl", encoding="utf-8") as f:
        for d_i, line in enumerate(f):
            doc = json.loads(line)
            for s_i, s in enumerate(doc["sentences"]):
                sid = f"{name}.{doc.get('context_file', d_i)}.s{s_i:04d}"
                toks = [{"form": t["orth"], "lemma": t["lemma"], "pos": t["pos"], "ctag": t["ctag"]}
                        for t in s["tokens"]]
                spans = char_spans(s["text"], [t["form"] for t in toks])
                phrases = {p["head"]: p for p in s.get("phrases", [])}
                insts = []
                for n, a in enumerate(s["wsd"]):
                    i = a["index"]
                    ph = phrases.get(i)
                    is_mwe = ph is not None and ph["lemma"].replace(" ", "_") in a["pl_sense"].replace(" ", "_")
                    idx = [j for j in (ph["indices"] if is_mwe else [i]) if j < len(toks)]
                    sp = [spans[j] for j in idx]
                    span = [sp[0][0], sp[-1][1]] if sp and None not in sp else None
                    insts.append({
                        "id": f"{sid}.t{n:03d}", "token_indices": idx,
                        "target": s["text"][span[0]:span[1]] if span else " ".join(toks[j]["form"] for j in idx),
                        "target_span": span,
                        "lemma": ph["lemma"] if is_mwe else (toks[i]["lemma"] if i < len(toks) else None),
                        "pos": toks[i]["pos"] if i < len(toks) else None,
                        "multiword": bool(is_mwe),
                        "sense": a["pl_sense"],
                        "plwn_lex_id": a.get("plWN_lex_id"), "plwn_syn_id": a.get("plWN_syn_id"),
                        "pwn_syn_id": a.get("PWN_syn_id"), "bn_syn_id": a.get("bn_syn_id"),
                        "mapping_relation": a.get("mapping_relation")})
                if not insts:                       # sentence without any labelled word: skip
                    continue
                yield {"id": sid, "corpus": name, "split": split, "source_file": doc.get("context_file"),
                       "text": s["text"], "tokens": toks, "instances": insts}

def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def same_text(text):
    """Two sentences are the same if their text is the same (case and spacing ignored)."""
    return re.sub(r"\s+", " ", text).strip().lower()


# ---------------------------------------------------------------- build

def build(out):
    raw = out / "raw"
    for d in [raw, out / "corpora"] + [out / "splits" / s for s in SPLITS]:
        d.mkdir(parents=True, exist_ok=True)

    print("1. Download")
    for name in CORPORA:
        download(f"{HF_BASE}/{name}_sentences.jsonl", raw / f"{name}_sentences.jsonl")
    with open(out / "checksums.txt", "w", encoding="utf-8") as f:
        for name in CORPORA:
            f.write(f"{sha256(raw / f'{name}_sentences.jsonl')}  raw/{name}_sentences.jsonl\n")

    print("2. Corpora (only sentences with labelled words)")
    data = {}
    for name in CORPORA:
        data[name] = list(read_corpus(raw, name))
        write_jsonl(out / "corpora" / f"{name}.jsonl", data[name])
        print(f"  {name:<10} {len(data[name]):>7,} sentences")

    print("3. Splits (repeated sentences removed, test first)")
    seen, split_data, removed = set(), {s: [] for s in SPLITS}, Counter()
    for split in ["test", "train"]:
        for name in [n for n, (sp, _) in CORPORA.items() if sp == split]:
            for r in data[name]:
                k = same_text(r["text"])
                if k in seen:
                    removed[name] += 1
                    continue
                seen.add(k)
                split_data[split].append(r)
    # one file per corpus inside each split, so every file keeps a single licence
    for split in SPLITS:
        for name in [n for n, (sp, _) in CORPORA.items() if sp == split]:
            write_jsonl(out / "splits" / split / f"{name}.jsonl",
                        [r for r in split_data[split] if r["corpus"] == name])

    # instances.tsv: every labelled word of the splits, one row each
    cols = ["instance_id", "sentence_id", "corpus", "split", "lemma", "pos", "multiword", "target", "start", "end",
            "sense", "plwn_lex_id", "plwn_syn_id", "pwn_syn_id", "bn_syn_id", "mapping_relation", "sentence"]
    with open(out / "instances.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for split in SPLITS:
            for r in split_data[split]:
                for x in r["instances"]:
                    start, end = x["target_span"] or ("", "")
                    w.writerow([x["id"], r["id"], r["corpus"], split, x["lemma"], x["pos"], x["multiword"],
                                x["target"], start, end, x["sense"], x["plwn_lex_id"], x["plwn_syn_id"],
                                x["pwn_syn_id"], x["bn_syn_id"], x["mapping_relation"], r["text"]])

    # senses.jsonl: one entry per plWordNet sense, with all its example sentences
    # lemma and part of speech come from the sense label: "zamek.2.n" -> "zamek", "n"
    senses = {}
    for split in SPLITS:
        for r in split_data[split]:
            for x in r["instances"]:
                lemma, _, pos = x["sense"].rsplit(".", 2)
                s = senses.setdefault(x["sense"], {
                    "sense": x["sense"], "lemma": lemma.replace("_", " "), "pos": pos, "multiword": x["multiword"],
                    "plwn_lex_id": x["plwn_lex_id"], "plwn_syn_id": x["plwn_syn_id"],
                    "pwn_syn_id": x["pwn_syn_id"], "bn_syn_id": x["bn_syn_id"],
                    "mapping_relation": x["mapping_relation"], "examples": []})
                s["examples"].append({"text": r["text"], "target": x["target_span"], "corpus": r["corpus"],
                                      "split": split, "instance_id": x["id"]})
    write_jsonl(out / "senses.jsonl", sorted(senses.values(), key=lambda s: (s["lemma"], s["sense"])))

    # manifest.csv: counts and licence per corpus
    manifest = []
    for name, (split, licence) in CORPORA.items():
        kept = [r for r in split_data[split] if r["corpus"] == name]
        manifest.append({"corpus": name, "split": split, "licence": licence,
                         "sentences": len(data[name]), "repeated_sentences_removed": removed[name],
                         "sentences_in_split": len(kept),
                         "labelled_words_in_split": sum(len(r["instances"]) for r in kept)})
    with open(out / "manifest.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0]))
        w.writeheader()
        w.writerows(manifest)

    # summary
    n_inst = lambda rs: sum(len(r["instances"]) for r in rs)
    for split in SPLITS:
        print(f"  {split:<6} {len(split_data[split]):>7,} sentences  {n_inst(split_data[split]):>7,} labelled words")
    print("  repeated sentences removed: " + ", ".join(f"{n} {v:,}" for n, v in removed.items()))
    no_span = sum(x["target_span"] is None for rs in split_data.values() for r in rs for x in r["instances"])
    print(f"  {len(senses):,} plWordNet senses; {no_span:,} labelled words without a character span")
    print(f"\nDone: {out.resolve()}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="data", help="output folder (default: data)")
    build(Path(ap.parse_args().out))
