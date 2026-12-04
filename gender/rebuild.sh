#!/usr/bin/env bash
# Rebuild index.html from Peeper's latest sorting. Reads ~/Documents/peeper/workspace (read-only, via a snapshot
# in a temp folder with video paths blanked); renders Peeper's own charts in an offline headless Firefox.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; cd "$HERE"
TMP="$(mktemp -d)"; trap 'kill $SRV $FF 2>/dev/null || true; rm -rf "$TMP"' EXIT
python3 -I snapshot.py ~/Documents/peeper/workspace "$HERE/ws"
PEEPER_CODE="${PEEPER_CODE:-$HOME/Documents/peeper}" python3 serve.py "$HERE/ws" > "$TMP/server.log" 2>&1 & SRV=$!
mkdir "$TMP/prof"; cp offline-user.js "$TMP/prof/user.js"   # blocks every outside connection
firefox --headless --marionette --profile "$TMP/prof" about:blank > /dev/null 2>&1 & FF=$!
sleep 4
python3 charts.py "$TMP/server.log"
python3 shot.py "$TMP/server.log"
python3 -I gallery.py ~/Documents/peeper/workspace "$HERE/stills"
python3 -I build_deck.py "$HERE/index.html"
