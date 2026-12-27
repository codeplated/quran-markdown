"""
Central configuration for the Tadabbur note generator.

Every setting has a working default, so `python main.py` runs with no setup at
all. To change something, either export an environment variable or copy
`.env.example` to `.env` and edit that — `.env` is read automatically and is
git-ignored, so your local paths never end up in a commit.

Paths resolve against this file's location, never the shell's working
directory, so the generator behaves identically wherever you launch it from.
"""

from pathlib import Path

# ── Repository layout ────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"


# ── .env loading ─────────────────────────────────────────────────────────────

def _load_dotenv(path: Path) -> dict:
    """
    Reads a minimal .env file: KEY=value per line, # starts a comment.
    Deliberately tiny — the project has no third-party dependencies, and this
    is all the .env syntax we need. Real environment variables always win.
    """
    values = {}
    if not path.is_file():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")

    return values


_DOTENV = _load_dotenv(ROOT / ".env")


def _get(key: str, default: str) -> str:
    """Setting lookup: real environment first, then .env, then the default."""
    import os
    return os.environ.get(key) or _DOTENV.get(key) or default


def _path(key: str, default: str) -> Path:
    """Like _get, but resolves relative paths against the repo root."""
    return (ROOT / _get(key, default)).resolve()


# ── Where the vault is written ───────────────────────────────────────────────
VAULT_PATH = _path("VAULT_PATH", "../Tadabbur")

# The vault's sections, one top-level folder each. They are the four cards on
# the home page and the four parents in the site's left panel, and each
# folder's name is the first segment of its pages' addresses.
QURAN_DIR = "The Quran"             # one folder per surah inside
PERSONALITIES_DIR = "Personalities"
ASMA_DIR = "Asma Ul Husna"
# Themes. The folder is `tags` because the site serves a theme's page at
# /tags/<key>; its index note is titled "Themes", which is what readers see.
THEMES_DIR = "tags"
WORDS_DIR = "Words"                  # one note per dictionary word, all generated

# Where earlier versions kept the Personalities and Names folders, with the
# surah folders beside it at the top level. tadabbur/layout.py moves a vault
# still laid out that way.
LEGACY_EXPLORE_DIR = "0 - Explore"
ATTACHMENTS_DIR = "attachments"


# ── Audio ────────────────────────────────────────────────────────────────────
# "api"   → stream from a public CDN; nothing to download (default)
# "local" → file:// links into a local folder of mp3s, for offline Obsidian
# "r2"    → your own bucket or CDN; requires AUDIO_R2_BASE_URL
AUDIO_MODE = _get("AUDIO_MODE", "api")

# Shown in every ayah's Recitation heading. Change it with the audio source.
AUDIO_RECITER_NAME = _get("AUDIO_RECITER_NAME", "Mishary Rashid Alafasy")

AUDIO_API_RECITER = _get("AUDIO_API_RECITER", "ar.alafasy")
AUDIO_API_BASE_URL = _get("AUDIO_API_BASE_URL", "https://cdn.islamic.app/quran/audio")

AUDIO_R2_BASE_URL = _get("AUDIO_R2_BASE_URL", "")

# Local mp3 collections ship in two different shapes, so the layout is a
# setting rather than an assumption:
#   "flat"   → 002001.mp3          (everyayah-style, one folder)
#   "nested" → 002/001.mp3         (one folder per surah)
AUDIO_LOCAL_PATH = _path("AUDIO_LOCAL_PATH", "data/AlafasyAudio")
AUDIO_LOCAL_LAYOUT = _get("AUDIO_LOCAL_LAYOUT", "flat")
AUDIO_EXT = _get("AUDIO_EXT", ".mp3")


# ── Word meanings ────────────────────────────────────────────────────────────
# "on" wraps every Arabic word on an ayah's page with its meaning, which the
# site shows in a card, writes a page for each word with every ayah that uses it
# (Words/), and credits the two word sources on the Sources page.
# On since the owner's decision to launch it, 2026-12-27. "off" writes the notes
# as they were before the feature, should a rights holder ask for that.
WORD_MEANINGS = _get("WORD_MEANINGS", "on")


# ── Source data files ────────────────────────────────────────────────────────
QURAN_JSON = DATA_DIR / "quran.json"
# Digital Khatt Indo-Pak, ayah by ayah, from Tarteel's QUL (resource 566); unmodified
QURAN_INDOPAK_JSON = DATA_DIR / "indopak" / "digital-khatt-indopak-ayah-by-ayah-script.json"
# Saheeh International as QuranEnc.com publishes it, unmodified (docs/LICENSES.md, 3).
# Its terms ask for the version to be shown and for updates to be taken over.
ENGLISH_CSV = DATA_DIR / "en-saheeh" / "english_saheeh_v1.1.2-csv.1.csv"
ENGLISH_VERSION = "1.1.2"
URDU_JSON = DATA_DIR / "ur.json"
CHAPTERS_EN_JSON = DATA_DIR / "chapters" / "en.json"
CHAPTERS_UR_JSON = DATA_DIR / "chapters" / "ur.json"
ASMA_JSON = DATA_DIR / "asma_ul_husna.json"
PERSONALITIES_JSON = DATA_DIR / "quran_personalities.json"
# Every word with its meaning, lemma and root; built by words_table.py
WORDS_TSV = DATA_DIR / "words" / "words.tsv"
# The words the source has no Urdu for; a meaning written in here by hand is used
URDU_MISSING_TSV = DATA_DIR / "words" / "urdu_missing.tsv"
BAYAN_DIR = DATA_DIR / "ur-bayan-ul-quran"          # Dr. Israr Ahmad
TAZKIRUL_DIR = DATA_DIR / "ur-tazkirul-quran"       # Maulana Wahiduddin Khan


# ── Assets copied into the vault ─────────────────────────────────────────────
THUMBNAILS_SRC = _path("THUMBNAILS_SRC", "thumbnailGenerator/thumbnails")
VAULT_FILES_SRC = _path("VAULT_FILES_SRC", "vault_files")


# ── Note formatting ──────────────────────────────────────────────────────────
SENTINEL_START = "<!-- GENERATED:START -->"
SENTINEL_END = "<!-- GENERATED:END -->"


class ConfigError(Exception):
    """Raised when settings are inconsistent — reported before any file is written."""


def validate() -> None:
    """
    Fails fast on settings that would otherwise produce a broken vault
    silently, which is how a placeholder URL once shipped into every note.
    """
    if WORD_MEANINGS not in {"on", "off"}:
        raise ConfigError(f"WORD_MEANINGS must be on or off, not {WORD_MEANINGS!r}.")

    valid_modes = {"api", "local", "r2"}
    if AUDIO_MODE not in valid_modes:
        raise ConfigError(
            f"AUDIO_MODE is {AUDIO_MODE!r}, expected one of {sorted(valid_modes)}"
        )

    if AUDIO_MODE == "r2" and not AUDIO_R2_BASE_URL:
        raise ConfigError(
            "AUDIO_MODE=r2 needs AUDIO_R2_BASE_URL to be set "
            "(e.g. https://assets.example.com)"
        )

    if AUDIO_MODE == "local":
        if not AUDIO_LOCAL_PATH.is_dir():
            raise ConfigError(
                f"AUDIO_MODE=local but no audio folder at {AUDIO_LOCAL_PATH}.\n"
                "        Audio is not distributed with this repo — see docs/LICENSES.md,\n"
                "        or use the default AUDIO_MODE=api which needs no local files."
            )
        valid_layouts = {"flat", "nested"}
        if AUDIO_LOCAL_LAYOUT not in valid_layouts:
            raise ConfigError(
                f"AUDIO_LOCAL_LAYOUT is {AUDIO_LOCAL_LAYOUT!r}, "
                f"expected one of {sorted(valid_layouts)}"
            )

    missing = [p for p in (QURAN_JSON, ENGLISH_CSV, URDU_JSON, ASMA_JSON,
                           PERSONALITIES_JSON) if not p.is_file()]
    if missing:
        listed = "\n          ".join(str(p) for p in missing)
        raise ConfigError(f"missing source data file(s):\n          {listed}")
