import json,re,unicodedata
n=lambda s: unicodedata.normalize('NFD',s or '').encode('ascii','ignore').decode().lower()
QUEM=r'deputad|senador|governador|governo do estado|governo estadual|governo federal|ministerio|ministro|bancada (federal|estadual|goiana)|parlamentar(es)? (federal|estadual)'
OQUE=r'recurso|verba|emenda|liberac|doac|equipamento|aquisic|ambulanc|viatura|caminh|maquin|veiculo|repasse|convenio|investiment|destinac|destinar|construc|implantac|pavimentac|obra'
def classifica(m):
    e=n(m['e'])
    if m['t'] not in ('IND','REQ','PPROV','MAPLA'): return None
    if not (re.search(QUEM,e) and re.search(OQUE,e)): return None
    if m['t']=='MAPLA' or re.search(r'aplauso|agradec|congratula',e): return 'agradecimento'
    return 'pedido'
if __name__=='__main__':
    d=json.load(open('/home/user/radar/build/data.json'))
    import collections as C; c=C.Counter(); per=C.Counter()
    for m in sorted(d['materias'].values(),key=lambda m:m['d']):
        k=classifica(m)
        if k: c[k]+=1; [per.__setitem__(a,per[a]+1) for a in m['pa']]; print(k,m['t'],m['n'],m['a'],'|',m['e'][:120])
    print(c); print(per.most_common())
