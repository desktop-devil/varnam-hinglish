#!/usr/bin/env python3
"""Sanity-check the installed varnam-hinglish setup.

Runs a list of roman inputs through varnamcli and compares the top suggestion.
Usage:  python3 tests/selftest.py
"""
import os
import subprocess
import sys

LANG_ID = os.environ.get("VARNAM_LANG", "hi")

# (input, expected top suggestion)
HINDI = [
    ("main", "मैं"), ("ji", "जी"), ("tha", "था"), ("kya", "क्या"),
    ("karna", "करना"), ("accha", "अच्छा"), ("nahin", "नहीं"), ("mein", "में"),
    ("ka", "का"), ("ki", "की"), ("ke", "के"), ("ne", "ने"), ("ko", "को"),
    ("se", "से"), ("hai", "है"), ("hain", "हैं"), ("aap", "आप"), ("tum", "तुम"),
    ("mujhe", "मुझे"), ("khana", "खाना"), ("pani", "पानी"), ("kitab", "किताब"),
    ("ghar", "घर"), ("bharat", "भारत"), ("hindi", "हिन्दी"),
    ("namaste", "नमस्ते"), ("dhanyavad", "धन्यवाद"), ("shukriya", "शुक्रिया"),
    ("bhai", "भाई"), ("dost", "दोस्त"), ("bahut", "बहुत"), ("kuch", "कुछ"),
    ("kaun", "कौन"), ("kahan", "कहाँ"), ("kaise", "कैसे"), ("tamatar", "टमाटर"),
    ("sath", "साथ"), ("baat", "बात"), ("aur", "और"), ("lekin", "लेकिन"),
    ("phir", "फिर"), ("abhi", "अभी"), ("sarkar", "सरकार"), ("paisa", "पैसा"),
]

ENGLISH = [
    ("can", "केन"), ("of", "ऑफ़"), ("cola", "कोला"), ("computer", "कंप्यूटर"),
    ("phone", "फ़ोन"), ("car", "कार"), ("cash", "कैश"), ("chat", "चैट"),
    ("data", "डेटा"), ("tea", "टी"), ("bank", "बैंक"), ("camera", "कैमरा"),
    ("mobile", "मोबाइल"), ("market", "मार्केट"), ("manager", "मैनेजर"),
    ("card", "कार्ड"), ("teacher", "टीचर"), ("office", "ऑफ़िस"),
]

# Words deliberately left as Hindi to avoid breaking Hindi typing.
AMBIGUOUS = [("tab", "तब"), ("bad", "बाद"), ("hat", "हट"), ("door", "दूर"),
             ("nice", "नीचे")]


def top_suggestion(word):
    try:
        out = subprocess.run(["varnamcli", "-s", LANG_ID, word],
                             capture_output=True, text=True, timeout=15).stdout
    except FileNotFoundError:
        sys.exit("varnamcli not found in PATH")
    line = out.splitlines()[0] if out.splitlines() else ""
    return line.split(" ")[0] if line else ""


def run(label, cases):
    failed = []
    for word, expected in cases:
        got = top_suggestion(word)
        if got != expected:
            failed.append((word, expected, got))
    total = len(cases)
    print(f"{label}: {total - len(failed)}/{total} ok")
    for word, expected, got in failed:
        print(f"  {word:10} want={expected:10} got={got}")
    return failed


def main():
    failures = []
    failures += run("Hindi", HINDI)
    failures += run("English", ENGLISH)
    failures += run("Hindi-preserving (ambiguous)", AMBIGUOUS)
    if failures:
        print(f"\n{len(failures)} check(s) failed.")
        return 1
    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
