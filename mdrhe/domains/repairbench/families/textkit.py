"""textkit: tokenisation, normalisation, statistics and wrapping."""

NAME = "textkit"

FILES = {
"textkit/__init__.py": '''"""Text utilities."""
from .api import word_count, top_words, slugify, wrap_text, sentence_count
''',

"textkit/normalize.py": '''"""Normalisation helpers."""
import unicodedata

ACCENTS = {"\\u00e9": "e", "\\u00e8": "e", "\\u00e0": "a", "\\u00fc": "u", "\\u00f6": "o", "\\u00e7": "c"}


def fold(text):
    """Lower-case and strip accents."""
    text = unicodedata.normalize("NFC", text).lower()
    return "".join(ACCENTS.get(ch, ch) for ch in text)


def collapse_spaces(text):
    return " ".join(text.split())
''',

"textkit/tokenize.py": '''"""Tokenisation."""
import re

from .normalize import fold

WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")
STOPWORDS = {"the", "a", "an", "and", "of", "to", "in", "is", "it"}


def words(text):
    return WORD.findall(fold(text))


def content_words(text):
    return [w for w in words(text) if w not in STOPWORDS]


def sentences(text):
    parts = re.split(r"(?<=[.!?])\\s+", text.strip())
    return [p for p in parts if p]
''',

"textkit/stats.py": '''"""Counting."""
from collections import Counter

from .tokenize import content_words


def frequencies(text):
    return Counter(content_words(text))


def top(text, n):
    """Most frequent content words; ties broken alphabetically."""
    freq = frequencies(text)
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [w for w, _ in ranked[:n]]
''',

"textkit/wrap.py": '''"""Greedy line wrapping."""
from .normalize import collapse_spaces


def wrap(text, width):
    if width < 1:
        raise ValueError("width must be positive")
    lines, current = [], ""
    for word in collapse_spaces(text).split(" "):
        if not word:
            continue
        candidate = word if not current else current + " " + word
        if len(candidate) <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines
''',

"textkit/slug.py": '''"""URL slugs."""
import re

from .normalize import fold


def slug(text, max_len=40):
    s = re.sub(r"[^a-z0-9]+", "-", fold(text)).strip("-")
    if len(s) > max_len:
        s = s[:max_len].rstrip("-")
    return s
''',

"textkit/api.py": '''"""Public API."""
from .slug import slug
from .stats import top
from .tokenize import sentences, words
from .wrap import wrap


def word_count(text):
    return len(words(text))


def top_words(text, n=3):
    return top(text, n)


def slugify(text):
    return slug(text)


def wrap_text(text, width=20):
    return "\\n".join(wrap(text, width))


def sentence_count(text):
    return len(sentences(text))
''',
}

TESTS = [
    ("test_count", "from textkit.api import word_count\nassert word_count('Hello, world! Hello again.') == 4"),
    ("test_count_apostrophe", "from textkit.api import word_count\nassert word_count(\"Don't panic\") == 2"),
    ("test_count_digits", "from textkit.api import word_count\nassert word_count('room 101 is free') == 4"),
    ("test_top", "from textkit.api import top_words\nassert top_words('apple banana apple cherry banana apple', 2) == ['apple', 'banana']"),
    ("test_top_ties", "from textkit.api import top_words\nassert top_words('pear fig pear fig kiwi', 2) == ['fig', 'pear']"),
    ("test_top_stop", "from textkit.api import top_words\nassert top_words('the cat and the hat and the bat', 1) == ['bat']"),
    ("test_top_case", "from textkit.api import top_words\nassert top_words('Tea tea TEA coffee', 1) == ['tea']"),
    ("test_slug", "from textkit.api import slugify\nassert slugify('Hello, World!') == 'hello-world'"),
    ("test_slug_accents", "from textkit.api import slugify\nassert slugify('Caf\\u00e9 cr\\u00e8me') == 'cafe-creme'"),
    ("test_slug_long", "from textkit.slug import slug\nassert slug('a' * 30 + ' ' + 'b' * 30) == 'a' * 30 + '-' + 'b' * 9"),
    ("test_slug_trim", "from textkit.slug import slug\nassert slug('ab ' * 20, max_len=9) == 'ab-ab-ab'"),
    ("test_wrap", "from textkit.api import wrap_text\nassert wrap_text('the quick brown fox jumps', 10) == 'the quick\\nbrown fox\\njumps'"),
    ("test_wrap_exact", "from textkit.wrap import wrap\nassert wrap('abcde fghij', 11) == ['abcde fghij']"),
    ("test_wrap_long_word", "from textkit.wrap import wrap\nassert wrap('a verylongword b', 5) == ['a', 'verylongword', 'b']"),
    ("test_wrap_spaces", "from textkit.wrap import wrap\nassert wrap('  a   b  ', 3) == ['a b']"),
    ("test_wrap_width", "from textkit.wrap import wrap\ntry:\n    wrap('x', 0)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('width 0 accepted')"),
    ("test_sentences", "from textkit.api import sentence_count\nassert sentence_count('One. Two! Three? Four') == 4"),
    ("test_fold", "from textkit.normalize import fold\nassert fold('\\u00c9t\\u00e9') == 'ete'"),
    ("test_collapse", "from textkit.normalize import collapse_spaces\nassert collapse_spaces(' a \\t b\\n c ') == 'a b c'"),
]

PUBLIC = ["test_count", "test_slug", "test_wrap", "test_collapse", "test_sentences"]

FAULTS = [
    {"id": "apostrophe", "kind": "regex",
     "issue": "word_count(\"Don't panic\") returns 3; contractions should count as a single word.",
     "edits": [("textkit/tokenize.py", "WORD = re.compile(r\"[a-z0-9]+(?:'[a-z]+)?\")", "WORD = re.compile(r\"[a-z0-9]+\")")]},
    {"id": "digits", "kind": "regex",
     "issue": "word_count('room 101 is free') returns 3; numbers should be counted as words.",
     "edits": [("textkit/tokenize.py", "WORD = re.compile(r\"[a-z0-9]+(?:'[a-z]+)?\")", "WORD = re.compile(r\"[a-z]+(?:'[a-z]+)?\")")]},
    {"id": "tie-order", "kind": "wrong-order",
     "issue": "top_words('pear fig pear fig kiwi', 2) returns ['pear', 'fig']; ties should be broken alphabetically.",
     "edits": [("textkit/stats.py", "key=lambda kv: (-kv[1], kv[0])", "key=lambda kv: -kv[1]")]},
    {"id": "stopwords", "kind": "wrong-constant",
     "issue": "top_words('the cat and the hat and the bat', 1) returns ['and']; common stop words must be ignored.",
     "edits": [("textkit/tokenize.py", 'STOPWORDS = {"the", "a", "an", "and",', 'STOPWORDS = {"the", "a", "an",')]},
    {"id": "accents", "kind": "normalisation",
     "issue": "slugify('Café crème') returns 'caf-cr-me' instead of 'cafe-creme'.",
     "edits": [("textkit/normalize.py", '    return "".join(ACCENTS.get(ch, ch) for ch in text)', "    return text")]},
    {"id": "slug-trim", "kind": "boundary",
     "issue": "slugify on long titles can end with a dash, e.g. slug('ab ' * 20, max_len=9) returns 'ab-ab-ab-'; truncated slugs should not end in '-'.",
     "edits": [("textkit/slug.py", '        s = s[:max_len].rstrip("-")', "        s = s[:max_len]")]},
    {"id": "wrap-exact", "kind": "off-by-one",
     "issue": "wrap_text('abcde fghij', 11) splits the text into two lines although it fits exactly in 11 characters.",
     "edits": [("textkit/wrap.py", "        if len(candidate) <= width:", "        if len(candidate) < width:")]},
    {"id": "wrap-tail", "kind": "missing-step",
     "issue": "wrap_text('the quick brown fox jumps', 10) drops the last line ('jumps').",
     "edits": [("textkit/wrap.py", "    if current:\n        lines.append(current)\n    return lines", "    return lines")]},
    {"id": "case", "kind": "normalisation",
     "issue": "slugify('Hello, World!') returns 'ello-orld' and top_words treats 'Tea' and 'tea' as different words; upper-case letters are mishandled.",
     "edits": [("textkit/normalize.py", '    text = unicodedata.normalize("NFC", text).lower()', '    text = unicodedata.normalize("NFC", text)')]},
    {"id": "sentences", "kind": "regex",
     "issue": "sentence_count('One. Two! Three? Four') returns 2; exclamation and question marks should also end sentences.",
     "edits": [("textkit/tokenize.py", 'parts = re.split(r"(?<=[.!?])\\s+", text.strip())', 'parts = re.split(r"(?<=[.])\\s+", text.strip())')]},
]
