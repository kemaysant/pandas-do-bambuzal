"""Lista itens com atributos (teleport dest, action/unique id) em volta de pontos do world.otbm."""
import sys, struct
sys.path.insert(0, r'C:\Users\mikes\Documents\tp-render')
import numpy as np
import render_area as R

PONTOS = [(34092, 31979, 14), (34092, 32009, 14), (34120, 31979, 14), (34118, 32010, 15),
          (34090, 31990, 13), (34090, 32001, 13), (34114, 31990, 13), (34114, 32001, 13)]
RAIO = 4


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


def main():
    raw = np.fromfile(R.OTBM_PADRAO, dtype=np.uint8)
    zs = sorted({z for _, _, z in PONTOS})
    orig = R._itens_do_no
    for z in zs:
        pts = [p for p in PONTOS if p[2] == z]
        x0 = min(p[0] for p in pts) - RAIO; x1 = max(p[0] for p in pts) + RAIO
        y0 = min(p[1] for p in pts) - RAIO; y1 = max(p[1] for p in pts) + RAIO
        cap = {}
        def itens(no, cap=cap):
            r = []
            for f in no[2]:
                if f[0] == R.N_ITEM:
                    iid = struct.unpack_from('<H', f[1], 0)[0]
                    a = attrs(f[1])
                    r.append((iid, a) if a else iid)
            return r
        R._itens_do_no = itens
        tiles, _ = R.ler_area(R.OTBM_PADRAO, x0, y0, x1, y1, z)
        R._itens_do_no = orig
        for (x, y), its in sorted(tiles.items()):
            if not any(abs(x - px) <= RAIO and abs(y - py) <= RAIO for px, py, _ in pts): continue
            com = [i for i in its if isinstance(i, tuple)]
            if com: print(z, x, y, com)


main()
