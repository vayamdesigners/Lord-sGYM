"""Lists the text that still needs translating, and reads translations back in.

    python tools/pages/add_language.py te            writes i18n/te.todo.txt, one numbered line for each missing piece
    python tools/pages/add_language.py te te.txt     reads a filled-in list (number|translation) into i18n/te.json

Then run build.py. For a new language, add it to LANGS in i18n.py, and to the lists in site/js/lang.js,
site/js/site.js and server/assistant.mjs first."""
import contextlib, io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
with contextlib.redirect_stdout(io.StringIO()): import build
code = sys.argv[1]; store = os.path.join(HERE, 'i18n', code + '.json'); todo = os.path.join(HERE, 'i18n', code + '.todo.txt')
have = json.load(open(store, encoding='utf-8')) if os.path.exists(store) else {}
if len(sys.argv) == 2:
    miss = list(build.words[code])
    with open(todo, 'w', encoding='utf-8') as f: f.write(''.join(f'{i}|{t}\n' for i, t in enumerate(miss)))
    print(len(miss), 'pieces written to', todo)
else:
    source = json.load(open(sys.argv[3], encoding='utf-8')) if len(sys.argv) > 3 else [l.split('|', 1)[1].rstrip('\n') for l in open(todo, encoding='utf-8')]
    marks = lambda t: sorted(re.findall(r'</?\d+/?>|\{\w+\}', t)); n = 0
    for line in open(sys.argv[2], encoding='utf-8'):
        if '|' not in line: continue
        i, t = line.rstrip('\n').split('|', 1); en = source[int(i)]; t = t.strip()
        if marks(en) != marks(t): print('check the marks in line', i, ':', t[:80]); continue
        have[en] = t; n += 1
    os.makedirs(os.path.dirname(store), exist_ok=True)
    with open(store, 'w', encoding='utf-8', newline='\n') as f: json.dump(have, f, ensure_ascii=False, indent=1)
    print(n, 'translations saved to', store)
