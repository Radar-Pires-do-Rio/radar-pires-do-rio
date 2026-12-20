import json, re, html, sys, unicodedata
def norm(s): return re.sub(r"\s+"," ",unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode().lower()).strip()
d=json.load(open(sys.argv[1])); rel=sys.argv[2]
def parse(f):
    t=open(f,encoding="utf-8").read(); i=t.find("<table"); j=t.find("</table>",i)
    rows=re.findall(r"<tr.*?</tr>",t[i:j],re.S); out={}
    for r in rows:
        c=[re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",x))).strip() for x in re.findall(r"<td.*?</td>",r,re.S)]
        if len(c)>=6: out[norm(c[0].split(" / ")[0])]={"presencas":int(c[3]),"pct":c[4],"just":int(c[5]) if c[5].isdigit() else c[5]}
    return out
ok=diff=0; linhas=[]
for lg in (1,2):
  for t,nome in ((1,"ordinaria"),(2,"extraordinaria")):
    of=parse(f"{rel}/pres_l{lg}_t{t}.html")
    for v in d["vereadores"]:
      if v["lg"]!=lg: continue
      o=of.get(norm(v["nome"])) or next((x for k,x in of.items() if norm(v["nome"])[:10]==k[:10]),None)
      r=v["presenca"][nome]
      if not o: linhas.append(f"L{lg} {nome} {v['nome']}: não aparece no relatório oficial"); continue
      igual = o["presencas"]==r["presente"]
      ok+=igual; diff+= not igual
      linhas.append(f"L{lg} {nome:15} {v['nome'][:24]:24} radar={r['presente']}/{r['sessoes_com_lista']} oficial={o['presencas']} ({o['pct']}%) just_of={o['just']} just_radar={r['ausencias_justificadas']} {'OK' if igual else 'DIFERENTE'}")
print("\n".join(linhas)); print("iguais",ok,"diferentes",diff)
