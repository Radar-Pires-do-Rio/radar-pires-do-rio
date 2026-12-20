import json,re,html,sys,collections as C
d=json.load(open(sys.argv[1])); pasta=sys.argv[2]
for f in sys.argv[3:]:
    pid=int(f); t=open(f"{pasta}/mat_{pid}.html",encoding="utf-8").read(); t=re.sub(r"<script.*?</script>","",t,flags=re.S)
    s=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",t)))
    i=s.find("Primeiro Autor Ano"); body=s[i:s.find("Desenvolvido",i)]
    pa,co=(body.split("Co-Autor Ano",1)[0], "Ano"+body.split("Co-Autor Ano",1)[1]) if "Co-Autor Ano" in body else (body,"")
    def cont(txt):
        c=C.Counter(); ano=None
        for tok in re.finditer(r"Ano: (\d{4})|([A-Z]{2,6}) [A-ZÀ-Úa-zà-ú\- ]+? (\d+)(?= [A-Z]{2,6} | Ano| Total)",txt):
            if tok.group(1): ano=int(tok.group(1))
            else: c[(ano,tok.group(2))]+=int(tok.group(3))
        tot=re.search(r"Total: (\d+)",txt); return c,int(tot.group(1)) if tot else None
    of_pa,tpa=cont(pa); of_co,tco=cont(co)
    v=next(v for v in d["vereadores"] if pid in v["ids"])
    k=v["pk"]; mine_pa=C.Counter(); mine_co=C.Counter()
    for m in d["materias"].values():
        if k in m["au"]:
            (mine_pa if k in m["pa"] else mine_co)[(m["a"],m["t"])]+=1
    print(f"== {v['nome']} (ficha {pid}) oficial: 1º autor {tpa}, coautor {tco} | radar: 1º autor {sum(mine_pa.values())}, coautor {sum(mine_co.values())}")
    for kk in sorted(set(of_pa)|set(mine_pa)):
        if of_pa[kk]!=mine_pa[kk]: print("  1º autor dif",kk,"oficial",of_pa[kk],"radar",mine_pa[kk])
    for kk in sorted(set(of_co)|set(mine_co)):
        if of_co[kk]!=mine_co[kk]: print("  coautor dif",kk,"oficial",of_co[kk],"radar",mine_co[kk])
