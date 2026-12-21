#!/bin/sh
# Rebuilds the gh-pages branch from web/ plus the downloads the page links to, and pushes it.
# GitHub Pages serves that branch at https://shyam-sangeeth.github.io/lpg-sensor-stand/
set -e
cd "$(dirname "$0")"
site=$(mktemp -d)
git worktree add -q --orphan -B gh-pages "$site/w" 2>/dev/null || git worktree add -q -B gh-pages "$site/w" gh-pages
cd "$site/w"
git rm -q -r --ignore-unmatch . >/dev/null 2>&1 || true
cp -r "$OLDPWD/web/." .
rm -rf archive
cp "$OLDPWD/pcb/lpg-sensor-gerbers.zip" "$OLDPWD/pcb/check-1to1.pdf" "$OLDPWD/pcb/BOM.csv" "$OLDPWD/lpg-stand-stl.zip" .
touch .nojekyll
git add -A
git commit -q -m "Build guide from $(git -C "$OLDPWD" rev-parse --short HEAD)" || echo "nothing changed"
git push -q -f origin gh-pages
cd "$OLDPWD"
git worktree remove --force "$site/w"
rm -rf "$site"
