"""QPhoneMirror 程式自我更新的「替換」階段（由新版程式以 --qpm-apply-update 模式執行）。

流程：
1. 舊版程式下載並驗證新版壓縮檔，解壓縮到 <程式資料夾>/_update/staging/ 後，
   以 --qpm-apply-update 參數啟動「新版」的 QPhoneMirror.exe，接著自行關閉。
2. 新版程式（本模組）等待舊版程序完全結束，把舊版的程式本體（QPhoneMirror.exe、_internal、說明檔）
   移到 _update/backup/，再把新版的程式本體複製進程式資料夾。
3. bin（三個核心）、config（設定）、captures（截圖與錄影）完全不動，所以更新後不必重新下載核心。
4. 任何一步失敗都會把備份搬回原位（自動還原舊版），最後重新開啟程式資料夾中的 QPhoneMirror.exe，
   並把結果寫入 _update/result.json，讓重新開啟的程式顯示「已更新」或「更新失敗」。

本模組刻意只使用標準函式庫與 psutil，不讀寫設定檔，也不載入介面模組。
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import List, Optional

APPLY_FLAG = "--qpm-apply-update"
UPDATE_DIR_NAME = "_update"
RESULT_FILE_NAME = "result.json"
EXE_NAME = "QPhoneMirror.exe"
# 使用者資料：更新時永遠不替換、不刪除
KEEP_ITEMS = frozenset({"bin", "config", "captures", UPDATE_DIR_NAME})

WAIT_OLD_EXIT_SEC = 120.0
RETRY_SEC = 20.0


class _Logger:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lines: List[str] = []

    def __call__(self, msg: str) -> None:
        line = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
        self.lines.append(line)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass


def _retry(action, what: str, log: _Logger, timeout: float = RETRY_SEC) -> None:
    """檔案可能暫時被防毒軟體掃描或尚未釋放，失敗時短暫重試。"""
    deadline = time.monotonic() + timeout
    while True:
        try:
            action()
            return
        except Exception as exc:
            if time.monotonic() >= deadline:
                raise RuntimeError(f"{what}: {exc}") from exc
            time.sleep(0.5)


def long_path(path: Path) -> str:
    """Windows 長路徑格式（\\?\ 前綴），避免程式資料夾路徑較深時超過 260 字元限制。"""
    s = os.path.abspath(str(path))
    if os.name != "nt" or s.startswith("\\\\?\\"):
        return s
    if s.startswith("\\\\"):
        return "\\\\?\\UNC\\" + s[2:]
    return "\\\\?\\" + s


def _exists(path: Path) -> bool:
    return os.path.lexists(long_path(path))


def _remove(path: Path) -> None:
    lp = long_path(path)
    if os.path.isdir(lp) and not os.path.islink(lp):
        shutil.rmtree(lp)
    elif os.path.lexists(lp):
        os.remove(lp)


def _copy(src: Path, dst: Path) -> None:
    # 重試前先清掉上一次複製到一半的內容，避免「目的地已存在」
    if _exists(dst):
        _remove(dst)
    if os.path.isdir(long_path(src)):
        shutil.copytree(long_path(src), long_path(dst))
    else:
        shutil.copy2(long_path(src), long_path(dst))


def _move(src: Path, dst: Path) -> None:
    os.replace(long_path(src), long_path(dst))


def _wait_pid_exit(pid: int, log: _Logger) -> bool:
    if pid <= 0:
        return True
    try:
        import psutil

        try:
            proc = psutil.Process(pid)
        except psutil.NoSuchProcess:
            return True
        try:
            proc.wait(timeout=WAIT_OLD_EXIT_SEC)
            return True
        except psutil.TimeoutExpired:
            log(f"old process {pid} is still running after {WAIT_OLD_EXIT_SEC:.0f}s")
            return False
    except Exception as exc:
        log(f"cannot watch old process {pid}: {exc}; waiting 5s instead")
        time.sleep(5)
        return True


def replace_program_files(src_root: Path, target_dir: Path, log: _Logger) -> None:
    """把 src_root 的程式本體換進 target_dir；失敗時還原並拋出例外。"""
    if not (src_root / EXE_NAME).is_file():
        raise RuntimeError(f"{EXE_NAME} not found in {src_root}")
    if not (target_dir / EXE_NAME).exists():
        raise RuntimeError(f"{EXE_NAME} not found in {target_dir}")

    # Windows 檔名不分大小寫：Bin、CONFIG 等寫法也一律視為使用者資料，永遠不替換
    items = sorted(p.name for p in src_root.iterdir() if p.name.lower() not in KEEP_ITEMS)
    backup = target_dir / UPDATE_DIR_NAME / "backup"
    if _exists(backup):
        shutil.rmtree(long_path(backup), ignore_errors=True)
    os.makedirs(long_path(backup), exist_ok=True)
    log(f"items to replace: {', '.join(items)}")

    moved: List[str] = []
    copied: List[str] = []
    try:
        for name in items:
            cur = target_dir / name
            if _exists(cur):
                _retry(lambda c=cur, n=name: _move(c, backup / n), f"move old {name}", log)
                moved.append(name)
        for name in items:
            # 先記下來：複製到一半失敗時，還原流程也會清掉這個半成品
            copied.append(name)
            _retry(lambda n=name: _copy(src_root / n, target_dir / n), f"copy new {name}", log)
        log("new program files are in place")
    except Exception as exc:
        log(f"replace failed, restoring the previous version: {exc}")
        for name in copied:
            if name in moved:
                continue  # 下面還原舊版時會先清掉
            try:
                _remove(target_dir / name)
            except Exception as rm_exc:
                log(f"cleanup {name} failed: {rm_exc}")
        for name in moved:
            try:
                dst = target_dir / name
                if _exists(dst):
                    _remove(dst)
                _retry(lambda n=name: _move(backup / n, target_dir / n), f"restore {name}", log)
            except Exception as rs_exc:
                log(f"restore {name} failed: {rs_exc}")
        raise


def _launch(exe: Path, log: _Logger) -> None:
    env = dict(os.environ)
    # 由 PyInstaller 打包的程式啟動另一個打包程式時，需重設環境變數，新程序才會使用自己的 _internal
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    for key in [k for k in env if k.startswith("_PYI") or k.startswith("_MEI")]:
        env.pop(key, None)
    try:
        subprocess.Popen([str(exe)], cwd=str(exe.parent), env=env, close_fds=True)
        log(f"started {exe}")
    except Exception as exc:
        log(f"failed to start {exe}: {exc}")


class OldProcessStillRunning(RuntimeError):
    pass


def classify_error(exc: BaseException) -> str:
    """把例外歸類成簡單類別，由重新開啟的程式顯示對應語言的白話說明。"""
    seen = set()
    cur: Optional[BaseException] = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        if isinstance(cur, OldProcessStillRunning):
            return "old_running"
        if isinstance(cur, PermissionError) or getattr(cur, "winerror", None) in (5, 32, 33):
            return "locked"
        if getattr(cur, "winerror", None) == 112 or getattr(cur, "errno", None) == 28:
            return "disk_full"
        cur = cur.__cause__ or cur.__context__
    return "failed"


def apply_update(src_root: Path, target_dir: Path, wait_pid: int, from_version: str, to_version: str) -> bool:
    """執行替換並重新開啟程式；回傳是否成功。"""
    update_dir = target_dir / UPDATE_DIR_NAME
    log = _Logger(update_dir / "update.log")
    log(f"update {from_version} -> {to_version}: {src_root} => {target_dir}")
    ok, error, code = False, "", ""
    try:
        if not _wait_pid_exit(wait_pid, log):
            raise OldProcessStillRunning("the previous QPhoneMirror did not close")
        replace_program_files(src_root, target_dir, log)
        ok = True
    except Exception as exc:
        error = str(exc)
        code = classify_error(exc)
        log(f"update failed ({code}): {error}")

    result = {
        "ok": ok,
        "from": from_version,
        "to": to_version,
        "error": error,
        "code": code,
        "log": log.lines[-30:],
        "time": time.time(),
    }
    try:
        (update_dir / RESULT_FILE_NAME).write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    except Exception:
        pass
    _launch(target_dir / EXE_NAME, log)
    return ok


def _show_progress_window(work) -> None:
    """替換期間顯示一個小視窗，避免使用者以為程式沒反應；文字中英並列（此時尚未讀取語言設定）。"""
    try:
        import tkinter as tk
    except Exception:
        work()
        return
    root = tk.Tk()
    root.title("QPhoneMirror")
    root.resizable(False, False)
    root.attributes("-topmost", True)
    # 替換途中不能關閉：關掉視窗會中斷替換，程式可能無法開啟
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    tk.Label(
        root,
        text="正在更新 QPhoneMirror，完成後會自動重新開啟…\nUpdating QPhoneMirror. It will reopen automatically.",
        font=("Microsoft JhengHei UI", 11),
        padx=28,
        pady=22,
        justify="center",
    ).pack()
    root.update_idletasks()
    w, h = root.winfo_width(), root.winfo_height()
    x = (root.winfo_screenwidth() - w) // 2
    y = (root.winfo_screenheight() - h) // 3
    root.geometry(f"+{x}+{y}")

    done = threading.Event()

    def _run() -> None:
        try:
            work()
        finally:
            done.set()

    # 不設為 daemon：即使視窗被意外結束，替換與失敗還原也一定會完整跑完
    worker = threading.Thread(target=_run, daemon=False)
    worker.start()

    def _poll() -> None:
        if done.is_set():
            root.destroy()
        else:
            root.after(150, _poll)

    root.after(150, _poll)
    try:
        root.mainloop()
    finally:
        worker.join()


def run_from_argv(argv: List[str]) -> Optional[int]:
    """main.py 最先呼叫：若帶有 --qpm-apply-update 參數就執行替換並回傳結束碼，否則回傳 None。"""
    if APPLY_FLAG not in argv:
        return None
    idx = argv.index(APPLY_FLAG)
    args = argv[idx + 1:]
    if len(args) < 4:
        return 2
    target_dir = Path(args[0])
    try:
        wait_pid = int(args[1])
    except ValueError:
        wait_pid = 0
    from_version, to_version = args[2], args[3]
    src_root = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(args[4] if len(args) > 4 else ".")

    outcome = {"ok": False}
    _show_progress_window(lambda: outcome.update(ok=apply_update(src_root, target_dir, wait_pid, from_version, to_version)))
    return 0 if outcome["ok"] else 1
