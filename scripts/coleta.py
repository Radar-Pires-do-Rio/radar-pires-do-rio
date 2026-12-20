import json, sys, time, urllib.request, os
BASE="https://sapl.piresdorio.go.leg.br"
UA="RadarPiresDoRio/0.1 (coleta lenta de dados publicos da Camara Municipal)"
out=sys.argv[1]; eps=sys.argv[2:]
os.makedirs(out,exist_ok=True)
def get(url):
    for t in range(4):
        try:
            r=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
            with urllib.request.urlopen(r,timeout=90) as f: return json.load(f)
        except Exception as e:
            print("retry",url,e,flush=True); time.sleep(5*(t+1))
    raise SystemExit("falhou "+url)
for ep in eps:
    name=ep.strip("/").replace("/","_")
    page=1; res=[]
    while True:
        d=get(f"{BASE}/api/{ep}?format=json&o=id&page_size=100&page={page}")
        res+=d["results"]; tot=d["pagination"]["total_entries"]
        if not d["pagination"]["next_page"]: break
        page+=1; time.sleep(1.0)
    json.dump(res,open(f"{out}/{name}.json","w"),ensure_ascii=False)
    print(ep,len(res),"de",tot,flush=True)
    assert len(res)==tot and len({x["id"] for x in res})==tot, "pagina instavel"
