"""Baixa todas as diárias publicadas no portal da transparência da Câmara (NúcleoGov)."""
import json, sys, time, urllib.request, datetime
B = "https://acessoainformacao.piresdorio.go.leg.br"
UA = "Mozilla/5.0 (compatible; RadarPiresDoRio/0.1; coleta lenta de dados publicos)"
H = {"User-Agent": UA, "X-NucleoGov-Services": "true"}
fim = datetime.date.today().strftime("%d/%m/%Y")
u = f"{B}/api/diarias_cnt?acao=listar&datamin=01/01/2021&datamax={fim}"
for t in range(4):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=120) as f:
            d = json.load(f); break
    except Exception as e:
        print("retry", e, flush=True); time.sleep(10 * (t + 1))
else:
    raise SystemExit("falhou diarias")
assert d.get("dados"), "diárias vazias"
json.dump(d, open(sys.argv[1], "w"), ensure_ascii=False)
print("diarias", len(d["dados"]))
