"""QPhoneMirror Apple iPhone / iPad 投影引擎（封裝 UxPlay AirPlay 接收伺服器）。"""

from __future__ import annotations

import ipaddress
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from typing import Any, Callable, Optional, Set

import psutil

from config.i18n import is_english, tr
from core import uxplay_args
from core.binary_manager import BinaryManager

LogCallback = Optional[Callable[[str], None]]
StatusCallback = Optional[Callable[[str, str], None]]

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0
BONJOUR_INFO_URL = "https://support.apple.com/zh-tw/106380"
BONJOUR_INFO_URL_EN = "https://support.apple.com/en-us/106380"

_VIRTUAL_ADAPTER_KEYWORDS = (
    "vethernet",
    "vmware",
    "virtualbox",
    "vbox",
    "wsl",
    "hyper-v",
    "loopback",
    "tailscale",
    "zerotier",
    "wireguard",
    "tap-",
    "tun",
    "vpn",
    "docker",
    "bluetooth",
)


def get_local_ip() -> str:
    """取得這台電腦目前的區域網路 Wi-Fi / LAN IPv4 位址（優先排除虛擬與 VPN 網卡）。"""
    try:
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        candidates: list[tuple[int, str]] = []
        for if_name, addr_list in addrs.items():
            st = stats.get(if_name)
            if st and not st.isup:
                continue
            low_name = if_name.lower()
            is_virtual = any(k in low_name for k in _VIRTUAL_ADAPTER_KEYWORDS)
            is_wifi = any(k in low_name for k in ("wi-fi", "wifi", "wlan", "無線"))
            for addr in addr_list:
                if addr.family != socket.AF_INET:
                    continue
                try:
                    ip_obj = ipaddress.ip_address(addr.address)
                except ValueError:
                    continue
                if ip_obj.is_loopback or ip_obj.is_link_local or ip_obj.is_unspecified:
                    continue
                # 權重：實體 Wi-Fi (0) < 實體乙太網路 (1) < 其他非虛擬私有網段 (2) < 虛擬網卡 (3)
                if not is_virtual and is_wifi and ip_obj.is_private:
                    prio = 0
                elif not is_virtual and ip_obj.is_private:
                    prio = 1
                elif not is_virtual:
                    prio = 2
                else:
                    prio = 3
                candidates.append((prio, addr.address))
        if candidates:
            candidates.sort(key=lambda item: item[0])
            return candidates[0][1]
    except Exception:
        pass

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"
    finally:
        sock.close()


def bonjour_service_state() -> tuple[str, str]:
    """回傳 Windows「Bonjour Service」狀態：('running' | 'stopped' | 'missing' | 'unknown', 原始狀態字串)。

    一鍵下載的 uxplay-windows 2.x 攜帶版需要這個服務做 AirPlay 廣播（mDNS）；
    電腦沒有時，核心第一次啟動會詢問是否安裝（需系統管理員權限），拒絕或失敗就會自行結束。
    """
    if sys.platform != "win32":
        return "running", ""
    try:
        status = str(psutil.win_service_get("Bonjour Service").status() or "")
    except psutil.NoSuchProcess:
        return "missing", ""
    except Exception:
        return "unknown", ""
    return ("running" if status == "running" else "stopped"), status


def check_bonjour_service() -> tuple[bool, str]:
    """檢測 Windows 是否已安裝並啟動 Apple Bonjour Service（命令列版 UxPlay 廣播搜尋必備）。"""
    if sys.platform != "win32":
        return True, tr("非 Windows 環境，略過 Bonjour 檢查")

    state, status = bonjour_service_state()
    if state == "running":
        return True, tr("Apple Bonjour 廣播服務正常運作中")
    if state == "stopped":
        return False, tr("已安裝 Bonjour，但目前狀態為「{status}」（建議至 Windows 服務啟動）", status=status)
    if state == "missing":
        return (
            False,
            tr("尚未偵測到 Apple Bonjour 服務（若 iPhone 搜尋不到電腦，建議安裝 Bonjour 或 iTunes）"),
        )
    return False, tr("無法確認 Bonjour 服務狀態（若已安裝 iTunes 通常已內建）")


def open_bonjour_guide() -> None:
    """開啟 Apple 官方 Bonjour 資訊頁面供使用者下載安裝。"""
    webbrowser.open(BONJOUR_INFO_URL_EN if is_english() else BONJOUR_INFO_URL)


class IOSEngine:
    """封裝 UxPlay，讓 Windows 電腦化身 AirPlay 接收器供 iPhone / iPad 投影。"""

    def __init__(self, binary_manager: BinaryManager) -> None:
        self.binary_manager = binary_manager
        # subprocess.Popen（自己啟動的核心）或 psutil.Process（接手的核心：已在執行或自行重新啟動）
        self._proc: Optional[Any] = None
        self._lock = threading.Lock()
        self._stopped_pids: Set[int] = set()
        # 這次啟動是否為「自動修正參數後的重試」：重試後仍很快結束就不再重試，避免無限重開
        self._args_retry = False

    @staticmethod
    def _proc_alive(proc: Any) -> bool:
        if proc is None:
            return False
        if isinstance(proc, subprocess.Popen):
            return proc.poll() is None
        try:
            return proc.is_running() and proc.status() != psutil.STATUS_ZOMBIE
        except psutil.Error:
            return False

    def is_running(self) -> bool:
        with self._lock:
            return self._proc_alive(self._proc)

    @staticmethod
    def _find_exe_process(exe_name: str, exclude_pid: Optional[int] = None) -> Optional[psutil.Process]:
        """找出名稱相同的執行中程序（例如系統匣裡的 uxplay-windows.exe）。"""
        low = exe_name.lower()
        try:
            for proc in psutil.process_iter(["name", "pid"]):
                name = (proc.info.get("name") or "").lower()
                if name == low and proc.info.get("pid") != exclude_pid:
                    return proc
        except Exception:
            pass
        return None

    @classmethod
    def _is_exe_already_running(cls, exe_name: str) -> bool:
        return cls._find_exe_process(exe_name) is not None

    def start_airplay(
        self,
        display_name: str = "QPhoneMirror-電腦",
        fps: int = 60,
        resolution: str = "1920x1080",
        audio: bool = True,
        log_cb: LogCallback = None,
        on_status: StatusCallback = None,
        _args_retry: bool = False,
    ) -> tuple[bool, str]:
        """啟動 UxPlay AirPlay 接收服務。"""
        if self.is_running():
            return True, tr("AirPlay 接收器「{name}」已在廣播並等待 iPhone 連線。", name=display_name)

        uxplay = self.binary_manager.get_uxplay_path()
        if not uxplay:
            msg = tr("尚未安裝蘋果 AirPlay 核心，請先按下上方「一鍵下載並安裝核心」。")
            self._log(log_cb, msg)
            return False, msg

        mode = self.binary_manager.get_uxplay_mode()
        safe_name = display_name.strip() or "QPhoneMirror-電腦"

        env = os.environ.copy()
        ux_dir = uxplay.parent.resolve()
        extra_paths = [str(ux_dir)]
        if (ux_dir / "bin").is_dir():
            extra_paths.append(str(ux_dir / "bin"))
        env["PATH"] = os.pathsep.join(extra_paths + [env.get("PATH", "")])
        for gst_candidate in (ux_dir / "lib" / "gstreamer-1.0", ux_dir.parent / "lib" / "gstreamer-1.0"):
            if gst_candidate.is_dir():
                env.setdefault("GST_PLUGIN_PATH", str(gst_candidate))
                break

        # 攜帶版 GUI 核心（uxplay-windows.exe，常駐於系統匣；廣播需要 Windows 的 Bonjour 服務）
        if mode == "gui":
            existing = self._find_exe_process(uxplay.name)
            if existing is not None:
                # 接手已在執行的核心（例如上次安裝 Bonjour 後自行重新啟動的），讓「停止接收」也能關閉它
                with self._lock:
                    self._proc = existing
                    self._stopped_pids.discard(existing.pid)
                threading.Thread(
                    target=self._watch_gui_process,
                    args=(existing, time.monotonic() - 60, uxplay.name, log_cb, on_status),
                    daemon=True,
                ).start()
                msg = tr("偵測到 {name} 已在系統中執行（請檢查右下角系統匣或工作列）。", name=uxplay.name)
                self._log(log_cb, msg)
                self._emit_status(on_status, "waiting", msg)
                return True, msg

            # 參數檔寫錯（名稱有空格、換行、全形符號等）會讓核心一啟動就結束：開啟前先自動修正
            try:
                uxplay_args.repair_args(drop_unknown=False, log_cb=log_cb)
            except Exception as exc:
                self._log(log_cb, tr("檢查 AirPlay 核心參數時發生錯誤：{error}", error=exc))
            # 使用者資料夾名稱有中文時，核心的藍牙探索會讓它一啟動就結束：開啟前先關閉
            try:
                uxplay_args.disable_ble_if_needed(log_cb=log_cb)
            except Exception as exc:
                self._log(log_cb, tr("調整 AirPlay 核心的藍牙探索設定時發生錯誤：{error}", error=exc))
            self._args_retry = _args_retry

            bonjour_state, _ = bonjour_service_state()
            self._log(log_cb, tr("正在啟動 AirPlay 攜帶版接收器 ({name})...", name=uxplay.name))
            if bonjour_state == "missing":
                self._log(
                    log_cb,
                    tr("這台電腦尚未安裝 Bonjour 服務：AirPlay 核心會跳出「Bonjour Service Required」視窗詢問是否安裝，請按 Yes，並在「使用者帳戶控制」視窗按「是」（需要系統管理員權限，只需安裝一次）。"),
                )
            started_at = time.monotonic()
            try:
                proc = subprocess.Popen(
                    [str(uxplay)],
                    cwd=str(ux_dir),
                    env=env,
                )
            except Exception as exc:
                msg = tr("啟動 AirPlay 接收器失敗：{error}", error=exc)
                self._log(log_cb, msg)
                return False, msg

            with self._lock:
                self._proc = proc
                self._stopped_pids.discard(proc.pid)

            watcher = threading.Thread(
                target=self._watch_gui_process,
                args=(proc, started_at, uxplay.name, log_cb, on_status),
                daemon=True,
            )
            watcher.start()
            if bonjour_state == "missing":
                return True, tr("AirPlay 接收器啟動中：第一次使用會跳出「Bonjour Service Required」視窗，請按 Yes，並在「使用者帳戶控制」視窗按「是」（需要系統管理員權限，只需一次）。完成後從 iPhone / iPad 控制中心點選「螢幕鏡像輸出」選擇這台電腦。")
            return True, tr("AirPlay 接收器已啟動！請從 iPhone / iPad 控制中心點選「螢幕鏡像輸出」選擇這台電腦。")

        # 命令列版核心（uxplay.exe）
        cmd = [
            str(uxplay),
            "-n",
            safe_name,
            "-fps",
            str(fps),
            "-s",
            f"{resolution}@{fps}",
        ]
        if not audio:
            cmd.extend(["-as", "0"])

        self._log(log_cb, tr("正在開啟 AirPlay 接收服務：「{name}」({resolution} / {fps}FPS)...", name=safe_name, resolution=resolution, fps=fps))

        try:
            proc = subprocess.Popen(
                cmd,
                cwd=str(ux_dir),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=CREATE_NO_WINDOW,
            )
        except Exception as exc:
            msg = tr("啟動 UxPlay 失敗：{error}", error=exc)
            self._log(log_cb, msg)
            return False, msg

        with self._lock:
            self._proc = proc
            self._stopped_pids.discard(proc.pid)

        self._emit_status(
            on_status,
            "waiting",
            tr("廣播待機中：請在 iPhone 控制中心點選「螢幕鏡像輸出」→ 選擇「{name}」", name=safe_name),
        )

        watcher = threading.Thread(
            target=self._watch_process,
            args=(proc, safe_name, log_cb, on_status),
            daemon=True,
        )
        watcher.start()
        return True, tr("AirPlay 接收器已啟動！請在 iPhone 上選擇「{name}」即可開始投影。", name=safe_name)

    def _wait_for_successor(self, exe_name: str, old_pid: int, timeout: float = 8.0) -> Optional[psutil.Process]:
        """uxplay-windows 安裝完 Bonjour 服務後會自行重新啟動：短暫等待新的核心程序出現。"""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            found = self._find_exe_process(exe_name, exclude_pid=old_pid)
            if found is not None:
                return found
            time.sleep(0.3)
        return None

    def _watch_gui_process(
        self,
        proc: Any,
        started_at: float,
        exe_name: str,
        log_cb: LogCallback,
        on_status: StatusCallback,
    ) -> None:
        while True:
            try:
                code = proc.wait()
            except psutil.Error:
                code = None
            if code is None:
                code = "-"  # 接手的程序（非本程式啟動）無法取得結束碼
            elapsed = time.monotonic() - started_at
            with self._lock:
                if self._proc is not proc:
                    self._stopped_pids.discard(proc.pid)
                    return  # 由「停止接收」主動關閉，狀態由 stop_airplay 與分頁處理

            state, status = bonjour_service_state()
            successor = self._wait_for_successor(exe_name, proc.pid) if state == "running" else None
            with self._lock:
                current = self._proc
                stopped = current is not proc
                self._stopped_pids.discard(proc.pid)
                if not stopped:
                    self._proc = successor
            if stopped:
                # 只有在使用者按了「停止接收」或關閉程式（_proc 已清空）時，才結束剛重新啟動的核心。
                # 若使用者在等待期間又自己開啟了新的接收器（_proc 已換成新程序），不能把它關掉。
                if successor is not None and current is None:
                    self._terminate_tree(successor)
                return
            if successor is None:
                break
            # 核心自行重新啟動（例如剛裝好 Bonjour 服務）：接手新的程序並繼續追蹤
            self._log(log_cb, tr("Bonjour 服務已就緒，AirPlay 核心已自動重新啟動，正在右下角系統匣等待 iPhone / iPad 連線。"))
            self._emit_status(on_status, "waiting", tr("AirPlay 接收器已啟動！請從 iPhone / iPad 控制中心點選「螢幕鏡像輸出」選擇這台電腦。"))
            proc, started_at = successor, time.monotonic()

        # 核心自行結束：依 Bonjour 服務狀態與執行時間判斷原因，讓使用者知道下一步該怎麼做
        if state == "missing":
            self._log(
                log_cb,
                tr("AirPlay 核心已關閉（狀態碼 {code}）：這台電腦沒有安裝 Bonjour 服務。AirPlay 核心第一次啟動時需要安裝 Bonjour 服務（需要系統管理員權限），若在詢問視窗按了 No、在「使用者帳戶控制」視窗按了「否」，或沒有系統管理員權限，核心就會自動關閉。", code=code),
            )
            self._emit_status(
                on_status,
                "error",
                tr("AirPlay 核心已關閉：Bonjour 服務沒有安裝成功（需要系統管理員權限）。請再按一次「開啟 AirPlay 接收服務」，在詢問視窗按 Yes，並在「使用者帳戶控制」視窗按「是」；學校或公司電腦請找資訊人員協助安裝一次。"),
            )
        elif state == "stopped":
            self._log(log_cb, tr("AirPlay 核心已關閉（狀態碼 {code}）：Bonjour 服務已安裝，但目前狀態為「{status}」。", code=code, status=status))
            self._emit_status(
                on_status,
                "error",
                tr("AirPlay 核心已關閉：Bonjour 服務沒有在執行（目前狀態：{status}）。請重新啟動電腦，或到 Windows「服務」啟動 Bonjour Service 後再試一次。", status=status),
            )
        elif elapsed < 15:
            self._handle_quick_exit(elapsed, code, log_cb, on_status)
        else:
            self._log(log_cb, tr("AirPlay 接收器已關閉。"))
            self._emit_status(on_status, "stopped", tr("AirPlay 接收器目前未啟動"))

    def _watch_process(
        self,
        proc: subprocess.Popen,
        display_name: str,
        log_cb: LogCallback,
        on_status: StatusCallback,
    ) -> None:
        if proc.stdout:
            for raw_line in proc.stdout:
                line = raw_line.strip()
                if not line:
                    continue
                low = line.lower()
                if "begin streaming" in low or "raop_rtp_mirror" in low or "connection from" in low:
                    self._log(log_cb, tr("已接收到 iPhone / iPad 的 AirPlay 畫面串流。"))
                    self._emit_status(on_status, "connected", tr("iPhone / iPad 投影連線中"))
                elif "connection closed" in low or "teardown" in low:
                    self._log(log_cb, tr("iPhone 已中斷鏡像，繼續待機等待下次連線。"))
                    self._emit_status(on_status, "waiting", tr("廣播待機中：請在 iPhone 選擇「{name}」", name=display_name))
                elif "bonjour" in low or "dnssd" in low or "error" in low:
                    self._log(log_cb, f"[UxPlay] {line}")

        code = proc.wait()
        with self._lock:
            is_current = self._proc is proc
            if is_current:
                self._proc = None
            was_stopped = proc.pid in self._stopped_pids
            self._stopped_pids.discard(proc.pid)

        if was_stopped:
            self._log(log_cb, tr("AirPlay 接收器已安全關閉。"))
            if is_current:
                self._emit_status(on_status, "stopped", tr("AirPlay 接收器目前未啟動"))
        elif is_current:
            self._log(log_cb, tr("AirPlay 服務意外結束（狀態碼 {code}），請檢查是否已安裝 Bonjour 與 GStreamer。", code=code))
            self._emit_status(on_status, "error", tr("AirPlay 服務已停止，請檢視執行紀錄"))

    def _handle_quick_exit(self, elapsed: float, code: Any, log_cb: LogCallback, on_status: StatusCallback) -> None:
        """核心啟動後很快就結束：最常見的原因是參數檔寫錯，先自動修正並重開一次，再依參數狀況說明原因。"""
        self._log(log_cb, tr("AirPlay 核心啟動後 {sec} 秒就結束了（狀態碼 {code}）。", sec=f"{elapsed:.1f}", code=code))
        try:
            content = uxplay_args.read_args()
        except Exception:
            content = None

        if content is not None and not self._args_retry:
            try:
                fixed = uxplay_args.repair_args(drop_unknown=True, log_cb=log_cb)
            except Exception:
                fixed = False
            if fixed:
                self._log(log_cb, tr("正在用修正後的參數重新開啟 AirPlay 接收器..."))
                ok, msg = self.start_airplay(log_cb=log_cb, on_status=on_status, _args_retry=True)
                self._emit_status(on_status, "waiting" if ok else "error", msg)
                return

        if not uxplay_args.is_default(content):
            self._log(
                log_cb,
                tr(
                    "目前的 AirPlay 核心參數為「{args}」。核心很可能是因為這些參數而結束，請按 AirPlay 分頁的「重設核心參數」恢復預設值後再試一次。",
                    args=" ".join((content or "").split()),
                ),
            )
            self._emit_status(
                on_status,
                "error",
                tr("AirPlay 核心啟動後很快就結束了：可能是核心參數設定有誤，請按下方「重設核心參數」恢復預設值後再試一次。"),
            )
            return

        self._log(
            log_cb,
            tr("AirPlay 核心參數是預設值，核心仍很快結束：可能被防毒軟體攔截或核心檔案不完整，可按左下角「更新核心」重新下載 AirPlay 核心後再試。"),
        )
        self._emit_status(on_status, "error", tr("AirPlay 核心啟動後很快就結束了，請按左下角「檢視執行紀錄」查看原因。"))

    def reset_core_args(self, log_cb: LogCallback = None) -> tuple[bool, str]:
        """把攜帶版核心的參數恢復成預設值（舊設定會先備份）。"""
        ok, info = uxplay_args.reset_to_default()
        if not ok:
            msg = tr("無法重設 AirPlay 核心參數：{error}", error=info)
            self._log(log_cb, msg)
            return False, msg
        self._log(log_cb, tr("已將 AirPlay 核心參數恢復成預設值：{args}", args=uxplay_args.DEFAULT_ARGS))
        if info:
            self._log(log_cb, tr("原本的設定已備份到：{path}", path=info))
        return True, tr("已將 AirPlay 核心參數恢復成預設值（裝置名稱為 uxplay-windows）。")

    def stop_airplay(self, log_cb: LogCallback = None) -> None:
        """安全終止 UxPlay 及其子程序，不殘留背景程序。"""
        with self._lock:
            proc = self._proc
            self._proc = None
            if proc is not None:
                self._stopped_pids.add(proc.pid)

        if not proc:
            return

        self._terminate_tree(proc)
        self._log(log_cb, tr("已停止 iPhone AirPlay 接收器。"))

    def _terminate_tree(self, proc: Any) -> None:
        """結束核心程序與其子程序。"""
        try:
            if self._proc_alive(proc):
                parent = psutil.Process(proc.pid)
                for child in parent.children(recursive=True):
                    try:
                        child.terminate()
                    except Exception:
                        pass
                parent.terminate()
                try:
                    parent.wait(timeout=3)
                except psutil.TimeoutExpired:
                    parent.kill()
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass

    @staticmethod
    def _log(cb: LogCallback, message: str) -> None:
        if cb:
            try:
                cb(message)
            except Exception:
                pass

    @staticmethod
    def _emit_status(cb: StatusCallback, state: str, text: str) -> None:
        if cb:
            try:
                cb(state, text)
            except Exception:
                pass
