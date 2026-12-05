"""Refaz só as walk masks (walk_mask.py final) a partir do gerar_rb.json."""
import hashlib, json, os, subprocess
TP = r'C:\Users\mikes\Documents\tp-render'
PY = os.path.join(TP, '.venv', 'Scripts', 'python.exe')
TMP = r'C:\Users\mikes\Documents\GitHub\pandas-do-bambuzal\_tmp_planner'
for r in json.load(open(os.path.join(TMP, 'rb', 'gerar_rb.json'))):
    x, y, w, h = r['crop']; z = int(r['nome'].rsplit('-z', 1)[1])
    walk = os.path.join(TMP, r['nome'] + '-walk.txt')
    info = json.loads(subprocess.run([PY, 'walk_mask.py', '--x', str(x), '--y', str(y), '--z', str(z), '--w', str(w),
                                      '--h', str(h), '--out', walk], cwd=TP, check=True, capture_output=True, text=True).stdout)
    linhas = open(walk).read().split('\n')
    dois = [(x + i, y + j) for j, ln in enumerate(linhas) for i, c in enumerate(ln) if c == '2']
    print(json.dumps(dict(nome=r['nome'], crop=r['crop'], webp=r['webp'], px=r['webp_px'], dims='%dx%d' % (w, h),
                          sha=hashlib.sha256(open(walk, 'rb').read()).hexdigest(), cont=info['contagem'],
                          troca=info['itens_troca_andar'], dois=dois)))
