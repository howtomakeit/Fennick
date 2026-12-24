<p align="center">
  <img src="assets/fennick-icon.png" alt="Fennick, a fennec fox icon" width="128">
</p>

<h1 align="center">Fennick</h1>

<p align="center"><b>Say what you want done on your Mac. Fennick looks at the screen and does the clicking.</b></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B-black?logo=apple" alt="macOS 14 or later">
  <img src="https://img.shields.io/badge/Apple%20silicon-yes-informational" alt="Apple silicon">
  <img src="https://img.shields.io/badge/Intel%20Mac-yes-informational" alt="Intel Mac">
</p>

Fennick is a voice and screen helper for the Mac. You hold a key and talk (or type), and it reads what is on your screen, plans the steps with the AI model you pick, and moves the mouse and keyboard for you. It lives in the menu bar as a small fox.

Fennick is built on [Freefall](https://github.com/walidboulanouar/freefall), the open-source (MIT) Mac agent by the Freefall contributors. It keeps everything Freefall does and adds:

- **Intel Mac support.** Builds and runs on Intel Macs as well as Apple silicon.
- **Memory.** It remembers what you tell it ("remember that...", "from now on...", "I prefer...") and your recent tasks, across restarts. Kept only on your Mac.
- **Fewer interruptions.** A task you started carries on through ordinary clicks, scrolls and keypresses. It still stops and asks before paying, sending, deleting, submitting, signing in, or quitting an app.
- **A loud alert at "I am human" checks.** Fennick never touches a CAPTCHA. It plays an alert, shows a notification and waits for you.
- **A colour you choose** for the on-screen companion: baby blue, sage green, the original orange, or any colour.

## What you need

- A Mac with macOS 14 (Sonoma) or newer. Apple silicon (M1 or newer) or Intel.
- A key for an AI model that can read pictures, for example OpenAI, Anthropic, Google Gemini or OpenRouter. Or your own model server (see below). The built-in Demo model needs no key, to try it out.
- About 15 minutes for the first build.

## Install

Fennick is built from source on your own Mac. There is no signed download yet.

1. Open **Terminal** (Cmd+Space, type Terminal, press Return).
2. Install Apple's free developer tools, if you haven't before. You don't need the full Xcode app.
   ```
   xcode-select --install
   ```
   If you already have them but they are old, `make app` stops with a message about Swift 6. Remove and reinstall them:
   ```
   sudo rm -rf /Library/Developer/CommandLineTools && xcode-select --install
   ```
3. Install `uv`, the Python helper Fennick uses, then close Terminal and open it again:
   ```
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```
4. Get Fennick and build it:
   ```
   git clone https://github.com/howtomakeit/fennick.git ~/fennick
   cd ~/fennick
   make app
   make open
   ```
   The first build takes several minutes. It may ask for your Mac password once, to make a local signing key so Fennick keeps its permissions when you rebuild.
5. The first time, macOS may say it can't check the app. Open **System Settings > Privacy & Security**, scroll down and click **Open Anyway** next to Fennick.
6. Follow Fennick's setup screens. It asks for **Screen Recording**, **Accessibility** and **Microphone**, and for a model.

To keep it in Applications, drag `app/build/Fennick.app` there after building.

Something not working? Run `make doctor` in the Fennick folder. It checks permissions, keys and models and says how to fix each problem.

## Using it

- **Push to talk:** hold Control+Space (Control+Shift+Space if your Mac has more than one keyboard layout), say what you want, let go. For example: "open Safari and search for the weather in Providence".
- **Type instead:** click the fox in the menu bar and type.
- **Stop:** press Esc twice, or say "stop" or "Fennick, stop". Touching the mouse or keyboard pauses it.
- **Remember something:** "remember that my work email is in Outlook". **Forget:** "forget that" or "forget everything". Memory uses the Memory switch in Settings and is stored in `~/.fennick/brain-memory.json` on your Mac only.
- **Companion colour:** run one of these in Terminal, then quit and reopen Fennick.
  ```
  defaults write local.fennick.app buddyColor blue     # baby blue
  defaults write local.fennick.app buddyColor green    # sage green
  defaults write local.fennick.app buddyColor orange   # the original
  defaults write local.fennick.app buddyColor "#7EC8F2"
  ```

For advanced users, these brain settings (environment variables) turn the additions off: `FENNICK_CARRY_ON=0` (ask at every step), `FENNICK_MEMORY=0` (no memory), `FENNICK_HUMAN_ALERT=0` (no alert).

## Intel Macs

Freefall supports only Apple silicon. Fennick fixes the three things that stop it on an Intel Mac:

- **The build.** The `cryptography` package stopped shipping ready-made Intel builds at version 49. On an Intel Mac, Fennick installs 48.0.1, the last one that has one, and builds the brain on Python 3.13 (uv downloads it for you). Fennick only uses `cryptography` in the built-in updater, which is off, and in sign-in code for outside tools. The security fix that came after 48.0.1 is in a part (PKCS7 decryption) Fennick doesn't use.
- **Speech.** The Parakeet, Whisper Small and Whisper Turbo on-device speech models make up words on Intel CPUs (their 8-bit maths needs CPU instructions Intel MacBooks don't have). On an Intel Mac, Fennick skips them and uses Apple's on-device speech instead. For the best results, pick **Cloud** or **Canary 180M Flash** in Settings > Voice. Set `FREEFALL_ALLOW_INT8_SPEECH=1` to use them anyway.
- **Speed.** Everything else works the same. On-device speech is slower on Intel; cloud speech and typing are as fast as on any Mac.

`scripts/fennick-cloud-setup.sh` sets up a cloud-first profile for Intel Macs in one go: OpenAI for speech and planning, Background mode, and a reset of Fennick's permissions so macOS asks again. Save your OpenAI key in Fennick's Settings first. The script never reads or prints the key.

## Using your own model server

Fennick can talk to any server that speaks the OpenAI chat format, such as vLLM, Ollama or LM Studio, on your Mac or on a rented GPU. Put the address in `~/.config/freefall/config.toml`:

```toml
[base_urls]
ollama = "https://your-server.example.com/v1"
```

Then in **Settings > Models** pick **Local** and type the model name. A server that isn't on your Mac must use `https://`. The model has to understand pictures, because Fennick sends screenshots. A tunnel (for example SSH) that keeps the address at `http://127.0.0.1` is safer than a public address, since Fennick sends your screen to it.

## What leaves your Mac

Fennick sends screenshots and what you say only to the model and speech providers you pick. With a model on your own Mac, nothing leaves it. Keys are kept in your Mac's Keychain. Freefall's page [what leaves your computer](https://freefall.run/what-leaves-your-computer/) describes the same design in more detail.

## Planned

- **Modes:** one Fennick app with focused modes, each locked to one app with its own guide (for example a photo-editing mode). Not built yet.
- **Phone alerts:** an optional Telegram bot that tells you when Fennick needs you. Each person makes their own bot and pastes its token in Fennick's settings. Not built yet.

## Getting Freefall's updates

The Freefall project keeps improving. To pull its changes into your copy:

```
cd ~/fennick
git remote add upstream https://github.com/walidboulanouar/freefall.git   # once
git pull upstream main
make app
```

If git reports a conflict, it is usually a line where Freefall changed wording that Fennick renamed. Keep Fennick's name in that line.

## More

- [FENNICK.md](FENNICK.md): every change from Freefall, and where the code lives.
- [FREEFALL-README.md](FREEFALL-README.md): Freefall's original README, the full reference for models, voice, settings and the command line.

## Credit and license

Fennick is built on **Freefall** by the Freefall contributors, used under the MIT License. Huge thanks to them for making it open. Fennick is not made by or connected with the Freefall project. The license is in [LICENSE](LICENSE), and [NOTICE.md](NOTICE.md) says what Fennick changed.
