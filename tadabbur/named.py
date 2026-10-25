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
the Quran never names them (Abu Bakr, Hawwa, Khidr). Only ayaat already in
`mentioned_in` are tested, so a word that also means something else (قرون is
Qarun and "generations") cannot bring in an ayah that is not about them.
"""

import unicodedata

from tadabbur import data

# What may be joined to the front of a name: and, so, with, for, as, and the
# vocative يا, which the Madani text writes onto the name (يَٰمُوسَىٰٓ) and
# which `plain` leaves as ي or يا.
_BEFORE = ("", "و", "ف", "ب", "ل", "ك", "ي", "يا",
           "وب", "ول", "فب", "فل", "وي", "ويا")
# And to the end: the alif of the accusative (نُوحًا, لُوطًا).
_AFTER = ("", "ا")


def plain(text: str) -> str:
    """Arabic without harakat, Quranic marks, tatweel or hamza, its alifs and
    final letters made one: what `named_as` is written in."""
    letters = []
    for char in text:
        if char in "ٱأإآ":
            char = "ا"
        elif char == "ى":
            char = "ي"
        elif char == "ة":
            char = "ه"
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


def says(surah: int, ayah: int, forms: list) -> bool:
    """The ayah's Arabic has one of `forms`, as a word or words of its own."""
    words = plain(data.quran[str(surah)][ayah - 1]["text"]).split()
    for form in forms:
        parts = form.split()
        for start in range(len(words) - len(parts) + 1):
            if all(_word_is(words[start + i], part, i == 0, i == len(parts) - 1)
                   for i, part in enumerate(parts)):
                return True
    return False


def ayaat(person: dict) -> set:
    """The (surah, ayah) pairs in the person's list that say their name."""
    forms = person.get("named_as", [])
    return {(surah, ayah) for surah, ayah in person.get("mentioned_in", [])
            if forms and says(surah, ayah, forms)}
