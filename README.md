# Arabic Game Patches

Unofficial Arabic translations for older PC games, and the tools that put Arabic text into the game.

Most old games cannot draw Arabic: the letters do not join and the text goes the wrong way. These patches fix that without any change to the game's program code.

**Games in this repo**

| Game | Folder | What it covers |
|---|---|---|
| Call of Duty: World at War | `waw-arabic/` | Campaign + Zombies |
| Call of Duty 4: Modern Warfare (2007) | `cod4-arabic/` | Single player |
| Call of Duty: Modern Warfare 2 (2009) | `mw2-arabic/` | Single player + Spec Ops |
| Grand Theft Auto IV: The Complete Edition | `gta4-arabic/` | Main game + The Lost and Damned + The Ballad of Gay Tony |
| Any game (text helper) | `arabize-any/` | Turns a game's JSON text into Arabic the game can draw |

Each game folder has the translations (`translations/*.json`) and the scripts that build and install the patch.

## What is NOT in this repo

- No game files. You need your own copy of each game.
- No dump of the games' English text. The scripts read the English text from your own game files when they need it. (A few small files use short English lines as keys.)

## How it works (short)

1. The game's font is a picture. The script draws Arabic letter shapes into letter slots the English text never uses.
2. Each translated line is joined (letters connect) and reversed into right-to-left order, then written with those slots.
3. In the Call of Duty games a translated line is never longer than the English line, so nothing else in the game file moves.

## Requirements

- Windows
- Python 3 with `numpy` and `Pillow` (`pip install numpy pillow`)
- The game installed from Steam in the default folder. If yours is somewhere else, change the `GAME` line at the top of the scripts.
- The Tahoma Bold font (`C:\Windows\Fonts\tahomabd.ttf`, included with Windows)

## Install

Run these inside the game's folder in this repo.

**Call of Duty: World at War** (`waw-arabic/`)

Double-click `Arabize.bat` (1 = Arabic, 2 = put English back), or:

```
python build_patch.py            # build into out/, game is not touched
python build_patch.py install    # back up the originals, copy the patch into the game
python build_patch.py uninstall  # put the original files back
```

**Call of Duty 4** (`cod4-arabic/`) and **Modern Warfare 2** (`mw2-arabic/`)

```
python build_patch.py            # build into out/, game is not touched
python build_patch.py install    # back up the originals, copy the patch into the game
python build_patch.py uninstall  # put the original files back
```

The originals are backed up in your user folder (`cod4-arabic-backup` or `mw2-arabic-backup`).

**GTA IV** (`gta4-arabic/`)

```
python extract.py                # first time only: reads the English lines from your game
python arabize.py                # build into out/, game is not touched
python arabize.py install        # back up the originals, copy the patch into the game
python arabize.py uninstall      # put the original files back
```

## Safety

- Single player only. The scripts never touch the multiplayer files of the Call of Duty games.
- `install` always backs up the original files first, and `uninstall` puts them back.
- Do not use patched games in online play. Use everything here at your own risk and keep your own backup.

## Improve a translation

Each `TRANSLATE.md` explains the rules for that game (keep the codes like `&&1`, `%s`, `^1` exactly, keep the line length, use plain Arabic letters). Check a batch with:

```
python check_batch.py translations/batch_NN.json
```

A batch is done when it says `0 problem(s)`. Pull requests with better wording are welcome.

## Any other game

`arabize-any/arabize_any.py` is a text helper for any game: `extract` the text, translate it, `check` for broken codes, then `build` it in `visual` mode (joined and reversed, for games with no Arabic support) or `logical` mode (plain Arabic, for engines that already do right-to-left). Getting the text in and out of a game is different for each game.

## License

The code and the translations in this repo are under the [MIT License](LICENSE). The license covers only this repo's own work. It gives no rights to the games or their content, which belong to their owners.

## Legal

This is a fan project. It is not made by, or connected to, Activision, Infinity Ward, Treyarch, Rockstar Games or Take-Two Interactive. All game names and trademarks belong to their owners. This repo does not include or share any game.

---

## بالعربي

ترجمات عربية غير رسمية لألعاب قديمة على الكمبيوتر، مع الأدوات اللي تركّب العربي داخل اللعبة. أغلب الألعاب القديمة ما تعرف ترسم العربي: الحروف ما تتصل والنص يطلع بالاتجاه الغلط. هذي الباتشات تحل المشكلة بدون تعديل كود اللعبة.

الألعاب: Call of Duty: World at War، وCall of Duty 4، وModern Warfare 2، وGTA IV. كل لعبة لها مجلد فيه الترجمات والسكربتات، وطريقة التثبيت والإزالة مكتوبة فوق بالإنجليزي.

مهم: الريبو ما فيه ملفات ألعاب. لازم تكون عندك نسختك من اللعبة. التثبيت يسوي نسخة احتياطية من الملفات الأصلية، والإزالة ترجعها. للأوفلاين فقط وعلى مسؤوليتك.
