"""Itens com atributos (teleporte dest, action id, unique id) num retângulo do world.otbm.
Uso: attrs_area.py x0 y0 x1 y1 z"""
import sys, struct
sys.path.insert(0, r'C:\Users\mikes\Documents\tp-render')
import render_area as R
from walk_mask import carregar_flags


def attrs(p):
    out = {}; j = 2
    while j < len(p):
        a = p[j]; j += 1
        if a == 8: out['dest'] = struct.unpack_from('<HHB', p, j); j += 5
        elif a == 4: out['aid'] = struct.unpack_from('<H', p, j)[0]; j += 2
        elif a == 5: out['uid'] = struct.unpack_from('<H', p, j)[0]; j += 2
        elif a == 15: out['count'] = p[j]; j += 1
        else: out['outro_attr'] = a; break
    return out


x0, y0, x1, y1, z = map(int, sys.argv[1:6])
fl = carregar_flags(R.ASSETS_PADRAO)
def itens(no):
    r = []
    for f in no[2]:
        if f[0] == R.N_ITEM:
            iid = struct.unpack_from('<H', f[1], 0)[0]
            a = attrs(f[1])
            r.append((iid, a) if a else iid)
    return r
R._itens_do_no = itens
tiles, _ = R.ler_area(R.OTBM_PADRAO, x0, y0, x1, y1, z)
for (x, y), its in sorted(tiles.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    com = [i for i in its if isinstance(i, tuple)]
    if com: print(z, x, y, [(i, fl.get(i, {}).get('nome', ''), a) for i, a in com])
