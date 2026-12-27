"""
The word pages: one note per dictionary word, with every ayah that uses it.

How the Quran uses a word elsewhere is a classical way to understand it. A
page has the word, how the word-by-word source translates it, and every ayah
that uses it in any form, grouped by surah, with the word marked in both editions
and what it means there. The site's word card links here ("See all 15 uses").

Which words have a page is `words.has_page`: not the particles, and not a word
that is in one ayah only, whose page would list the ayah the reader came from
(owner's choice, 2026-12-27).

The notes are `unlisted`: about 2,700 pages of ayaat that are all elsewhere on
the site stay out of its search, menu, backlinks and graph. The whole folder
is generated, with no section of the reader's own, as the themes are.
"""

import re
from collections import Counter
from html import escape

import config
from tadabbur import ayah_list, data, mushaf, notes, words

WORD_CLASS = "word"
AYAAT_HEADING = "Every Ayah"

_ADDED = re.compile(r"\([^)]*\)|\[[^\]]*\]")

# Small words the source's English carries because the Arabic word does ("and
# with patience" is one word). Left out only to count translations together
# and to name the page; the card and the ayaat show the source as it is.
_LEADING = frozenset("""
    a am an and are as at be been being but by for from has have he her his i in is it its my of on
    or our she so surely the their then they through to was we were which will
    with would you your
""".split())


# "seized them" and "seized" are one translation: the Arabic verb carries its
# object. Not after a preposition ("woe to them").
_OBJECTS = frozenset("him her it them us me you".split())
_BEFORE_OBJECT = frozenset("""
    about against among around before behind besides between by for from in into
    of on over than to towards upon with
""".split())

# Urdu words that mean nothing alone, so they never stand for the whole word.
_URDU_JOINING = frozenset("کے کی کا سے میں نے کو پر اور ہی تو وہ جو ان اس یہ کہ بھی نہ".split())


def plain(meaning: str) -> str:
    """The meaning without what the source adds in brackets and without the
    small words before it: '(is) with the patience' gives 'patience'."""
    trim = " ,.;:!?\"'()[]"
    text = " ".join(_ADDED.sub(" ", meaning).split()).strip(trim)
    # All of it can be in brackets: "(is)".
    text = text or meaning.strip(trim)
    parts = text.split(" ")
    while len(parts) > 1 and parts[0].lower() in _LEADING:
        parts.pop(0)
    if (len(parts) > 1 and parts[-1].lower() in _OBJECTS
            and parts[-2].lower() not in _BEFORE_OBJECT):
        parts.pop()
    return " ".join(parts)


def _most_used(meanings) -> list[tuple[str, int]]:
    """Meanings, most used first, whatever their capitals; the first in the
    text wins a tie."""
    counts, spelling = Counter(), {}
    for meaning in meanings:
        if meaning:
            key = meaning.lower()
            counts[key] += 1
            spelling.setdefault(key, Counter())[meaning] += 1
    return [(spelling[key].most_common(1)[0][0], count) for key, count in counts.most_common()]


def translations(lemma: str) -> list[tuple[str, int]]:
    """How the word is translated in English, with how often."""
    return _most_used(plain(word.english) for word in words.by_lemma()[lemma])


def urdu_name(lemma: str) -> str:
    """The word in Urdu, for under the heading: the meaning found in the most of
    the others, so صبر and not the more frequent صبر کی."""
    counts = Counter(word.urdu for word in words.by_lemma()[lemma] if word.urdu)

    def fits(meaning):
        inside = sum(count for other, count in counts.items() if f" {meaning} " in f" {other} ")
        return inside, counts[meaning], -len(meaning)

    whole = [meaning for meaning in counts if not set(meaning.split()) <= _URDU_JOINING]
    return max(whole, key=fits, default="")


def _here(uses: list, spelling: dict) -> str:
    """What the word means in this ayah, as the word's card says it. `data-tr`
    is the translation it counts under, which the site filters the ayaat by."""
    english = ", ".join(dict.fromkeys(word.english for word in uses))
    urdu = "، ".join(dict.fromkeys(word.urdu for word in uses if word.urdu))
    kinds = "|".join(dict.fromkeys(spelling[plain(word.english).lower()] for word in uses))
    return (f'<span class="here" data-tr="{escape(kinds)}">Here: <b>{english}</b>'
            + (f' <span lang="ur">{urdu}</span>' if urdu else "") + "</span>")


def _ayah(surah: data.Surah, ayah: int, uses: list, spelling: dict) -> str:
    """One ayah: its reference as a link, the Arabic with the word marked, what
    the word means there, then the English and the Urdu."""
    marked = mushaf.marked_spans(surah.number, ayah, {word.position for word in uses})
    urdu = data.urdu[str(surah.number)][ayah - 1]["text"]
    return (f"- [[{surah.note_name(ayah)}|{surah.number}:{ayah}]] "
            f'<span lang="ar">{marked}</span> '
            f"{_here(uses, spelling)} "
            f'<span lang="en">{data.english_text(surah.number, ayah)}</span> '
            f'<span lang="ur">{urdu}</span>')


def _related(lemma: str) -> str:
    """The other words of the root, folded; the site has them open beside the
    page on a desktop. A word without a page leads to the one ayah it is in."""
    family = words.related(lemma)
    if not family:
        return ""
    lines = ""
    for other in family:
        uses = words.by_lemma()[other]
        first = uses[0]
        target = (f"{config.WORDS_DIR}/{other}" if words.has_page(other)
                  else data.SURAHS[first.surah].note_name(first.ayah))
        lines += (f"- [[{target}|{translations(other)[0][0]} {words.lemma_text(other)}]] "
                  f'{notes.index_count(len(uses), "use", "uses")}\n')
    root = " ".join(words.root_of()[lemma])
    return f"""<details class="word-related">
<summary>{len(family)} related {"word" if len(family) == 1 else "words"}</summary>

From the same root, <span lang="ar">{root}</span>

{lines}
</details>

"""


def build(lemma: str) -> str:
    uses = words.by_lemma()[lemma]
    ayaat: dict = {}
    for word in uses:
        ayaat.setdefault(word.surah, {}).setdefault(word.ayah, []).append(word)

    english = translations(lemma)
    spelling = {text.lower(): text for text, _ in english}
    # English first, as on a person's page: a heading that starts in Arabic is
    # set from right to left.
    name = english[0][0]
    title = f"{name[0].upper()}{name[1:]} — {words.lemma_text(lemma)}"

    found = sum(map(len, ayaat.values()))
    facts = [f"Used {len(uses):,} times, in {found:,} ayaat across {len(ayaat)} "
             f"{'surah' if len(ayaat) == 1 else 'surahs'}"]
    if len(english) > 1:
        # Where none is used twice, a "(1)" after each says nothing.
        counted = english[0][1] > 1
        facts.append("**Translated as:** " + " · ".join(
            text + (f" ({count:,})" if counted else "") for text, count in english[:5]))

    groups = "\n\n".join(
        ayah_list.heading(data.SURAHS[number], len(group)) + "\n\n"
        + "\n".join(_ayah(data.SURAHS[number], ayah, here, spelling)
                    for ayah, here in group.items())
        for number, group in ayaat.items()
    )
    head = notes.frontmatter({
        "title": notes.quote(title),
        "unlisted": "true",
        "cssclasses": f"[{notes.PROFILE_CLASS}, {WORD_CLASS}]",
    })
    urdu = urdu_name(lemma)
    under = f"{urdu}\n\n" if urdu else ""
    quote = "\n>\n".join(f"> {fact}" for fact in facts)
    return f"{head}# {title}\n\n{under}{quote}\n\n{_related(lemma)}## {AYAAT_HEADING}\n\n{groups}\n"


def _index(count: int) -> str:
    """The folder's own page, for a reader who goes up from a word."""
    return notes.frontmatter({"title": config.WORDS_DIR, "unlisted": "true"}) + (
        f"{count:,} words of the Quran have a page with every ayah that uses them. "
        "To reach one, open any ayah, choose a word of the Arabic, then the line that says how often it is used.\n")


def generate() -> int:
    """Writes the word pages and returns how many. With the word meanings off
    there is no way to them, so there are none, not even from an earlier run."""
    folder = config.VAULT_PATH / config.WORDS_DIR
    pages = ([lemma for lemma in words.by_lemma() if words.has_page(lemma)]
             if config.WORD_MEANINGS == "on" else [])
    current = {f"{lemma}.md" for lemma in pages}
    if pages:
        current.add("index.md")
        notes.write_plain(folder, "index.md", _index(len(pages)))
        for lemma in pages:
            notes.write_plain(folder, f"{lemma}.md", build(lemma))
    for note in folder.glob("*.md"):
        if note.name not in current:
            note.unlink()
    if folder.is_dir() and not any(folder.iterdir()):
        folder.rmdir()
    return len(pages)
