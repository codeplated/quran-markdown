"""
Builds data/words/words.tsv, the word table tadabbur/words.py reads.

    python words_table.py --fetch    download the corpus if it is missing, then build
    python words_table.py            build from the sources already on disk
    python words_table.py --check    build in memory and compare with the file

Sources, kept in data/words/source/ (not in git, see docs/LICENSES.md):

- The Quranic Arabic Corpus morphology 0.4 (lemma and root). Its terms forbid
  changing the file, so it is read as it is and checked against a checksum.
- The word-by-word English and Urdu meanings, from the files QUL offers for
  download. It needs a login there, so --fetch cannot get them: the owner
  downloads them by hand. No API is asked for anything (owner's rule, 2026-12-27:
  data is kept locally, an API is the last resort).

Both count the same words. The Madani text of data/quran.json writes nine ayaat
with a space more or less than they do; there the pieces are put together, so
the table always reproduces quran.json exactly. Anything that does not line up
stops the build: a meaning on the wrong word is worse than none.

It also writes data/words/urdu_missing.tsv, the words the source has no Urdu
for. A meaning written into its last column by hand is used on the site and kept
when the table is built again.
"""

import argparse
import hashlib
import re
import sys
import time
import unicodedata
import urllib.request
from collections import defaultdict

import config
from tadabbur import data
from tadabbur.words import COLUMNS, urdu_by_hand

SOURCE_DIR = config.WORDS_TSV.parent / "source"
CORPUS = SOURCE_DIR / "quranic-corpus-morphology-0.4.txt"
CORPUS_SHA256 = "a1d12923815341face765083805d2148ed2d9f5cc3f7d6665219d887675d8c46"
# corpus.quran.com asks for an email address before a download; this is a
# byte-identical copy, and the checksum holds it to that.
CORPUS_URL = ("https://raw.githubusercontent.com/cltk/arabic_morphology_quranic-corpus/"
              "HEAD/quranic-corpus-morphology-0.4.txt")
QUL_PAGE = "https://qul.tarteel.ai/resources/translation/"
# language: (file, sha256, its page at QUL)
QUL_FILES = {
    "English": ("qul-english-wbw-2025-12-04.json",
                "42992eec66ae5dd98659cda9bff9d350def46d953edb2622a8e3a444d56313b9",
                QUL_PAGE + "english-word-by-word-translation"),
    "Urdu": ("qul-urdu-wbw-2025-05-27.json",
             "005f2ad0cdcb0bb18ed1e368c4d622162569e62ca78d17e0434a95f0848f4ace",
             QUL_PAGE + "urdu-wbw-translation"),
}

# QUL counts this as two words, the corpus as one, in 2:181, 8:6 and 13:37.
TWO_WORDS_AT_QUL = "بعدما"

# The corpus writes some letters as the older text it was made from does.
ONE_LETTER = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
                            "ى": "ي", "ئ": "ي", "ؤ": "و"})

# Where the Urdu source has slid: each meaning stands on the word before or
# after its own, until an empty one evens it out. Found on 2026-12-25 by
# comparing every word's meaning with what its lemma means elsewhere. The Urdu
# is left empty there, because a meaning on the wrong word is worse than none.
# (surah, ayah): (first word, last word)
URDU_SLID = {(2, 181): (4, 9), (2, 275): (15, 20), (29, 56): (2, 8), (38, 3): (1, 8)}

# The corpus writes Arabic in extended Buckwalter: https://corpus.quran.com/java/buckwalter.jsp
BUCKWALTER = str.maketrans({
    "'": "ء", ">": "أ", "&": "ؤ", "<": "إ", "}": "ئ", "A": "ا", "b": "ب", "p": "ة",
    "t": "ت", "v": "ث", "j": "ج", "H": "ح", "x": "خ", "d": "د", "*": "ذ", "r": "ر",
    "z": "ز", "s": "س", "$": "ش", "S": "ص", "D": "ض", "T": "ط", "Z": "ظ", "E": "ع",
    "g": "غ", "_": "ـ", "f": "ف", "q": "ق", "k": "ك", "l": "ل", "m": "م", "n": "ن",
    "h": "ه", "w": "و", "Y": "ى", "y": "ي", "F": "\u064b", "N": "\u064c", "K": "\u064d",
    "a": "\u064e", "u": "\u064f", "i": "\u0650", "~": "\u0651", "o": "\u0652",
    "^": "\u0653", "#": "\u0654", "`": "\u0670", "{": "ٱ", "@": "\u06df", "[": "\u06e2",
    ",": "\u06e5", ".": "\u06e6", "]": "\u06ed",
})


def to_arabic(buckwalter: str, root: bool = False) -> str:
    text = buckwalter.translate(BUCKWALTER)
    if re.search(r"[!-/:-~]", text):
        raise ValueError(f"no Arabic letter for part of {buckwalter!r}")
    # The corpus writes the hamza of a root as a bare alif.
    text = text.replace("ا", "أ") if root else text
    # One order for shadda and vowel, so that a lemma typed elsewhere is found.
    return unicodedata.normalize("NFC", text)


# ── Sources ───────────────────────────────────────────────────────────────────

def _get(url: str) -> bytes:
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=40) as response:
                return response.read()
        except OSError as error:
            last = error
            time.sleep(1.5 * (attempt + 1))
    raise last


def fetch() -> None:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    if not CORPUS.is_file():
        CORPUS.write_bytes(_get(CORPUS_URL))


def load_corpus() -> dict[tuple[int, int, int], tuple[list[str], list[str]]]:
    """(lemmas, roots) of every word, by (surah, ayah, word)."""
    raw = CORPUS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CORPUS_SHA256:
        raise ValueError(f"{CORPUS} is not version 0.4 as published")
    words: dict = defaultdict(lambda: ([], []))
    for line in raw.decode("utf-8").splitlines():
        if not line.startswith("("):
            continue
        location, _, _, features = line.split("\t")
        surah, ayah, word, _ = map(int, location[1:-1].split(":"))
        lemmas, roots = words[surah, ayah, word]
        for feature in features.split("|"):
            if feature.startswith("LEM:"):
                lemmas.append(to_arabic(feature[4:]))
            elif feature.startswith("ROOT:"):
                roots.append(to_arabic(feature[5:], root=True))
    return dict(words)


def load_forms() -> dict[tuple[int, int], list[str]]:
    """The corpus's own Arabic words of every ayah, to line its words up with ours."""
    forms: dict = defaultdict(dict)
    for line in CORPUS.read_text(encoding="utf-8").splitlines():
        if line.startswith("("):
            location, form, _, _ = line.split("\t")
            surah, ayah, word, _ = map(int, location[1:-1].split(":"))
            forms[surah, ayah][word] = forms[surah, ayah].get(word, "") + form.translate(BUCKWALTER)
    # 12:39 and 12:41 seat the dagger alif of this word on a letter we do not write.
    return {key: [found[word].replace("صَىٰحِبَ", "صَٰحِبَ") for word in sorted(found)]
            for key, found in forms.items()}


def load_meanings(language: str, forms: dict) -> dict[tuple[int, int], list[str]]:
    """The meaning of every word of every ayah, in the corpus's count of words."""
    name, checksum, page = QUL_FILES[language]
    path = SOURCE_DIR / name
    if not path.is_file():
        raise ValueError(f"{path} is missing: download the JSON from {page}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"{path} is not the file the table was built from")
    theirs: dict = defaultdict(dict)
    for key, meaning in data.load_json(path).items():
        surah, ayah, word = map(int, key.split(":"))
        theirs[surah, ayah][word] = meaning or ""
    ayaat = {}
    for key, arabic in forms.items():
        # The ayah's number comes last, as a word of its own.
        count = max(theirs[key]) - 1
        split = count == len(arabic) + 1
        meanings, at = [], 1
        for word in arabic:
            taken = 2 if split and _bare(word) == TWO_WORDS_AT_QUL else 1
            meaning = " ".join(theirs[key].get(at + k, "") for k in range(taken))
            meanings.append(" ".join(meaning.split()))
            at += taken
        if at != count + 1:
            raise ValueError(f"{key[0]}:{key[1]}: QUL counts {count} words, not {at - 1}")
        ayaat[key] = meanings
    return ayaat


# ── The table ─────────────────────────────────────────────────────────────────

def _bare(text: str) -> str:
    """The letters alone, without the marks, spaces, tatweel and hamzas the two
    editions write differently."""
    letters = "".join(char for char in text if unicodedata.category(char) == "Lo" and char != "ء")
    return letters.translate(ONE_LETTER)


def align(ours: list[str], theirs: list[str]) -> list[tuple[str, list[int]]]:
    """Pair the Madani text's words with the sources' words.

    Returns (our words joined, their indexes). Usually one to one; where one
    side has a space the other has not, the smallest run that agrees.
    """
    rows, i, j = [], 0, 0
    while i < len(ours) and j < len(theirs):
        mine, his = [ours[i]], [j]
        i, j = i + 1, j + 1
        while True:
            left = _bare("".join(mine))
            right = _bare("".join(theirs[k] for k in his))
            if left == right:
                break
            if len(left) < len(right) and i < len(ours):
                mine.append(ours[i])
                i += 1
            elif len(right) < len(left) and j < len(theirs):
                his.append(j)
                j += 1
            else:
                raise ValueError(f"words do not line up: {mine} and {[theirs[k] for k in his]}")
        rows.append((" ".join(mine), his))
    if i < len(ours) or j < len(theirs):
        raise ValueError(f"words left over: {ours[i:]} and {theirs[j:]}")
    return rows


def _join(values, separator: str) -> str:
    """The values once each, without the empty ones."""
    return separator.join(dict.fromkeys(value for value in values if value))


def build() -> str:
    corpus = load_corpus()
    forms = load_forms()
    english, urdu = load_meanings("English", forms), load_meanings("Urdu", forms)
    lines = ["\t".join(COLUMNS)]
    for (surah, ayah), (first, last) in URDU_SLID.items():
        for k in range(first - 1, last):
            urdu[surah, ayah][k] = ""
    used = 0
    for verses in data.quran.values():
        for verse in verses:
            key = surah, ayah = verse["chapter"], verse["verse"]
            theirs = forms[key]
            for position, (arabic, indexes) in enumerate(align(verse["text"].split(" "), theirs), 1):
                morphology = [corpus[surah, ayah, index + 1] for index in indexes]
                row = (surah, ayah, position, arabic,
                       _join((english[key][k] for k in indexes), " "),
                       _join((urdu[key][k] for k in indexes), " "),
                       _join((lemma for lemmas, _ in morphology for lemma in lemmas), "+"),
                       _join((root for _, roots in morphology for root in roots), "+"))
                lines.append("\t".join(map(str, row)))
                used += len(indexes)
    if used != len(corpus):
        raise ValueError(f"used {used} of the corpus's {len(corpus)} words")
    return "\n".join(lines) + "\n"


def missing_urdu(table: str) -> str:
    """The words without Urdu, for meanings to be written in by hand. What is
    already written there is kept while the word still has none."""
    by_hand = urdu_by_hand() if config.URDU_MISSING_TSV.is_file() else {}
    lines = ["\t".join(COLUMNS[:6])]
    for line in table.splitlines()[1:]:
        surah, ayah, position, arabic, english, urdu = line.split("\t")[:6]
        if not urdu:
            written = by_hand.get((int(surah), int(ayah), int(position)), "")
            lines.append("\t".join((surah, ayah, position, arabic, english, written)))
    return "\n".join(lines) + "\n"


def report(table: str) -> None:
    rows = [line.split("\t") for line in table.splitlines()[1:]]
    def filled(column):
        return sum(1 for row in rows if row[COLUMNS.index(column)])
    lemmas = {lemma for row in rows for lemma in row[6].split("+") if lemma}
    roots = {root for row in rows for root in row[7].split("+") if root}
    print(f"{len(rows):,} words, {len(lemmas):,} lemmas, {len(roots):,} roots")
    for column in ("english", "urdu", "lemma", "root"):
        print(f"  {column}: {filled(column):,}, empty {len(rows) - filled(column):,}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build the word table.")
    parser.add_argument("--fetch", action="store_true", help="download missing sources first")
    parser.add_argument("--check", action="store_true", help="compare with the file, write nothing")
    args = parser.parse_args(argv)
    if args.fetch:
        fetch()
    table = build()
    report(table)
    if args.check:
        same = config.WORDS_TSV.read_text(encoding="utf-8") == table
        print("words.tsv is up to date" if same else "words.tsv is out of date")
        return 0 if same else 1
    config.WORDS_TSV.parent.mkdir(parents=True, exist_ok=True)
    config.WORDS_TSV.write_text(table, encoding="utf-8")
    config.URDU_MISSING_TSV.write_text(missing_urdu(table), encoding="utf-8")
    print(f"wrote {config.WORDS_TSV} and {config.URDU_MISSING_TSV.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
