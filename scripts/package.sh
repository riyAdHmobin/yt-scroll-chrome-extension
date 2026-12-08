#!/usr/bin/env bash
# Build the Chrome Web Store upload: dist/split-scroll-<version>.zip
# manifest.json sits at the zip root, as the store requires.
# Bump "version" in extension/manifest.json before each new upload: the store
# rejects a version that isn't higher than the published one.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
version="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["version"])' "$root/extension/manifest.json")"
out="$root/dist/split-scroll-$version.zip"

for f in icons/icon-16.png icons/icon-32.png icons/icon-48.png icons/icon-128.png split-scroll.css; do
  [[ -f "$root/extension/$f" ]] || { echo "missing extension/$f" >&2; exit 1; }
done

mkdir -p "$root/dist"
rm -f "$out"
(cd "$root/extension" && zip -r -X -q "$out" . -x '.*' -x '*/.*')
echo "built $out"
unzip -l "$out"
