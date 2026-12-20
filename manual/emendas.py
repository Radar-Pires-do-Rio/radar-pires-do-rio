# Emendas ao orçamento, transcritas dos documentos oficiais da Câmara (SAPL).
# Valores conforme o documento; "fonte" é o PDF oficial.
import json
S='https://sapl.piresdorio.go.leg.br/media/sapl/public/documentoacessorio/'
F2022=S+'2021/851/emendas_dos_vereadores_-_plo_n._034.21.pdf'
F2023=S+'2022/867/emendas_impositivas_dos_vereadores_-_plo_n._037.22.pdf'
F2023R=S+'2022/872/resposta_ao_oficio_n._422.2022-gp_-__novos_relatorios_das_emendas_impostivas__-_plo_n._037.22.pdf'
F2025=S+'2024/1018/emendas_impositivas_2024_2025.pdf'
F2026='https://sapl.piresdorio.go.leg.br/media/sapl/public/materialegislativa/2025/1726/parecer_loa_572025_assinado.pdf'
D27=S+'2026/'
G1=['jose-sandro-barbosa','watevilo-benjamin-cotrim-junior','adriana-cristina-santana-sabino-soares','marcos-pires-da-silva']
G2=['cleber-pereira-barbosa','luis-jose-de-almeida','wanderley-luis-da-silva']
G2b=['cleber-pereira-barbosa','luis-jose-de-almeida']
G3=['marina-mattos-de-aguiar','wilson-martins-ferreira','rodrigo-francisco-mesquita']
G4=['jose-humberto-monteiro-de-paiva-filho','denilson-eymard-de-castro','zelia-canhete']
E=[]
def add(ano,tipo,autores,itens,fonte,status,lg,nota='',pag=None):
    E.append(dict(ano=ano,tipo=tipo,autores=autores,itens=[dict(d=d,v=v,saude=s) for d,v,s in itens],fonte=fonte,status=status,lg=lg,nota=nota))
ST22='Apresentada à Lei do Orçamento de 2022 (PLO 34/2021). O sistema não registra votação separada de cada emenda impositiva.'
add(2022,'impositiva coletiva',G1,[('Equipamentos de som para o Centro de Convivência',20000,0),('Curso de costura industrial pelo SENAI',16000,0),('Equipamentos para a Sala do Empreendedor',20000,0),('Lousas brancas para as escolas',60000,0),('Kit pincel e apagador para professores',10000,0),('Sistema de monitoramento da frota municipal',40000,0),('Mata-burros para pequenos produtores rurais',63000,0),('Mamografias no mês de outubro',60000,1),('Equipamentos de mobilidade para pacientes',30000,1),('Ambulância para o Centro de Saúde',139000,1)],F2022,ST22,1)
add(2022,'impositiva coletiva',G2,[('Ambulância para o Centro de Saúde',171765.01,1),('Subvenção à ASSUNUTV (universitários)',15000,0),('Uniformes e EPIs para servidores da Garagem da Prefeitura',25000,0),('Subvenção à Escola Luz da Humanidade',15000,0),('Pista de caminhada na GO-330, sentido Av. Castelo Branco',116765.01,0)],F2022,ST22,1)
add(2022,'impositiva coletiva',G3,[('Reforma do prédio da Rua Benedito Gonçalves de Araújo, 207 (Vila Nova), futura sede do CEAMA',171765.01,1),('Luminárias LED no Bairro Aristeu Ferreira e adjacentes',70882.50,0),('Subvenção à APROAAB (proteção animal)',30000,0),('Reforma da quadra coberta do Centro Poliesportivo Reinaldo Silva',70882.50,0)],F2022,ST22,1)
add(2022,'impositiva coletiva',[],[('Equipamentos para cirurgias e tratamentos oculares',171765.01,1),('Subvenção à ASSUNUTV (universitários)',30000,0)],F2022,ST22,1,'A última página publicada desta emenda está incompleta e as assinaturas não trazem nome impresso, por isso os autores não aparecem.')
ST23='Apresentada à Lei do Orçamento de 2023 (PLO 37/2022), com valores ajustados em 08/11/2022. O sistema não registra votação separada de cada emenda impositiva.'
add(2023,'impositiva coletiva',G1,[('Bloquetes na Rua Abrão João Calil, Bairro Santa Cecília',108444.56,0),('Curso de costura industrial pelo SENAI',16000,0),('Lousa digital com projetor e computador',15000,0),('Quatro passarelas na via férrea',135000,0),('Subvenção à Associação Esportiva Império',15000,0),('Subvenção à APROAAB para castração animal',50000,1),('Mamografias no mês de outubro',60000,1),('Subvenção ao Projeto AME+ (pessoas com deficiência)',30000,1),('Projeto Dengue Móvel',25000,1),('Mochilas para agentes comunitários de saúde',25000,1),('Materiais permanentes para o CEAMA',20000,1),('Novembro Azul: exames de próstata',39444.56,1)],F2023,ST23,1)
add(2023,'impositiva individual',['wanderley-luis-da-silva'],[('Custeio da Saúde Municipal',62361.14,1),('Equipamentos para a Escola Sebastião Antônio Leite',12000,0),('Pista de Cooper na GO-330, Vila Mutirão',16666.73,0),('Calçamento da Rua Espírito Santo, Bairro Nadim Saud',20000,0),('Equipamentos para a Escola Dr. Natal Gonçalves Araújo',13694.41,0)],F2023,ST23,1)
add(2023,'impositiva coletiva',G3,[('Custeio da Saúde Municipal',187083.42,1),('Futura sede do Centro de Acolhimento ao Autista (CEAMA)',187083.42,0),('Reserva do saldo de 2022 para a sede do CEAMA',212407.85,0),('Reserva do saldo de 2022 para pavimentar a Av. Boulevard Montmartre, Jardim Guanabara',30239.66,0)],F2023R,ST23,1)
add(2023,'impositiva coletiva',G2b,[('Centro de Reabilitação de Saúde',83148.14,1),('Custeio da Saúde Municipal',41574.09,1),('Pista de Cooper na GO-330, Vila Mutirão',124722.28,0),('Reserva do saldo de 2022 para a Pista de Cooper na GO-330',116765.01,0)],F2023R,ST23,1)
add(2023,'impositiva coletiva',G4,[('Custeio da Saúde Municipal',187083.42,1),('Sarjeta da Av. Nadim Saud e dissipador na ponte do Ribeirão Monteiros',124000,0),('Parque infantil e academia na Praça Virmondes Rosa Campos, Jardim Maratá',63083.47,0),('Reserva do saldo de 2022 para exames e cirurgias oculares',131765.01,1)],F2023R,ST23,1)
ST25='Apresentada à Lei do Orçamento de 2025 (PLO 34/2024), aprovada por todos em 19/12/2024. O sistema não registra votação separada de cada emenda impositiva.'
def i25(k,itens,nota=''): add(2025,'impositiva',k if isinstance(k,list) else [k],itens,F2025,ST25,1,nota)
i25('marina-mattos-de-aguiar',[('Subvenção à APAI (maternidade)',36000,0),('Subvenção ao Asilo São Vicente de Paulo',10000,0),('Subvenção ao Lions Clube (Leo Clube)',15000,0),('Subvenção à Câmara de Dirigentes Lojistas (CDL)',10000,0),('Subvenção à FIME',10886,0),('Complemento para compra de ambulância',81886,1)])
i25(['adriana-cristina-santana-sabino-soares','jose-sandro-barbosa'],[('Mamografias',50000,1),('Subvenção ao Projeto AME+',30000,1),('Subvenção à APROAAB (proteção animal)',23772.21,1),('Subvenção à AIPAIS (proteção animal)',10000,1),('Parquinho infantil no Jardim Guanabara',51886.11,0),('Subvenção à Fundação Cristã Educativa',40000,0),('Subvenção ao Clube de Aventureiros Araras',30000,0),('Manutenção da quadra da UEG',16886.10,0),('Subvenção ao Lions Clube (Leo Clube)',15000,0),('Equipamentos esportivos para as escolas',10000,0),('Tecnologia assistiva para a entidade Fé em Ação',50000,1)])
i25('wanderley-luis-da-silva',[('Compra de ambulância',81886.10,1),('Subvenção à CDL',10000,0),('Subvenção à AIPAIS',3000,0),('Pista de caminhada na Av. Boiadeiro',68886.10,0)])
i25('marcos-pires-da-silva',[('Complemento para compra de ambulância',81886.10,1),('Subvenção à CDL',15000,0),('Pista de caminhada na Av. Boiadeiro',66886.10,0)])
i25('rodrigo-francisco-mesquita',[('Subvenção à Associação Atlética Império Esporte Clube',70000,0),('Subvenção à CDL',11886.10,0),('Custeio da Saúde Municipal',81886.10,1)])
i25('luis-jose-de-almeida',[('Subvenção à Casa Lar',10000,0),('Subvenção à AIPAIS',10000,0),('Subvenção ao Lions Clube (Leo Clube)',10000,0),('Subvenção à Associação Lar Maria Madalena',10000,0),('Subvenção ao Asilo São Vicente de Paulo',21886.10,0),('Compra de ambulância',81886.10,1),('Subvenção à CDL',10000,0),('Subvenção à Associação Luz da Humanidade',10000,0)])
i25('watevilo-benjamin-cotrim-junior',[('Custeio da Saúde Municipal',81886.10,1),('Subvenção à entidade Fé em Ação',30000,0),('Subvenção à entidade Luz da Humanidade',31886.10,0),('Subvenção à CDL',20000,0)],'O documento escreve 81.866,10 em números e 81.886,10 por extenso; o total confirma 81.886,10.')
i25('ariovaldo-goncalves-de-avelar',[('Subvenção ao Lar Maria Madalena',81886.10,0),('Custeio da Saúde',81886.10,1)])
i25('denilson-eymard-de-castro',[('Custeio da Saúde Municipal',81886.10,1),('Cascalhamento da estrada sentido região do Salto',81886.10,0)])
i25('cleber-pereira-barbosa',[('Subvenção à Associação Deus Proverá',15000,0),('Subvenção à AIPAIS',3000,0),('Asfalto na Rua José Mariano de Faria, Travessa Santa Cecília',48886.10,0),('Complemento para compra de ambulância',81886.10,1),('Subvenção ao CONSEG e apoio à unidade prisional',15000,0)])
i25('wilson-martins-ferreira',[('Complemento para compra de ambulância',81886.10,1),('Subvenção à CDL',20000,0),('Subvenção ao Lions Clube',20000,0),('Subvenção à Associação Luz da Humanidade',20000,0),('Subvenção à Fundação Pedro José de Sousa',21886.10,0)])
i25('zelia-canhete',[('Subvenção à Casa Lar',20000,0),('Conselho Tutelar',10000,0),('Subvenção ao Lions Clube (Leo Clube)',6886.10,0),('Subvenção à entidade AME+',20000,1),('CAPS (atenção psicossocial)',20000,1),('Complemento para compra de ambulância',61886.10,1),('Subvenção à CDL',5000,0),('Subvenção à Associação Fé em Ação',20000,0)])
# 2026: emendas individuais votadas uma a uma (registro de votação do PLO 57/2025, 08/12/2025)
def e26(n,k,d,v,res): add(2026,'individual (remanejamento)',[k],[(d,v,0)],F2026,'Emenda nº %d à Lei do Orçamento de 2026 (PLO 57/2025). %s'%(n,res),2)
AP='Aprovada por unanimidade em 08/12/2025.'
e26(2,'marlucia-rosa-vicente','Complexo Municipal de Proteção Animal',1000000,'Rejeitada em 08/12/2025: 3 votos a favor e 8 contra.')
e26(3,'marlucia-rosa-vicente','Castração, proteção e alimentação de cães e gatos',300000,AP)
e26(4,'ana-claudia-saeta-mendes-ferreira','Sistema municipal de videomonitoramento',400000,AP)
e26(5,'leandro-goncalves-cardoso-correa','Ciclismo esportivo municipal',200000,AP)
e26(6,'leandro-goncalves-cardoso-correa','Apoio às escolinhas esportivas e ao esporte amador',300000,AP)
e26(7,'leandro-da-silva-poloniato','Cidade em Movimento: corrida de 5 km',50000,AP)
e26(8,'leandro-da-silva-poloniato','Projeto Guerreiros do Futuro (arte marcial)',50000,AP)
e26(9,'leandro-da-silva-poloniato','Porteira a Dentro: pequeno produtor',500000,AP)
e26(10,'gleick-jose-da-silva','Diversidade com Respeito',100000,'Aprovada em 08/12/2025: 9 votos a favor e 2 contra.')
for n,d,v in [(11,'Horta e lavoura comunitária',100000),(12,'Viver Melhor: projeto melhor idade',100000),(13,'Todos pelo Autismo',100000),(14,'Iniciação musical nas escolas',100000),(15,'Saúde mental nas escolas municipais',60000),(16,'Educação para o trânsito',100000)]:
    e26(n,'gleick-jose-da-silva',d,v,AP)
# 2027
ST27='Proposta apresentada em 10/12/2026 à Lei do Orçamento de 2027 (PLO 56/2026). O sistema ainda não mostra o resultado desta emenda.'
add(2027,'individual (remanejamento)',['gleick-jose-da-silva'],[('Políticas públicas LGBTQIA+',60000,0),('Política municipal da pessoa idosa',80000,0),('Política municipal de atenção às pessoas com autismo',100000,0),('Acessibilidade, ruas e calçadas',120000,0),('Artistas locais, fanfarra e orquestras',120000,0),('Projeto Jovem Poeta e Feira Literária',60000,0),('Valorização dos agentes de saúde e de combate às endemias',80000,0)],D27+'1299/emenda_gleick_assinado.pdf',ST27,2)
add(2027,'individual (remanejamento)',['marlucia-rosa-vicente'],[('Hospital público veterinário',1300000,0),('Centro de atendimento terapêutico e estimulação sensorial infantil',350000,1),('Avaliações e laudos para crianças de baixa renda (TEA, TDAH)',200000,1)],D27+'1300/emenda_malu_assinado.pdf',ST27,2)
add(2027,'individual (remanejamento)',['luciano-de-souza'],[('Areia na quadra e academia ao ar livre na praça da Rua José Miguel Espíndola Filho com Rua Michel Santinoni',200000,0)],D27+'1301/emenda_lucin_assinado.pdf',ST27,2)
add(2027,'individual (remanejamento)',['jaci-sebastiao-da-silva'],[('Evento de vôlei (Secretaria de Esportes)',200000,0)],D27+'1303/proposta_de_emenda_jacizao_assinado.pdf',ST27,2)
add(2027,'individual (texto)',['wanderley-luis-da-silva'],[('Reduz de 30% para 15% o limite para a Prefeitura mudar o orçamento sem nova lei',None,0)],D27+'1302/emenda_wanderley_retificadora_assinado.pdf',ST27,2)
# checagem de totais declarados
chk={(2022,0):458000,(2022,1):343530.02,(2022,2):343530.01}
for i,e in enumerate(E):
    t=sum(x['v'] or 0 for x in e['itens']); e['total']=round(t,2)
json.dump(E,open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'emendas.json'),'w'),ensure_ascii=False,indent=1)
print(len(E),'emendas', sum(e['total'] for e in E))
for e in E: print(e['ano'],','.join(a.split('-')[0] for a in e['autores']) or '(sem nome)',e['total'])
