"""Recorte único (união z14+z15 dos spawns, margem 6) por hunt: WebP 16px + walk + RLE."""
import hashlib, json, os, subprocess
from PIL import Image

TP = r'C:\Users\mikes\Documents\tp-render'
PY = os.path.join(TP, '.venv', 'Scripts', 'python.exe')
REPO = r'C:\Users\mikes\Documents\GitHub\pandas-do-bambuzal'
MAPS = os.path.join(REPO, 'planner-maps'); TMP = os.path.join(REPO, '_tmp_planner')
M, WMAX, HMAX = 6, 150, 125
# união dos bbox de spawn (z14 e z15) do otservbr-monster.xml
HUNTS = [
    ('jaded-roots', (33802, 33937, 31656, 31764)),
    ('putrefactory', (34003, 34116, 31661, 31760)),
    ('gloom-pillars', (33806, 33921, 31817, 31925)),
    ('darklight-core', (33993, 34129, 31815, 31924)),
]


def rle(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out.append('%sx%d' % (s[i], j - i)); i = j
    return ','.join(out)


res = []
for slug, (x0, x1, y0, y1) in HUNTS:
    x, y = x0 - M, y0 - M
    w, h = x1 - x0 + 1 + 2 * M, y1 - y0 + 1 + 2 * M
    assert w <= WMAX and h <= HMAX, (slug, w, h)
    for z in (14, 15):
        nome = '%s-z%d' % (slug, z)
        png = os.path.join(TMP, 'rb', nome + '-32.png')
        subprocess.run([PY, 'render_area.py', '--x', str(x), '--y', str(y), '--z', str(z), '--w', str(w), '--h', str(h),
                        '--out', png], cwd=TP, check=True, stdout=subprocess.DEVNULL)
        im = Image.open(png).convert('RGB').resize((w * 16, h * 16), Image.LANCZOS)
        im.save(os.path.join(MAPS, nome + '.webp'), 'WEBP', quality=90, method=6)
        walk = os.path.join(TMP, nome + '-walk.txt')
        subprocess.run([PY, 'walk_mask.py', '--x', str(x), '--y', str(y), '--z', str(z), '--w', str(w), '--h', str(h),
                        '--out', walk], cwd=TP, check=True, capture_output=True)
        linhas = open(walk).read().rstrip('\n').split('\n')
        assert len(linhas) == h and all(len(l) == w for l in linhas)
        T = '\n'.join(linhas)
        dois = [(x + i, y + j) for j, ln in enumerate(linhas) for i, c in enumerate(ln) if c == '2']
        r = dict(slug=slug, z=z, crop=(x, y, w, h), sha=hashlib.sha256(T.encode()).hexdigest(),
                 cont={c: T.count(c) for c in '012'}, dois=dois, rle=rle(T.replace('\n', '')))
        res.append(r)
        print(slug, z, r['crop'], r['cont'], dois, flush=True)
json.dump(res, open(os.path.join(TMP, 'rb', 'uniao.json'), 'w'), indent=1)
