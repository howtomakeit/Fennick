#!/bin/bash
# Fennick cloud-first setup for an Intel Mac.
# Your Mac only listens, looks and clicks; OpenAI does the speech and the thinking.
#   - speech: OpenAI cloud (no on-device Whisper Turbo, which garbles on Intel)
#   - model:  OpenAI gpt-6-luna (Freefall's benchmark pick for OpenAI)
#   - mode:   Background (needs no Input Monitoring or Drive consent)
#   - clears Fennick's stale permissions so macOS asks again
# Run:  bash ~/Downloads/fennick-cloud-setup.sh
# It never reads or prints your API key.
set -u
APP_ID="local.fennick.app"
ROOT="${FENNICK_DIR:-$HOME/fennick}"
APP="$ROOT/app/build/Fennick.app"

say() { printf '\n== %s\n' "$1"; }

say "Checking this Mac"
echo "CPU: $(uname -m), macOS $(sw_vers -productVersion)"
[ -d "$APP" ] || { echo "Can't find $APP. Build Fennick first (cd ~/fennick && make app)."; exit 1; }
[ -x "$ROOT/.venv/bin/python" ] || { echo "Can't find Fennick's brain in $ROOT/.venv. Run: cd ~/fennick && make app"; exit 1; }
"$ROOT/.venv/bin/python" -c "import freefall" 2>/dev/null && echo "Brain: OK" || { echo "Brain won't load. Run: cd ~/fennick && make app"; exit 1; }

say "Checking your OpenAI key in the Keychain"
if security find-generic-password -s "$APP_ID" -a OPENAI_API_KEY >/dev/null 2>&1; then
  echo "OpenAI key: saved"
else
  echo "No OpenAI key saved for Fennick. Open Fennick > Settings > Models, pick OpenAI, paste your key, then run this again."
  exit 1
fi

say "Quitting Fennick"
osascript -e 'tell application "Fennick" to quit' >/dev/null 2>&1
sleep 2
pkill -x Fennick 2>/dev/null
sleep 1

say "Setting the cloud-first profile"
defaults write "$APP_ID" provider -string "OpenAI"
defaults write "$APP_ID" model -string "gpt-6-luna"
defaults write "$APP_ID" providerPickedForMe -bool false
defaults write "$APP_ID" speechModel -string ""
defaults write "$APP_ID" voiceLocal -bool false
defaults write "$APP_ID" mode -string "background"
echo "Model: OpenAI gpt-6-luna. Speech: OpenAI cloud. Mode: Background."

say "Clearing Fennick's old permissions (macOS will ask again)"
tccutil reset All "$APP_ID"

say "Opening Fennick"
open "$APP"
cat <<'MSG'

Now allow each permission Fennick asks for:
  Screen Recording, Accessibility, Microphone (and Input Monitoring if asked).
After you allow Screen Recording, quit Fennick and open it again.

Test: hold Control+Space and say "open Google Chrome".
If nothing happens, send Claude the output of:
  tail -40 ~/Library/Logs/Fennick/brain.log
MSG
