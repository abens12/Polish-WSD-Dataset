"""Build the plWordNet 4.5 sense inventory (with Polish definitions) for the Polish WSD data.

Usage:
    python build_splits.py                # first: the corpora, in ./data
    python build_senses.py                # then: data/senses/plwn45_senses.jsonl
    python build_senses.py --out my_dir   # if build_splits.py used another folder

For every lemma and part of speech labelled in the corpora, the output lists ALL its plWordNet 4.5
senses (not only the ones used in the corpora), so a WSD system can choose between them.

Steps:
    1. Download the plWordNet 4.5 database dump from CLARIN-PL (about 375 MB, once).
    2. Copy the three tables needed (lexical units, synsets, their links) into a small SQLite file.
    3. Collect the (lemma, part of speech) pairs of all labelled words in <out>/corpora/.
    4. Write one line per candidate sense, with its definition.

Sense labels follow the corpora: "zamek.2.n" = lemma "zamek", variant 2, noun. Labels are matched
without regard to case, because the corpora sometimes write proper nouns in lower case
("kalisz.1.n" for plWordNet's "Kalisz"); the corpus spelling is kept.

Definition: the lexical unit's own definition when it has one, otherwise its synset's definition.

Only the Python standard library is needed (Python 3.8+).
"""
import argparse, collections, glob, hashlib, io, json, re, sqlite3, zipfile
from pathlib import Path

from build_splits import download

PLWN_URL = ("https://clarin-pl.eu/server/api/core/bitstreams/handle/11321/834/"
            "wordnet_work_4_5_sanitized.zip?sequence=3&isAllowed=y")
PLWN_ZIP = "wordnet_work_4_5_sanitized.zip"
PLWN_MD5 = "d75595621de07aca4f457b56af1881cd"
PLWN_SQL = "wordnet_work_4_5.sql"
POS = {1: "v", 2: "n", 3: "r", 4: "a"}          # plWordNet's Polish parts of speech (5-8 are English)
TABLES = {"lexicalunit", "synset", "unitandsynset"}


# ---------------------------------------------------------------- MySQL dump -> SQLite

TOK = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|([^,()']+)|(\()|(\))|,", re.S)
UNESC = re.compile(r"\\(.)", re.S)
ESC = {"n": "\n", "t": "\t", "r": "\r", "0": "\0"}

def sql_rows(values):
    """Rows of a MySQL 'INSERT ... VALUES (..),(..);' statement."""
    row = None
    for m in TOK.finditer(values):
        q, null, raw, op, cl = m.groups()
        if op:
            row = []
        elif cl:
            yield row
            row = None
        elif row is None:
            continue
        elif q is not None:
            row.append(UNESC.sub(lambda x: ESC.get(x.group(1), x.group(1)), q))
        elif null:
            row.append(None)
        elif raw is not None:
            v = raw.strip()
            row.append(int(v) if v.lstrip("-").isdigit() else v)

def to_sqlite(zip_path, db_path):
    tmp = db_path.with_suffix(".part")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    cols, cur = {}, None
    with zipfile.ZipFile(zip_path) as z, z.open(PLWN_SQL) as f:
        for line in io.TextIOWrapper(f, encoding="utf-8", errors="replace"):
            if line.startswith("CREATE TABLE `"):
                cur = line.split("`")[1]
                cols[cur] = []
            elif cur in cols and line.startswith("  `"):
                cols[cur].append(line.split("`")[1])
            elif line.startswith("INSERT INTO `"):
                t = line.split("`")[1]
                if t not in TABLES:
                    continue
                n = len(cols[t])
                db.execute(f"create table if not exists {t} ({', '.join('`' + c + '`' for c in cols[t])})")
                body = line[line.index(" VALUES ") + 8:].rstrip().rstrip(";")
                db.executemany(f"insert into {t} values ({','.join('?' * n)})",
                               (r for r in sql_rows(body) if len(r) == n))
    db.execute("create index i_lu on lexicalunit(ID)")
    db.execute("create index i_us on unitandsynset(LEX_ID)")
    db.execute("create index i_sy on synset(ID)")
    db.commit()
    db.close()
    tmp.rename(db_path)


# ---------------------------------------------------------------- definitions

EMPTY = {"", "brak danych", "brak", "-"}
# style labels sometimes written where the definition should be ("##D: og."): not definitions
STYLE_LABELS = {"og", "przen", "pot", "książk", "daw", "środ", "specj", "wulg", "posp", "reg", "żart", "neutr"}

def clean(text):
    text = re.sub(r"\s+", " ", text or "").strip()
    bare = text.strip(" .;,").lower()
    return "" if bare in EMPTY or bare in STYLE_LABELS else text

def unit_definition(comment):
    """The first real '##D:' part of a lexical unit's comment ('' if none)."""
    for d in re.findall(r"##D:\s*(.*?)(?=\s*\[##|\s*\{##|\s*<##|\s*##|$)", comment or "", re.S):
        if clean(d):
            return clean(d)
    return ""

def key(lemma, variant, pos):
    """Case-insensitive sense key: ('zamek', 2, 'n')."""
    return lemma.lower().replace("_", " "), int(variant), pos


# ---------------------------------------------------------------- build

def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def build(out):
    raw, senses_dir = out / "raw", out / "senses"
    senses_dir.mkdir(parents=True, exist_ok=True)
    corpus_files = sorted(glob.glob(str(out / "corpora" / "*.jsonl")))
    if not corpus_files:
        raise SystemExit(f"no corpora in {out / 'corpora'}: run build_splits.py first")

    print("1. Download plWordNet 4.5")
    raw.mkdir(parents=True, exist_ok=True)
    zip_path = raw / PLWN_ZIP
    download(PLWN_URL, zip_path)
    if md5(zip_path) != PLWN_MD5:
        print(f"  warning: {PLWN_ZIP} differs from the file this script was tested with")

    print("2. Copy the tables needed into SQLite")
    db_path = raw / "plwordnet_4_5.sqlite"
    if not db_path.exists():
        to_sqlite(zip_path, db_path)
    db = sqlite3.connect(db_path)

    print("3. Lemmas labelled in the corpora")
    labels = {}                                           # sense key -> label as written in the corpora
    used = collections.Counter()
    for path in corpus_files:
        with open(path, encoding="utf-8") as f:
            for line in f:
                for x in json.loads(line)["instances"]:
                    lemma, variant, pos = x["sense"].rsplit(".", 2)
                    k = key(lemma, variant, pos)
                    labels.setdefault(k, x["sense"])
                    used[k] += 1
    lemmas = {(lem, pos) for lem, _, pos in labels}
    print(f"  {len(labels):,} senses used, {len(lemmas):,} lemmas")

    print("4. All plWordNet senses of these lemmas, with definitions")
    synset_def = {}
    for lex_id, d in db.execute("select u.LEX_ID, s.definition from unitandsynset u "
                                "join synset s on s.ID = u.SYN_ID"):
        synset_def[lex_id] = clean(d)
    entries = {}
    for lex_id, lemma, pos, variant, comment in db.execute(
            "select ID, lemma, pos, variant, comment from lexicalunit where pos in (1, 2, 3, 4)"):
        k = key(lemma, variant, POS[pos])
        if (k[0], k[2]) not in lemmas:
            continue
        ud, sd = unit_definition(comment), synset_def.get(lex_id, "")
        entries[k] = {
            "sense": labels.get(k, f"{lemma.replace(' ', '_')}.{variant}.{POS[pos]}"),
            "lemma": lemma, "pos": POS[pos], "variant": int(variant), "plwn_id": lex_id,
            "definition": ud or sd or None,
            "definition_source": "lexical unit" if ud else "synset" if sd else None,
            "in_corpora": used[k]}
    missing = [k for k in labels if k not in entries]
    for k in missing:                                     # used in the corpora but not in plWordNet 4.5
        entries[k] = {"sense": labels[k], "lemma": k[0], "pos": k[2], "variant": k[1], "plwn_id": None,
                      "definition": None, "definition_source": None, "in_corpora": used[k]}

    out_file = senses_dir / "plwn45_senses.jsonl"
    with open(out_file, "w", encoding="utf-8") as f:
        for e in sorted(entries.values(), key=lambda e: (e["lemma"].lower(), e["pos"], e["variant"])):
            f.write(json.dumps(e, ensure_ascii=False) + "\n")

    # summary
    es = list(entries.values())
    defined = lambda xs: sum(e["definition"] is not None for e in xs) / max(len(xs), 1)
    used_es = [e for e in es if e["in_corpora"]]
    tok = sum(e["in_corpora"] for e in used_es if e["definition"])
    print(f"  {len(es):,} candidate senses, {defined(es):.0%} with a definition")
    print(f"  {len(used_es):,} senses used in the corpora, {defined(used_es):.0%} with a definition "
          f"({tok / sum(used.values()):.0%} of labelled words)")
    print(f"  {len(missing):,} senses used in the corpora are not in plWordNet 4.5")
    print(f"\nDone: {out_file.resolve()}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default="data", help="folder written by build_splits.py (default: data)")
    build(Path(ap.parse_args().out))
