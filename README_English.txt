============================================================
QPhoneMirror - Phone Mirroring & Screen Recorder (Portable)
Version: V20261216-2
Mirror Android and iPhone to your PC, and record your screen in high quality.
Free, no ads, no watermark. Nothing to install on the phone.
(c) 2026 Studio0808 (https://begin0808.github.io/studio0808/)
GitHub: https://github.com/begin0808/QPhoneMirror
============================================================

[Getting Started]

1. Double-click QPhoneMirror.exe. Python is not required.
2. Change the language and color theme under "Theme & Language" in the lower-left corner.
   A language change applies after the app restarts.
3. Each feature needs a core the first time. Click "Download & Install" on its tab.
   To get newer cores later, click "Update" in the lower-left corner.
   If a download fails, the current core is kept.
4. When a new version of QPhoneMirror is out, click "Check for App Updates" in the
   lower-left corner, then "Update Now". It downloads, verifies and reopens by itself,
   and keeps your installed cores, settings and recordings (it also checks once a day).
   Updating from an older version by hand? Copy the bin and config folders from the
   old folder into the new one to keep your cores and settings.

------------------------------------------------------------
[Android Mirroring]
------------------------------------------------------------
- USB: turn on Developer options > USB debugging on the phone (see the User Guide tab
  for step-by-step instructions), connect a USB cable, then click "Start Mirroring".
  You can control the phone with your mouse and keyboard.
- Wi-Fi, two ways:
  - "USB → Wi-Fi": connect by USB once, click the button, then unplug the cable.
  - "Pair with Code" (Android 11 or later): no cable needed. Enter the pairing IP:port
    and the 6-digit code from the phone's Wireless debugging screen.
- Orientation: choose Rotate right 90° or Rotate left 90° to always mirror in landscape
  (recordings too). While mirroring, press Alt + Left / Right to rotate the picture,
  or Alt + R to switch the phone between portrait and landscape.
- Toolbox: Screenshot, record while mirroring, Send File / Install APK
  (files go to the phone's Download folder), and remote buttons
  (Back, Home, Recents, volume, Power).
- No USB debugging: click "Open Wireless Display" to use Windows Miracast,
  then choose Smart View or Screen Cast on the phone. This mode is view-only.
  On Samsung and other supported phones, "Open Phone Link" shows the phone
  in a normal window you can control with the mouse.
- Security tip: turn USB debugging off when you're not mirroring, choose "Always allow"
  only on your own PC, and turn off Wireless debugging on public Wi-Fi.

------------------------------------------------------------
[iPhone / iPad (AirPlay)]
------------------------------------------------------------
1. Connect the iPhone or iPad and the PC to the same Wi-Fi network.
2. On the "iPhone AirPlay" tab, click "Download & Install" the first time.
3. Click "Start AirPlay Receiver".
   The first time, if a "Bonjour Service Required" window appears, click Yes, then click Yes
   in User Account Control (administrator rights needed, one time only). If you click No,
   the receiver closes and the status shows that it's off.
4. Open Screen Mirroring on the iPhone or iPad:
   (1) Swipe down from the top-right corner (where the battery icon is) to open
       Control Center.
   (2) Tap the icon with two overlapping rectangles. That's Screen Mirroring.
   (3) Choose "uxplay-windows" from the list (or the name you set).
   (4) The first time, if Windows Firewall asks on the PC, click Allow.
   Screen Mirroring is in Control Center, not in the Settings app. If the icon
   isn't there, touch and hold an empty spot in Control Center (or tap + in the
   top-left corner) > Add a Control > search for Screen Mirroring.
   If the PC isn't in the list, make sure both are on the same Wi-Fi. School or
   work Wi-Fi sometimes blocks devices from finding each other; try home Wi-Fi
   or a phone hotspot instead.
   The iPhone can only be mirrored, not controlled with the PC's mouse. AirPlay
   only sends the picture and sound to the PC, so operate the iPhone itself
   (only Android phones can be controlled with the PC's mouse).
5. Landscape: turn off Rotation Lock on the iPhone and turn it sideways. Apps that
   support landscape switch automatically. Advanced: right-click the uxplay-windows
   tray icon > Edit UxPlay Arguments (Advanced). At the end of the same line, add a space
   and -r R or -r L (for example "-n uxplay-windows -nh -r R"), then restart the receiver to
   always rotate the picture 90 degrees. The device name can't contain spaces.
6. If it says the AirPlay core closed right after starting, the core settings usually have
   a mistake. QPhoneMirror fixes them and restarts the receiver automatically. If it still
   won't start, click Reset Core Settings on the AirPlay tab to restore the defaults (your
   current settings are backed up first).
   On PCs whose Windows user name isn't in English, QPhoneMirror turns off the core's
   Bluetooth discovery before starting, so the core doesn't close right away. The
   iPhone still finds the PC over Wi-Fi.

------------------------------------------------------------
[Screen Recorder]
------------------------------------------------------------
1. Open the "Screen Recorder" tab. Click "Download & Install" the first time to get FFmpeg.
2. Capture area: Full screen, a single Window, or Select Area.
3. Audio: system audio (off by default), microphone, or both mixed together.
   Choose quality, frame rate (30/60 FPS) and the save folder.
4. Click "Start Recording". When you're done, click "Stop & Save".
   Click "Pause" and "Resume" while recording; nothing is recorded while paused,
   and the parts are joined into one MP4 when you stop. A floating timer in the
   top-right corner shows the time and has Pause and Stop buttons; it doesn't
   show up in the recording. Turn on "Minimize this window when recording
   starts" to send QPhoneMirror to the taskbar.
5. Recording Netflix, Disney+ or similar services gives a black video with sound.
   These services use DRM, which blocks all screen recorders. This is expected.
