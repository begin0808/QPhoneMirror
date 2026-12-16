"""QPhoneMirror 完整操作說明分頁（支援滑鼠選取、Ctrl+C 與右鍵複製文字）。"""

from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont
from typing import Any, Dict, List, Tuple

import customtkinter as ctk

from config.i18n import is_english, tr
from config.themes import CORNER_CARD, FONT_FAMILY
from ui.components.auto_wrap import copy_textbox_selection, enable_auto_wrap, enable_textbox_wrap

GUIDE_CARDS: List[Tuple[str, str]] = [
    (
        "1. 首次使用：三大功能核心皆支援「一鍵下載並安裝」",
        "QPhoneMirror 採輕量化架構，三項核心僅需在首次使用時各點一次「一鍵下載並安裝核心」，完成後皆可永久離線使用：\n"
        "  • 安卓投影核心（Scrcpy + ADB）：自動安裝至 bin/scrcpy，支援有線與無線投影、滑鼠鍵盤操作、截圖與傳檔。\n"
        "  • 蘋果 AirPlay 核心（UxPlay 攜帶版）：自動安裝至 bin/uxplay。第一次開啟接收器時，若電腦沒有 Bonjour 服務會詢問是否安裝（需要系統管理員權限，只需一次）。\n"
        "  • 電腦螢幕錄影核心（FFmpeg）：自動提取 ffmpeg.exe 至 bin/ffmpeg，支援高畫質 MP4 錄製與雙軌音訊合成。\n"
        "  • 更新核心：日後想換成官方最新版時，按下左下角「更新核心」即可個別重新下載；下載失敗時原本的核心保持不變。\n"
        "  • 更新程式：按下左下角「檢查程式更新」（程式每天也會自動檢查一次），有新版時按「立即更新」，會自動下載、驗證並重新開啟；已安裝的核心、設定，以及截圖與錄影檔都會保留。\n"
        "  ※ 若需將軟體複製給其他電腦使用，只要先在自己電腦完成核心下載，再整個資料夾壓縮分享即可開箱即用。",
    ),
    (
        "2. 安卓手機：首次開啟「USB 偵錯」與有線投影",
        "只需要設定一次，手機端完全不須安裝任何程式：\n"
        "  (1) 打開手機「設定」→ 進入「關於手機」→「軟體資訊」（部分廠牌直接位於關於手機內）。\n"
        "  (2) 找到「版本號碼」，連續快速點選 7 下，輸入解鎖密碼後即啟用開發人員模式。\n"
        "  (3) 回到設定主頁最下方，進入「開發人員選項」→ 開啟「USB 偵錯」。\n"
        "  (4) 用 USB 傳輸線接上電腦，手機彈出「允許 USB 偵錯嗎？」時，勾選「一律允許這台電腦」並點選「允許」。\n"
        "  (5) 程式開啟「自動感應手機連線」時會自動跳出手機型號，直接按下「開始投影」即可用滑鼠鍵盤操作手機。",
    ),
    (
        "3. 安卓手機：兩種 Wi-Fi 無線投影方式（插線轉無線 ／ 免插線配對碼）",
        "方式 A — 插線轉無線（最推薦，步驟最少）：\n"
        "  (1) 確認手機與電腦連接同一個 Wi-Fi 網路，先接上 USB 線並確認已偵測到手機。\n"
        "  (2) 按下「插線轉無線」，顯示成功後程式會自動選取 [Wi-Fi] 裝置，拔除傳輸線即可直接開始無線投影。\n"
        "方式 B — 免插線 6 位數配對碼（Android 11 以上，手邊沒線也能連）：\n"
        "  (1) 於手機「開發人員選項 → 無線偵錯」開啟開關，點進「使用配對碼配對裝置」。\n"
        "  (2) 在「安卓手機投影」按下「免插線配對碼設定」，輸入配對 IP:連接埠與 6 位數配對碼並按下「執行配對」。\n"
        "  (3) 配對成功後，在「Wi-Fi 重連」輸入無線偵錯主畫面的 IP:連接埠並按下「連線 Wi-Fi」即完成連線。",
    ),
    (
        "4. 安卓快捷工具箱：截圖、手機純畫面錄影、無線傳檔與虛擬遙控",
        "手機完成有線或 Wi-Fi 無線連線後，可於「安卓手機投影」直接使用以下工具：\n"
        "  • 手機畫面截圖：按下即擷取手機原解析度 PNG 圖片，自動存至設定好的儲存資料夾。\n"
        "  • 投影同步錄影：開啟步驟 2 的「投影時同步錄製 MP4 影片」再開始投影，關閉投影視窗即自動存檔（錄製手機純畫面）。\n"
        "  • 傳送檔案 / 安裝 APK：支援一次多選電腦照片、PDF 或影片，透過有線或無線直接傳進手機「下載 (Download)」資料夾；若選擇 .apk 檔案則自動安裝。\n"
        "  • 虛擬遙控列：直接點選「返回、主畫面、多工切換、音量 -、音量 +、螢幕開關」操作手機。",
    ),
    (
        "5. 免開啟 USB 偵錯的替代方案（Smart View／手機連結）",
        "不想進入開發人員選項時，可使用「安卓手機投影」最下方的兩種方式：\n"
        "【Smart View（Miracast）】只能觀看，畫面通常為全螢幕\n"
        "  (1) 按下「開啟無線投影接收」。若電腦尚未安裝 Windows「無線顯示器」選用功能，程式會開啟「選用功能」設定頁，搜尋「無線顯示器」並安裝後再按一次。\n"
        "  (2) 接收視窗開啟後，從手機螢幕上方往下滑開啟快速設定，按「Smart View」、「螢幕投放」或「無線顯示」，選擇這台電腦。\n"
        "  (3) 結束投影：在手機再按一次「Smart View」中斷連線，或關閉電腦上的接收視窗。\n"
        "【手機連結】以一般視窗顯示，可用滑鼠操作手機（三星等支援機型）\n"
        "  (1) 按下「開啟手機連結」，在電腦選「Android」，畫面會出現 QR 碼。\n"
        "  (2) 在手機的快速設定按「連結至 Windows」，登入和電腦相同的 Microsoft 帳戶並掃描 QR 碼。\n"
        "  (3) 之後在「手機連結」上方按「應用程式」，即可開啟手機畫面。\n"
        "這兩種方式都無法使用 QPhoneMirror 的截圖、傳檔與同步錄影；Google Pixel 手機不支援 Smart View。",
    ),
    (
        "6. 蘋果 iPhone / iPad：AirPlay 無線投影步驟",
        "蘋果手機與平板無須更改任何系統設定，也不用安裝任何程式：\n"
        "  (1) 確認 iPhone / iPad 與電腦連接在同一個 Wi-Fi 網路。\n"
        "  (2) 切換至「蘋果 AirPlay」分頁，首次使用按下「一鍵下載並安裝核心」完成安裝。\n"
        "  (3) 按下「開啟 AirPlay 接收服務」啟動接收器。第一次使用若跳出「Bonjour Service Required」視窗，請按 Yes，並在「使用者帳戶控制」視窗按「是」（需要系統管理員權限，只需一次；學校或公司電腦可請資訊人員協助）。\n"
        "  (4) 在 iPhone / iPad 打開「螢幕鏡像輸出」：\n"
        "      ① 從螢幕右上角（電量圖示那裡）往下滑，打開「控制中心」。\n"
        "      ② 找兩個重疊長方形的圖示，就是「螢幕鏡像輸出」，點一下。\n"
        "      ③ 清單裡選「uxplay-windows」（改過裝置名稱的話，選你改的名稱），畫面與聲音即刻同步。\n"
        "      ④ 電腦第一次出現 Windows 防火牆提示時，請按「允許」。\n"
        "  ※ 「螢幕鏡像輸出」在控制中心，不在「設定」App 裡。控制中心沒有這個圖示時，在控制中心空白處長按（或按左上角「＋」）→「加入控制項」→ 搜尋「螢幕鏡像輸出」加回來。\n"
        "  ※ 清單裡看不到電腦：請確認 iPhone 和電腦連同一個 Wi-Fi；學校或公司的 Wi-Fi 有時會封鎖裝置互相搜尋，可改用家裡的 Wi-Fi 或手機熱點。\n"
        "  ※ iPhone 只能投影，無法用電腦滑鼠控制：AirPlay 只會把畫面和聲音傳到電腦，請直接在 iPhone 上操作（安卓手機才能用電腦滑鼠控制）。\n"
        "  ※ 若狀態一直顯示「AirPlay 接收器目前未啟動」：通常是 Bonjour 服務沒有安裝成功（詢問視窗按了 No、使用者帳戶控制選了「否」，或沒有系統管理員權限），請再按一次「開啟 AirPlay 接收服務」並允許安裝。\n"
        "  ※ 想要橫向畫面：請先在 iPhone「控制中心」關閉「螢幕方向鎖定」，再把手機打橫。影片、簡報、遊戲等支援橫向的 App，投影畫面會自動變成橫向（多數 iPhone 的主畫面只能直向）。\n"
        "  ※ 若顯示「AirPlay 核心啟動後很快就結束了」：通常是核心參數寫錯（例如裝置名稱中間有空格）。QPhoneMirror 會自動修正並重新開啟；仍無法開啟時，請按「重設核心參數」恢復預設值。\n"
        "  ※ 進階：想讓電腦上的畫面固定旋轉 90 度，可在右下角系統匣的 uxplay-windows 圖示按右鍵 →「Edit UxPlay Arguments (Advanced)」，在同一行最後面加上一個空格和 -r R（向右轉）或 -r L（向左轉），例如「-n uxplay-windows -nh -r R」，再按「停止接收」後重新開啟接收器即可套用；裝置名稱中間不能有空格。想恢復原狀時，按「重設核心參數」即可。",
    ),
    (
        "7. 高畫質電腦螢幕錄影（全螢幕、指定程式視窗、框選區域與雙軌收音）",
        "不限於手機投影時使用，隨時可切換至「電腦螢幕錄影」分頁錄製任何電腦操作與教學影片：\n"
        "  • 三種錄影範圍：可選擇「全螢幕錄製」、「指定程式視窗錄製（自動偵測並鎖定開啟中的視窗，一般硬體加速程式也能正常錄製）」或「滑鼠框選錄影區域」。\n"
        "  • 雙軌聲音收錄：可獨立勾選「錄製電腦系統聲音（電腦播放的音效與線上會議對方聲音，預設關閉）」與「錄製麥克風旁白（支援耳機麥克風）」，兩者同時開啟會自動無損混音。\n"
        "  • 畫質與存檔位置：提供極致／標準／輕量三段清晰度、30/60 FPS 更新率，並可自由「變更儲存資料夾」（同步套用於所有截圖與錄影）。\n"
        "  • 暫停／繼續：錄影中可按「暫停」，暫停期間的畫面不會錄進影片；按「繼續」接著錄，停止後會自動接合成一個 MP4。\n"
        "  • 浮動計時視窗：開始錄影後，螢幕右上角會出現小小的計時視窗，顯示錄影時間並可直接暫停或停止；它不會被錄進影片裡。\n"
        "  • 勾選「開始錄影時自動縮小本視窗」，開始錄影時 QPhoneMirror 主視窗會自動縮到工作列，不會擋住要錄的畫面。\n"
        "  • 結束錄影時請按下「停止並儲存 MP4」，系統會完整封裝影片檔尾，確保相容於各大播放器與社群傳送。",
    ),
    (
        "8. 鍵盤快捷鍵與常見問題快速排解（FAQ）",
        "【安卓投影視窗常用快捷鍵】\n"
        "  • Alt + F ：切換全螢幕顯示　　• Alt + O ：關閉手機實體螢幕省電（Alt + Shift + O 重新點亮）\n"
        "  • Alt + H 或滑鼠中鍵 ：回到手機主畫面　　• Alt + B 或滑鼠右鍵 ：返回上一頁　　• Alt + 上 / 下鍵 ：調整手機音量\n"
        "  • Alt + ← / → ：把投影畫面向左／向右旋轉 90 度（只轉電腦上的畫面，手機不動）\n"
        "  • Alt + R ：請手機切換直向／橫向（需 App 支援；多數手機桌面只能直向）\n"
        "  ※ 想每次投影都固定橫向：在「安卓手機投影」的「畫面方向」選擇「向右轉 90°」或「向左轉 90°」，同步錄影也會跟著旋轉。\n"
        "【常見問題排解】\n"
        "  • 找不到安卓手機：請確認傳輸線支援資料傳輸（非純充電線），且手機已開啟 USB 偵錯並點選「允許」。\n"
        "  • 無線連線失敗：請確認手機與電腦在同一個 Wi-Fi 網段，且 Windows 防火牆未封鎖 QPhoneMirror。\n"
        "  • 錄製 Netflix 等串流影片只有聲音、畫面全黑：Netflix、Disney+ 等平台的影片受數位版權（DRM）保護，播放畫面會阻擋所有螢幕錄影軟體擷取，屬正常現象，並非程式故障；一般網頁、簡報、教學操作與手機投影畫面皆可正常錄製。\n"
        "  • 錄影找不到麥克風或想看詳細錯誤：可點選左側「檢視執行紀錄」開啟獨立紀錄視窗，快速查看連線與收音明細。",
    ),
    (
        "9. 安全性說明：開啟「USB 偵錯」與銀行／證券 App 提醒",
        "部分使用者開啟「USB 偵錯」後，打開股票下單或行動銀行 App 時會看到系統提醒，這是金融資安規範的例行提示，不代表手機中毒或已被入侵：\n"
        "  • 不會憑空遭遠端駭客入侵：Android 具有連線授權保護，接到任何新電腦時，手機必須先解鎖並由你親手點選「允許」才能連線。\n"
        "  • 建議日常習慣（最安心）：平常不投影時可關閉「USB 偵錯」，要用 QPhoneMirror 前再開啟（3 秒即完成、免重開機，且對自己電腦的授權紀錄會保留）。\n"
        "  • 外出與公共網路守則：只在「自己的私人電腦」勾選一律允許；外出充電避免直插不明公用 USB 孔；在公共 Wi-Fi 環境請關閉「無線偵錯」。若曾授權過他人電腦，可於開發人員選項點選「撤銷 USB 偵錯授權」一鍵清除。\n"
        "  • 免開 USB 偵錯替代方案：若只想投放手機畫面觀看、不想受金融 App 提醒干擾，可改用「安卓手機投影」最下方的「開啟無線投影接收」或「開啟手機連結」（見第 5 章）。",
    ),
]


def _guide_cards() -> List[Tuple[str, str]]:
    """依介面語言回傳說明內容；英文版章節數不符時退回中文版，避免缺章。"""
    if is_english():
        from config.locale_en import GUIDE_CARDS_EN

        if len(GUIDE_CARDS_EN) == len(GUIDE_CARDS):
            return GUIDE_CARDS_EN
    return GUIDE_CARDS


class GuideTab(ctk.CTkScrollableFrame):
    """完整操作說明分頁（內文支援滑鼠反白選取、Ctrl+C 複製與右鍵選單複製）。"""

    def __init__(self, master, theme: Dict[str, Any], **kwargs) -> None:
        super().__init__(master, corner_radius=0, **kwargs)
        self._theme = theme
        self._cards: List[Tuple[ctk.CTkFrame, ctk.CTkLabel, ctk.CTkTextbox]] = []
        self._build_ui()
        self.apply_theme(theme)

    def _build_ui(self) -> None:
        self.title_lbl = ctk.CTkLabel(
            self,
            text=tr("操作說明"),
            font=(FONT_FAMILY, 19, "bold"),
            anchor="w",
        )
        self.title_lbl.pack(fill="x", padx=12, pady=(0, 1))

        self.subtitle_lbl = ctk.CTkLabel(
            self,
            text=tr("完整功能使用教學與常見問題排解（以下說明文字皆可直接用滑鼠反白選取或按右鍵複製）。"),
            font=(FONT_FAMILY, 12),
            anchor="w",
            wraplength=730,
            justify="left",
        )
        enable_auto_wrap(self.subtitle_lbl)
        self.subtitle_lbl.pack(fill="x", padx=12, pady=(0, 8))

        for header, body in _guide_cards():
            card = ctk.CTkFrame(self, corner_radius=CORNER_CARD, border_width=2)
            card.pack(fill="x", padx=12, pady=(0, 8))

            h_lbl = ctk.CTkLabel(
                card,
                text=header,
                font=(FONT_FAMILY, 14, "bold"),
                anchor="w",
                wraplength=700,
                justify="left",
            )
            enable_auto_wrap(h_lbl)
            h_lbl.pack(fill="x", padx=14, pady=(8, 3))

            body_box = ctk.CTkTextbox(
                card,
                font=(FONT_FAMILY, 12),
                wrap="word",
                border_width=0,
                corner_radius=0,
                activate_scrollbars=False,
                height=72,
            )
            enable_textbox_wrap(body_box, body, on_rewrap=lambda tb=body_box: self._fit_textbox_height(tb))
            self._make_selectable_readonly(body_box)
            body_box.pack(fill="x", padx=12, pady=(0, 6))

            body_box.bind("<Configure>", lambda _e, tb=body_box: self._fit_textbox_height(tb))
            self.after(60, lambda tb=body_box: self._fit_textbox_height(tb))

            self._cards.append((card, h_lbl, body_box))

    def _make_selectable_readonly(self, tb: ctk.CTkTextbox) -> None:
        """讓 CTkTextbox 維持唯讀但完全支援滑鼠選取、Ctrl+C、Ctrl+A 與右鍵複製。"""
        inner: tk.Text = tb._textbox

        def _on_key(event: tk.Event) -> str | None:
            ctrl = bool(event.state & 0x4)
            if ctrl and event.keysym.lower() in ("c", "a"):
                return None
            if event.keysym in (
                "Left",
                "Right",
                "Up",
                "Down",
                "Home",
                "End",
                "Prior",
                "Next",
                "Shift_L",
                "Shift_R",
                "Control_L",
                "Control_R",
            ):
                return None
            return "break"

        def _show_context_menu(event: tk.Event) -> None:
            menu = tk.Menu(inner, tearoff=0)
            menu.add_command(label=tr("複製選取文字"), command=lambda: self._copy_selection(inner))
            menu.add_command(label=tr("全選此段說明"), command=lambda: inner.tag_add("sel", "1.0", "end-1c"))
            try:
                menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        inner.bind("<Key>", _on_key)
        inner.bind("<Button-3>", _show_context_menu)
        inner.bind("<Button-2>", lambda _e: "break")
        inner.bind("<MouseWheel>", self._on_child_mousewheel)

    def _on_child_mousewheel(self, event: tk.Event) -> str:
        try:
            self._parent_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        except Exception:
            pass
        return "break"

    @staticmethod
    def _copy_selection(inner: tk.Text) -> None:
        copy_textbox_selection(inner)

    @staticmethod
    def _fit_textbox_height(tb: ctk.CTkTextbox) -> None:
        """依據字型實際行高、換行行數與 Windows DPI 縮放精準計算高度，底部僅保留約一行留白。"""
        try:
            inner: tk.Text = tb._textbox
            res = inner.count("1.0", "end", "displaylines")
            display_lines = int(res[0]) if isinstance(res, tuple) else int(res or 1)
            linespace = max(16, tkfont.Font(font=inner.cget("font")).metrics("linespace"))
            scale = max(1.0, float(tb._get_widget_scaling()))
            new_height = max(36, int((display_lines * linespace) / scale) + 12)
            if abs(tb.cget("height") - new_height) > 2:
                tb.configure(height=new_height)
        except Exception:
            pass

    def apply_theme(self, theme: Dict[str, Any]) -> None:
        self._theme = theme
        self.configure(
            fg_color=theme["bg_main"],
            scrollbar_button_color=theme["border"],
            scrollbar_button_hover_color=theme["accent_primary"],
        )
        self.title_lbl.configure(text_color=theme["text_primary"])
        self.subtitle_lbl.configure(text_color=theme["text_secondary"])

        palette = theme.get("guide_cards", [(theme["bg_card"], theme["border"])])
        for idx, (card, h_lbl, body_box) in enumerate(self._cards):
            bg, border = palette[idx % len(palette)]
            card.configure(fg_color=bg, border_color=border)
            h_lbl.configure(text_color=theme["text_primary"])
            body_box.configure(fg_color=bg, text_color=theme["text_secondary"])
            try:
                body_box._textbox.configure(
                    selectbackground=theme["accent_primary"],
                    selectforeground=theme["text_on_accent"],
                )
            except Exception:
                pass
