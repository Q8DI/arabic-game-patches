# Translating Call of Duty 4: Modern Warfare (2007) into Arabic

You translate game text batches. Folder: `cod4-arabic` (your worktree copy).

## Input / output
- English: `out/batches/batch_NN.json` = `{KEY: "English text"}`.
- `translations/batch_NN.json` already holds the lines that were reused from the finished Modern Warfare 2 translation (same English).
  Do NOT change those. `out/todo.json` lists, per batch, the keys YOU must add (all other keys of the batch are done).
- You write: `translations/batch_NN.json` = the SAME file with your keys added, so that at the end it holds EVERY key of the English batch.
  Use `null` to keep a line in English (only for: pure numbers/codes, file names, developer/debug strings,
  weapon model names like "M4A1", "AK-47", "M16A4", "Barrett .50cal" — those stay English as null).
- Write with the Write tool as UTF-8 JSON (for big batches write the new keys to a part file, then merge with a short
  Python script saved as a file; never put Arabic or backslashes through a shell heredoc). Never edit anything in `out/` or other batches.

## Check (required)
Run `python -I -X utf8 check_batch.py translations/batch_NN.json` and fix every problem it prints until it says
`0 problem(s)` and exits OK. A batch is not done before that.

## Hard rules (the checker enforces them)
1. **Length**: the Arabic must not cost more than the English length. Arabic is usually shorter; if a line is too
   long, rephrase it shorter (drop filler words, use shorter synonyms). Never cut meaning badly.
2. **Codes stay exactly**: `&&1`, `&&2`, `[{+attack}]`-style bind codes, `%s`/`%d`, and colour
   codes `^1` `^2` `^3` `^7`... Keep each one, and put colour codes in front of the same words
   (e.g. `^2Soap: ^7Clear the area!` -> `^2سوب: ^7أخلوا المنطقة!`).
3. **Line breaks**: keep exactly the same number of `\n` as the English, at natural places.
4. **Letters**: only plain Arabic letters (ء آ أ ؤ إ ئ ا ب ة ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ى ي),
   Arabic punctuation ، ؟ ؛, Western digits 0-9 and normal ASCII punctuation.
   NO harakat/tashkeel, NO tatweel ـ, NO Arabic-Indic digits ٠-٩, NO Persian letters (پ چ گ ژ ک ی), NO « » quotes, NO emoji.
5. **Spelling that checks cannot see** (read your Arabic once as an Arab reader): hamza wasl is a bare alef (ال، اسم، ابن، امرأة,
   imperatives of 3-letter verbs: ابق = stay), hamza qat' needs أ إ آ (أنت، أن، إن، إلى، أو، أكثر, Form IV imperatives أسقط، أبق = keep، أخرج).
   Final ى vs ي: إلى على حتى. NEVER write "X للعدو" for "enemy X": say مدرعات العدو / ستارة دخان معادية / لدى العدو.
6. **Meaning**: the player is ONE person (singular imperative) unless the English addresses a team. Menu buttons: one short imperative word.
   Military words as soldiers say them, not literally ("cover me" غطوني, "hold your fire" لا تطلقوا النار, "tango down" الهدف سقط).

## Style
- Modern Standard Arabic, short and punchy like a war game. Soldiers' dialogue (SUBTITLE_*, VIDSUBTITLES_*) natural
  and spoken-sounding but still MSA. The speaker tag `^2Name: ^7` keeps its colour codes.
- Speaker tags and names: transliterate and keep the SAME spelling in every line: Soap سوب، Price برايس، Gaz غاز، MacMillan ماكميلان،
  Zakhaev زاخايف، Imran Zakhaev عمران زاخايف، Al-Asad الأسد، Nikolai نيكولاي، Kamarov كامروف، Griggs غريغز، Overlord أوفرلورد،
  Jackson جاكسون، Sgt. الرقيب، Cpl. العريف، Capt. النقيب، Pvt. الجندي، Lt. الملازم، Gen. الجنرال، Marine المارينز، SAS القوات الخاصة البريطانية،
  Ultranationalists القوميون المتطرفون، Loyalists الموالون، Task Force القوة الضاربة.
- Places: Russia روسيا، Azerbaijan أذربيجان، Pripyat بريبيات، Chernobyl تشيرنوبيل، Middle East الشرق الأوسط، Bog المستنقع، Ghost Town المدينة المهجورة.
- Weapons in sentences: grenade قنبلة، flashbang قنبلة صوتية، claymore لغم كلايمور، C4 سي فور، AC-130 إيه سي 130
  (Latin letters are allowed: AC-130 stays as is).
- Menus/buttons: short imperative words (Start ابدأ، Back رجوع، Yes نعم، No لا، OK موافق، Cancel إلغاء، Apply تطبيق). Multiplayer menu
  words (MENU_*, EXE_*) are translated too: keep them short.
- DEADQUOTE_* / VICTORYQUOTE_*: translate the quote, then `- ` and the person's name in Arabic (keep any colour codes).
- Credits are not in the batches (names stay as they are).
