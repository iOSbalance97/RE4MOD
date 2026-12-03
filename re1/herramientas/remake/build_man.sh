#!/bin/bash
# salas modeladas desde la colisión (sala_mansion) con muebles (piezas_rNNN.py + props_rNNN.json) -> re4/re_rNNN_s4 y salas4/rNNN/luces.json
cd /home/claude/re1gc/work
r=$1
rm -rf ../modelos/props_$r ../modelos/piezas_$r
python3 props_uc.py props_$r.json ../modelos/props_$r > /tmp/man_$r.log 2>&1 || exit 1
python3 piezas_$r.py ../modelos/piezas_$r >> /tmp/man_$r.log 2>&1 || exit 1
set -a; source man_$r.env; set +a
rm -rf ../salas_man/$r
env CAS=$CAS OSCURO=${OSCURO:-0.85} ALTO=${ALTO:-3.0} SUELO_MAX=${SUELO_MAX:-99} TEXJSON="$TEXJSON" EXCLUIR_PAREDES="$EXCLUIR_PAREDES" OSCURO_EXTRA=${OSCURO_EXTRA:-0.9} \
  MODELOS_EXTRA="/home/claude/re1gc/modelos/piezas_$r/piezas.obj;/home/claude/re1gc/modelos/props_$r/props.obj$MODELOS_MAS" \
  timeout 900 python3 sala_mansion.py $r ../salas_man/$r >> /tmp/man_$r.log 2>&1 || { tail -5 /tmp/man_$r.log; exit 1; }
if [ -n "$OSCURO_TOTAL" ]; then python3 - ../salas_man/$r $OSCURO_TOTAL <<'Q'
import sys, glob, os, re, numpy as np
from PIL import Image
for p in glob.glob(sys.argv[1] + '/*.png'):
    if re.search(r'pantalla|farol|cera|candl|llama|espejo|glass_01_light|ventanal', os.path.basename(p), re.I): continue
    im = Image.open(p); m = im.mode; a = np.asarray(im.convert('RGBA'), np.float32); a[..., :3] *= float(sys.argv[2])
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA').convert(m).save(p)
Q
fi
[ -f extras_$r.json ] && python3 post_quitar.py ../salas_man/$r extras_$r.json
[ -f ../salas4/$r/luces_s4.json ] || cp ../salas4/$r/luces.json ../salas4/$r/luces_s4.json
python3 - $r <<'P'
import json, sys
r = sys.argv[1]; p = json.load(open(f'/home/claude/re1gc/modelos/piezas_{r}/luces_piezas.json'))
json.dump({'fuentes': p.get('apliques', []) + p.get('lamparas', []), 'llamas': p.get('llamas', []), 'intensidad': p.get('intensidad', 1.0)}, open(f'/home/claude/re1gc/salas4/{r}/luces.json', 'w'))
P
cp ../salas4/$r/luces.json ../salas_man/$r/luces.json
rm -rf ../re4/re_${r}_s4; timeout 1500 python3 /home/claude/tools/re4room.py ../salas_man/$r/sala.obj ../re4/re_${r}_s4/mod --tex-max ${TEXMAX:-1024} > ../salas_man/$r.room.log 2>&1 || { echo "$r ERROR re4room"; exit 1; }
echo "$r: $(tail -1 /tmp/man_$r.log) | $(grep -o 'SMD total.*' ../salas_man/$r.room.log)"
