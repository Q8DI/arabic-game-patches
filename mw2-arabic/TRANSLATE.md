# Translating Call of Duty: Modern Warfare 2 (2009) into Arabic

You translate game text batches. Folder: `mw2-arabic` (your worktree copy).

## Input / output
- English: `out/batches/batch_NN.json` = `{KEY: "English text"}`.
- You write: `translations/batch_NN.json` = `{KEY: "Arabic text"}`, the SAME keys, nothing else.
  Use `null` to keep a line in English (only for: pure numbers/codes, file names, developer/debug strings,
  weapon model names like "M4A1", "AK-47", "SCAR-H", "Barrett .50cal" — those stay English as null).
- Write the file with the Write tool as UTF-8 JSON (for big batches write it in parts, then merge with a short
  Python script saved as a file). Never edit anything in `out/` or other batches.

## Check (required)
Run `python -I -X utf8 check_batch.py translations/batch_NN.json` and fix every problem it prints until it says
`0 problem(s)` and exits OK. A batch is not done before that.

## Hard rules (the checker enforces them)
1. **Length**: the Arabic must not cost more than the English length. Arabic is usually shorter; if a line is too
   long, rephrase it shorter (drop filler words, use shorter synonyms). Never cut meaning badly.
2. **Codes stay exactly**: `&&1`, `&&2`, `[{+attack}]`-style bind codes, `[{FAKE_INTRO_SECONDS:32}]`, `%s`/`%d`, and colour
   codes `^1` `^2` `^7`... Keep each one, and put colour codes in front of the same words
   (e.g. `^2Ghost: ^7Clear the area!` -> `^2غوست: ^7أخلوا المنطقة!`).
3. **Line breaks**: keep exactly the same number of `\n` as the English, at natural places.
4. **Letters**: only plain Arabic letters (ء آ أ ؤ إ ئ ا ب ة ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ى ي),
   Arabic punctuation ، ؟ ؛, Western digits 0-9 and normal ASCII punctuation.
   NO harakat/tashkeel, NO tatweel ـ, NO Arabic-Indic digits ٠-٩, NO Persian letters (پ چ گ ژ ک ی), NO « » quotes, NO emoji.

## Style
- Modern Standard Arabic, short and punchy like a war game. Soldiers' dialogue (SUBTITLE_*, VIDSUBTITLES_*) natural
  and spoken-sounding but still MSA.
- Speaker tags: transliterate and keep the SAME spelling in every line: Soap صابون، Price برايس، Ghost غوست، Roach روتش،
  Shepherd شيبرد، Makarov ماكاروف، Foley فولي، Dunn دَن (write دن), Rojas روخاس، Hesh هيش، Overlord أوفرلورد،
  Nikolai نيكولاي، Allen ألين، Sgt. الرقيب، Cpl. العريف، Capt. النقيب، Pvt. الجندي، Lt. الملازم، Gen. الجنرال،
  Ranger الرينجر، Team 141 الفريق 141، TF 141 الفرقة 141، Task Force القوة الضاربة.
- Places: Afghanistan أفغانستان، Brazil البرازيل، Rio ريو، Washington D.C. واشنطن، Moscow موسكو، Gulag غولاغ،
  Zakhaev زاخايف، Russian الروسي، Ultranationalists القوميون المتطرفون، Army Rangers الرينجرز.
- Weapons in sentences: grenade قنبلة، flashbang قنبلة صوتية، claymore لغم كلايمور، C4 سي فور، javelin جافلين،
  AC-130 إيه سي 130 (Latin letters are allowed: write AC-130 as is).
- Menus/buttons: short imperative words (Start ابدأ، Back رجوع، Yes نعم، No لا، OK موافق، Cancel إلغاء، Apply تطبيق).
- Spec Ops (SO_*): mission names and rules, short. DEADQUOTE_*: translate the quote, then `- ` and the person's name in Arabic.
- Credits are not in the batches (names stay as they are).
