#!/bin/bash
# Compila el sitio y lo publica en la rama gh-pages (GitHub Pages).
#   npm run publicar
# Queda en https://joacosaenz1.github.io/SONEPSYN/
set -e
cd "$(dirname "$0")/.."
npm run build
TMP=$(mktemp -d)
cp -R dist/. "$TMP"
touch "$TMP/.nojekyll"   # sin esto GitHub ignora la carpeta _astro
REMOTO=${REMOTO:-$(git remote get-url origin)}
cd "$TMP"
git init -q -b gh-pages
git add -A
git commit -q -m "Publicar $(date '+%Y-%m-%d %H:%M')"
git -c http.postBuffer=524288000 push -q -f "$REMOTO" gh-pages
rm -rf "$TMP"
echo "Publicado en https://joacosaenz1.github.io/SONEPSYN/"
