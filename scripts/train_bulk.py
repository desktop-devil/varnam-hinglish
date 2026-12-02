#!/usr/bin/env python3
"""Bulk-train varnam's Hindi learnings from the system hunspell dictionary.

This gives the engine a broad Hindi vocabulary so suggestions are useful out of
the box.  It reads /usr/share/hunspell/hi_IN.dic (apt package `hunspell-hi`),
generates MS-Indic-style roman patterns and feeds them to
`varnamcli -s hi -train-from-file`.

Re-running is safe: varnam upserts learned words.
"""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_varnam_train import variants  # noqa: E402

DIC = "/usr/share/hunspell/hi_IN.dic"
SCHEME_ID = os.environ.get("VARNAM_LANG", "hi")


def devanagari_words(dic_path):
    with open(dic_path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    words = []
    for line in lines[1:]:
        if not line.strip() or line.startswith("#"):
            continue
        word = line.split("/", 1)[0].strip()
        if word and any("\u0900" <= ch <= "\u097f" for ch in word):
            words.append(word)
    return words


def main():
    if not os.path.exists(DIC):
        print(f"{DIC} not found - install the 'hunspell-hi' package for bulk training.")
        return 1
    words = devanagari_words(DIC)
    seen = set()
    out = []
    for word in words:
        for pattern in variants(word):
            key = (pattern, word)
            if key in seen:
                continue
            seen.add(key)
            out.append(f"{pattern}\t{word}")

    fd, path = tempfile.mkstemp(suffix=".txt", prefix="varnam_hinglish_")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    print(f"bulk training {len(out)} patterns from {len(words)} words ...")
    try:
        return subprocess.run(
            ["varnamcli", "-s", SCHEME_ID, "-train-from-file", path]
        ).returncode
    finally:
        os.unlink(path)


if __name__ == "__main__":
    sys.exit(main())
