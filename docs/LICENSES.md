# Third-party content — provenance and what is still unresolved

The generator's own code is ours. Almost everything it *reads* is someone
else's work. This file records where each dataset came from and what is
known about its terms, so the question can be answered without re-deriving it.

**Status: two of the four datasets have no verifiable licence.** That is a
blocker for publishing, not for developing. It is tracked below.

This is a record of what the files say, not legal advice.

---

## 1. Recitation audio — unresolved, not distributed

| | |
|---|---|
| **Files** | `data/AlafasyAudio/` (6,238 mp3, ~1.7 GB), `data/audio/` (6,348 mp3, ~440 MB) |
| **Reciters** | Mishary Rashid Alafasy; Saad al-Ghamdi (`data/audio/.sources` says "Ghamadi ~ 40kbps") |
| **Stated source** | `http://www.versebyversequran.com/site/licence/` — recorded in `data/audio/.sources` and in `data/AlafasyAudio/000_license.html` |
| **In git?** | **No.** Untracked and git-ignored as of the "Stop tracking recitation audio" commit. Files remain on local disk. |

### What the licence file actually says

`data/AlafasyAudio/000_license.html` contains one sentence and a link:

> Please note that use of these MP3s is only allowed if you comply with the
> license details: http://www.versebyversequran.com/site/license

### Why this is unresolved

That link is dead. Checked 2026-09-18:

- `versebyversequran.com/site/license` → **HTTP 404**
- `versebyversequran.com/site/licence/` → **HTTP 404**
- the domain now serves **everyayah.com**, whose recitation listing
  (`everyayah.com/recitations_ayat.html`) publishes **no licence, copyright
  or redistribution terms at all**

So the terms these files tell you to comply with cannot currently be read.
The obligation does not disappear because the page is gone — it just means
compliance is unverifiable today.

### What is needed from you

1. **Contact everyayah.com** (contact form on the site) and ask for the terms
   that applied to the Alafasy and Ghamdi ayah-by-ayah mp3 sets, in writing.
   Save the reply in this folder.
2. **Or go to the reciter's own distributor.** Alafasy audio is published in
   several places with explicit terms; sourcing from one that states them is
   simpler than reconstructing a dead page.
3. **Decide what the site actually serves.** Right now `AUDIO_MODE=api`
   hotlinks `cdn.islamic.app`, so you are not redistributing anything — but
   you are depending on a third party with no stated terms or uptime promise,
   and hotlinking can be withdrawn without notice. If audio matters to the
   product, self-hosting under a licence you can point to is the stable answer.
4. **Until then, keep the mp3s out of git.** Already enforced by `.gitignore`.

---

## 2. Quran text — `data/quran.json`

The Arabic text of the Quran is not itself under copyright. A *particular
digital edition* can carry rights in its encoding, vocalisation and metadata.
**Source, checked on 2026-12-17:** the King Fahd Glorious Quran Printing
Complex's Uthmani Hafs text, as Quran.com serves it (`text_qpc_hafs`,
`https://api.quran.com/api/v4/quran/verses/qpc_hafs`). Of the 6,236 ayaat,
5,095 match it exactly once the ayah number Quran.com appends is removed, and
all 6,236 have the same letters and harakat; the rest differ only in tatweel
(U+0640) and in spaces. It matches neither Tanzil's Uthmani text nor
Quran.com's `text_uthmani`. The owner believed it came from Quran.com. The Sources
page credits the Complex as publisher and Quran.com as where it was taken from.

---

## 2a. Indo-Pak Quran text — `data/indopak/`

| | |
|---|---|
| **File** | `data/indopak/digital-khatt-indopak-ayah-by-ayah-script.json` (6,236 ayaat), unmodified |
| **Edition** | Digital Khatt Indo-Pak script, ayah by ayah |
| **Source** | Tarteel's Quranic Universal Library, https://qul.tarteel.ai/resources/quran-script/566 (download needs a QUL login; the owner downloaded it on 2026-10-25) |
| **Download** | `digital-khatt-indopak-ayah-by-ayah-script.json.zip`, sha256 `b22ea5186b0fb2af6955eb26f8457ff1d4bf62b1d862ad7945ff5500ae1f5245`; the json inside, sha256 `d2fb36ebe77a4e14ec361ad832d80bcca9125de8f20c1f82b94577b96e7e33ef` |
| **Terms** | QUL's page for it says "We don't have copyright information for this resource." QUL's FAQ allows use of its data, commercial use included, subject to each resource's own terms; this one lists none. The same text ships in Digital Khatt's MIT-licensed website code (github.com/DigitalKhatt/digitalkhatt-js). Credit: Digital Khatt / Tarteel QUL. |
| **Font** | It only renders correctly in its own font, DigitalKhatt IndoPak 0.1 (© 2024 Amine Anane, © 2024 Tarteel Inc.), SIL Open Font License 1.1, from the same QUL page (`DigitalKhattIndoPak.otf.zip`, sha256 `a97bbcdf9bfac86a0839c33053b115cf6cdd5ecc876db7e2757b9faaee561c7c`). The site serves it from `quartz/static/fonts/` with its licence. |

Both editions are written into the notes exactly as published (`tadabbur/mushaf.py`;
a test checks every ayah). The Indo-Pak text numbers Al-Fatihah as South Asian
mushafs do, the Bismillah unnumbered, so its end-of-ayah signs there run one
behind the ayah keys; its 1:1 ends in an unnumbered end-of-ayah sign, and is the
Bismillah over every surah in Indo-Pak mode. Both are shown as published (owner's
choice, 2026-10-25).

We first looked at QUL's "Indopak Nastaleeq" text (also on Quran.com's API), but
its font, AlQuran IndoPak by QuranWBW, says "NOT FOR DISTRIBUTION … WITHOUT
WRITTEN NOTICE BY QURANWBW.COM", so it was not used.

---

## 3. Translations — `data/en.json`, `data/ur.json`

| File | Translation | Recorded source |
|---|---|---|
| `en-saheeh/english_saheeh_v1.1.2-csv.1.csv` | Saheeh International, issued by Noor International Center | QuranEnc.com, https://quranenc.com/en/browse/english_saheeh, version 1.1.2 of 2025-06-24, downloaded on 2026-12-25, unmodified. sha256 `6029cb17db0365e93856f2fec15561db64f3609dba90e28c72358ce71cacbc5e` |
| `en.json` (not used since 2026-12-25) | Sahih International, an older and faulty copy ("your gods" for "our gods" at 43:58) | fawazahmed0/quran-api, edition `eng-ummmuhammad` |
| `ur.json` | Syed Abul A'la Maududi (Tafheem ul Quran); earlier notes said Jalandhry, but the text matches Maududi's (checked on 2026-09-29 against quran.com translation 97) | fawazahmed0/quran-api, edition `urd-abulaalamaududi` |

**QuranEnc's terms** (on its home page, read on 2026-12-25) allow downloading and
republishing if: nothing is modified, added or deleted; the publisher and
QuranEnc.com are named; the version number is shown; notes on the translation are
reported to them; the translation is updated to their latest version; no
inappropriate ads stand beside it. The footnotes are therefore shown on each ayah's
page, and the Sources page shows the version. We have not verified QuranEnc's own
agreement with the first publisher, Dar Abul-Qasim. Check for a new version:
https://quranenc.com/check/english_saheeh/v1.1.2-csv.1

The sources of `en.json` and `ur.json` were found on 2026-12-17: the files have that API's
`{chapter, verse, text}` format, and every ayah of Al-Baqarah matches those two
editions exactly (https://github.com/fawazahmed0/quran-api). The API does not
license the translations; their rights stay with their publishers.

Both are modern works under copyright.

**Needed from you:** permission for Maududi's translation. Permission requests are drafted
in the vault's task "Permissions for the tafsirs, translations and audio".
Attribution is on the Sources page (`tadabbur/sources.py`).

---

## 3a. Word table — `data/words/words.tsv`

Built by `words_table.py`, 2026-12-25: 77,424 words with an English and an Urdu
meaning, lemma and root. The word card on an ayah's page uses it, when the vault is
built with `WORD_MEANINGS=on` (the default since 2026-12-27; `off` takes it out). The same setting
puts the credits on the Sources page.

**State, 2026-12-27:**

- **Urdu: may be used.** It is QUL's "Urdu wbw translation" (QUL id 104). The API
  names the same id, 8 ayaat compared with QUL's public word pages agree (263 of
  266 meanings found), and the four ayaat with shifted meanings are shifted the
  same way there. The QUL Licence allows use and changes, also commercial, while
  reading the Quran stays free and the data is not sold. It asks for a link to the
  licence page, https://qul.tarteel.ai/resources/translation/urdu-wbw-translation?tab=licence
  (on the Sources page), and for errors to be reported.
- **English: permission from Dr. Shehnaz Shaikh, recorded 2026-12-28**, for
  non-commercial use, with two links, which are on the Sources page. The reply:

  > You have the permission to use our work for non- commercial use.
  > Please add links
  >
  > 1. Paperback in 3 volumes available on Amazon since 2010 at - https://amzn.to/3NVyXoB
  >
  > 2. Free videos of the Word-for-word English translation of the Entire Quran available at- bit.ly/46xVlfm
  > جزاك الله خير
  > Dr. Shehnaz Shaikh

  Still open: Quran Foundation, asked about the corpus's revision of this work
  (Kais Dukes). The site must stay non-commercial while it shows these meanings.
- **English, before that reply: published on the owner's decision** (2026-12-27): it goes
  live with credit, the owner then writes to the rights holders with the link, and
  it is taken down if they ask. QUL lists the set (id 59) as
  "Permission required", rights holder Kais Dukes, and marks that entry
  "unverified":
  https://qul.tarteel.ai/resources/translation/english-word-by-word-translation?tab=licence
  The corpus's site puts the corpus under the GNU licence, but says its word by
  word translation "is derived from work originally compiled by Shehnaz Shaikh and
  Kausar Khatri" (https://corpus.quran.com/contact.jsp). Their
  book reserves all rights and asks for the compilers' prior written permission; its
  PDF is free for personal use only (July 2007 edition, read on archive.org on
  2026-12-27, where uploaders have marked copies "public domain" without showing
  a right to). QUL's other English set belongs to Darussalam, also all rights
  reserved. No openly licensed English set was found.
- **No API.** Both languages come from QUL's own downloads since 2026-12-27
  (`words_table.py`, with their checksums), and the Arabic is lined up with the
  corpus's own words. Quran Foundation's Developer Terms (last updated 2026-11-20)
  forbid storing the API's content for more than a week. Against the table built
  from the API, 172 English meanings changed, nearly all in "O you who believe",
  where each word now has its own part.
- `data/words/words.tsv` has been in the public generator repo since `93a1a7c2`,
  the English included.

| | Lemma and root | Word meanings |
|---|---|---|
| **Source** | Quranic Arabic Corpus, morphology version 0.4, © 2011 Kais Dukes | QUL's "English Word by Word Translation" (file of 2025-12-04) and "Urdu wbw translation" (file of 2025-05-27), downloaded by the owner on 2026-12-27 |
| **Taken from** | A copy at github.com/cltk/arabic_morphology_quranic-corpus, byte-identical to one at github.com/bnjasim/quranic-corpus (the corpus's own page asks for an email address) | https://qul.tarteel.ai/resources/translation/english-word-by-word-translation and https://qul.tarteel.ai/resources/translation/urdu-wbw-translation (login needed) |
| **Checksum** | sha256 `a1d12923815341face765083805d2148ed2d9f5cc3f7d6665219d887675d8c46` | in `words_table.py`, `QUL_FILES` |
| **Terms** | GNU GPL. The file may be copied but not changed; any website may use the annotation if it names the Quranic Arabic Corpus and links to http://corpus.quran.com | QUL lists its "Urdu wbw translation" under the QUL Licence: free in any project while reading the Quran stays free, not sold as data, with a link to the licence page and errors reported to QUL. The English: non-commercial use, by permission of Dr. Shehnaz Shaikh; Quran Foundation has not replied yet, see above |

The corpus file also carries the Tanzil Uthmani text (CC BY-ND 3.0). The table
does not use it: its Arabic is `data/quran.json`.

Errors in the Urdu source, to report to QUL: at 2:181, 2:275, 29:56 and 38:3 the
meanings stand one or two words off. They are left empty (`URDU_SLID`). A shift
over fewer than about three words would not have been found.

All 304 words without Urdu are in `data/words/urdu_missing.tsv`, where a meaning can
be written in by hand. Those meanings are ours, not the source's: once there is one,
the Sources page says so.

---

## 4. Urdu tafsir — `data/ur-bayan-ul-quran/`

Bayan ul Quran by Dr. Israr Ahmad, one JSON file per ayah (6,236). Downloaded
on 2026-09-29 from the quran.com API, tafsir id 159
(`https://api.quran.com/api/v4/tafsirs/159/by_chapter/{surah}`). The HTML was
reduced to plain paragraphs, with `_` escaped and stray backticks dropped for
Markdown.

Dr. Israr Ahmad often explains several ayaat in one passage, which quran.com
stores on the first ayah with empty entries after it. `covers` records the
passage as `[first, last]`, so the notes can say how far a passage reaches
and point the other ayaat back to it. quran.com also chains a surah's opening
ayaat onto the previous surah's last passage; those get `covers: null`
instead, since that passage is about a different ayah.

This is a work under copyright (Markazi Anjuman Khuddam-ul-Quran, Lahore).

**Needed from you:** permission or a licence to republish it.

---

## 4b. Urdu tafsir — `data/ur-tazkirul-quran/`

Tazkirul Quran by Maulana Wahiduddin Khan, one JSON file per ayah, shown
below Bayan ul Quran. It was once published under the heading "Bayan ul
Quran" by mistake. The source repeats a passage in full on every ayah it
covers; `data.load_tazkirul` treats a run of identical ayaat as one passage.

Source, found on 2026-12-17: spa5k/tafsir_api
(https://github.com/spa5k/tafsir_api), slug `ur-tazkirul-quran`. Surah 95's
file is identical to the API's.

This is a work under copyright (CPS International / Goodword Books).

**Settled: permission granted** by email from Goodword Books (Saniyasnain Khan),
recorded on 2026-12-25. The commentary may be included in our app or website; the
reply calls it "copyright-free". Condition: name Maulana Wahiduddin Khan and
Prof. Farida Khanam, and Goodword Books and CPS International as the publishers.
The Sources page does. The full reply is in the vault's task "Permissions for the
tafsirs, translations and audio".

---

## 5. Thumbnails — `thumbnailGenerator/`

Generated locally with ComfyUI (`batch_generate.py` posts to a local instance).
Rights depend on the checkpoint used and its licence.

**Settled, 2026-12-25 (owner):** the Sources page says the pictures are made by
AI with ComfyUI; the model is not named.

---

## 6. Themes, Names' explanations, personalities' stories

Written by Claude (Anthropic), as the owner stated on 2026-12-25: the themes and
the tagging, the explanations of the Names of Allah and the stories of the
personalities. The Sources page says so under "Made with AI".

---

## Summary of open actions

| # | Item | Action | Blocks publishing? |
|---|---|---|---|
| 1 | Recitation audio | Get terms in writing, or re-source | Only if you self-host audio |
| 2 | Quran text | Identify the edition, add attribution | Low risk |
| 3 | Translations | Identify source, add attribution | **Yes** — attribution is expected |
| 4 | Bayan ul Quran | Get permission (asked, waiting) | **Yes** |
| 3a | Word table | English: write to the rights holders once live, remove if they ask. Urdu: report the four errors to QUL | No (owner's decision, 2026-12-27) |

When each is settled, replace the "needed from you" line with the answer and
a link to where it is recorded.
