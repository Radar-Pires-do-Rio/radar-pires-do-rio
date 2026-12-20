import json, sys, time, urllib.request
B="https://acessoainformacao.piresdorio.go.leg.br"; UA="Mozilla/5.0 (compatible; RadarPiresDoRio/0.1; coleta lenta de dados publicos)"
H={"User-Agent":UA,"X-NucleoGov-Services":"true"}
out=[]; resumo=[]
import datetime
hoje=datetime.date.today()
for ano in range(2021,hoje.year+1):
    for mes in range(1,13):
        if (ano,mes)>(hoje.year,hoje.month): break
        u=f"{B}/api/sgservidores?acao=listar&ano={ano}&mes={mes:02d}&limit=500"
        for t in range(3):
            try:
                with urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=90) as f: d=json.load(f); break
            except Exception as e: print("retry",ano,mes,e,flush=True); time.sleep(5)
        rows=d.get("dados") or []
        tot=int(d.get("total") or 0)
        ver=[{k:x.get(k) for k in ("matricula","nome","cargo","vinculo","tipo","ano","mes","proventos","data_admissao","data_desligamento")} for x in rows if "VEREADOR" in (x.get("cargo") or "")+(x.get("vinculo") or "")]
        out+=ver; resumo.append((ano,mes,tot,len(rows),len(ver)))
        time.sleep(0.8)
assert out, "folha vazia"
json.dump(out,open(sys.argv[1],"w"),ensure_ascii=False)
for r in resumo: print(*r)
