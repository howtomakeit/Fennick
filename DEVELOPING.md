# Developing Fennick

This page is for anyone reading or changing Fennick's code. How to install and use it is in [README.md](README.md).

Fennick started from the open-source Freefall project (MIT License), so its internal code names still say `freefall`. Keeping them lets Fennick pull in fixes from that project without renaming thousands of lines.

## What Fennick changed from the original project

- The app is called **Fennick** everywhere you see it: the app name, menu bar, setup screens, settings, the permission prompts, and the assistant's own name in its instructions ("You are Fennick").
- Its own app identity (`local.fennick.app`) and its own folders (`~/Library/Application Support/Fennick`, `~/Library/Logs/Fennick`), so it never mixes with a real Freefall install. Keys you save in Fennick are kept in your Mac's Keychain under Fennick's name.
- A new fennec fox icon.
- The built-in updater is turned off (`Brand.builtInUpdates` in `app/Sources/FreefallCore/Brand.swift`). It checks Freefall's releases, which would offer Freefall builds, not Fennick.
- Internal code names (the `freefall` Python package, the `freefall` command, the `FreefallApp` code folders, the `FREEFALL_` settings and `~/.config/freefall`) stay as they were. That keeps the copy working and lets you pull in Freefall's future fixes.
- The original project's website, README, logos and sponsor images are removed. The Windows and Linux clients in `clients/` are kept as they were and aren't Fennick's focus.
- **Memory** (`src/freefall/brain_memory.py`, `server/session.py`): remembers what you ask it to and your recent tasks in `~/.fennick/brain-memory.json` (only on your Mac, mode 0600). Follows the Memory switch in Settings. `FENNICK_MEMORY=0` turns it off.
- **Carry on** (`safety/gate.py`, `server/dispatch.py`): a task you started no longer asks before every ordinary click, scroll or keypress. It still asks before paying, sending, deleting, submitting, entering credentials, risky dialogs and quitting or closing apps. `FENNICK_CARRY_ON=0` brings back asking at every step.
- **Human checks** (`src/freefall/human_check.py`): Fennick never clicks a CAPTCHA or "I am human" box. It plays an alert three times, shows a notification and waits for you. `FENNICK_HUMAN_ALERT=0` turns the alert off.
- **Companion colour** (`app/Sources/FreefallClient/UI/Theme.swift`): `defaults write local.fennick.app buddyColor blue|green|orange|#hex`.
- **Intel speech** (`src/freefall/audio/local_speech.py`): on an Intel Mac without VNNI, the int8 speech models (Parakeet v3, Whisper Small, Whisper Turbo) are skipped because they invent text there. `FREEFALL_ALLOW_INT8_SPEECH=1` overrides.
- **Saving tokens** (`src/freefall/providers/tiered.py`, `providers/openrouter.py`, `brain/loop.py`, `brain_memory.py`, `server/session.py`): routine steps on a cheaper helper model (`FENNICK_HELPER_MODEL`, `off` to disable), OpenRouter prompt caching on the system prompt, `FENNICK_PROMPT_ELEMENTS` (default 70) elements per step, shorter memory notes. To remove it completely, `git revert` the commit "cheaper model for routine steps".
- **Fennick 360** (`src/freefall/brain/playbooks.py`, `brain/prompt.py`, `brain/loop.py`, `server/dispatch.py`, `tests/test_playbooks.py`): a built-in Insta360 Studio playbook and a stay-in-the-app rule when Private mode targets Studio. `scripts/fennick-360-mode.sh on|off` switches the mode.
- **Pin tools** (`scripts/dmg_brain.py`): understand `platform_machine` and `or` markers, for the Intel `cryptography` pin.
- **GitHub settings:** Freefall's CODEOWNERS file, Dependabot settings and scorecard workflow are removed, and CodeQL no longer runs weekly, since those belong to the Freefall project and would spend Actions minutes on a private copy. The release workflow stays but only runs when a version tag is pushed.

## Pulling in fixes from the original project

Add the original project once, then pull its changes:

```
cd ~/fennick
git remote add upstream https://github.com/walidboulanouar/freefall.git   # once
git pull upstream main
make app
```

If git says a file has a conflict, it is usually a line where Freefall changed some wording that Fennick renamed. Keep Fennick's name in that line.

## Adding a mode later

The plan is one Fennick app with modes, such as Fennick Photo or Fennick 360, each locked to one app with its own guide. None are built yet. When you add the first one, these are the places:

- `app/Sources/FreefallCore/Brand.swift`: list each mode (its name, the one app it works in, its guide text).
- Fennick already has the two pieces a mode needs. **Private mode: one app** locks Fennick to one app's windows (in Settings > Privacy), and **Notes for one app** gives instructions that apply only inside that app (also in Settings). A mode is mostly those two set together under one name.
- `src/freefall/brain/prompt.py`: where the assistant's instructions live, if a mode needs its own wording.

## Credit

Fennick is built on Freefall by the Freefall contributors, under the MIT License. See `NOTICE.md` and `LICENSE`.
