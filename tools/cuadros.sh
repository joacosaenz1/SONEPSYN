#!/bin/bash
# Exporta cuadros de la animación «De tres a uno» en los segundos indicados.
#   bash tools/cuadros.sh 0.5 2.3 3.6 …   (requiere npm run dev)
OUT=.context/cuadros
mkdir -p "$OUT"
for t in "$@"; do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --disable-gpu --hide-scrollbars \
    --window-size=1440,810 --virtual-time-budget=1500 --screenshot="$PWD/$OUT/t$t.png" \
    "http://localhost:4321/SONEPSYN/animacion/?t=$t" >/dev/null 2>&1
done
ls "$OUT"
