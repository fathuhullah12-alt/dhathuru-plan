"""Puts the texts of dhivehi.txt into the app. Run it after changing a word: python3 website/lang.py"""
import json, re
from pathlib import Path
here = Path(__file__).parent
page = here.parent / 'prototype/index.html'
words, parts = {}, []
for n, line in enumerate((here / 'dhivehi.txt').read_text().splitlines(), 1):
    if not line.strip() or line.startswith('#'): continue
    en, sep, dv = line.partition(' = ')
    if not sep or not dv.strip(): raise SystemExit(f'line {n} needs "English = Dhivehi": {line}')
    if en.startswith('~ '):
        re.compile(en[2:]); parts.append([en[2:], dv.strip()])
    else: words[en] = dv.strip()
j = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
s = page.read_text()
new, k = re.subn(r'/\*DV\*/.*?/\*END DV\*/', lambda m: f'/*DV*/const DV={j(words)},DP={j(parts)};/*END DV*/', s, flags=re.S)
if k != 1: raise SystemExit('the place for the texts was not found')
page.write_text(new); print(len(words), 'texts and', len(parts), 'patterns')
