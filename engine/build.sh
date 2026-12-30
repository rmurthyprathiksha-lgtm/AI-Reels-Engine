#!/usr/bin/env bash
# Bundle one reel into a self contained HyperFrames project:  bash build.sh reel01
set -euo pipefail
cd "$(dirname "$0")"; R=$1; O=out/$R; mkdir -p "$O/assets"
cp node_modules/@fontsource/sora/files/sora-latin-600-normal.woff2 "$O/assets/sora-600.woff2"
cp node_modules/@fontsource/sora/files/sora-latin-700-normal.woff2 "$O/assets/sora-700.woff2"
cp node_modules/@fontsource/sora/files/sora-latin-800-normal.woff2 "$O/assets/sora-800.woff2"
cp node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-700-normal.woff2 "$O/assets/jbm-700.woff2"
npx --no-install esbuild "$R/film.js" --bundle --format=iife --minify --log-level=warning --outfile="$O/film.bundle.js"
D=$(node -p "(require('./work/voice/words.json').duration+.5).toFixed(2)")
sed "s/__DURATION__/$D/g" "$R/index.html" > "$O/index.html"
[ "${2:-}" = noaudio ] || ./.venv/Scripts/python.exe "$R/mix.py" "$O/assets/mix.wav"
echo "built $O, $D s"
