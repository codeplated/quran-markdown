# Tag Rework — Progress Record

The goal: one shared, deduplicated tag vocabulary (`THEMES` in `quranConnections.py`)
used by every ayah, personality and Name of Allah, applied in depth across the whole
Quran. The work is too big for one sitting, so it runs in steps and this file is the
record.

**Resume in a new session with:** *"Continue the tag rework — read TAGGING_PROGRESS.md
and tag the next surahs."*

---

## Phases

| # | Phase | Status |
|---|-------|--------|
| 1 | Taxonomy — merge duplicates, deepen themes (76 → 138), record retired names, related topics for every theme | done 2026-09-17 |
| 2 | Personalities — all 79 retagged on the shared vocabulary | done 2026-09-17 |
| 3 | Asma ul Husna — all 99 names tagged, duplicate categories merged | done 2026-09-17 |
| 4 | Ayaat — surah-by-surah deep pass, all 114 surahs (status table at the bottom) | done 2026-09-18 |
| 5 | Final review — theme sizes, exact-count checks, consistency sweep | done 2026-09-18 |

---

## How to do one step (Phase 4)

1. Pick the next surah that is not marked deep in the table below.
2. `python tag_audit.py --surah N` — prints every ayah's English translation beside
   its current tags (add `--from A --to B` for long surahs).
3. Write every ayah into `ayah_tags/sNNN.py`, grouping passages with
   `# a–b · passage` comments. Keep seed tags that are right, replace ones that are
   wrong, and set `STATUS = "deep"`.
4. `python tag_audit.py --write` — must report 0 errors; it refreshes the table below.
5. Add a line to the session log.

---

## Tagging rules

1. **Every ayah gets at least one tag.** Aim for 2–4, up to 6 for dense ayaat
   (7 only for exceptional ones like 2:83 or 2:177). Put the most central theme first.
2. **Tag what the ayah is about**, not every word in it. An ayah that ends "Allah is
   Forgiving and Merciful" is not automatically `rahmah` or `asma_ul_husna`; use them
   only when mercy or the Names are the point of the ayah.
3. **Stories:** every ayah of a narrative passage gets its `story_*` tag, even when
   the prophet is not named in that ayah. Add `history_lessons` where the passage
   draws the lesson or describes a nation's destruction.
4. **Seerah events** (`battle_*`, `hijrah`, `incident_ifk`, …) go on the ayaat about
   that event. Add `conflict` only where the ayah deals with fighting itself.
5. **Meta tags are literal:** `o_believers` / `o_mankind` only on the actual address;
   `they_ask_you` only on "they ask you" ayaat; `oaths` only where Allah swears;
   `parables` only on explicit similitudes and examples; `muqattaat` on the opening
   letters; `sajdah_tilawah` on the 15 marked ayaat.
6. **`commands` / `prohibitions`** are explicit instructions or bans addressed to
   believers or mankind, not commands inside a story ("strike the sea with your staff").
7. **`glad_tidings` / `warnings`** mark an explicit promise of reward or threat of
   punishment.
8. **Close pairs — pick the right one** (or both, when the ayah really does both):
   - `rahmah` Allah's mercy · `hope_raja` the servant's hope and not despairing
   - `tawheed` affirming oneness · `shirk` refuting partners
   - `kufr` disbelief and denial · `shirk` polytheism · `nifaq` hidden disbelief
   - `resurrection` proofs that the dead will rise · `akhirah` the Day, reckoning, scales
   - `death_reminder` death and the grave · `akhirah` what comes after
   - `sidq` truthfulness · `amanah` trusts, promises, covenants
   - `adl` justice · `social_justice` rights of the poor · `oppression` dhulm
   - `zakat` giving · `wealth` attitude to money · `rizq` Allah as Provider
   - `dhikr` remembrance · `dua` asking · `quran_recitation` reciting and reflecting
   - `revelation` what the Quran is · `quran_recitation` what we do with it
   - `tazkiyah` the soul's inner struggle · `taqwa` God-consciousness
   - `dunya` the worldly life and its pull · `trial_test` hardship and ease as a test
   - `speech_ethics` the tongue · `adab` manners and conduct
   - `nature_signs` · `human_creation` · `animals` · `miracles` (prophets' signs only)
   - `story_bani_israil` their history · `ahl_al_kitab` Jews and Christians in the Prophet's ﷺ time
   - `success_failure` who is called successful or a loser, by name · `glad_tidings` / `warnings`
     the reward or punishment promised · `conflict` and the `battle_*` themes a victory or defeat in the field
9. **Never invent a tag.** If a real theme is missing, add it to `THEMES` (unique
   title) and to `RELATED_TOPICS`, then note it in the changelog.
10. **Never reuse a retired name** — `RETIRED_TAGS` lists them all.

---

## Changelog — merged, split & retired tags

### Ayah themes (76 → 138)
- **Merged:** `tawbah_return` → `tawbah` ("Return to Allah" meant the same as Tawbah).
- **Renamed:** `gratitude_life` → `purpose_of_life` (the key said gratitude but the theme
  was Purpose of Life; gratitude is `shukr`). Used on 51:56 and 95:4.
- **Split:** `sidq` "Sidq & Amanah" → `sidq` + `amanah` (23:8 already used an `amanah`
  tag that was never defined).
- **Split:** `dhikr` "Dhikr & Dua" → `dhikr` + `dua`.
- **Split:** `angels` "Angels, Jinn & the Unseen" → `angels` + `jinn` + `shaytan`.
- **Sharper scope, same key:** `akhirah`, `anxiety_fear` (now also sakinah),
  `revelation`, `quran_recitation`, `kibr` (arrogance *and* humility), `ikhlas`,
  `conflict` (jihad, war & peace), `environment`, `social_justice`, `history_lessons`.
- **Titles:** every theme title is now unique. Emojis were made unique first (before, 14
  emojis were shared by 30 themes — one mosque glyph for both Tawheed and Salah, one scales glyph for Akhirah, Adl
  and Social Justice, …), then dropped entirely on 2026-09-18: `THEMES` entries are now
  `(category, title, urdu_title, description)` and the index carries a **Notes** column
  counting how many notes use each tag instead.
- **New themes:**
  - Belief: `rahmah`, `iman`, `shirk`, `kufr`, `nifaq`, `hidayah`
  - Hereafter (new category): `resurrection` (+ `akhirah`, `jannah`, `jahannam`, `death_reminder` moved in)
  - Prophets: all 25 prophets named in the Quran now have a `story_*` tag (was 11)
  - Narratives (new): `story_maryam`, `story_luqman`, `story_dhulqarnayn`, `story_ashab_al_kahf`, `story_bani_israil`
  - Seerah (new): `sahabah`, `prophets_household`, `hijrah`, `isra_miraj`, `battle_badr`, `battle_uhud`, `battle_ahzab`, `treaty_hudaybiyah`, `battle_hunayn`, `expedition_tabuk`, `incident_ifk`
  - Worship: `taharah`, `kaaba`
  - Character: `haya`, `speech_ethics`, `adab`
  - Spirit: `tazkiyah`, `dunya`, `love_of_allah`
  - Life: `riba`
  - Relations: `women`
  - Society: `wala_bara`, `ahl_al_kitab`, `dawah`, `criminal_law`
  - Signs: `human_creation`, `animals`, `miracles`
  - Meta: `muqattaat`, `sajdah_tilawah`, `o_believers`, `o_mankind`, `they_ask_you`
- **RELATED_TOPICS:** `akhirah` no longer lists itself; every theme now has an entry.
- **Storage:** `AYAH_TAGS` moved out of `quranConnections.py` into `ayah_tags/s001.py …
  s114.py`, so each step touches one surah file. The 344 seed ayaat (62 surahs) were
  carried over unchanged, apart from the rename above.

### Themes added after the rework
- **2026-09-29, `jihad`** "Jihad & Striving" (Character): the ayaat that use the root
  j-h-d. `conflict` was renamed from "Jihad, War & Peace" to "War, Ethics & Peace".
- **2026-10-13, `success_failure`** "Success & Failure" (Spirit), on 196 ayaat in 58
  surahs. It goes on an ayah that names success or failure in its own words, and was
  found by searching the Arabic for these roots and then reading every hit:
  - success: falah (all 40 ayaat), fawz (27), sa'adah (11:105, 11:108), tawfiq (11:88),
    profit in the trade with Allah (2:16, 35:29, 61:10), the outcome that belongs to
    the righteous (7:128, 11:49, 13:22, 13:35, 13:42, 20:132, 28:83), effort that is
    accepted (17:19, 21:94), and who prevails where it is stated as a rule (2:249,
    3:12, 3:139, 3:160, 5:56, 8:36, 21:44, 37:173, 47:35, 58:21).
  - failure: khusran (56), khaybah (5), deeds that come to nothing by habt (16), by
    being wasted or cancelled (2:264, 7:139, 18:104, 47:1, 47:8, 47:33) or in a parable
    (3:117, 14:18, 24:39, 25:23), shaqawah, bawar (5), tabab (11:101, 40:37, 111:1)
    and fashal (all 4).
  - **Left out on purpose:** a victory or defeat in a battle (`conflict`, `battle_*`),
    nasr as help, "you cannot escape Allah" (mu'jizin, which the translation words as
    "cause failure"), "wretched is the destination" (bi'sa), the reward that is not
    lost (la nudi'u ajr), short measure in trade (26:181, 55:9, 83:3), and ayaat that
    describe an outcome without naming it (the scales in 101, the two gardens in 18).
  - The theme leads the list on 14 ayaat that say nothing else (23:1, 87:14, 91:9,
    91:10, 103:2 and the like); elsewhere it is added at the end.

### Stories of their own (2026-10-25, 140 → 152)
- Twelve narratives that had no theme are now `story_*` themes in Narratives, each on
  every ayah of its passages, named or not (rule 3): `story_iblis` (65 ayaat),
  `story_firawn` (286), `story_khidr` (18:60–82), `story_qarun` (10),
  `story_golden_calf` (30: 2:51–54, 2:92–93, 4:153, 7:148–154, 20:83–98),
  `story_bilqis` (27:20–44), `story_wife_of_aziz` (12:21, 12:23–35, 12:50–53),
  `story_talut` (2:246–251), `story_sons_of_adam` (5:27–32), `story_ashab_al_sabt`
  (10), `story_ashab_al_ukhdud` (85:4–10) and `story_abu_lahab` (111).
- Every passage was read in English before tagging. `story_firawn` is whole scenes
  (7:103–137, 10:75–92, 20:42–80, 26:10–68, 28:3–21, 28:32–42, 40:23–46, 43:46–56,
  44:17–31, 79:15–26 and shorter ones) plus every ayah that names him; the figure's
  hand-made list had skipped ayaat where Pharaoh speaks without his name (26:25).
  `story_iblis` leaves out ayaat about Satan in general (4:117, 4:120) and keeps his
  own words (4:118–119, 14:22).
- Each figure's `story` field in `data/quran_personalities.json` names the theme
  that is their story, which brings its ayaat onto their page. Six take an existing
  theme: Aisha `incident_ifk`, the Hypocrites `nifaq`, Aad `story_hud`, Thamud
  `story_salih`, the people of Lut `story_lut`, Midian `story_shuayb`.
- 2:249 and 66:11 now carry 7 tags; both are dense story ayaat.

### Personalities (197 free-form tags → shared vocabulary)
- All 79 retagged with theme keys, 2–7 each, including a `story_*` tag that ties each
  figure to their narrative (so the `story_musa` tag page lists Musa, Harun, Firawn,
  Haman, Qarun, Samiri, Khidr and Asiya alongside the ayaat).
- Same-meaning tags merged, e.g. `patience`+`sabr` → `sabr`; `arrogance`+`kibr` → `kibr`;
  `envy`/`jealousy`/`hasad` → `hasad`; `paradise`+`jannah` → `jannah`;
  `tyrant`/`oppressor`/`persecutor`/`persecutors`/`persecution` → `oppression`;
  `woman`/`women`/`greatest-women`/`mother` → `women`; `destroyed`/`destruction` →
  `history_lessons`; `revelation`+`wahi` → `revelation`; `young`/`youth` → the figure's
  story tag. Every one-to-one replacement is listed in `RETIRED_TAGS`.
- `prophet` → `prophethood`, `angel` → `angels`, `companion` → `sahabah`.
- Removed `straight`, `deviated`, `mixed`, `group` — they repeated the `path` and `type`
  fields (already in frontmatter and in the Filtered indexes), and were inconsistent
  (52 of the 54 straight-path figures had the tag).
- Tags that depended on context were replaced one by one, e.g. `power` → `leadership`,
  `egypt` → `story_musa`, `cave` → `hijrah` (Abu Bakr) or `story_ashab_al_kahf`,
  `trust` → `tawakkul` (Abu Bakr), `sacrifice` → `trial_test` (Ibrahim, Ismail) or
  `ihsan` (Ali), `most-mentioned` → dropped (the `mentioned_in` list shows it).

### Asma ul Husna
- All 99 names tagged: `asma_ul_husna` + 1–4 themes (e.g. Ar-Razzaq → `rizq`,
  `tawakkul`, `work_ethics`; Al-Wadud → `love_of_allah`, `rahmah`, `tawbah`).
- Duplicate categories merged: "Essential Names" + "Names of Essential Names" →
  "Names of Essential Nature"; "Names of Mercy" → "Names of Forgiveness & Mercy".
- `main.py` now writes `tags:` into each Asma note's frontmatter.

---

## Data notes (reported, not changed)

- Asma #49 and #66 are both transliterated "Al-Majid" (المجيد / الماجد); #56 and #78
  are both "Al-Wali" (الولي / الوالي).
- `data/quran_personalities.py` is out of sync with the JSON: `connections` already
  differed for 6 entries before this work, and tags now differ for all 79.
  `main.py` reads only the JSON.
- `munkar_nakeer` and `sumayyah` had no ayaat at all, named or not (both are known from
  hadith); removed 2026-10-25 at the owner's request. 77 figures.
- Asma notes are written without reading back the personal section after
  `GENERATED:END`, so anything written there would be overwritten on the next run.

---

## Phase 5 — review notes (2026-09-18)

- **Coverage:** 6,236 / 6,236 ayaat, average 2.56 tags per ayah. All 138 themes are
  used on ayaat; none is empty.
- **Exact-count checks passed** (`tag_audit.py` plus a text comparison against
  `data/en.json`):
  - `sajdah_tilawah` — exactly the 15 marked ayaat of the Mushaf.
  - `muqattaat` — exactly the 29 surahs that open with disjointed letters (30 ayaat,
    counting 42:2).
  - `o_believers` — 89 ayaat, matching every "O you who have believed" in the
    translation, with none mistagged and none missed.
- **Largest themes:** `akhirah` 794, `kufr` 733, `revelation` 439, `story_musa` 405,
  `nature_signs` 400. **Smallest:** `story_alyasa` 1, `story_dhulkifl` 2,
  `story_idris` 3, `battle_hunayn` 3 — each matching how briefly the Quran mentions them.
- **Cross-type reach:** every theme page on the site can now mix ayaat, personalities
  and Names of Allah, e.g. `sabr` = 112 ayaat + 15 personalities + 1 Name;
  `oppression` = 150 + 11 + 6; `story_musa` = 405 ayaat + 8 personalities.

---

## Session log

| Date | Work |
|------|------|
| 2026-09-17 | Phases 1–3 done. Created `ayah_tags/` and `tag_audit.py`; migrated 344 seed ayaat. |
| 2026-09-17 | Phase 4: surahs 1–72 deep-tagged. |
| 2026-09-18 | Phase 4 finished: surahs 73–114. All 6,236 ayaat tagged, all 138 themes in use. Phase 5 review done. |
| 2026-09-18 | Emojis removed from `THEMES` (5-tuple → 4-tuple). Index gained a **Notes** column from `main.theme_counts()` — ayaat + personalities + Names per tag. |
| 2026-10-13 | New theme `success_failure` on 196 ayaat (see the changelog). 140 themes. |
| 2026-10-25 | Twelve story themes on 491 ayaat (see "Stories of their own"). 152 themes. |
| 2026-10-25 | Munkar and Nakeer and Sumayyah removed: no ayaat named or not. 77 personalities. |

---

## Surah status

Generated by `python tag_audit.py --write` — do not edit by hand.
seed = partial tags from the original seed set · deep = every ayah reviewed.

<!-- AUDIT:START -->
- **Ayaat tagged:** 6236 / 6236 (100.0%)
- **Surahs deep-tagged:** 114 / 114 (6236 ayaat, 100.0% of the Quran)
- **Surahs with seed tags only:** 0 · **untouched:** 0
- **Themes:** 152 · on ayaat: 152 · not yet on any ayah: 0
- **Personalities tagged:** 79 / 79 · **Names of Allah tagged:** 99 / 99

| # | Surah | Ayaat | Tagged | Tags/ayah | Status |
|---|-------|-------|--------|-----------|--------|
| 1 | Al-Fatihah | 7 | 7 | 3.1 | deep |
| 2 | Al-Baqarah | 286 | 286 | 3.3 | deep |
| 3 | Ali 'Imran | 200 | 200 | 3.1 | deep |
| 4 | An-Nisa | 176 | 176 | 3.0 | deep |
| 5 | Al-Ma'idah | 120 | 120 | 3.3 | deep |
| 6 | Al-An'am | 165 | 165 | 2.8 | deep |
| 7 | Al-A'raf | 206 | 206 | 3.1 | deep |
| 8 | Al-Anfal | 75 | 75 | 3.0 | deep |
| 9 | At-Tawbah | 129 | 129 | 3.2 | deep |
| 10 | Yunus | 109 | 109 | 2.8 | deep |
| 11 | Hud | 123 | 123 | 2.8 | deep |
| 12 | Yusuf | 111 | 111 | 3.0 | deep |
| 13 | Ar-Ra'd | 43 | 43 | 3.1 | deep |
| 14 | Ibrahim | 52 | 52 | 2.9 | deep |
| 15 | Al-Hijr | 99 | 99 | 2.3 | deep |
| 16 | An-Nahl | 128 | 128 | 2.6 | deep |
| 17 | Al-Isra | 111 | 111 | 2.6 | deep |
| 18 | Al-Kahf | 110 | 110 | 2.8 | deep |
| 19 | Maryam | 98 | 98 | 2.6 | deep |
| 20 | Taha | 135 | 135 | 2.9 | deep |
| 21 | Al-Anbya | 112 | 112 | 2.4 | deep |
| 22 | Al-Hajj | 78 | 78 | 2.7 | deep |
| 23 | Al-Mu'minun | 118 | 118 | 2.2 | deep |
| 24 | An-Nur | 64 | 64 | 3.0 | deep |
| 25 | Al-Furqan | 77 | 77 | 2.4 | deep |
| 26 | Ash-Shu'ara | 227 | 227 | 2.3 | deep |
| 27 | An-Naml | 93 | 93 | 2.9 | deep |
| 28 | Al-Qasas | 88 | 88 | 3.1 | deep |
| 29 | Al-'Ankabut | 69 | 69 | 2.7 | deep |
| 30 | Ar-Rum | 60 | 60 | 2.4 | deep |
| 31 | Luqman | 34 | 34 | 3.1 | deep |
| 32 | As-Sajdah | 30 | 30 | 2.4 | deep |
| 33 | Al-Ahzab | 73 | 73 | 3.0 | deep |
| 34 | Saba | 54 | 54 | 2.6 | deep |
| 35 | Fatir | 45 | 45 | 2.4 | deep |
| 36 | Ya-Sin | 83 | 83 | 1.9 | deep |
| 37 | As-Saffat | 182 | 182 | 1.9 | deep |
| 38 | Sad | 88 | 88 | 2.4 | deep |
| 39 | Az-Zumar | 75 | 75 | 2.5 | deep |
| 40 | Ghafir | 85 | 85 | 2.8 | deep |
| 41 | Fussilat | 54 | 54 | 2.7 | deep |
| 42 | Ash-Shuraa | 53 | 53 | 3.0 | deep |
| 43 | Az-Zukhruf | 89 | 89 | 2.7 | deep |
| 44 | Ad-Dukhan | 59 | 59 | 2.3 | deep |
| 45 | Al-Jathiyah | 37 | 37 | 2.8 | deep |
| 46 | Al-Ahqaf | 35 | 35 | 3.1 | deep |
| 47 | Muhammad | 38 | 38 | 3.2 | deep |
| 48 | Al-Fath | 29 | 29 | 3.4 | deep |
| 49 | Al-Hujurat | 18 | 18 | 3.8 | deep |
| 50 | Qaf | 45 | 45 | 2.3 | deep |
| 51 | Adh-Dhariyat | 60 | 60 | 2.5 | deep |
| 52 | At-Tur | 49 | 49 | 2.2 | deep |
| 53 | An-Najm | 62 | 62 | 2.3 | deep |
| 54 | Al-Qamar | 55 | 55 | 2.4 | deep |
| 55 | Ar-Rahman | 78 | 78 | 1.8 | deep |
| 56 | Al-Waqi'ah | 96 | 96 | 1.8 | deep |
| 57 | Al-Hadid | 29 | 29 | 3.4 | deep |
| 58 | Al-Mujadila | 22 | 22 | 3.5 | deep |
| 59 | Al-Hashr | 24 | 24 | 3.5 | deep |
| 60 | Al-Mumtahanah | 13 | 13 | 4.4 | deep |
| 61 | As-Saf | 14 | 14 | 3.6 | deep |
| 62 | Al-Jumu'ah | 11 | 11 | 3.5 | deep |
| 63 | Al-Munafiqun | 11 | 11 | 3.5 | deep |
| 64 | At-Taghabun | 18 | 18 | 3.3 | deep |
| 65 | At-Talaq | 12 | 12 | 3.7 | deep |
| 66 | At-Tahrim | 12 | 12 | 4.6 | deep |
| 67 | Al-Mulk | 30 | 30 | 2.7 | deep |
| 68 | Al-Qalam | 52 | 52 | 2.4 | deep |
| 69 | Al-Haqqah | 52 | 52 | 2.2 | deep |
| 70 | Al-Ma'arij | 44 | 44 | 2.2 | deep |
| 71 | Nuh | 28 | 28 | 3.2 | deep |
| 72 | Al-Jinn | 28 | 28 | 3.2 | deep |
| 73 | Al-Muzzammil | 20 | 20 | 2.7 | deep |
| 74 | Al-Muddaththir | 56 | 56 | 2.2 | deep |
| 75 | Al-Qiyamah | 40 | 40 | 2.0 | deep |
| 76 | Al-Insan | 31 | 31 | 2.3 | deep |
| 77 | Al-Mursalat | 50 | 50 | 1.9 | deep |
| 78 | An-Naba | 40 | 40 | 2.0 | deep |
| 79 | An-Nazi'at | 46 | 46 | 2.5 | deep |
| 80 | 'Abasa | 42 | 42 | 2.0 | deep |
| 81 | At-Takwir | 29 | 29 | 2.3 | deep |
| 82 | Al-Infitar | 19 | 19 | 2.1 | deep |
| 83 | Al-Mutaffifin | 36 | 36 | 2.0 | deep |
| 84 | Al-Inshiqaq | 25 | 25 | 2.4 | deep |
| 85 | Al-Buruj | 22 | 22 | 2.9 | deep |
| 86 | At-Tariq | 17 | 17 | 1.8 | deep |
| 87 | Al-A'la | 19 | 19 | 2.3 | deep |
| 88 | Al-Ghashiyah | 26 | 26 | 1.6 | deep |
| 89 | Al-Fajr | 30 | 30 | 2.5 | deep |
| 90 | Al-Balad | 20 | 20 | 2.5 | deep |
| 91 | Ash-Shams | 15 | 15 | 2.7 | deep |
| 92 | Al-Layl | 21 | 21 | 2.5 | deep |
| 93 | Ad-Duhaa | 11 | 11 | 3.0 | deep |
| 94 | Ash-Sharh | 8 | 8 | 2.8 | deep |
| 95 | At-Tin | 8 | 8 | 2.6 | deep |
| 96 | Al-'Alaq | 19 | 19 | 2.4 | deep |
| 97 | Al-Qadr | 5 | 5 | 2.8 | deep |
| 98 | Al-Bayyinah | 8 | 8 | 3.4 | deep |
| 99 | Az-Zalzalah | 8 | 8 | 2.4 | deep |
| 100 | Al-'Adiyat | 11 | 11 | 2.7 | deep |
| 101 | Al-Qari'ah | 11 | 11 | 1.5 | deep |
| 102 | At-Takathur | 8 | 8 | 2.2 | deep |
| 103 | Al-'Asr | 3 | 3 | 4.0 | deep |
| 104 | Al-Humazah | 9 | 9 | 1.7 | deep |
| 105 | Al-Fil | 5 | 5 | 2.6 | deep |
| 106 | Quraysh | 4 | 4 | 3.2 | deep |
| 107 | Al-Ma'un | 7 | 7 | 2.9 | deep |
| 108 | Al-Kawthar | 3 | 3 | 3.7 | deep |
| 109 | Al-Kafirun | 6 | 6 | 2.8 | deep |
| 110 | An-Nasr | 3 | 3 | 3.7 | deep |
| 111 | Al-Masad | 5 | 5 | 4.2 | deep |
| 112 | Al-Ikhlas | 4 | 4 | 3.0 | deep |
| 113 | Al-Falaq | 5 | 5 | 3.2 | deep |
| 114 | An-Nas | 6 | 6 | 2.7 | deep |
<!-- AUDIT:END -->
