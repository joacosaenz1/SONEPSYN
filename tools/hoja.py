"""Arma hojas de contacto (3 × 3) con las capturas de las láminas.
  python3 -I tools/hoja.py .context/capturas [desde] [hasta]
"""
import glob, sys
from PIL import Image
carpeta = sys.argv[1]
archivos = sorted(glob.glob(f"{carpeta}/lamina-*.png"))
desde = int(sys.argv[2]) - 1 if len(sys.argv) > 2 else 0
hasta = int(sys.argv[3]) if len(sys.argv) > 3 else len(archivos)
archivos = archivos[desde:hasta]
W, H = 640, 360
for n in range(0, len(archivos), 9):
    hoja = Image.new("RGB", (W * 3 + 8, H * 3 + 8), "#888")
    for k, f in enumerate(archivos[n:n + 9]):
        hoja.paste(Image.open(f).convert("RGB").resize((W - 4, H - 4)), ((k % 3) * W + 4, (k // 3) * H + 4))
    salida = f"{carpeta}/hoja-{desde + n + 1:02d}.png"
    hoja.save(salida)
    print(salida)
