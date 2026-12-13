# Second review pass: MEANING errors in the MW2 Arabic translation

Folder: `mw2-arabic`
First read `REVIEW.md` (same files, same output format `reviews/batch_NN.json`, same check `python -I -X utf8 review_tool.py check NN`) and `TRANSLATE.md`.
A first pass already fixed spelling and obvious wording. This pass hunts what it MISSED: a native Arab reader, who knows the game,
should understand every line at once and find nothing odd.

## Read each line twice: (1) the Arabic alone as an Arab reader: does it make sense? (2) against the English: same meaning?

## Known error types (the first pass left these; look for more of the same)
1. **Possessive/"for" calque**: `X للعدو` means "X for the enemy", not "the enemy's X". Say `مدرعات العدو`, `معادية`, `لدى العدو`.
   Same trap with `ل` in other places ("للأمريكيين خطط" is fine only when it means "the Americans have"). `Al-Asad` is a place (قاعدة الأسد), not "the lion".
2. **Literal calques of English idioms/jargon**: "cook your grenades", "got our six" (= covering our back), "danger close", "copy", "bingo", "tango",
   "weapons free", "on me", "oscar mike". Use what Arabic military/gaming text really says, or a plain clear paraphrase. If a transliteration is how
   Arab gamers say it (مثل "كلايمور", "درون"), keep it.
3. **Wrong person/number/gender or dual/plural**: the player is ONE person (singular imperative) unless the English addresses a squad ("move out" to the team).
   Squad orders from Price/Foley are plural imperatives (اتبعوني). Female/male agreement of numbers and adjectives.
4. **Wrong verb meaning**: shoot/fire/hit/kill/down/drop/secure/clear/breach/hold/cover/pop (smoke), "check your fire" = cease fire (لا تطلقوا النار), "watch your fire".
5. **Names as words**: places and nicknames must not read as ordinary words (Al-Asad, Hornet, Badger, Hamburg...). Soap is **سوب**.
6. **Numbers/codes**: digits stay Western, units/ordinals correct (الثاني، الثالثة).
7. **Menu and button text**: one short imperative per button, consistent across the batch (see REVIEW.md rule 5); UI nouns that real Arabic games use
   (الإعدادات، الخيارات، المهام، النتيجة، الصحة، الذخيرة).
8. **Tone**: soldiers speak short and direct; no stiff written-style sentences in radio chatter; but keep MSA grammar (no dialect words).

## Rules for edits
- Same hard rules as REVIEW.md (codes unchanged, same line breaks, length not longer than the English: the checker enforces it).
- Change a line only when it is WRONG or clearly not what an Arab would say. Do not rewrite correct lines for taste. No hamza/tashkeel churn:
  bare alef is correct for hamza wasl (ال، ابق، اترك، الاتصال); Form IV imperatives take qat (أسقط، أبق، أخرج، أدخل).
- Give the reason in English, max 12 words. An empty `{}` is fine for a clean batch, but a pass with 0-2 changes on 170 lines is suspicious: re-read.
- Final answer: one line per batch `batch NN: X changes`. Nothing else.
