#!/usr/bin/env python3
"""Apply the varnam-hinglish dictionaries to the varnam scheme and/or learnings DBs.

The scheme DB holds whole-word (type-4) tokens that the tokenizer emits directly;
the learnings DB holds weighted word/pattern pairs used for ranking and for
English loanwords.  Both operations are idempotent: our own rows are tagged and
replaced on every run, so this script is also the "upgrade" path after editing
data/*.tsv.
"""
import argparse
import os
import sqlite3
import time

HI_TAG = "hinglish-hi"
EN_TAG = "hinglish-en"
HI_BOOST = 1_000_000   # curated Hindi words outrank everything else
EN_BOOST = 500_000     # English loanwords outrank the bulk Hindi corpus
DEFAULT_SCHEME = "/usr/local/share/varnam/schemes/hi.vst"
DEFAULT_LEARNINGS = os.path.join(
    os.path.expanduser("~"), ".local/share/varnam/learnings/hi.vst.learnings"
)


def repo_root():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_tsv(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            pattern, _, word = line.partition("\t")
            pattern, word = pattern.strip(), word.strip()
            if pattern and word:
                rows.append((pattern, word))
    return rows


def load_blocklist(path):
    blocked = set()
    if not os.path.exists(path):
        return blocked
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.split("#", 1)[0].strip()
            if line:
                blocked.add(line)
    return blocked


def load_dictionaries(root=None):
    """Return (hindi, english) lists of (pattern, word), de-duplicated.

    Hindi takes precedence when the same pattern exists in both files.
    """
    root = root or repo_root()
    data = os.path.join(root, "data")
    hindi = load_tsv(os.path.join(data, "hindi_curated.tsv"))
    blocked = load_blocklist(os.path.join(data, "english_blocklist.txt"))
    english = [(p, w) for p, w in load_tsv(os.path.join(data, "english_words.tsv"))
               if p not in blocked]

    merged = {}
    for pattern, word in hindi:
        merged[pattern] = (HI_TAG, word)
    for pattern, word in english:
        merged.setdefault(pattern, (EN_TAG, word))
    return merged


def patch_scheme(scheme_path):
    rows = load_dictionaries()
    con = sqlite3.connect(scheme_path)
    cur = con.cursor()
    cur.execute("DELETE FROM symbols WHERE tag IN (?, ?)", (HI_TAG, EN_TAG))
    for pattern, (tag, word) in rows.items():
        cur.execute(
            "INSERT INTO symbols (type, pattern, value1, value2, value3, tag,"
            " match_type, priority, accept_condition, flags, weight)"
            " VALUES (4, ?, ?, '', '', ?, 1, 5, 0, 0, 1000)",
            (pattern, word, tag),
        )
    con.commit()
    hi = sum(1 for v in rows.values() if v[0] == HI_TAG)
    en = len(rows) - hi
    print(f"scheme: wrote {len(rows)} whole-word tokens ({hi} Hindi, {en} English)")


def patch_learnings(learn_path):
    rows = load_dictionaries()
    os.makedirs(os.path.dirname(learn_path), exist_ok=True)
    con = sqlite3.connect(learn_path)
    cur = con.cursor()
    now = int(time.time())
    stats = {"added": 0, "bumped": 0, "patterns": 0}

    def ensure(word, weight):
        row = cur.execute("SELECT id, weight FROM words WHERE word=?", (word,)).fetchone()
        if row:
            if weight > (row[1] or 0):
                cur.execute("UPDATE words SET weight=? WHERE id=?", (weight, row[0]))
            stats["bumped"] += 1
            return row[0]
        cur.execute("INSERT INTO words(word, weight, learned_on) VALUES(?, ?, ?)",
                    (word, weight, now))
        stats["added"] += 1
        return cur.lastrowid

    for pattern, (tag, word) in rows.items():
        wid = ensure(word, HI_BOOST if tag == HI_TAG else EN_BOOST)
        exists = cur.execute(
            "SELECT 1 FROM patterns WHERE pattern=? AND word_id=?", (pattern, wid)
        ).fetchone()
        if not exists:
            cur.execute("INSERT OR IGNORE INTO patterns(pattern, word_id) VALUES(?, ?)",
                        (pattern, wid))
            stats["patterns"] += 1
    con.commit()
    print(f"learnings: words added={stats['added']} bumped={stats['bumped']} "
          f"patterns added={stats['patterns']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("what", choices=["scheme", "learnings", "all"])
    ap.add_argument("--scheme", default=DEFAULT_SCHEME)
    ap.add_argument("--learnings", default=DEFAULT_LEARNINGS)
    args = ap.parse_args()
    if args.what in ("scheme", "all"):
        patch_scheme(args.scheme)
    if args.what in ("learnings", "all"):
        patch_learnings(args.learnings)


if __name__ == "__main__":
    main()
