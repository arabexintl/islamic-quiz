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
2. Run `python3 build.py` – it rebuilds `index.html`.
3. Commit and push. GitHub Pages updates automatically.

## Files
- `src/app.html` – the game (HTML/CSS/JS, no dependencies)
- `data/` – question banks, one file per class, plus `meta.json`
- `index.html` – built, self-contained page (served by GitHub Pages)
