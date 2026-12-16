"""英文介面對照表：鍵為程式碼中的繁體中文原文，值為英文介面文字。

撰寫原則：使用軟體常見的英文用語（Scan、Connect、Start Mirroring…），說明文字簡短易懂，不逐字直譯。
新增或修改 tr() 文字後，請執行 python tools/check_i18n.py 確認對照完整、佔位符一致。
"""

EN: dict[str, str] = {
    # ── 主視窗、側邊欄、主題 ──
    "跨平台手機投影工具": "Phone Mirroring & Screen Recorder",
    "安卓手機投影": "Android Mirroring",
    "蘋果 AirPlay": "iPhone AirPlay",
    "電腦螢幕錄影": "Screen Recorder",
    "操作說明": "User Guide",
    "主題與語言": "Theme & Language",
    "櫻花薄荷・可愛清新": "Sakura Mint",
    "森林燕麥・北歐清新": "Forest Oat",
    "星空軟糖・柔和夜色": "Starry Night",
    "投影核心狀態": "Core Status",
    "Android：檢測中...": "Android: checking...",
    "iPhone：檢測中...": "iPhone: checking...",
    "螢幕錄影：檢測中...": "Recorder: checking...",
    "Android：已就緒": "Android: Ready",
    "Android：待下載": "Android: Not installed",
    "iPhone：已就緒": "iPhone: Ready",
    "iPhone：待下載": "iPhone: Not installed",
    "螢幕錄影：已就緒": "Recorder: Ready",
    "螢幕錄影：待下載": "Recorder: Not installed",
    "重新檢測": "Recheck",
    "更新核心": "Update",
    "檢視執行紀錄": "View Log",
    "、": ", ",
    " 等 {count} 個檔案": " ({count} files in total)",
    "已救回上次程式未正常結束時的錄影：{names}（可按「開啟錄影資料夾」查看，影片最後約 2 秒可能遺失）。": (
        "Recovered recordings from the last session: {names}. "
        "Click Open Folder to view them (the last ~2 seconds may be missing)."
    ),
    "程式正在結束中，無法更新核心。": "QPhoneMirror is closing. Cores can't be updated now.",
    "安卓投影正在進行中，請先按下「停止投影」再更新 Android 核心。": (
        "Android mirroring is running. Click Stop before updating the Android core."
    ),
    "AirPlay 接收器正在執行中，請先按下「停止接收」再更新 AirPlay 核心。": (
        "The AirPlay receiver is running. Click Stop before updating the AirPlay core."
    ),
    "電腦螢幕錄影正在進行或封裝中，請等待完成後再更新 FFmpeg 核心。": (
        "A recording is in progress or being saved. Wait for it to finish before updating FFmpeg."
    ),
    "正在錄製或封裝電腦螢幕影片": "Recording in progress",
    "目前正在錄製或合成電腦螢幕影片，關閉前將自動安全完成 MP4 儲存。\n確定要結束並關閉程式嗎？": (
        "A screen recording is in progress or being saved. It will be saved before closing.\nClose QPhoneMirror?"
    ),
    "正在安全儲存與結束，請稍候...": "Saving and closing...",
    "正在安全封裝錄影與結束背景連線，完成後將自動關閉視窗，請稍候...\n（長時間錄影的影音合成可能需要數分鐘，請勿強制結束程式）": (
        "Saving recordings and closing connections. The window will close automatically.\n"
        "(Merging a long recording can take a few minutes. Please don't force quit.)"
    ),
    # ── 執行紀錄視窗 ──
    "執行紀錄": "Log",
    "執行紀錄（供檢視連線狀態與錯誤排查）": "Log (connection status and troubleshooting)",
    "複製全部": "Copy All",
    "清空": "Clear",
    "關閉視窗": "Close",
    "QPhoneMirror 已就緒，請從左側選擇投影功能。": "QPhoneMirror is ready. Choose a feature on the left.",
    # ── 更新核心對話框 ──
    "更新或重新安裝核心": "Update or Reinstall Cores",
    "會從官方發布庫下載最新版，驗證完整後才替換舊版；下載失敗時原本的核心保持不變。": (
        "Downloads the latest official release and replaces the old version only after it's verified. "
        "If anything fails, your current core is kept."
    ),
    "安卓投影核心（Scrcpy + ADB）": "Android core (scrcpy + ADB)",
    "安卓手機投影、截圖、傳檔與無線連線": "Android mirroring, screenshots, file transfer and Wi-Fi",
    "蘋果 AirPlay 核心（UxPlay 攜帶版）": "AirPlay core (UxPlay portable)",
    "iPhone / iPad 螢幕鏡像輸出": "iPhone / iPad screen mirroring",
    "電腦螢幕錄影核心（FFmpeg）": "Recording core (FFmpeg)",
    "電腦螢幕錄影與影音合成": "Screen recording and audio merging",
    "｜": " | ",
    "尚未安裝": "Not installed",
    "已安裝：{path}": "Installed: {path}",
    "使用系統既有版本：{path}": "Using system copy: {path}",
    "重新下載更新": "Update",
    "下載安裝": "Install",
    "下載安裝中...": "Installing...",
    "分頁內的一鍵下載正在進行中，請等待完成。": "A download is already running in that tab. Please wait.",
    "正在準備下載...": "Preparing download...",
    "下載安裝發生未預期的錯誤。": "Unexpected error during installation.",
    "下載安裝失敗：{error}": "Installation failed: {error}",
    "下載安裝發生異常。": "Something went wrong during installation.",
    "安裝完成！": "Installed.",
    "一鍵下載並安裝核心": "Download & Install",
    # ── 安卓分頁 ──
    "支援各品牌 Android 手機與平板，手機不須額外安裝程式，並可直接用電腦滑鼠與鍵盤操作手機。": (
        "Mirror and control any Android phone or tablet with your mouse and keyboard. Nothing to install on the phone."
    ),
    "首次使用：尚未安裝 Android 投影核心（Scrcpy + ADB）": "Setup: Android core (scrcpy + ADB) not installed",
    "按下右側按鈕，將自動從 GitHub 官方下載並解壓縮至 bin/scrcpy 資料夾，全程約需 10 秒。": (
        "Downloads the official release from GitHub to bin/scrcpy. Takes about 10 seconds."
    ),
    "步驟 1：選擇或連接安卓手機": "Step 1: Connect a device",
    "自動感應手機連線": "Auto-detect",
    "準備就緒！請接上 USB 傳輸線，或使用下方 Wi-Fi 無線連線。": "Ready. Connect your phone via USB, or use Wi-Fi below.",
    "（尚未偵測到手機）": "(No device found)",
    "掃描手機": "Scan",
    "插線轉無線": "USB → Wi-Fi",
    "Wi-Fi 重連：": "Wi-Fi:",
    "輸入手機 IP 或 IP:連接埠（如 192.168.1.105）": "Phone IP or IP:port (e.g. 192.168.1.105)",
    "連線 Wi-Fi": "Connect",
    "中斷無線": "Disconnect",
    "免插線配對碼設定": "Pair with Code",
    "收合配對碼設定": "Hide Pairing",
    "免插線無線配對（Android 11 以上）：請於手機「開發人員選項 → 無線偵錯 → 使用配對碼配對裝置」取得資訊": (
        "Wireless pairing (Android 11+): on the phone, go to Developer options → Wireless debugging → "
        "Pair device with pairing code."
    ),
    "配對 IP 與連接埠（如 192.168.1.105:38123）": "Pairing IP:port (e.g. 192.168.1.105:38123)",
    "6 位數配對碼": "6-digit code",
    "執行配對": "Pair",
    "配對中...": "Pairing...",
    "步驟 2：畫質與實用設定": "Step 2: Video & options",
    "畫面解析度": "Resolution",
    "1080p 流暢（推薦）": "1080p (recommended)",
    "原始超清畫質": "Original",
    "720p 輕量": "720p (light)",
    "更新率 (FPS)": "Frame rate (FPS)",
    "畫質清晰度": "Bitrate",
    "8M 標準清晰": "8 Mbps (standard)",
    "16M 極致畫質": "16 Mbps (high)",
    "4M 輕量流暢": "4 Mbps (light)",
    "投影時關閉手機螢幕（省電推薦）": "Turn off phone screen (saves battery)",
    "同步手機聲音到電腦喇叭": "Play phone audio on PC",
    "投影時保持手機不休眠": "Keep phone awake",
    "投影視窗永遠保持在最上層": "Keep window on top",
    "投影時同步錄製 MP4 影片（儲存至 captures 資料夾）": "Record to MP4 while mirroring (saved to captures)",
    "畫面方向": "Orientation",
    "自動（跟隨手機）": "Auto (follow phone)",
    "向右轉 90°": "Rotate right 90°",
    "向左轉 90°": "Rotate left 90°",
    "上下顛倒 180°": "Upside down 180°",
    "提示：畫面方向在下次開始投影時套用。投影中也可在投影視窗按 Alt + ← / → 臨時旋轉畫面，按 Alt + R 讓手機切換直向／橫向（需 App 支援）。":
        "Tip: Orientation applies the next time you start mirroring. While mirroring, press Alt + Left / Right in the "
        "mirror window to rotate the picture, or Alt + R to switch the phone between portrait and landscape (if the app supports it).",
    "畫面方向：投影畫面將固定旋轉 {deg} 度（同步錄影也會套用）。": "Orientation: the picture will be rotated {deg} degrees (recordings too).",
    "目前的安卓投影核心版本較舊，不支援部分設定（例如「畫面方向」）。請按左下角「更新核心」更新安卓核心，或把畫面方向改回「自動」。（{line}）":
        "Your Android core is too old for some settings (such as Orientation). Click Update in the lower-left "
        "corner to update it, or set Orientation back to Auto. ({line})",
    "開始投影（支援電腦滑鼠與鍵盤操作）": "Start Mirroring",
    "停止投影": "Stop",
    "停止中...": "Stopping...",
    "手機快捷工具箱與虛擬遙控（有線與 Wi-Fi 無線連線皆通用）": "Tools & Remote (USB and Wi-Fi)",
    "手機畫面截圖": "Screenshot",
    "截圖中...": "Capturing...",
    "傳送檔案 / 安裝 APK": "Send File / Install APK",
    "傳輸中...": "Sending...",
    "開啟截圖錄影資料夾": "Open Captures Folder",
    "返回": "Back",
    "主畫面": "Home",
    "多工切換": "Recents",
    "音量 -": "Vol -",
    "音量 +": "Vol +",
    "螢幕開關": "Power",
    "免開啟 USB 偵錯：Smart View 或手機連結": "No USB debugging: Smart View or Phone Link",
    "不想開啟開發人員選項時可用。Smart View 只能觀看，通常為全螢幕；手機連結為一般視窗，可用滑鼠操作（三星等支援機型）。": (
        "For when you'd rather not turn on developer options. Smart View is view-only and usually full screen; "
        "Phone Link opens a normal window you can control with the mouse (Samsung and other supported phones)."
    ),
    "開啟手機連結": "Open Phone Link",
    # ── 錄影計時視窗與按鈕狀態 ──
    "手機錄影": "Phone",
    "螢幕錄影": "Screen",
    "錄影中": "Recording",
    "儲存中…": "Saving…",
    "已儲存完成": "Saved",
    "儲存失敗": "Save failed",
    "錄影可能不完整": "May be incomplete",
    "錄影中斷，已保留影片": "Interrupted, video kept",
    "錄影意外中止": "Stopped unexpectedly",
    "停止": "Stop",
    "開啟資料夾": "Open Folder",
    "投影中…": "Mirroring…",
    "停止投影（{time}）": "Stop ({time})",
    "停止並儲存 MP4（{time}）": "Stop & Save ({time})",
    "準備錄影...": "Starting...",
    "QPhoneMirror 錄影計時": "QPhoneMirror Recording Timer",
    "暫停": "Pause",
    "繼續": "Resume",
    "已暫停": "Paused",
    "錄影已暫停": "Recording paused",
    "正在暫停錄影...": "Pausing...",
    "正在繼續錄影...": "Resuming...",
    "暫停錄影發生錯誤：{error}": "Could not pause: {error}",
    "錄影已暫停，按下「繼續」接續錄影。": "Recording paused. Click Resume to continue.",
    "目前無法暫停錄影。": "Can't pause right now.",
    "目前無法繼續錄影。": "Can't resume right now.",
    "已繼續錄影。": "Recording resumed.",
    "繼續錄影失敗：{error}": "Could not resume: {error}",
    "錄影工作階段已結束": "The recording has already ended",
    "正在接合 {count} 段錄影...": "Joining {count} recorded parts...",
    "無法接合各段錄影": "Could not join the recorded parts",
    "_第{n}段": "_part{n}",
    "各段錄影無法接合，已分別儲存為 {count} 個檔案：{name} 等。": (
        "The parts could not be joined, so they were saved as {count} separate files: {name} and others."
    ),
    "錄影已暫停（{time}）— 按下「繼續」接續錄影，或按下「停止並儲存 MP4」完成存檔": (
        "Paused at {time}. Click Resume to continue, or Stop & Save to finish."
    ),
    "開啟無線投影接收": "Open Wireless Display",
    "正在進行免插線無線配對（{target}）...": "Pairing with {target}...",
    "無線配對發生未知錯誤。": "Unknown pairing error.",
    "掃描中...": "Scanning...",
    "正在搜尋已連接的安卓手機，請稍候...": "Looking for connected Android devices...",
    "掃描失敗：{error}": "Scan failed: {error}",
    "尚未偵測到手機，請確認 USB 線已插穩且已開啟「USB 偵錯」（可點選左側「操作說明」檢視步驟）。": (
        "No device found. Check the USB cable and make sure USB debugging is on (see the User Guide)."
    ),
    "已偵測到 {name}（共 {count} 台裝置），按下下方「開始投影」即可同步畫面。": (
        "Found {name}, {count} device(s) in total. Click Start Mirroring below."
    ),
    "已偵測到手機，請在手機畫面上勾選「一律允許」並點選「允許 USB 偵錯」，再重新掃描。": (
        'Device found. On the phone, check "Always allow", tap "Allow USB debugging", then scan again.'
    ),
    "偵測到裝置但連線狀態異常，請重新插拔傳輸線。": "Device found but not responding. Reconnect the USB cable.",
    "尚未連接安卓手機，請先接上 USB 線或連線 Wi-Fi 後再執行「{action}」。": (
        'No device connected. Connect via USB or Wi-Fi before using "{action}".'
    ),
    "手機目前尚未就緒（{state}），請確認手機已點選「允許 USB 偵錯」。": (
        'Device not ready ({state}). Make sure you tapped "Allow USB debugging" on the phone.'
    ),
    "請先接上 USB 線並按下「掃描手機」，即可一鍵切換為無線連線。": "Connect via USB and click Scan first, then switch to Wi-Fi.",
    "正在將 {name} 切換為 Wi-Fi 無線連線，請稍候...": "Switching {name} to Wi-Fi...",
    "切換無線模式發生異常。": "Something went wrong switching to Wi-Fi.",
    "正在無線連線至 {target} ...": "Connecting to {target}...",
    "無線連線發生異常。": "Something went wrong connecting over Wi-Fi.",
    "中斷無線連線完成。": "Wi-Fi disconnected.",
    "中斷無線連線失敗：{error}": "Disconnect failed: {error}",
    "正在擷取手機畫面，請稍候...": "Taking a screenshot...",
    "截圖失敗。": "Screenshot failed.",
    "選擇要傳送至手機的檔案或 APK 安裝檔（可多選）": "Choose files or APKs to send to the phone",
    "所有檔案": "All files",
    "Android 安裝檔": "Android packages",
    "正在傳送 {count} 個檔案至手機，請稍候...": "Sending {count} file(s) to the phone...",
    "傳檔失敗。": "File transfer failed.",
    "傳檔失敗：{error}": "File transfer failed: {error}",
    "虛擬遙控：{key}": "Remote key: {key}",
    "傳送按鍵失敗：{error}": "Failed to send key: {error}",
    "正在自動掃描並準備啟動投影...": "Scanning for devices before mirroring...",
    "投影視窗已關閉，隨時可再次按下「開始投影」。": "Mirroring window closed. Click Start Mirroring to start again.",
    "正在安全關閉投影視窗並完成存檔，請稍候...": "Closing the mirroring window and saving...",
    "已安全停止所有安卓投影視窗。": "All Android mirroring windows stopped.",
    # ── 安卓引擎 ──
    "已就緒": "Ready",
    "請在手機點選允許": "Allow on phone",
    "Android 手機 ({serial})": "Android device ({serial})",
    "ADB 指令逾時，請確認手機連線是否正常。": "ADB command timed out. Check the phone connection.",
    "無法啟動 ADB 掃描服務。": "Couldn't start the ADB server.",
    "找不到 adb.exe，請先安裝 Android 核心元件。": "adb.exe not found. Install the Android core first.",
    "此手機已在無線連線模式 ({serial})。": "Already connected over Wi-Fi ({serial}).",
    "讀取不到手機的 Wi-Fi IP，請確認手機與電腦連接同一個 Wi-Fi 網路。": (
        "Couldn't read the phone's Wi-Fi IP. Make sure the phone and PC are on the same Wi-Fi network."
    ),
    "切換無線模式失敗：{error}": "Failed to switch to Wi-Fi: {error}",
    "無線切換成功 ({target})！現在可以拔除 USB 線並進行無線投影。": (
        "Switched to Wi-Fi ({target}). You can unplug the USB cable now."
    ),
    "請輸入完整的配對 IP 與連接埠（例如 192.168.1.105:38123）。": "Enter the pairing IP and port (e.g. 192.168.1.105:38123).",
    "配對 IP 或連接埠格式不正確，請確認格式為「IPv4:連接埠」（例如 192.168.1.105:38123）。": (
        "Invalid pairing address. Use IPv4:port (e.g. 192.168.1.105:38123)."
    ),
    "配對碼須為 6 位數字，請確認手機「使用配對碼配對裝置」畫面上的數字。": (
        'The pairing code must be the 6 digits shown under "Pair device with pairing code".'
    ),
    "無線配對成功（{target}）！\n請接著在上方「Wi-Fi 重連」欄位輸入手機「無線偵錯」主畫面的 IP:連接埠，再按下「連線 Wi-Fi」即可開始投影。": (
        "Paired with {target}.\nNow enter the IP:port shown on the phone's Wireless debugging screen "
        "in the Wi-Fi field above, then click Connect."
    ),
    "無線配對失敗：{error}": "Pairing failed: {error}",
    "投影異常結束（狀態碼 {code}），請按左下角「檢視執行紀錄」查看原因。": (
        "Mirroring stopped unexpectedly (code {code}). Click View Log in the lower-left corner to see why."
    ),
    "錄影已儲存：{name}（轉換為標準 MP4 時發生問題：{error}，影片仍可播放）": (
        "Recording saved: {name} (converting it to a standard MP4 failed: {error}, but the video still plays)."
    ),
    "請確認手機與電腦在同一個 Wi-Fi，且配對碼尚未過期。": (
        "Make sure both devices are on the same Wi-Fi and the code hasn't expired."
    ),
    "請先輸入手機的 Wi-Fi IP 位址。": "Enter the phone's Wi-Fi IP address first.",
    "已成功無線連上手機 {target}。": "Connected to {target} over Wi-Fi.",
    "無法連線至 {target}（手機尚未開啟無線連線埠）。\n提示：可先插線按下「插線轉無線」，或使用下方「免插線配對碼設定」完成無線配對。": (
        "Couldn't connect to {target} (wireless debugging port not open).\n"
        "Tip: plug in USB and click USB → Wi-Fi, or use Pair with Code below."
    ),
    "連線 {target} 逾時，請確認手機和電腦連接在同一個 Wi-Fi。": (
        "Connection to {target} timed out. Make sure the phone and PC are on the same Wi-Fi."
    ),
    "無線連線失敗：{error}": "Wi-Fi connection failed: {error}",
    "已中斷無線連線：{detail}": "Disconnected: {detail}",
    "中斷失敗：{error}": "Disconnect failed: {error}",
    "截圖失敗：{error}": "Screenshot failed: {error}",
    "無法取得手機畫面資料。": "No image data received from the phone.",
    "截圖資料格式異常，請確認手機已解鎖且連線穩定。": "Invalid screenshot data. Make sure the phone is unlocked and connected.",
    "螢幕截圖已儲存至 {name}": "Screenshot saved: {name}",
    "截圖逾時，請確認手機連線狀態。": "Screenshot timed out. Check the phone connection.",
    "截圖時發生錯誤：{error}": "Screenshot error: {error}",
    "未選擇任何檔案。": "No files selected.",
    "{name}（檔案不存在）": "{name} (file not found)",
    "{name}（安裝失敗：{error}）": "{name} (install failed: {error})",
    "{name}（寫入目的檔失敗：{error}）": "{name} (couldn't write file: {error})",
    "{name}（傳送失敗：{error}）": "{name} (transfer failed: {error})",
    "已成功處理 {count} 個檔案（一般檔案位於手機「下載 / Download」資料夾，APK 已自動安裝）。": (
        "Done: {count} file(s). Files go to the phone's Download folder; APKs are installed automatically."
    ),
    "完成 {count} 個檔案，另有 {failed} 個失敗：{details}": "{count} file(s) done, {failed} failed: {details}",
    "；": "; ",
    "已傳送手機按鍵：{key}": "Sent key: {key}",
    "傳送按鍵「{key}」失敗：{error}": 'Failed to send "{key}": {error}',
    "尚未找到 scrcpy.exe，請先按下上方「一鍵下載並安裝核心」。": "scrcpy.exe not found. Click Download & Install above first.",
    "手機尚未授權！請檢視手機畫面，勾選「一律允許」並點選「允許 USB 偵錯」。": (
        'Not authorized. On the phone, check "Always allow" and tap "Allow USB debugging".'
    ),
    "手機目前狀態異常 ({state})，請重新插拔傳輸線或重新掃描裝置。": "Device is {state}. Reconnect the cable or scan again.",
    "{name} 目前正在投影中。": "{name} is already mirroring.",
    "無法存取錄影儲存資料夾：{error}": "Can't access the save folder: {error}",
    "啟動 Scrcpy 失敗：{error}": "Failed to start scrcpy: {error}",
    "{name} 投影與同步錄影已啟動！（錄影檔：{file}）": "Mirroring {name} and recording to {file}.",
    "{name} 投影已啟動！（可直接使用電腦滑鼠與鍵盤操作手機）": (
        "Mirroring {name}. Use your mouse and keyboard to control the phone."
    ),
    # ── 核心下載安裝 ──
    "Android 核心 (Scrcpy + ADB) 已就緒": "Android core (scrcpy + ADB) ready",
    "尚未安裝 Android 核心（缺少 {files}），點選即可自動下載": "Android core not installed (missing {files})",
    "iPhone AirPlay 核心 (UxPlay) 已就緒": "AirPlay core (UxPlay) ready",
    "尚未安裝 iPhone AirPlay 核心，點選即可一鍵下載": "AirPlay core not installed",
    "電腦螢幕錄影核心 (FFmpeg) 已就緒": "Recording core (FFmpeg) ready",
    "尚未安裝 FFmpeg 錄影核心，點選即可自動下載": "Recording core (FFmpeg) not installed",
    "GitHub 暫時限制查詢次數，將於 {time} 後恢復（正在自動切換備援載點）。": (
        "GitHub API rate limit reached until {time}. Switching to a mirror."
    ),
    "GitHub 暫時限制查詢次數（正在自動切換備援載點）。": "GitHub API rate limit reached. Switching to a mirror.",
    "下載中 {done} / {total} MB...": "Downloading {done} / {total} MB...",
    "檔案完整性驗證失敗（SHA-256 不符），請重新下載。": "Checksum mismatch (SHA-256). Please download again.",
    "正在向 GitHub 查詢最新版 Scrcpy 核心...": "Checking GitHub for the latest scrcpy...",
    "找不到適用於 Windows 64 位元的 Scrcpy 壓縮檔，請稍後再試。": "No Windows 64-bit scrcpy package found. Try again later.",
    "正在下載 {name}...": "Downloading {name}...",
    "正在解壓縮 Scrcpy 與 ADB 核心檔案...": "Extracting scrcpy and ADB...",
    "Scrcpy {version} 安裝完成！": "scrcpy {version} installed.",
    "Android 核心 Scrcpy {version}（含 ADB）已自動安裝完成。": "Android core installed: scrcpy {version} with ADB.",
    "解壓縮完成，但未在資料夾中找到 scrcpy.exe / adb.exe。": "Extracted, but scrcpy.exe / adb.exe was not found.",
    "部分核心檔案正在執行中，請先停止所有安卓投影視窗後再重新安裝。": (
        "Some core files are in use. Stop all Android mirroring windows and try again."
    ),
    "網路連線失敗，無法自動下載 Scrcpy：{error}": "Network error, couldn't download scrcpy: {error}",
    "自動安裝 Scrcpy 時發生錯誤：{error}": "scrcpy install failed: {error}",
    "正在查詢最新版 FFmpeg 錄影核心...": "Checking for the latest FFmpeg...",
    "正在提取 ffmpeg.exe 至 bin/ffmpeg/ ...": "Extracting ffmpeg.exe to bin/ffmpeg/...",
    "FFmpeg 錄影核心安裝完成！": "FFmpeg installed.",
    "電腦螢幕錄影核心 (FFmpeg) 已安裝完成，可立即開始高畫質錄影。": (
        "Recording core (FFmpeg) installed. You can start recording now."
    ),
    "壓縮檔內找不到 ffmpeg.exe，請稍後再試。": "ffmpeg.exe not found in the package. Try again later.",
    "ffmpeg.exe 目前正在執行中，請先停止錄影後再重新安裝。": "ffmpeg.exe is in use. Stop recording and try again.",
    "網路連線失敗，無法自動下載 FFmpeg：{error}": "Network error, couldn't download FFmpeg: {error}",
    "自動安裝 FFmpeg 時發生錯誤：{error}": "FFmpeg install failed: {error}",
    "正在向 GitHub 查詢最新版 Windows AirPlay 核心...": "Checking GitHub for the latest AirPlay core...",
    "正在解壓縮 AirPlay 核心檔案至 bin/uxplay/ ...": "Extracting the AirPlay core to bin/uxplay/...",
    "AirPlay 核心 ({version}) 安裝完成！": "AirPlay core {version} installed.",
    "蘋果 AirPlay 核心 ({version}) 已自動安裝完成。第一次開啟接收器時，若電腦沒有 Bonjour 服務會詢問是否安裝（需要系統管理員權限，只需一次）。": (
        "AirPlay core {version} installed. The first time you start the receiver, it offers to install the Bonjour "
        "service if this PC doesn't have it (administrator rights needed, one time only)."
    ),
    "解壓縮完成但未在資料夾中找到 UxPlay 執行檔，請檢視 bin/uxplay/。": (
        "Extracted, but no UxPlay executable was found. Check bin/uxplay/."
    ),
    "AirPlay 核心正在執行中，請先停止 AirPlay 接收器後再重新安裝。": (
        "The AirPlay core is in use. Stop the AirPlay receiver and try again."
    ),
    "網路連線失敗，無法自動下載 AirPlay 核心：{error}": "Network error, couldn't download the AirPlay core: {error}",
    "自動安裝 AirPlay 核心時發生錯誤：{error}": "AirPlay core install failed: {error}",
    "已成功匯入 AirPlay 核心，現在可以開始投影 iPhone / iPad。": "AirPlay core imported. You can mirror your iPhone or iPad now.",
    "壓縮檔內找不到 UxPlay 執行檔，請確認選擇的檔案是否正確。": (
        "No UxPlay executable in this zip. Check that you picked the right file."
    ),
    "AirPlay 核心檔案正在執行中，請先關閉 AirPlay 接收器後再重新匯入。": (
        "AirPlay core files are in use. Stop the AirPlay receiver and import again."
    ),
    "匯入壓縮檔失敗：{error}": "Import failed: {error}",
    "壓縮檔內缺少 {files}，已保留原本的核心。": "The package is missing {files}. Your current core was kept.",
    "壓縮檔內找不到 UxPlay 執行檔，已保留原本的核心。": "No UxPlay executable in the package. Your current core was kept.",
    # ── AirPlay 分頁與引擎 ──
    "蘋果 iPhone / iPad AirPlay 投影": "iPhone / iPad AirPlay",
    "iPhone 與 iPad 不須額外安裝程式！啟動下方 AirPlay 接收服務後，由手機控制中心點選「螢幕鏡像輸出」即可同步畫面與聲音。": (
        "Nothing to install on your iPhone or iPad. Start the AirPlay receiver, then tap Screen Mirroring "
        "in Control Center to share screen and audio."
    ),
    "首次使用：尚未安裝蘋果 AirPlay 投影核心（UxPlay）": "Setup: AirPlay core (UxPlay) not installed",
    "按下右側按鈕將自動下載 Windows 攜帶版核心至 bin/uxplay；第一次開啟時需允許安裝 Bonjour 服務（只需一次）。": (
        "Downloads the portable Windows core to bin/uxplay. Allow the Bonjour service install the first time you "
        "start the receiver (one time only)."
    ),
    "手動匯入 .zip": "Import .zip",
    "連線環境檢查（請確認 iPhone / iPad 與電腦連接同一個 Wi-Fi）": "Network check (iPhone/iPad and PC must be on the same Wi-Fi)",
    "電腦目前區域網路 IP：偵測中...": "PC local IP: detecting...",
    "電腦目前區域網路 IP：{ip}": "PC local IP: {ip}",
    "廣播服務狀態：檢查中...": "Discovery: checking...",
    "Bonjour 服務：已安裝並執行中": "Bonjour service: installed and running",
    "Bonjour 服務：尚未安裝（第一次開啟接收器時會詢問是否安裝，需要系統管理員權限，只需一次）": (
        "Bonjour service: not installed (you'll be asked to install it the first time you start the receiver; "
        "administrator rights needed, one time only)"
    ),
    "Bonjour 服務：已安裝，但目前狀態為「{status}」": "Bonjour service: installed but {status}",
    "Bonjour 服務：無法確認狀態": (
        "Bonjour service: status unknown"
    ),
    "Bonjour 狀態：{status}": "Bonjour: {status}",
    "Bonjour 說明": "About Bonjour",
    "AirPlay 接收器控制台": "AirPlay Receiver",
    "AirPlay 接收器目前未啟動，按下下方按鈕即可開始接收 iPhone / iPad 畫面。": (
        "The AirPlay receiver is off. Click Start below to receive your iPhone or iPad screen."
    ),
    "在 iPhone 上顯示的電腦名稱：": "Name shown on iPhone:",
    "QPhoneMirror-電腦": "QPhoneMirror-PC",
    "解析度：": "Resolution:",
    "更新率：": "Frame rate:",
    "同步聲音至電腦": "Play audio on PC",
    "提示：目前使用一鍵下載攜帶版核心，啟動後會常駐在右下角系統匣；裝置名稱與畫質等設定請在系統匣的 uxplay-windows 圖示按右鍵調整。參數寫錯時，開啟接收器前會自動修正，也可以按「重設核心參數」恢復預設值。": (
        "Note: the portable core ignores these settings. After it starts, it runs in the system tray; right-click the "
        "uxplay-windows tray icon to change the name, quality and other settings. Mistakes in those settings are fixed "
        "automatically before the receiver starts, or click Reset Core Settings to restore the defaults."
    ),
    "開啟 AirPlay 接收服務": "Start AirPlay Receiver",
    "停止接收": "Stop",
    "iPhone / iPad 快速連線步驟": "Connect your iPhone / iPad",
    "1. 確認 iPhone / iPad 和這台電腦連接在同一個 Wi-Fi。\n2. 按下上方「開啟 AirPlay 接收服務」（若首次使用，請先按最上方「一鍵下載並安裝核心」）。\n3. 從 iPhone 右上角（電量圖示那裡）往下滑打開「控制中心」→ 點兩個重疊長方形的「螢幕鏡像輸出」圖示 → 選「uxplay-windows」（或你改的名稱）。\n4. 電腦第一次出現 Windows 防火牆提示時，請按「允許」。\n※ 「螢幕鏡像輸出」在控制中心，不在「設定」App 裡；沒有這個圖示時，長按控制中心空白處 →「加入控制項」加回來。": (
        "1. Connect your iPhone/iPad and this PC to the same Wi-Fi.\n"
        "2. Click Start AirPlay Receiver above (first time: click Download & Install at the top).\n"
        "3. On your iPhone, swipe down from the top-right corner (where the battery icon is) to open Control Center "
        "→ tap the Screen Mirroring icon (two overlapping rectangles) → choose \"uxplay-windows\" (or the name you set).\n"
        "4. The first time, if Windows Firewall asks on the PC, click Allow.\n"
        "Note: Screen Mirroring is in Control Center, not in the Settings app. If the icon is missing, touch and hold "
        "an empty spot in Control Center → Add a Control to add it back."
    ),
    "請選擇已下載的 UxPlay Windows 壓縮檔 (.zip)": "Choose the downloaded UxPlay for Windows zip",
    "ZIP 壓縮檔": "ZIP files",
    "匯入中...": "Importing...",
    "正在解壓縮並匯入 AirPlay 核心，請稍候...": "Extracting and importing the AirPlay core...",
    "匯入發生異常。": "Something went wrong during import.",
    "正在停止 AirPlay 接收器，請稍候...": "Stopping the AirPlay receiver...",
    "AirPlay 接收器已停止。": "AirPlay receiver stopped.",
    "非 Windows 環境，略過 Bonjour 檢查": "Not Windows, Bonjour check skipped",
    "Apple Bonjour 廣播服務正常運作中": "Apple Bonjour service is running",
    "已安裝 Bonjour，但目前狀態為「{status}」（建議至 Windows 服務啟動）": (
        "Bonjour is installed but {status}. Start it in Windows Services."
    ),
    "尚未偵測到 Apple Bonjour 服務（若 iPhone 搜尋不到電腦，建議安裝 Bonjour 或 iTunes）": (
        "Apple Bonjour not found. If your iPhone can't find this PC, install Bonjour or iTunes."
    ),
    "無法確認 Bonjour 服務狀態（若已安裝 iTunes 通常已內建）": "Couldn't check Bonjour (it comes with iTunes).",
    "AirPlay 接收器「{name}」已在廣播並等待 iPhone 連線。": 'AirPlay receiver "{name}" is already running and waiting for your iPhone.',
    "尚未安裝蘋果 AirPlay 核心，請先按下上方「一鍵下載並安裝核心」。": (
        "AirPlay core not installed. Click Download & Install above first."
    ),
    "偵測到 {name} 已在系統中執行（請檢查右下角系統匣或工作列）。": "{name} is already running (check the system tray or taskbar).",
    "啟動 AirPlay 接收器失敗：{error}": "Failed to start the AirPlay receiver: {error}",
    "這台電腦尚未安裝 Bonjour 服務：AirPlay 核心會跳出「Bonjour Service Required」視窗詢問是否安裝，請按 Yes，並在「使用者帳戶控制」視窗按「是」（需要系統管理員權限，只需安裝一次）。": (
        "This PC doesn't have the Bonjour service yet. The AirPlay core will show a \"Bonjour Service Required\" window: "
        "click Yes, then click Yes in User Account Control (administrator rights needed, one time only)."
    ),
    "AirPlay 接收器啟動中：第一次使用會跳出「Bonjour Service Required」視窗，請按 Yes，並在「使用者帳戶控制」視窗按「是」（需要系統管理員權限，只需一次）。完成後從 iPhone / iPad 控制中心點選「螢幕鏡像輸出」選擇這台電腦。": (
        "Starting the AirPlay receiver. The first time, a \"Bonjour Service Required\" window appears: click Yes, then click "
        "Yes in User Account Control (administrator rights needed, one time only). Then open Control Center on your "
        "iPhone or iPad, tap Screen Mirroring and choose this PC."
    ),
    "AirPlay 核心已關閉（狀態碼 {code}）：這台電腦沒有安裝 Bonjour 服務。AirPlay 核心第一次啟動時需要安裝 Bonjour 服務（需要系統管理員權限），若在詢問視窗按了 No、在「使用者帳戶控制」視窗按了「否」，或沒有系統管理員權限，核心就會自動關閉。": (
        "The AirPlay core closed (exit code {code}) because this PC doesn't have the Bonjour service. The core installs it "
        "the first time it starts (administrator rights needed). If you click No, decline User Account Control, or don't "
        "have administrator rights, the core closes."
    ),
    "AirPlay 核心已關閉：Bonjour 服務沒有安裝成功（需要系統管理員權限）。請再按一次「開啟 AirPlay 接收服務」，在詢問視窗按 Yes，並在「使用者帳戶控制」視窗按「是」；學校或公司電腦請找資訊人員協助安裝一次。": (
        "The AirPlay core closed: the Bonjour service wasn't installed (administrator rights needed). Click Start AirPlay "
        "Receiver again, click Yes when asked, then Yes in User Account Control. On school or work PCs, ask your IT staff "
        "to install it once."
    ),
    "AirPlay 核心已關閉（狀態碼 {code}）：Bonjour 服務已安裝，但目前狀態為「{status}」。": (
        "The AirPlay core closed (exit code {code}). The Bonjour service is installed but {status}."
    ),
    "AirPlay 核心已關閉：Bonjour 服務沒有在執行（目前狀態：{status}）。請重新啟動電腦，或到 Windows「服務」啟動 Bonjour Service 後再試一次。": (
        "The AirPlay core closed: the Bonjour service isn't running (status: {status}). Restart the PC, or start "
        "Bonjour Service in Windows Services, then try again."
    ),
    "Bonjour 服務已就緒，AirPlay 核心已自動重新啟動，正在右下角系統匣等待 iPhone / iPad 連線。": (
        "The Bonjour service is ready. The AirPlay core restarted itself and is waiting in the system tray for your "
        "iPhone or iPad."
    ),
    "AirPlay 核心啟動後很快就結束了，請按左下角「檢視執行紀錄」查看原因。": (
        "The AirPlay core closed right after starting. Click View Log in the lower-left corner for details."
    ),
    "AirPlay 核心啟動後 {sec} 秒就結束了（狀態碼 {code}）。": "The AirPlay core closed {sec} seconds after starting (exit code {code}).",
    "正在用修正後的參數重新開啟 AirPlay 接收器...": "Restarting the AirPlay receiver with the fixed settings...",
    "目前的 AirPlay 核心參數為「{args}」。核心很可能是因為這些參數而結束，請按 AirPlay 分頁的「重設核心參數」恢復預設值後再試一次。": (
        'The current AirPlay core settings are "{args}". They are the most likely reason the core closed. '
        "Click Reset Core Settings on the AirPlay tab to restore the defaults, then try again."
    ),
    "AirPlay 核心啟動後很快就結束了：可能是核心參數設定有誤，請按下方「重設核心參數」恢復預設值後再試一次。": (
        "The AirPlay core closed right after starting, probably because of a mistake in its settings. "
        "Click Reset Core Settings below to restore the defaults, then try again."
    ),
    "AirPlay 核心參數是預設值，核心仍很快結束：可能被防毒軟體攔截或核心檔案不完整，可按左下角「更新核心」重新下載 AirPlay 核心後再試。": (
        "The AirPlay core settings are already the defaults, but the core still closed right away. Antivirus software "
        "may have blocked it, or the core files may be incomplete. Click Update in the lower-left corner to download "
        "the AirPlay core again."
    ),
    "無法重設 AirPlay 核心參數：{error}": "Couldn't reset the AirPlay core settings: {error}",
    "已將 AirPlay 核心參數恢復成預設值：{args}": "Restored the default AirPlay core settings: {args}",
    "原本的設定已備份到：{path}": "Your previous settings were backed up to: {path}",
    "已將 AirPlay 核心參數恢復成預設值（裝置名稱為 uxplay-windows）。": (
        'Restored the default AirPlay core settings (device name "uxplay-windows").'
    ),
    "檢查 AirPlay 核心參數時發生錯誤：{error}": "Error while checking the AirPlay core settings: {error}",
    "調整 AirPlay 核心的藍牙探索設定時發生錯誤：{error}": "Error while changing the AirPlay core's Bluetooth discovery setting: {error}",
    (
        "這台電腦的 Windows 使用者資料夾名稱含有中文，AirPlay 核心的「藍牙探索」功能在這種路徑下會讓核心無法啟動，"
        "已自動關閉藍牙探索（iPhone 仍會透過 Wi-Fi 找到電腦，不影響投影）。"
    ): (
        "The Windows user folder name on this PC contains non-English characters. With such a path, the AirPlay core's "
        "Bluetooth discovery stops the core from starting, so Bluetooth discovery has been turned off. "
        "The iPhone still finds the PC over Wi-Fi, and mirroring isn't affected."
    ),
    "重設核心參數": "Reset Core Settings",
    "要把 AirPlay 核心參數恢復成預設值嗎？\n\n裝置名稱會改回「uxplay-windows」，其他自訂參數（例如畫面旋轉）也會清除；原本的設定會自動備份。": (
        'Restore the default AirPlay core settings?\n\nThe device name goes back to "uxplay-windows" and other custom '
        "settings (such as rotation) are cleared. Your current settings are backed up first."
    ),
    "正在重設 AirPlay 核心參數...": "Resetting the AirPlay core settings...",
    "參數有換行，已改成寫在同一行": "put the settings on one line (they were split across lines)",
    "全形空白已改成半形空白": "replaced full-width spaces with normal spaces",
    "全形的「－」已改成半形的「-」": 'replaced full-width dashes with "-"',
    "裝置名稱「-n」後面沒有名稱，已移除": 'removed "-n" because no device name followed it',
    "裝置名稱中間不能有空格，已改為「{name}」": 'device names can\'t contain spaces, so it was changed to "{name}"',
    "已移除會讓核心直接結束的參數「{arg}」": 'removed "{arg}", which makes the core quit',
    "已移除核心不認得的參數「{arg}」": 'removed "{arg}", which the core doesn\'t recognize',
    "參數「{arg}」後面缺少設定值，已移除": 'removed "{arg}" because its value was missing',
    "「-r」只能接 R（向右轉）或 L（向左轉），已移除「-r {value}」": '"-r" only accepts R (right) or L (left), so "-r {value}" was removed',
    "「-r {value}」已改成大寫「-r {fixed}」": 'changed "-r {value}" to "-r {fixed}"',
    "已移除多出來的文字「{word}」": 'removed the extra text "{word}"',
    "沒有可用的參數，已恢復預設值": "no usable settings were left, so the defaults were restored",
    "AirPlay 核心的參數設定有誤，但無法自動修正：{error}": "The AirPlay core settings have a mistake, but they couldn't be fixed automatically: {error}",
    "AirPlay 核心的參數設定有誤，已自動修正：{fixes}。修正後的參數：{args}": (
        "Fixed a mistake in the AirPlay core settings: {fixes}. New settings: {args}"
    ),
    "AirPlay 接收器已啟動！請從 iPhone / iPad 控制中心點選「螢幕鏡像輸出」選擇這台電腦。": (
        "AirPlay receiver started. Open Control Center, tap Screen Mirroring and choose this PC."
    ),
    "啟動 UxPlay 失敗：{error}": "Failed to start UxPlay: {error}",
    "廣播待機中：請在 iPhone 控制中心點選「螢幕鏡像輸出」→ 選擇「{name}」": (
        'Waiting: on your iPhone, open Control Center → Screen Mirroring → "{name}"'
    ),
    "AirPlay 接收器已啟動！請在 iPhone 上選擇「{name}」即可開始投影。": 'AirPlay receiver started. Choose "{name}" on your iPhone.',
    "AirPlay 接收器目前未啟動": "AirPlay receiver is off",
    "iPhone / iPad 投影連線中": "iPhone / iPad connected",
    "廣播待機中：請在 iPhone 選擇「{name}」": 'Waiting: choose "{name}" on your iPhone',
    "AirPlay 服務已停止，請檢視執行紀錄": "AirPlay stopped unexpectedly. See the log.",
    # ── Windows 無線投影 ──
    "此快速通道僅支援 Windows 系統。": "This option is only available on Windows.",
    "這台電腦尚未安裝 Windows「無線顯示器」選用功能，已開啟「選用功能」設定頁。": (
        "The Windows Wireless Display optional feature isn't installed. Opened Optional features."
    ),
    "請按「新增選用功能」旁的「檢視功能」，搜尋「無線顯示器」並安裝（需連上網路，約需數分鐘），完成後再按一次「開啟無線投影接收」。": (
        "Click View features next to Add an optional feature, search for Wireless Display and install it "
        "(needs internet, takes a few minutes). Then click Open Wireless Display again."
    ),
    "尚未安裝 Windows「無線顯示器」選用功能，已開啟「選用功能」設定頁。請搜尋「無線顯示器」並安裝，完成後再按一次「開啟無線投影接收」。": (
        "Wireless Display isn't installed. In Optional features, search for Wireless Display, install it, "
        "then click Open Wireless Display again."
    ),
    "已開啟 Windows「無線顯示器」接收視窗，這台電腦的名稱為「{name}」。": 'Opened Windows Wireless Display. This PC is named "{name}".',
    "請在手機的快速設定按「Smart View」（或「螢幕投放」），選擇「{name}」。手機連上後，接收視窗通常會自動切換成全螢幕。": (
        'On the phone, tap Smart View (or Screen Cast) in Quick Settings and choose "{name}". '
        "The window usually switches to full screen once the phone connects."
    ),
    "若手機找不到這台電腦：確認電腦的 Wi-Fi 已開啟、關閉 VPN，並在 Windows「投影到此電腦」設定頁確認已允許投影到這台電腦。": (
        "Phone can't find this PC? Make sure Wi-Fi is on, turn off any VPN, and check that projecting to this PC "
        'is allowed in Windows "Projecting to this PC" settings.'
    ),
    "已開啟「無線顯示器」接收視窗，請在手機的快速設定按「Smart View」並選擇「{name}」。": (
        'Wireless Display is open. On the phone, tap Smart View and choose "{name}".'
    ),
    "請按設定頁中的「啟動 [無線顯示器] 應用程式以投影到此電腦」，再從手機的快速設定按「Smart View」進行投影。": (
        "Click Launch the Wireless Display app on that page, then tap Smart View on the phone."
    ),
    "已開啟 Windows「投影到此電腦」設定頁，請按「啟動 [無線顯示器] 應用程式以投影到此電腦」，再用手機的 Smart View 選擇這台電腦。": (
        'Opened "Projecting to this PC". Click Launch the Wireless Display app, then choose this PC in Smart View on the phone.'
    ),
    "無法開啟「手機連結」：{error}": "Couldn't open Phone Link: {error}",
    "這台電腦沒有安裝「手機連結」，已開啟 Microsoft Store 下載頁面，安裝後再按一次「開啟手機連結」。": (
        "Phone Link isn't installed. Opened its Microsoft Store page; install it and click Open Phone Link again."
    ),
    "已開啟「手機連結」。": "Opened Phone Link.",
    "第一次使用：在電腦選「Android」，再到手機的快速設定按「連結至 Windows」，登入和電腦相同的 Microsoft 帳戶並掃描電腦上的 QR 碼。": (
        "First time: choose Android on the PC, then tap Link to Windows in the phone's Quick Settings, "
        "sign in with the same Microsoft account and scan the QR code."
    ),
    "之後每次使用：在「手機連結」上方按「應用程式」，開啟手機畫面後即可用滑鼠操作手機（三星等支援機型）。": (
        "After that: open Apps at the top of Phone Link and open the phone screen to control it with the mouse "
        "(Samsung and other supported phones)."
    ),
    "已開啟「手機連結」，第一次使用請依執行紀錄的步驟和手機配對。": "Phone Link is open. The first time, follow the steps in the log to pair your phone.",
    "無法自動開啟 Windows 無線投影設定：{error}": "Couldn't open Windows wireless display settings: {error}",
    # ── 螢幕錄影分頁與引擎 ──
    "高畫質錄製整個電腦螢幕、指定程式視窗或自訂區域，支援系統聲音內錄與耳機麥克風收音。": (
        "Record the full screen, a window or a custom area in high quality, with system audio and microphone."
    ),
    "首次使用：尚未安裝電腦螢幕錄影核心（FFmpeg）": "Setup: recording core (FFmpeg) not installed",
    "按下右側按鈕，將自動從官方開源發布庫下載並僅提取 ffmpeg.exe 至 bin/ffmpeg 資料夾。": (
        "Downloads the official build and extracts only ffmpeg.exe to bin/ffmpeg."
    ),
    "步驟 1：選擇錄影範圍與聲音收錄": "Step 1: What to record",
    "準備就緒！選擇全螢幕、指定程式視窗或滑鼠框選區域，按下「開始電腦螢幕錄影」即可錄製。": (
        "Ready. Choose full screen, a window or an area, then click Start Recording."
    ),
    "錄影範圍：": "Capture:",
    "全螢幕錄製": "Full screen",
    "指定程式視窗錄製": "Window",
    "自訂框選區域錄製": "Custom area",
    "滑鼠框選錄影區域": "Select Area",
    "框選：{w}x{h} (X={x}, Y={y})": "Area: {w}x{h} (X={x}, Y={y})",
    "（將自動鎖定所選程式的視窗位置與大小）": "(Follows the selected window's position and size)",
    "（錄製整個電腦主螢幕畫面）": "(Records the entire main display)",
    "目標程式：": "Window:",
    "（請點選重新掃描程式）": "(Click Rescan)",
    "（未偵測到開啟中的程式視窗）": "(No open windows found)",
    "重新掃描程式": "Rescan",
    "錄製電腦系統聲音（可錄線上會議對方講話與電腦播放音效，預設關閉）": (
        "Record system audio (meeting participants, app sounds; off by default)"
    ),
    "錄製麥克風旁白": "Record microphone",
    "（尚未偵測麥克風）": "(Not scanned yet)",
    "（未偵測到麥克風）": "(No microphone found)",
    "重新掃描麥克風": "Rescan Mics",
    "步驟 2：畫質設定與存檔資料夾": "Step 2: Quality & save location",
    "錄影更新率 (FPS)": "Frame rate (FPS)",
    "30 FPS（教學推薦）": "30 FPS (tutorials)",
    "60 FPS（極致流暢）": "60 FPS (smooth)",
    "影片畫質清晰度": "Quality",
    "極致高畫質（檔案較大）": "Maximum (larger files)",
    "標準高清畫質（推薦）": "Standard (recommended)",
    "輕量小檔畫質（適合分享）": "Compact (for sharing)",
    "錄影時顯示滑鼠游標（教學推薦）": "Show mouse cursor",
    "開始錄影時自動縮小本視窗": "Minimize this window when recording starts",
    "儲存資料夾：{path}": "Save to: {path}",
    "變更儲存資料夾": "Change Folder",
    "恢復預設": "Reset",
    "開始電腦螢幕錄影": "Start Recording",
    "停止並儲存 MP4": "Stop & Save",
    "開啟錄影資料夾": "Open Folder",
    "電腦螢幕錄影實用小提示": "Tips",
    "1. 選擇「指定程式視窗錄製」可直接單選開啟中的視窗（自動鎖定視窗位置與大小，一般硬體加速程式也能正常錄製；Netflix 等受版權保護的影片仍會呈現黑畫面）。\n2. 開啟「錄製電腦系統聲音」可同時錄下電腦喇叭輸出的聲音，並可搭配耳機麥克風進行雙軌混音。\n3. 變更儲存資料夾後，手機畫面截圖、手機同步錄影與電腦螢幕錄影都會自動存進你指定的資料夾。": (
        "1. Window mode records one open window and follows its position and size. Hardware-accelerated apps "
        "work too, but DRM-protected video such as Netflix will be black.\n"
        "2. Turn on system audio to record what plays through your speakers. You can mix it with a microphone.\n"
        "3. The save folder applies to phone screenshots, phone recordings and screen recordings."
    ),
    "請按住滑鼠左鍵拖曳框選錄影範圍（支援多螢幕），放開即完成選定（按 Esc 取消）": (
        "Drag to select the recording area (multi-monitor supported). Release to confirm, Esc to cancel."
    ),
    "錄影進行中無法調整區域，請先停止錄影。": "Can't change the area while recording. Stop recording first.",
    "已鎖定錄影區域：{w} x {h}（起點 X={x}, Y={y}）": "Area set: {w} x {h} at X={x}, Y={y}",
    "未偵測到麥克風裝置，請確認耳機麥克風已正確連接至電腦。": "No microphone found. Check that your headset or mic is connected.",
    "選擇截圖與錄影儲存資料夾": "Choose a folder for screenshots and recordings",
    "所選資料夾沒有寫入權限或無法建立檔案：{path}": "Can't write to this folder: {path}",
    "已變更儲存資料夾為：{path}": "Save folder changed to: {path}",
    "已恢復預設儲存資料夾：{path}": "Save folder reset to: {path}",
    "請先按下「重新掃描程式」並選擇要錄製的程式視窗。": "Click Rescan and choose the window to record.",
    "所選程式視窗已關閉或無法定位，請按「重新掃描程式」更新清單。": (
        "The selected window was closed or can't be found. Click Rescan to refresh the list."
    ),
    "電腦螢幕錄影正在進行或合成封裝中，請稍候。": "A recording is in progress or being saved. Please wait.",
    "請先按下最上方「一鍵下載並安裝核心」安裝 FFmpeg 後，再開始錄影。": "Install FFmpeg first: click Download & Install at the top.",
    "已開啟麥克風旁白，但尚未偵測到可用麥克風；請按下「重新掃描麥克風」。": (
        "Microphone recording is on, but no microphone was found. Click Rescan Mics."
    ),
    "錄影已結束並保留影片：{name}": "Recording ended. Video kept: {name}",
    "錄影已結束（狀態碼 {code}），可檢視執行紀錄。": "Recording ended (exit code {code}). See the log for details.",
    "錄影進行中...": "Recording...",
    "儲存合成中...": "Saving...",
    "正在安全封裝並合成 MP4 影片檔，請稍候...": "Saving the MP4...",
    "停止錄影時發生未預期錯誤，請檢視執行紀錄。": "Unexpected error while stopping. See the log.",
    "停止錄影發生錯誤：{error}": "Error while stopping: {error}",
    "（注意：目標程式視窗已關閉）": " (target window closed)",
    "（注意：目標程式視窗已最小化）": " (target window minimized)",
    "正在錄製電腦螢幕（{time}）{extra} — 按下下方「停止並儲存 MP4」完成存檔": (
        "Recording {time}{extra}. Click Stop & Save below when done."
    ),
    "前一段錄影正在進行或合成封裝中，請稍候完成後再開始新錄影。": "The previous recording is still being saved. Please wait.",
    "尚未安裝 FFmpeg 錄影核心，請先按下上方「一鍵下載並安裝核心」。": "FFmpeg not installed. Click Download & Install above first.",
    "錄影區域超出螢幕範圍或尺寸小於 64x64，請重新框選或將目標視窗移回螢幕內。": (
        "The area is off-screen or smaller than 64x64. Select it again or move the window back on screen."
    ),
    "無法建立錄影暫存資料夾：{error}": "Couldn't create the temporary recording folder: {error}",
    "全螢幕 {size}": "Full screen {size}",
    "指定程式視窗": "Selected window",
    "指定視窗（{name}）": "Window ({name})",
    "自訂區域 {size}": "Area {size}",
    "系統聲音內錄": "System audio",
    "麥克風：{name}": "Mic: {name}",
    " ＋ ": " + ",
    "純畫面無聲": "No audio",
    "啟動電腦螢幕錄影失敗：{error}": "Failed to start recording: {error}",
    "正在錄製電腦螢幕（{mode} / {audio}）": "Recording ({mode} / {audio})",
    "目前沒有進行中的電腦螢幕錄影。": "No recording in progress.",
    "錄影已完成並儲存：{name}": "Saved: {name}",
    "錄影已完成收尾。": "Recording finished.",
    "錄影已完成並儲存至：{path}": "Recording saved to: {path}",
    "音訊合成失敗（{error}），已保留完整純畫面影片：{name}": (
        "Audio merge failed ({error}). The full video was saved without audio: {name}"
    ),
    "音訊合成失敗且搬移暫存檔異常（{error}），原始影片保留於：{path}": (
        "Audio merge failed and the video couldn't be moved ({error}). Original video kept at: {path}"
    ),
    "無法將錄影檔搬移至目的地（{error}），原始影片已保留於：{path}": (
        "Couldn't move the recording ({error}). Original video kept at: {path}"
    ),
    "偵測到錄影畫面幾乎全黑。若錄製的是 Netflix 等受版權保護的串流影片，這是正常現象（詳見「操作說明」的常見問題）；若不是，請確認錄影範圍與目標視窗是否正確。": (
        "The recording is almost entirely black. This is normal for DRM-protected streams such as Netflix "
        "(see the FAQ in the User Guide). Otherwise, check the capture area and target window."
    ),
    "。": ". ",
    "已停止錄影（未產生有效檔案，請檢視執行紀錄）。": "Recording stopped, but no valid file was created. See the log.",
    "找不到 FFmpeg 執行檔": "FFmpeg executable not found",
    "音訊合成逾時": "audio merge timed out",
    "_中斷保留": "_interrupted",
    "_無音訊": "_no_audio",
    "_中斷復原": "_recovered",
    # ── 操作說明分頁 ──
    "完整功能使用教學與常見問題排解（以下說明文字皆可直接用滑鼠反白選取或按右鍵複製）。": (
        "How to use every feature, plus troubleshooting. You can select and copy any text below."
    ),
    "複製選取文字": "Copy",
    "全選此段說明": "Select All",
    # ── 執行紀錄訊息 ──
    "正在讀取手機 ({serial}) 的 Wi-Fi IP 位址...": "Reading the Wi-Fi IP of {serial}...",
    "正在開啟手機無線連線埠 (Port {port})...": "Opening wireless ADB on port {port}...",
    "正在使用配對碼與 {target} 進行免插線無線配對...": "Pairing with {target} using a pairing code...",
    "已完成免插線無線配對：{target}": "Paired with {target}.",
    "正在擷取手機 ({serial}) 畫面截圖...": "Taking a screenshot on {serial}...",
    "螢幕截圖已儲存至：{path}": "Screenshot saved: {path}",
    "正在安裝應用程式至手機：{name} ({size} MB) ...": "Installing {name} ({size} MB)...",
    "已安裝完成：{name}": "Installed: {name}",
    "正在傳送檔案至手機 Download 資料夾：{name} ({size} MB) ...": "Sending {name} ({size} MB) to the phone's Download folder...",
    "已傳送至手機下載資料夾：{name}": "Sent to Download: {name}",
    "已開啟投影同步錄影，結束投影時影片將儲存至：{path}": "Recording is on. The video will be saved when mirroring ends: {path}",
    "正在啟動 {name} 投影視窗（{resolution} / {fps}FPS）...": "Starting mirroring for {name} ({resolution} / {fps} FPS)...",
    "{name} 投影已結束，錄影檔已完整儲存：{file}。": "{name}: mirroring ended. Recording saved: {file}",
    "{name} 的投影視窗已正常關閉。": "{name}: mirror window closed.",
    "{name} 投影異常結束（狀態碼 {code}），錄影檔 {file} 可能不完整。": "{name}: mirroring stopped unexpectedly (exit code {code}). {file} may be incomplete.",
    "{name} 投影已結束（狀態碼 {code}），如非手動關閉請檢查連線。": "{name}: mirroring ended (exit code {code}). If you didn't close it, check the connection.",
    "手機尚未點選「允許 USB 偵錯」，請確認手機畫面上的授權視窗。": "USB debugging hasn't been allowed yet. Check the prompt on the phone.",
    "手機連線中斷 (offline)，請重新插拔傳輸線。": "Phone is offline. Unplug the cable and plug it back in.",
    "找不到 Android 手機，請檢查傳輸線與 USB 偵錯開關。": "No Android phone found. Check the cable and USB debugging.",
    "提示：此裝置不支援原生音訊轉發（需 Android 11 以上），已自動改為純畫面投影。": "Note: audio forwarding needs Android 11 or later. Mirroring video only.",
    "錄影已完成存檔：{line}": "Recording saved: {line}",
    "畫面串流已建立：{line}": "Video stream ready: {line}",
    "已停止 {serial} 的投影。": "Stopped mirroring {serial}.",
    "正在查詢 Genymobile/scrcpy 最新正式版...": "Checking the latest Genymobile/scrcpy release...",
    "GitHub API 查詢受限或逾時（{error}），改用直連備援網址...": "GitHub API unavailable ({error}). Using the direct download link...",
    "開始下載 {name} ({version})...": "Downloading {name} ({version})...",
    "開始下載 {name} ...": "Downloading {name}...",
    "正在解壓縮檔案至 {folder} ...": "Extracting files to {folder}...",
    "{message}（系統訊息：{error}）": "{message} (System: {error})",
    "正在查詢 BtbN/FFmpeg-Builds 最新 Windows 64 位元穩定版...": "Checking the latest BtbN/FFmpeg-Builds release (Windows 64-bit)...",
    "改用 gyan.dev 官方備援載點下載 FFmpeg...": "Downloading FFmpeg from the gyan.dev mirror instead...",
    "正在從壓縮檔僅提取 ffmpeg.exe...": "Extracting ffmpeg.exe...",
    "正在查詢 leapbtw/uxplay-windows 最新攜帶版...": "Checking the latest leapbtw/uxplay-windows portable release...",
    "正在啟動 AirPlay 攜帶版接收器 ({name})...": "Starting the portable AirPlay receiver ({name})...",
    "正在開啟 AirPlay 接收服務：「{name}」({resolution} / {fps}FPS)...": "Starting AirPlay receiver \"{name}\" ({resolution} / {fps} FPS)...",
    "AirPlay 接收器已關閉。": "AirPlay receiver closed.",
    "已接收到 iPhone / iPad 的 AirPlay 畫面串流。": "Receiving AirPlay video from iPhone / iPad.",
    "iPhone 已中斷鏡像，繼續待機等待下次連線。": "iPhone stopped mirroring. Waiting for the next connection.",
    "AirPlay 接收器已安全關閉。": "AirPlay receiver stopped.",
    "AirPlay 服務意外結束（狀態碼 {code}），請檢查是否已安裝 Bonjour 與 GStreamer。": "AirPlay receiver exited unexpectedly (exit code {code}). Check that Bonjour and GStreamer are installed.",
    "已停止 iPhone AirPlay 接收器。": "AirPlay receiver stopped.",
    "已開啟 Windows「投影到此電腦」設定頁。": "Opened Windows \"Projecting to this PC\" settings.",
    "系統聲音": "System audio",
    "麥克風": "Microphone",
    "找不到預設系統喇叭裝置": "no default speaker found",
    "找不到可用麥克風裝置": "no microphone found",
    "提示：找不到指定的麥克風「{name}」，已自動改用系統預設麥克風「{default}」。": "Note: microphone \"{name}\" not found. Using the default microphone \"{default}\".",
    "注意：{label}在錄影中途發生中斷（{error}），已自動以靜音補齊並持續錄製完整畫面。": "Note: {label} was interrupted ({error}). The gap is filled with silence and video recording continues.",
    "注意：{label}初始化失敗（{error}），本次錄影將保留畫面。": "Note: {label} failed to start ({error}). Video will still be recorded.",
    "系統預設喇叭": "Default speaker",
    "開始電腦螢幕錄影（{mode} / {fps}FPS / {audio}），目標：{file}": "Recording started ({mode} / {fps} FPS / {audio}). Output: {file}",
    "已搶救意外中斷前的錄影畫面：{file}": "Saved the video recorded before the interruption: {file}",
    "搶救暫存影片失敗：{error}": "Couldn't save the temporary video: {error}",
    "（{reason}）": " ({reason})",
    "電腦螢幕錄影意外中止（狀態碼 {code}）{reason}，請檢視執行紀錄確認原因。": "Recording stopped unexpectedly (exit code {code}){reason}. See the log for details.",
    "正在結束錄影並封裝 MP4 影片檔，請稍候...": "Stopping and finalizing the MP4 file...",
    "音訊收錄提示：{error}": "Audio note: {error}",
    "音訊緩衝提醒：錄影期間發生 {count} 次微小音訊中斷。": "Audio buffer: {count} brief audio gap(s) during recording.",
    "正在高速合成畫面與 {count} 條音訊軌至 MP4...": "Merging video with {count} audio track(s) into MP4...",
    "FFmpeg 回傳狀態碼 {code}": "FFmpeg exit code {code}",
    "音訊混流失敗：{error}": "Audio merge failed: {error}",
    "音訊混流逾時（超過 {seconds} 秒）。": "Audio merge timed out (over {seconds} s).",
    "音訊混流發生錯誤：{error}": "Audio merge error: {error}",
    "實測第一格時間": "measured first frame",
    "估計值": "estimated",
    "音畫同步校正（{source}）：{notes}": "A/V sync ({source}): {notes}",
    "已救回上次未正常結束的錄影：{file}": "Recovered an unfinished recording: {file}",
    "暫存錄影目前無法救回（{error}），將於下次啟動再試：{path}": "Couldn't recover a temporary recording yet ({error}). Will retry next launch: {path}",
    "檢查殘留錄影暫存檔時發生錯誤：{error}": "Error while checking leftover recordings: {error}",
    "核心檢測完成": "Core check complete",
    "更新核心前的準備步驟發生錯誤：{error}": "Error while preparing the update: {error}",
    "已開啟自動感應手機連線。": "Auto-detect on.",
    "已關閉自動感應手機連線。": "Auto-detect off.",
    "掃描手機失敗：{error}": "Scan failed: {error}",
    "掃描完成：目前未偵測到已連線的 Android 手機。": "Scan complete: no Android phones connected.",
    "偵測到 {count} 台安卓手機：{names}": "Found {count} Android phone(s): {names}",
    "尚未選擇任何 USB 手機，無法切換無線模式。": "No USB phone selected; can't switch to Wi-Fi.",
    "已開啟截圖與錄影資料夾：{path}": "Opened captures folder: {path}",
    "無法開啟資料夾：{error}": "Couldn't open the folder: {error}",
    "停止 AirPlay 接收器時發生錯誤：{error}": "Error while stopping the AirPlay receiver: {error}",
    "已選定電腦螢幕錄影區域：{region}": "Recording area selected: {region}",
    "已偵測到 {count} 組麥克風：{names}": "Found {count} microphone(s): {names}",
    "已變更截圖與錄影儲存資料夾：{path}": "Save folder changed: {path}",
    "自訂儲存資料夾不存在或沒有寫入權限（{path}），已自動回退至預設目錄：{default}": "The custom save folder is missing or not writable ({path}). Using the default folder: {default}",
    # ── 程式一鍵更新 ──
    "檢查程式更新": "Check for App Updates",
    "有新版本 {version}": "Update to {version}",
    "程式正在結束中，無法更新。": "QPhoneMirror is closing and can't update now.",
    "電腦螢幕錄影正在進行或封裝中，請等待完成後再更新程式。": "A screen recording is in progress or being saved. Update after it finishes.",
    "安卓投影正在進行中，請先按下「停止投影」再更新程式。": "Android mirroring is running. Click Stop before updating.",
    "AirPlay 接收器正在執行中，請先按下「停止接收」再更新程式。": "The AirPlay receiver is running. Click Stop before updating.",
    "核心正在下載中，請等待完成後再更新程式。": "A core is downloading. Update after it finishes.",
    "正在關閉程式並更新到 {version}...": "Closing QPhoneMirror and updating to {version}...",
    "無法啟動更新程式：{error}": "Couldn't start the updater: {error}",
    "無法啟動更新程式：{error}\n原本的程式沒有變動，可改到下載頁手動下載新版。": "Couldn't start the updater: {error}\nNothing was changed. You can download the new version from the download page instead.",
    "程式已從 {old} 更新到 {new}，核心與設定都已保留。": "Updated from {old} to {new}. Cores and settings were kept.",
    "已更新到 {new}！\n已安裝的核心、設定，以及截圖與錄影檔都已保留，可以直接使用。": "Updated to {new}!\nYour installed cores, settings, screenshots and recordings were kept. You're ready to go.",
    "更新到 {new} 沒有完成，程式已還原為 {old}，可以照常使用。\n原因：{error}\n可以稍後再試一次，或到下載頁手動下載新版。": "The update to {new} didn't finish, so QPhoneMirror was restored to {old} and works as before.\nReason: {error}\nTry again later, or download the new version from the download page.",
    "正在下載新版 {version}...": "Downloading {version}...",
    "驗證完成，正在解壓縮新版...": "Verified. Extracting the new version...",
    "新版已準備完成。": "The new version is ready.",
    "檢查更新失敗（HTTP {code}）。": "Couldn't check for updates (HTTP {code}).",
    "無法辨識最新版的版本號：{tag}": "Unrecognized version number: {tag}",
    "找不到新版的免安裝版壓縮檔，請改到下載頁手動下載。": "The portable ZIP for the new version wasn't found. Please download it from the download page.",
    "找不到新版的 SHA-256 驗證碼，為了安全不會自動安裝，請改到下載頁手動下載。": "No SHA-256 checksum was found for the new version, so it won't be installed automatically. Please download it from the download page.",
    "新版壓縮檔內找不到 QPhoneMirror.exe，已停止更新。": "QPhoneMirror.exe wasn't found in the new ZIP. The update was stopped.",
    "無法連線到 GitHub 檢查更新，請確認網路連線後再試一次。（{error}）": "Couldn't reach GitHub to check for updates. Check your internet connection and try again. ({error})",
    "下載新版失敗：{error}": "Download failed: {error}",
    "解壓縮新版失敗：{error}": "Couldn't extract the new version: {error}",
    "GitHub 回傳的更新資訊格式不正確，請稍後再試。": "GitHub returned unexpected update information. Please try again later.",
    "新版壓縮檔內容異常，已停止更新。": "The new ZIP looks wrong. The update was stopped.",
    "更新沒有開始，原本的程式沒有變動，可以稍後再按一次「立即更新」。": (
        "The update didn't start and nothing was changed. You can click Update Now again later."
    ),
    "已取消更新。": "Update canceled.",
    "正在向 GitHub 檢查最新版本...": "Checking GitHub for the latest version...",
    "你使用的已經是最新版本，不需要更新。": "You're already on the latest version.",
    "檢查更新：目前已是最新版本（{version}）。": "Update check: already on the latest version ({version}).",
    "發現新版本：{latest}（目前版本 {version}）。": "New version available: {latest} (you have {version}).",
    "更新中...": "Updating...",
    "開始一鍵更新：{version} → {latest}": "Starting update: {version} → {latest}",
    "目前版本：{version}": "Current version: {version}",
    "一鍵更新只會替換程式本體；已安裝的核心、設定，以及截圖與錄影檔都會保留，不必重新下載核心。": "Updating replaces only the app itself. Your installed cores, settings, screenshots and recordings are kept, so there's no need to download the cores again.",
    "程式啟動時自動檢查新版本（每天最多一次）": "Check for updates when QPhoneMirror starts (at most once a day)",
    "稍後再說": "Later",
    "前往下載頁": "Download Page",
    "立即更新": "Update Now",
    "正在取消下載...": "Canceling the download...",
    "正在檢查更新，請稍候...": "Checking for updates, please wait...",
    "目前已是最新版本": "You're up to date",
    "目前版本：{version}（GitHub 最新版：{latest}）": "Current version: {version} (latest on GitHub: {latest})",
    "發現新版本 {version}": "New version {version} available",
    "目前版本：{version}　→　最新版本：{latest}": "Current version: {version}  →  Latest: {latest}",
    "（請按「前往下載頁」查看這一版的更新說明。）": "(Click Download Page to see what's new in this version.)",
    "目前是從原始碼執行，無法自動更新；請按「前往下載頁」下載新版。": "Running from source code, so automatic updates aren't available. Click Download Page to get the new version.",
    "按下「立即更新」後會自動下載、驗證並重新開啟程式，大約需要 1 分鐘。": "Update Now downloads and verifies the new version, then reopens QPhoneMirror. It takes about a minute.",
    "正在清理上次更新留下的暫存檔，請稍候幾秒再按一次。": "Cleaning up files from the last update. Please try again in a few seconds.",
    "程式所在的資料夾無法寫入（例如放在 Program Files、防寫隨身碟，或電腦有還原保護），無法自動更新。請按「前往下載頁」手動下載新版。": "QPhoneMirror's folder can't be written to (for example, it's in Program Files, on a write-protected USB drive, or the PC has restore protection), so it can't update itself. Click Download Page to download the new version.",
    "取消": "Cancel",
    "新版已下載並驗證完成，程式即將關閉並自動更新，完成後會自動重新開啟。": "The new version was downloaded and verified. QPhoneMirror will now close, update and reopen automatically.",
    "新版 {latest} 已下載並驗證完成，準備關閉程式並替換。": "{latest} was downloaded and verified. Closing QPhoneMirror to replace it.",
    "自動檢查更新失敗：{error}": "Automatic update check failed: {error}",
    "自動檢查更新：目前已是最新版本（{version}）。": "Automatic update check: already on the latest version ({version}).",
    "檢查更新失敗：{error}": "Update check failed: {error}",
    "一鍵更新未完成：{error}": "Update didn't finish: {error}",
    "更新失敗，原本的程式沒有變動。": "The update failed. Nothing was changed.",
    "有程式檔案正被其他程式使用（例如防毒軟體正在掃描，或還有另一個 QPhoneMirror 視窗開著）。": "Some program files were in use by another program (for example, antivirus software was scanning them, or another QPhoneMirror window was still open).",
    "舊版程式沒有在時間內關閉。": "The previous version didn't close in time.",
    "磁碟空間不足。": "Not enough disk space.",
    "替換程式檔案時發生錯誤（詳細內容已寫入執行紀錄）。": "An error occurred while replacing the program files (details are in the log).",
}


# 「操作說明」分頁的英文版內容：依英文使用者習慣改寫，章節順序與中文版 GUIDE_CARDS 一一對應。
GUIDE_CARDS_EN: list[tuple[str, str]] = [
    (
        "1. Getting Started: Install the Cores",
        "QPhoneMirror uses three open-source cores. Click Download & Install once for each; after that, "
        "everything works offline.\n"
        "  • Android (Scrcpy + ADB): mirroring, mouse and keyboard control, screenshots and file transfer.\n"
        "  • AirPlay (UxPlay portable): the first time you start the receiver, it offers to install the Bonjour service "
        "if this PC doesn't have it (administrator rights needed, one time only).\n"
        "  • Recorder (FFmpeg): screen recording and audio mixing.\n"
        "  • To get newer versions later, click Update in the lower-left corner. If a download fails, "
        "the current core is kept.\n"
        "  • Updating QPhoneMirror: click Check for App Updates in the lower-left corner (it also checks automatically once a day). "
        "When a new version is out, click Update Now. It downloads, verifies and reopens by itself, "
        "and your installed cores, settings, screenshots and recordings are kept.\n"
        "  • Portable: once the cores are installed, you can zip the whole folder and use it on another PC.",
    ),
    (
        "2. Android: Turn On USB Debugging and Connect by USB",
        "One-time setup. Nothing needs to be installed on the phone.\n"
        "  (1) On the phone, open Settings → About phone → Software information "
        "(on some phones, Build number is directly under About phone).\n"
        "  (2) Tap Build number 7 times and enter your PIN to unlock Developer options.\n"
        "  (3) Open Settings → Developer options and turn on USB debugging.\n"
        "  (4) Connect the phone by USB. When asked \"Allow USB debugging?\", check "
        "\"Always allow from this computer\" and tap Allow.\n"
        "  (5) With Auto-detect on, the phone appears automatically. Click Start Mirroring.",
    ),
    (
        "3. Android: Connect over Wi-Fi",
        "The phone and the PC must be on the same Wi-Fi network.\n"
        "Option A: USB → Wi-Fi (easiest)\n"
        "  (1) Connect the phone by USB and wait until it is detected.\n"
        "  (2) Click USB → Wi-Fi. When it succeeds, the [Wi-Fi] device is selected. Unplug the cable and start mirroring.\n"
        "Option B: Pairing code (Android 11 or later, no cable needed)\n"
        "  (1) On the phone, open Developer options → Wireless debugging, turn it on, "
        "and tap Pair device with pairing code.\n"
        "  (2) In QPhoneMirror, click Pair with Code, enter the pairing IP:port and the 6-digit code, then click Pair.\n"
        "  (3) Enter the IP:port shown on the Wireless debugging screen in the Wi-Fi field and click Connect.",
    ),
    (
        "4. Android Toolbox",
        "Available once the phone is connected by USB or Wi-Fi:\n"
        "  • Screenshot: saves a full-resolution PNG to your captures folder.\n"
        "  • Record while mirroring: turn on Record to MP4 while mirroring before you start. "
        "The video is saved when you close the mirror window.\n"
        "  • Send File / Install APK: send photos, PDFs or videos to the phone's Download folder. "
        "APK files are installed automatically.\n"
        "  • Remote buttons: Back, Home, Recents, Vol -, Vol + and Power.",
    ),
    (
        "5. Without USB Debugging (Smart View / Phone Link)",
        "Two options at the bottom of the Android Mirroring tab:\n"
        "Smart View (Miracast): view only, usually full screen\n"
        "  (1) Click Open Wireless Display. If the Windows Wireless Display optional feature is missing, "
        "Optional features opens: search for Wireless Display, install it and click the button again.\n"
        "  (2) On the phone, open Quick Settings, tap Smart View (or Screen Cast) and choose this PC.\n"
        "  (3) To stop, tap Smart View again and disconnect, or close the Wireless Display window.\n"
        "Phone Link: a normal window you can control with the mouse (Samsung and other supported phones)\n"
        "  (1) Click Open Phone Link and choose Android. A QR code appears.\n"
        "  (2) On the phone, tap Link to Windows in Quick Settings, sign in with the same Microsoft account and scan the code.\n"
        "  (3) After that, open the phone screen from Apps in Phone Link.\n"
        "Screenshots, file transfer and recording while mirroring aren't available in either mode. "
        "Pixel phones don't support Smart View.",
    ),
    (
        "6. iPhone / iPad: AirPlay Screen Mirroring",
        "No settings to change and nothing to install on the iPhone or iPad.\n"
        "  (1) Connect the iPhone or iPad and the PC to the same Wi-Fi network.\n"
        "  (2) On the iPhone AirPlay tab, click Download & Install the first time.\n"
        "  (3) Click Start AirPlay Receiver. The first time, if a \"Bonjour Service Required\" window appears, click Yes, "
        "then click Yes in User Account Control (administrator rights needed, one time only; on school or work PCs, "
        "ask your IT staff).\n"
        "  (4) Open Screen Mirroring on the iPhone or iPad:\n"
        "      ① Swipe down from the top-right corner (where the battery icon is) to open Control Center.\n"
        "      ② Tap the icon with two overlapping rectangles. That's Screen Mirroring.\n"
        "      ③ Choose \"uxplay-windows\" from the list (or the name you set). Video and sound start right away.\n"
        "      ④ The first time, if Windows Firewall asks on the PC, click Allow.\n"
        "  Screen Mirroring is in Control Center, not in the Settings app. If the icon isn't there, touch and hold "
        "an empty spot in Control Center (or tap + in the top-left corner) → Add a Control → search for Screen Mirroring.\n"
        "  If the PC isn't in the list: make sure the iPhone and the PC are on the same Wi-Fi. School or work Wi-Fi "
        "sometimes blocks devices from finding each other; try home Wi-Fi or a phone hotspot instead.\n"
        "  The iPhone can only be mirrored, not controlled with the PC's mouse: AirPlay only sends the picture and sound "
        "to the PC, so operate the iPhone itself (only Android phones can be controlled with the PC's mouse).\n"
        "  If the status stays at \"AirPlay receiver is off\", the Bonjour service usually wasn't installed (you clicked No, "
        "declined User Account Control, or don't have administrator rights). Click Start AirPlay Receiver again and allow the install.\n"
        "  Landscape view: turn off Rotation Lock in Control Center on the iPhone, then turn the phone sideways. "
        "Apps that support landscape (videos, slides, games) switch to landscape automatically. "
        "The Home Screen stays portrait on most iPhones.\n"
        "  If it says the AirPlay core closed right after starting: the core settings usually have a mistake "
        "(for example, a space in the device name). QPhoneMirror fixes them and restarts the receiver automatically. "
        "If it still won't start, click Reset Core Settings to restore the defaults.\n"
        "  Advanced: to always rotate the picture by 90 degrees on the PC, right-click the uxplay-windows icon in the "
        "system tray → Edit UxPlay Arguments (Advanced). At the end of the same line, add a space and -r R (rotate right) "
        "or -r L (rotate left), for example \"-n uxplay-windows -nh -r R\", then click Stop and start the receiver again. "
        "The device name can't contain spaces. To undo it, click Reset Core Settings.",
    ),
    (
        "7. Screen Recorder",
        "Record anything on your PC from the Screen Recorder tab, with or without a phone.\n"
        "  • Capture area: Full screen, Window (follows the selected window and works with most "
        "hardware-accelerated apps) or Select Area.\n"
        "  • Audio: record system audio (off by default), your microphone, or both. Both tracks are mixed automatically.\n"
        "  • Quality: three quality levels at 30 or 60 FPS. Change Folder sets where screenshots and recordings are saved.\n"
        "  • Pause / Resume: click Pause while recording; nothing is recorded while paused. Click Resume to continue. "
        "When you stop, the parts are joined into one MP4 automatically.\n"
        "  • Floating timer: once recording starts, a small timer appears in the top-right corner of the screen with "
        "Pause and Stop buttons. It doesn't show up in the recording.\n"
        "  • Turn on \"Minimize this window when recording starts\" to send QPhoneMirror to the taskbar so it doesn't "
        "cover what you're recording.\n"
        "  • Always finish with Stop & Save so the MP4 file is written correctly.",
    ),
    (
        "8. Shortcuts and FAQ",
        "Android mirror window shortcuts\n"
        "  • Alt + F: full screen    • Alt + O: turn the phone screen off (Alt + Shift + O turns it back on)\n"
        "  • Alt + H or middle-click: Home    • Alt + B or right-click: Back    • Alt + Up / Down: volume\n"
        "  • Alt + Left / Right: rotate the mirrored picture 90 degrees (the phone itself doesn't rotate)\n"
        "  • Alt + R: ask the phone to switch between portrait and landscape (the app must support it; "
        "most home screens are portrait only)\n"
        "  To always mirror in landscape, set Orientation on the Android tab to Rotate right 90° or Rotate left 90°. "
        "Recordings are rotated too.\n"
        "FAQ\n"
        "  • Phone not found: use a data cable (not a charge-only cable), turn on USB debugging and tap Allow on the phone.\n"
        "  • Wi-Fi connection fails: make sure the phone and PC are on the same network and Windows Firewall "
        "isn't blocking QPhoneMirror.\n"
        "  • Netflix recordings are black with sound only: Netflix, Disney+ and similar services use DRM, which blocks "
        "all screen recorders. This is expected. Web pages, slides, tutorials and mirrored phones record normally.\n"
        "  • Need details on an error, such as a missing microphone: click View Log in the lower-left corner.",
    ),
    (
        "9. Security: USB Debugging and Banking Apps",
        "Some banking and trading apps show a warning while USB debugging is on. This is a routine security notice; "
        "it doesn't mean your phone is infected.\n"
        "  • Strangers can't use it remotely: every new computer must be approved on the unlocked phone.\n"
        "  • Good habit: turn USB debugging off when you're not mirroring and back on when you need it. "
        "It takes seconds, and computers you approved are remembered.\n"
        "  • Choose \"Always allow\" only on your own PC. Avoid unknown public USB charging ports, turn off "
        "Wireless debugging on public Wi-Fi, and use Revoke USB debugging authorizations to clear old approvals.\n"
        "  • Rather not turn on debugging at all? Use Open Wireless Display or Open Phone Link, see section 5.",
    ),
]
