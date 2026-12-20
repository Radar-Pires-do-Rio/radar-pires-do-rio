# Radar da Câmara de Pires do Rio

Site que organiza, só com dados oficiais da Câmara Municipal de Pires do Rio (GO), a presença, as propostas, os votos, o custo e as emendas de cada vereador. O Radar não dá nota nem opinião política.

- Fontes: sistema legislativo da Câmara (https://sapl.piresdorio.go.leg.br) e portal da transparência (https://acessoainformacao.piresdorio.go.leg.br).
- `scripts/atualiza.sh` baixa tudo devagar, monta `site/data.json` e para se a coleta vier incompleta.
- `.github/workflows/atualiza.yml` roda todo dia às 6h30 e publica no GitHub Pages só quando a coleta terminou sem erro.
- As emendas ao orçamento são transcritas à mão dos documentos oficiais (`manual/emendas.py`); emendas novas precisam ser acrescentadas ali.
- Regras e fórmulas: página "Como funciona" do site.

Baseado no manual "Como criar o Radar da sua cidade", de Gabriel Damasceno (radarptlandia.org).
