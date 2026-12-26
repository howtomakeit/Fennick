<p align="center">
  <img src="assets/fennick-icon.png" alt="Fennick, a fennec fox icon" width="128">
</p>

<h1 align="center">Fennick</h1>

<p align="center"><b>A voice helper that works like a browser extension, but for your whole Mac.</b></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/macOS-14%2B-black?logo=apple" alt="macOS 14 or later">
  <img src="https://img.shields.io/badge/Apple%20silicon-yes-informational" alt="Apple silicon">
  <img src="https://img.shields.io/badge/Intel%20Mac-yes-informational" alt="Intel Mac">
</p>

Fennick lives in your menu bar as a small fox. Hold Control+Space and say what you want done, or type it. Fennick reads what is on your screen, works out the steps with the AI model you pick, and presses the buttons and types for you.

## How it works

A browser extension doesn't memorise every website. It reads each page's buttons, fields and links by their names and acts on them. Fennick does the same for every app on your Mac, using the labels macOS already keeps for each control (the Accessibility tree).

| A browser extension | Fennick on your Mac |
|---|---|
| A background script that is always running | A menu bar helper, ready on Control+Space |
| A content script that reads each page's buttons and fields | A reader that lists each app's buttons, fields and menus by name |
| Clicks an element by its name | Presses a control by its name, with the mouse as a fallback |
| Asks for permission once | Asks once for Screen Recording, Accessibility and the microphone |

A request goes through five steps:

1. **Ears:** your voice becomes text.
2. **Fast path:** simple commands such as "open Google Chrome", "scroll down" or "new tab" run at once, with no AI call.
3. **Eyes:** Fennick lists the named controls of the app in front, and takes a screenshot to see the rest.
4. **Brain:** the model gets your words and that list, and answers with steps that name the control, such as press "Search", type "weather", press Return.
5. **Hands and check:** Fennick does each step, looks again, and carries on until the task is done.

### Why it works

- **Labels before pixels.** Pressing a control by its name is faster and more reliable than guessing where to click on a picture.
- **Simple things skip the AI.** Everyday commands run on the fast path straight away.
- **The heavy lifting can happen in the cloud.** Speech and planning can run on a cloud provider, so an older Intel chip is never the bottleneck.
- **It checks its own work.** After each step it looks at the screen again before going on.
- **It remembers.** It keeps what you ask it to remember, and your recent tasks, on your Mac.

## What it can do

- **Control any app** you can use with a mouse and keyboard: open apps, fill in forms, search, move through menus.
- **Remember** what you tell it ("remember that my work mail is in Outlook", "from now on use Safari") across restarts. Say "forget that" or "forget everything" to clear it.
- **Keep going** through ordinary clicks and scrolls without asking at every step.
- **Ask first** before anything risky: paying, sending, deleting, submitting, signing in, and quitting or closing apps.
- **Wait for you at "I am human" checks.** Fennick never touches a CAPTCHA. It plays an alert, shows a notification and waits.
- **Run on Intel Macs** as well as Apple silicon.
- **Fennick 360:** a mode that locks Fennick to Insta360 Studio and already knows its layout and steps (import, Auto Frame, preset exports).
- **Use the model you pick:** OpenRouter, OpenAI, Anthropic or Google Gemini with your own key, or your own model server. The Demo model needs no key, to try it out.
- **Look how you like:** make the on-screen companion baby blue, sage green, orange or any colour.

## What you need

- A Mac with macOS 14 (Sonoma) or newer, on Apple silicon (M1 or newer) or Intel.
- Two API keys: **OpenRouter** for the thinking and **OpenAI** for speech. (Any one supported provider works too, or your own model server.)
- About 15 minutes for the first build.

## Keys and cost

Fennick runs on pay-as-you-go API keys, so you pay only for what you use.

| Key | What it does | Where it goes in Fennick |
|---|---|---|
| **OpenRouter** ([openrouter.ai](https://openrouter.ai)) | The brain: plans each step. One key reaches models from many companies. | Settings > Models: pick OpenRouter, paste the key, pick a model |
| **OpenAI** ([platform.openai.com](https://platform.openai.com)) | The ears: turns your voice into text | Settings > Models: pick OpenAI and paste the key, then Settings > Voice: pick Cloud |

Keys are kept in your Mac's Keychain.

**What it costs:** in my own use, a typical request costs a fraction of a cent. It depends on the model you pick and how many steps a task takes, so check your providers' usage pages for the real numbers.

**Tip: put a spending limit on each key.** I always do, so a runaway task can't run up a bill.

- **OpenRouter:** give the key a credit limit. OpenRouter limits can reset daily, weekly or monthly, so a daily cap works.
- **OpenAI:** limits are monthly. On the API keys page, edit the key, and under Monthly spend limit pick **Set hard limit**. You can also set one for the whole project in Settings > Limits, with **Enforce a hard limit** turned on.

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
   git clone https://github.com/howtomakeit/Fennick.git ~/fennick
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

- **Push to talk:** hold Control+Space (Control+Shift+Space if your Mac has more than one keyboard layout), say what you want, let go.
- **Type instead:** click the fox in the menu bar and type.
- **Stop:** press Esc twice, or say "stop" or "Fennick, stop". Touching the mouse or keyboard pauses it.
- **Memory:** uses the Memory switch in Settings, and is stored in `~/.fennick/brain-memory.json` on your Mac only.
- **Companion colour:** run one of these in Terminal, then quit and reopen Fennick.
  ```
  defaults write local.fennick.app buddyColor blue     # baby blue
  defaults write local.fennick.app buddyColor green    # sage green
  defaults write local.fennick.app buddyColor orange   # orange
  defaults write local.fennick.app buddyColor "#7EC8F2"
  ```

## Intel Macs

Fennick is tuned for Intel Macs as well as Apple silicon:

- **It builds.** On an Intel Mac it uses the last version of the `cryptography` package with a ready-made Intel build (48.0.1), and builds the brain on Python 3.13, which uv downloads for you. Fennick only uses that package in sign-in code for outside tools and in the updater, which is off.
- **Speech stays accurate.** Some on-device speech models make up words on Intel CPUs, so Fennick skips them there and uses Apple's on-device speech instead. For the best results, pick **Cloud** or **Canary 180M Flash** in Settings > Voice. Set `FREEFALL_ALLOW_INT8_SPEECH=1` to use them anyway.
- **Cloud-first setup in one step.** `scripts/fennick-cloud-setup.sh` sets OpenAI for speech and planning, Background mode, and resets Fennick's permissions so macOS asks again. Save your OpenAI key in Fennick's Settings first. The script never reads or prints the key.

## Fennick 360 (Insta360 Studio mode)

Fennick 360 locks Fennick to Insta360 Studio. In this mode Fennick only sees and acts in Studio, and it already knows where things are and the usual steps: importing, Auto Frame, exporting with presets, checking exports, timelapse and archiving originals. If a task needs another app, it says so.

```
bash scripts/fennick-360-mode.sh on     # Fennick works only in Insta360 Studio
bash scripts/fennick-360-mode.sh off    # back to the whole screen
```

Heavy stitching and batch exports through Insta360's own SDK are planned for a Linux GPU server. That part isn't built yet, and the SDK comes through Insta360's application page.

## Saving tokens

Fennick is set up to keep each request cheap:

- **Routine steps use a cheaper model.** Easy steps run on Claude Haiku 5.5 through OpenRouter. A task moves to the model you picked as soon as a step fails, gets refused, or the task passes 5 steps. Keep your main model picked in Settings > Models.
- **The rules sent every step are cached** by OpenRouter, so that part costs much less on repeat steps.
- **Each step sends the 70 most useful screen elements** instead of up to 150, with shorter memory and recent-task notes.
- **Waiting at an "I am human" check** looks at the screen less often.

To change it, set these brain settings (environment variables): `FENNICK_HELPER_MODEL=off` always uses your picked model, and `FENNICK_PROMPT_ELEMENTS=150` sends the full element list again.

## Using your own model server

Fennick can talk to any server that speaks the OpenAI chat format, such as vLLM, Ollama or LM Studio, on your Mac or on a rented GPU. Put the address in `~/.config/freefall/config.toml` (the settings folder keeps its original name):

```toml
[base_urls]
ollama = "https://your-server.example.com/v1"
```

Then in **Settings > Models** pick **Local** and type the model name. A server that isn't on your Mac must use `https://`. The model has to understand pictures, because Fennick sends screenshots. A tunnel (for example SSH) that keeps the address at `http://127.0.0.1` is safer than a public address, since Fennick sends your screen to it.

## Safety and privacy

- Screenshots and what you say go only to the model and speech providers you pick. With a model on your own Mac, nothing leaves it.
- Password fields are never read, and are blacked out in screenshots.
- Keys are kept in your Mac's Keychain.
- Esc twice stops everything, and touching the mouse or keyboard pauses it.
- More detail is in [SECURITY.md](SECURITY.md).

For advanced users, these brain settings (environment variables) turn Fennick's newer behaviour off: `FENNICK_CARRY_ON=0` (ask at every step), `FENNICK_MEMORY=0` (no memory), `FENNICK_HUMAN_ALERT=0` (no alert), `FENNICK_HELPER_MODEL=off` (no cheaper model for routine steps).

## Coming later

- **More modes:** like Fennick 360, each locked to one app with its own guide, such as a photo-editing mode.
- **Phone alerts:** an optional Telegram bot that tells you when Fennick needs you. Each person makes their own bot and pastes its token in Fennick's settings.

## For developers

[DEVELOPING.md](DEVELOPING.md) explains where the code lives, what changed from the original project and how to pull in its updates.

## Credit and license

Fennick is open source under the MIT License ([LICENSE](LICENSE)). It started from the open-source Freefall project by the Freefall contributors, also under the MIT License; [NOTICE.md](NOTICE.md) has the details. Fennick is its own project and is not made by or connected with Freefall.

Made by James · [Instagram @unorthodoxadhd](https://www.instagram.com/unorthodoxadhd/)
