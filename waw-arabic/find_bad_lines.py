"""Find which translated lines in a fastfile crash the game (binary search with real game launches).

    python find_bad_lines.py common.ff
Run try_files.ps1 with no files first so every other file is original.
"""
import os, shutil, subprocess, sys, time
import build_patch as bp

FF = sys.argv[1]
head, orig = bp.read_ff(os.path.join(bp.BACKUP, FF))
tr = bp.load_translations()
_, _, enc, enc_plain = bp.encode(tr)


def new_bytes(m):
    """What build() writes for this entry: split lines, else unsplit when the split ones are too long."""
    k = m.group(2).decode()
    return enc[k] if len(enc[k]) <= len(m.group(1)) else enc_plain[k]


entries = [m for m in bp.ENTRY.finditer(orig) if m.group(2).decode() in enc and len(new_bytes(m)) <= len(m.group(1))]
print(len(entries), 'patched entries in', FF)


def crashes(subset):
    raw = bytearray(orig)
    for m in subset:
        eng, new = m.group(1), new_bytes(m)
        extra = len(eng) - len(new)
        raw[m.start(1):m.end(1)] = new + b'^7' * (extra // 2) + b' ' * (extra % 2)
    subprocess.run(['taskkill', '/IM', 'CoDWaW.exe', '/F'], capture_output=True)  # a stuck game locks the file
    time.sleep(3)
    bp.write_ff(os.path.join(bp.ZONE, FF), head, raw)
    out = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                          os.path.join(bp.HERE, 'try_files.ps1'), '-NoCopy'], capture_output=True, text=True).stdout
    bad = not out.startswith('OK')
    print(f'  {len(subset):5d} lines -> {"CRASH" if bad else "ok"}', flush=True)
    return bad


culprits = []
try:
    while True:  # find every bad line: remove each one found and test again
        rest = [m for m in entries if m.group(2).decode() not in culprits]
        if not crashes(rest):
            break
        if not rest:
            print('It still crashes with no translated lines: the cause is something else.')
            break
        bad = rest
        while len(bad) > 1:
            half = bad[:len(bad) // 2]
            bad = half if crashes(half) else bad[len(bad) // 2:]
        k = bad[0].group(2).decode()
        culprits.append(k)
        print('CULPRIT', k, repr(bad[0].group(1)[:200]), '->', repr(tr[k]), flush=True)
    print('ALL CULPRITS', culprits)
finally:  # leave the game file original, even after an error or Ctrl+C
    shutil.copy2(os.path.join(bp.BACKUP, FF), os.path.join(bp.ZONE, FF))
