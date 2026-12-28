"""
Smoke tests for the generator.

Standard library only — run them with:

    python -m unittest discover tests

They cover the things that quietly break a published vault: the global ayah
numbering the CDN depends on, the note filename format the site's links are
built from, and the promise that hand-written sections survive a rebuild.
"""

import re
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

import config
import html
import quranConnections as connections
import words_table
from tadabbur import (asma_notes, assets, audio, ayah_list, ayah_notes, data, explore,
                      layout, mushaf, named, notes, personalities, sources, surah_index,
                      themes, word_pages, words)


class GlobalAyahNumbering(unittest.TestCase):
    """The CDN addresses ayaat 1–6236; a shift here silently mismatches audio."""

    def test_known_landmarks(self):
        self.assertEqual(audio.global_ayah(1, 1), 1)
        self.assertEqual(audio.global_ayah(1, 7), 7)
        self.assertEqual(audio.global_ayah(2, 1), 8)
        self.assertEqual(audio.global_ayah(2, 255), 262)
        self.assertEqual(audio.global_ayah(114, 6), 6236)

    def test_covers_every_ayah_exactly_once(self):
        seen = [
            audio.global_ayah(surah, ayah)
            for surah, count in enumerate(audio.AYAH_COUNTS, 1)
            for ayah in range(1, count + 1)
        ]
        self.assertEqual(seen, list(range(1, 6237)))

    def test_counts_agree_with_chapter_data(self):
        for surah in data.SURAHS.values():
            self.assertEqual(
                audio.AYAH_COUNTS[surah.number - 1],
                surah.total_ayaat,
                f"ayah count mismatch for surah {surah.number}",
            )


class AudioModes(unittest.TestCase):
    def test_api_url_uses_global_number(self):
        config.AUDIO_MODE = "api"
        self.assertIn("/262.mp3", audio.audio_url(2, 255))

    def test_local_layouts(self):
        config.AUDIO_LOCAL_LAYOUT = "flat"
        self.assertEqual(audio.local_filename(2, 255), "002255.mp3")
        config.AUDIO_LOCAL_LAYOUT = "nested"
        self.assertEqual(audio.local_filename(2, 255), "002/255.mp3")

    def tearDown(self):
        config.AUDIO_MODE = "api"
        config.AUDIO_LOCAL_LAYOUT = "flat"


class Configuration(unittest.TestCase):
    def test_rejects_unknown_audio_mode(self):
        config.AUDIO_MODE = "carrier-pigeon"
        with self.assertRaises(config.ConfigError):
            config.validate()

    def test_r2_requires_a_base_url(self):
        config.AUDIO_MODE, config.AUDIO_R2_BASE_URL = "r2", ""
        with self.assertRaises(config.ConfigError):
            config.validate()

    def tearDown(self):
        config.AUDIO_MODE = "api"


class NoteFilenames(unittest.TestCase):
    """The published site links to these names; the format is load-bearing."""

    def test_ayah_note_name(self):
        self.assertEqual(data.SURAHS[2].note_name(255), "2_255")

    def test_wikilink_round_trip(self):
        self.assertEqual(data.wikilink(2, 255), "[[2_255]]")

    def test_ayah_display_name(self):
        self.assertEqual(data.SURAHS[2].display_name(255), "Al-Baqarah 2:255")

    def test_folder_name_has_no_arabic(self):
        self.assertEqual(data.SURAHS[2].folder_name, "2 - The Cow")

    def test_surah_folder_sits_under_the_quran(self):
        self.assertEqual(data.SURAHS[2].folder, "The Quran/2 - The Cow")
        self.assertEqual(data.SURAHS[2].index_path, "The Quran/2 - The Cow/index")


class PersonalSectionSurvival(unittest.TestCase):
    """Every note type must carry the reader's own writing across a rebuild."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def _rebuild_keeps(self, filename, generated, default):
        notes.write_note(self.folder, filename, generated, default)

        note = self.folder / filename
        note.write_text(note.read_text(encoding="utf-8") + "\nMY OWN WORDS\n",
                        encoding="utf-8")

        notes.write_note(self.folder, filename, generated, default)
        return note.read_text(encoding="utf-8")

    def test_ayah_note(self):
        surah = data.SURAHS[2]
        generated = ayah_notes.build(
            surah, 255,
            {"arabic": "a", "urdu": "u", "english": "e", "tafsir": "t", "tazkirul": "z"},
        )
        self.assertIn("MY OWN WORDS",
                      self._rebuild_keeps("ayah.md", generated, notes.AYAH_PERSONAL))

    def test_asma_note(self):
        generated = asma_notes.build(data.asma_ul_husna[0], data.asma_ul_husna)
        self.assertIn("MY OWN WORDS",
                      self._rebuild_keeps("asma.md", generated, notes.ASMA_PERSONAL))

    def test_personality_note(self):
        generated = personalities.build(data.personalities[0], data.personalities)
        self.assertIn("MY OWN WORDS",
                      self._rebuild_keeps("person.md", generated,
                                          notes.PERSONALITY_PERSONAL))


class FrontmatterIsParseableYaml(unittest.TestCase):
    """
    A frontmatter value that starts with a YAML indicator fails the whole site
    build, not just its own note — surah 80's transliteration is 'Abasa.
    """

    def _frontmatter(self, note: str) -> dict:
        import re
        block = note.split("---", 2)[1]
        fields = {}
        for line in block.strip().splitlines():
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            # A JSON array and a list of class names: deliberately YAML flow lists.
            if key in ("tags", "cssclasses"):
                fields[key] = value
                continue
            if value.startswith('"'):
                self.assertTrue(value.endswith('"'), line)
                value = value[1:-1]
            else:
                self.assertNotIn(value[:1], "'\"-?,[{#&*!|>%@`", line)
            fields[key] = value
        return fields

    def test_every_surah_index(self):
        for number in range(1, data.SURAH_COUNT + 1):
            fields = self._frontmatter(surah_index.build(data.SURAHS[number]))
            self.assertEqual(fields["type"], data.SURAHS[number].type)

    def test_apostrophe_transliteration_is_quoted(self):
        note = surah_index.build(data.SURAHS[80])
        self.assertIn('transliteration: "\'Abasa"', note)

    def test_every_asma_note(self):
        for name in data.asma_ul_husna:
            self._frontmatter(asma_notes.build(name, data.asma_ul_husna))

    def test_quote_escapes_its_own_delimiters(self):
        self.assertEqual(notes.quote('a "b" c'), '"a \\"b\\" c"')


class AyahNote(unittest.TestCase):
    """
    The verse first: a head, the steps either side of the player, the three
    texts, the themes by name, then the tafsirs folded.
    """

    TEXTS = {"arabic": "ARABIC", "urdu": "URDU", "english": "ENGLISH",
             "tafsir": "TAFSIR", "tazkirul": "TAZKIRUL"}

    def _note(self, surah, ayah):
        return ayah_notes.build(data.SURAHS[surah], ayah, self.TEXTS)

    def _steps(self, surah, ayah):
        line = ayah_notes.step_links(data.SURAHS[surah], ayah)
        return re.sub(r"<audio[^>]*></audio>", "PLAYER", line)

    def test_steps_read_prev_player_next(self):
        self.assertEqual(self._steps(11, 7), "[[11_6|Prev 11:6]] PLAYER [[11_8|Next 11:8]]")

    def test_edges_keep_an_empty_slot(self):
        self.assertEqual(self._steps(1, 1), "<span></span> PLAYER [[1_2|Next 1:2]]")
        self.assertEqual(self._steps(1, 7), "[[1_6|Prev 1:6]] PLAYER <span></span>")

    def test_head_names_the_surah_and_links_back_into_its_text(self):
        note = self._note(2, 255)
        self.assertIn("\n# Al-Baqarah 2:255\n", note)
        self.assertIn("[[The Quran/2 - The Cow/index#255|The Cow]] "
                      '<span lang="ur">گائے</span> · <span lang="ar">البقرة</span>', note)
        self.assertIn("Ayah 255 of 286", note)

    def test_texts_come_in_order_before_the_tafsirs(self):
        note = self._note(2, 255)
        order = [note.index(text) for text in ("## Themes", "ARABIC", "ENGLISH", "URDU",
                                                "## Names of Allah", "TAFSIR", "TAZKIRUL")]
        self.assertEqual(order, sorted(order))
        self.assertLess(note.index("## Themes"), note.index("## Arabic"))

    def test_an_ayah_leads_to_its_themes_names_and_people(self):
        note = self._note(2, 255)
        self.assertRegex(note, r"- \[\[tags/tawheed\|Tawheed\]\] <span class=\"count\">[\d,]+ ")
        self.assertIn("|Al-Qayyum ٱلْقَيُّوم]]", note)
        self.assertNotIn("## Personalities", note)
        musa = self._note(2, 51)
        self.assertIn("## Personalities", musa)
        self.assertIn("[[Musa (Moses) — مُوسَى|", musa)
        self.assertNotIn("## Names of Allah", musa)

    def test_every_ayah_a_name_or_a_person_lists_links_back(self):
        """The list replaced the site's backlinks on an ayah's page."""
        for name in data.asma_ul_husna:
            refs = {tuple(ref) for ref in name["key_ayaat"]} | set(asma_notes.uses(name))
            for ref in refs - asma_notes.not_the_name(name):
                self.assertIn(name, ayah_notes._names_by_ayah()[ref])
        for person in data.personalities:
            for ref in personalities.references(person):
                self.assertIn(person, ayah_notes._people_by_ayah()[tuple(ref)])

    def test_tafsirs_are_folded(self):
        note = self._note(2, 255)
        self.assertEqual(note.count('<details class="tafsir">'), 2)
        self.assertEqual(note.count("</details>"), 2)

    def test_tells_the_site_it_draws_its_own_head(self):
        self.assertIn("\ncssclasses: [ayah]\n", self._note(2, 255))

    def test_no_placeholder_connections(self):
        note = self._note(2, 255)
        self.assertNotIn("add links here", note)
        self.assertNotIn("## Connections", note)


class TafsirPassages(unittest.TestCase):
    """Bayan ul Quran explains some ayaat together; each ayah note must say where."""

    def test_passage_start_carries_text_and_its_reach(self):
        tafsir = data.load_tafsir(1, 6)
        self.assertTrue(tafsir.startswith("_This commentary is for ayaat 1:6 and [[1_7|1:7]]._"))
        self.assertIn("اِہْدِنَا", tafsir)

    def test_every_ayah_of_a_passage_carries_it_whole(self):
        later = data.load_tafsir(1, 7)
        self.assertTrue(later.startswith("_This commentary is for ayaat [[1_6|1:6]] and 1:7._"))
        self.assertEqual(later.split("\n\n", 1)[1], data.load_tafsir(1, 6).split("\n\n", 1)[1])

    def test_no_link_across_surahs(self):
        # quran.com chains 13:1 onto 12:111's commentary, which is about 12:111.
        self.assertIn("no separate commentary", data.load_tafsir(13, 1))

    def test_single_ayah_is_just_text(self):
        self.assertFalse(data.load_tafsir(2, 255).startswith("_"))

    def test_tazkirul_repeats_become_one_passage(self):
        # The source repeats 2:1-5's passage on all five ayaat.
        self.assertTrue(data.load_tazkirul(2, 1).startswith(
            "_This commentary is for ayaat 2:1 to [[2_5|2:5]]._"))
        text = data.load_tazkirul(2, 1).split("\n\n", 1)[1]
        for ayah in range(2, 6):
            self.assertEqual(data.load_tazkirul(2, ayah).split("\n\n", 1)[1], text)
        self.assertIn("[[2_1|2:1]] to [[2_5|2:5]]", data.load_tazkirul(2, 3))
        self.assertNotIn("2:5", data.load_tazkirul(2, 6).split("\n\n", 1)[0])

    def test_tazkirul_paragraphs_are_separate(self):
        self.assertNotRegex(data.load_tazkirul(2, 1), r"[^\n]\n[^\n]")


class SurahIndexNote(unittest.TestCase):
    """The folder page for a surah: identity, themes, and every ayah in order."""

    def setUp(self):
        self.note = surah_index.build(data.SURAHS[2])

    def test_names_the_surah_three_ways(self):
        for text in ("Al-Baqarah", "The Cow", "البقرة", "گائے"):
            self.assertIn(text, self.note)

    def test_links_every_ayah_in_order(self):
        import re
        numbers = [int(n) for n in re.findall(r"\[\[2_(\d+)\|\d+\]\]", self.note)]
        self.assertEqual(numbers, list(range(1, 287)))

    def test_neighbour_links_use_full_vault_paths(self):
        """A bare [[index]] is ambiguous — 114 notes carry that name."""
        self.assertIn("[[The Quran/1 - The Opener/index|", self.note)
        self.assertIn("[[The Quran/3 - Family of Imran/index|", self.note)

    def test_first_and_last_surah_have_one_neighbour(self):
        self.assertNotIn("← ", surah_index.build(data.SURAHS[1]))
        self.assertNotIn(" →", surah_index.build(data.SURAHS[114]))

    def test_head_names_the_most_frequent_themes(self):
        themes = surah_index.theme_counts(2)
        self.assertGreater(len(themes), surah_index.THEME_LIMIT)
        head = self.note.split("## Ayaat", 1)[0].split("<details", 1)[0]
        self.assertEqual(head.count("#surah-2|"), surah_index.THEME_LIMIT)
        self.assertEqual([c for _k, c in themes], sorted((c for _k, c in themes), reverse=True))

    def test_every_theme_is_folded_under_the_head(self):
        folded = self.note.split('<details class="surah-themes">', 1)[1].split("</details>", 1)[0]
        self.assertEqual(folded.count("#surah-2|"), len(surah_index.theme_counts(2)))

    def test_a_short_list_needs_no_fold(self):
        short = next(n for n in data.SURAHS
                     if 0 < len(surah_index.theme_counts(n)) <= surah_index.THEME_LIMIT)
        self.assertNotIn("surah-themes", surah_index.build(data.SURAHS[short]))

    def test_holds_the_whole_text(self):
        for ayah in (1, 255, 286):
            key = str(2)
            self.assertIn(f'<span lang="ar" id="{ayah}">{mushaf.spans(mushaf.texts(2, ayah))}</span>',
                          self.note)
            self.assertIn(f'<span lang="en">{data.english_text(2, ayah)}</span>', self.note)
            self.assertIn(f'<span lang="ur">{data.urdu[key][ayah - 1]["text"]}</span>', self.note)

    def test_bismillah_once_over_the_text_where_the_surah_has_one(self):
        self.assertEqual(self.note.count('class="bismillah"'), 1)
        self.assertIn(mushaf.spans(mushaf.bismillah()), self.note)
        self.assertNotIn('class="bismillah"', surah_index.build(data.SURAHS[1]))
        self.assertNotIn('class="bismillah"', surah_index.build(data.SURAHS[9]))

    def test_tells_the_site_it_draws_its_own_head(self):
        self.assertIn("\ncssclasses: [surah]\n", self.note)


class HomeAndSectionPages(unittest.TestCase):
    """
    The home page offers four ways in, the same four the site's left panel
    shows; the Quran's page holds the surah cards.
    """

    def setUp(self):
        self.vault = Path(tempfile.mkdtemp())
        self.original_vault, config.VAULT_PATH = config.VAULT_PATH, self.vault

        explore.write_index()
        explore.write_quran_index()

        self.home = (self.vault / "index.md").read_text(encoding="utf-8")
        self.quran = (self.vault / "The Quran" / "index.md").read_text(encoding="utf-8")

    def tearDown(self):
        config.VAULT_PATH = self.original_vault

    def test_home_offers_the_four_ways_in_order(self):
        cards = re.findall(r"^- \[\[([^|]+)\|([^\]]+)\]\]", self.home, re.MULTILINE)
        self.assertEqual(cards, [("The Quran/index", "The Quran"),
                                 ("tags/index", "Themes"),
                                 ("Asma Ul Husna/index", "Asma Ul Husna"),
                                 ("Personalities/index", "Personalities")])

    def test_cards_come_before_the_meaning_of_the_word(self):
        self.assertLess(self.home.index("[[tags/index|Themes]]"),
                        self.home.index("**Tadabbur**"))

    def test_each_card_shows_three_entries_of_its_section(self):
        cards = re.split(r"^(?=- \[\[)", self.home, flags=re.MULTILINE)[1:]
        self.assertEqual(len(cards), 4)
        for card in cards:
            entries = re.findall(r"^    - \[\[[^|\]]+\|[^\]]+\]\] <span class=\"counts?\">",
                                 card, re.MULTILINE)
            self.assertEqual(len(entries), 3, card)

    def test_an_entry_says_the_number_its_own_page_says(self):
        ayaat = themes.ayah_counts()
        for key in explore.THEME_EXAMPLES:
            title = connections.THEMES[key][1]
            self.assertIn(f"[[tags/{key}|{title}]] "
                          f'<span class="count">{ayaat[key]:,} <span class="unit">ayaat</span>',
                          self.home)
        people = {person["id"]: person for person in data.personalities}
        for key in explore.PERSON_EXAMPLES:
            person = people[key]
            named = personalities.named_count(person)
            self.assertIn(f"[[{personalities.note_name(person)}|{person['name_english']}]] "
                          + notes.named_counts(named, personalities.ayah_count(person) - named),
                          self.home)
        names = {name["transliteration"]: name for name in data.asma_ul_husna}
        for key in explore.NAME_EXAMPLES:
            self.assertIn(f"[[{asma_notes.note_name(names[key])}|{key}]] "
                          f'<span class="count">{names[key]["quran_occurrences"]:,} ',
                          self.home)

    def test_home_prose_has_no_em_dash(self):
        # A person's note is named "Musa (Moses) — مُوسَى"; that is a link's
        # target, not prose.
        prose = re.sub(r"\[\[[^|\]]+\|", "[[", self.home)
        self.assertNotIn("—", prose)

    def test_home_no_longer_carries_the_theme_tables(self):
        self.assertNotIn("](tags/", self.home)
        self.assertNotIn("| Topic |", self.home)

    def test_quran_page_is_a_listing_of_every_surah_in_order(self):
        self.assertIn('title: "The Quran"', self.quran)
        self.assertIn("cssclasses: [index-page, surahs-index]", self.quran)
        self.assertNotIn("```base", self.quran)
        numbers = [int(n) for n in re.findall(r'^- <span class="num">(\d+)</span> ',
                                              self.quran, re.MULTILINE)]
        self.assertEqual(numbers, list(range(1, data.SURAH_COUNT + 1)))

    def test_a_surah_line_says_what_the_site_arranges_by(self):
        self.assertIn('- <span class="num">2</span> [[The Quran/2 - The Cow/index|Al-Baqarah]] '
                      '<span lang="ar">البقرة</span> <span class="count">286 '
                      '<span class="unit">ayaat</span></span> <small>The Cow · '
                      '<span class="rev" data-rank="2">Medinan</span> · ', self.quran)

    def test_no_emoji(self):
        for page, where in ((self.home, "home page"), (self.quran, "Quran page")):
            found = NoEmojiInGeneratedNotes.EMOJI.findall(page)
            self.assertEqual(found, [], f"{where} contains {found}")


class ThemesSection(unittest.TestCase):
    """One note per theme under tags/, and one page listing them all."""

    def setUp(self):
        self.vault = Path(tempfile.mkdtemp())
        self.original_vault, config.VAULT_PATH = config.VAULT_PATH, self.vault
        (self.vault / "tags").mkdir()
        (self.vault / "tags" / "retired_theme.md").write_text("old", encoding="utf-8")
        themes.generate()
        self.page = (self.vault / "tags" / "index.md").read_text(encoding="utf-8")

    def tearDown(self):
        config.VAULT_PATH = self.original_vault

    def _fields(self, key):
        note = (self.vault / "tags" / f"{key}.md").read_text(encoding="utf-8")
        return note.split("---")[1], note.split("---", 2)[2]

    def test_every_theme_has_a_note_named_by_its_key(self):
        """The site serves a theme at /tags/<key>, so the file name is the key."""
        written = {note.stem for note in (self.vault / "tags").glob("*.md")}
        self.assertEqual(written, set(connections.THEMES) | {"index"})

    def test_a_note_carries_the_theme_and_its_description(self):
        fields, body = self._fields("tawheed")
        self.assertIn('\ntitle: "Tawheed"\n', fields)
        self.assertIn("\ncategory: Belief\n", fields)
        self.assertIn(f"\nnotes: {themes.theme_counts()['tawheed']}\n", fields)
        self.assertIn(connections.THEMES["tawheed"][3], body)

    def test_a_note_has_no_fields_left_from_the_old_table(self):
        """`theme` and `order` only fed the table the Themes page used to be."""
        fields, _ = self._fields("tawheed")
        self.assertNotRegex(fields, r"(?m)^(theme|order):")

    def _sections(self):
        """The page's categories in order, each with its lines."""
        sections, current = {}, None
        for line in self.page.splitlines():
            if line.startswith("## "):
                current = sections.setdefault(line[3:], [])
            elif line.startswith("- ") and current is not None:
                current.append(line)
        return sections

    def test_page_lists_every_theme_once_under_its_category_in_order(self):
        """The order THEMES declares is the curated one, for categories and themes."""
        expected = {}
        for key, theme in connections.THEMES.items():
            expected.setdefault(theme[0], []).append(key)
        listed = {
            category: [re.match(r"- \[\[tags/([^|]+)\|", line).group(1) for line in lines]
            for category, lines in self._sections().items()
        }
        self.assertEqual(list(listed), list(expected))
        self.assertEqual(listed, expected)

    def test_a_line_carries_name_urdu_count_and_description(self):
        category, title, urdu, description = connections.THEMES["tawheed"]
        ayaat = themes.ayah_counts()["tawheed"]
        self.assertIn(
            f"- [[tags/tawheed|{title}]] "
            f'<span lang="ur">{urdu}</span> '
            f'<span class="count">{ayaat} <span class="unit">ayaat</span></span> '
            f"<small>{description}</small>",
            self._sections()[category],
        )

    def test_the_count_is_ayaat_only(self):
        """Personality and Name notes carry themes too, and are not ayaat."""
        ayaat, everything = themes.ayah_counts(), themes.theme_counts()
        self.assertTrue(all(ayaat[key] <= everything[key] for key in ayaat))
        self.assertEqual(
            ayaat["tawheed"],
            sum("tawheed" in tags for tags in connections.AYAH_TAGS.values()),
        )

    def test_one_ayah_is_not_called_ayaat(self):
        self.assertIn('1 <span class="unit">ayah</span>', themes.index_line("tawheed", 1))

    def test_every_line_leads_with_latin_text(self):
        """A line that opens with Urdu would be laid out right to left."""
        for lines in self._sections().values():
            for line in lines:
                self.assertRegex(line, r"^- \[\[tags/[a-z_0-9]+\|")

    def test_page_is_plain_lists_marked_for_the_site(self):
        self.assertIn("title: Themes", self.page)
        self.assertIn("cssclasses: [index-page, themes-index]", self.page)
        self.assertNotIn("```base", self.page)
        self.assertIn(themes.COUNTS_NOTE, self.page)

    def test_titles_with_an_ampersand_are_quoted(self):
        fields, _ = self._fields("rahmah")
        self.assertIn('\ntitle: "Mercy & Forgiveness"\n', fields)

    def test_a_retired_theme_loses_its_note(self):
        self.assertFalse((self.vault / "tags" / "retired_theme.md").exists())

    def test_no_emoji(self):
        found = NoEmojiInGeneratedNotes.EMOJI.findall(self.page)
        self.assertEqual(found, [], f"themes page contains {found}")


class NoEmojiInGeneratedNotes(unittest.TestCase):
    """
    Notes are read as text, and a colour emoji font paints its own colours over
    the page. Anything pictorial stays out of what the generator writes.
    """

    EMOJI = re.compile(
        "[\U0001F000-\U0001FAFF\U0001F1E6-\U0001F1FF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]"
    )

    def _assert_clean(self, note: str, where: str):
        found = self.EMOJI.findall(note)
        self.assertEqual(found, [], f"{where} contains {found}")

    def test_ayah_note(self):
        self._assert_clean(ayah_notes.build(
            data.SURAHS[2], 255,
            {"arabic": "a", "urdu": "u", "english": "e", "tafsir": "t", "tazkirul": "z"},
        ), "ayah note")

    def test_every_asma_note(self):
        for name in data.asma_ul_husna:
            self._assert_clean(asma_notes.build(name, data.asma_ul_husna),
                               asma_notes.note_name(name))

    def test_every_personality_note(self):
        for person in data.personalities:
            self._assert_clean(personalities.build(person, data.personalities),
                               personalities.note_name(person))

    def test_every_surah_index(self):
        for number in range(1, data.SURAH_COUNT + 1):
            self._assert_clean(surah_index.build(data.SURAHS[number]), f"surah {number}")

    def test_scaffolding_defaults(self):
        for default in (notes.AYAH_PERSONAL, notes.PERSONALITY_PERSONAL,
                        notes.ASMA_PERSONAL, notes.SURAH_PERSONAL):
            self._assert_clean(default, "scaffolding")


class ScaffoldingRefresh(unittest.TestCase):
    """
    The 6,400 notes already in the vault carry the old emoji headings in their
    personal section, which is preserved verbatim on every run. Untouched
    scaffolding is the one part safe to replace.
    """

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def _rebuild(self, personal: str) -> str:
        note = self.folder / "note.md"
        note.write_text(f"generated\n{config.SENTINEL_END}{personal}", encoding="utf-8")
        notes.write_note(self.folder, "note.md",
                         f"generated\n{config.SENTINEL_END}", notes.AYAH_PERSONAL)
        return note.read_text(encoding="utf-8")

    def test_old_emoji_scaffolding_is_replaced(self):
        rebuilt = self._rebuild("\n## 📝 Tafsir Notes\n\n")
        self.assertNotIn("📝", rebuilt)
        self.assertIn("## Tafsir Notes", rebuilt)

    def test_retired_multi_heading_scaffolding_is_replaced(self):
        rebuilt = self._rebuild(
            "\n## 📝 Tafsir Notes\n\n\n## 💡 Personal Reflection\n\n\n## 🔗 Thematic Links\n\n")
        self.assertNotIn("Personal Reflection", rebuilt)
        self.assertIn("## Tafsir Notes", rebuilt)

    def test_a_reader_s_words_are_never_touched(self):
        rebuilt = self._rebuild("\n## 📝 Tafsir Notes\n\nMY OWN WORDS\n")
        self.assertIn("MY OWN WORDS", rebuilt)
        self.assertIn("## 📝 Tafsir Notes", rebuilt)

    def test_a_reader_s_own_heading_is_never_touched(self):
        rebuilt = self._rebuild("\n## My questions\n\n")
        self.assertIn("## My questions", rebuilt)


class Sentinels(unittest.TestCase):
    """Both markers must be present, in order, or preservation cannot work."""

    def _assert_well_formed(self, note: str):
        start = note.find(config.SENTINEL_START)
        end = note.find(config.SENTINEL_END)
        self.assertNotEqual(start, -1, "missing GENERATED:START")
        self.assertNotEqual(end, -1, "missing GENERATED:END")
        self.assertLess(start, end, "sentinels are out of order")

    def test_ayah(self):
        self._assert_well_formed(ayah_notes.build(
            data.SURAHS[1], 1,
            {"arabic": "a", "urdu": "u", "english": "e", "tafsir": "t", "tazkirul": "z"},
        ))

    def test_every_asma_note(self):
        for name in data.asma_ul_husna:
            self._assert_well_formed(asma_notes.build(name, data.asma_ul_husna))

    def test_every_personality_note(self):
        for person in data.personalities:
            self._assert_well_formed(personalities.build(person, data.personalities))


class AsmaNoteNaming(unittest.TestCase):
    """The note name is the wikilink target, the page title and the sidebar label."""

    def test_number_transliteration_arabic(self):
        name = next(n for n in data.asma_ul_husna if n["number"] == 10)
        self.assertEqual(asma_notes.note_name(name), "10 - Al-Jabbar ٱلْجَبَّار")

    def test_every_related_link_resolves(self):
        """A related Name's link pointing at a note that is never written is a dead end."""
        written = {asma_notes.note_name(n) for n in data.asma_ul_husna}
        for name in data.asma_ul_husna:
            for other in asma_notes.related(name, data.asma_ul_husna):
                self.assertIn(asma_notes.note_name(other), written)


class RelatedNames(unittest.TestCase):
    """Same category, never itself, capped so a big category stays navigable."""

    def _category(self, title):
        return [n for n in data.asma_ul_husna if n["category"] == title]

    def test_small_category_links_all_siblings(self):
        group = self._category("Names of Peace & Security")
        self.assertEqual(len(asma_notes.related(group[0], data.asma_ul_husna)),
                         len(group) - 1)

    def test_lone_name_has_no_siblings(self):
        lone = self._category("Names of Holiness")[0]
        self.assertEqual(asma_notes.related(lone, data.asma_ul_husna), [])

    def test_large_category_is_capped(self):
        biggest = self._category("Names of Power & Sovereignty")[0]
        self.assertEqual(len(asma_notes.related(biggest, data.asma_ul_husna)),
                         asma_notes.RELATED_LIMIT)

    def test_never_links_itself(self):
        for name in data.asma_ul_husna:
            numbers = [o["number"] for o in asma_notes.related(name, data.asma_ul_husna)]
            self.assertNotIn(name["number"], numbers)
            self.assertEqual(len(numbers), len(set(numbers)))

    def test_every_name_is_reachable(self):
        """Wrapping large categories means no Name is left without inbound links."""
        linked = {o["number"]
                  for n in data.asma_ul_husna
                  for o in asma_notes.related(n, data.asma_ul_husna)}
        orphans = [n["number"] for n in data.asma_ul_husna
                   if n["number"] not in linked
                   and len(self._category(n["category"])) > 1]
        self.assertEqual(orphans, [])


class AsmaMasterIndex(unittest.TestCase):
    """The folder's own page. Without it the site lists the folder as raw files."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        asma_notes._write_master_index(data.asma_ul_husna, self.folder)
        self.index = (self.folder / "index.md").read_text(encoding="utf-8")

    def _sections(self, page=None):
        sections, current = {}, None
        for line in (page or self.index).splitlines():
            if line.startswith("## "):
                current = sections.setdefault(line[3:], [])
            elif line.startswith("- ") and current is not None:
                current.append(line)
        return sections

    def test_is_a_listing_page_with_one_title(self):
        """The site draws the title from the frontmatter; a heading here was a second one."""
        self.assertIn("\ntitle: Asma Ul Husna\n", self.index)
        self.assertIn("\ncssclasses: [index-page, names-index]\n", self.index)
        self.assertNotRegex(self.index, r"(?m)^# ")
        self.assertNotRegex(self.index, r"(?m)^\|")

    def test_lists_every_name_once_under_its_category(self):
        sections = self._sections()
        self.assertEqual(sum(len(lines) for lines in sections.values()),
                         len(data.asma_ul_husna))
        for name in data.asma_ul_husna:
            heading = asma_notes.category_heading(name["category"])
            link = f"[[{asma_notes.note_name(name)}|{name['transliteration']}]]"
            self.assertEqual(sum(link in line for line in sections[heading]), 1, link)

    def test_headings_drop_what_the_page_already_says(self):
        self.assertIn("Forgiveness & Mercy", self._sections())
        self.assertIn("The Hereafter", self._sections())
        self.assertFalse([h for h in self._sections() if h.startswith("Names of")])

    def test_names_run_in_traditional_order_within_a_category(self):
        for lines in self._sections().values():
            numbers = [int(re.search(r'class="num">(\d+)<', line).group(1)) for line in lines]
            self.assertEqual(numbers, sorted(numbers))

    def test_a_line_carries_what_the_site_lays_out(self):
        """Number, link, Arabic marked as Arabic, count with its unit, then the details."""
        line = asma_notes.index_line(next(n for n in data.asma_ul_husna if n["number"] == 2))
        self.assertRegex(line, r'^- <span class="num">2</span> \[\[2 - Ar-Rahman [^|]+\|Ar-Rahman\]\] '
                               r'<span lang="ar">[^<]+</span> '
                               r'<span class="count">57 <span class="unit">times</span></span> '
                               r'<small>The Most Gracious · <span lang="ur">[^<]+</span> · '
                               r'<span class="root">root <span lang="ar">ر-ح-م</span></span></small>$')

    def test_a_name_that_does_not_appear_has_a_dash(self):
        absent = next(n for n in data.asma_ul_husna if not n["quran_occurrences"])
        self.assertIn('<span class="count">– <span class="unit">meaning only</span></span>',
                      asma_notes.index_line(absent))

    def test_how_often_the_quran_has_a_name(self):
        """The count is the number of places, and each exclusion is a place
        where the word stands, or a key ayah."""
        for name in data.asma_ul_husna:
            with self.subTest(name["transliteration"]):
                self.assertEqual(len(asma_notes.uses(name)), name["quran_occurrences"])
                self.assertFalse(asma_notes.not_the_name(name) & set(asma_notes.uses(name)))
                places = {(word.surah, word.ayah) for lemma in name.get("named_as", [])
                          for word in words.by_lemma()[lemma]}
                self.assertLessEqual(asma_notes.not_the_name(name),
                                     places | {tuple(ref) for ref in name["key_ayaat"]})

    def test_the_ayaat_that_use_a_name_are_marked(self):
        """Only where some key ayaat use the Name and some do not."""
        for name in data.asma_ul_husna:
            with self.subTest(name["transliteration"]):
                named = asma_notes.named_in(name)
                refs = {tuple(ref) for ref in name["key_ayaat"]}
                note = asma_notes.build(name, data.asma_ul_husna)
                self.assertEqual(note.count('<span class="named">'),
                                 len(named) if named != refs else 0)

    def test_an_ayah_lists_every_name_in_it(self):
        self.assertIn("|Al-Aziz ", ayah_notes.who_block(2, 129))
        self.assertIn("|Al-Hakim ", ayah_notes.who_block(2, 129))
        self.assertNotIn("Ar-Ra'uf", ayah_notes.who_block(9, 128))

    def test_two_roots_are_each_marked_arabic(self):
        """The "and" between them is English and must not be read as Arabic."""
        two = next(n for n in data.asma_ul_husna if " and " in n["root"])
        self.assertRegex(asma_notes.index_line(two),
                         r'root <span lang="ar">[^<]+</span> and <span lang="ar">[^<]+</span>')

    def test_unknown_category_still_listed(self):
        """A category added to the data but not to CATEGORY_ORDER must not vanish."""
        extra = dict(data.asma_ul_husna[0], number=100, category="Names of Something New")
        asma_notes._write_master_index([extra], self.folder)
        refreshed = (self.folder / "index.md").read_text(encoding="utf-8")
        self.assertEqual(list(self._sections(refreshed)), ["Something New"])


class ProfileNotes(unittest.TestCase):
    """A person's or a Name's note says its fields in lines under its heading."""

    def test_a_person_links_its_type_its_ayaat_and_its_themes(self):
        adam = next(p for p in data.personalities if p["id"] == "adam")
        note = personalities.build(adam, data.personalities)
        self.assertIn("\ncssclasses: [profile]\n", note)
        self.assertIn("\n# Adam — آدَم\n\nآدم علیہ السلام\n\n> [[Personalities/index#Prophets and "
                      "Messengers|Prophet / Messenger]] · Straight Path · ", note)
        self.assertIn(f"[[#Mentioned in Quran|{len(personalities.references(adam))} ayaat in ", note)
        self.assertIn("> **Themes:** [[tags/story_adam|" + connections.THEMES["story_adam"][1] + "]]", note)
        self.assertEqual(len(re.findall(r"(?m)^# ", note)), 1)
        self.assertNotRegex(note, r"(?m)^#{4,} ")

    def test_a_persons_ayaat_are_grouped_by_surah_with_their_english(self):
        """As a theme's page shows them: a heading per surah, then each ayah's text."""
        musa = next(p for p in data.personalities if p["id"] == "musa")
        note = personalities.build(musa, data.personalities)
        ayaat = note[note.index("## Mentioned in Quran"):]
        refs = personalities.references(musa)
        headings = re.findall(r'(?m)^### <span class="num">(\d+)</span> ', ayaat)
        self.assertEqual([int(n) for n in headings], sorted({s for s, _ in refs}))
        lines = re.findall(r'(?m)^- \[\[(\d+)_(\d+)\|\1:\2\]\] '
                           r'(?:<span class="named">Named</span> )?<span lang="en">(.+)</span>$', ayaat)
        self.assertEqual([(int(s), int(a)) for s, a, _ in lines], refs)
        surah, ayah = refs[0]
        self.assertEqual(lines[0][2], data.english_text(surah, ayah))

    def test_the_ayaat_close_a_profile(self):
        """The longest part of the note comes last."""
        musa = next(p for p in data.personalities if p["id"] == "musa")
        note = personalities.build(musa, data.personalities)
        self.assertLess(note.index('<details class="related-pages">'), note.index("## Mentioned in Quran"))
        name = asma_notes.build(data.asma_ul_husna[1], data.asma_ul_husna)
        self.assertLess(name.index('<details class="related-pages">'), name.index("## Key Ayaat"))
        # What the numbers count is said, and no row is without one.
        self.assertIn('<summary data-counted="Times in Quran">', name)
        self.assertIn('<summary data-counted="Ayaat">', note)
        rows = [line for line in name.split("</details>")[0].splitlines()
                if line.startswith("- [[")]
        self.assertTrue(rows)
        self.assertTrue(all('<span class="count">' in row for row in rows), rows)
        self.assertNotIn("---\n\n---", name)

    def test_a_repeated_reference_is_listed_and_counted_once(self):
        for person in data.personalities:
            note = personalities.build(person, data.personalities)
            listed = re.findall(r"(?m)^- \[\[(\d+_\d+)\|", note)
            self.assertEqual(len(listed), len(set(listed)), person["id"])
            self.assertEqual(len(listed), personalities.ayah_count(person), person["id"])

    def test_a_person_with_no_other_names_or_ayaat_says_neither(self):
        for person in data.personalities:
            summary = personalities.summary(person)
            if not person.get("also_known_as"):
                self.assertNotIn("Also known as", summary)
            if not personalities.references(person):
                self.assertNotIn("Mentioned in Quran", summary)

    def test_a_type_link_lands_on_a_heading_the_page_has(self):
        folder = Path(tempfile.mkdtemp())
        personalities._write_master_index(data.personalities, folder)
        page = (folder / "index.md").read_text(encoding="utf-8")
        for person in data.personalities:
            target = re.search(r"\[\[Personalities/index#([^|]+)\|", personalities.summary(person))
            self.assertIn(f"\n## {target.group(1)}\n", page)

    def test_a_name_links_its_category_and_its_themes(self):
        rahman = next(n for n in data.asma_ul_husna if n["number"] == 2)
        note = asma_notes.build(rahman, data.asma_ul_husna)
        self.assertIn("\ncssclasses: [profile]\n", note)
        self.assertIn("\n**The Most Gracious**\n\n", note)
        self.assertIn("> Name 2 of 99 · [[Asma Ul Husna/index#Forgiveness & Mercy|Names of "
                      "Forgiveness & Mercy]] · In the Quran: 57 times\n", note)
        self.assertIn("> **Themes:** [[tags/", note)
        self.assertEqual(len(re.findall(r"(?m)^# ", note)), 1)
        self.assertNotRegex(note, r"(?m)^#{4,} ")

    def test_a_category_link_lands_on_a_heading_the_page_has(self):
        folder = Path(tempfile.mkdtemp())
        asma_notes._write_master_index(data.asma_ul_husna, folder)
        page = (folder / "index.md").read_text(encoding="utf-8")
        for name in data.asma_ul_husna:
            target = re.search(r"\[\[Asma Ul Husna/index#([^|]+)\|",
                               asma_notes.build(name, data.asma_ul_husna))
            self.assertIn(f"\n## {target.group(1)}\n", page)


class NamedAyaat(unittest.TestCase):
    """Which of a person's ayaat say their name (named.py)."""

    def person(self, person_id):
        return next(p for p in data.personalities if p["id"] == person_id)

    def test_plain_takes_off_harakat_marks_and_hamza(self):
        self.assertEqual(named.plain("يَٰمُوسَىٰٓ"), "ياموسي")
        self.assertEqual(named.plain("إِبۡرَٰهِـۧمَ"), "ابراهم")
        self.assertEqual(named.plain("ءَادَمَ"), "ادم")

    def test_the_dagger_alif_keeps_two_words_apart(self):
        self.assertEqual(named.plain("قَٰرُونَ"), "قارون")         # Qarun
        self.assertEqual(named.plain("قُرُونًا"), "قرونا")          # generations
        self.assertEqual(named.plain("ٱلۡمُنَٰفِقِينَ"), "المنافقين")  # the hypocrites
        self.assertEqual(named.plain("وَٱلۡمُنفِقِينَ"), "والمنفقين")  # and those who spend

    def test_only_a_written_vocative_is_o(self):
        """يَزِيدُ ("increases") starts with ي but is not "O Zayd"."""
        self.assertFalse(named.says(17, 82, ["زيد"]))
        self.assertTrue(named.says(33, 37, ["زيد"]))

    def test_names_that_are_also_words_count_as_the_quran_does(self):
        """Each of these was read ayah by ayah; the counts are the Quran's own."""
        for person_id, count in (("yahya", 5), ("hud", 7), ("salih", 9), ("malik", 1),
                                 ("people_of_aad", 23), ("qarun", 4), ("zayd", 1),
                                 ("munafiqqun", 24)):
            self.assertEqual(len(named.naming(self.person(person_id))), count, person_id)

    def test_every_other_word_is_a_match_and_not_on_the_page(self):
        """An entry in not_the_name that no longer matches is stale; one in
        mentioned_in contradicts it."""
        for person in data.personalities:
            listed = {tuple(ref) for ref in person["mentioned_in"]}
            for ref in person.get("not_the_name", {}):
                surah, ayah = (int(n) for n in ref.split(":"))
                self.assertTrue(named.says(surah, ayah, named.forms(person)), f"{person['id']} {ref}")
                self.assertNotIn((surah, ayah), listed, f"{person['id']} {ref}")
                self.assertNotIn((surah, ayah), personalities.references(person), ref)

    def test_a_figure_with_two_names_says_how_often_each_is_used(self):
        """Isa is named 25 times, as Adam is (3:59 likens them); al-Masih 11."""
        isa = self.person("isa")
        self.assertEqual(named.name_counts(isa), [("Isa", 25), ("al-Masih", 11)])
        self.assertEqual(named.name_counts(self.person("adam")), [("Adam", 25)])
        note = personalities.build(isa, data.personalities)
        self.assertIn("**Named** in 31 ayaat: the Arabic names Isa, as Isa 25 times and "
                      "al-Masih 11 times. ", note)
        yunus = personalities.build(self.person("yunus"), data.personalities)
        self.assertIn("as Yunus 4 times, Dhun-Nun once and Sahib al-Hut once.", yunus)

    def test_spellings_of_one_name_are_not_two_names(self):
        """ابراهيم and ابراهم are both Ibrahim: 69 times in 63 ayaat, no split."""
        ibrahim = self.person("ibrahim")
        self.assertEqual(named.name_counts(ibrahim), [("Ibrahim", 69)])
        line = personalities.named_line(ibrahim, named.ayaat(ibrahim, personalities.references(ibrahim)))
        self.assertTrue(line.startswith("**Named** in 63 ayaat: the Arabic names Ibrahim. "), line)

    def test_the_listing_counts_the_named_ayaat(self):
        line = personalities.index_line(self.person("musa"))
        self.assertIn(notes.named_counts(131, 311), line)
        self.assertIn('<span class="count">131 <span class="unit">named</span></span> '
                      '<span class="sep">/</span> '
                      '<span class="count not-named">311 <span class="unit">not named</span></span>', line)
        # Never named: 0 named, and the ayaat about him
        self.assertIn(notes.named_counts(0, 6), personalities.index_line(self.person("abu_bakr")))

    def test_the_page_says_what_the_pair_means_before_the_list(self):
        page = personalities.index_body(data.personalities)
        key = personalities.counts_key(data.personalities)
        self.assertEqual(key, "The numbers beside a name count those ayaat, named/not named: "
                              "Musa's 131/311 is 131 ayaat whose Arabic says the name and "
                              "311 about Musa without it.")
        self.assertNotIn(key, page)

    def test_every_form_is_plain_and_is_in_the_quran(self):
        """A typo in `named_as` would quietly mark nothing."""
        for person in data.personalities:
            self.assertIn("named_as", person, person["id"])
            for form in named.forms(person):
                self.assertEqual(named.plain(form), form, person["id"])
                self.assertTrue(
                    any(named.says(int(surah), verse["verse"], [form])
                        for surah, verses in data.quran.items() for verse in verses),
                    f"{person['id']}: {form}")

    def test_a_name_with_what_joins_it(self):
        self.assertTrue(named.says(20, 11, ["موسي"]))       # يَٰمُوسَىٰٓ
        self.assertTrue(named.says(7, 59, ["نوح"]))         # نُوحًا
        self.assertTrue(named.says(21, 87, ["ذا النون"]))   # وَذَا ٱلنُّونِ
        self.assertTrue(named.says(5, 111, ["الحوارين"]))   # ٱلۡحَوَارِيِّـۧنَ

    def test_a_word_that_holds_the_name_is_not_the_name(self):
        """نُوحِيهِ (We reveal it) has نوح in it; بَعۡد (after) has عد."""
        self.assertFalse(named.says(12, 102, ["نوح"]))
        self.assertFalse(named.says(2, 51, ["عاد"]))

    def test_musa_is_named_in_some_of_his_ayaat(self):
        musa = self.person("musa")
        refs = named.ayaat(musa, personalities.references(musa))
        self.assertIn((20, 11), refs)
        self.assertNotIn((20, 12), refs)  # "Indeed, I am your Lord": no name
        self.assertEqual(len(refs), 131)  # every ayah in the Quran that names him

    def test_no_reference_is_left_out(self):
        """Every ayah that says the name, and every ayah of the person's story."""
        nuh, adam, maryam = self.person("nuh"), self.person("adam"), self.person("maryam")
        self.assertIn((71, 21), personalities.references(nuh))  # "Noah said": not in mentioned_in
        self.assertIn((71, 2), personalities.references(nuh))   # story_nuh, no name
        self.assertIn((7, 27), personalities.references(adam))  # "O children of Adam"
        self.assertIn((61, 6), personalities.references(maryam))  # "Jesus, the son of Mary"
        muhammad = self.person("muhammad")
        self.assertGreater(len(personalities.references(muhammad)), 200)  # story_muhammad

    def test_a_common_word_is_not_taken_for_the_name(self):
        """ملك is Malik and "king"; only the ayaat on Malik's page are tested."""
        malik = self.person("malik")
        self.assertEqual(personalities.references(malik), [(43, 77)])

    def test_every_story_is_a_theme_the_person_carries(self):
        for person in data.personalities:
            if person.get("story"):
                self.assertIn(person["story"], connections.THEMES, person["id"])
                self.assertIn(person["story"], person["tags"], person["id"])

    def test_a_story_brings_the_ayaat_that_do_not_name_them(self):
        """Khidr is never named; Pharaoh speaks in 26:25 without his name."""
        self.assertIn((18, 65), personalities.references(self.person("khidr")))
        self.assertIn((26, 25), personalities.references(self.person("firawn")))
        self.assertIn((20, 88), personalities.references(self.person("samiri")))  # the calf
        self.assertIn((27, 23), personalities.references(self.person("bilqis")))

    def test_the_note_marks_each_named_ayah_and_says_how_many(self):
        musa = self.person("musa")
        note = personalities.build(musa, data.personalities)
        ayaat = note[note.index("## Mentioned in Quran"):]
        marked = re.findall(r'(?m)^- \[\[(\d+)_(\d+)\|[^]]+\]\] <span class="named">', ayaat)
        self.assertEqual({(int(s), int(a)) for s, a in marked},
                         named.ayaat(musa, personalities.references(musa)))
        self.assertIn("**Named** in 131 ayaat: the Arabic names Musa. "
                      "**Not named** in 311 ayaat: the ayah is about Musa, but the name is "
                      "not in the Arabic (the English sometimes adds it).", ayaat)

    def test_no_marks_where_all_or_none_are_named(self):
        """The line says it once; a mark on every ayah, or on none, tells nothing."""
        for person_id, line in (("imran", "Every one of these ayaat names Imran in the Arabic."),
                                ("abu_bakr", "None of these ayaat names Abu Bakr As-Siddiq in the Arabic.")):
            note = personalities.build(self.person(person_id), data.personalities)
            self.assertIn(line, note)
            self.assertNotIn('class="named"', note)

    def test_every_figure_has_ayaat(self):
        """A figure with none, named or not, is not listed (Munkar and Nakeer
        and Sumayyah were removed for it, 2026-10-25)."""
        for person in data.personalities:
            self.assertTrue(personalities.references(person), person["id"])


class RenamedNoteKeepsPersonalSection(unittest.TestCase):
    """Renaming must move the file; a copy would strand the reader's writing."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())

    def test_personal_section_follows_the_rename(self):
        old = self.folder / "10 - old.md"
        old.write_text("generated\n<!-- GENERATED:END -->\nMY OWN WORDS\n",
                       encoding="utf-8")

        self.assertTrue(notes.rename_note(self.folder, "10 - old.md", "10 - new.md"))
        self.assertFalse(old.exists())
        self.assertIn("MY OWN WORDS",
                      (self.folder / "10 - new.md").read_text(encoding="utf-8"))

    def test_leaves_an_already_renamed_note_alone(self):
        (self.folder / "10 - new.md").write_text("current", encoding="utf-8")
        self.assertFalse(notes.rename_note(self.folder, "10 - old.md", "10 - new.md"))
        self.assertEqual((self.folder / "10 - new.md").read_text(encoding="utf-8"),
                         "current")

    def test_never_overwrites_an_existing_note(self):
        (self.folder / "10 - old.md").write_text("old", encoding="utf-8")
        (self.folder / "10 - new.md").write_text("new", encoding="utf-8")
        self.assertFalse(notes.rename_note(self.folder, "10 - old.md", "10 - new.md"))
        self.assertEqual((self.folder / "10 - new.md").read_text(encoding="utf-8"),
                         "new")


class RenamedFolderKeepsPersonalSections(unittest.TestCase):
    """The folder equivalent of RenamedNoteKeepsPersonalSection."""

    def setUp(self):
        self.parent = Path(tempfile.mkdtemp())

    def test_personal_section_follows_the_rename(self):
        old = self.parent / "1 - old"
        old.mkdir()
        (old / "note.md").write_text("generated\n<!-- GENERATED:END -->\nMY OWN WORDS\n",
                                     encoding="utf-8")

        self.assertTrue(notes.rename_folder(self.parent, "1 - old", "1 new"))
        self.assertFalse(old.exists())
        self.assertIn("MY OWN WORDS",
                      (self.parent / "1 new" / "note.md").read_text(encoding="utf-8"))

    def test_leaves_an_already_renamed_folder_alone(self):
        (self.parent / "1 new").mkdir()
        self.assertFalse(notes.rename_folder(self.parent, "1 - old", "1 new"))

    def test_never_overwrites_an_existing_folder(self):
        (self.parent / "1 - old").mkdir()
        (self.parent / "1 new").mkdir()
        self.assertFalse(notes.rename_folder(self.parent, "1 - old", "1 new"))


class SurahNotesSayWhatTheSiteReads(unittest.TestCase):
    """The site's menu and theme pages read these fields off every surah page."""

    def test_fields(self):
        for number in data.SURAHS:
            fields = surah_index.build(data.SURAHS[number]).split("---")[1]
            self.assertIn("\nsurah_name: ", fields)
            self.assertIn(f"\nsurah: {number} / ", fields)
            self.assertIn("\ntitle: ", fields)
            self.assertIn("\ntransliteration: ", fields)


class PersonalitiesPage(unittest.TestCase):
    """Every figure as a line in a plain list, under a heading for its type."""

    def setUp(self):
        self.folder = Path(tempfile.mkdtemp())
        personalities._write_master_index(data.personalities, self.folder)
        self.page = (self.folder / "index.md").read_text(encoding="utf-8")

    def _sections(self):
        sections, current = {}, None
        for line in self.page.splitlines():
            if line.startswith("## "):
                current = sections.setdefault(line[3:], [])
            elif line.startswith("- ") and current is not None:
                current.append(line)
        return sections

    def test_is_a_listing_page_and_no_longer_a_table(self):
        self.assertIn("\ntitle: Personalities\n", self.page)
        self.assertIn("\ncssclasses: [index-page, people-index]\n", self.page)
        self.assertNotIn("```base", self.page)

    def test_lists_every_figure_once_under_its_type_in_order(self):
        """Types in TYPE_META's order; within one, the order of the data."""
        sections = self._sections()
        present = [key for key in personalities.TYPE_META
                   if any(p["type"] == key for p in data.personalities)]
        self.assertEqual(list(sections), [personalities.TYPE_HEADINGS[key] for key in present])
        self.assertEqual(sum(len(lines) for lines in sections.values()), len(data.personalities))
        prophets = sections["Prophets and Messengers"]
        self.assertIn("|Adam]]", prophets[0])
        self.assertIn("|Nuh (Noah)]]", prophets[1])

    def test_a_line_carries_what_the_site_lays_out(self):
        """Link, Arabic marked as Arabic, count with its unit, then path, era and Urdu."""
        adam = next(p for p in data.personalities if p["id"] == "adam")
        self.assertRegex(personalities.index_line(adam),
                         r'^- \[\[Adam — [^|]+\|Adam\]\] <span lang="ar">[^<]+</span> '
                         r'<span class="counts"><span class="count">\d+ <span class="unit">named</span></span> '
                         r'<span class="sep">/</span> '
                         r'<span class="count not-named">\d+ <span class="unit">not named</span></span></span> '
                         r'<small><span class="path" data-rank="1">Straight Path</span> · '
                         r'Beginning of humanity · <span lang="ur">[^<]+</span></small>$')

    def test_no_era_has_an_em_dash(self):
        """An era is shown in the details and in a person's head; a figure's
        own name ("Adam — آدَم") is the only dash a line may carry."""
        for person in data.personalities:
            self.assertNotIn("—", person.get("era", ""), person["id"])

    def test_paths_carry_their_place_among_the_paths(self):
        """The site shows the paths in this order: straight, mixed, deviated."""
        ranks = dict(re.findall(r'data-rank="(\d)">([^<]+)<', self.page))
        self.assertEqual(ranks, {"1": "Straight Path", "2": "Mixed Path", "3": "Deviated Path"})

    def test_a_figure_with_no_ayaat_listed_has_no_count(self):
        # None is listed now; a made-up one stands in.
        silent = dict(data.personalities[0], id="silent", mentioned_in=[], named_as={}, story=None)
        self.assertNotIn('class="count"', personalities.index_line(silent))

    def test_the_two_notes_on_paths_follow_the_lists(self):
        self.assertIn("**Mixed Path.** ", self.page)
        self.assertIn("**Deviated Path.** ", self.page)

    def test_order_runs_through_one_type_at_a_time(self):
        order = personalities.listing_order(data.personalities)
        self.assertEqual(sorted(order.values()), list(range(1, len(data.personalities) + 1)))

    def test_a_note_no_longer_carries_the_tables_sort_key(self):
        """`order` only fed the table the Personalities page used to be."""
        note = personalities.build(data.personalities[0], data.personalities)
        self.assertNotRegex(note.split("---")[1], r"(?m)^order:")


class LayoutMigration(unittest.TestCase):
    """An older vault moves into the section folders with the reader's notes."""

    def _old_vault(self, tmp):
        vault = Path(tmp)
        (vault / "2 - The Cow").mkdir()
        (vault / "2 - The Cow" / "2_255.md").write_text("mine", encoding="utf-8")
        explore_dir = vault / config.LEGACY_EXPLORE_DIR
        (explore_dir / "Personalities").mkdir(parents=True)
        (explore_dir / "Personalities" / "Adam.md").write_text("adam", encoding="utf-8")
        (explore_dir / "Asma Ul Husna").mkdir()
        (explore_dir / "index.md").write_text("generated", encoding="utf-8")
        (explore_dir / "Themes.md").write_text("generated", encoding="utf-8")
        return vault, explore_dir

    def test_moves_everything_into_the_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, explore_dir = self._old_vault(tmp)
            (explore_dir / "Quran.base").write_text(explore.OLD_QURAN_BASES[0],
                                                    encoding="utf-8")
            self.assertEqual(layout.migrate(vault), 3)
            self.assertEqual((vault / "The Quran/2 - The Cow/2_255.md").read_text(), "mine")
            self.assertEqual((vault / "Personalities" / "Adam.md").read_text(), "adam")
            self.assertTrue((vault / "Asma Ul Husna").is_dir())
            self.assertFalse(explore_dir.exists())
            self.assertEqual(layout.migrate(vault), 0)

    def test_removes_the_themes_note_that_stood_at_the_top_level(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            (vault / "Themes.md").write_text("generated", encoding="utf-8")
            layout.migrate(vault)
            self.assertFalse((vault / "Themes.md").exists())

    def test_moves_the_oldest_folder_names_too(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            (vault / "2 The Cow").mkdir()
            (vault / "2 The Cow" / "2_255.md").write_text("mine", encoding="utf-8")
            layout.migrate(vault)
            self.assertEqual((vault / "The Quran/2 - The Cow/2_255.md").read_text(), "mine")

    def test_removes_the_retired_path_pages(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, explore_dir = self._old_vault(tmp)
            filtered = explore_dir / "Personalities" / "Filtered"
            filtered.mkdir()
            for name in personalities.RETIRED_PATH_PAGES:
                (filtered / name).write_text("generated", encoding="utf-8")
            layout.migrate(vault)
            self.assertFalse((vault / "Personalities" / "Filtered").exists())
            self.assertTrue((vault / "Personalities" / "Adam.md").exists())

    def test_keeps_a_base_edited_in_obsidian(self):
        with tempfile.TemporaryDirectory() as tmp:
            vault, explore_dir = self._old_vault(tmp)
            (explore_dir / "Quran.base").write_text("my own view\n", encoding="utf-8")
            layout.migrate(vault)
            self.assertEqual((explore_dir / "Quran.base").read_text(), "my own view\n")


class CanvasRelinking(unittest.TestCase):
    """Canvas cards follow the ayah notes to their renamed paths."""

    CANVAS = ('{\n\t"nodes":[\n'
              '\t\t{"id":"a","type":"file","file":"2 - The Cow البقرة/2_255: The Cow البقرة.md","x":0},\n'
              '\t\t{"id":"b","type":"file","file":"0 - Explore/Personalities/Filtered/Straight Path.md","x":1},\n'
              '\t\t{"id":"c","type":"text","text":"mine","x":2}\n'
              '\t]\n}')

    def test_rewrites_old_paths_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.canvas"
            path.write_text(self.CANVAS, encoding="utf-8")
            self.assertTrue(assets.relink_canvas(path))
            expected = (self.CANVAS
                        .replace("2 - The Cow البقرة/2_255: The Cow البقرة.md",
                                 "The Quran/2 - The Cow/2_255.md")
                        .replace("0 - Explore/Personalities/Filtered/Straight Path.md",
                                 "Personalities/index.md"))
            self.assertEqual(path.read_text(encoding="utf-8"), expected)
            self.assertFalse(assets.relink_canvas(path))

    def test_cards_on_people_follow_the_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.canvas"
            path.write_text('{"file":"0 - Explore/Personalities/Adam — آدَم.md"}',
                            encoding="utf-8")
            self.assertTrue(assets.relink_canvas(path))
            self.assertEqual(path.read_text(encoding="utf-8"),
                             '{"file":"Personalities/Adam — آدَم.md"}')

    def test_rewrites_the_top_level_folder_layouts(self):
        for old in ("2 The Cow/2_255.md", "2 - The Cow/2_255.md"):
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "x.canvas"
                path.write_text(f'{{"file":"{old}"}}', encoding="utf-8")
                self.assertTrue(assets.relink_canvas(path))
                self.assertEqual(path.read_text(encoding="utf-8"),
                                 '{"file":"The Quran/2 - The Cow/2_255.md"}')

    def test_shipped_canvases_point_at_current_notes(self):
        for canvas in config.VAULT_FILES_SRC.rglob("*.canvas"):
            with tempfile.TemporaryDirectory() as tmp:
                copy = Path(tmp) / canvas.name
                copy.write_bytes(canvas.read_bytes())
                self.assertFalse(assets.relink_canvas(copy), canvas.name)


def unwrapped(text: str) -> str:
    """The text without its word spans, which are there with WORD_MEANINGS on."""
    return re.sub(r'<span class="w"[^>]*>([^<]*)</span>', r"\1", text)


class BismillahPlacement(unittest.TestCase):
    BISMILLAH = f'<p lang="ar">{mushaf.spans(mushaf.bismillah())}</p>'

    def test_prepended_to_opening_ayah(self):
        self.assertTrue(unwrapped(ayah_notes.arabic_text(2, 1)).startswith(self.BISMILLAH + "\n\n"))

    def test_skipped_for_fatihah_and_tawbah(self):
        self.assertEqual(ayah_notes.arabic_text(1, 1).count("بِس"), 2)  # 1:1 itself, once per edition
        self.assertNotIn(self.BISMILLAH, unwrapped(ayah_notes.arabic_text(9, 1)))

    def test_not_added_mid_surah(self):
        self.assertNotIn(self.BISMILLAH, unwrapped(ayah_notes.arabic_text(2, 2)))


class BothEditionsAsPublished(unittest.TestCase):
    """
    The site switches between the Madani and Indo-Pak texts and must show
    each exactly as its edition has it: no character changed, none dropped.
    """

    def test_the_two_editions_cover_the_same_ayaat(self):
        madani = {f"{s}:{entry['verse']}" for s, ayaat in data.quran.items() for entry in ayaat}
        self.assertEqual(len(madani), 6236)
        self.assertEqual(set(data.quran_indopak), madani)

    def test_every_ayah_is_written_in_both_editions_unchanged(self):
        for number, surah in data.SURAHS.items():
            note = surah_index.build(surah)
            for entry in data.quran[str(number)]:
                ayah = entry["verse"]
                for edition, text in (
                    ("madani", entry["text"]),
                    ("indopak", data.quran_indopak[f"{number}:{ayah}"]["text"]),
                ):
                    self.assertIn(f'<span data-script="{edition}">{text}</span>', note,
                                  f"{number}:{ayah} {edition}")

    def test_an_ayah_page_holds_both(self):
        text = unwrapped(ayah_notes.arabic_text(2, 255))
        self.assertIn(data.quran["2"][254]["text"], text)
        self.assertIn(data.quran_indopak["2:255"]["text"], text)


if __name__ == "__main__":
    unittest.main()


class English(unittest.TestCase):
    """QuranEnc's terms: nothing changed, added or left out."""

    def test_every_ayah_is_there(self):
        for surah, verses in data.quran.items():
            self.assertEqual([v["verse"] for v in data.english[surah]],
                             [v["verse"] for v in verses])
            self.assertTrue(all(v["text"].strip() for v in data.english[surah]))

    def test_the_note_holds_the_text_and_every_footnote_unchanged(self):
        def plain(markup):
            return html.unescape(re.sub(r"</?(?:sup|p)[^>]*>", "", markup).replace("<br>", "\n"))

        with open(config.ENGLISH_CSV, encoding="utf-8-sig") as handle:
            source = handle.read().replace('""', '"')
        count = 0
        for surah, verses in data.english.items():
            for verse in verses:
                key = int(surah), verse["verse"]
                self.assertEqual(plain(data.english_text(*key)), verse["text"])
                self.assertIn(verse["text"], source)
                notes_text = plain(data.english_footnotes(*key))
                for number, footnote in verse["footnotes"]:
                    self.assertIn(f"[{number}] {footnote}", notes_text)
                    self.assertIn(footnote, source)
                    count += 1
        self.assertEqual(count, 1904)

    def test_the_file_is_the_version_we_say(self):
        with open(config.ENGLISH_CSV, encoding="utf-8-sig") as handle:
            self.assertIn(f"(v{config.ENGLISH_VERSION}-csv", handle.read(1000))

class WordTable(unittest.TestCase):
    """data/words/words.tsv: a meaning on the wrong word is worse than none."""

    def test_the_words_of_every_ayah_are_exactly_its_text(self):
        for verses in data.quran.values():
            for verse in verses:
                found = words.of_ayah(verse["chapter"], verse["verse"])
                self.assertEqual(" ".join(word.arabic for word in found), verse["text"])
                self.assertEqual([word.position for word in found],
                                 list(range(1, len(found) + 1)))

    def test_no_ayah_is_there_that_the_quran_has_not(self):
        self.assertEqual(len(words.table()), 6236)
        self.assertEqual(sum(map(len, words.table().values())), 77424)

    def test_every_word_has_an_english_meaning(self):
        self.assertEqual([w for ws in words.table().values() for w in ws if not w.english], [])

    def test_allah_is_translated_as_allah(self):
        # 2,699 words across the text: a slid column would show here.
        for word in words.by_lemma()["ٱللَّه"]:
            self.assertIn("Allah", word.english)
            if word.urdu:
                letters = "".join(c for c in word.urdu if not unicodedata.combining(c))
                self.assertRegex(letters, "اللہ|الله|الہ")

    def test_urdu_is_empty_where_the_source_slid(self):
        for (surah, ayah), (first, last) in words_table.URDU_SLID.items():
            for word in words.of_ayah(surah, ayah)[first - 1:last]:
                by_hand = words.urdu_by_hand().get((surah, ayah, word.position), "")
                self.assertEqual(word.urdu, by_hand, word)

    def test_the_words_without_urdu_are_listed_to_be_filled_in(self):
        table = config.WORDS_TSV.read_text(encoding="utf-8")
        # Building it again keeps every row, and what is written in by hand.
        self.assertEqual(config.URDU_MISSING_TSV.read_text(encoding="utf-8-sig").split("\n"),
                         words_table.missing_urdu(table).split("\n"))
        self.assertEqual(words_table.missing_urdu(table).count("\n"), 1 + 304)

    def test_urdu_written_in_by_hand_is_used_and_kept(self):
        with mock.patch.object(words, "urdu_by_hand", lambda: {(2, 83, 12): "اور والے"}):
            words.table.cache_clear()
            try:
                self.assertEqual(words.of_ayah(2, 83)[11].urdu, "اور والے")
            finally:
                words.table.cache_clear()
        with mock.patch.object(words_table, "urdu_by_hand", lambda: {(2, 83, 12): "اور والے"}):
            table = config.WORDS_TSV.read_text(encoding="utf-8")
            self.assertIn("\tand (with)\tاور والے\n", words_table.missing_urdu(table))

    def test_lemma_and_root(self):
        word = words.of_ayah(2, 2)[6]
        self.assertEqual((word.lemmas, word.roots), (("مُتَّقِين",), ("وقي",)))
        self.assertEqual(len(words.by_lemma()["صَبْر"]), 15)
        self.assertTrue(all(unicodedata.is_normalized("NFC", lemma) for lemma in words.by_lemma()))
        self.assertEqual(words.lemma_text("عَاد2"), "عَاد")

    def test_indopak_words_or_none(self):
        self.assertEqual(len(words.indopak_words(2, 255)), len(words.of_ayah(2, 255)))
        apart = [key for key in words.table() if words.indopak_words(*key) is None]
        self.assertEqual(apart, [(2, 181), (8, 6), (13, 37), (15, 7), (27, 20), (36, 22),
                                 (37, 164), (41, 47), (72, 16)])

    def test_words_are_off_unless_asked_for(self):
        with mock.patch.object(config, "WORD_MEANINGS", "off"):
            self.assertEqual(mushaf.word_spans(2, 255), mushaf.spans(mushaf.texts(2, 255)))
            self.assertEqual(sources._words(), "")

    def test_wrapping_the_words_changes_neither_edition(self):
        with mock.patch.object(config, "WORD_MEANINGS", "on"):
            for key in words.table():
                wrapped = mushaf.word_spans(*key)
                self.assertEqual(unwrapped(wrapped), mushaf.spans(mushaf.texts(*key)), key)

    def test_a_wrapped_word_carries_its_meanings_and_count(self):
        with mock.patch.object(config, "WORD_MEANINGS", "on"):
            wrapped = mushaf.word_spans(1, 1)
            self.assertIn('data-en="the Most Gracious" data-ur="جو بے حد مہربان ہے" data-n="57" ',
                          wrapped)
            # The meanings are written once, on the Madani words.
            self.assertEqual(wrapped.count("data-en="), 4)
            self.assertEqual(wrapped.count('class="w"'), 8)
            # Divided differently in Indo-Pak: Madani only.
            self.assertNotIn('class="w"', mushaf.word_spans(2, 181).split('data-script="indopak"')[1])

    def test_the_word_sources_are_credited_when_shown(self):
        with mock.patch.object(config, "WORD_MEANINGS", "on"):
            self.assertIn("https://corpus.quran.com", sources._words())
            self.assertNotIn("Quran.com API", sources._words())
            # QUL's licence asks for a link to its licence page.
            self.assertIn(f"{sources.QUL_URDU_WORDS}?tab=licence", sources._words())
            self.assertIn("Shehnaz Shaikh and Kausar Khatri", sources._words())
            # The two links Dr. Shaikh asked for with the permission.
            self.assertIn("https://amzn.to/3NVyXoB", sources._words())
            self.assertIn("https://bit.ly/46xVlfm", sources._words())

    def test_align_joins_what_one_side_splits(self):
        self.assertEqual(words_table.align(["بعد", "ما", "سمع"], ["بعد ما", "سمع"]),
                         [("بعد ما", [0]), ("سمع", [1])])
        self.assertEqual(words_table.align(["مالي", "لا"], ["ما", "لي", "لا"]),
                         [("مالي", [0, 1]), ("لا", [2])])

    def test_align_refuses_other_words(self):
        for theirs in (["قال", "رب"], ["قال"], ["قال", "رب", "هم"]):
            with self.assertRaises(ValueError):
                words_table.align(["قال", "هم"], theirs)

class WordPages(unittest.TestCase):
    """Words/: every ayah that uses a word."""

    def test_which_words_have_a_page(self):
        for lemma in ("صَبْر", "ٱللَّه", "مُوسَىٰ", "أَبَدًا"):
            self.assertTrue(words.has_page(lemma), lemma)
        self.assertTrue(words.PARTICLES <= set(words.by_lemma()))
        self.assertFalse(words.has_page("مِن"))
        once = [lemma for lemma, uses in words.by_lemma().items() if len(uses) == 1]
        self.assertFalse(any(map(words.has_page, once)))

    def test_only_a_word_with_a_page_links_to_one(self):
        with mock.patch.object(config, "WORD_MEANINGS", "on"):
            for key in words.table():
                for lemma in re.findall('data-page="([^"]*)"', mushaf.word_spans(*key)):
                    self.assertTrue(words.has_page(lemma), lemma)
            self.assertIn('data-page="صَبْر"', mushaf.word_spans(2, 45))

    def test_marking_a_word_changes_neither_edition(self):
        for word in words.by_lemma()["رَبّ"] + words.by_lemma()["قَوْل"]:
            marked = mushaf.marked_spans(word.surah, word.ayah, {word.position})
            self.assertIn(f"<mark>{word.arabic}</mark>", marked)
            self.assertEqual(re.sub("</?mark>", "", marked),
                             mushaf.spans(mushaf.texts(word.surah, word.ayah)))

    def test_a_page_lists_every_ayah_once(self):
        page = word_pages.build("صَبْر")
        uses = words.by_lemma()["صَبْر"]
        ayaat = list(dict.fromkeys(f"{word.surah}:{word.ayah}" for word in uses))
        self.assertEqual(re.findall(r"^- \[\[[^|]*\|([0-9:]+)\]\]", page, re.M), ayaat)
        madani = "".join(re.findall('data-script="madani">(.*?)</span>', page))
        self.assertEqual(madani.count("<mark>"), len(uses))
        self.assertIn('title: "Patience — صَبْر"', page)
        self.assertIn("unlisted: true", page)

    def test_every_page_has_a_name_in_english(self):
        for lemma in filter(words.has_page, words.by_lemma()):
            self.assertTrue(word_pages.translations(lemma)[0][0], lemma)
            self.assertTrue(word_pages.urdu_name(lemma), lemma)

    def test_translations_are_counted_without_the_words_around_them(self):
        for meaning, name in (("(is) with the patience", "patience"), ("so We seized them", "seized"),
                              ("Woe to them", "Woe to them"), ("them", "them")):
            self.assertEqual(word_pages.plain(meaning), name)
        self.assertEqual(word_pages.urdu_name("صَبْر"), "صبر")
        for here in words.table().values():
            self.assertTrue(all(word_pages.plain(word.english) for word in here))

    def test_related_words_share_the_root(self):
        self.assertEqual(words.root_of()["صَبْر"], "صبر")
        family = words.related("صَبْر")
        self.assertEqual(family[:2], ("صَبَرَ", "صَابِر"))
        self.assertNotIn("صَبْر", family)
        self.assertEqual(words.related("مُوسَىٰ"), ())
        page = word_pages.build("صَبْر")
        self.assertIn("[[Words/صَبَرَ|", page)
        # Used in one ayah only: there is no page to lead to but the ayah's.
        self.assertIn("|steadfast صَابِرَة]]", page)
        self.assertNotIn("[[Words/صَابِرَة|", page)

    def test_every_ayah_says_what_the_word_means_there(self):
        page = word_pages.build("بَعَثَ")
        kinds = re.findall('class="here" data-tr="([^"]+)"', page)
        ayaat = page.split("## Every Ayah")[1]
        self.assertEqual(len(kinds), len(re.findall("^- ", ayaat, re.M)))
        names = {text for text, _ in word_pages.translations("بَعَثَ")}
        self.assertTrue({kind for kind_list in kinds for kind in kind_list.split("|")} <= names)

    def test_there_are_none_with_the_meanings_off(self):
        with tempfile.TemporaryDirectory() as vault:
            folder = Path(vault) / config.WORDS_DIR
            folder.mkdir()
            (folder / "صَبْر.md").write_text("an earlier run", encoding="utf-8")
            with (mock.patch.object(config, "VAULT_PATH", Path(vault)),
                  mock.patch.object(config, "WORD_MEANINGS", "off")):
                self.assertEqual(word_pages.generate(), 0)
            self.assertFalse(folder.exists())


class SourcesPage(unittest.TestCase):
    """The Sources page credits what the ayah pages show, and nothing else."""

    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as vault:
            saved = config.VAULT_PATH
            config.VAULT_PATH = Path(vault)
            try:
                sources.write_sources()
                cls.page = (Path(vault) / sources.SOURCES_NOTE).read_text(encoding="utf-8")
            finally:
                config.VAULT_PATH = saved

    def test_every_tafsir_on_the_ayah_pages_is_credited(self):
        for _, title, author in ayah_notes.TAFSIRS:
            self.assertIn(f"### {title} (Urdu)", self.page)
            self.assertIn(f"- **By** {author}", self.page)

    def test_tazkirul_quran_is_credited_as_its_publisher_asked(self):
        entry = self.page.split("### Tazkirul Quran (Urdu)")[1].split("\n## ")[0]
        for name in ("Maulana Wahiduddin Khan", "Prof. Farida Khanam",
                     "Goodword Books", "CPS International"):
            self.assertIn(name, entry)

    def test_every_translation_heading_on_the_ayah_pages_is_credited(self):
        template = Path(ayah_notes.__file__).read_text(encoding="utf-8")
        for title, language, *_ in sources.TRANSLATIONS:
            self.assertIn(f"## {language} ({title})", template)
            self.assertIn(f"### {language}: {title}", self.page)

    def test_the_reciter_is_credited(self):
        self.assertIn(config.AUDIO_RECITER_NAME, self.page)

    def test_every_font_the_site_serves_is_credited(self):
        for font, *_ in sources.FONTS:
            self.assertIn(f"**{font}**", self.page)

    def test_what_ai_made_is_said(self):
        section = self.page.split("## Made with AI")[1].split("\n## ")[0]
        for made in ("Claude", "themes", "Names of Allah", "personalities", "pictures"):
            self.assertIn(made, section)

    def test_links_are_https(self):
        for url in re.findall(r"\]\((\S+?)\)", self.page):
            self.assertTrue(url.startswith("https://"), url)

    def test_no_permission_status_is_claimed(self):
        for word in ("permission", "licensed to", "with kind"):
            self.assertNotIn(word, self.page.lower())
