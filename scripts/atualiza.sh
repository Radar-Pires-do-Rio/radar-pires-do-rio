#!/usr/bin/env bash
# Atualiza os dados do Radar. Qualquer falha interrompe tudo e o site publicado continua como estava.
set -euo pipefail
cd "$(dirname "$0")/.."
T=$(mktemp -d)
python3 -I scripts/coleta.py "$T/api" parlamentares/parlamentar/ parlamentares/legislatura/ parlamentares/mandato/ parlamentares/filiacao/ parlamentares/partido/ parlamentares/sessaolegislativa/ parlamentares/mesadiretora/ parlamentares/composicaomesa/ parlamentares/cargomesa/ sessao/sessaoplenaria/ sessao/tiposessaoplenaria/ sessao/sessaoplenariapresenca/ sessao/justificativaausencia/ sessao/ordemdia/ sessao/expedientemateria/ sessao/presencaordemdia/ sessao/registrovotacao/ sessao/votoparlamentar/ sessao/tiporesultadovotacao/ materia/materialegislativa/ materia/tipomaterialegislativa/ materia/autoria/ base/autor/
mkdir -p "$T/transp"
python3 -I scripts/coleta_folha.py "$T/transp/folha_vereadores.json"
python3 -I scripts/coleta_diarias.py "$T/transp/diarias_todas.json"
python3 -I scripts/build.py "$T/api" "$T/data.json" "$T/transp"
python3 -I scripts/extras.py "$T/data.json"
# conferência mínima: o novo arquivo não pode ter menos dados que o publicado
python3 -I - "$T/data.json" site/data.json <<'PY'
import json, sys
novo, velho = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
for k in ("vereadores", "materias", "sessoes"):
    n, v = len(novo[k]), len(velho[k])
    assert n >= v * 0.98, f"{k}: {n} contra {v} publicados; coleta incompleta"
    print(k, n, "(antes", v, ")")
PY
cp "$T/data.json" site/data.json
echo "ok"
