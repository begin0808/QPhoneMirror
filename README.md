# QPhoneMirror

**繁體中文** | [English](README.en.md)

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011%20(64--bit)-0078D6?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-1B825B?style=flat-square)](LICENSE)
[![Release](https://img.shields.io/badge/Version-V20261215--2-C93B62?style=flat-square)](https://github.com/begin0808/QPhoneMirror/releases)

**QPhoneMirror** 是一款專為 Windows 設計的**免費、開源、免安裝**跨平台手機投影與高畫質電腦螢幕錄影工具，介面支援**繁體中文與英文**。

- **完全免費、無廣告、無浮水印、手機端不須安裝任何 App**
- **一鍵自動下載核心**：首次使用時一鍵從官方 GitHub 下載對應開源核心（Scrcpy / UxPlay / FFmpeg），完成後即可永久離線使用；之後也能從左下角「更新核心」個別更新為官方最新版
- **一鍵更新程式**：有新版時左下角會顯示「有新版本」，按「立即更新」就會自動下載、驗證 SHA-256 並重新開啟；已安裝的核心、設定與錄影檔都會保留，不必重新下載核心
- **中英雙語介面**：首次啟動依 Windows 顯示語言自動選擇，也可從左下角「主題與語言」切換（重新啟動後套用）
- **三套高對比主題即時切換**：櫻花薄荷・可愛清新 ／ 森林燕麥・北歐清新 ／ 星空軟糖・柔和夜色（全介面按鈕與文字皆達 WCAG ≥ 4.5:1 清晰對比）

![QPhoneMirror 三套高對比質感主題展示](assets/screenshots/07_themes_showcase.png)

---

## 核心功能一覽

### 1. 安卓手機投影（Android USB ＋ Wi-Fi 無線）
- **有線即插即用**：自動感應手機連線，投影同時支援電腦滑鼠與鍵盤直接操控手機，支援 Android 11+ 原生音訊同步與投影時關閉手機實體螢幕省電。
- **畫面方向**：可固定把投影畫面向右／向左旋轉 90 度（同步錄影也會套用）；投影中也能按 `Alt + ←／→` 旋轉畫面、`Alt + R` 讓手機切換直向／橫向。
- **兩種 Wi-Fi 無線投影**：
  - **插線轉無線**：USB 接上後一鍵切換 Wi-Fi 無線 ADB，拔線即可無線操作。
  - **免插線 6 位數配對碼（Android 11+）**：手邊沒傳輸線也能直接配對連線。
- **快捷工具箱與虛擬遙控**：一鍵擷取原解析度 PNG 截圖、投影時同步錄製 MP4（支援優雅結束完整寫入檔尾）、有線／無線批次傳送檔案至手機 `Download` 資料夾與自動安裝 `.apk`、虛擬導航鍵（返回／主畫面／多工切換／音量／螢幕開關）。
- **免開啟 USB 偵錯備援通道**：一鍵開啟 Windows 原生無線投影（Miracast / Smart View，未安裝「無線顯示器」時會引導安裝），或開啟可用滑鼠操作的「手機連結」。

### 2. 蘋果 iPhone / iPad AirPlay 無線投影
- **一鍵安裝攜帶版核心**：自動由開源專案下載 Windows 64 位元攜帶版 AirPlay 接收器，不必另外下載 Apple Bonjour 或 iTunes，亦支援手動匯入 `.zip`。
- **第一次啟動需安裝 Bonjour 服務**：電腦若沒有 Bonjour 服務，接收器第一次啟動時會跳出「Bonjour Service Required」視窗詢問是否安裝，請按 Yes 並允許系統管理員權限（只需一次）。
- **操作超直覺**：啟動接收服務後，於 iPhone / iPad 控制中心點選「螢幕鏡像輸出」即可同步畫面與聲音。
- **橫向畫面**：在 iPhone 關閉「螢幕方向鎖定」再把手機打橫，支援橫向的 App（影片、簡報、遊戲）投影畫面會自動變橫向。

### 3. 高畫質電腦螢幕錄影（獨立運作，不限手機投影時使用）
- **三種錄影範圍**：
  - **全螢幕錄製**（鎖定主螢幕，多螢幕環境不拼接變形）
  - **指定程式視窗錄製**（直接單選運作中的程式或手機投影視窗，一般硬體加速程式也能正常錄製；Netflix 等受版權保護的串流影片除外）
  - **滑鼠框選錄影區域**（支援多螢幕負座標拖曳框選）
- **雙軌聲音無損混音**：可獨立開關「錄製電腦系統聲音（WASAPI 內錄，預設關閉）」與「錄製麥克風旁白（支援耳機麥克風）」，錄影中途若耳機斷線會自動補靜音，絕不截斷影片。
- **暫停／繼續與浮動計時視窗**：錄影中可隨時暫停、繼續，暫停期間不會錄進影片，停止後自動無損接合為單一 MP4。螢幕右上角的浮動計時視窗會顯示錄影時間並提供暫停與停止按鈕，而且不會出現在錄出的影片中；開始錄影時可自動縮小主視窗（安卓投影同步錄影時也會顯示計時視窗）。
- **音畫精準同步**：實際量測 FFmpeg 擷取第一個畫面的時間，自動校正聲音與畫面的起點差。
- **資料保護機制**：原子封裝輸出、混流失敗自動保留完整純畫面影片，暫停後的各段若無法接合會分段保存；程式意外被強制結束時，下次啟動會自動救回錄影（含聲音），並支援自訂儲存資料夾。
- **黑畫面提示**：錄到幾乎全黑的畫面（例如受版權保護的串流影片）時，停止錄影後會主動說明原因。

### 4. 內建完整操作說明與獨立執行紀錄視窗
- 左側內建 9 大章節「操作說明」（含 USB 偵錯安全性說明，支援滑鼠反白選取與右鍵複製），並提供獨立彈出式「執行紀錄」視窗方便檢視連線明細與快速排查。

---

## 快速開始

### 一般使用者（下載免安裝版，免裝 Python）
1. 前往本專案的 [Releases 頁面](https://github.com/begin0808/QPhoneMirror/releases) 下載最新版的 `QPhoneMirror_Vxxxxxxxx_Win64_Portable.zip`。
2. 解壓縮至任意資料夾（例如 `D:\Tools\QPhoneMirror`），點兩下 `QPhoneMirror.exe` 即可使用。
3. 首次使用各分頁時，點選畫面上方的 **「一鍵下載並安裝核心」** 即可自動完成環境設定。
4. 日後想換成官方最新版核心時，按下左下角 **「更新核心」** 即可個別重新下載；下載失敗時原本的核心保持不變。
5. 程式本身有新版時，按下左下角 **「檢查程式更新」** →「立即更新」即可（程式每天也會自動檢查一次），核心不必重新下載。

> **檔案安全檢查**
> 每個版本的 [Releases 頁面](https://github.com/begin0808/QPhoneMirror/releases)都附有 SHA-256 校驗碼與 VirusTotal 掃描報告連結。
> 最新版 V20261215-2 的掃描結果為 **0 / 65**（沒有任何防毒引擎判定有問題）：[檢視 VirusTotal 報告](https://www.virustotal.com/gui/file/1b1ac1a6f260abe83d0e56397b89561128ef68c4175ce49aea99928b3c425150)

> **關於 Windows Defender SmartScreen 提示**
> 由於個人開源專案未購買商業程式碼簽章憑證，首次執行 `QPhoneMirror.exe` 時 Windows 可能會顯示「Windows 已保護您的電腦」藍色提示。
> 你可以點選 **「其他資訊」→「仍要執行」**；本專案的程式碼也全部公開在 GitHub，可隨時檢視。

---

## 常見問題與安全性說明（FAQ）

### Q1：安卓手機開啟「USB 偵錯」有安全性風險嗎？為什麼股票／銀行 App 會跳提醒？
- **不會憑空被遠端入侵**：單純開啟「USB 偵錯」不會讓網路駭客直接入侵手機。現代 Android 具備金鑰授權機制，接到任何新電腦時都必須**先解鎖手機，且由你親手點選「允許」**才能建立連線。
- **為什麼金融／股票 App 會跳提醒**：台灣的銀行與券商下單 App 依金融資安檢測規範，啟動時會檢查系統是否開啟「USB 偵錯」，以防範詐騙誘導操作或程式側錄；跳出提醒屬正常防護提示，**並不代表手機中毒**。
- **最安心的日常使用建議**：
  1. **用完就關**：平常沒有要投影時，把「USB 偵錯」關掉即可避免股票／銀行 App 跳提醒；要用 QPhoneMirror 時再打開（只要 3 秒、免重開機，先前對自己電腦的授權紀錄仍會保留）。
  2. **外出與公共網路守則**：只在**自己的私人電腦**勾選「一律允許這台電腦」；外出充電盡量使用自備充電器或行動電源，避免直插不明公用 USB 孔；於公共 Wi-Fi 環境建議關閉「無線偵錯」。若曾授權過他人電腦，可在「開發人員選項」中點選 **「撤銷 USB 偵錯授權」** 一鍵清除。
  3. **免開啟 USB 偵錯替代方案**：若只想投放畫面觀看、不想開啟開發人員選項，可直接使用「安卓手機投影」最下方的 **「開啟無線投影接收」**（Smart View，只能觀看）或 **「開啟手機連結」**（一般視窗，可用滑鼠操作，三星等支援機型）。

### Q2：為什麼電腦偵測不到安卓手機，或 Wi-Fi 無法連線？
- **有線偵測不到**：請確認使用的 USB 線具備資料傳輸功能（非純充電線），且手機已開啟「USB 偵錯」並點選「允許」。
- **無線連不上**：請確認手機與電腦連接在同一個 Wi-Fi 網段，且 Windows 防火牆未封鎖 QPhoneMirror。
- **排查詳細原因**：點選主視窗左下角「檢視執行紀錄」，即可檢視完整連線與錯誤明細。

### Q3：AirPlay 接收器一直顯示「目前未啟動」，或 iPhone 搜尋不到電腦？
- **先確認已按下「開啟 AirPlay 接收服務」**：「目前未啟動」也是還沒按下按鈕時的預設狀態。
- **允許安裝 Bonjour 服務**：第一次啟動時會跳出「Bonjour Service Required」視窗，請按 **Yes**，並在「使用者帳戶控制」視窗按 **「是」**。若選了 No／否，或電腦沒有系統管理員權限，接收器會自動關閉，狀態又變回「目前未啟動」；學校或公司電腦請找資訊人員協助安裝一次。AirPlay 分頁的「Bonjour 服務」欄位會顯示目前是否已安裝。
- **允許防火牆存取**：若跳出 Windows 防火牆提示，請允許存取，並確認 iPhone 與電腦連接在同一個 Wi-Fi 網路。
- **顯示「AirPlay 核心啟動後很快就結束了」**：通常是核心參數寫錯，例如在系統匣「Edit UxPlay Arguments」把裝置名稱打成有空格，或換行加參數。V20261215-2 以後的版本會在開啟接收器前自動修正並重新開啟；仍無法開啟時，按 AirPlay 分頁的 **「重設核心參數」** 即可恢復預設值（原本的設定會自動備份）。

### Q4：怎麼更新到新版？核心要重新下載嗎？
- **V20261215 以後的版本**：按下左下角 **「檢查程式更新」**，有新版時按 **「立即更新」**，程式會自動下載、驗證 SHA-256、替換並重新開啟，大約 1 分鐘。只會替換程式本體，`bin`（核心）、`config`（設定）、`captures`（截圖與錄影）都會保留；更新失敗時會自動還原舊版。
- **從更早的版本手動更新（只需要這一次）**：下載新版並解壓縮後，把舊版資料夾裡的 `bin` 和 `config` 兩個資料夾複製到新版資料夾（`captures` 也可以一起複製），就不用重新下載核心，設定也會保留。
- **無法自動更新時**：程式放在 `Program Files`、防寫隨身碟，或電腦有還原保護時，程式沒辦法替換自己的檔案，請按「前往下載頁」用上面的手動方式更新。

### Q5：為什麼錄製 Netflix 等串流影片時只有聲音，畫面卻是全黑？
- **屬正常現象，並非程式故障**：Netflix、Disney+、Apple TV+ 等串流平台的影片受數位版權（DRM）保護，播放時畫面會走 Windows 的受保護影像路徑，所有螢幕錄影軟體（包含 OBS、Xbox Game Bar）擷取到的都是黑畫面。
- **三種錄影範圍結果相同**：「全螢幕錄製」、「指定程式視窗錄製」與「滑鼠框選錄影區域」都無法擷取受保護的影片畫面。
- **可正常錄製的內容**：一般網頁、簡報、軟體操作教學、線上會議，以及手機投影視窗皆不受影響。

---

## 開源致謝與授權聲明

QPhoneMirror 本身程式碼與打包檔**不包含任何第三方核心執行檔**，所有外部工具均由使用者點選後直接向以下開源專案官方發布庫下載。誠摯感謝所有優秀的開源專案：

- **[Genymobile / scrcpy](https://github.com/Genymobile/scrcpy)** — Android 投影與控制核心（Apache-2.0 License）
- **[FDH2 / UxPlay](https://github.com/FDH2/UxPlay)** 與 **[leapbtw / uxplay-windows](https://github.com/leapbtw/uxplay-windows)** — Apple AirPlay 接收器與 Windows 攜帶版核心（GPL-3.0 License）
- **[FFmpeg](https://ffmpeg.org/)** / **[BtbN / FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds)** — 高畫質電腦螢幕錄影與音訊混流核心（GPL License）
- **[CustomTkinter](https://github.com/TomSchimansky/CustomTkinter)** — 現代化 Python 桌面介面框架（MIT License）
- **[SoundCard](https://github.com/bastibe/SoundCard)** — Windows WASAPI 系統聲音內錄與麥克風擷取（BSD-3-Clause License）
- **Pillow / psutil / requests / numpy** — 影像繪製、系統程序管理與網路串流支援

本專案原始碼採用 **[MIT License](LICENSE)** 釋出。

---

## 作者與交流

- **工作室**：[Studio0808 智造實驗室](https://begin0808.github.io/studio0808/)
- **Facebook**：[https://www.facebook.com/begin.li.1/](https://www.facebook.com/begin.li.1/)
- **贊助與支持**：[請我喝杯咖啡（Buy Me a Coffee）](https://buymeacoffee.com/studio0808)
- **問題回報與建議**：歡迎於 [GitHub Issues](https://github.com/begin0808/QPhoneMirror/issues) 留言，若遇到連線或錄影問題，請一併點選程式左下角「檢視執行紀錄 → 複製全部」附上紀錄內容以利快速協助！
