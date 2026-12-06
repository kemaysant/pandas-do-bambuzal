"""Lê o minimapmarkers.bin do cliente (só leitura) e lista marcações por texto ou região.
Uso: mm_markers.py <bin> [texto] [x0 y0 x1 y1]"""
import sys
sys.path.insert(0, r'C:\Users\mikes\Documents\tp-render')
from render_area import _campos

b = open(sys.argv[1], 'rb').read()
txt = sys.argv[2].lower() if len(sys.argv) > 2 else ''
reg = list(map(int, sys.argv[3:7])) if len(sys.argv) > 6 else None
out = []
for f, t, v in _campos(b):
    if t != 2: continue
    d = {}
    for g, tt, w in _campos(v):
        if g == 1 and tt == 2:
            for h, _, x in _campos(w): d['xyz'[h - 1] if h <= 3 else h] = x
        elif g == 2: d['icon'] = w
        elif g == 3 and tt == 2: d['desc'] = w.decode('utf-8', 'replace')
    out.append(d)
print('total', len(out))
for d in out:
    ok = txt and txt in d.get('desc', '').lower()
    if reg and reg[0] <= d.get('x', 0) <= reg[2] and reg[1] <= d.get('y', 0) <= reg[3]: ok = True
    if ok: print(d)
