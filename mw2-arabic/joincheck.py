"""Test waw-arabic shape() on EVERY 3-letter combination against the official Unicode joining table (ArabicShaping.txt, read in the browser).
D = joins both sides, R = joins only to the letter before it (right side), U = joins nothing (hamza)."""
import os, sys, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'waw-arabic'))
from arabic_text import shape, FORMS, LAM_ALEF

R = set('آأؤإاةدذرزو')
U = set('ء')
D = set(FORMS) - R - U
D_UNICODE_BUT_NOT_HERE = {'ى'}           # Unicode: D, but real spelling uses it only at the end of a word
assert set(FORMS) == R | U | D, set(FORMS) - (R | U | D)
bad = 0
for x, y, z in itertools.product(sorted(FORMS), repeat=3):
    if y == 'ل' and z in LAM_ALEF or x == 'ل' and y in LAM_ALEF:
        continue                          # lam+alef ligature tested below
    prev_j = x in D and x not in D_UNICODE_BUT_NOT_HERE
    next_j = y in D and y not in D_UNICODE_BUT_NOT_HERE and (z in D or z in R)
    start, n = FORMS[y]
    form = 0 if n == 1 else (1 if prev_j else 0) if n == 2 else {(0, 0): 0, (1, 0): 1, (0, 1): 2, (1, 1): 3}[(prev_j, next_j)]
    got = shape(x + y + z)                # visual order = reversed
    want = chr(start + form)
    if got[1] != want:
        bad += 1
        if bad < 10:
            print('WRONG', x + y + z, hex(ord(got[1])), 'wanted', hex(ord(want)))
print('combinations checked:', len(FORMS) ** 3, 'wrong:', bad)
for a in LAM_ALEF:
    iso, fin = shape('ل' + a), shape('ب' + 'ل' + a)
    print('لا-type', 'ل' + a, 'alone', hex(ord(iso)), 'after beh', hex(ord(fin[0])), '(final form = isolated + 1)')
# a word with a non-joiner in the middle must break the connection after it
print([hex(ord(c)) for c in shape('داد')], 'expected dal-isolated, alef-final, dal-final? no: dal d(isol) a(isol) d(final)')
