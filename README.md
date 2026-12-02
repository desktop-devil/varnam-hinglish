# varnam-hinglish

**MS-Indic-Keyboard-style Hindi phonetic typing on Linux — plus Hinglish English loanwords.**

Type roman text and get Devanagari, the way the popular *MS Indic / Google Input*
phonetic keyboards work, but built on the free [varnam](https://varnamproject.com)
IBus input method. It also transliterates common English words into Devanagari
loanwords, so a Hinglish sentence types naturally:

```
mere paas cola ka can hai   ->   मेरे पास कोला का केन है
```

| You type | You get | | You type | You get |
|----------|---------|-|----------|---------|
| `bharat` | भारत | | `can` | केन |
| `tamatar` | टमाटर | | `of` | ऑफ़ |
| `kya` | क्या | | `cola` | कोला |
| `accha` | अच्छा | | `computer` | कंप्यूटर |
| `namaste` | नमस्ते | | `phone` | फ़ोन |
| `dhanyavad` | धन्यवाद | | `car` | कार |
| `mujhe` | मुझे | | `camera` | कैमरा |
| `kaise` | कैसे | | `manager` | मैनेजर |

A few short English words are deliberately **left in Hindi** because they clash
with common Hindi words (`tab`→तब, `bad`→बाद, `hat`→हट, `door`→दूर, `nice`→नीचे).

## Why this exists

A stock `varnam-hi` install has no idea about most English words and mis-ranks many
common Hindi words (`can` → `cन`, `of` → `ओफ़`). This project fixes that with three
layers on top of the stock engine:

1. **Bulk Hindi vocabulary** trained from the system `hi_IN` hunspell dictionary.
2. **A curated Hindi dictionary** of the most common words, given top ranking
   (so `main`→मैं, `kya`→क्या, `hai`→है always win).
3. **An English loanword layer** (~300 common English words → their usual
   Devanagari spellings), implemented the way varnam intends (`patterns` =
   English words; see the [govarnam README](https://github.com/varnamproject/govarnam)).

## Requirements

- A Debian/Ubuntu-based desktop with **IBus** (tested on Linux Mint 22.3 / Ubuntu 24.04).
- **varnam** installed: the GoVarnam library + CLI, the Hindi scheme, and the IBus engine.
- `python3`, and `hunspell-hi` for the bulk vocabulary (recommended).
- Cinnamon users get the input-source wiring for free; other desktops can enable
  *Varnam (Hindi)* manually in their IBus settings.

Install the base pieces first if you do not have them:

```bash
# 1. GoVarnam (library + CLI) — official quick installer
bash <(curl -s https://raw.githubusercontent.com/varnamproject/govarnam/master/quick-installer.sh)

# 2. Hindi language support
#    https://github.com/varnamproject/schemes/releases   (grab hi.vst)

# 3. IBus engine
#    https://github.com/varnamproject/govarnam-ibus/releases
```

## Install

```bash
git clone https://github.com/<you>/varnam-hinglish
cd varnam-hinglish
./install.sh
```

The installer backs up your original scheme/learnings under
`~/.varnam-hinglish-backup/`, trains the bulk vocabulary, applies both
dictionaries, wires up the Cinnamon input sources and restarts IBus.

Switch between English and Hindi with **Super+Space** (or **Alt+Shift**).

Skip the bulk step (faster, smaller vocabulary):

```bash
./install.sh --no-bulk
```

## Customise / upgrade

All vocabulary lives in plain TSV files — edit, then re-run the installer:

- `data/hindi_curated.tsv` — `pattern<TAB>devanagari`, highest priority.
- `data/english_words.tsv` — `english<TAB>devanagari` loanwords.
- `data/english_blocklist.txt` — English words to leave as Hindi.

```bash
# after editing the TSVs
./install.sh --no-bulk        # reapplies the dictionaries, keeps bulk training
```

Verify everything from the command line:

```bash
python3 tests/selftest.py
varnamcli -s hi bharat        # -> भारत
```

## How it works

varnam reads two SQLite databases:

- the **scheme** `hi.vst` — a symbol table; we add whole-word `type=4` tokens that
  the tokenizer emits directly (this is what makes `college`→कॉलेज work).
- the **learnings** DB (`~/.local/share/varnam/learnings/hi.vst.learnings`) —
  weighted `words`/`patterns`. Curated Hindi words get weight `1,000,000`;
  English loanwords `500,000`; the bulk corpus stays small. Higher weight wins.

Our rows are tagged (`hinglish-hi` / `hinglish-en`) and replaced on every run, so
the installer is idempotent and safe to re-run.

## Uninstall

```bash
./uninstall.sh
```

Restores the original scheme and learnings from `~/.varnam-hinglish-backup/`.

## Credits & license

Built on top of [varnamproject](https://github.com/varnamproject)
(GoVarnam, schemes, govarnam-ibus). This repository's own scripts and data are
released under the MIT License — see [LICENSE](LICENSE).
