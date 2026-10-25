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

from tadabbur import data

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
