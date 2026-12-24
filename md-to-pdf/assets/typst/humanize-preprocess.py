#!/usr/bin/env python3
"""humanize-preprocess.py — Strip AI writing tells from markdown before PDF conversion.

Based on blader/humanizer (MIT) — Wikipedia's "Signs of AI writing."
Applies the most common structural tells as a deterministic pre-processor,
so the resulting PDF reads like a person wrote it.

Usage:
    python3 humanize-preprocess.py input.md [output.md]

Called by md2pdf.sh with --humanize flag.
"""

import re
import sys
from pathlib import Path

# ── AI vocabulary — words models overuse ──────────────────────────
AI_WORDS = {
    "delve", "robust", "leverage", "seamless", "empower", "enhance",
    "garner", "showcase", "tapestry", "testament", "pivotal", "crucial",
    "underscore", "bolster", "intricate", "meticulous", "vibrant",
    "profound", "groundbreaking", "breathtaking", "stunning",
    "rich", "diverse", "fostering", "cultivating", "underscoring",
    "highlighting", "emphasizing", "ensuring", "reflecting",
    "align with", "deep dive", "key", "landscape", "quietly",
}

# ── AI phrases — multi-word tells ────────────────────────────────
AI_PHRASES = [
    r'\bnot\s+just\s+\w+\s+but\s+\w+',          # not X but Y
    r'\bnot\s+only\s+\w+\s+but\s+\w+',           # not only X but Y
    r"\bit's\s+not\s+\w+\s+it's\s+\w+",          # it's not X, it's Y
    r'\bthe\s+real\s+question\s+is\b',            # "the real question is"
    r'\bat\s+its\s+core\b',                       # "at its core"
    r'\bwhat\s+really\s+matters\b',               # "what really matters"
    r'\bthe\s+deeper\s+issue\b',                  # "the deeper issue"
    r'\bthe\s+heart\s+of\s+the\s+matter\b',       # "the heart of the matter"
    r'\bstands\s+as\s+a\s+testament\b',           # "stands as a testament"
    r'\ba\s+pivotal\s+or\s+crucial\s+moment\b',   # "a pivotal moment"
    r'\bplays\s+a\s+key\s+role\b',               # "plays a key role"
    r'\bsetting\s+the\s+stage\s+for\b',          # "setting the stage for"
    r"\blet's\s+dive\s+in\b",                    # "let's dive in"
    r"\blet's\s+explore\b",                      # "let's explore"
    r"\blet's\s+break\s+this\s+down\b",          # "let's break this down"
    r"\bhere's\s+what\s+you\s+need\s+to\s+know\b",  # "here's what you need to know"
    r'\bwithout\s+further\s+ado\b',              # "without further ado"
    r'\bI\s+hope\s+this\s+helps\b',              # "I hope this helps"
    r'\bOf\s+course!?\b',                        # "Of course!"
    r'\bCertainly!?\b',                          # "Certainly!"
    r'\bGreat\s+question!?\b',                   # "Great question!"
    r"\bYou're\s+absolutely\s+right\b",          # "You're absolutely right"
    r'\bWould\s+you\s+like\b',                   # "Would you like"
    r'\bWant\s+me\s+to\b',                       # "Want me to"
    r'\bShould\s+I\s+continue\b',                # "Should I continue"
    r'\blet\s+me\s+know\b',                      # "let me know"
    r'\bhere\s+is\s+a\b',                        # "here is a"
    r'\bmarked\s+or\s+shaping\b',                # "marking or shaping"
    r'\breflects\s+a\s+broader\b',               # "reflects a broader"
    r'\benduring\s+or\s+lasting\s+legacy\b',     # "enduring or lasting legacy"
    r'\bDespite\s+these\s+challenges\b',         # "Despite these challenges"
    r'\bcontinues\s+to\s+thrive\b',              # "continues to thrive"
    r'\bfuture\s+looks\s+bright\b',              # "future looks bright"
    r'\bExciting\s+times\s+ahead\b',             # "Exciting times ahead"
    r'\bstep\s+in\s+the\s+right\s+direction\b',  # "step in the right direction"
    r'\bassociated\s+with\b',                    # "associated with"
    r'\bin\s+association\s+with\b',              # "in association with"
    r'\bin\s+connection\s+with\b',               # "in connection with"
    r'\btied\s+to\b',                            # "tied to"
    r'\bhighlighting\b',                         # highlighting (shallow -ing)
    r'\bunderscoring\b',                         # underscoring
    r'\bensuring\b',                             # ensuring
    r'\bsymbolizing\b',                          # symbolizing
    r'\bcontributing\s+to\b',                    # contributing to
    r'\bcultivating\b',                          # cultivating
    r'\bfostering\b',                            # fostering
    r'\bencapsulating\b',                        # encapsulating
    r'\bNestled\b',                             # Nestled (sales language)
    r'\bnestled\b',                             # nestled
    r'\bin\s+the\s+heart\s+of\b',               # in the heart of
    r'\bboasts\b',                              # boasts
    r'\bfeatures\b',                            # features (as verb)
    r'\boffers\b',                              # offers
    r'\bmaintains\b',                           # maintains
    r'\bserves\s+as\b',                         # serves as
    r'\bstands\s+as\b',                         # stands as
    r'\bfunctions\s+as\b',                      # functions as
    r'\boperates\s+as\b',                       # operates as
    r"\bthis\s+isn't\b",                        # this isn't (arguing with no one)
    r'\bthis\s+is\s+not\b',                     # this is not
    r"\bI'm\s+not\s+saying\b",                  # I'm not saying
    r'\bTo\s+be\s+clear\b',                     # To be clear
    r"\bDon't\s+get\s+me\s+wrong\b",            # Don't get me wrong
    r'\bSome\s+might\s+say\b',                  # Some might say
    r'\ba\s+tempting\s+approach\b',             # a tempting approach
    r'\bit\s+would\s+be\s+easy\b',              # it would be easy
    r'\bcould\s+potentially\b',                 # could potentially
    r'\bmight\s+arguably\b',                    # might arguably
    r'\bin\s+some\s+cases\b',                   # in some cases
    r'\bthis\s+is\s+an\s+inference\b',          # this is an inference
    r'\bas\s+of\b',                             # as of (knowledge limit)
    r'\bup\s+to\s+my\s+last\b',                 # up to my last training update
    r'\blikely\b',                              # likely (guess marker)
    r'\bit\s+is\s+believed\b',                  # it is believed
    r'\brefers\s+to\b',                         # refers to (avoiding is/has)
    r'\brepresents\b',                          # represents
]


def _protect_code_blocks(text: str) -> list:
    """Extract code blocks so regexes don't mangle them."""
    parts: list[str] = []
    remaining = text
    while True:
        m = re.search(r'(```[\s\S]*?```|`[^`]+`)', remaining)
        if not m:
            parts.append(remaining)
            break
        parts.append(remaining[:m.start()])
        parts.append(m.group())  # placeholder
        remaining = remaining[m.end():]
    return parts


def _restore_code_blocks(parts: list[str]) -> str:
    """Rejoin parts, code blocks untouched."""
    return ''.join(parts)


def _remove_em_dashes(text: str) -> str:
    """Replace em/en dashes with commas (unless inside code)."""
    parts = _protect_code_blocks(text)
    result = []
    for part in parts:
        if part.startswith('```') or (part.startswith('`') and part.endswith('`')):
            result.append(part)
        else:
            part = re.sub(r'—', ', ', part)
            part = re.sub(r'–', ', ', part)
            result.append(part)
    return _restore_code_blocks(result)


def _remove_not_x_but_y(text: str) -> str:
    """Remove 'not X but Y' constructions — stage 1 tells.

    For formal letters, strip the whole construction rather than
    extracting the second part (which leaves broken English).
    """
    patterns = [
        r'\bnot\s+just\s+\w+\s+but\s+\w+',
        r'\bnot\s+only\s+\w+\s+but\s+\w+',
        r"\bit's\s+not\s+\w+\s+it's\s+\w+",
        r'\bnot\s+merely\s+\w+\s+but\s+\w+',
    ]
    for pat in patterns:
        text = re.sub(pat, '', text, flags=re.IGNORECASE)
    return text


def _remove_ai_vocabulary(text: str) -> str:
    """Replace overused AI words with simpler alternatives.

    For formal letters, always substitute — never delete — so
    sentence structure stays intact.
    """
    replacements = {
        r'\bdeeper\b': 'deeper',  # keep, not a tell by itself
        r'\bdelve\b': 'look into',
        r'\brobust\b': 'strong',
        r'\bleverage\b': 'use',
        r'\bseamless\b': 'smooth',
        r'\bempower\b': 'enable',
        r'\benhance\b': 'improve',
        r'\bgarner\b': 'get',
        r'\bshowcase\b': 'show',
        r'\btapestry\b': 'pattern',
        r'\btestament\b': 'evidence',
        r'\bpivotal\b': 'important',
        r'\bcrucial\b': 'important',
        r'\bunderscore\b': 'show',
        r'\bbolster\b': 'support',
        r'\bintricate\b': 'complex',
        r'\bmeticulous\b': 'careful',
        r'\bvibrant\b': 'vivid',
        r'\bprofound\b': 'deep',
        r'\bgroundbreaking\b': 'new',
        r'\bbreathtaking\b': 'remarkable',
        r'\bstunning\b': 'impressive',
        r'\brich\b': 'full',
        r'\bdiverse\b': 'varied',
    }
    for word, repl in replacements.items():
        text = re.sub(word, repl, text, flags=re.IGNORECASE)
    return text


def _remove_staged_runups(text: str) -> str:
    """Remove staged openers that announce instead of stating."""
    runups = [
        r"\bLet's\s+dive\s+in\b",
        r"\bLet's\s+explore\b",
        r"\bLet's\s+break\s+this\s+down\b",
        r"\bHere's\s+what\s+you\s+need\s+to\s+know\b",
        r"\bNow\s+let's\s+look\s+at\b",
        r"\bWithout\s+further\s+ado\b",
        r"\bHeads\s+up\b",
        r"\bQuick\s+note\b",
        r"\bHonestly\?",
        r"\bLook\b",
        r"\bHere's\s+the\s+thing\b",
        r"\bThe\s+thing\s+is\b",
        r"\bLet's\s+be\s+honest\b",
        r"\bReal\s+talk\b",
    ]
    for runup in runups:
        text = re.sub(runup + r'\s*\.', '', text, flags=re.IGNORECASE)
    return text


def _remove_chatbot_residue(text: str) -> str:
    """Remove chatbot greetings and closers."""
    residues = [
        r'\bI\s+hope\s+this\s+helps\b\.?\s*',
        r'\bOf\s+course!\s*',
        r'\bCertainly!\s*',
        r'\bGreat\s+question!\s*',
        r"\bYou're\s+absolutely\s+right\b\.?\s*",
        r'\bWould\s+you\s+like\b\??\s*',
        r'\bWant\s+me\s+to\b\??\s*',
        r'\bShould\s+I\s+continue\b\??\s*',
        r'\blet\s+me\s+know\b\.?\s*',
        r'\bhere\s+is\s+a\b\.?\s*',
    ]
    for res in residues:
        text = re.sub(res, '', text, flags=re.IGNORECASE)
    return text


def _remove_one_line_closers(text: str) -> str:
    """Remove one-line paragraphs that restate the point above."""
    closers = [
        r'That\s+is\s+the\s+real\s+win\b',
        r'That\s+distinguishes?\s+it\b',
        r'Read\s+that\s+again\b',
        r'Let\s+that\s+sink\s+in\b',
        r'This\s+shows\s+the\s+importance\s+of\b',
        r'The\s+message\s+was\s+clear\b',
        r'It\s+was\s+a\s+lesson\s+in\b',
    ]
    lines = text.split('\n')
    result = []
    for i, line in enumerate(lines):
        stripped = line.strip()
        is_closer = any(re.match(c, stripped, re.IGNORECASE) for c in closers)
        if is_closer and len(stripped) < 60 and (i == 0 or not lines[i-1].strip()):
            continue
        result.append(line)
    return '\n'.join(result)


def _remove_forced_triads(text: str) -> str:
    """Simplify forced three-item lists where items aren't distinct."""
    triad_patterns = [
        r'(\w+),\s*(\w+),\s+and\s+(innovation|inspiration|insights|'
        r'opportunity|growth|success|change|future|possibilities)',
    ]
    for pat in triad_patterns:
        text = re.sub(pat, r'\1 and \2', text, flags=re.IGNORECASE)
    return text


def _remove_sayings_that_sound_deep(text: str) -> str:
    """Remove phrases dressed as hidden truths."""
    sayings = [
        r'\bthe\s+real\s+question\s+is\b',
        r'\bat\s+its\s+core\b',
        r'\bwhat\s+really\s+matters\b',
        r'\bfundamentally\b',
        r'\bthe\s+deeper\s+issue\b',
        r'\bthe\s+heart\s+of\s+the\s+matter\b',
        r'\bthe\s+language\s+of\b',
        r'\bthe\s+currency\s+of\b',
        r'\bthe\s+architecture\s+of\b',
    ]
    for saying in sayings:
        text = re.sub(saying, '', text, flags=re.IGNORECASE)
    return text


def _remove_arguing_with_no_one(text: str) -> str:
    """Remove objections nobody raised."""
    phrasings = [
        r"\bThis\s+isn't\s+\(mainly\)?\s+about\b",
        r"\bI'm\s+not\s+saying\b",
        r'\bTo\s+be\s+clear\b',
        r"\bDon't\s+get\s+me\s+wrong\b",
        r'\bThis\s+is\s+not\s+to\s+say\b',
        r'\bSome\s+might\s+say\b',
        r'\ba\s+tempting\s+approach\b',
        r'\bOne\s+might\s+be\s+tempted\b',
        r'\ban\s+obvious\s+approach\b',
        r'\bYou\s+might\s+think\b',
        r'\bit\s+would\s+be\s+easy\b',
    ]
    for phr in phrasings:
        text = re.sub(phr, '', text, flags=re.IGNORECASE)
    return text


def _remove_stacked_qualifiers(text: str) -> str:
    """Remove repeated hedging."""
    qualifiers = [
        r'\bto\s+be\s+fair\b',
        r"\bit's\s+also\s+possible\b",
        r'\bcould\s+potentially\b',
        r'\bmight\s+arguably\b',
        r'\bin\s+some\s+cases\s+it\s+may\b',
        r'\bthis\s+is\s+an\s+inference\b',
    ]
    for qual in qualifiers:
        text = re.sub(qual, '', text, flags=re.IGNORECASE)
    return text


def _strip_bold_decoration(text: str) -> str:
    """Remove bold used purely as decoration (not emphasis)."""
    text = re.sub(
        r'\*\*(User|Performance|Security|Feature|Benefit|'
        r'Result|Advantage|Outcome|Impact)\*\*',
        r'\1',
        text,
        flags=re.IGNORECASE,
    )
    return text


def humanize(text: str) -> str:
    """Apply all humanization rules to markdown text."""
    text = _remove_not_x_but_y(text)
    text = _remove_staged_runups(text)
    text = _remove_chatbot_residue(text)
    text = _remove_one_line_closers(text)
    text = _remove_sayings_that_sound_deep(text)
    text = _remove_arguing_with_no_one(text)
    text = _remove_stacked_qualifiers(text)
    text = _remove_em_dashes(text)
    text = _remove_forced_triads(text)
    text = _remove_ai_vocabulary(text)
    text = _strip_bold_decoration(text)

    # Clean up double spaces and excessive blank lines
    text = re.sub(r'  +', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 humanize-preprocess.py input.md [output.md]", file=sys.stderr)
        sys.exit(1)

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2]) if len(sys.argv) > 2 else None

    if not input_path.exists():
        print(f"Error: {input_path} not found", file=sys.stderr)
        sys.exit(1)

    text = input_path.read_text(encoding='utf-8')
    result = humanize(text)

    if output_path:
        output_path.write_text(result, encoding='utf-8')
        print(f"Humanized: {input_path} → {output_path}", file=sys.stderr)
    else:
        print(result, end='')


if __name__ == '__main__':
    main()
