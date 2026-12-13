# Review pass: fix wrong Arabic in the MW2 translation

Folder: `mw2-arabic`
Read `TRANSLATE.md` first (rules, glossary). You review batches NN given in your task.

## Input / output
- English: `out/batches/batch_NN.json`. Arabic now: `translations/batch_NN.json` (do NOT edit it).
- You write `reviews/batch_NN.json` = `{KEY: ["new Arabic", "reason in English, max 12 words"]}`, ONLY keys you change.
  Write it with the Write tool as UTF-8 JSON. An empty `{}` is a valid answer for a clean batch.
- Check: `python -I -X utf8 review_tool.py check NN` must print `0 problem(s)` before you finish.
  It enforces: same codes (`&&1`, `^2`, `[{+attack}]`), same number of line breaks, only letters the font has, and the
  new Arabic NOT longer than the English (length rule). If a fix is too long, shorten it or leave the line.

## What counts as an error (fix these)
1. Wrong meaning or wrong word sense (e.g. "good kill" must be "قتل جيد" / "إصابة موفقة", not "قتلة جيدة"; "No multitexture" ungrammatical).
2. Ungrammatical Arabic: wrong gender/number agreement, wrong case ending that changes the word, wrong preposition,
   broken construct phrase (إضافة), wrong verb form (command vs report), literal word-by-word calques that no Arab would write.
3. Wrong or odd vocabulary for a game: use the natural gaming/military word (e.g. "mission failed" فشلت المهمة, "checkpoint" نقطة الحفظ).
4. Spelling errors: hamza (أ إ ء ئ ؤ), ة/ه, ى/ي, ظ/ض, ذ/ز, ث/س/ص. Missing tanween (بعيدا) is NOT an error: the font has no marks.
5. Inconsistency inside the batch: same English phrase, different Arabic; menu items mixing verb forms (all imperative, or all nouns).
6. Speaker tags (`^2Name: ^7`): use the glossary spelling. NOTE: Soap is now **سوب** (not صابون): change every صابون that is the character.
7. Text left English that should be Arabic (but weapon model names, codes, file names stay English).

## What is NOT an error (leave it)
- Style preferences, synonyms, shorter/longer but correct wording, missing tanween, dropping "ال" in headings.
- Lines kept English (null). Do not translate them.
- Do not "improve" a line that is already correct. A good batch changes few lines; most batches change 5-20 of ~170.

## Method
Read the English and the Arabic side by side for EVERY line; do not skim. If the English is ambiguous (game jargon), think what
the line is in Modern Warfare 2 (menu, objective, subtitle, error box) before judging.
Final answer: one line `batch NN: X changes` per batch. Nothing else.

## Spelling rules to apply (checked against ar.wikipedia hamza page and Unicode)
- Bare alef is CORRECT for hamza wasl: ال, اسم ابن ابنة اثنان امرأة, imperative of 3-letter verbs (ابق = stay, اترك, اذهب), masdar/past/imperative of verbs over 4 letters (الاتصال الانضمام). Do NOT change those to أ/إ.
- Hamza qat' words need أ إ آ: أنت أن إن إذا إلى إلا أو أي أيضا أكثر أمام.
- Final ى vs ي: إلى على حتى متى لدى (preposition) but لديّ/عليّ (my/on me) are written with ي.
- Isolated/final shapes are fine; do not add tashkeel (font has none).
- Form IV (أفعل) imperatives take hamza qat: أسقط (shoot down), أبق (keep), أخرج (take out), أدخل (insert), أعد, أطلق. Decide from the ENGLISH meaning.
- NEVER write "X للعدو" for "enemy X": say مدرعات العدو / ستارة دخان معادية / لدى العدو.
