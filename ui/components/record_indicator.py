"""錄影中的浮動計時視窗：顯示錄影時間、停止按鈕與存檔結果。

- 膠囊形、永遠在最上層、可拖曳，預設位於螢幕右上角。
- 以 Windows「排除擷取」設定隱藏於所有螢幕錄影之外（自己的螢幕看得到，錄出的影片裡沒有）。
- 停止後顯示「儲存中…」，完成後顯示結果並保留視窗，由使用者自行關閉；
  開始下一段錄影時沿用同一個視窗並重新計時。
"""

from __future__ import annotations

import ctypes
import sys
import time
import tkinter as tk
from ctypes import wintypes
from typing import Any, Callable, Dict, Optional

import customtkinter as ctk

from config.i18n import tr
from config.themes import FONT_FAMILY

# Windows 10 2004 起支援：視窗不會出現在任何螢幕擷取結果中
WDA_EXCLUDEFROMCAPTURE = 0x11
TIME_FONT_FAMILY = "Consolas"

STATE_HIDDEN = "hidden"
STATE_RECORDING = "recording"
STATE_SAVING = "saving"
STATE_DONE = "done"
STATE_FAILED = "failed"


def format_elapsed(seconds: float) -> str:
    total = int(max(0.0, seconds))
    hrs, rem = divmod(total, 3600)
    mins, secs = divmod(rem, 60)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"


def _shift_color(hex_color: str) -> str:
    """回傳與指定顏色幾乎相同的顏色，作為透明色鍵（圓角邊緣的混色才不會出現明顯色環）。"""
    try:
        value = hex_color.lstrip("#")
        r, g, b = int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)
        b = b - 1 if b > 0 else b + 1
        return f"#{r:02X}{g:02X}{b:02X}"
    except Exception:
        return "#010203"


def _work_area() -> Optional[tuple[int, int, int, int]]:
    if sys.platform != "win32":
        return None
    try:
        rect = wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            return rect.left, rect.top, rect.right, rect.bottom
    except Exception:
        pass
    return None


class RecordingIndicator:
    """單一錄影來源（電腦螢幕或手機同步錄影）的浮動計時視窗。"""

    def __init__(
        self,
        master: tk.Misc,
        source_label: str,
        on_stop: Callable[[], None],
        on_open_folder: Callable[[], None],
        slot: int = 0,
        on_tick: Optional[Callable[[str], None]] = None,
    ) -> None:
        self._master = master
        self._source_label = source_label
        self._on_stop = on_stop
        self._on_open_folder = on_open_folder
        self._on_tick = on_tick
        self._slot = slot
        self._theme: Optional[Dict[str, Any]] = None
        self._win: Optional[ctk.CTkToplevel] = None
        self._state = STATE_HIDDEN
        self._start_ts = 0.0
        self._final_elapsed = 0.0
        self._tick_job: Optional[str] = None
        self._blink_on = True
        self._drag_origin: Optional[tuple[int, int, int, int]] = None
        self._placed = False
        self._status_override: Optional[str] = None

    # ── 對外狀態 ──
    @property
    def state(self) -> str:
        return self._state

    @property
    def is_recording(self) -> bool:
        return self._state == STATE_RECORDING

    def elapsed_seconds(self) -> float:
        if self._state == STATE_RECORDING:
            return time.monotonic() - self._start_ts
        return self._final_elapsed

    def elapsed_text(self) -> str:
        return format_elapsed(self.elapsed_seconds())

    # ── 狀態切換 ──
    def start(self) -> None:
        """開始（或重新開始）計時；視窗已開著時直接沿用並歸零。"""
        self._start_ts = time.monotonic()
        self._final_elapsed = 0.0
        self._status_override = None
        self._state = STATE_RECORDING
        self._ensure_window()
        self._render()
        self._schedule_tick()

    def set_saving(self) -> None:
        if self._state != STATE_RECORDING:
            return
        self._final_elapsed = time.monotonic() - self._start_ts
        self._state = STATE_SAVING
        self._render()

    def set_done(self, ok: bool, status_text: Optional[str] = None) -> None:
        """顯示存檔結果，視窗保留到使用者自行關閉。"""
        if self._state == STATE_HIDDEN:
            return
        if self._state == STATE_RECORDING:
            self._final_elapsed = time.monotonic() - self._start_ts
        self._state = STATE_DONE if ok else STATE_FAILED
        self._status_override = status_text
        self._render()

    def close(self) -> None:
        self._state = STATE_HIDDEN
        self._cancel_tick()
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
        self._win = None
        self._placed = False

    def apply_theme(self, theme: Dict[str, Any]) -> None:
        self._theme = theme
        if self._win is not None:
            self._apply_colors()

    # ── 視窗建構 ──
    def _ensure_window(self) -> None:
        if self._win is not None:
            try:
                if self._win.winfo_exists():
                    self._win.deiconify()
                    self._win.lift()
                    return
            except Exception:
                pass
        win = ctk.CTkToplevel(self._master)
        win.withdraw()
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        self._win = win

        self.pill = ctk.CTkFrame(win, corner_radius=22, border_width=2)
        self.pill.pack()
        row = ctk.CTkFrame(self.pill, fg_color="transparent")
        row.pack(padx=(14, 8), pady=6)

        self.dot = ctk.CTkLabel(row, text="●", font=(FONT_FAMILY, 16), width=16)
        self.dot.pack(side="left", padx=(0, 6))
        self.source_lbl = ctk.CTkLabel(row, text=self._source_label, font=(FONT_FAMILY, 11))
        self.source_lbl.pack(side="left", padx=(0, 6))
        self.status_lbl = ctk.CTkLabel(row, text="", font=(FONT_FAMILY, 12, "bold"))
        self.status_lbl.pack(side="left", padx=(0, 8))
        self.time_lbl = ctk.CTkLabel(row, text="00:00:00", font=(TIME_FONT_FAMILY, 16, "bold"), width=86)
        self.time_lbl.pack(side="left", padx=(0, 8))

        self.stop_btn = ctk.CTkButton(
            row,
            text="■ " + tr("停止"),
            width=70,
            height=28,
            corner_radius=14,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._handle_stop,
        )
        self.folder_btn = ctk.CTkButton(
            row,
            text=tr("開啟資料夾"),
            width=90,
            height=28,
            corner_radius=14,
            font=(FONT_FAMILY, 12, "bold"),
            command=self._on_open_folder,
        )
        self.close_btn = ctk.CTkButton(
            row,
            text="×",
            width=28,
            height=28,
            corner_radius=14,
            font=(FONT_FAMILY, 16, "bold"),
            command=self.close,
        )

        for widget in (self.pill, row, self.dot, self.source_lbl, self.status_lbl, self.time_lbl):
            widget.bind("<ButtonPress-1>", self._drag_start, add="+")
            widget.bind("<B1-Motion>", self._drag_move, add="+")

        if self._theme:
            self._apply_colors()
        win.deiconify()
        win.update_idletasks()
        self._exclude_from_capture()

    def _exclude_from_capture(self) -> None:
        if sys.platform != "win32" or self._win is None:
            return
        try:
            hwnd = int(self._win.wm_frame(), 16)
            ctypes.windll.user32.SetWindowDisplayAffinity(wintypes.HWND(hwnd), WDA_EXCLUDEFROMCAPTURE)
        except Exception:
            pass

    def _apply_colors(self) -> None:
        theme = self._theme
        if not theme or self._win is None:
            return
        key = _shift_color(theme["bg_card"])
        try:
            self._win.configure(fg_color=key)
            self._win.attributes("-transparentcolor", key)
        except Exception:
            pass
        self.pill.configure(fg_color=theme["bg_card"], border_color=theme["border"], bg_color=key)
        self.source_lbl.configure(text_color=theme["text_secondary"])
        self.time_lbl.configure(text_color=theme["text_primary"])
        self.stop_btn.configure(
            fg_color=theme["accent_secondary"],
            hover_color=theme["accent_secondary_hover"],
            text_color=theme["text_on_accent"],
            text_color_disabled=theme["text_on_accent"],
        )
        self.folder_btn.configure(
            fg_color=theme["accent_info"],
            hover_color=theme["accent_info_hover"],
            text_color=theme["text_on_accent"],
        )
        self.close_btn.configure(
            fg_color=theme["bg_badge"],
            hover_color=theme["border"],
            text_color=theme["text_primary"],
        )
        self._render()

    # ── 畫面更新 ──
    def _render(self) -> None:
        if self._win is None:
            return
        theme = self._theme or {}
        state = self._state
        status_text = {
            STATE_RECORDING: tr("錄影中"),
            STATE_SAVING: tr("儲存中…"),
            STATE_DONE: tr("已儲存完成"),
            STATE_FAILED: tr("儲存失敗"),
        }.get(state, "")
        if state in (STATE_DONE, STATE_FAILED) and self._status_override:
            status_text = self._status_override
        dot_color = {
            STATE_RECORDING: theme.get("status_err", "#C2354B") if self._blink_on else theme.get("bg_card", "#FFFFFF"),
            STATE_SAVING: theme.get("status_warn", "#A85C0B"),
            STATE_DONE: theme.get("status_ok", "#1E7E4E"),
            STATE_FAILED: theme.get("status_err", "#C2354B"),
        }.get(state, theme.get("text_secondary", "#646985"))
        status_color = {
            STATE_RECORDING: theme.get("status_err", "#C2354B"),
            STATE_SAVING: theme.get("status_warn", "#A85C0B"),
            STATE_DONE: theme.get("status_ok", "#1E7E4E"),
            STATE_FAILED: theme.get("status_err", "#C2354B"),
        }.get(state, theme.get("text_primary", "#3D405B"))
        self.dot.configure(text_color=dot_color)
        self.status_lbl.configure(text=status_text, text_color=status_color)
        self.time_lbl.configure(text=self.elapsed_text())

        for btn in (self.stop_btn, self.folder_btn, self.close_btn):
            btn.pack_forget()
        if state in (STATE_RECORDING, STATE_SAVING):
            self.stop_btn.configure(state="normal" if state == STATE_RECORDING else "disabled")
            self.stop_btn.pack(side="left")
        else:
            if state == STATE_DONE:
                self.folder_btn.pack(side="left", padx=(0, 6))
            self.close_btn.pack(side="left")
        self._place()

    def _place(self) -> None:
        """首次顯示時放在螢幕右上角；之後內容寬度改變時維持右緣位置。"""
        win = self._win
        if win is None:
            return
        try:
            win.update_idletasks()
            width = win.winfo_reqwidth()
            height = win.winfo_reqheight()
            if not self._placed:
                area = _work_area() or (0, 0, win.winfo_screenwidth(), win.winfo_screenheight())
                margin = int(16 * self._scale())
                x = area[2] - width - margin
                y = area[1] + margin + self._slot * (height + margin // 2)
                self._placed = True
            else:
                right = win.winfo_x() + win.winfo_width()
                x = right - width
                y = win.winfo_y()
            tk.Toplevel.wm_geometry(win, f"{width}x{height}+{x}+{y}")
        except Exception:
            pass

    def _scale(self) -> float:
        try:
            return max(1.0, float(self.pill._get_widget_scaling()))
        except Exception:
            return 1.0

    def _schedule_tick(self) -> None:
        self._cancel_tick()
        self._tick()

    def _cancel_tick(self) -> None:
        if self._tick_job is not None:
            try:
                self._master.after_cancel(self._tick_job)
            except Exception:
                pass
            self._tick_job = None

    def _tick(self) -> None:
        self._tick_job = None
        if self._state != STATE_RECORDING or self._win is None:
            return
        self._blink_on = int(time.monotonic() * 2) % 2 == 0
        try:
            self.time_lbl.configure(text=self.elapsed_text())
            theme = self._theme or {}
            self.dot.configure(
                text_color=theme.get("status_err", "#C2354B") if self._blink_on else theme.get("bg_card", "#FFFFFF")
            )
        except Exception:
            return
        if self._on_tick:
            try:
                self._on_tick(self.elapsed_text())
            except Exception:
                pass
        self._tick_job = self._master.after(250, self._tick)

    # ── 互動 ──
    def _handle_stop(self) -> None:
        if self._state == STATE_RECORDING:
            self._on_stop()

    def _drag_start(self, event: tk.Event) -> None:
        if self._win is None:
            return
        self._drag_origin = (event.x_root, event.y_root, self._win.winfo_x(), self._win.winfo_y())

    def _drag_move(self, event: tk.Event) -> None:
        if self._win is None or self._drag_origin is None:
            return
        sx, sy, wx, wy = self._drag_origin
        tk.Toplevel.wm_geometry(self._win, f"+{wx + event.x_root - sx}+{wy + event.y_root - sy}")
