"""Game files equal the build in out/ (reads only)."""
import filecmp, glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_patch as b
bad = [f for f in glob.glob(os.path.join(b.OUT, '*.ff')) if not filecmp.cmp(f, os.path.join(b.GAME, 'zone', 'english', os.path.basename(f)), shallow=False)]
print('ff files:', len(glob.glob(os.path.join(b.OUT, '*.ff'))), 'differing from game:', bad)
print('font pack equals build:', os.path.exists(b.NEW_IWD) and open(os.path.join(b.OUT, 'gamefonts_pc.iwi'), 'rb').read() == __import__('zipfile').ZipFile(b.NEW_IWD).read('images/gamefonts_pc.iwi'))
