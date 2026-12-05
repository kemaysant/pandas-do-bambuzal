"""Renderiza (render_area 32px -> 16px WebP) e gera walk masks das áreas do Rotten Blood."""
import hashlib, os, subprocess, sys, json
from PIL import Image

TP = r'C:\Users\mikes\Documents\tp-render'
PY = os.path.join(TP, '.venv', 'Scripts', 'python.exe')
REPO = r'C:\Users\mikes\Documents\GitHub\pandas-do-bambuzal'
MAPS = os.path.join(REPO, 'planner-maps'); TMP = os.path.join(REPO, '_tmp_planner')
M = 6
# slug, z, spawn bbox (x0, x1, y0, y1) do otservbr-monster.xml
AREAS = [
    ('putrefactory', 14, (34003, 34116, 31661, 31760)),
    ('putrefactory', 15, (34015, 34106, 31666, 31733)),
    ('gloom-pillars', 14, (33809, 33921, 31817, 31925)),
    ('gloom-pillars', 15, (33806, 33908, 31818, 31925)),
    ('darklight-core', 14, (33993, 34129, 31815, 31924)),
    ('darklight-core', 15, (33997, 34123, 31817, 31916)),
]
print('jaded ref', Image.open(os.path.join(MAPS, 'jaded-roots-z14.webp')).size)
res = []
for slug, z, (x0, x1, y0, y1) in AREAS:
    x, y = x0 - M, y0 - M
    w, h = min(x1 - x0 + 1 + 2 * M, 150), min(y1 - y0 + 1 + 2 * M, 120)
    nome = '%s-z%d' % (slug, z)
    png = os.path.join(TMP, 'rb', nome + '-32.png')
    subprocess.run([PY, 'render_area.py', '--x', str(x), '--y', str(y), '--z', str(z), '--w', str(w), '--h', str(h),
                    '--out', png], cwd=TP, check=True, stdout=subprocess.DEVNULL)
    im = Image.open(png).convert('RGB').resize((w * 16, h * 16), Image.LANCZOS)
    webp = os.path.join(MAPS, nome + '.webp'); im.save(webp, 'WEBP', quality=90, method=6)
    walk = os.path.join(TMP, nome + '-walk.txt')
    out = subprocess.run([PY, 'walk_mask.py', '--x', str(x), '--y', str(y), '--z', str(z), '--w', str(w), '--h', str(h),
                          '--out', walk], cwd=TP, check=True, capture_output=True, text=True).stdout
    info = json.loads(out)
    # células '2' com coordenadas
    linhas = open(walk).read().split('\n')
    dois = [(x + i, y + j) for j, ln in enumerate(linhas) for i, c in enumerate(ln) if c == '2']
    r = dict(nome=nome, crop=(x, y, w, h), webp=os.path.basename(webp), webp_px=im.size,
             sha256=hashlib.sha256(open(walk, 'rb').read()).hexdigest(), dims='%dx%d' % (w, h),
             contagem=info['contagem'], troca=info['itens_troca_andar'], dois=dois)
    print(json.dumps(r, ensure_ascii=False)); res.append(r)
json.dump(res, open(os.path.join(TMP, 'rb', 'gerar_rb.json'), 'w'), indent=1)
