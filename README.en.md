# QPhoneMirror

[繁體中文](README.md) | **English**

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20(64--bit)-0078D6?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-1B825B?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/badge/Version-V20261213--5-C93B62?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)

**QPhoneMirror** is a **free, open-source, portable (no installation)** Windows app for mirroring Android phones and iPhones/iPads to your PC and for recording your PC screen in high quality.

- **Completely free, no ads, no watermark, nothing to install on the phone**
- **One-click core download**: on first use, each feature downloads its official open-source core (Scrcpy / UxPlay / FFmpeg) from GitHub; after that it works fully offline. You can later update each core with **Update** in the lower-left corner.
- **English and Traditional Chinese interface**: follows your Windows display language on first launch; change it under **Theme & Language** in the lower-left corner (applies after a restart)
- **Three high-contrast themes, switchable instantly**: Sakura Mint, Forest Oat and Starry Night (all buttons and text meet WCAG contrast ≥ 4.5:1)

![QPhoneMirror theme showcase](assets/screenshots/en/07_themes_showcase.png)

---

## Screenshots

| Android mirroring (USB + Wi-Fi) | Apple AirPlay (one-click core, no Bonjour needed) |
| :---: | :---: |
| ![Android mirroring](assets/screenshots/en/01_android_mirror.png) | ![Apple AirPlay](assets/screenshots/en/02_ios_airplay.png) |
| **PC screen recording (system audio + microphone)** | **Built-in 9-chapter user guide (copyable text)** |
| ![Screen recorder](assets/screenshots/en/03_screen_recorder.png) | ![User guide](assets/screenshots/en/04_user_guide.png) |

---

## Features

### 1. Android mirroring (USB + Wi-Fi)
- **Plug and play over USB**: detects the phone automatically; control the phone with your PC mouse and keyboard, forward phone audio (Android 11+), and turn off the phone screen while mirroring to save power.
- **Two ways to go wireless**:
  - **USB to Wi-Fi**: connect once by USB, switch to wireless ADB with one click, then unplug.
  - **6-digit pairing code (Android 11+)**: pair over Wi-Fi without any cable.
- **Toolbox and virtual remote**: full-resolution PNG screenshots, MP4 recording while mirroring (closed gracefully so the file is always complete), batch file transfer to the phone's `Download` folder over USB or Wi-Fi with automatic `.apk` installation, and virtual keys (Back / Home / Recents / Volume / Power).
- **No-USB-debugging fallback**: one click opens Windows' built-in wireless display receiver (Miracast / Smart View, with help installing Wireless Display if it's missing) or Phone Link, which you can control with the mouse.

### 2. iPhone / iPad AirPlay
- **One-click portable receiver**: downloads a 64-bit portable AirPlay receiver for Windows from an open-source project, with built-in mDNS, so Apple Bonjour or iTunes is not required. Manual `.zip` import is also supported.
- **Simple to use**: start the receiver, then choose **Screen Mirroring** in Control Center on your iPhone or iPad to mirror both picture and sound.

### 3. High-quality PC screen recording (works on its own, no phone required)
- **Three capture modes**:
  - **Full screen** (primary monitor only, so multi-monitor setups are not stretched)
  - **A specific app window** (pick any running app or the phone mirroring window; hardware-accelerated apps record normally, except DRM-protected streaming video such as Netflix)
  - **A region selected with the mouse** (multi-monitor aware, including monitors left of or above the primary one)
- **Two audio tracks, mixed without loss**: record **system audio** (WASAPI loopback, off by default) and/or a **microphone** narration track (headset mics supported). If a headset disconnects mid-recording, silence is filled in so the video is never cut short.
- **Pause/resume and a floating timer**: pause and resume at any time; paused time is left out of the video, and the parts are joined losslessly into one MP4 when you stop. A floating timer in the top-right corner shows the recording time with Pause and Stop buttons, and never appears in the recorded video. The main window can minimize itself when recording starts. (The timer also appears when recording while mirroring an Android phone.)
- **Accurate A/V sync**: the time FFmpeg captures the first frame is measured and each audio track is aligned to it automatically.
- **Data protection**: atomic output files; if audio muxing fails, the complete video-only recording is kept, and if paused parts can't be joined, each part is saved separately. If the app is force-closed while recording, the recording (with audio) is recovered automatically the next time it starts. Custom save folders are supported.
- **Black-screen hint**: if a recording turns out almost completely black (e.g. DRM-protected streaming video), the app explains why after you stop recording.

### 4. Built-in guide and log window
- A built-in 9-chapter user guide (including USB debugging security tips; text can be selected and copied), plus a separate **Log** window for checking connection details and troubleshooting.

---

## Getting started

### Users (portable build, no Python required)
1. Download the latest `QPhoneMirror_Vxxxxxxxx_Win64_Portable.zip` from the [Releases page](https://github.com/begin0808/QPhoneMirror/releases).
2. Extract it to any folder (for example `D:\Tools\QPhoneMirror`) and double-click `QPhoneMirror.exe`.
3. The first time you use each tab, click **Download & Install** at the top to set it up automatically.
4. To switch to the latest official core later, click **Update** in the lower-left corner and update each core individually; if a download fails, your current core is kept unchanged.

> **File safety check**
> Every release on the [Releases page](https://github.com/begin0808/QPhoneMirror/releases) lists its SHA-256 checksum and a VirusTotal scan report.
> The latest version, V20261213-5, scanned **0 / 65** (no security vendor flagged it): [View the VirusTotal report](https://www.virustotal.com/gui/file/e30ca44d28116152e9eda1fda55fcd4a484c1dfb4fc1b5fa2cf131bedb753371)

> **About the Windows Defender SmartScreen prompt**
> This personal open-source project does not use a commercial code-signing certificate, so the first launch of `QPhoneMirror.exe` may show a blue "Windows protected your PC" prompt.
> Click **More info → Run anyway**, or review the full source code and run or build it yourself using the steps below.

---

### Developers (run from source or build it yourself)

**Requirements**: Windows 10 / 11 (64-bit), Python 3.11 or later.

```powershell
# 1. Get the source code
git clone https://github.com/begin0808/QPhoneMirror.git
cd QPhoneMirror

# 2. Create a virtual environment and install dependencies (versions are pinned to tested releases)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 3. Run the app
python main.py

# 4. Build the portable .exe and release .zip (creates a clean .venv-build environment and a SHA-256 checksum)
python build_exe.py
```

---

## Project structure

```text
QPhoneMirror/
├── main.py                      # Entry point
├── build_exe.py                 # One-click PyInstaller build (clean venv, version stamping, .zip and SHA-256)
├── requirements.txt             # Python dependencies (pinned to tested versions)
├── README_使用說明.txt           # Offline plain-text guide shipped with the portable build (Chinese)
├── README_English.txt           # Offline plain-text guide shipped with the portable build (English)
├── config/
│   ├── i18n.py                  # Interface language detection and the tr() helper
│   ├── locale_en.py             # English UI strings and the English user guide
│   ├── settings.py              # Path resolution, save-folder fallback and atomic settings storage
│   └── themes.py                # The three high-contrast color themes
├── tools/
│   └── check_i18n.py            # Checks that every UI string has an English translation
├── core/
│   ├── binary_manager.py        # Scrcpy / UxPlay / FFmpeg detection, download, SHA-256 check, staged install, Zip Slip protection
│   ├── android_engine.py        # ADB devices, Wi-Fi pairing, Scrcpy mirroring, safe file transfer, graceful shutdown
│   ├── ios_engine.py            # UxPlay AirPlay receiver control (GUI / CLI modes)
│   ├── miracast_helper.py       # Opens Windows' built-in wireless display receiver
│   ├── screen_recorder.py       # FFmpeg gdigrab + WASAPI dual-track recording, A/V sync, muxing and crash recovery
│   └── window_finder.py         # Windows DWM window listing, multi-monitor bounds and WM_CLOSE helpers
└── ui/
    ├── app_window.py            # Main window, DPI-aware centering and safe background shutdown
    ├── icons.py                 # Full-color icons drawn with Pillow (4x supersampling)
    ├── components/
    │   ├── clean_option_menu.py # Drop-down menu with Microsoft JhengHei font and a solid arrow
    │   ├── core_update_dialog.py # Core update / reinstall dialog
    │   └── log_console.py       # Thread-safe, queue-based pop-up log window
    ├── tab_android.py           # Android mirroring tab
    ├── tab_ios.py               # Apple AirPlay tab
    ├── tab_recorder.py          # PC screen recording tab and multi-monitor region selector
    └── tab_guide.py             # 9-chapter copyable user guide tab
```

---

## FAQ and security notes

### Q1: Is it risky to turn on USB debugging? Why do banking or stock-trading apps warn me?
- **It does not open your phone to remote attackers**: turning on USB debugging alone does not let hackers in over the internet. Android uses key-based authorization: every new computer requires you to **unlock the phone and tap "Allow" yourself** before it can connect.
- **Why financial apps warn you**: banking and brokerage apps in Taiwan follow financial security guidelines and check whether USB debugging is on at startup, to guard against scam-guided operations and screen capture. The warning is a routine safeguard and **does not mean your phone is infected**.
- **Recommended habits**:
  1. **Turn it off after use**: switch USB debugging off when you are not mirroring to avoid these warnings, and turn it back on when you use QPhoneMirror (it takes seconds, needs no restart, and your computer's authorization is kept).
  2. **Away from home**: only choose "Always allow from this computer" on **your own computer**; charge with your own charger or power bank rather than unknown public USB ports; turn off wireless debugging on public Wi-Fi. If you have authorized someone else's computer, use **Revoke USB debugging authorizations** in Developer options.
  3. **No-USB-debugging alternative**: to simply show your screen, use **Open Wireless Display** (Smart View, view only) or **Open Phone Link** (normal window with mouse control, Samsung and other supported phones) at the bottom of the Android tab.

### Q2: Why can't the PC find my Android phone, or why does Wi-Fi fail to connect?
- **Not detected over USB**: make sure the cable supports data (not a charge-only cable), USB debugging is on, and you tapped "Allow" on the phone.
- **Wi-Fi fails**: make sure the phone and PC are on the same Wi-Fi network and Windows Firewall is not blocking QPhoneMirror.
- **Details**: click **View Log** in the lower-left corner to see full connection and error details.

### Q3: Why do recordings of Netflix and other streaming services have sound but a black picture?
- **This is expected, not a bug**: video on Netflix, Disney+, Apple TV+ and similar services is protected by DRM. Windows renders it through a protected video path, so every screen recorder (including OBS and Xbox Game Bar) captures a black picture.
- **All three capture modes behave the same**: full screen, app window and selected region all show black for protected video.
- **Everything else records normally**: regular web pages, slides, software tutorials, online meetings and the phone mirroring window are not affected.

---

## Acknowledgements and licenses

QPhoneMirror's source code and release builds **do not include any third-party core executables**. Each external tool is downloaded by the user, on request, directly from the official releases of the following open-source projects. Many thanks to all of them:

- **[Genymobile / scrcpy](https://github.com/Genymobile/scrcpy)**: Android mirroring and control (Apache-2.0 License)
- **[FDH2 / UxPlay](https://github.com/FDH2/UxPlay)** and **[leapbtw / uxplay-windows](https://github.com/leapbtw/uxplay-windows)**: Apple AirPlay receiver and its portable Windows build (GPL-3.0 License)
- **[FFmpeg](https://ffmpeg.org/)** / **[BtbN / FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)**: screen recording and audio muxing (GPL License)
- **[CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)**: modern Python desktop UI framework (MIT License)
- **[SoundCard](https://github.com/bastibe/SoundCard)**: Windows WASAPI system audio and microphone capture (BSD-3-Clause License)
- **Pillow / psutil / requests / numpy**: image drawing, process management and network downloads

QPhoneMirror's own source code is released under the **[MIT License](LICENSE)**.

---

## Author and contact

- **Studio**: [Studio0808 智造實驗室](https://begin0808.github.io/studio0808/)
- **Facebook**: [https://www.facebook.com/begin.li.1/](https://www.facebook.com/begin.li.1/)
- **Support**: [Buy me a coffee](https://buymeacoffee.com/studio0808)
- **Bug reports and suggestions**: please open a [GitHub Issue](https://github.com/begin0808/QPhoneMirror/issues). For connection or recording problems, click **View Log → Copy All** in the lower-left corner of the app and paste the log into your issue.
