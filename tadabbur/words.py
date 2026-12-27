"""
The word table: every word of the Quran with its meaning, lemma and root.

`data/words/words.tsv` is built by `words_table.py` and only read here. It has
one row per word, in the order of the text. The Arabic is the site's Madani
text (`data/quran.json`): the words of an ayah joined with spaces are exactly
that ayah, so a page can wrap each word without aligning anything. A few
"words" hold a space of their own ("بَعۡدَ مَا"), where the sources count one
word and the Madani text writes two.

Columns: surah, ayah, position (from 1), arabic, english, urdu, lemma, root.

- `urdu` is empty for 304 words: mostly particles the source gives no meaning
  for, and four stretches where its meanings stand on the wrong word
  (`URDU_SLID` in words_table.py). They are listed in
  `data/words/urdu_missing.tsv`; a meaning written there by hand is used here.
- `lemma` and `root` hold more than one value, joined with "+", for a word made
  of two ("مِمَّا" is مِن+مَا). Particles have no root, some have no lemma.
- A digit at the end of a lemma tells two lemmas with the same spelling apart,
  as in the Quranic Arabic Corpus. It is not for display: see `lemma_text`.
- Lemmas and roots are in Unicode NFC. Normalise a string before looking it up.
"""

import csv
import re
from collections import Counter
from functools import cache
from typing import NamedTuple

import config
from tadabbur import data

COLUMNS = ("surah", "ayah", "position", "arabic", "english", "urdu", "lemma", "root")

_LETTER = re.compile("[\u0621-\u064a\u0671-\u06d3]")


# Words that join a sentence rather than name something (from, not, that, when):
# their pages would be the longest and say the least, so they have none. These
# are the lemmas the Quranic Arabic Corpus never tags as a noun, name, adjective
# or verb, without five of them that do carry a meaning of their own (forever,
# that day, ages, direction, in front).
PARTICLES = frozenset("""
    إِيَّا ٱلَّذِى عَلَىٰ لَا ذَٰلِك فِى مِن مَا إِلَىٰ أُولَٰٓئِك إِنّ أَم لَم مَن إِلَّا إِذَا
    أَلَآ لَٰكِن مَع لَمَّا أَو كُلَّمَا لَو لَعَلّ إِن لَن أَنّ هَٰذَا أَن أَمَّا مَاذَا ثُمّ
    إِذ عَن إِمَّا مَع2 حَتَّىٰ قَد لَوْلَآ ـَٰٔن بَلَىٰ بَل كَأَنّ لَٰكِنّ أَيْن ثَمّ حَيْث2
    إِذًا هَل لَّمَّا مَتَىٰ هُنَالِك لَدَي أُولَآء إِين كَى هُنَا سَوْف لَيْت إِذَا2 تِلْكُم
    نَعَم مَهْمَا أَيَّان إِى إِلَّم لَدَى لَّعَلّ كَلَّا هَٰذَٰن هَٰكَذَا هَٰتَيْن ذَٰنِك
    وَيْكَأَنّ ٱلَّٰٓـِٔى
""".split())


class Word(NamedTuple):
    surah: int
    ayah: int
    position: int
    arabic: str
    english: str
    urdu: str
    lemmas: tuple[str, ...]
    roots: tuple[str, ...]


def _parts(value: str) -> tuple[str, ...]:
    return tuple(value.split("+")) if value else ()


@cache
def urdu_by_hand() -> dict[tuple[int, int, int], str]:
    """The meanings filled in by hand, by (surah, ayah, position)."""
    with open(config.URDU_MISSING_TSV, encoding="utf-8-sig", newline="") as handle:
        return {(int(row["surah"]), int(row["ayah"]), int(row["position"])): row["urdu"].strip()
                for row in csv.DictReader(handle, delimiter="\t") if row["urdu"].strip()}


@cache
def table() -> dict[tuple[int, int], tuple[Word, ...]]:
    """Every word, by (surah, ayah). Read once, on first use."""
    ayaat: dict[tuple[int, int], list[Word]] = {}
    by_hand = urdu_by_hand()
    with open(config.WORDS_TSV, encoding="utf-8") as handle:
        header = tuple(next(handle).rstrip("\n").split("\t"))
        if header != COLUMNS:
            raise ValueError(f"{config.WORDS_TSV} has the columns {header}, not {COLUMNS}")
        for line in handle:
            surah, ayah, position, arabic, english, urdu, lemma, root = (
                line.rstrip("\n").split("\t"))
            urdu = urdu or by_hand.get((int(surah), int(ayah), int(position)), "")
            word = Word(int(surah), int(ayah), int(position), arabic, english, urdu,
                        _parts(lemma), _parts(root))
            ayaat.setdefault((word.surah, word.ayah), []).append(word)
    return {key: tuple(words) for key, words in ayaat.items()}


def of_ayah(surah: int, ayah: int) -> tuple[Word, ...]:
    return table()[surah, ayah]


@cache
def by_lemma() -> dict[str, tuple[Word, ...]]:
    """Every word that has a lemma, by lemma, in the order of the text."""
    lemmas: dict[str, list[Word]] = {}
    for words in table().values():
        for word in words:
            for lemma in dict.fromkeys(word.lemmas):
                lemmas.setdefault(lemma, []).append(word)
    return {lemma: tuple(words) for lemma, words in lemmas.items()}


@cache
def root_of() -> dict[str, str]:
    """The root of every word that has one. Where the corpus gives a word more
    than one, the one it gives it most often."""
    roots: dict[str, str] = {}
    for lemma, uses in by_lemma().items():
        found = Counter(word.roots[0] for word in uses
                        if len(word.lemmas) == 1 and len(word.roots) == 1)
        if found:
            roots[lemma] = found.most_common(1)[0][0]
    return roots


@cache
def _by_root() -> dict[str, tuple[str, ...]]:
    families: dict[str, list[str]] = {}
    for lemma, root in root_of().items():
        families.setdefault(root, []).append(lemma)
    return {root: tuple(sorted(family, key=lambda lemma: -len(by_lemma()[lemma])))
            for root, family in families.items()}


def related(lemma: str) -> tuple[str, ...]:
    """The other words of the same root, the most used first."""
    root = root_of().get(lemma)
    return tuple(other for other in _by_root().get(root, ()) if other != lemma)


def has_page(lemma: str) -> bool:
    """Whether the word has a page of its own (word_pages.py)."""
    return (lemma not in PARTICLES
            and len({(word.surah, word.ayah) for word in by_lemma()[lemma]}) > 1)


def lemma_text(lemma: str) -> str:
    """The lemma as a reader sees it, without the digit that keeps it apart."""
    return lemma.rstrip("0123456789")


def indopak_words(surah: int, ayah: int) -> list[str] | None:
    """The ayah's Indo-Pak words, one for each word of the table, or None.

    None where the two scripts divide the ayah differently: a word's meaning
    can then be shown on the Madani text only. Marks that stand alone (the
    ayah's end) stay with the word before them.
    """
    words: list[str] = []
    for token in data.quran_indopak[f"{surah}:{ayah}"]["text"].split():
        if _LETTER.search(token) or not words:
            words.append(token)
        else:
            words[-1] += " " + token
    return words if len(words) == len(of_ayah(surah, ayah)) else None
