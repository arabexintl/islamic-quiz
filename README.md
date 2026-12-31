# islamic-quiz

Self-quiz game for **നബി ﷺ യുടെ അബൂബക്ർ رضي الله عنه**, the class series by Mujahid al Hikami.

## Modes
- **Quiz** – 25 s per question, speed + 🔥 streak bonus, one 50:50 and one skip per round, explanation after every answer, best score saved on the device, retry wrong answers.
- **Flashcards** – tap to flip, for revision.
- **Mix** – 20 random questions from all classes.

## Adding a new class
1. Add `data/class-NN.json` (copy an existing one). Each question:
   ```json
   {"q": "ചോദ്യം", "options": ["A", "B", "C", "D"], "answer": 0, "explain": "വിശദീകരണം"}
   ```
   `answer` is the index (0–3) of the correct option. Options are shuffled in the game.
   For a question about a specific incident, name the incident inside the question itself (e.g. "ദാത്തുസ്സലാസിൽ യാത്രയിൽ…"), so it can be answered without guessing which event is meant.
   Keep options similar in length so the right answer is not obvious from its length.
2. Run `python3 build.py` – it rebuilds `index.html`.
3. Commit and push. GitHub Pages updates automatically.

## Files
- `src/app.html` – the game (HTML/CSS/JS, no dependencies)
- `data/` – question banks, one file per class, plus `meta.json`
- `index.html` – built, self-contained page (served by GitHub Pages)

## Features (all on the student's own phone, nothing to manage)
- 📅 Daily question + day streak (same question for everyone each day)
- 📕 My mistakes – wrong answers are collected; answered right → removed
- Progress map with ★ per class (50/70/90%) and levels 🌱 → 📖 → ⭐ → 🏆
- 📲 WhatsApp score card (image + link; falls back to a text message)
- Install on phone (PWA: `manifest.json`, `sw.js`, icons) – works offline

Note: mistakes are stored by question position (`class-01#3`), so add new questions at the **end** of a class file.

## Content rules
All content comes **only from the class transcripts** (Ustad's own words, references and examples).
Per class file, besides `questions`:
- `notes` – detailed class note: `[{h, p[]}]`; a line starting with `> ` is a quoted saying, `• ` is a list item. Shown as a plain reading page ("ക്ലാസ് നോട്ട്")
  Each note is also published as a PDF (`notes/<class id>.pdf`, "PDF Download" button). After editing notes run `python3 build.py && python3 scripts/make_pdf.py`.
- `arabic` – `{ar, ml}`: Arabic phrases quoted in class and their meaning (Arabic → meaning game)
- `truefalse` – `{s, t, fix}`: statements for the 60-second True/False game
Shared files: `data/games.json` (`quotes` for "ആര് പറഞ്ഞു?", `orders` for "ക്രമത്തിൽ അടുക്കുക"), `data/glossary.json`.

## Weekly Challenge
Same 10 questions for everyone in a week (Monday–Sunday), picked by a seed from the week's date.
Link straight to it with `#weekly`. The first attempt's score is the one recorded.

## Weekly live class card
`data/meta.json` → `live`: weekday (4 = Thursday), time (IST, 24h), `anchor` (a known class date and its number; later class numbers are counted by week), where, note, WhatsApp group link (`groups`: Gents and Ladies), course details (`about`) and fee details (`fee`, shown only behind the "ഫീ അടക്കാനുള്ള വിവരങ്ങൾ" button). The home screen shows "അടുത്ത ക്ലാസ്" with the day/time, "Live · ഇപ്പോൾ നടക്കുന്നു" during the class (90 min), and a "join the WhatsApp group" button. Times are computed in IST whatever the phone's time zone. If a week is skipped, update `anchor`.

Link preview image: `python3 scripts/make_og.py` renders `og-v3.png`. WhatsApp caches previews per image URL, so give a changed image a new file name and update `og:image`.

Arabic: sayings quoted in class are stored in Arabic script (`scripts/arabic_map.py` maps the transcript transliterations). In notes, a line `> ARABIC (ref) — meaning` shows the Arabic on its own line; Arabic inside Malayalam text is wrapped automatically for right-to-left display.

## Unlisted page: `/qisas/`
«قصص أبي بكر الصديق» – searchable collection of reports about Abu Bakr رضي الله عنه with source, lesson and who stated it. The whole page, controls included, is in Arabic.
It is **not linked from the quiz on purpose** (and is `noindex`); it opens only by its address. Do not add a link to it in `src/app.html`.
Source of the text is a Claude Doc. To update: save full reads of the doc, then
`python3 scripts/import_qisas.py READ1 READ2 && python3 scripts/build_qisas.py`, commit and push.
- `qisas/stories.json` – the data; `src/qisas.html` – the page; `qisas/index.html` – built file

## Stand-alone course page
`join/index.html` (built from `src/join.html` and `data/meta.json` → `live`) is for people outside the course: course details, fee details behind a button, Gents/Ladies group buttons. It has no link into the portal. Live: https://arabexinternational.com/islamic-quiz/join/
