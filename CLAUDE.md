# Tadabbur — Note Generator
> Bismillah. This repo generates the Quran knowledge base vault.

---

## What This Repo Does

Reads the dataset in `/data` and writes 6,400+ Obsidian markdown notes into
the vault directory (`../Tadabbur` by default). The output is consumed by the
Tadabbur Quartz site repo.

No third-party dependencies. Python 3.12 or newer. Clone and run.

---

## Repo Structure

```
tadabbur-generator/
├── main.py                 ← entry point; orchestration only
├── config.py               ← every setting, overridable via .env
├── .env.example            ← copy to .env to change settings locally
├── tadabbur/               ← the generator internals
│   ├── data.py             ← loads the source JSON once; surah names, wikilinks
│   ├── audio.py            ← audio embeds + global ayah numbering
│   ├── notes.py            ← writing notes & preserving personal sections
│   ├── ayah_notes.py       ← the 6,236 ayah notes
│   ├── asma_notes.py       ← the 99 Names of Allah + the Asma Ul Husna page (every Name by category)
│   ├── personalities.py    ← the 77 figures + the Personalities page (every figure by type)
│   ├── themes.py           ← one note per theme + the Themes page (every theme by category)
│   ├── explore.py          ← home page (four cards, three entries in each) and the Quran's page
│   ├── layout.py           ← moves an older vault into the section folders
│   ├── words.py            ← reads the word table: meaning, lemma and root of every word; related() gives the other words of a root
│   ├── word_pages.py       ← Words/: one note per word with every ayah that uses it (only with WORD_MEANINGS=on)
│   └── assets.py           ← thumbnails & vault_files copying
├── quranConnections.py     ← tag vocabulary (THEMES), retired names, related topics
├── ayah_tags/              ← ayah→theme map, one file per surah (s001.py … s114.py)
├── words_table.py          ← builds data/words/words.tsv (--fetch, --check)
├── tag_audit.py            ← validates every tag + tracks tagging progress
├── TAGGING_PROGRESS.md     ← tagging rules, changelog & per-surah status
├── tests/                  ← python -m unittest discover -s tests -t .
├── docs/LICENSES.md        ← third-party content provenance & open questions
├── data/                   ← READ BELOW BEFORE TOUCHING
│   ├── quran.json          ← Arabic text, Madani
│   ├── indopak/            ← Arabic text, Indo-Pak (Digital Khatt, from QUL; the .zip downloads are gitignored)
│   ├── en-saheeh/          ← English translation (Saheeh International, QuranEnc.com v1.1.2, with footnotes)
│   ├── en.json             ← no longer read: the older copy used until 2026-12-25
│   ├── ur.json             ← Urdu translation (Maududi, Tafheem ul Quran)
│   ├── asma_ul_husna.json  ← 99 names of Allah
│   ├── quran_personalities.json  ← 77 personalities
│   ├── chapters/{en,ur}.json     ← surah names
│   ├── ur-bayan-ul-quran/  ← Urdu tafsir (Dr. Israr Ahmad), one JSON per ayah
│   ├── ur-tazkirul-quran/  ← Urdu tafsir (Maulana Wahiduddin Khan), one JSON per ayah
│   ├── words/words.tsv     ← every word: Arabic, English, Urdu, lemma, root (built; its source/ is gitignored)
│   ├── words/urdu_missing.tsv ← the 304 words with no Urdu in the source; meanings are written in by hand
│   ├── audio/              ← gitignored, local only, licensed
│   └── AlafasyAudio/       ← gitignored, local only, licensed
└── thumbnailGenerator/
    └── thumbnails/         ← surah_001.png … surah_114.png
```

---

## PROTECTED — Do Not Touch Without Strong Reason

### `/data` folder — SOURCE DATA
The files in `/data` are the raw Quran dataset. **Do not edit, restructure,
rename, or delete any file here unless explicitly asked.**

- `quran.json`, `en-saheeh/`, `ur.json` — never edit, these are the authoritative source
- `en-saheeh/` — QuranEnc allows republishing only if nothing is changed, added or left out, the footnotes included, and the version is shown and kept current. To update: put the new CSV there, change `ENGLISH_CSV` and `ENGLISH_VERSION` in `config.py`, run the tests
- `indopak/digital-khatt-indopak-ayah-by-ayah-script.json` — never edit; the Indo-Pak edition exactly as QUL publishes it (docs/LICENSES.md §2a)
- `ur-bayan-ul-quran/`, `ur-tazkirul-quran/` — 6,236 JSON files each, do not restructure (see docs/LICENSES.md §4)
- `data/audio/`, `data/AlafasyAudio/` — gitignored, licensed, never commit these
- `words/words.tsv` — built by `words_table.py`, never edit by hand. `words/source/` is gitignored: the morphology file may not be changed (docs/LICENSES.md §3a)
- `words/urdu_missing.tsv` — the one word file to edit by hand: only its `urdu` column. A meaning written there is used on the card and the word pages, is kept when the table is rebuilt, and adds a line to the Sources page
- If a data file seems wrong, report it — do not fix it silently

### Sentinel blocks in vault notes
Every generated note has this shape:
```
---  frontmatter  ---
<!-- GENERATED:START -->
...script-owned content, rebuilt every run...
<!-- GENERATED:END -->
...the reader's own notes, never touched...
```
**Never edit content between these markers** — it is overwritten on the next
run. Everything after `<!-- GENERATED:END -->` is user-written; never delete,
move, or overwrite it.

`tadabbur/notes.py:write_note` is the **only** way a note reaches disk, and it
always carries the personal section across. Do not bypass it — the Names of
Allah notes once used a separate path that skipped this, and every run silently
erased what had been written under them.

---

## Configuration

All settings live in `config.py` with working defaults. Override them by
copying `.env.example` to `.env` (gitignored) or by exporting environment
variables. Paths resolve against the repo root, never the shell's directory.

| Setting | Default | Notes |
|---|---|---|
| `VAULT_PATH` | `../Tadabbur` | where notes are written |
| `AUDIO_MODE` | `api` | `api` \| `local` \| `r2` |
| `AUDIO_API_RECITER` | `ar.alafasy` | cdn.islamic.app reciter slug |
| `AUDIO_R2_BASE_URL` | *(empty)* | required when `AUDIO_MODE=r2` |
| `AUDIO_LOCAL_PATH` | `data/AlafasyAudio` | required when `AUDIO_MODE=local` |
| `AUDIO_LOCAL_LAYOUT` | `flat` | `flat` = `002255.mp3`, `nested` = `002/255.mp3` |
| `WORD_MEANINGS` | `on` | `on` wraps each Arabic word on an ayah's page in `<span class="w">` with its meanings and count (`mushaf.word_spans`), writes `Words/`, a page for each word that is in two or more ayaat and is not a particle (`words.has_page`), and credits the word sources on the Sources page. On since the owner's decision of 2026-12-27; `off` takes the feature out again, should a rights holder ask |

`config.validate()` runs before anything is written and fails loudly on an
unknown mode, an `r2` URL that was never set, or a missing local audio folder.

**For the website:** `AUDIO_MODE=api` · **For offline Obsidian:** `AUDIO_MODE=local`

---

## How to Run

```bash
python main.py                      # build everything
python main.py --only ayaat         # one part: ayaat|surahs|asma|personalities|index|assets
python main.py --vault ../Test      # write elsewhere without touching .env
python main.py --quiet              # summary only

python -m unittest discover -s tests -t .    # no deps; one class: python -m unittest tests.test_generator.WordTable
python tag_audit.py                          # validate every tag
```

---

## Vault Layout and Section Pages

The vault has four sections: **The Quran, Themes, Asma Ul Husna,
Personalities** (owner's order, 2026-10-17). The home page offers them as four cards, in that order, and the
site's left panel shows the same four as its parents, so the top-level folder
names here are the site's navigation. The site's menu takes its sections from
these folders and their order from the home page's links to them; it names no
folder itself.

A folder with no `index.md` gets whatever the site invents for it: a file list
sorted as text (2_1, 2_10, 2_100 …) that says nothing about the folder. Every
folder a reader lands on therefore writes its own:

| Folder | Written by | Holds |
|---|---|---|
| vault root | `explore.write_index` | the home page: one line on what the site is, the four cards, then what Tadabbur means. A card says what its section holds and how its page can be arranged, then lists three entries from it with their counts. The entries are named in `explore.py` (`THEME_EXAMPLES` …); the counts are computed. The arrangements a card names are the ones the site's listing script offers, so the two change together |
| vault root | `sources.write_sources` | `Sources.md`: every text, recording and font the site uses, who made it, who publishes it and where the generator took it from, read from `docs/LICENSES.md`'s findings. The site's footer links to it. It names no permission status. Tests check that it credits every tafsir, translation heading, the reciter and every font |
| `The Quran/` | `explore.write_quran_index` | the Quran page: every surah, one line each, as a listing like the three below |
| `The Quran/2 - The Cow/` | `surah_index.generate` | the surah itself: a short head (names, place, themes), then every ayah in Arabic, English and Urdu with its themes |
| `Personalities/` | `personalities._write_master_index` | the Personalities page: every figure under its type, as headings and lists |
| `Asma Ul Husna/` | `asma_notes._write_master_index` | the Asma Ul Husna page: every Name under its category, as headings and lists |
| `tags/` | `themes.write_index` | the Themes page: every theme under its category, as headings and lists |

**Themes live in `tags/`.** The site serves a theme's page at `/tags/<key>`,
and a note at `tags/<key>.md` becomes the top of that page, so `themes.generate`
writes one per theme, named by its key. The folder's index note is titled
"Themes", which is the name readers see in the left panel and breadcrumbs.

**The three listing pages are plain headings and lists**, written one way:
Themes, Personalities and Asma Ul Husna. Each has a heading per group and under
it one line per entry. A line is the entry's name as a link, then its name in
Urdu or Arabic, a count and some details, each in an element of its own:

```
- [[tags/tawheed|Tawheed]] <span lang="ur">توحید</span> <span class="count">381 <span class="unit">ayaat</span></span> <small>Oneness of Allah…</small>
- [[Adam — آدَم|Adam]] <span lang="ar">آدَم</span> <span class="count">21 <span class="unit">ayaat</span></span> <small><span class="path" data-rank="1">Straight Path</span> · Beginning of humanity · <span lang="ur">آدم علیہ السلام</span></small>
- <span class="num">2</span> [[2 - Ar-Rahman ٱلرَّحْمَـٰن|Ar-Rahman]] <span lang="ar">ٱلرَّحْمَـٰن</span> <span class="count">57 <span class="unit">times</span></span> <small>The Most Gracious · <span lang="ur">بے حد رحم کرنے والا</span> · <span class="root">root <span lang="ar">ر-ح-م</span></span></small>
```

| Page | Groups, in order | Count | Details |
|---|---|---|---|
| The Quran | one, "Surahs", in order | ayaat in the surah | English name, Meccan or Medinan (`<span class="rev" data-rank>`), Urdu |
| Themes | categories, as `THEMES` declares them | ayaat that carry the theme | description |
| Personalities | types, as `TYPE_META` declares them (`TYPE_HEADINGS` names them) | ayaat the note lists; none when it lists none | path, era, Urdu name |
| Asma Ul Husna | categories, as `CATEGORY_ORDER` declares them, without their "Names of " | times in the Quran; none when not in this form | meaning in English and Urdu, root |

Each page carries `cssclasses: [index-page, X]` (`notes.index_classes`), X being
`surahs-index`, `themes-index`, `people-index` or `names-index`. A surah's line
begins with its number, as a Name's does.

A page reads as it is in Obsidian and with scripts off. The site lays the lines
out in columns and adds a filter and other arrangements from what each line
holds, so the elements and their order are a contract with the site (its
`CLAUDE.md` lists it). These things about a line are deliberate:

- It leads with the Latin name. A line that opens with Urdu is laid out right
  to left.
- Urdu and Arabic are marked (`lang="ur"`, `lang="ar"`) here. The site
  otherwise guesses the language from the letters, and a word like نفاق has
  none that only Urdu uses. A Name with two roots marks each, since the "and"
  between them is English.
- A person's path carries `data-rank`, its place among the paths. The site's
  "By Path" arrangement groups by the path's text and orders by that number.
- A Name's line begins with its number, which the site sorts "1–99" by.
- Parts of the details are separated by " · ", so a Name's several meanings are
  joined with commas there.
- A theme's count is ayaat only (`themes.ayah_counts`). A theme note's own
  `notes` field also counts the personality and Name notes that carry the theme.

Themes was a `base` table until 2026-10-11; the `theme` and `order` fields that
fed it are no longer written on theme notes. Personalities was a `base` table
with a tab per path, and Asma Ul Husna ten markdown tables, until 2026-10-12;
the `order` field that sorted the first is no longer written on figures.

The three path pages under `Personalities/Filtered/` are gone; the "By Path"
arrangement replaces them.

**A person's note and a Name's note say their fields under their heading.**
After the `# heading` comes a line or two (a person's name in Urdu; a Name's
meaning in English, then in Urdu), then a quote block:

```
> [[Personalities/index#Prophets and Messengers|Prophet / Messenger]] · Straight Path · Beginning of humanity · [[#Mentioned in Quran|21 ayaat in 8 surahs]]
>
> **Also known as:** The First Human, Abu al-Bashar, Khalifah
>
> **Themes:** [[tags/story_adam|Prophet Adam]] · [[tags/prophethood|Prophethood]] · …
```

The type (or a Name's category) links to its heading on the listing page, so
those headings and these links have to agree; a test checks every one. Themes
are links by name (`notes.theme_links`), not tag keys. Both kinds of note carry
`cssclasses: [profile]`, which tells the site to leave out its own title,
properties box, reading time and tag chips: the note already says all four.
The lines under the heading used to be `###` and `####` headings, which gave
the page an outline that jumped from level 1 to 3.

**Their ayaat come last, as a theme's page shows its own** (since
2026-10-17; `tadabbur/ayah_list.py`). Under `## Mentioned in Quran` (a person)
or `## Key Ayaat` (a Name), a `###` heading per surah in Quran order, then one
item per ayah:

```
### <span class="num">2</span> The Cow <span lang="ar">البقرة</span> <span class="count">11 <span class="unit">ayaat</span></span>

- [[2_51|2:51]] <span lang="en">And [recall] when We made an appointment with Moses …</span>
  [[tags/story_musa|Prophet Musa]] · [[tags/story_bani_israil|Bani Israil]] · …
```

Before, each was a bare `[[2_51]]`, which the site showed as "2_51": a reader
had to open every one to learn what it said. The site builds its surah index
from the `###` headings and keys its styling off the two `##` headings, so
renaming either needs the site changed too. A reference the data lists twice
is listed and counted once. The short lists (connected personalities, related
Names) now come before the ayaat.

Older vaults had the surah folders at the top level and Personalities and
Asma Ul Husna under `0 - Explore`. `layout.migrate` moves them into place at
the start of every run, before anything is written, whole folders at a time so
personal sections travel with their notes. It also removes the listings the old
layout needed (`0 - Explore/index.md`, `0 - Explore/Themes.md`, a top-level
`Themes.md`, the pages under `Personalities/Filtered/`) and a `Quran.base`
nobody edited.

**A surah's page is the surah, and an ayah's page the verse first** (since
2026-10-16). Both carry a class that tells the site they draw their own head
(`surah`, `ayah`), so it leaves out its title, properties box, reading time
and, on an ayah, its tag chips.

A surah's `index.md`: its picture, `# Al-Baqarah البقرة`, a line with the
English and Urdu names, a quote block (place, neighbours, the eight most
frequent themes, each linked to `tags/<key>#surah-N`, the surah's ayaat on
that theme's page), every theme folded in `<details class="surah-themes">`
when there are more, then `## Ayaat`: the Bismillah where the surah has one,
and one list item per ayah, a line each:

```
- [[2_255|255]] <span lang="ar" id="255"><span data-script="madani">…</span><span data-script="indopak">…</span></span>
  <span lang="en">…</span>
  <span lang="ur">…</span>
  [[tags/tawheed|Tawheed]] · [[tags/asma_ul_husna|Asma ul Husna]]
```

The Arabic's id is the ayah's number, so `index#255` lands on it; an ayah's
page links back that way. It holds the ayah in both editions the site switches
between, Madani and Indo-Pak (`tadabbur/mushaf.py`), each exactly as its
edition has it: a test checks every ayah of both against its source. Indo-Pak
numbers Al-Fatihah with the Bismillah unnumbered (1:2 ends ۝١), and its 1:1,
with its unnumbered end sign, is the Bismillah over a surah: both as published
(owner's choice, 2026-10-25). Obsidian shows both editions side by side.
Wikilinks stay outside HTML tags, where Obsidian
would print them as text.

An ayah's note: `# Al-Baqarah 2:255` (plain text: the site's contents list and
Obsidian's outline print a heading's markup as written), a line linking to the
ayah in its surah's text, its themes with their counts (`theme_block`), Prev, the player and Next on one line
(`ayah_notes.step_links`, an empty `<span>` for a missing neighbour), the
reciter, `## Arabic` (a `<p lang="ar">` holding both editions, the same way;
over a surah's first ayah, a Bismillah paragraph too), `## English (…)`, `## Urdu (…)`,
the Names of Allah and the people in it (`who_block`; both blocks are
`<div class="ayah-links">`, which the site moves beside the ayah on a desktop),
then each tafsir in `<details class="tafsir">`. A tafsir passage that covers
several ayaat is on every one of them, whole, under "This commentary is for
ayaat 2:1 to 2:5." (`data._passage`); until 2026-10-16 only its first ayah
carried it and the rest linked back. The Connections section, which
repeated Prev and Next and held a placeholder, is gone.

Links between these notes must use the **full vault path**,
`[[The Quran/2 - The Cow/index|…]]`, from `data.Surah.index_path`. 114 notes
are named `index`, so a bare `[[index]]` is ambiguous and the site resolves it
to the front page.

The surah index takes a personal section (`notes.SURAH_PERSONAL`); the other
indexes are pure navigation, rebuilt wholesale with `write_plain`.

---

## No Emoji in Notes

Generated notes carry no emoji: not in headings, not in the personality type
and path labels, not in the front page or the folder indexes. A colour emoji
font paints its own colours over the page, which fights the site's palette, and
every one of those labels already says what it means in English and Urdu.
`tests/test_generator.py` fails if an emoji reaches a note, a scaffolding
default, or an index.

The headings a reader owns are the exception, and only because they are theirs.
`notes.is_untouched_scaffolding` replaces a personal section that is still bare
generator headings — including the old `## Tafsir Notes` shape — with the
current scaffolding. A section with any writing in it is preserved exactly,
emoji and all.

---

## Frontmatter Values

`notes.frontmatter` writes values exactly as given, so anything free-text goes
through `notes.quote()` first. A value that opens with a YAML indicator changes
what the line means: surah 80's transliteration is `'Abasa`, and unquoted that
apostrophe starts a quoted scalar that never closes — which fails the entire
site build, not just that one note.

---

## Knowledge Graph Files

These are the files most commonly edited during study work.

### `quranConnections.py`
- `THEMES` — the one tag vocabulary: `(category, title, urdu, description)`.
  Ayaat, personalities and Asma notes may only use keys from here.
- `RETIRED_TAGS` — old names and the theme that replaced them. Never reuse one.
- `RELATED_TOPICS` — cross-theme relationships
- `AYAH_TAGS` — built from `ayah_tags/` (don't edit it here)

### `ayah_tags/sNNN.py`
One file per surah: `STATUS` (`todo` / `seed` / `deep`) and
`TAGS = {ayah_number: [theme keys]}`.

```python
# In ayah_tags/s018.py:
TAGS = {
    28: ["dhikr", "taqwa"],   # add or edit the ayah's list
}
```

Rules, changelog and status are in `TAGGING_PROGRESS.md`. After any tag change
run `python tag_audit.py` (`--write` refreshes the progress table,
`--surah N` prints a surah with its tags).

### `data/quran_personalities.json`
Fields: `id`, `name_arabic`, `name_english`, `name_urdu`, `also_known_as`,
`type`, `path`, `path_reason`, `era`, `mentioned_in`, `named_as`,
`not_the_name` (optional), `story`, `story_summary`, `urdu_summary`,
`lessons`, `connections`, `tags`

**A person's ayaat** (`personalities.references`) are `mentioned_in`, plus
every ayah in the Quran that says the name (`named_as`), plus every ayah
tagged with the person's own `story` theme (story_nuh; `null` for those
without one). None is left out (owner, 2026-10-25: "Children of Adam" is about
Adam in a way, "Isa son of Maryam" about both); the site's switch shows the
named ones or the rest. `not_the_name` lists, by "surah:ayah", the ayaat
where a word of the name is spelt, harakat and all, like an ordinary word, with
what it means there: يَحۡيَىٰ "he lives" (Yahya), هُود "Jews" (Hud), صَٰلِح
"righteous" (Salih), عَاد "returns" (Aad), مَٰلِك "Sovereign" (Malik). Each was
read (2026-10-25), and the named counts then match the Quran's own (Yahya 5,
Hud 7, Salih 9, Aad 23); a test holds them. Spellings the harakat already
separate need no entry: `plain` keeps the dagger alif (قَٰرُون Qarun, قُرُون
"generations") and takes only a written يَٰ as the vocative (يَزِيدُ is not "O
Zayd"). A new form must be checked the same way: run `named.everywhere` on it
and read every ayah it finds.

The Personalities page's number is the named ayaat (`named_count`); a note
lists all of `references`.

**named_as:** the words the Quran uses for the figure's name, spelt as the
Madani text spells them without harakat or hamza, the dagger alif kept as an
alif (`named.plain`), grouped under the name they spell: `{"Ibrahim":
["ابراهيم", "ابراهم"]}`. An ayah whose Arabic has one of them, with an
attached و ف ب ل ك or a written يَٰ, is marked "Named" on the note
(`tadabbur/named.py`). `{}` means the Quran never names them. A figure the
Quran calls by more than one name has a group for each (Isa and al-Masih;
Yunus, Dhun-Nun and Sahib al-Hut; Muhammad and Ahmad; Ilyas and Il-Yasin;
Harut and Marut; the people, family and brothers of Lut), and the line over
their ayaat says how often each is used: "as Isa 25 times and al-Masih 11
times" (owner, 2026-10-25). Two spellings of one name stay in one group. A
test fails on a form that is not plain or occurs nowhere in the Quran.

**Tags:** `THEMES` keys only, including the figure's `story_*` tag.
Path and type are fields, not tags.
**Connections** must match existing `id` values or the link breaks.

### `data/asma_ul_husna.json`
99 entries. Fields: `number`, `arabic`, `transliteration`, `english`, `urdu`,
`root`, `root_meaning`, `category`, `explanation`, `urdu_explanation`,
`daily_life`, `quran_occurrences`, `key_ayaat`, `named_as`, `not_the_name`,
`named_only_in`, `tags`
(`asma_ul_husna` + `THEMES` keys)

**named_as, not_the_name, named_only_in:** where the Quran uses the Name for
Allah (`asma_notes.uses`). `named_as` is the word's dictionary form in
`data/words/words.tsv`; `not_the_name` the ayaat where that word is about
something else, with what (9:128 the Prophet). A word mostly about other things
has its ayaat in `named_only_in` instead. "No wali besides Allah" counts. Every
place was read once, 2026-12-27.
**quran_occurrences** is the number of those uses; a test compares the two. 0
means the Quran has the meaning, never the Name; the site shows a dash. The
"Named" marks on a Name's note and the Names listed on an ayah's note come from
the same uses, so an ayah lists every Name in it.

---

## Note Filename Formats

```
The Quran/{surah} - {english_name}/                  → The Quran/2 - The Cow/ (surah folder)
{surah}_{ayah}.md                                    → 2_255.md
[[2_255]]                                            → the wikilink form

{number} - {transliteration} {arabic}.md             → 10 - Al-Jabbar ٱلْجَبَّار.md
{name_english} — {name_arabic}.md                    → Abu Bakr As-Siddiq — أَبُو بَكْر.md
```

Built by `data.Surah.note_name()`, `asma_notes.note_name()` and
`personalities.note_name()`. A note's filename is its wikilink target and its
URL on the site, so the published site's links depend on all three. Ayah notes
take their page title from the `title` frontmatter
(`data.Surah.display_name()`, `Al-Baqarah 2:255`) instead.

Anything that finds notes by path has to follow a rename too: canvases store
vault paths, which `assets.relink_canvas` moves from the old layouts.
The Quran page links each surah's `index` note by its full path. The surah
cards it held until 2026-10-16 (`explore.QURAN_BASE`) are kept only so
`layout.migrate` still recognises a `Quran.base` they once wrote.

Renaming a note type means moving the existing files, not writing new ones
beside them — `notes.rename_note` does that, so the reader's personal section
travels with the note. The Names of Allah were renamed this way once already,
from `10 - ٱلْجَبَّار.md`; that migration stays in `asma_notes.generate()`
until every vault has been rebuilt at least once.

---

## Audio — Global Ayah Numbers

`cdn.islamic.app` uses a single number 1–6236 across all surahs.
Use `global_ayah(surah, ayah)` from `tadabbur/audio.py`.

```python
global_ayah(1, 1)    →  1      # Al-Fatihah 1:1
global_ayah(2, 255)  →  262    # Ayat al-Kursi
global_ayah(114, 6)  →  6236   # last ayah
```

---

## Common Tasks

| Task | What to change |
|------|---------------|
| Add thematic tag to an ayah | `ayah_tags/sNNN.py`, then `python tag_audit.py` |
| Add a new theme / category | `THEMES` + `RELATED_TOPICS` in `quranConnections.py` |
| Continue the deep tagging pass | follow `TAGGING_PROGRESS.md` |
| Add/fix a personality | `data/quran_personalities.json` |
| Add/fix an Asma note | `data/asma_ul_husna.json` |
| Rebuild the word table | `python words_table.py --fetch`; read it with `tadabbur/words.py` |
| Add a missing Urdu word | Write it in the `urdu` column of `data/words/urdu_missing.tsv`, then run the generator |
| Change any setting | `.env` (see `.env.example`) |
| Change what a note looks like | the matching `tadabbur/*_notes.py` builder |
| Rename a note type | build the name in one place, then call `notes.rename_note` before writing |
| Add a new kind of note | new module in `tadabbur/`, add it to `ALL_PARTS` in `main.py` |
| Regenerate everything | `python main.py` |

---

## What NOT to Do

- Do not edit any file inside the vault (`../Tadabbur/`) directly
- Do not restructure `/data` or rename any data file
- Do not write notes except through `tadabbur/notes.py:write_note`
- Do not delete or modify the `<!-- GENERATED:START/END -->` sentinels
- Do not commit `data/audio/` or `data/AlafasyAudio/` — licensed, local only
- Do not change `global_ayah()` logic — verified against all 6,236 ayaat
- Do not change the ayah filename format — Quartz links depend on it
- Do not put emoji in a generated note, heading or index
