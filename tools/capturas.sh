#!/bin/sh
# Exporta la presentación a PDF (una lámina por página) y a PNG por lámina.
# Requiere el servidor de desarrollo corriendo (npm run dev).
#   sh tools/capturas.sh [url] [carpeta]
URL=${1:-http://localhost:4321/}
OUT=${2:-.context/capturas}
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p "$OUT"
rm -f "$OUT"/lamina-*.png
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --virtual-time-budget=8000 \
  --print-to-pdf="$OUT/presentacion.pdf" "$URL" 2>/dev/null
pdftoppm -r 48 -png "$OUT/presentacion.pdf" "$OUT/lamina"
ls "$OUT" | grep -c lamina
