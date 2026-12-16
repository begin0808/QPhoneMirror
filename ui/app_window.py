"""QPhoneMirror 主視窗框架（極簡大空間版・執行紀錄獨立彈窗・左下角整合主題風格）。"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox
import webbrowser
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import customtkinter as ctk
import psutil

from config.settings import (
    APP_NAME,
    APP_VERSION,
    COPYRIGHT_YEAR,
    FACEBOOK_URL,
    STUDIO_NAME,
    STUDIO_URL,
    SettingsManager,
    get_app_dir,
    get_default_captures_dir,
    resolve_captures_dir,
)
from config.i18n import LANG_ZH, LANGUAGE_DISPLAY_NAMES, get_language, is_english, tr
from config.themes import (
    CJK_FONT_FAMILY,
    CORNER_BTN,
    CORNER_CARD,
    CORNER_INPUT,
    FONT_FAMILY,
    get_theme,
    get_theme_display_name,
    get_theme_display_names,
    get_theme_id_by_display_name,
)
from core.android_engine import AndroidEngine
from core.binary_manager import BinaryManager
from core.ios_engine import IOSEngine
from core.screen_recorder import ScreenRecorderEngine
from core import updater
from ui.components.app_update_dialog import AppUpdateDialog
from ui.components.clean_option_menu import CleanOptionMenu
from ui.components.core_update_dialog import CoreUpdateDialog
from ui.components.log_console import LogWindowManager
from ui.icons import create_facebook_icon, create_menu_icons
from ui.tab_android import AndroidTab
from ui.tab_guide import GuideTab
from ui.tab_ios import IOSTab
from ui.tab_recorder import RecorderTab


class QPhoneMirrorApp(ctk.CTk):
    """QPhoneMirror 跨平台手機投影主視窗。"""

    def __init__(self) -> None:
        super().__init__()

        self.settings = SettingsManager()
        self.binary_manager = BinaryManager()
        self.android_engine = AndroidEngine(self.binary_manager)
        self.ios_engine = IOSEngine(self.binary_manager)
        self.recorder_engine = ScreenRecorderEngine(self.binary_manager)

        self.current_theme_id = self.settings.get("theme", "pastel_cute")
        self.theme: Dict[str, Any] = get_theme(self.current_theme_id)
        ctk.set_appearance_mode(self.theme["appearance_mode"])

        self.title(f"{APP_NAME} {tr('跨平台手機投影工具')} {APP_VERSION}")
        self.geometry("1020x740")
        self.minsize(900, 640)
        self._try_set_icon()

        # 僅於左側選單使用高解析全彩圖示（另含左下角版權列 FB 圖示）
        self._menu_icons = create_menu_icons()
        self._fb_icon = create_facebook_icon(16)

        # 獨立彈出式執行紀錄管理器（不佔用主畫面底部高度）
        self.log_manager = LogWindowManager(self, theme=self.theme)

        self._active_tab = "android"
        self._closing = False
        self._restart_requested = False
        self._build_layout()
        self.core_update = CoreUpdateDialog(
            self,
            binary_manager=self.binary_manager,
            theme=self.theme,
            log_cb=self.log_manager.append,
            block_reason=self._core_update_block_reason,
            before_install=self._before_core_install,
            tab_lookup=lambda key: {
                "android": self.tab_android,
                "ios": self.tab_ios,
                "recorder": self.tab_recorder,
            }.get(key),
            on_installed=self._recheck_all_cores,
        )
        self.app_update = AppUpdateDialog(
            self,
            theme=self.theme,
            settings=self.settings,
            log_cb=self.log_manager.append,
            block_reason=self._app_update_block_reason,
            on_ready=self._begin_self_update,
        )
        self._update_available: Optional[str] = None
        self._apply_theme_all()
        self._refresh_sidebar_status()

        # CustomTkinter 在 Windows 下預設會於 mainloop() 才顯示視窗，
        # 切勿於 __init__ 手動呼叫 withdraw()，直接於此計算正中央座標即可無閃爍置中顯示。
        self._center_on_screen(1020, 740)

        if self.binary_manager.check_status().android_ready:
            self.after(400, self.tab_android.scan_devices)

        # 背景清理上次異常結束殘留的下載暫存檔，並救回未完成封裝的錄影
        self.after(1500, self._startup_housekeeping)
        # 一鍵更新：顯示上次更新結果，並於啟動後自動檢查新版本（每天最多一次）
        self.after(800, self._handle_update_result)
        self.after(6000, self._auto_check_update)

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _startup_housekeeping(self) -> None:
        """於背景執行緒清除殘留暫存檔並救回上次被強制結束的錄影，完成後於錄影分頁提示。"""

        def _worker() -> None:
            try:
                self.binary_manager.cleanup_stale_temp_files()
                if getattr(self.binary_manager, "last_restored_cores", None):
                    # 還原了上次更新到一半的核心：更新側邊欄與各分頁的核心狀態
                    self.after(0, self._recheck_all_cores)
            except Exception:
                pass

            recovered = []
            try:
                dirs = [resolve_captures_dir(), get_default_captures_dir()]
                recovered = self.recorder_engine.recover_orphan_recordings(dirs, log_cb=self.log_manager.append)
            except Exception as exc:
                self.log_manager.append(tr("檢查殘留錄影暫存檔時發生錯誤：{error}", error=exc))

            if not recovered:
                return
            names = tr("、").join(p.name for p in recovered[:3])
            if len(recovered) > 3:
                names += tr(" 等 {count} 個檔案", count=len(recovered))
            notice = tr(
                "已救回上次程式未正常結束時的錄影：{names}（可按「開啟錄影資料夾」查看，影片最後約 2 秒可能遺失）。",
                names=names,
            )

            def _show() -> None:
                try:
                    if not self._closing and not self.recorder_engine.is_busy():
                        self.tab_recorder.status_lbl.configure(text=notice)
                except Exception:
                    pass

            try:
                self.after(0, _show)
            except Exception:
                pass

        threading.Thread(target=_worker, daemon=True).start()

    def _center_on_screen(self, logical_w: int, logical_h: int) -> None:
        """讀取 Windows 實際實體工作區（排除工作列），將視窗精準置於螢幕正中央。"""
        self.update_idletasks()
        scale = max(1.0, float(self._get_window_scaling()))
        phys_w = max(self.winfo_width(), int(logical_w * scale))
        phys_h = max(self.winfo_height(), int(logical_h * scale))

        wa_left, wa_top, wa_right, wa_bottom = (
            0,
            0,
            int(self.winfo_screenwidth() * scale),
            int(self.winfo_screenheight() * scale),
        )
        if sys.platform == "win32":
            try:
                rect = wintypes.RECT()
                # SPI_GETWORKAREA = 0x0030，取得不含工作列的實際實體像素範圍
                if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                    wa_left, wa_top, wa_right, wa_bottom = rect.left, rect.top, rect.right, rect.bottom
                else:
                    wa_right = ctypes.windll.user32.GetSystemMetrics(0)
                    wa_bottom = ctypes.windll.user32.GetSystemMetrics(1)
            except Exception:
                pass

        # 考量 Windows 標題列外框高度（約 32px）
        titlebar_h = int(32 * scale)
        x = wa_left + max(0, (wa_right - wa_left - phys_w) // 2)
        y = wa_top + max(0, (wa_bottom - wa_top - phys_h - titlebar_h) // 2)
        tk.Tk.geometry(self, f"+{x}+{y}")

    def _try_set_icon(self) -> None:
        candidates = [
            get_app_dir() / "assets" / "qphonemirror.ico",
            Path(__file__).resolve().parent.parent / "assets" / "qphonemirror.ico",
        ]
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.insert(0, Path(meipass) / "assets" / "qphonemirror.ico")

        for candidate in candidates:
            if candidate.is_file():
                try:
                    self.iconbitmap(str(candidate))
                    return
                except Exception:
                    pass

    def _build_layout(self) -> None:
        # ── 主體區域（上下多餘列皆已移除，最大垂直空間留給右側主操作區） ──
        self.body_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.body_frame.pack(fill="both", expand=True, padx=12, pady=(10, 10))

        # 左側圓角選單欄（頂部 QPhoneMirror，底部整合核心狀態、主題風格與版權宣告）
        self.sidebar = ctk.CTkFrame(self.body_frame, width=212, corner_radius=CORNER_CARD, border_width=2)
        self.sidebar.pack(side="left", fill="y", padx=(0, 10))
        self.sidebar.pack_propagate(False)

        self.brand_title = ctk.CTkLabel(
            self.sidebar,
            text=APP_NAME,
            font=(FONT_FAMILY, 20, "bold"),
            anchor="center",
        )
        self.brand_title.pack(fill="x", padx=16, pady=(10, 6))

        self.brand_divider = ctk.CTkFrame(self.sidebar, height=1)
        self.brand_divider.pack(fill="x", padx=14, pady=(0, 8))

        self.nav_buttons: Dict[str, ctk.CTkButton] = {}
        nav_items = [
            ("android", "  " + tr("安卓手機投影"), self._menu_icons["android"]),
            ("ios", "  " + tr("蘋果 AirPlay"), self._menu_icons["ios"]),
            ("recorder", "  " + tr("電腦螢幕錄影"), self._menu_icons["recorder"]),
            ("guide", "  " + tr("操作說明"), self._menu_icons["guide"]),
        ]
        # 英文名稱較長（如 Android Mirroring），略縮字級以免在固定寬度的側邊欄中擠壓圖示
        nav_font_size = 13 if is_english() else 14
        for key, label, icon_img in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                image=icon_img,
                compound="left",
                height=40,
                corner_radius=CORNER_BTN,
                font=(FONT_FAMILY, nav_font_size, "bold"),
                anchor="w",
                command=lambda k=key: self._switch_tab(k),
            )
            btn.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[key] = btn

        # 左側選單最下方：版權宣告（可點選前往官網）
        self.copyright_box = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.copyright_box.pack(side="bottom", pady=(0, 8))

        self.copyright_prefix = ctk.CTkLabel(
            self.copyright_box,
            text=f"© {COPYRIGHT_YEAR} ",
            font=(FONT_FAMILY, 10),
        )
        self.copyright_prefix.pack(side="left")

        # 工作室名稱含中文，固定使用正黑體，英文介面（Segoe UI）下才不會以替代字型顯示
        self.studio_link = ctk.CTkLabel(
            self.copyright_box,
            text=STUDIO_NAME,
            font=(CJK_FONT_FAMILY, 10, "underline"),
            cursor="hand2",
        )
        self.studio_link.pack(side="left")
        self.studio_link.bind("<Button-1>", lambda _e: webbrowser.open(STUDIO_URL))

        self.fb_link = ctk.CTkLabel(
            self.copyright_box,
            text="",
            image=self._fb_icon,
            width=18,
            cursor="hand2",
        )
        self.fb_link.pack(side="left", padx=(6, 0))
        self.fb_link.bind("<Button-1>", lambda _e: webbrowser.open(FACEBOOK_URL))

        # 左下角：主題風格與介面語言切換卡
        self.theme_card = ctk.CTkFrame(self.sidebar, corner_radius=CORNER_CARD, border_width=1)
        self.theme_card.pack(side="bottom", fill="x", padx=10, pady=(0, 6))

        self.theme_lbl = ctk.CTkLabel(
            self.theme_card,
            text=tr("主題與語言"),
            font=(FONT_FAMILY, 12, "bold"),
            anchor="w",
        )
        self.theme_lbl.pack(fill="x", padx=10, pady=(6, 4))

        self.theme_var = ctk.StringVar(value=get_theme_display_name(self.current_theme_id))
        self.theme_menu = CleanOptionMenu(
            self.theme_card,
            variable=self.theme_var,
            values=get_theme_display_names(),
            height=30,
            corner_radius=CORNER_INPUT,
            font=(FONT_FAMILY, 12, "bold"),
            dropdown_font=(FONT_FAMILY, 12),
            command=self._on_theme_changed,
        )
        self.theme_menu.pack(fill="x", padx=10, pady=(0, 4))

        # 語言名稱固定以各自語言顯示，切換後需重新啟動才會套用
        self.lang_var = ctk.StringVar(value=LANGUAGE_DISPLAY_NAMES.get(get_language(), LANGUAGE_DISPLAY_NAMES[LANG_ZH]))
        self.lang_menu = CleanOptionMenu(
            self.theme_card,
            variable=self.lang_var,
            values=list(LANGUAGE_DISPLAY_NAMES.values()),
            height=30,
            corner_radius=CORNER_INPUT,
            font=(FONT_FAMILY, 12, "bold"),
            # 下拉清單同時列出「繁體中文」與「English」，固定用正黑體才能正確顯示中文
            dropdown_font=(CJK_FONT_FAMILY, 12),
            command=self._on_language_changed,
        )
        self.lang_menu.pack(fill="x", padx=10, pady=(0, 8))

        # 左下角：核心狀態與彈出執行紀錄按鈕卡
        self.status_card = ctk.CTkFrame(self.sidebar, corner_radius=CORNER_CARD, border_width=1)
        self.status_card.pack(side="bottom", fill="x", padx=10, pady=(0, 8))

        self.status_card_title = ctk.CTkLabel(
            self.status_card,
            text=tr("投影核心狀態"),
            font=(FONT_FAMILY, 12, "bold"),
            anchor="w",
        )
        self.status_card_title.pack(fill="x", padx=10, pady=(8, 4))

        self.android_core_lbl = ctk.CTkLabel(
            self.status_card,
            text=tr("Android：檢測中..."),
            font=(FONT_FAMILY, 12, "bold"),
            anchor="w",
        )
        self.android_core_lbl.pack(fill="x", padx=10, pady=1)

        self.ios_core_lbl = ctk.CTkLabel(
            self.status_card,
            text=tr("iPhone：檢測中..."),
            font=(FONT_FAMILY, 12, "bold"),
            anchor="w",
        )
        self.ios_core_lbl.pack(fill="x", padx=10, pady=1)

        self.recorder_core_lbl = ctk.CTkLabel(
            self.status_card,
            text=tr("螢幕錄影：檢測中..."),
            font=(FONT_FAMILY, 12, "bold"),
            anchor="w",
        )
        self.recorder_core_lbl.pack(fill="x", padx=10, pady=(1, 6))

        core_btn_row = ctk.CTkFrame(self.status_card, fg_color="transparent")
        core_btn_row.pack(fill="x", padx=10, pady=(0, 5))
        core_btn_row.grid_columnconfigure((0, 1), weight=1, uniform="core_btns")

        self.recheck_btn = ctk.CTkButton(
            core_btn_row,
            text=tr("重新檢測"),
            height=28,
            corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._recheck_all_cores,
        )
        self.recheck_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))

        self.update_core_btn = ctk.CTkButton(
            core_btn_row,
            text=tr("更新核心"),
            height=28,
            corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._open_core_update,
        )
        self.update_core_btn.grid(row=0, column=1, sticky="ew", padx=(3, 0))

        self.open_log_btn = ctk.CTkButton(
            self.status_card,
            text=tr("檢視執行紀錄"),
            height=28,
            corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12),
            command=self.log_manager.show,
        )
        self.open_log_btn.pack(fill="x", padx=10, pady=(0, 5))

        self.check_update_btn = ctk.CTkButton(
            self.status_card,
            text=tr("檢查程式更新"),
            height=28,
            corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12),
            command=self._open_app_update,
        )
        self.check_update_btn.pack(fill="x", padx=10, pady=(0, 8))

        # ── 右側內容分頁容器 ──
        self.content_container = ctk.CTkFrame(self.body_frame, fg_color="transparent")
        self.content_container.pack(side="right", fill="both", expand=True)

        self.tab_android = AndroidTab(
            self.content_container,
            theme=self.theme,
            settings=self.settings,
            binary_manager=self.binary_manager,
            android_engine=self.android_engine,
            log_cb=self.log_manager.append,
            on_core_updated=self._refresh_sidebar_status,
        )
        self.tab_ios = IOSTab(
            self.content_container,
            theme=self.theme,
            settings=self.settings,
            binary_manager=self.binary_manager,
            ios_engine=self.ios_engine,
            log_cb=self.log_manager.append,
            on_core_updated=self._refresh_sidebar_status,
        )
        self.tab_recorder = RecorderTab(
            self.content_container,
            theme=self.theme,
            settings=self.settings,
            binary_manager=self.binary_manager,
            recorder_engine=self.recorder_engine,
            log_cb=self.log_manager.append,
            on_core_updated=self._refresh_sidebar_status,
            on_minimize_app=self.iconify,
            on_restore_app=self._restore_window,
        )
        self.tab_guide = GuideTab(self.content_container, theme=self.theme)

        self._tabs = {
            "android": self.tab_android,
            "ios": self.tab_ios,
            "recorder": self.tab_recorder,
            "guide": self.tab_guide,
        }
        self._switch_tab("android")

    def _restore_window(self) -> None:
        self.deiconify()
        self.lift()
        self.focus_force()

    def _switch_tab(self, tab_key: str) -> None:
        self._active_tab = tab_key
        for key, frame in self._tabs.items():
            if key == tab_key:
                frame.pack(fill="both", expand=True)
            else:
                frame.pack_forget()
        self._update_nav_button_styles()

    def _update_nav_button_styles(self) -> None:
        t = self.theme
        for key, btn in self.nav_buttons.items():
            if key == self._active_tab:
                btn.configure(
                    fg_color=t["nav_active"],
                    hover_color=t["nav_active"],
                    text_color=t["text_primary"],
                    border_width=2,
                    border_color=t["accent_primary"],
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    hover_color=t["nav_hover"],
                    text_color=t["text_secondary"],
                    border_width=0,
                )

    def _on_theme_changed(self, display_name: str) -> None:
        new_id = get_theme_id_by_display_name(display_name)
        self.current_theme_id = new_id
        self.theme = get_theme(new_id)
        self.settings.set("theme", new_id)
        ctk.set_appearance_mode(self.theme["appearance_mode"])
        self._apply_theme_all()

    def _apply_theme_all(self) -> None:
        t = self.theme
        self.configure(fg_color=t["bg_main"])

        self.sidebar.configure(fg_color=t["bg_sidebar"], border_color=t["border"])
        self.brand_title.configure(text_color=t["text_primary"])
        self.brand_divider.configure(fg_color=t["border"])

        self.theme_card.configure(fg_color=t["bg_card"], border_color=t["border"])
        self.theme_lbl.configure(text_color=t["text_primary"])
        for menu in (self.theme_menu, self.lang_menu):
            menu.configure(
                fg_color=t["bg_input"],
                button_color=t["accent_secondary"],
                button_hover_color=t["accent_secondary_hover"],
                text_color=t["text_primary"],
                arrow_color=t["text_on_accent"],
                dropdown_fg_color=t["bg_card"],
                dropdown_text_color=t["text_primary"],
                dropdown_hover_color=t["nav_hover"],
            )

        self.status_card.configure(fg_color=t["bg_card"], border_color=t["border"])
        self.status_card_title.configure(text_color=t["text_primary"])
        for core_btn in (self.recheck_btn, self.update_core_btn):
            core_btn.configure(
                fg_color=t["bg_badge"],
                hover_color=t["nav_active"],
                text_color=t["text_primary"],
            )
        self.open_log_btn.configure(
            fg_color=t["bg_input"],
            hover_color=t["nav_hover"],
            text_color=t["text_secondary"],
            border_width=1,
            border_color=t["border"],
        )
        self._style_update_button()

        self.copyright_prefix.configure(text_color=t["text_secondary"])
        self.studio_link.configure(text_color=t["accent_primary_hover"])

        self._update_nav_button_styles()
        self._refresh_sidebar_status()
        self.tab_android.apply_theme(t)
        self.tab_ios.apply_theme(t)
        self.tab_recorder.apply_theme(t)
        self.tab_guide.apply_theme(t)
        self.log_manager.apply_theme(t)
        self.core_update.apply_theme(t)
        self.app_update.apply_theme(t)

    def _refresh_sidebar_status(self) -> None:
        status = self.binary_manager.check_status()
        t = self.theme

        if status.android_ready:
            self.android_core_lbl.configure(text=tr("Android：已就緒"), text_color=t["status_ok"])
        else:
            self.android_core_lbl.configure(text=tr("Android：待下載"), text_color=t["status_warn"])

        if status.ios_ready:
            self.ios_core_lbl.configure(text=tr("iPhone：已就緒"), text_color=t["status_ok"])
        else:
            self.ios_core_lbl.configure(text=tr("iPhone：待下載"), text_color=t["status_warn"])

        if status.recorder_ready:
            self.recorder_core_lbl.configure(text=tr("螢幕錄影：已就緒"), text_color=t["status_ok"])
        else:
            self.recorder_core_lbl.configure(text=tr("螢幕錄影：待下載"), text_color=t["status_warn"])

    def _recheck_all_cores(self) -> None:
        self.binary_manager.invalidate_cache()
        status = self.binary_manager.check_status(force=True)
        self._refresh_sidebar_status()
        self.tab_android.refresh_core_banner()
        self.tab_ios.refresh_environment()
        self.tab_recorder.refresh_core_banner()
        self.log_manager.append(
            f"{tr('核心檢測完成')} | {status.android_message} | {status.ios_message} | {status.recorder_message}"
        )

    def _open_core_update(self) -> None:
        if self._closing:
            return
        self.core_update.show()

    # ── 程式一鍵更新 ──
    def _open_app_update(self) -> None:
        if self._closing:
            return
        self.app_update.check_now()

    def _style_update_button(self) -> None:
        t = self.theme
        if self._update_available:
            self.check_update_btn.configure(
                text=tr("有新版本 {version}", version=self._update_available),
                fg_color=t["accent_primary"],
                hover_color=t["accent_primary_hover"],
                text_color=t["text_on_accent"],
                border_width=0,
            )
        else:
            self.check_update_btn.configure(
                text=tr("檢查程式更新"),
                fg_color=t["bg_input"],
                hover_color=t["nav_hover"],
                text_color=t["text_secondary"],
                border_width=1,
                border_color=t["border"],
            )

    def _app_update_block_reason(self) -> Optional[str]:
        if self._closing:
            return tr("程式正在結束中，無法更新。")
        if self.recorder_engine.is_busy():
            return tr("電腦螢幕錄影正在進行或封裝中，請等待完成後再更新程式。")
        if self.android_engine.is_mirroring():
            return tr("安卓投影正在進行中，請先按下「停止投影」再更新程式。")
        if self.ios_engine.is_running():
            return tr("AirPlay 接收器正在執行中，請先按下「停止接收」再更新程式。")
        if self.core_update.is_busy() or any(
            getattr(tab, "_downloading", False) for tab in (self.tab_android, self.tab_ios, self.tab_recorder)
        ):
            return tr("核心正在下載中，請等待完成後再更新程式。")
        return None

    def _begin_self_update(self, new_root: Path, version: str) -> None:
        """新版已準備好：啟動新版程式執行替換（它會等本程式關閉），接著關閉本程式。"""
        reason = self._app_update_block_reason()
        if reason:
            messagebox.showwarning(APP_NAME, reason, parent=self)
            return
        try:
            updater.launch_applier(new_root, version)
        except Exception as exc:
            self.log_manager.append(tr("無法啟動更新程式：{error}", error=exc))
            messagebox.showerror(
                APP_NAME,
                tr("無法啟動更新程式：{error}\n原本的程式沒有變動，可改到下載頁手動下載新版。", error=exc),
                parent=self,
            )
            return
        self.log_manager.append(tr("正在關閉程式並更新到 {version}...", version=version))
        self._on_close()

    def _handle_update_result(self) -> None:
        """一鍵更新後重新開啟時，顯示更新結果並清理暫存。"""
        result = updater.read_update_result()
        if result:
            to_ver, from_ver = str(result.get("to", "")), str(result.get("from", ""))
            if result.get("ok"):
                self.log_manager.append(tr("程式已從 {old} 更新到 {new}，核心與設定都已保留。", old=from_ver, new=APP_VERSION))
                messagebox.showinfo(
                    APP_NAME,
                    tr("已更新到 {new}！\n已安裝的核心、設定，以及截圖與錄影檔都已保留，可以直接使用。", new=APP_VERSION),
                    parent=self,
                )
            else:
                for line in result.get("log", []) or []:
                    self.log_manager.append(f"[Update] {line}")
                reasons = {
                    "locked": tr("有程式檔案正被其他程式使用（例如防毒軟體正在掃描，或還有另一個 QPhoneMirror 視窗開著）。"),
                    "old_running": tr("舊版程式沒有在時間內關閉。"),
                    "disk_full": tr("磁碟空間不足。"),
                }
                reason = reasons.get(str(result.get("code", "")), tr("替換程式檔案時發生錯誤（詳細內容已寫入執行紀錄）。"))
                messagebox.showwarning(
                    APP_NAME,
                    tr(
                        "更新到 {new} 沒有完成，程式已還原為 {old}，可以照常使用。\n原因：{error}\n可以稍後再試一次，或到下載頁手動下載新版。",
                        new=to_ver,
                        old=APP_VERSION,
                        error=reason,
                    ),
                    parent=self,
                )

        if updater.update_dir().exists():
            self.app_update.cleanup_running = True

            def _cleanup() -> None:
                try:
                    updater.cleanup_update_dir(wait_sec=60.0 if result else 5.0)
                finally:
                    self.app_update.cleanup_running = False

            threading.Thread(target=_cleanup, daemon=True).start()

    def _auto_check_update(self) -> None:
        if self._closing or not updater.can_self_update():
            return
        if not self.settings.get("update_auto_check", True):
            return
        try:
            last = float(self.settings.get("update_last_check", 0) or 0)
        except (TypeError, ValueError):
            last = 0.0
        if time.time() - last < 24 * 3600:
            return

        def _found(info: updater.UpdateInfo) -> None:
            if self._closing:
                return
            self._update_available = info.version
            self._style_update_button()
            if not self._has_active_jobs():
                self.app_update.show_available(info)

        self.app_update.check_in_background(_found)

    def _core_update_block_reason(self, key: str) -> Optional[str]:
        """回傳目前無法更新指定核心的原因（核心檔案正在使用中時無法替換）。"""
        if self._closing:
            return tr("程式正在結束中，無法更新核心。")
        if key == "android" and self.android_engine.is_mirroring():
            return tr("安卓投影正在進行中，請先按下「停止投影」再更新 Android 核心。")
        if key == "ios" and self.ios_engine.is_running():
            return tr("AirPlay 接收器正在執行中，請先按下「停止接收」再更新 AirPlay 核心。")
        if key == "recorder" and self.recorder_engine.is_busy():
            return tr("電腦螢幕錄影正在進行或封裝中，請等待完成後再更新 FFmpeg 核心。")
        return None

    def _before_core_install(self, key: str) -> None:
        """更新 Android 核心前先關閉本程式啟動的 adb server，否則 adb.exe 被占用無法替換。"""
        if key == "android" and self._is_own_adb_running():
            self.android_engine.kill_adb_server()

    def _is_own_adb_running(self) -> bool:
        """僅偵測由本程式 bin/scrcpy 啟動的 adb.exe，避免誤關 Android Studio 等其他工具的 adb server。"""
        scrcpy_dir = self.binary_manager.scrcpy_dir.resolve()
        try:
            for p in psutil.process_iter(["name", "exe"]):
                if (p.info.get("name") or "").lower() != "adb.exe":
                    continue
                exe_path = p.info.get("exe")
                if exe_path:
                    try:
                        if Path(exe_path).resolve().is_relative_to(scrcpy_dir):
                            return True
                    except Exception:
                        pass
        except Exception:
            pass
        return False

    # ── 介面語言切換（重新啟動後套用） ──
    def _has_active_jobs(self) -> bool:
        """是否有投影、AirPlay、錄影或核心下載正在進行（此時不自動重新啟動）。"""
        try:
            if self.recorder_engine.is_busy() or self.android_engine.is_mirroring() or self.ios_engine.is_running():
                return True
            if self.core_update.is_busy() or self.app_update.is_busy():
                return True
            return any(getattr(tab, "_downloading", False) for tab in (self.tab_android, self.tab_ios, self.tab_recorder))
        except Exception:
            return True

    def _on_language_changed(self, display_name: str) -> None:
        code = next((c for c, n in LANGUAGE_DISPLAY_NAMES.items() if n == display_name), LANG_ZH)
        if code == get_language():
            return
        self.settings.set("language", code)
        # 提示同時以兩種語言呈現，確保切換前後的使用者都看得懂
        if self._has_active_jobs():
            messagebox.showinfo(
                APP_NAME,
                "目前正在投影、錄影或下載核心，語言設定將於下次啟動時套用。\n\n"
                "Mirroring, recording or a core download is in progress. "
                "The new language will apply the next time you start QPhoneMirror.",
                parent=self,
            )
            return
        restart = messagebox.askyesno(
            APP_NAME,
            "語言設定將於重新啟動後套用。要立即重新啟動 QPhoneMirror 嗎？\n\n"
            "The new language applies after a restart. Restart QPhoneMirror now?",
            parent=self,
        )
        if restart:
            self._restart_requested = True
            self._on_close()

    def _relaunch_app(self) -> None:
        """啟動一個新的 QPhoneMirror（打包版需重設 PyInstaller 環境變數，新程序才會獨立載入）。"""
        try:
            if getattr(sys, "frozen", False):
                cmd = [sys.executable]
            else:
                cmd = [sys.executable, str(Path(__file__).resolve().parent.parent / "main.py")]
            env = dict(os.environ)
            env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
            subprocess.Popen(cmd, cwd=str(get_app_dir()), env=env, close_fds=True)
        except Exception:
            pass

    def _finalize_destroy(self) -> None:
        self.log_manager.shutdown()
        if self._restart_requested:
            self._relaunch_app()
        try:
            self.destroy()
        except Exception:
            pass

    def _on_close(self) -> None:
        """關閉主視窗前安全停止定時器、錄影／合成與子程序；收尾期間鎖住介面避免重複操作。"""
        if self._closing:
            return

        recording_busy = self.recorder_engine.is_busy()
        if recording_busy:
            confirm = messagebox.askyesno(
                tr("正在錄製或封裝電腦螢幕影片"),
                tr("目前正在錄製或合成電腦螢幕影片，關閉前將自動安全完成 MP4 儲存。\n確定要結束並關閉程式嗎？"),
                parent=self,
            )
            if not confirm:
                return

        self._closing = True
        self.tab_android.stop_polling()
        self.tab_recorder.stop_timer_only()
        # 安卓同步錄影的浮動計時視窗也改為「儲存中」，收尾期間不再跳秒、按鈕也不能再按
        try:
            self.tab_android.record_indicator.set_saving()
        except Exception:
            pass

        own_adb_running = self._is_own_adb_running()
        has_active_jobs = (
            recording_busy
            or self.android_engine.is_mirroring()
            or self.ios_engine.is_running()
            or own_adb_running
        )
        if not has_active_jobs:
            self._finalize_destroy()
            return

        self.title(f"{APP_NAME} — {tr('正在安全儲存與結束，請稍候...')}")
        # 收尾期間隱藏主內容區並顯示提示，避免使用者於背景收尾時再觸發新錄影或投影
        try:
            self.body_frame.pack_forget()
            closing_lbl = ctk.CTkLabel(
                self,
                text=tr(
                    "正在安全封裝錄影與結束背景連線，完成後將自動關閉視窗，請稍候...\n（長時間錄影的影音合成可能需要數分鐘，請勿強制結束程式）"
                ),
                font=(FONT_FAMILY, 14, "bold"),
                text_color=self.theme["text_primary"],
            )
            closing_lbl.pack(expand=True)
        except Exception:
            pass

        def _step(action: Callable[[], None]) -> None:
            # 每個步驟各自保護：前一步出錯也不影響後面關閉投影、AirPlay 與 ADB
            try:
                action()
            except Exception:
                pass

        def _stop_recorder() -> None:
            if self.recorder_engine.is_recording():
                self.recorder_engine.stop_recording(log_cb=self.log_manager.append)
            elif self.recorder_engine.is_busy():
                # 不設上限：合成本身已有依錄影長度計算的逾時（最長 2 倍錄影時間 + 120 秒），
                # 若在此提前放棄等待，長時間錄影會在合成途中被結束程式中斷。
                self.recorder_engine.wait_until_idle(timeout=None)

        def _stop_android() -> None:
            if self.android_engine.is_mirroring():
                self.android_engine.stop_all(log_cb=self.log_manager.append)

        def _stop_airplay() -> None:
            if self.ios_engine.is_running():
                self.ios_engine.stop_airplay(log_cb=self.log_manager.append)

        def _stop_adb() -> None:
            if own_adb_running:
                self.android_engine.kill_adb_server()

        def _cleanup_worker() -> None:
            try:
                for action in (_stop_recorder, _stop_android, _stop_airplay, _stop_adb):
                    _step(action)
            finally:
                try:
                    self.after(0, self._finalize_destroy)
                except Exception:
                    pass

        threading.Thread(target=_cleanup_worker, daemon=True).start()
