"""
The ayaat a person's or a Name's note lists, as a theme's page shows them:
grouped by surah in Quran order, each ayah with its English translation and
its themes.

Until 2026-10-17 both notes listed bare ayah numbers ([[2_51]]), one to a
line: the site showed "2_51", and a reader had to open each one to learn what
it said. A heading per surah lets the site build an index of the surahs beside
the ayaat, as it does on a theme's page.

The parts are marked as the site expects them: the surah's number and its
count each in their own span, the translation in `<span lang="en">`. On a
person's note an ayah that says their name carries `<span class="named">`
after its reference (see named.py).
"""

import config
import quranConnections as connections
from tadabbur import data, notes


def unique(refs) -> list:
    """(surah, ayah) pairs once each, in Quran order."""
    return sorted({(surah, ayah) for surah, ayah in refs})


def count_line(refs) -> str:
    """'367 ayaat in 41 surahs': how many ayaat a note lists, and across how many surahs."""
    ayaat = unique(refs)
    surahs = len({surah for surah, _ in ayaat})
    return (f"{len(ayaat)} {'ayah' if len(ayaat) == 1 else 'ayaat'} in "
            f"{surahs} {'surah' if surahs == 1 else 'surahs'}")


NAMED = '<span class="named">Named</span>'


def _ayah(surah: data.Surah, ayah: int, named: bool = False) -> str:
    """One ayah: its reference as a link to its page, "Named" if it says the
    person's name, the English, then its themes."""
    english = data.english[str(surah.number)][ayah - 1]["text"]
    line = (f"- [[{surah.note_name(ayah)}|{surah.number}:{ayah}]] "
            + (f"{NAMED} " if named else "")
            + f'<span lang="en">{english}</span>')
    themes = notes.theme_links(connections.get_ayah_themes(surah.number, ayah),
                               connections.THEMES, config.THEMES_DIR)
    if themes:
        line += f"\n  {themes}"
    return line


def _heading(surah: data.Surah, count: int) -> str:
    """A surah's heading: its number, its English and Arabic names, how many ayaat."""
    return (f'### <span class="num">{surah.number}</span> {surah.english} '
            f'<span lang="ar">{surah.arabic}</span> '
            + notes.index_count(count, "ayah", "ayaat"))


def by_surah(refs, named=frozenset()) -> str:
    """Every ayah in `refs` under a heading for its surah, or '' if there are
    none; those in `named` are marked as saying the person's name."""
    groups = {}
    for surah, ayah in unique(refs):
        groups.setdefault(surah, []).append(ayah)

    return "\n\n".join(
        _heading(data.SURAHS[number], len(ayaat)) + "\n\n"
        + "\n".join(_ayah(data.SURAHS[number], ayah, (number, ayah) in named)
                    for ayah in ayaat)
        for number, ayaat in groups.items()
    )
