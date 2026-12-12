"""QPhoneMirror 核心更新／重新安裝對話框（Scrcpy + ADB、UxPlay、FFmpeg 可個別重新下載最新版）。"""

from __future__ import annotations

import ctypes
from ctypes import wintypes
import sys
import threading
import tkinter as tk
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import customtkinter as ctk

from config.i18n import tr
from config.settings import get_app_dir
from config.themes import CORNER_BTN, CORNER_CARD, FONT_FAMILY
from core.binary_manager import BinaryManager

# (核心代號, 顯示名稱, 說明)；文字於建立視窗時才經 tr() 轉為目前語言
CORE_ROWS = (
    ("android", "安卓投影核心（Scrcpy + ADB）", "安卓手機投影、截圖、傳檔與無線連線"),
    ("ios", "蘋果 AirPlay 核心（UxPlay 攜帶版）", "iPhone / iPad 螢幕鏡像輸出"),
    ("recorder", "電腦螢幕錄影核心（FFmpeg）", "電腦螢幕錄影與影音合成"),
)


class CoreUpdateDialog:
    """以獨立小視窗列出三種核心的安裝狀態，並可個別重新下載安裝最新版。

    - block_reason(key)：回傳目前不可更新的原因（例如正在投影或錄影），None 代表可更新。
    - before_install(key)：開始下載前的準備（例如關閉本程式的 adb server，避免檔案被占用）。
    - tab_lookup(key)：回傳對應分頁，用來與分頁內的「一鍵下載」共用 _downloading 旗標，避免同時下載。
    - on_installed()：安裝成功後通知主視窗重新整理核心狀態。
    """

    def __init__(
        self,
        master: ctk.CTk,
        binary_manager: BinaryManager,
        theme: Dict[str, Any],
        log_cb: Callable[[str], None],
        block_reason: Callable[[str], Optional[str]],
        before_install: Callable[[str], None],
        tab_lookup: Callable[[str], Any],
        on_installed: Callable[[], None],
    ) -> None:
        self._master = master
        self._bm = binary_manager
        self._theme = theme
        self._log = log_cb
        self._block_reason = block_reason
        self._before_install = before_install
        self._tab_lookup = tab_lookup
        self._on_installed = on_installed

        self._busy_key: Optional[str] = None
        self._win: Optional[ctk.CTkToplevel] = None
        self._rows: Dict[str, Dict[str, Any]] = {}
        self._header_lbl: Optional[ctk.CTkLabel] = None
        self._hint_lbl: Optional[ctk.CTkLabel] = None
        self._status_lbl: Optional[ctk.CTkLabel] = None
        self._bar: Optional[ctk.CTkProgressBar] = None
        self._close_btn: Optional[ctk.CTkButton] = None

    # ── 視窗建立與顯示 ──
    def show(self) -> None:
        if self._is_open() and self._win is not None:
            self._win.deiconify()
            self._win.lift()
            self._win.focus_force()
            self.refresh()
            return

        win = ctk.CTkToplevel(self._master)
        win.title(f"QPhoneMirror - {tr('更新或重新安裝核心')}")
        win.geometry("600x430")
        win.minsize(520, 400)
        win.transient(self._master)
        self._win = win

        self._header_lbl = ctk.CTkLabel(
            win,
            text=tr("更新或重新安裝核心"),
            font=(FONT_FAMILY, 15, "bold"),
            anchor="w",
        )
        self._header_lbl.pack(fill="x", padx=16, pady=(14, 2))

        self._hint_lbl = ctk.CTkLabel(
            win,
            text=tr("會從官方發布庫下載最新版，驗證完整後才替換舊版；下載失敗時原本的核心保持不變。"),
            font=(FONT_FAMILY, 12),
            anchor="w",
            justify="left",
            wraplength=560,
        )
        self._hint_lbl.pack(fill="x", padx=16, pady=(0, 10))

        self._rows.clear()
        for key, title_zh, desc_zh in CORE_ROWS:
            title, desc = tr(title_zh), tr(desc_zh)
            card = ctk.CTkFrame(win, corner_radius=CORNER_CARD, border_width=1)
            card.pack(fill="x", padx=14, pady=(0, 8))
            text_col = ctk.CTkFrame(card, fg_color="transparent")
            text_col.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=8)
            title_lbl = ctk.CTkLabel(text_col, text=title, font=(FONT_FAMILY, 13, "bold"), anchor="w")
            title_lbl.pack(fill="x")
            state_lbl = ctk.CTkLabel(text_col, text=desc, font=(FONT_FAMILY, 11), anchor="w", justify="left")
            state_lbl.pack(fill="x")
            btn = ctk.CTkButton(
                card,
                text=tr("重新下載更新"),
                width=128,
                height=32,
                corner_radius=CORNER_BTN,
                font=(FONT_FAMILY, 12, "bold"),
                command=lambda k=key: self._start(k),
            )
            btn.pack(side="right", padx=(0, 12), pady=8)
            self._rows[key] = {"card": card, "title": title_lbl, "state": state_lbl, "btn": btn, "desc": desc}

        self._status_lbl = ctk.CTkLabel(win, text="", font=(FONT_FAMILY, 12), anchor="w", justify="left", wraplength=560)
        self._status_lbl.pack(fill="x", padx=16, pady=(2, 4))
        # 進度條在開始下載時才顯示，避免 0% 時出現孤立的小圓點
        self._bar = ctk.CTkProgressBar(win, height=8, corner_radius=8)
        self._bar.set(0)

        self._close_btn = ctk.CTkButton(
            win,
            text=tr("關閉視窗"),
            width=96,
            height=30,
            corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"),
            command=self.close,
        )
        self._close_btn.pack(side="bottom", anchor="e", padx=16, pady=(0, 12))

        win.protocol("WM_DELETE_WINDOW", self.close)
        self.apply_theme(self._theme)
        self.refresh()
        self._center(win, 600, 430)
        win.lift()
        win.focus_force()

    @staticmethod
    def _center(win: ctk.CTkToplevel, logical_w: int, logical_h: int) -> None:
        win.update_idletasks()
        scale = max(1.0, float(win._get_window_scaling()))
        phys_w = max(win.winfo_width(), int(logical_w * scale))
        phys_h = max(win.winfo_height(), int(logical_h * scale))
        wa_left, wa_top = 0, 0
        wa_right, wa_bottom = int(win.winfo_screenwidth() * scale), int(win.winfo_screenheight() * scale)
        if sys.platform == "win32":
            try:
                rect = wintypes.RECT()
                if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
                    wa_left, wa_top, wa_right, wa_bottom = rect.left, rect.top, rect.right, rect.bottom
            except Exception:
                pass
        titlebar_h = int(32 * scale)
        x = wa_left + max(0, (wa_right - wa_left - phys_w) // 2)
        y = wa_top + max(0, (wa_bottom - wa_top - phys_h - titlebar_h) // 2)
        tk.Toplevel.geometry(win, f"+{x}+{y}")

    def close(self) -> None:
        if self._is_open() and self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
        self._win = None
        self._rows.clear()
        self._header_lbl = self._hint_lbl = self._status_lbl = None
        self._bar = None
        self._close_btn = None

    def _is_open(self) -> bool:
        try:
            return self._win is not None and bool(self._win.winfo_exists())
        except Exception:
            return False

    def is_busy(self) -> bool:
        return self._busy_key is not None

    # ── 狀態顯示 ──
    @staticmethod
    def _describe(path: Optional[Path]) -> str:
        if path is None:
            return tr("尚未安裝")
        try:
            rel = Path(path).resolve().relative_to(get_app_dir().resolve())
            return tr("已安裝：{path}", path=rel.as_posix())
        except Exception:
            return tr("使用系統既有版本：{path}", path=path)

    def refresh(self) -> None:
        if not self._is_open():
            return
        status = self._bm.check_status(force=True)
        paths = {
            "android": status.scrcpy_path if status.android_ready else None,
            "ios": status.uxplay_path if status.ios_ready else None,
            "recorder": status.ffmpeg_path if status.recorder_ready else None,
        }
        for key, row in self._rows.items():
            installed = paths.get(key) is not None
            row["state"].configure(text=f"{row['desc']}{tr('｜')}{self._describe(paths.get(key))}")
            label = tr("重新下載更新") if installed else tr("下載安裝")
            if self._busy_key == key:
                row["btn"].configure(state="disabled", text=tr("下載安裝中..."))
            else:
                row["btn"].configure(state="disabled" if self._busy_key else "normal", text=label)

    def _set_status(self, text: str) -> None:
        if self._is_open() and self._status_lbl is not None:
            self._status_lbl.configure(text=text)

    def _set_progress(self, value: float) -> None:
        if self._is_open() and self._bar is not None:
            if not self._bar.winfo_ismapped() and self._status_lbl is not None:
                self._bar.pack(fill="x", padx=16, pady=(0, 8), after=self._status_lbl)
            self._bar.set(max(0.0, min(1.0, value)))

    def _safe_after(self, callback: Callable[[], None]) -> None:
        def _guarded() -> None:
            try:
                callback()
            except Exception:
                pass

        try:
            self._master.after(0, _guarded)
        except Exception:
            pass

    # ── 下載安裝流程 ──
    def _start(self, key: str) -> None:
        if self._busy_key is not None:
            return
        reason = self._block_reason(key)
        tab = self._tab_lookup(key)
        if reason is None and tab is not None and getattr(tab, "_downloading", False):
            reason = tr("分頁內的一鍵下載正在進行中，請等待完成。")
        if reason:
            self._set_status(reason)
            return

        try:
            self._before_install(key)
        except Exception as exc:
            self._log(tr("更新核心前的準備步驟發生錯誤：{error}", error=exc))

        self._busy_key = key
        if tab is not None:
            tab._downloading = True
        self._set_progress(0.02)
        self._set_status(tr("正在準備下載..."))
        self.refresh()

        downloader = {
            "android": self._bm.download_scrcpy,
            "ios": self._bm.download_uxplay,
            "recorder": self._bm.download_ffmpeg,
        }[key]

        def _progress(val: float, text: str) -> None:
            self._safe_after(lambda v=val, t=text: (self._set_progress(v), self._set_status(t)))

        def _worker() -> None:
            ok, msg = False, tr("下載安裝發生未預期的錯誤。")
            try:
                ok, msg = downloader(progress_cb=_progress, log_cb=self._log)
            except Exception as exc:
                msg = tr("下載安裝失敗：{error}", error=exc)

            def _done() -> None:
                self._busy_key = None
                if tab is not None:
                    tab._downloading = False
                self._set_progress(1.0 if ok else 0.0)
                self._set_status(msg)
                self.refresh()
                try:
                    self._on_installed()
                except Exception:
                    pass

            self._safe_after(_done)

        threading.Thread(target=_worker, daemon=True).start()

    # ── 主題換色 ──
    def apply_theme(self, theme: Dict[str, Any]) -> None:
        self._theme = theme
        if not self._is_open() or self._win is None:
            return
        t = theme
        self._win.configure(fg_color=t["bg_main"])
        if self._header_lbl:
            self._header_lbl.configure(text_color=t["text_primary"])
        if self._hint_lbl:
            self._hint_lbl.configure(text_color=t["text_secondary"])
        if self._status_lbl:
            self._status_lbl.configure(text_color=t["text_primary"])
        if self._bar:
            self._bar.configure(fg_color=t["bg_input"], progress_color=t["accent_primary"])
        for row in self._rows.values():
            row["card"].configure(fg_color=t["bg_card"], border_color=t["border"])
            row["title"].configure(text_color=t["text_primary"])
            row["state"].configure(text_color=t["text_secondary"])
            row["btn"].configure(
                fg_color=t["accent_primary"],
                hover_color=t["accent_primary_hover"],
                text_color=t["text_on_accent"],
                text_color_disabled=t["text_secondary"],
            )
        if self._close_btn:
            self._close_btn.configure(fg_color=t["bg_badge"], hover_color=t["nav_active"], text_color=t["text_primary"])
