#!/usr/bin/env python3
"""Generate varnam training file (pattern<TAB>word) for Hindi, MS Indic style."""

CONS = {
    'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'ng',
    'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'n',
    'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n',
    'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
    'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm',
    'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v',
    'श': 'sh', 'ष': 'sh', 'स': 's', 'ह': 'h',
}
CONS_ALT = {'छ': 'ch', 'व': 'w', 'श': 's', 'ष': 'sh', 'ङ': 'n', 'ञ': 'n'}
CONS_ALT2 = {'च': 'c', 'छ': 'ch', 'व': 'v'}
MULTI = {'क्ष': 'ksh', 'त्र': 'tr', 'ज्ञ': 'gy', 'श्र': 'shr', 'क़': 'q',
         'ख़': 'kh', 'ग़': 'g', 'ज़': 'z', 'ड़': 'r', 'ढ़': 'rh',
         'फ़': 'f', 'य़': 'y'}
MULTI_ALT = {'क्ष': 'ksh', 'त्र': 'tr', 'ज्ञ': 'gy', 'श्र': 'shr'}

SHORT_SIGN = {'ा': 'a', 'ि': 'i', 'ी': 'i', 'ु': 'u', 'ू': 'u',
              'ृ': 'ri', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au'}
LONG_SIGN = {'ा': 'aa', 'ि': 'i', 'ी': 'ii', 'ु': 'u', 'ू': 'uu',
             'ृ': 'ri', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au'}
SHORT_VOW = {'अ': 'a', 'आ': 'a', 'इ': 'i', 'ई': 'i', 'उ': 'u', 'ऊ': 'u',
             'ऋ': 'ri', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au'}
LONG_VOW = {'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ii', 'उ': 'u', 'ऊ': 'uu',
            'ऋ': 'ri', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au'}
ANUS = {'ं': 'n', 'ँ': 'n', 'ः': 'h'}
HALANT = '्'


def units(word, style=0):
    """Tokenize into ('C', base, vowel) / ('V', vowel) / ('M', modifier)."""
    cmap = dict(CONS)
    if style == 1:
        cmap.update(CONS_ALT)
    elif style == 2:
        cmap.update(CONS_ALT2)
    mmap = dict(MULTI)
    if style == 1:
        mmap.update(MULTI_ALT)
    ssign = SHORT_SIGN
    lsign = LONG_SIGN

    out = []
    i = 0
    n = len(word)
    while i < n:
        ch = word[i]
        if i + 1 < n and word[i:i+2] in mmap:
            base = mmap[word[i:i+2]]
            i += 2
            # following vowel sign?
            if i < n and word[i] == HALANT:
                out.append(('C', base, ''))
                i += 1
            elif i < n and word[i] in ssign:
                out.append(('C', base, ssign[word[i]]))
                i += 1
            else:
                out.append(('C', base, 'a'))
            continue
        if ch in cmap:
            base = cmap[ch]
            if i + 1 < n and word[i+1] == HALANT:
                out.append(('C', base, ''))
                i += 2
            elif i + 1 < n and word[i+1] in ssign:
                out.append(('C', base, ssign[word[i+1]]))
                i += 2
            else:
                out.append(('C', base, 'a'))
                i += 1
            continue
        if ch in SHORT_VOW:
            out.append(('V', SHORT_VOW[ch]))
            i += 1
            continue
        if ch in ANUS:
            out.append(('M', ANUS[ch]))
            i += 1
            continue
        # unknown (nukta combos, ZWJ, etc.)
        out.append(('M', ''))
        i += 1
    return out


def render(us, long_vowels=False):
    parts = []
    for u in us:
        if u[0] == 'C':
            parts.append(u[1] + u[2])
        elif u[0] == 'V':
            parts.append(u[1])
        else:
            parts.append(u[1])
    return ''.join(parts)


def add_style(pats, base):
    pats.add(render(base))
    # drop final inherent 'a'
    if base and base[-1][0] == 'C' and base[-1][2] == 'a':
        alt = list(base)
        alt[-1] = ('C', alt[-1][1], '')
        pats.add(render(alt))

def variants(word):
    pats = set()
    for style in (0, 1, 2):
        add_style(pats, units(word, style=style))
    clean = set()
    for p in pats:
        p = p.strip()
        if p and p.isascii():
            clean.add(p)
    return clean


def main():
    with open('/usr/share/hunspell/hi_IN.dic', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    words = [l.strip().split('/')[0] for l in lines[1:]
             if l.strip() and not l.startswith('#')]
    words = [w for w in words if w and any('\u0900' <= c <= '\u097f' for c in w)]

    lines_out = []
    seen = set()
    for w in words:
        for p in variants(w):
            key = (p, w)
            if key in seen:
                continue
            seen.add(key)
            lines_out.append(f"{p}\t{w}")

    with open('/tmp/varnam_train.txt', 'w', encoding='utf-8') as f:
        for l in lines_out:
            f.write(l + '\n')
    print(f"words={len(words)} patterns={len(lines_out)}")
    # sample
    for w in ['भारत', 'टमाटर', 'नमस्ते', 'किताब', 'घर', 'पानी', 'हिन्दी',
              'मैं', 'क्या', 'अच्छा', 'कृष्ण', 'धन्यवाद', 'शुक्रिया', 'करना']:
        print(w, '->', sorted(variants(w)))


if __name__ == '__main__':
    main()
