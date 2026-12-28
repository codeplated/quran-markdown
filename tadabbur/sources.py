"""
The Sources page: every text, recording, picture and tool the site is built
from, who made it, who publishes it and where this generator took it from.
The site's footer links to it from every page.

What each source is and where it came from is recorded in docs/LICENSES.md;
this page is the reader's version of that record. It names no permission
status: that stays in LICENSES.md until the rights holders have replied.

The tafsirs, the translations' headings and the recitation are read from the
modules that write them onto the ayah pages, so the page cannot name a source
the site no longer shows. A test checks the rest.
"""

from urllib.parse import urlparse

import config
from tadabbur import ayah_notes, notes, words

SOURCES_NOTE = "Sources.md"
SOURCES_TITLE = "Sources"

QURAN_COM = "[Quran.com](https://quran.com)"
QURAN_API = "[fawazahmed0/quran-api](https://github.com/fawazahmed0/quran-api)"
QUL = "[Tarteel's Quranic Universal Library](https://qul.tarteel.ai)"
QUL_ENGLISH_WORDS = "https://qul.tarteel.ai/resources/translation/english-word-by-word-translation"
QUL_URDU_WORDS = "https://qul.tarteel.ai/resources/translation/urdu-wbw-translation"
# As Dr. Shehnaz Shaikh gave them.
SHAIKH_BOOK = "https://amzn.to/3NVyXoB"
SHAIKH_VIDEOS = "https://bit.ly/46xVlfm"

# One entry per work: (name, made by, published by, taken from, used for).
# "Taken from" names the copy this generator read, which is not always the
# publisher's own. A None leaves its line out rather than guess.
QURAN = (
    ("Arabic text, Madani script",
     None,
     "[King Fahd Glorious Quran Printing Complex](https://qurancomplex.gov.sa), Madinah: "
     "the Uthmani text, in the narration of Hafs from Asim",
     QURAN_COM,
     "the Arabic of every ayah"),
    ("Arabic text, Indo-Pak script",
     "[Digital Khatt](https://digitalkhatt.org), Amine Anane",
     "Digital Khatt and Tarteel",
     f"{QUL}, resource 566",
     "the Arabic of every ayah, when the Indo-Pak script is chosen"),
)

# Keyed by the language the ayah pages name in their headings
# ("English (Sahih International)", "Urdu (Syed Abul A'la Maududi)").
TRANSLATIONS = (
    ("Sahih International", "English",
     "Saheeh International",
     "Noor International Center; first published by Dar Abul-Qasim, Jeddah",
     "[QuranEnc.com](https://quranenc.com/en/browse/english_saheeh), "
     f"version {config.ENGLISH_VERSION}, unchanged, with its footnotes",
     "the English under every ayah"),
    ("Syed Abul A'la Maududi", "Urdu",
     "Syed Abul A'la Maududi, from Tafheem ul Quran",
     "Idara Tarjuman-ul-Quran, Lahore",
     QURAN_API,
     "the Urdu under every ayah"),
)

# Named beside the author, as Goodword Books asked when it gave its permission
# (docs/LICENSES.md, 4b).
TAFSIR_WITH = {"Tazkirul Quran": "Prof. Farida Khanam"}

# Keyed by the tafsir's title in ayah_notes.TAFSIRS.
TAFSIR_PUBLISHERS = {
    "Bayan ul Quran": (
        "Markazi Anjuman Khuddam-ul-Quran, Lahore",
        "the [Quran.com API](https://api.quran.com), tafsir 159",
    ),
    "Tazkirul Quran": (
        "Goodword Books and CPS International, New Delhi",
        "[spa5k/tafsir_api](https://github.com/spa5k/tafsir_api)",
    ),
}

AUDIO_PUBLISHERS = {
    "cdn.islamic.app": "[Islamic Network](https://islamic.network)",
}

# Shown only when the pages carry them (config.WORD_MEANINGS). The corpus asks
# to be named and linked, QUL asks for a link to its licence page, and Dr. Shehnaz
# Shaikh asked for the links to the book and the videos with the
# permission; see docs/LICENSES.md, 3a.
WORDS = (
    ("Meaning of each word, English",
     "Shehnaz Shaikh and Kausar Khatri, revised by the "
     "[Quranic Arabic Corpus](https://corpus.quran.com), Kais Dukes",
     None,
     f"{QUL}, [its download]({QUL_ENGLISH_WORDS}) of 4 December 2025",
     "the card on each Arabic word of an ayah's page, and the word's own page",
     f"[the paperback in 3 volumes]({SHAIKH_BOOK}), on Amazon, and "
     f"[free videos]({SHAIKH_VIDEOS}) of the word-for-word English translation "
     "of the entire Quran"),
    ("Meaning of each word, Urdu",
     None,
     f"{QUL}, under the [QUL Licence]({QUL_URDU_WORDS}?tab=licence)",
     f"{QUL}, [its download]({QUL_URDU_WORDS}) of 27 May 2025",
     "the card on each Arabic word of an ayah's page, and the word's own page"),
    ("Dictionary form of each word",
     "[Quranic Arabic Corpus](https://corpus.quran.com), Kais Dukes",
     None,
     "its morphology file, version 0.4 (GNU General Public License)",
     "how often a word is used in the Quran, and the ayaat on its page"),
)

# (font, designer, used for). All are under the SIL Open Font License 1.1,
# and each one's licence is served beside it in quartz/static/fonts.
FONTS = (
    ("Lora", "Cyreal", "headings"),
    ("Literata", "TypeTogether", "English text"),
    ("Scheherazade New", "SIL International", "Arabic, Madani script"),
    ("DigitalKhatt IndoPak", "Amine Anane and Tarteel", "Arabic, Indo-Pak script"),
    ("Noto Nastaliq Urdu", "Google", "Urdu"),
    ("Noto Naskh Arabic", "Google", "Arabic and Urdu, where the fonts above lack a letter"),
    ("IBM Plex Mono", "IBM", "code"),
    ("Noto Emoji", "Google", "symbols"),
)

OFL = "[SIL Open Font License 1.1](https://openfontlicense.org)"


def _entry(name: str, by: str | None, publisher: str | None, taken_from: str,
           used_for: str, from_the_authors: str | None = None) -> str:
    lines = (("By", by), ("Published by", publisher), ("Taken from", taken_from),
             ("Used for", used_for), ("From the authors", from_the_authors))
    return f"### {name}\n\n" + "".join(
        f"- **{label}** {value}\n" for label, value in lines if value) + "\n"

def _quran() -> str:
    return "## The Quran\n\n" + "".join(_entry(*work) for work in QURAN)


def _translations() -> str:
    body = "".join(
        _entry(f"{language}: {title}", by, publisher, taken_from, used_for)
        for title, language, by, publisher, taken_from, used_for in TRANSLATIONS
    )
    return "## Translations\n\n" + body


def _words() -> str:
    if config.WORD_MEANINGS != "on":
        return ""
    ours = ("" if not words.urdu_by_hand() else
            "The Urdu of a few words the source leaves empty was added by Tadabbur.\n\n")
    return "## Word meanings\n\n" + "".join(_entry(*work) for work in WORDS) + ours


def _tafsir() -> str:
    body = ""
    for _, title, author in ayah_notes.TAFSIRS:
        publisher, taken_from = TAFSIR_PUBLISHERS[title]
        by = f"{author} and {TAFSIR_WITH[title]}" if title in TAFSIR_WITH else author
        body += _entry(f"{title} (Urdu)", by, publisher, taken_from,
                       "the tafsir on every ayah's page")
    return "## Tafsir\n\n" + body


def _recitation() -> str:
    if config.AUDIO_MODE == "api":
        host = urlparse(config.AUDIO_API_BASE_URL).netloc
        served = AUDIO_PUBLISHERS.get(host)
        taken_from = f"{host}, run by {served}, streamed" if served else f"{host}, streamed"
    else:
        taken_from = "files served by this site"
    return (
        "## Recitation\n\n"
        + _entry(f"Recitation by {config.AUDIO_RECITER_NAME}",
                 config.AUDIO_RECITER_NAME, None, taken_from,
                 "the player on every ayah's page")
    )


def _written_here() -> str:
    """What no source above holds: written or drawn for this site, by AI (owner, 2026-12-25)."""
    return (
        "## Made with AI\n\n"
        "Some of what you read here comes from none of the works above. It was "
        "written for this site by [Claude](https://claude.com), an AI model made "
        "by Anthropic, and not by a scholar:\n\n"
        "- the themes, and the choice of ayaat under each one\n"
        "- the explanations of the Names of Allah, and which ayaat use each Name\n"
        "- the stories of the personalities\n\n"
        "The pictures of the surahs are also made by AI, with "
        "[ComfyUI](https://www.comfy.org).\n\n"
        "AI makes mistakes. Where something here differs from the Quran's text or "
        "from the tafsir, follow those, and please tell us with the Feedback button.\n\n"
    )

def _tools() -> str:
    fonts = "".join(f"- **{font}** by {designer}, for {use}\n" for font, designer, use in FONTS)
    return (
        "## How the site is made\n\n"
        "The pages are generated from the sources above into an Obsidian vault, "
        "and the site is built from that vault with "
        "[Quartz](https://quartz.jzhao.xyz) (MIT License). The code is open, on "
        "[GitHub](https://github.com/codeplated/tadabbur).\n\n"
        f"### Fonts\n\nAll under the {OFL}:\n\n" + fonts + "\n"
    )


def write_sources() -> None:
    head = notes.frontmatter({"title": notes.quote(SOURCES_TITLE), "cssclasses": "[sources]"})
    lede = (
        "Tadabbur is built on the work of others. This page names every text, "
        "recording and tool the site uses: who made it, who publishes it and "
        "where we took it from, so that you can always go back to the source.\n\n"
        "If you made or publish one of these works and something here is wrong, "
        "please tell us with the Feedback button on any page.\n\n"
    )
    body = lede + _quran() + _translations() + _words() + _tafsir() + _recitation() + _written_here() + _tools()
    notes.write_plain(config.VAULT_PATH, SOURCES_NOTE, head + body.rstrip("\n") + "\n")
