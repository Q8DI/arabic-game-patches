# Translating Call of Duty: World at War into Arabic

You translate game text batches. Folder: `waw-arabic`.

## Input / output
- English: `out/batches/batch_NN.json` = `{KEY: "English text"}`.
- You write: `translations/batch_NN.json` = `{KEY: "Arabic text"}`, the SAME keys, nothing else.
  Use `null` to keep a line in English (only for: pure numbers/codes, file names, developer/debug strings,
  weapon model names like "MP40", "Thompson", "M1 Garand" — those stay English as null).
- Write the file with the Write tool as UTF-8 JSON (for big batches write it in parts, then merge with a short
  Python script). Never edit anything in `out/` or other batches.

## Check (required)
Run `python check_batch.py translations/batch_NN.json` and fix every problem it prints until it says
`0 problem(s)` and exits OK. A batch is not done before that.

## Hard rules (the checker enforces them)
1. **Length**: the Arabic must not cost more than the English length. Arabic is usually shorter; if a line is too
   long, rephrase it shorter (drop filler words, use shorter synonyms). Never cut meaning badly.
2. **Codes stay exactly**: `&&1`, `&&2`, `[{+attack}]`-style bind codes, `%s`/`%d`, and colour codes `^1` `^7`...
   Keep each one, and put colour codes in front of the same words (e.g. `^1ROEBUCK: ^7Stay strong.` →
   `^1روباك: ^7اصمد.`).
3. **Line breaks**: keep exactly the same number of `\n` as the English, at natural places.
4. **Letters**: only plain Arabic letters (ء آ أ ؤ إ ئ ا ب ة ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ى ي),
   Arabic punctuation ، ؟ ؛, Western digits 0-9 and normal ASCII punctuation.
   NO harakat/tashkeel (ً ٌ ٍ َ ُ ِ ّ ْ), NO tatweel ـ, NO Arabic-Indic digits ٠-٩, NO Persian letters (پ چ گ ژ ک ی),
   NO « » quotes (use "), NO emoji.

## Style
- Modern Standard Arabic, short and punchy like a war game. Soldiers' dialogue (SUBTITLE_*, VIDSUBTITLES_*) natural
  and spoken-sounding but still MSA.
- Character names in the speaker tag: transliterate (ROEBUCK روباك، SULLIVAN سوليفان، POLONSKY بولونسكي،
  REZNOV ريزنوف، DIMITRI ديميتري، CHERNOV تشيرنوف، MILLER ميلر، RYAN رايان، LOCKE لوك، BOOKER بوكر، GUNNER المدفعي،
  BOWMAN بومان، GIBBS جيبس، MACARTHUR ماك آرثر، DAILEY دايلي، PETRENKO بيترينكو، SGT/SERGEANT الرقيب، CAPTAIN النقيب،
  GENERAL الجنرال، RADIO اللاسلكي، PILOT الطيار). Keep these the same in every line.
- Places: Berlin برلين، Okinawa أوكيناوا، Peleliu بيليليو، Makin ماكين، Seelow زيلو، Stalingrad ستالينغراد،
  Reichstag الرايخستاغ، Japanese اليابانيون، Germans الألمان، Marines المارينز، Red Army الجيش الأحمر.
- Weapons in sentences: "Panzerfaust" بانزرفاوست، "flamethrower" قاذف اللهب، "grenade" قنبلة، "Bouncing Betty" لغم قافز.
- Menus/buttons: short imperative words (Start ابدأ، Back رجوع، Yes نعم، No لا، OK موافق، Cancel إلغاء، Apply تطبيق).
- Zombies: "Perk-a-Cola" keep meaning (مشروب ميزة)، "Mystery Box" الصندوق الغامض، "Pack-a-Punch" آلة التطوير.
- DEADQUOTE_* are famous quotes: translate the quote, then `- ` and the person's name in Arabic.
