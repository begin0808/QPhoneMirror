"""QPhoneMirror 程式一鍵更新視窗：顯示新版說明、下載驗證進度，準備完成後交給主視窗關閉並替換。"""

from __future__ import annotations

import threading
import time
import webbrowser
from pathlib import Path
from typing import Any, Callable, Dict, Optional

import customtkinter as ctk

from config.i18n import tr
from config.settings import APP_VERSION, GITHUB_URL, SettingsManager
from config.themes import CORNER_BTN, CORNER_CARD, FONT_FAMILY
from core import updater
from ui.components.core_update_dialog import CoreUpdateDialog


class AppUpdateDialog:
    """檢查更新與一鍵更新視窗。

    - block_reason()：回傳目前不能更新的原因（例如正在投影或錄影），None 代表可以更新。
    - on_ready(new_root, version)：新版已下載、驗證並解壓縮，主視窗接手關閉並啟動替換程式。
    """

    def __init__(
        self,
        master: ctk.CTk,
        theme: Dict[str, Any],
        settings: SettingsManager,
        log_cb: Callable[[str], None],
        block_reason: Callable[[], Optional[str]],
        on_ready: Callable[[Path, str], None],
    ) -> None:
        self._master = master
        self._theme = theme
        self._settings = settings
        self._log = log_cb
        self._block_reason = block_reason
        self._on_ready = on_ready

        self._info: Optional[updater.UpdateInfo] = None
        self._checking = False
        self._downloading = False
        self._cancel = threading.Event()
        self.cleanup_running = False

        self._win: Optional[ctk.CTkToplevel] = None
        self._w: Dict[str, Any] = {}

    # ── 對外介面 ──
    def is_busy(self) -> bool:
        return self._downloading

    def check_now(self) -> None:
        """手動檢查：開啟視窗並立即查詢。"""
        self._open()
        self._start_check(manual=True)

    def check_in_background(self, on_found: Callable[[updater.UpdateInfo], None]) -> None:
        """啟動時自動檢查（不開視窗）；有新版才呼叫 on_found。"""
        if self._checking or self._downloading:
            return
        self._checking = True

        def _worker() -> None:
            try:
                info = updater.check_latest()
            except Exception as exc:
                self._log(tr("自動檢查更新失敗：{error}", error=exc))
                info = None
            finally:
                self._checking = False
            if info is not None:
                self._settings.set("update_last_check", time.time())
                if updater.is_newer(info.version):
                    self._info = info
                    self._after(lambda: on_found(info))
                else:
                    self._log(tr("自動檢查更新：目前已是最新版本（{version}）。", version=APP_VERSION))

        threading.Thread(target=_worker, daemon=True).start()

    def show_available(self, info: updater.UpdateInfo) -> None:
        self._info = info
        self._open()
        self._render_available(info)

    # ── 視窗 ──
    def _is_open(self) -> bool:
        try:
            return self._win is not None and bool(self._win.winfo_exists())
        except Exception:
            return False

    def _open(self) -> None:
        if self._is_open() and self._win is not None:
            self._win.deiconify()
            self._win.lift()
            self._win.focus_force()
            return

        win = ctk.CTkToplevel(self._master)
        win.title(f"QPhoneMirror - {tr('檢查程式更新')}")
        win.geometry("600x500")
        win.minsize(520, 440)
        win.transient(self._master)
        self._win = win
        w = self._w = {}

        w["header"] = ctk.CTkLabel(win, text=tr("檢查程式更新"), font=(FONT_FAMILY, 15, "bold"), anchor="w")
        w["header"].pack(fill="x", padx=16, pady=(14, 2))
        w["version"] = ctk.CTkLabel(
            win, text=tr("目前版本：{version}", version=APP_VERSION), font=(FONT_FAMILY, 12), anchor="w", justify="left"
        )
        w["version"].pack(fill="x", padx=16, pady=(0, 4))
        w["hint"] = ctk.CTkLabel(
            win,
            text=tr("一鍵更新只會替換程式本體；已安裝的核心、設定，以及截圖與錄影檔都會保留，不必重新下載核心。"),
            font=(FONT_FAMILY, 12),
            anchor="w",
            justify="left",
            wraplength=560,
        )
        w["hint"].pack(fill="x", padx=16, pady=(0, 8))

        w["notes_card"] = ctk.CTkFrame(win, corner_radius=CORNER_CARD, border_width=1)
        w["notes_card"].pack(fill="both", expand=True, padx=14, pady=(0, 8))
        w["notes"] = ctk.CTkTextbox(w["notes_card"], font=(FONT_FAMILY, 12), wrap="word", border_width=0)
        w["notes"].pack(fill="both", expand=True, padx=8, pady=8)

        w["auto"] = ctk.CTkCheckBox(
            win,
            text=tr("程式啟動時自動檢查新版本（每天最多一次）"),
            font=(FONT_FAMILY, 12),
            command=self._toggle_auto,
            checkbox_width=18,
            checkbox_height=18,
        )
        if self._settings.get("update_auto_check", True):
            w["auto"].select()
        w["auto"].pack(fill="x", padx=16, pady=(0, 6))

        w["status"] = ctk.CTkLabel(win, text="", font=(FONT_FAMILY, 12), anchor="w", justify="left", wraplength=560)
        w["status"].pack(fill="x", padx=16, pady=(0, 4))
        w["bar"] = ctk.CTkProgressBar(win, height=8, corner_radius=8)
        w["bar"].set(0)

        row = ctk.CTkFrame(win, fg_color="transparent")
        row.pack(side="bottom", fill="x", padx=16, pady=(0, 12))
        w["row"] = row
        w["close"] = ctk.CTkButton(
            row, text=tr("稍後再說"), width=96, height=32, corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"), command=self._on_close_btn,
        )
        w["close"].pack(side="right")
        w["page"] = ctk.CTkButton(
            row, text=tr("前往下載頁"), width=110, height=32, corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"), command=self._open_page,
        )
        w["page"].pack(side="right", padx=(0, 8))
        w["install"] = ctk.CTkButton(
            row, text=tr("立即更新"), width=120, height=32, corner_radius=CORNER_BTN,
            font=(FONT_FAMILY, 12, "bold"), command=self._start_install,
        )
        w["install"].pack(side="right", padx=(0, 8))

        win.protocol("WM_DELETE_WINDOW", self._on_close_btn)
        self.apply_theme(self._theme)
        self._set_notes("")
        self._set_install_enabled(False)
        CoreUpdateDialog._center(win, 600, 500)
        win.lift()
        win.focus_force()

    def close(self) -> None:
        if self._is_open() and self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
        self._win = None
        self._w = {}

    def _on_close_btn(self) -> None:
        if self._downloading:
            self._cancel.set()
            self._set_status(tr("正在取消下載..."))
            return
        self.close()

    # ── 小工具 ──
    def _after(self, fn: Callable[[], None]) -> None:
        def _guarded() -> None:
            try:
                fn()
            except Exception:
                pass

        try:
            self._master.after(0, _guarded)
        except Exception:
            pass

    def _set_status(self, text: str) -> None:
        if self._is_open() and "status" in self._w:
            self._w["status"].configure(text=text)

    def _set_progress(self, value: Optional[float]) -> None:
        if not self._is_open() or "bar" not in self._w:
            return
        bar = self._w["bar"]
        if value is None:
            if bar.winfo_ismapped():
                bar.pack_forget()
            return
        if not bar.winfo_ismapped():
            bar.pack(fill="x", padx=16, pady=(0, 8), after=self._w["status"])
        bar.set(max(0.0, min(1.0, value)))

    def _set_notes(self, text: str) -> None:
        if not self._is_open() or "notes" not in self._w:
            return
        box = self._w["notes"]
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", text)
        box.configure(state="disabled")

    def _set_install_enabled(self, enabled: bool, text: Optional[str] = None) -> None:
        if self._is_open() and "install" in self._w:
            t = self._theme
            self._w["install"].configure(
                state="normal" if enabled else "disabled",
                text=text or tr("立即更新"),
                fg_color=t["accent_primary"] if enabled else t["bg_badge"],
            )

    def _toggle_auto(self) -> None:
        if "auto" in self._w:
            self._settings.set("update_auto_check", bool(self._w["auto"].get()))

    def _open_page(self) -> None:
        url = self._info.page_url if self._info and self._info.page_url else f"{GITHUB_URL}/releases/latest"
        try:
            webbrowser.open(url)
        except Exception:
            pass

    # ── 檢查 ──
    def _start_check(self, manual: bool) -> None:
        if self._downloading:
            return
        if self._checking:
            self._set_status(tr("正在檢查更新，請稍候..."))
            return
        self._checking = True
        self._set_status(tr("正在向 GitHub 檢查最新版本..."))
        self._set_progress(None)
        self._set_install_enabled(False)

        def _worker() -> None:
            info, err = None, ""
            try:
                info = updater.check_latest()
                self._settings.set("update_last_check", time.time())
            except Exception as exc:
                err = str(exc)
            finally:
                self._checking = False

            def _done() -> None:
                if err:
                    self._set_status(err)
                    self._log(tr("檢查更新失敗：{error}", error=err))
                    return
                assert info is not None
                self._info = info
                if updater.is_newer(info.version):
                    self._render_available(info)
                else:
                    self._render_latest(info)

            self._after(_done)

        threading.Thread(target=_worker, daemon=True).start()

    def _render_latest(self, info: updater.UpdateInfo) -> None:
        self._log(tr("檢查更新：目前已是最新版本（{version}）。", version=APP_VERSION))
        if not self._is_open():
            return
        self._w["header"].configure(text=tr("目前已是最新版本"))
        self._w["version"].configure(text=tr("目前版本：{version}（GitHub 最新版：{latest}）", version=APP_VERSION, latest=info.version))
        self._set_notes(info.notes)
        self._set_status(tr("你使用的已經是最新版本，不需要更新。"))
        self._set_install_enabled(False)
        self._w["close"].configure(text=tr("關閉視窗"))

    def _render_available(self, info: updater.UpdateInfo) -> None:
        if not self._is_open():
            return
        self._w["header"].configure(text=tr("發現新版本 {version}", version=info.version))
        self._w["version"].configure(text=tr("目前版本：{version}　→　最新版本：{latest}", version=APP_VERSION, latest=info.version))
        self._set_notes(info.notes or tr("（請按「前往下載頁」查看這一版的更新說明。）"))
        self._w["close"].configure(text=tr("稍後再說"))
        if not updater.can_self_update():
            self._set_status(tr("目前是從原始碼執行，無法自動更新；請按「前往下載頁」下載新版。"))
            self._set_install_enabled(False)
        else:
            self._set_status(tr("按下「立即更新」後會自動下載、驗證並重新開啟程式，大約需要 1 分鐘。"))
            self._set_install_enabled(True)
        self._log(tr("發現新版本：{latest}（目前版本 {version}）。", latest=info.version, version=APP_VERSION))

    # ── 下載與安裝 ──
    def _start_install(self) -> None:
        info = self._info
        if info is None or self._downloading:
            return
        if not updater.can_self_update():
            return
        if self.cleanup_running:
            self._set_status(tr("正在清理上次更新留下的暫存檔，請稍候幾秒再按一次。"))
            return
        reason = self._block_reason()
        if reason:
            self._set_status(reason)
            return
        if not updater.check_writable():
            self._set_status(
                tr("程式所在的資料夾無法寫入（例如放在 Program Files、防寫隨身碟，或電腦有還原保護），無法自動更新。請按「前往下載頁」手動下載新版。")
            )
            return

        self._downloading = True
        self._cancel.clear()
        self._set_install_enabled(False, tr("更新中..."))
        self._w["page"].configure(state="disabled")
        self._w["close"].configure(text=tr("取消"))
        self._set_progress(0.02)
        self._log(tr("開始一鍵更新：{version} → {latest}", version=APP_VERSION, latest=info.version))

        def _progress(val: float, text: str) -> None:
            self._after(lambda v=val, t=text: (self._set_progress(v), self._set_status(t)))

        def _worker() -> None:
            new_root: Optional[Path] = None
            err = ""
            try:
                new_root = updater.download_and_prepare(info, progress_cb=_progress, cancel_event=self._cancel)
            except Exception as exc:
                err = str(exc)

            def _done() -> None:
                if not err and new_root is not None and not self._cancel.is_set():
                    # 倒數期間仍視為下載中：按「取消」或關閉視窗會取消更新，不會突然關閉程式
                    self._set_progress(1.0)
                    self._set_status(tr("新版已下載並驗證完成，程式即將關閉並自動更新，完成後會自動重新開啟。"))
                    self._log(tr("新版 {latest} 已下載並驗證完成，準備關閉程式並替換。", latest=info.version))
                    self._master.after(1200, lambda: _go(new_root))
                    return
                self._downloading = False
                if self._is_open():
                    self._w["page"].configure(state="normal")
                    self._w["close"].configure(text=tr("稍後再說"))
                if not err and new_root is not None:
                    # 下載完成時使用者已按了取消
                    self._discard_in_background()
                    self._set_progress(None)
                    self._set_status(tr("已取消更新。"))
                    self._set_install_enabled(True)
                    self._log(tr("一鍵更新未完成：{error}", error=tr("已取消更新。")))
                    return
                if err or new_root is None:
                    self._set_progress(None)
                    self._set_status(err or tr("更新失敗，原本的程式沒有變動。"))
                    self._set_install_enabled(True)
                    self._log(tr("一鍵更新未完成：{error}", error=err))
                    return

            def _go(root: Path) -> None:
                self._downloading = False
                # 先恢復按鈕：若更新被擋下或無法啟動更新程式（程式沒有關閉），對話框仍可以操作
                if self._is_open():
                    self._w["page"].configure(state="normal")
                    self._w["close"].configure(text=tr("稍後再說"))
                if self._cancel.is_set():
                    self._discard_in_background()
                    self._set_progress(None)
                    self._set_status(tr("已取消更新。"))
                    self._set_install_enabled(True)
                    self._log(tr("一鍵更新未完成：{error}", error=tr("已取消更新。")))
                    return
                self._set_install_enabled(True)
                self._on_ready(root, info.version)
                if not getattr(self._master, "_closing", False):
                    # 更新被擋下（例如剛開始錄影）或無法啟動更新程式：程式沒有關閉
                    self._set_progress(None)
                    self._set_status(tr("更新沒有開始，原本的程式沒有變動，可以稍後再按一次「立即更新」。"))

            self._after(_done)

        threading.Thread(target=_worker, daemon=True).start()

    def _discard_in_background(self) -> None:
        """在背景刪除已解壓縮的新版暫存；刪除期間再按「立即更新」會請使用者稍候。"""
        self.cleanup_running = True

        def _run() -> None:
            try:
                updater.discard_prepared()
            finally:
                self.cleanup_running = False

        threading.Thread(target=_run, daemon=True).start()

    # ── 主題換色 ──
    def apply_theme(self, theme: Dict[str, Any]) -> None:
        self._theme = theme
        if not self._is_open() or self._win is None:
            return
        t, w = theme, self._w
        self._win.configure(fg_color=t["bg_main"])
        w["header"].configure(text_color=t["text_primary"])
        w["version"].configure(text_color=t["text_primary"])
        w["hint"].configure(text_color=t["text_secondary"])
        w["status"].configure(text_color=t["text_primary"])
        w["notes_card"].configure(fg_color=t["bg_card"], border_color=t["border"])
        w["notes"].configure(fg_color=t["bg_card"], text_color=t["text_primary"])
        w["auto"].configure(
            text_color=t["text_primary"],
            fg_color=t["accent_primary"],
            hover_color=t["accent_primary_hover"],
            border_color=t["border"],
            checkmark_color=t["text_on_accent"],
        )
        w["bar"].configure(fg_color=t["bg_input"], progress_color=t["accent_primary"])
        w["install"].configure(
            fg_color=t["accent_primary"] if w["install"].cget("state") == "normal" else t["bg_badge"],
            hover_color=t["accent_primary_hover"],
            text_color=t["text_on_accent"],
            text_color_disabled=t["text_secondary"],
        )
        for key in ("page", "close"):
            w[key].configure(
                fg_color=t["bg_badge"],
                hover_color=t["nav_active"],
                text_color=t["text_primary"],
                text_color_disabled=t["text_secondary"],
            )
