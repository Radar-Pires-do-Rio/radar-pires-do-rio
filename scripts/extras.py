"""Acrescenta ao data.json: emendas ao orçamento (transcritas dos PDFs oficiais) e busca de recursos (pelas ementas)."""
import json, re, sys, unicodedata, os
ARQ = sys.argv[1]
d = json.load(open(ARQ, encoding='utf-8'))
base = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(base, '..', 'manual', 'emendas.json'), encoding='utf-8'))
n = lambda s: unicodedata.normalize('NFD', s or '').encode('ascii', 'ignore').decode().lower()
QUEM = r'deputad|senador|governador|governo do estado|governo estadual|governo federal|ministerio (?!publico)|ministro|bancada (federal|estadual|goiana)|agehab'
OQUE = r'recurso|verba|emenda|liberac|doac|equipamento|aquisic|ambulanc|viatura|caminh|maquin|veiculo|repasse|convenio|investiment|destinac|destinar|construc|implantac|pavimentac|moradia'
COB = r'emendas? parlamentar|emendas? impositiva'
rec = []
for m in d['materias'].values():
    e = n(m['e']); k = None
    if m['t'] in ('IND', 'REQ', 'PPROV', 'MAPLA') and re.search(QUEM, e) and re.search(OQUE, e):
        k = 'agradecimento' if (m['t'] == 'MAPLA' or re.search(r'aplauso|agradec|congratula', e)) else 'pedido'
    elif m['t'] in ('PINFO', 'RINFO', 'IND', 'REQ') and re.search(COB, e) and not re.search(r'retirada', e):
        k = 'cobranca'
    if k: rec.append([m['id'], k])
d['emendas'] = E
d['recursos'] = sorted(rec, key=lambda x: d['materias'][str(x[0])]['d'] or '', reverse=True)
json.dump(d, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import collections
print('emendas', len(E), 'recursos', collections.Counter(k for _, k in rec))
