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
| `en.json` | Sahih International | fawazahmed0/quran-api, edition `eng-ummmuhammad` |
| `ur.json` | Syed Abul A'la Maududi (Tafheem ul Quran); earlier notes said Jalandhry, but the text matches Maududi's (checked on 2026-09-29 against quran.com translation 97) | fawazahmed0/quran-api, edition `urd-abulaalamaududi` |

Both sources were found on 2026-12-17: the files have that API's
`{chapter, verse, text}` format, and every ayah of Al-Baqarah matches those two
editions exactly (https://github.com/fawazahmed0/quran-api). The API does not
license the translations; their rights stay with their publishers.

Both are modern works. Sahih International in particular is widely mirrored
but is **not** public domain, and its publisher's terms are usually
non-commercial with attribution.

**Needed from you:** the publishers' terms. Permission requests are drafted
in the vault's task "Permissions for the tafsirs, translations and audio".
Attribution is on the Sources page (`tadabbur/sources.py`).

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

**Needed from you:** permission or a licence to republish it.

---

## 5. Thumbnails — `thumbnailGenerator/`

Generated locally with ComfyUI (`batch_generate.py` posts to a local instance).
Rights depend on the checkpoint used and its licence.

**Needed from you:** note which model produced them, so the question can be
answered later without guessing.

---

## Summary of open actions

| # | Item | Action | Blocks publishing? |
|---|---|---|---|
| 1 | Recitation audio | Get terms in writing, or re-source | Only if you self-host audio |
| 2 | Quran text | Identify the edition, add attribution | Low risk |
| 3 | Translations | Identify source, add attribution | **Yes** — attribution is expected |
| 4, 4b | Both tafsirs | Get permission for each | **Yes** |
| 5 | Thumbnails | Record the model | Low risk |

When each is settled, replace the "needed from you" line with the answer and
a link to where it is recorded.
