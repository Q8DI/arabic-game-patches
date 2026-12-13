"""Run check_batch on every batch and count the real results (not the helpers' headlines)."""
import glob, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ok = bad = 0
total = done = 0
for p in sorted(glob.glob(os.path.join(HERE, 'out', 'batches', 'batch_*.json'))):
    name = os.path.basename(p)
    t = os.path.join(HERE, 'translations', name)
    if not os.path.exists(t):
        print('MISSING FILE', name); bad += 1; continue
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', os.path.join(HERE, 'check_batch.py'), t],
                       capture_output=True, text=True, encoding='utf-8')
    last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
    if r.returncode == 0:
        ok += 1
    else:
        bad += 1; print(name, 'FAIL:', last)
    en = json.load(open(p, encoding='utf-8'))
    ar = json.load(open(t, encoding='utf-8'))
    total += len(en); done += sum(1 for k in en if ar.get(k) is not None)
print(f'batches OK {ok}, failing {bad}; lines translated {done}/{total} ({total - done} kept English)')
