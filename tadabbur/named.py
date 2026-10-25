"""
Which of a person's ayaat say their name.

A person's note lists every ayah about them (`mentioned_in`). Some say the
name: "يَٰمُوسَىٰٓ", "وَإِذۡ قَالَ مُوسَىٰ". The rest are about them without
it: the ayaat around a name, or ones that say "he" or "his people". A
researcher wants to tell the two apart, so the note marks each ayah that says
the name and the site can show either kind alone.

`named_as` in `data/quran_personalities.json` holds the words the Quran uses
for the name, spelt as the Madani text spells them with its harakat and marks
taken off (`plain`): موسي, ابرهيم and ابرهم, هرون. A title the Quran gives in
place of a name counts too (ذا النون, المسيح, امرات نوح). An empty list says
the Quran never names them (Abu Bakr, Hawwa, Khidr).

`everywhere` finds every ayah in the Quran that says the name, so a person's
page lists all of them (personalities.references), "children of Adam" and
"Isa son of Maryam" included. A few names are spelt, harakat and all, like an
ordinary word: يَحۡيَىٰ is Yahya and "he lives", هُود is Hud and "Jews", صَٰلِح
Salih and "righteous", عَاد Aad and "returns". Every such ayah was read and is
listed in the person's `not_the_name`, with what the word means there; those
are neither on the page nor marked "Named".
"""

import re
import unicodedata
from functools import lru_cache

from tadabbur import data

# What may be joined to the front of a name: and, so, with, for, as, and the
# vocative يا, which the Madani text writes onto the name (يَٰمُوسَىٰٓ).
_BEFORE = ("", "و", "ف", "ب", "ل", "ك", "يا", "وب", "ول", "فب", "فل", "ويا")

# The vocative as the Madani text writes it, at the front of a word: ي, a
# fatha, then the dagger alif (يَٰ, or يَـٰ before a hamza). Only this is "O";
# a word that merely starts with ي (يَزِيدُ, "increases") is not "O Zayd".
_VOCATIVE = re.compile("^([وف]?)\u064A\u064E\u0640?\u0670")
# And to the end: the alif of the accusative (نُوحًا, لُوطًا).
_AFTER = ("", "ا")


def plain(text: str) -> str:
    """
    Arabic without harakat, Quranic marks, tatweel or hamza, its alifs and
    final letters made one: what `named_as` is written in. The dagger alif is
    kept as an alif (قَٰرُونَ is قارون, not قرون, "generations"; ٱلۡمُنَٰفِقِينَ is
    المنافقين, not المنفقين, "those who spend"), except over a final ى, where it
    only says how ى is read (مُوسَىٰ). The vocative is written يا.
    """
    text = " ".join(_VOCATIVE.sub("\\1يا", word) for word in text.split(" "))
    text = text.replace("\u0649\u0670", "\u0649")
    letters = []
    for char in text:
        if char in "ٱأإآ":
            char = "ا"
        elif char == "ى":
            char = "ي"
        elif char == "ة":
            char = "ه"
        elif char == "\u0670":
            char = "ا"
        elif char in "ـء" or "ۖ" <= char <= "ۭ":
            continue
        elif unicodedata.category(char) in ("Mn", "Me", "Cf"):
            continue
        letters.append(char)
    return "".join(letters)


def _word_is(word: str, form: str, first: bool, last: bool) -> bool:
    """`word` is `form`, with what may join it at the front (the first word of
    a name only) and at the end (the last word only)."""
    for before in _BEFORE if first else ("",):
        for after in _AFTER if last else ("",):
            if word == before + form + after:
                return True
            # ل before the article drops its alif: لِلۡحَوَارِيِّـۧنَ.
            if form.startswith("ال") and before.endswith("ل") \
                    and word == before + form[1:] + after:
                return True
    return False


@lru_cache(maxsize=None)
def _words(surah: int, ayah: int) -> tuple:
    return tuple(plain(data.quran[str(surah)][ayah - 1]["text"]).split())


def says(surah: int, ayah: int, forms) -> bool:
    """The ayah's Arabic has one of `forms`, as a word or words of its own."""
    words = _words(surah, ayah)
    for form in forms:
        parts = form.split()
        for start in range(len(words) - len(parts) + 1):
            if all(_word_is(words[start + i], part, i == 0, i == len(parts) - 1)
                   for i, part in enumerate(parts)):
                return True
    return False


@lru_cache(maxsize=None)
def everywhere(forms: tuple) -> frozenset:
    """Every (surah, ayah) in the Quran that says one of `forms`."""
    if not forms:
        return frozenset()
    return frozenset({(int(surah), verse["verse"]) for surah, verses in data.quran.items()
            for verse in verses if says(int(surah), verse["verse"], forms)})


def _other_word(person: dict) -> set:
    """The ayaat where a word of the name means something else."""
    return {tuple(int(n) for n in ref.split(":")) for ref in person.get("not_the_name", {})}


def naming(person: dict) -> set:
    """Every (surah, ayah) in the Quran that says the person's name."""
    return everywhere(tuple(person.get("named_as", []))) - _other_word(person)


def ayaat(person: dict, refs) -> set:
    """The (surah, ayah) pairs in `refs` that say the person's name."""
    return set(refs) & naming(person)
