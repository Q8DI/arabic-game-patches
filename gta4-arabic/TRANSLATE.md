# Rules for translating GTA IV text to Arabic

Input: `batches/batch_NNN.json` = `{id: English line}`.
Output: `translations/batch_NNN.json` = `{same id: Arabic line}` (UTF-8, every id of the input).
Check your file before you finish: `python check_batch.py NNN` must print `0 problems`.

1. Write normal Arabic (logical order, not reversed, letters not pre-joined). The builder joins and reverses.
2. Keep every `~code~` exactly as in the English, the same number of times:
   - `~z~` stays the very first thing of the line (it marks a subtitle).
   - A colour code (`~s~ ~r~ ~b~ ~y~ ~g~ ~h~ ~w~ ~c~ ~m~ ~x~ ...`) colours the words AFTER it: put it before the same words in Arabic.
   - `~n~` is a new line. `~1~ ~a~ ~e~` are a number or a name the game fills in. `~INPUT_..~ ~PAD_..~ ~BLIP_..~` are button pictures.
   - Two or more of the SAME fill-in (`~1~ ... ~1~`) with Arabic words between them: the game gives the first
     value to the LAST Arabic slot. Word the Arabic so the part that needs the last value comes first
     ("Killed ~1~ of ~1~" -> "من ~1~ قتلت ~1~").
3. Allowed letters only: Arabic letters, `، ؟ ؛`, and plain English letters/digits/punctuation (ASCII).
   No tashkeel (no ً ٌ ٍ َ ُ ِ ّ ْ), no tatweel (ـ), no Arabic digits (use 0-9), no « » “ ” … — é.
4. Style: natural spoken modern Arabic that fits a crime story, simple and short. Subtitles are speech: keep
   them as short as the English. Keep insults mild but honest to the tone.
5. Names: write people and place names in Arabic letters, always the same way (list below).
   Brands, car names, radio stations, websites and e-mail addresses stay in English.
6. A line that is only a name of a brand/car/street, or has nothing to translate: copy the English.

## Names (use exactly these)
Niko Bellic نيكو بيليك · Roman رومان · Liberty City ليبرتي سيتي · Broker بروكر · Dukes ديوكس · Bohan بوهان ·
Algonquin ألغونكوين · Alderney ألديرني · Hove Beach هوف بيتش · Little Jacob ليتل جيكوب · Brucie بروسي ·
Packie باكي · Dwayne دواين · Michelle ميشيل · Kate كيت · Mallorie مالوري · Vlad فلاد · Faustin فاوستن ·
Dimitri ديميتري · Bulgarin بولغارين · Manny ماني · Elizabeta إليزابيتا · Playboy X بلاي بوي إكس ·
Francis فرانسيس · Gerry جيري · Derrick ديريك · Ray راي · Phil فيل · Jimmy Pegorino جيمي بيغورينو ·
Bernie بيرني · Darko داركو · Florian فلوريان · Johnny Klebitz جوني كليبيتز · Billy بيلي · Jim جيم ·
Luis Lopez لويس لوبيز · Tony توني · Yusuf يوسف · Armando أرماندو · Henrique إنريكي · cousin ابن العم
