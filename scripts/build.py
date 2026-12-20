"""Monta data.json do Radar a partir dos dados brutos da API do SAPL de Pires do Rio.
Uso: python3 -I build.py <pasta_raw_api> <saida.json>
"""
import json, sys, re, unicodedata, collections as C, datetime as dt

RAW, OUT = sys.argv[1], sys.argv[2]
TRANSP = sys.argv[3] if len(sys.argv) > 3 else None
L = lambda n: json.load(open(f"{RAW}/{n}.json", encoding="utf-8"))
BASE = "https://sapl.piresdorio.go.leg.br"

def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", s).strip()

parl = {p["id"]: p for p in L("parlamentares_parlamentar")}
legs = {l["id"]: l for l in L("parlamentares_legislatura")}
mand = L("parlamentares_mandato")
fil = L("parlamentares_filiacao")
partido = {p["id"]: p["sigla"] for p in L("parlamentares_partido")}
sess = {s["id"]: s for s in L("sessao_sessaoplenaria")}
tipo_sess = {t["id"]: t["nome"] for t in L("sessao_tiposessaoplenaria")}
pres = L("sessao_sessaoplenariapresenca")
just = L("sessao_justificativaausencia")
tm = {t["id"]: t for t in L("materia_tipomaterialegislativa")}
mat = {m["id"]: m for m in L("materia_materialegislativa")}
autor = {a["id"]: a for a in L("base_autor")}
autoria = L("materia_autoria")
votos = L("sessao_votoparlamentar")
regv = {r["id"]: r for r in L("sessao_registrovotacao")}
ordem = {o["id"]: o for o in L("sessao_ordemdia")}
exped = {e["id"]: e for e in L("sessao_expedientemateria")}
tres = {t["id"]: t["nome"] for t in L("sessao_tiporesultadovotacao")}

# ---------- pessoas (o SAPL tem cadastros duplicados da mesma pessoa) ----------
pessoa_de = {}   # parlamentar id -> chave
pessoas = {}
for pid, p in parl.items():
    k = norm(p["nome_completo"])
    pessoa_de[pid] = k
    pessoas.setdefault(k, {"ids": [], "nome_completo": p["nome_completo"].strip()})
    pessoas[k]["ids"].append(pid)

def title(s):
    s = s.strip()
    letras = [c for c in s if c.isalpha() and c not in "ºª"]
    if letras and all(c.isupper() for c in letras):
        small = {"da", "de", "do", "das", "dos", "e"}
        s = " ".join(w.lower() if w.lower() in small and i else w.capitalize() for i, w in enumerate(s.lower().split()))
    return s

for k, pe in pessoas.items():
    ids = sorted(pe["ids"], reverse=True)  # id maior = cadastro mais novo
    pe["ids"] = ids
    pe["id_ficha"] = ids[0]
    pe["nome"] = title(parl[ids[0]]["nome_parlamentar"])
    pe["nome_completo"] = title(parl[ids[0]]["nome_completo"])
    pe["chave"] = re.sub(r"[^a-z0-9]+", "-", k).strip("-")
    # partido atual pelo cadastro de filiação
    fs = [f for f in fil if f["parlamentar"] in ids]
    atuais = sorted([f for f in fs if not f["data_desfiliacao"]], key=lambda f: f["data"], reverse=True)
    pe["partido"] = partido.get(atuais[0]["partido"]) if atuais else None
    pe["mandatos"] = {}
    for m in mand:
        if m["parlamentar"] in ids:
            lg = m["legislatura"]
            ini, fim = m["data_inicio_mandato"], m["data_fim_mandato"]
            cur = pe["mandatos"].get(lg)
            if cur:
                ini, fim = min(ini, cur[0]), max(fim, cur[1])
            pe["mandatos"][lg] = (ini, fim)

# ---------- Mesa Diretora (presidência por sessão legislativa) ----------
sl = {x["id"]: x for x in L("parlamentares_sessaolegislativa")}
mesas = {x["id"]: x for x in L("parlamentares_mesadiretora")}
cargo = {x["id"]: x["descricao"] for x in L("parlamentares_cargomesa")}
mesa_por_pessoa = C.defaultdict(list)
for c in L("parlamentares_composicaomesa"):
    s_ = sl[mesas[c["mesa_diretora"]]["sessao_legislativa"]]
    mesa_por_pessoa[pessoa_de[c["parlamentar"]]].append([s_["data_inicio"][:4], cargo[c["cargo"]], s_["legislatura"]])

# ---------- presença ----------
pres_por_sessao = C.defaultdict(set)
for x in pres:
    pres_por_sessao[x["sessao_plenaria"]].add(pessoa_de[x["parlamentar"]])
just_por = C.defaultdict(set)  # (sessao, pessoa)
for j in just:
    just_por[j["sessao_plenaria"]].add(pessoa_de[j["parlamentar"]])

TIPOS_DELIB = {1: "ordinaria", 2: "extraordinaria"}
hoje = dt.date.today().isoformat()

def presenca(pe, lg):
    ini, fim = pe["mandatos"][lg]
    out = {}
    for t, nome in TIPOS_DELIB.items():
        ss = [s for s in sess.values() if s["legislatura"] == lg and s["tipo"] == t
              and ini <= s["data_inicio"] <= fim and s["data_inicio"] <= hoje]
        com_lista = [s for s in ss if pres_por_sessao.get(s["id"])]
        sem_lista = [s for s in ss if not pres_por_sessao.get(s["id"])]
        presentes = [s for s in com_lista if pe["k"] in pres_por_sessao[s["id"]]]
        ausentes = [s for s in com_lista if pe["k"] not in pres_por_sessao[s["id"]]]
        out[nome] = {
            "sessoes_com_lista": len(com_lista),
            "sessoes_sem_lista": len(sem_lista),
            "presente": len(presentes),
            "ausencias_justificadas": sum(1 for s in ausentes if pe["k"] in just_por.get(s["id"], ())),
            "ausencias": [[s["id"], s["data_inicio"], s["numero"], pe["k"] in just_por.get(s["id"], ())]
                          for s in sorted(ausentes, key=lambda s: s["data_inicio"])],
        }
    return out

# ---------- propostas e classificação ----------
SIG = lambda m: tm[m["tipo"]]["sigla"]
HOMENAGEM_RE = re.compile(r"pesar|louvor|aplauso|congratul|parabeniz|homenag|honorific|titulo de (cidad|merito|honra)|"
                          r"cidadania piresina|cidad[aã]o? benemerit|denomina|da nome|dar nome|institui (o dia|a semana|o mes)|"
                          r"data comemorativa|calendario oficial|votos? de")
INFO_RE = re.compile(r"informa")
GRUPOS = [
    ("melhoria", "Pedidos de melhoria"),
    ("cobranca", "Perguntas e cobranças"),
    ("homenagem", "Homenagens"),
    ("lei", "Propostas de lei"),
    ("outros", "Outros"),
]

def classifica(m):
    s, e = SIG(m), norm(m["ementa"])
    if s in ("MAPLA", "MOPES"):
        return "homenagem"
    if s in ("IND", "PPROV"):
        # pedido feito ao Executivo; só vira homenagem se a ementa for claramente homenagem
        return "homenagem" if re.search(r"pesar|louvor|aplauso|congratul|parabeniz|homenag", e) else "melhoria"
    if s in ("PINFO", "RINFO"):
        return "cobranca"
    if s in ("PLO", "PLC", "PELOM", "PRES", "PDL", "EM", "SUBST"):
        return "homenagem" if HOMENAGEM_RE.search(e) else "lei"
    if s == "REQ":
        if HOMENAGEM_RE.search(e):
            return "homenagem"
        if INFO_RE.search(e):
            return "cobranca"
        return "outros"
    return "outros"

autores_mat = C.defaultdict(list)  # materia -> [pessoa]
primeiro = {}
for a in autoria:
    au = autor[a["autor"]]
    if au.get("content_type") == 2 and au.get("object_id") in pessoa_de:
        k = pessoa_de[au["object_id"]]
        if k not in autores_mat[a["materia"]]:
            autores_mat[a["materia"]].append(k)
        if a["primeiro_autor"]:
            primeiro.setdefault(a["materia"], [])
            if k not in primeiro[a["materia"]]: primeiro[a["materia"]].append(k)

def leg_da_data(d):
    for l in legs.values():
        if l["data_inicio"] <= d <= l["data_fim"]:
            return l["id"]

materias_out = {}
for mid, m in mat.items():
    if mid not in autores_mat:
        continue
    materias_out[mid] = {
        "id": mid, "t": SIG(m), "tn": tm[m["tipo"]]["descricao"], "n": m["numero"], "a": m["ano"],
        "d": m["data_apresentacao"], "e": re.sub(r"\s+", " ", m["ementa"]).strip().strip("“”\"´`'"),
        "g": classifica(m), "au": autores_mat[mid], "pa": primeiro.get(mid, []), "lg": leg_da_data(m["data_apresentacao"] or "")
    }

# ---------- votos nominais ----------
def sessao_do_registro(r):
    if r["ordem"]:
        return ordem[r["ordem"]]["sessao_plenaria"]
    if r["expediente"]:
        return exped[r["expediente"]]["sessao_plenaria"]

votos_por_pessoa = C.defaultdict(list)
mat_votada = {}
for v in votos:
    r = regv[v["votacao"]]
    sid = sessao_do_registro(r)
    s = sess[sid]
    mm = mat.get(r["materia"])
    if mm:
        mat_votada[mm["id"]] = {"t": SIG(mm), "n": mm["numero"], "a": mm["ano"],
                                "e": re.sub(r"\s+", " ", mm["ementa"]).strip()[:220]}
    votos_por_pessoa[pessoa_de[v["parlamentar"]]].append(
        [s["data_inicio"], sid, r["materia"], v["voto"], tres.get(r["tipo_resultado_votacao"], ""), s["legislatura"], r["id"]])

# ---------- alinhamento com o Executivo ----------
# Regra: votações nominais de projetos cujo autor é o Poder Executivo (PLO, PLC, PELOM).
# Vetos e recursos ficam de fora (o sentido do "Sim" nessas votações não é inequívoco).
EXEC_IDS = {aid for aid, a in autor.items() if norm(a["nome"]) == "poder executivo"}
TIPOS_EXEC = {"PLO", "PLC", "PELOM"}
votos_reg = C.defaultdict(C.Counter)
for v in votos:
    votos_reg[v["votacao"]][v["voto"]] += 1
exec_regs = {}
for rid, r in regv.items():
    mm = mat.get(r["materia"])
    if mm and rid in votos_reg and EXEC_IDS & set(mm["autores"]) and SIG(mm) in TIPOS_EXEC:
        exec_regs[rid] = votos_reg[rid]["Não"] > 0 or votos_reg[rid]["Abstenção"] > 0
alinh = C.defaultdict(lambda: {"total": C.Counter(), "divididas": C.Counter()})
for v in votos:
    if v["votacao"] in exec_regs:
        s_ = sess[sessao_do_registro(regv[v["votacao"]])]
        key = (pessoa_de[v["parlamentar"]], s_["legislatura"])
        alinh[key]["total"][v["voto"]] += 1
        if exec_regs[v["votacao"]]:
            alinh[key]["divididas"][v["voto"]] += 1
exec_info = {"votacoes": len(exec_regs), "divididas": sum(exec_regs.values())}

# ---------- tema das matérias votadas ----------
TEMAS_VOTO = [
    ("Saúde", r"saude|hospital|medic|ubs|\\bsus\\b|vacin|farmac|ambulanc|clinic|enferm|samu"),
    ("Educação", r"educa|escola|ensino|creche|cmei|professor|magisterio|aluno|fundeb|estudant"),
    ("Assistência social e habitação", r"assistencia social|vulnerab|crianca|adolescen|idoso|famil|habitac|moradia|cras|creas|deficien"),
    ("Meio ambiente e animais", r"ambient|animal|animais|arboriz|residuo|saneamento|esgoto|abastecimento de agua|recursos hidricos"),
    ("Obras, terrenos e cidade", r"desafet|loteament|imove|terreno|doacao|obra|paviment|plano diretor|urban|zoneament|permuta|concessao (onerosa )?de (direito real de )?uso|transito|transporte|mobilidade|taxi|area institucional|areas? verdes?|logradouro|quiosque|desapropri"),
    ("Servidores e previdência", r"servidor|previdenc|rpps|vencimentos|cargos?\\b|carreira|estatuto|revisao geral|aposentad|funcionalismo|contratacao por tempo determinado"),
    ("Orçamento, impostos e finanças", r"orcament|credito adicional|credito especial|credito suplementar|diretrizes orcamentarias|plano plurianual|tribut|imposto|iptu|\\biss\\b|taxa|divida|refis|receita|despesa|emprestim|financiamento|operacao de credito|subvencao|repasse|convenio|emenda impositiva"),
    ("Contratos, compras e licitações", r"licitac|contrat|pregao|processo administrativo|aquisicao|compra|ata de registro|empresa"),
    ("Esporte, cultura e lazer", r"esport|cultur|atleta|lazer|turism|festa|evento|artist|carnaval|folia|cinema"),
    ("Homenagens e datas", r"titulo|cidada|cidadao|benemerit|denomina|homenag|dia municipal|semana municipal|calendario|aplauso|pesar|louvor|utilidade publica"),
    ("Funcionamento da Câmara", r"camara municipal|regimento|mesa diretora|vereador|sessao|comissao|plenario|convocac"),
]
def tema_voto(e):
    e = norm(e)
    for nome_, rx in TEMAS_VOTO:
        if re.search(rx, e):
            return nome_
    return "Outros assuntos"
for mid_, mv in mat_votada.items():
    mv["tema"] = tema_voto(mat[mid_]["ementa"])

def dist1(a, b):
    if abs(len(a) - len(b)) > 1 or a == b:
        return a == b
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))

# ---------- custo (portal da transparência da Câmara) ----------
PORTAL = "https://acessoainformacao.piresdorio.go.leg.br"
custo = C.defaultdict(lambda: {"bruto": 0.0, "meses": set(), "linhas": 0, "diarias": 0.0, "diarias_lista": []})
custo_info = None
if TRANSP:
    folha = json.load(open(f"{TRANSP}/folha_vereadores.json", encoding="utf-8"))
    diar = json.load(open(f"{TRANSP}/diarias_todas.json", encoding="utf-8"))["dados"]
    chaves = list(pessoas.keys())
    def acha(nome):
        k_ = norm(nome)
        if k_ in pessoas:
            return k_
        cand = [c_ for c_ in chaves if dist1(k_, c_)]
        return cand[0] if len(cand) == 1 else None
    sem = set()
    for x in folha:
        k_ = acha(x["nome"])
        if not k_:
            sem.add(x["nome"]); continue
        ano_ = int(x["ano"]); lg_ = 1 if ano_ <= 2024 else 2
        c_ = custo[(k_, lg_)]
        c_["bruto"] += float(x["proventos"] or 0); c_["linhas"] += 1
        c_["meses"].add((ano_, int(x["mes"])))
    vistos = set()
    diar_ver = 0
    for x in diar:
        if x["id"] in vistos:
            continue
        vistos.add(x["id"])
        k_ = acha(x["favorecido"])
        if not k_:
            continue
        diar_ver += 1
        dd = x["data_inicio"]; iso = dd[6:10] + "-" + dd[3:5] + "-" + dd[0:2]
        lg_ = 1 if iso <= "2024-12-31" else 2
        c_ = custo[(k_, lg_)]
        c_["diarias"] += float(x["valor"] or 0)
        c_["diarias_lista"].append([iso, float(x["valor"] or 0), (x.get("destino") or "").strip().title(), int(x.get("quantidade") or 0)])
    meses_folha = sorted({(int(x["ano"]), int(x["mes"])) for x in folha})
    anos_diar = C.Counter(r_["data_inicio"][-4:] for r_ in {d_["id"]: d_ for d_ in diar}.values())
    custo_info = {"portal": PORTAL, "folha_de": "%02d/%d" % (meses_folha[0][1], meses_folha[0][0]), "folha_ate": "%02d/%d" % (meses_folha[-1][1], meses_folha[-1][0]),
                  "diarias_por_ano": dict(sorted(anos_diar.items())), "diarias_ver": diar_ver, "sem_match": sorted(sem)}

# ---------- montagem ----------
vereadores = []
for k, pe in pessoas.items():
    pe["k"] = k
    for lg in sorted(pe["mandatos"]):
        ini, fim = pe["mandatos"][lg]
        props = [mid for mid, mo in materias_out.items() if k in mo["au"] and mo["lg"] == lg]
        grupos = C.Counter(materias_out[mid]["g"] for mid in props)
        vs = [v for v in votos_por_pessoa.get(k, []) if v[5] == lg]
        vereadores.append({
            "k": pe["chave"], "pk": k, "lg": lg, "nome": pe["nome"], "nome_completo": pe["nome_completo"],
            "partido": pe["partido"], "id_ficha": pe["id_ficha"], "ids": pe["ids"],
            "mandato": [ini, fim], "presenca": presenca(pe, lg),
            "propostas": sorted(props, key=lambda mid: materias_out[mid]["d"] or "", reverse=True),
            "grupos": {g: grupos.get(g, 0) for g, _ in GRUPOS},
            "votos": sorted(vs, reverse=True),
            "votos_total": dict(C.Counter(v[3] for v in vs)),
            "votos_tema": {t_: dict(C.Counter(v[3] for v in vs if mat_votada.get(v[2], {}).get("tema") == t_)) for t_ in [x[0] for x in TEMAS_VOTO] + ["Outros assuntos"]},
            "primeiro": dict(C.Counter(materias_out[mid]["g"] for mid in props if k in materias_out[mid]["pa"])),
            "exec": {k2: dict(c2) for k2, c2 in alinh[(k, lg)].items()} if (k, lg) in alinh else None,
            "custo": ({"bruto": round(custo[(k, lg)]["bruto"], 2), "meses": len(custo[(k, lg)]["meses"]), "diarias": round(custo[(k, lg)]["diarias"], 2),
                       "diarias_lista": sorted(custo[(k, lg)]["diarias_lista"], reverse=True)} if (k, lg) in custo else None),
            "mesa": sorted([m for m in mesa_por_pessoa.get(k, []) if m[2] == lg]),
        })

# mapa pessoa -> nome curto para listas de autores
nomes = {k: pe["nome"] for k, pe in pessoas.items()}

# ---------- locais (busca por rua/bairro e pedidos repetidos) ----------
LOCAL_RE = re.compile(
    r"\b(rua|avenida|av\.?|alameda|travessa|praca|setor|bairro|vila|jardim|jd\.?|residencial|parque|conjunto)\s+"
    r"((?:[a-z0-9\-\.º°]+)(?:\s+(?:d[aeo]s?|e|[a-z0-9\-\.º°]+)){0,4})")
PARADA = re.compile(r"\s+(no|na|nos|nas|em|com|para|que|onde|proximo|proximidades|esquina|entre|ao|a|o|situad[oa]|localizad[oa]|"
                    r"neste|nesta|deste|desta|cruzamento|sentido|altura|frente|lado|perto|devido|bem|como|visando|"
                    r"conforme|setor|bairro|rua|avenida|qd|quadra|lote|lt|n|no\.|numero|ate|e|atualmente|tambem|seja|solicit\w*|manutencao|"
                    r"pois|porque|pela|pelo|cuja|cujo|local|regiao|moradores)\b.*$")
TEMAS = [
    ("Asfalto, buracos e calçamento", r"asfalt|buraco|tapa|pavimenta|recape|cascalh|patrolament|calcament|estrada|meio[- ]fio|sarjeta|cratera"),
    ("Iluminação", r"ilumina|lampad|luminar|poste|refletor"),
    ("Limpeza e mato", r"limpeza|rocag|rocad|capina|lixo|entulho|mato|terreno baldio|poda|varri|coleta"),
    ("Trânsito e sinalização", r"quebra[- ]mola|redutor|lombada|faixa|sinaliza|placa|semaforo|transito|estacionament|ponto de onibus"),
    ("Água, esgoto e drenagem", r"esgoto|agua|bueiro|boca de lobo|galeria|drenag|escoament|grade|enxurrada|alagament|saneago|rede pluvial"),
    ("Praças, áreas verdes e lazer", r"praca|academia|parque|quadra|campo|arvore|plantio|jardim"),
    ("Saúde e educação", r"saude|posto|psf|ubs|escola|creche|cmei|medic"),
]

def tema(e):
    for nome, rx in TEMAS:
        if re.search(rx, e):
            return nome
    return "Outros pedidos"

def locais(e):
    out = []
    for m in LOCAL_RE.finditer(e):
        tipo, nome = m.group(1), re.split(r"[.,;:()]| - ", m.group(2))[0]
        nome = PARADA.sub("", " " + nome).strip(" .,-")
        nome = re.sub(r"[\"“”'´`]", "", nome).strip()
        if not nome or len(nome) < 2:
            continue
        tipo = {"av": "avenida", "av.": "avenida", "jd": "jardim", "jd.": "jardim", "praca": "praça"}.get(tipo, tipo)
        out.append(f"{tipo} {nome}")
    return list(dict.fromkeys(out))

def bairro(lc):
    tipo, _, nome = lc.partition(" ")
    if tipo in ("setor", "vila", "jardim", "residencial", "parque", "conjunto"):
        return lc
    if tipo == "bairro":
        return nome
    return None

pedidos = []
for mid, mo in materias_out.items():
    if mo["g"] not in ("melhoria", "cobranca"):
        continue
    e = norm(mo["e"])
    mo["loc"] = locais(e)
    mo["tema"] = tema(e)
    pedidos.append(mid)

# pedidos por bairro, juntando grafias quase iguais (diferença de 1 letra)
def dist1(a, b):
    if abs(len(a) - len(b)) > 1 or a == b:
        return a == b
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))
PREF = re.compile(r"^(setor|vila|jardim|residencial|parque|conjunto) ")
def chave_b(b_):
    k_ = PREF.sub("", b_)
    return k_.replace("bouganville", "bougainville")
bairro_cont = C.Counter()
for mid in pedidos:
    for lc in materias_out[mid]["loc"]:
        b_ = bairro(lc)
        if b_ and len(chave_b(b_)) > 3 and not re.search(r"\b(d[aeo]s?|e|n|no)$", b_):
            bairro_cont[b_] += 1
canon = {}
for b_, n in bairro_cont.most_common():
    kb = chave_b(b_)
    alvo = next((c_ for c_ in dict.fromkeys(canon.values()) if chave_b(c_) == kb or (len(kb) > 6 and dist1(kb, chave_b(c_)))), b_)
    canon[b_] = alvo
bairros = C.defaultdict(lambda: {"n": 0, "mats": set(), "grafias": set()})
for mid in pedidos:
    for lc in materias_out[mid]["loc"]:
        b_ = bairro(lc)
        if b_ in canon:
            c_ = canon[b_]
            bairros[c_]["mats"].add(mid); bairros[c_]["grafias"].add(b_)
RUIDO = re.compile(r"competente|licitac|organizad|iluminacao|aluno|responsavel|esta ")
bairros = {b_: v_ for b_, v_ in bairros.items() if not RUIDO.search(b_)}
bairros_out = sorted(([b_, sorted(v_["mats"]), sorted(v_["grafias"])] for b_, v_ in bairros.items()), key=lambda x: -len(x[1]))

grp = C.defaultdict(list)
for mid in pedidos:
    mo = materias_out[mid]
    for lc in mo["loc"]:
        if lc.split(" ", 1)[0] in ("setor", "bairro", "vila", "jardim", "residencial", "parque", "conjunto") and len(lc) < 10:
            continue
        grp[(lc, mo["tema"])].append(mid)
repetidos = []
for (lc, tm_), mids in grp.items():
    if len(mids) >= 2 and tm_ != "Outros pedidos":
        mids = sorted(set(mids), key=lambda x: materias_out[x]["d"] or "")
        repetidos.append({"local": lc, "tema": tm_, "materias": mids, "n": len(mids)})
repetidos.sort(key=lambda r: (-r["n"], r["local"]))

# ---------- sessões usadas e notas ----------
sessoes_out = {sid: [s["data_inicio"], s["numero"], tipo_sess[s["tipo"]], s["legislatura"]] for sid, s in sess.items()}
cobertura = {}
for lg in legs:
    for t, nome in TIPOS_DELIB.items():
        ss = [s for s in sess.values() if s["legislatura"] == lg and s["tipo"] == t and s["data_inicio"] <= hoje]
        cobertura[f"{lg}-{nome}"] = {"total": len(ss), "com_lista": sum(1 for s in ss if pres_por_sessao.get(s["id"]))}

datas_votos = sorted(v[0] for vs in votos_por_pessoa.values() for v in vs)
out = {
    "gerado_em": dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).strftime("%d/%m/%Y %H:%M"),
    "base": BASE,
    "legislaturas": {l["id"]: {"numero": l["numero"], "inicio": l["data_inicio"], "fim": l["data_fim"]} for l in legs.values()},
    "vereadores": vereadores, "nomes": nomes, "materias": materias_out, "mat_votada": mat_votada,
    "sessoes": sessoes_out, "repetidos": repetidos, "bairros": bairros_out, "exec_info": exec_info, "custo_info": custo_info, "temas_voto": [x[0] for x in TEMAS_VOTO] + ["Outros assuntos"], "grupos": GRUPOS, "cobertura": cobertura,
    "votos_desde": datas_votos[0] if datas_votos else None,
    "totais": {"materias_api": len(mat), "materias_de_vereador": len(materias_out), "sessoes": len(sess),
               "presencas": len(pres), "votos": len(votos)},
}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("ok", len(vereadores), "fichas;", len(materias_out), "matérias;", len(repetidos), "grupos repetidos")
