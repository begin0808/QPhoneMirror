# QPhoneMirror

[繁體中文](README.md) | **English**

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20(64--bit)-0078D6?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-1B825B?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/badge/Version-V20261217-C93B62?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)

**QPhoneMirror** is a **free, open-source, portable (no installation)** Windows app for mirroring Android phones and iPhones/iPads to your PC and for recording your PC screen in high quality.

- **Completely free, no ads, no watermark, nothing to install on the phone**
- **One-click core download**: on first use, each feature downloads its official open-source core (Scrcpy / UxPlay / FFmpeg) from GitHub; after that it works fully offline. You can later update each core with **Update** in the lower-left corner.
- **One-click app update**: when a new version is out, the lower-left button shows it. Click **Update Now** and QPhoneMirror downloads it, verifies the SHA-256, and reopens. Your installed cores, settings and recordings are kept, so there's no need to download the cores again.
- **English and Traditional Chinese interface**: follows your Windows display language on first launch; change it under **Theme & Language** in the lower-left corner (applies after a restart)
- **Three high-contrast themes, switchable instantly**: Sakura Mint, Forest Oat and Starry Night (all buttons and text meet WCAG contrast ≥ 4.5:1)

![QPhoneMirror theme showcase](assets/screenshots/en/07_themes_showcase.png)

---

## Features

### 1. Android mirroring (USB + Wi-Fi)
- **Plug and play over USB**: detects the phone automatically; control the phone with your PC mouse and keyboard, forward phone audio (Android 11+), and turn off the phone screen while mirroring to save power.
- **Orientation**: always rotate the mirrored picture 90 degrees right or left (recordings too). While mirroring, press `Alt + Left / Right` to rotate the picture, or `Alt + R` to switch the phone between portrait and landscape.
- **Two ways to go wireless**:
  - **USB to Wi-Fi**: connect once by USB, switch to wireless ADB with one click, then unplug.
  - **6-digit pairing code (Android 11+)**: pair over Wi-Fi without any cable.
- **Toolbox and virtual remote**: full-resolution PNG screenshots, MP4 recording while mirroring (closed gracefully so the file is always complete), batch file transfer to the phone's `Download` folder over USB or Wi-Fi with automatic `.apk` installation, and virtual keys (Back / Home / Recents / Volume / Power).
- **No-USB-debugging fallback**: one click opens Windows' built-in wireless display receiver (Miracast / Smart View, with help installing Wireless Display if it's missing) or Phone Link, which you can control with the mouse.

### 2. iPhone / iPad AirPlay
- **One-click portable receiver**: downloads a 64-bit portable AirPlay receiver for Windows from an open-source project. No need to download Apple Bonjour or iTunes separately. Manual `.zip` import is also supported.
- **Bonjour service on first start**: if the PC doesn't have the Bonjour service, the receiver shows a "Bonjour Service Required" window the first time it starts. Click Yes and allow administrator rights (one time only).
- **Simple to use**: start the receiver, then choose **Screen Mirroring** in Control Center on your iPhone or iPad to mirror both picture and sound. Nothing to install on the phone.
- **Landscape view**: turn off Rotation Lock on the iPhone and turn it sideways. Apps that support landscape (videos, slides, games) switch to landscape automatically.

**How to mirror an iPhone or iPad**

1. Connect the iPhone or iPad and the PC to the same Wi-Fi, then click **Start AirPlay Receiver** on the AirPlay tab in QPhoneMirror.
2. On the iPhone, swipe down from the top-right corner (where the battery icon is) to open **Control Center**.
3. Tap the icon with **two overlapping rectangles**. That's **Screen Mirroring**.
4. Choose **uxplay-windows** from the list (or the name you set).
5. The first time, if Windows Firewall asks on the PC, click **Allow**.

> Screen Mirroring is in **Control Center**, not in the Settings app. If the icon isn't there, touch and hold an empty spot in Control Center (or tap + in the top-left corner) → Add a Control → search for Screen Mirroring.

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
5. When a new version of QPhoneMirror is out, click **Check for App Updates** in the lower-left corner, then **Update Now** (it also checks automatically once a day). The cores don't need to be downloaded again.

> **File safety check**
> Every release on the [Releases page](https://github.com/begin0808/QPhoneMirror/releases) lists its SHA-256 checksum and a VirusTotal scan report.
> The latest version, V20261217, scanned **0 / 63** (no security vendor flagged it): [View the VirusTotal report](https://www.virustotal.com/gui/file/7b15c2d412523bfa4c883737e533d3c70a437bfecf33fd5728e508672a5f6446)

> **About the Windows Defender SmartScreen prompt**
> This personal open-source project does not use a commercial code-signing certificate, so the first launch of `QPhoneMirror.exe` may show a blue "Windows protected your PC" prompt.
> Click **More info → Run anyway**. The full source code is also public on GitHub for anyone to review.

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

### Q3: The AirPlay receiver stays "off", or my iPhone can't find the PC
- **Make sure you clicked Start AirPlay Receiver**: "off" is also the status before you click it.
- **Allow the Bonjour service install**: the first time, a "Bonjour Service Required" window appears. Click **Yes**, then **Yes** in User Account Control. If you click No, or the PC has no administrator rights, the receiver closes and the status goes back to "off". On school or work PCs, ask your IT staff to install it once. The Bonjour service line on the AirPlay tab shows whether it's installed.
- **Allow firewall access**: if Windows Firewall asks, allow access, and make sure the iPhone and the PC are on the same Wi-Fi network.
- **Can't find Screen Mirroring**: it's in the iPhone's **Control Center** (swipe down from the top-right corner), shown as two overlapping rectangles. It isn't in the Settings app. If the icon isn't there, touch and hold an empty spot in Control Center → Add a Control → search for Screen Mirroring.
- **The PC isn't in the list**: school or work Wi-Fi sometimes blocks devices from finding each other, even on the same network. Try home Wi-Fi, or connect both the PC and the iPhone to another phone's hotspot.
- **"The AirPlay core closed right after starting"**: this usually means the core settings have a mistake, such as a device name with a space or settings split across lines in the tray's "Edit UxPlay Arguments". V20261215-2 and later fix this automatically before starting the receiver. If it still won't start, click **Reset Core Settings** on the AirPlay tab to restore the defaults (your current settings are backed up first).
- **PCs whose Windows user name isn't in English**: when the Windows user folder path contains non-English characters, the AirPlay core's Bluetooth discovery makes the core close right after starting. V20261216 and later turn off Bluetooth discovery before starting the receiver. The iPhone still finds the PC over Wi-Fi, and mirroring isn't affected.

### Q4: Can I control the iPhone with the PC's mouse while mirroring?
- **No. The iPhone can only be mirrored, not controlled with the PC's mouse**: AirPlay is Apple's one-way mirroring. It only sends the picture and sound to the PC, with no way to send control back, and Apple doesn't let Windows PCs control an iPhone remotely. Operate the iPhone itself; the PC shows the same screen.
- **Android phones can**: Android mirroring talks to the phone over USB debugging, so you can use the PC's mouse and keyboard to operate the phone.
- **Want a mouse on the iPhone?** The iPhone can pair with a Bluetooth mouse directly. Turn on Settings > Accessibility > Touch > AssistiveTouch, then pair the mouse under Devices (the mouse connects to the iPhone, not through the PC).

### Q5: Does it work with tablets? What about Chromebooks?
- **Android tablets: yes.** They work like Android phones: turn on USB debugging to mirror, and you can operate the tablet with the PC's mouse and keyboard. Android 5.0 or later is required; mirroring with sound and wireless pairing need Android 11 or later. Tablets managed by a school often have Developer options locked, so ask the administrator to allow it.
- **iPad: yes.** It works like the iPhone: swipe down from the top-right corner to open Control Center, tap Screen Mirroring, and choose uxplay-windows. It can only be mirrored, not controlled with the PC's mouse.
- **Chromebook: no.** Chromebooks run ChromeOS, not Android. They don't have the USB debugging that Android phones can turn on, and they don't support AirPlay, so neither mirroring method works.

### Q6: How do I update to a new version? Do I need to download the cores again?
- **V20261215 and later**: click **Check for App Updates** in the lower-left corner, then **Update Now** when a new version is out. QPhoneMirror downloads it, verifies the SHA-256, replaces itself and reopens in about a minute. Only the app itself is replaced: `bin` (cores), `config` (settings) and `captures` (screenshots and recordings) are kept. If the update fails, the previous version is restored automatically.
- **Updating from an earlier version (one time only)**: download and extract the new version, then copy the `bin` and `config` folders from your old folder into the new one (`captures` too, if you like). Your cores and settings carry over.
- **When automatic update isn't possible**: if QPhoneMirror is in `Program Files`, on a write-protected USB drive, or the PC has restore protection, it can't replace its own files. Click **Download Page** and update manually as described above.

### Q7: Why do recordings of Netflix and other streaming services have sound but a black picture?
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
