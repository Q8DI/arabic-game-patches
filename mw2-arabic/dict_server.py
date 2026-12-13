"""Tiny local server (127.0.0.1 only): serves words.json + dict_check.html so the browser pane can look every word up in ar.wiktionary."""
import http.server, json, os, re, glob, sys
HERE = os.path.dirname(os.path.abspath(__file__))
words = {}
for p in glob.glob(os.path.join(HERE, 'translations', 'batch_*.json')):
    for k, v in json.load(open(p, encoding='utf-8')).items():
        for w in re.findall('[ء-ي]+', v or ''):
            words.setdefault(w, k)
open(os.path.join(HERE, 'out', 'words.json'), 'w', encoding='utf-8').write(json.dumps(words, ensure_ascii=False))
print(len(words), 'unique words')
os.chdir(os.path.join(HERE, 'out'))
http.server.test(HandlerClass=http.server.SimpleHTTPRequestHandler, port=8123, bind='127.0.0.1')
