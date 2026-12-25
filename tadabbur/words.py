"""
The word table: every word of the Quran with its meaning, lemma and root.

`data/words/words.tsv` is built by `words_table.py` and only read here. It has
one row per word, in the order of the text. The Arabic is the site's Madani
text (`data/quran.json`): the words of an ayah joined with spaces are exactly
that ayah, so a page can wrap each word without aligning anything. A few
"words" hold a space of their own ("بَعۡدَ مَا"), where the sources count one
word and the Madani text writes two.

Columns: surah, ayah, position (from 1), arabic, english, urdu, lemma, root.

- `urdu` is empty for about 300 words: mostly particles the source gives no
  meaning for, and four stretches where its meanings stand on the wrong word
  (`URDU_SLID` in words_table.py).
- `lemma` and `root` hold more than one value, joined with "+", for a word made
  of two ("مِمَّا" is مِن+مَا). Particles have no root, some have no lemma.
- A digit at the end of a lemma tells two lemmas with the same spelling apart,
  as in the Quranic Arabic Corpus. It is not for display: see `lemma_text`.
- Lemmas and roots are in Unicode NFC. Normalise a string before looking it up.
"""

import re
from functools import cache
from typing import NamedTuple

import config
from tadabbur import data

COLUMNS = ("surah", "ayah", "position", "arabic", "english", "urdu", "lemma", "root")

_LETTER = re.compile("[\u0621-\u064a\u0671-\u06d3]")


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
def table() -> dict[tuple[int, int], tuple[Word, ...]]:
    """Every word, by (surah, ayah). Read once, on first use."""
    ayaat: dict[tuple[int, int], list[Word]] = {}
    with open(config.WORDS_TSV, encoding="utf-8") as handle:
        header = tuple(next(handle).rstrip("\n").split("\t"))
        if header != COLUMNS:
            raise ValueError(f"{config.WORDS_TSV} has the columns {header}, not {COLUMNS}")
        for line in handle:
            surah, ayah, position, arabic, english, urdu, lemma, root = (
                line.rstrip("\n").split("\t"))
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
