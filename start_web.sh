#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo "Starting Pink Demon Studio at http://127.0.0.1:8765/index.html"
(sleep 1 && (xdg-open "http://127.0.0.1:8765/index.html" 2>/dev/null || open "http://127.0.0.1:8765/index.html" 2>/dev/null || true)) &
python3 -m http.server 8765 --bind 127.0.0.1
