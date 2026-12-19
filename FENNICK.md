# Fennick

Fennick is your own copy of [Freefall](https://github.com/walidboulanouar/freefall), the free (MIT) voice and screen helper for Mac, renamed and given its own icon. You talk or type, and it looks at your screen and does the clicking and typing for you.

It needs a Mac with Apple silicon (M1 or newer) and macOS 14 or newer.

## Build and open Fennick on your Mac

1. Open **Terminal** (press Cmd+Space, type Terminal, press Return).
2. Install Apple's free developer tools, if you haven't before:
   ```
   xcode-select --install
   ```
   A window pops up. Click **Install** and wait for it to finish. You do not need the full Xcode app.
3. Install Python's helper `uv` (one line, takes a few seconds):
   ```
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
   Then close Terminal and open it again.
4. Unzip `fennick.zip` (double-click it in Finder). Move the `fennick` folder somewhere it can stay, such as your home folder.
5. In Terminal, go into the folder and build:
   ```
   cd ~/fennick
   make app
   ```
   The first build takes several minutes. It may ask for your Mac password once, to make a signing key that lets Fennick keep its permissions when you rebuild.
6. Open it:
   ```
   make open
   ```
   Fennick appears as a fox icon in the menu bar at the top right of the screen.
7. The first time, macOS may say it can't check the app. Open **System Settings > Privacy & Security**, scroll down, and click **Open Anyway** next to Fennick.
8. Follow Fennick's setup screens. It asks for Screen Recording, Accessibility and Microphone, and for a model. One OpenRouter key covers most models. The Demo model works with no key, to try it out.

To put it in your Applications folder, drag `app/build/Fennick.app` there after building.

Something not working? Run `make doctor` in the same folder. It checks permissions, keys and models and says how to fix each problem in plain words.

## Using your own model server (for example vLLM on RunPod)

Fennick can talk to any server that speaks the OpenAI chat format, including vLLM, Ollama and LM Studio. Put the address in the brain's settings file, `~/.config/freefall/config.toml`:

```toml
[base_urls]
ollama = "https://YOUR-POD-ID-8000.proxy.runpod.net/v1"
```

Then in Fennick, open **Settings > Models**, pick **Local**, and type the model name your server runs. The address must start with `https://` for a server that is not on your own Mac. The model needs to understand pictures, since Fennick sends screenshots.

A RunPod proxy address is open to anyone who has it, and Fennick sends your screen there. The safer way is an SSH tunnel to the pod, so the address stays `http://127.0.0.1:8000/v1`. RunPod's "Connect" button shows the SSH command.

From the command line you can also use `vllm:<model>` with `[base_urls] vllm = "..."` (see "Use any model" in README.md).

## What was changed from Freefall

- The app is called **Fennick** everywhere you see it: the app name, menu bar, setup screens, settings, the permission prompts, and the assistant's own name in its instructions ("You are Fennick").
- Its own app identity (`local.fennick.app`) and its own folders (`~/Library/Application Support/Fennick`, `~/Library/Logs/Fennick`), so it never mixes with a real Freefall install. Keys you save in Fennick are kept in your Mac's Keychain under Fennick's name.
- A new fennec fox icon.
- The built-in updater is turned off (`Brand.builtInUpdates` in `app/Sources/FreefallCore/Brand.swift`). It checks Freefall's releases, which would offer Freefall builds, not Fennick.
- Internal code names (the `freefall` Python package, the `freefall` command, the `FreefallApp` code folders, the `FREEFALL_` settings and `~/.config/freefall`) stay as they were. That keeps the copy working and lets you pull in Freefall's future fixes.
- The Windows and Linux versions in `clients/` and the docs in `docs/` are left as Freefall's originals.

## Getting updates

Freefall's authors keep improving it. To pull their changes into Fennick:

```
cd ~/fennick
git remote add upstream https://github.com/walidboulanouar/freefall.git   # first time only
git pull upstream main
make app
```

If git says a file has a conflict, it is usually a line where Freefall changed some wording that Fennick renamed. Keep Fennick's name in that line.

## Adding a mode later

The plan is one Fennick app with modes, such as Fennick Photo or Fennick 360, each locked to one app with its own guide. None are built yet. When you add the first one, these are the places:

- `app/Sources/FreefallCore/Brand.swift`: list each mode (its name, the one app it works in, its guide text).
- Freefall already has the two pieces a mode needs. **Private mode: one app** locks Fennick to one app's windows (in Settings > Privacy), and **Notes for one app** gives instructions that apply only inside that app (also in Settings). A mode is mostly those two set together under one name.
- `src/freefall/brain/prompt.py`: where the assistant's instructions live, if a mode needs its own wording.

## Credit

Fennick is built on Freefall by the Freefall contributors, under the MIT License. See `NOTICE.md` and `LICENSE`.
