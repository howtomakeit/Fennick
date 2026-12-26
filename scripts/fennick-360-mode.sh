#!/bin/bash
# Fennick 360: turn the Insta360 Studio mode on or off.
#   bash scripts/fennick-360-mode.sh on    Fennick works only in Insta360 Studio
#   bash scripts/fennick-360-mode.sh off   back to regular Fennick (whole screen)
# Fennick 360 is Private mode locked to Insta360 Studio. Fennick already knows
# Studio's layout and the usual steps (import, Auto Frame, preset exports).
set -u
DOMAIN="local.fennick.app"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

studio_name() {
  local a
  a=$(ls -d /Applications/Insta360\ Studio*.app 2>/dev/null | head -1)
  if [ -n "$a" ]; then basename "$a" .app; else echo "Insta360 Studio"; fi
}
quit_app() {
  osascript -e 'tell application "Fennick" to quit' >/dev/null 2>&1; sleep 2
  pkill -x Fennick 2>/dev/null; sleep 1
}
open_app() {
  if [ -d "$ROOT/app/build/Fennick.app" ]; then open "$ROOT/app/build/Fennick.app"; else open -a Fennick 2>/dev/null; fi
}

case "${1:-}" in
  on)
    name=$(studio_name)
    quit_app
    defaults write "$DOMAIN" privateApp -string "$name"
    defaults write "$DOMAIN" captureMode -string app
    open_app
    echo "Fennick 360 is on: Fennick works only in \"$name\"."
    ls -d /Applications/Insta360\ Studio*.app >/dev/null 2>&1 || \
      echo "Insta360 Studio isn't in your Applications folder yet. Install it, then run this again with: on"
    ;;
  off)
    quit_app
    defaults write "$DOMAIN" captureMode -string screen
    open_app
    echo "Back to regular Fennick (whole screen)."
    ;;
  *) echo "Usage: bash scripts/fennick-360-mode.sh on|off"; exit 1 ;;
esac
