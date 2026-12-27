"""
The 6,236 ayah notes — one per verse, grouped into a folder per surah.
"""

import json
from functools import lru_cache

import config
import quranConnections as connections
from tadabbur import asma_notes, audio, data, mushaf, named, notes, personalities, themes


def thumbnail_link(surah: int) -> str:
    """Vault path of the surah thumbnail used as the note's cover image."""
    return f"/{config.ATTACHMENTS_DIR}/surah_{str(surah).zfill(3)}.png"


def arabic_text(surah: int, ayah: int) -> str:
    """
    The ayah as a paragraph holding both editions (mushaf.py). The opening
    ayah of every surah except Al-Fatihah, where it is already ayah 1, and
    At-Tawbah, which has none, has the Bismillah's paragraph over it.
    With config.WORD_MEANINGS on, every word carries its meaning.
    """
    text = f'<p lang="ar">{mushaf.word_spans(surah, ayah)}</p>'
    if surah > 1 and surah != 9 and ayah == 1:
        return f'<p lang="ar">{mushaf.word_spans(1, 1)}</p>\n\n{text}'
    return text


# Says what kind of page this is, so the site leaves out its own title,
# properties box, reading time and tag chips: the note's head says all four.
AYAH_CLASS = "ayah"

TAFSIRS = (
    ("tafsir", "Bayan ul Quran", "Dr. Israr Ahmad"),
    ("tazkirul", "Tazkirul Quran", "Maulana Wahiduddin Khan"),
)


def step_links(surah: data.Surah, ayah: int) -> str:
    """
    The ayah before, the player, and the ayah after, in reading order on one
    line. An ayah at either end of its surah keeps an empty <span> in the
    missing slot, so the site can place the three by position.
    """
    previous = (
        f"[[{surah.note_name(ayah - 1)}|Prev {surah.number}:{ayah - 1}]]"
        if ayah > 1 else "<span></span>"
    )
    following = (
        f"[[{surah.note_name(ayah + 1)}|Next {surah.number}:{ayah + 1}]]"
        if ayah < surah.total_ayaat else "<span></span>"
    )
    return f"{previous} {audio.audio_embed(surah.number, ayah)} {following}"


def _tafsir(text: str, title: str, author: str) -> str:
    """
    One tafsir as a section the reader opens. Bayan ul Quran alone is three
    and a half phone screens on Ayat al-Kursi, and it sat between the
    translations and everything after them.
    """
    return f"""<details class="tafsir">
<summary>Tafsir: {title} <span class="by">{author}</span></summary>

{text}

</details>
"""


# ── Where an ayah leads ───────────────────────────────────────────────────────
# The ways from an ayah to the rest of the site, the most useful first: its
# themes, the Names of Allah in it, the people in it. The themes stand in the
# head and the other two after the translations; on a desktop the site has all
# three at the top of the column beside the ayah (owner, 2026-12-27).

@lru_cache(maxsize=1)
def _names_by_ayah() -> dict:
    """(surah, ayah): the Names its Arabic uses for Allah, the most used first,
    then the Names it is a key ayah for without saying them. Not those whose
    word is about something else there."""
    found: dict = {}
    for name in sorted(data.asma_ul_husna, key=lambda n: (-n["quran_occurrences"], n["number"])):
        said = set(asma_notes.uses(name))
        about = {tuple(ref) for ref in name["key_ayaat"]} - said - asma_notes.not_the_name(name)
        for ref in said:
            found.setdefault(ref, []).append((False, name))
        for ref in about:
            found.setdefault(ref, []).append((True, name))
    return {ref: [name for _, name in sorted(names, key=lambda pair: pair[0])]
            for ref, names in found.items()}


@lru_cache(maxsize=1)
def _people_by_ayah() -> dict:
    """(surah, ayah): the people whose notes list it, those the Arabic names
    first, then the ones with the most ayaat."""
    found: dict = {}
    for person in data.personalities:
        refs = personalities.references(person)
        named_refs = named.ayaat(person, refs)
        for ref in refs:
            found.setdefault(tuple(ref), []).append((ref not in named_refs, -len(refs), person))
    return {ref: [person for *_, person in sorted(people, key=lambda entry: entry[:2])]
            for ref, people in found.items()}


@lru_cache(maxsize=1)
def _theme_ayaat() -> dict:
    return themes.ayah_counts()


def _links(kind: str, sections: list) -> str:
    """The sections that have rows, in one block the site can move."""
    body = "\n\n".join(f"## {title}\n\n" + "\n".join(rows) for title, rows in sections if rows)
    return f'<div class="ayah-links {kind}">\n\n{body}\n\n</div>\n' if body else ""


def theme_block(tags: list) -> str:
    return _links("themes", [("Themes", [
        f"- [[{config.THEMES_DIR}/{tag}|{connections.THEMES[tag][1]}]] "
        + notes.index_count(_theme_ayaat()[tag], "ayah", "ayaat")
        for tag in tags if tag in connections.THEMES])])


def who_block(surah: int, ayah: int) -> str:
    names = _names_by_ayah().get((surah, ayah), [])
    rows = [asma_notes.link_row(name) for name in names]
    if rows:
        rows[-1] += asma_notes.count_note(names)
    return _links("who", [
        ("Names of Allah", rows),
        ("Personalities", [personalities.link_row(person)
                           for person in _people_by_ayah().get((surah, ayah), [])]),
    ])


def build(surah: data.Surah, ayah: int, texts: dict) -> str:
    """
    The frontmatter and the script-owned block for one ayah.

    A head that says where the ayah is and what it is about (its themes), the
    player between the steps to the ayaat either side, then the Arabic, the
    English and the Urdu, the Names and the people in it, and the two tafsirs
    folded.
    """
    tags = connections.get_ayah_themes(surah.number, ayah)

    head = notes.frontmatter({
        "title": notes.quote(surah.display_name(ayah)),
        "surah": f"{surah.number} / {data.SURAH_COUNT}",
        "surah_name": f"{surah.english} / {surah.arabic} / {surah.urdu}",
        "ayah": f"{ayah} / {surah.total_ayaat}",
        "type": surah.type,
        "tags": json.dumps(tags),
        "image": f'"{thumbnail_link(surah.number)}"',
        "cssclasses": f"[{AYAH_CLASS}]",
    })

    # The surah link lands on this ayah in the surah's full text.
    context = (
        f"[[{surah.index_path}#{ayah}|{surah.english}]] "
        f'<span lang="ur">{surah.urdu}</span> · <span lang="ar">{surah.arabic}</span> · '
        f"{surah.type.capitalize()} · Ayah {ayah} of {surah.total_ayaat}"
    )

    tafsirs = "\n".join(_tafsir(texts[key], title, author) for key, title, author in TAFSIRS)

    # Plain text: the site's contents list and Obsidian's outline print a
    # heading's markup as written.
    body = f"""# {surah.transliteration} {surah.number}:{ayah}

{context}

{theme_block(tags)}
{step_links(surah, ayah)}

<small class="reciter">Recited by {config.AUDIO_RECITER_NAME}</small>

## Arabic

{texts['arabic']}

## English (Sahih International)

{texts['english']}

## Urdu (Syed Abul A'la Maududi)

{texts['urdu']}

{who_block(surah.number, ayah)}
{tafsirs}"""

    return head + notes.wrap(body)


def generate() -> tuple:
    """Writes every ayah note. Returns (created, updated)."""
    created = updated = 0

    for surah_number_str, ayaat in data.quran.items():
        surah = data.SURAHS[int(surah_number_str)]

        # Folders at an older path were moved here by layout.migrate.
        folder = config.VAULT_PATH / surah.folder

        for entry in ayaat:
            ayah = entry["verse"]
            index = ayah - 1

            texts = {
                "arabic": arabic_text(surah.number, ayah),
                "urdu": data.urdu[surah_number_str][index]["text"],
                "english": "\n\n".join(filter(None, (
                    data.english_text(surah.number, ayah),
                    data.english_footnotes(surah.number, ayah)))),
                "tafsir": data.load_tafsir(surah.number, ayah),
                "tazkirul": data.load_tazkirul(surah.number, ayah),
            }

            notes.rename_note(
                folder,
                f"{surah.number}_{ayah}: {surah.english} {surah.arabic}.md",
                f"{surah.note_name(ayah)}.md",
            )

            is_new = notes.write_note(
                folder,
                f"{surah.note_name(ayah)}.md",
                build(surah, ayah, texts),
                notes.AYAH_PERSONAL,
            )

            if is_new:
                created += 1
            else:
                updated += 1

    return created, updated
