"""
The Arabic of an ayah in both editions the site switches between:

  - madani:  data/quran.json, the ʿUthmānī (Madani Mushaf) text;
  - indopak: the Digital Khatt Indo-Pak text from Tarteel's QUL
             (data/indopak/), drawn on the site in its own font.

Each is written exactly as its edition has it: nothing here changes a
character of either. A note holds both, each in a span the site shows or
hides by the reader's Script setting; Obsidian shows both.

The Indo-Pak edition numbers Al-Fatihah as South Asian mushafs do: the
Bismillah carries no number, so its end-of-ayah signs run one behind the
ayah keys there (1:2 ends ۝١). It is shown as published (owner's choice,
2026-10-25).
"""

from html import escape

import config
from tadabbur import data, words

EDITIONS = ("madani", "indopak")


def texts(surah: int, ayah: int) -> dict:
    """The ayah in each edition, keyed by edition."""
    return {
        "madani": data.quran[str(surah)][ayah - 1]["text"],
        "indopak": data.quran_indopak[f"{surah}:{ayah}"]["text"],
    }


def bismillah() -> dict:
    """
    The Bismillah over a surah, in each edition: its own 1:1, as published.
    The Indo-Pak one ends with an unnumbered end-of-ayah sign (owner's choice,
    2026-10-25, over trimming it).
    """
    return texts(1, 1)


def spans(by_edition: dict) -> str:
    """Both editions side by side, each marked for the site's Script setting."""
    return "".join(
        f'<span data-script="{edition}">{by_edition[edition]}</span>' for edition in EDITIONS
    )


def _madani_word(word: words.Word) -> str:
    """
    One word with what its card says: the meanings, and how often its lemma
    is used. A word made of two lemmas ("مِمَّا") has no count, since neither
    lemma's count is the word's, and one without a lemma has none either.
    `page` names the word's page, for a word that has one (word_pages.py).
    """
    facts = {"en": word.english, "ur": word.urdu}
    if len(word.lemmas) == 1:
        facts["n"] = str(len(words.by_lemma()[word.lemmas[0]]))
        if words.has_page(word.lemmas[0]):
            facts["page"] = word.lemmas[0]
    attributes = "".join(
        f' data-{name}="{escape(value)}"' for name, value in facts.items() if value)
    return f'<span class="w"{attributes}>{word.arabic}</span>'


def word_spans(surah: int, ayah: int) -> str:
    """
    As spans(), with every word in a span of its own for the site's word card.
    The meanings are on the Madani words; an Indo-Pak word has the meaning of
    the Madani word in the same place. Where the two divide the ayah
    differently, the Indo-Pak text is left unwrapped and has no card.
    """
    if config.WORD_MEANINGS != "on":
        return spans(texts(surah, ayah))
    by_edition = texts(surah, ayah)
    by_edition["madani"] = " ".join(map(_madani_word, words.of_ayah(surah, ayah)))
    indopak = words.indopak_words(surah, ayah)
    if indopak:
        by_edition["indopak"] = " ".join(f'<span class="w">{word}</span>' for word in indopak)
    return spans(by_edition)


def marked_spans(surah: int, ayah: int, positions: set) -> str:
    """As spans(), with the words at these positions in <mark>. Where the
    Indo-Pak edition divides the ayah differently, nothing is marked in it."""
    def mark(texts_of_words) -> str:
        return " ".join(f"<mark>{text}</mark>" if at in positions else text
                        for at, text in enumerate(texts_of_words, 1))

    by_edition = texts(surah, ayah)
    by_edition["madani"] = mark(word.arabic for word in words.of_ayah(surah, ayah))
    indopak = words.indopak_words(surah, ayah)
    if indopak:
        by_edition["indopak"] = mark(indopak)
    return spans(by_edition)
