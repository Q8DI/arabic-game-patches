# Review pass: fix wrong Arabic in the Call of Duty 4 translation

Folder: `cod4-arabic`
Read `TRANSLATE.md` first (rules, glossary, name spellings). You review the batches NN given in your task.

## Input / output
- English: `out/batches/batch_NN.json`. Arabic now: `translations/batch_NN.json` (do NOT edit it).
- `out/todo.json` lists per batch the NEW translations (never reviewed): read every one of them against the English.
  The other lines were copied from the Modern Warfare 2 translation, reviewed twice already: change one only for a clear
  error, a wrong word sense in this game, or a clash with the TRANSLATE.md name spellings.
- You write `reviews/batch_NN.json` = `{KEY: ["new Arabic", "reason in English, max 12 words"]}`, ONLY keys you change.
  Use the Write tool (UTF-8 JSON). An empty `{}` is a valid answer for a clean batch.
- Check: `python -I -X utf8 review_tool.py check NN` must print `0 problem(s)` before you finish.
  It enforces: same codes (`&&1`, `^2`, `[{+attack}]`), same number of line breaks, only letters the font has, and the
  new Arabic NOT longer than the English. If a fix is too long, shorten it or leave the line.

## Read each new line twice: (1) the Arabic alone, as an Arab reader: does it make sense? (2) against the English: same meaning?

## Errors to fix
1. Wrong meaning or word sense (shoot/fire/hit/down/drop/secure/clear/breach/hold/cover/pop, "check your fire" = لا تطلقوا النار).
2. Calques of idioms and radio jargon ("copy", "tango", "weapons free", "on me", "oscar mike", "danger close"): say what an Arab
   military or gaming text says. `X للعدو` is NOT "enemy X": say مدرعات العدو / معادية / لدى العدو.
3. Ungrammatical Arabic: gender/number agreement, preposition, construct phrase, command vs report. The player is ONE person
   unless the English addresses a team.
4. Spelling: hamza (أ إ ء ئ ؤ), ة/ه, ى/ي, ظ/ض, ذ/ز, ث/س/ص. Bare alef is correct for hamza wasl (ال، اسم، ابق، اترك، الاتصال);
   Form IV imperatives take أ (أسقط، أبق، أخرج، أدخل). Missing tanween is not an error (the font has no marks).
5. Names read as words, or spelled differently from TRANSLATE.md (Soap سوب، Price برايس، Gaz غاز ...).
6. Menu buttons: one short imperative, consistent across the batch. Same English phrase = same Arabic.
7. Text left English that should be Arabic (weapon model names, codes, file names stay English).

## Not errors
Style preferences, synonyms, correct shorter wording, missing "ال" in headings. Never rewrite a correct line for taste.

Final answer: one line `batch NN: X changes` per batch. Nothing else.
