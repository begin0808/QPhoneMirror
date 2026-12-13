"""QPhoneMirror 免偵錯備援通道：Windows 無線顯示器（Samsung Smart View / Miracast）與「手機連結」。"""

from __future__ import annotations

import os
import socket
import sys
from typing import Callable, Optional

from config.i18n import tr

LogCallback = Optional[Callable[[str], None]]

WIRELESS_DISPLAY_APP = "shell:AppsFolder\\Microsoft.PPIProjection_cw5n1h2txyewy!Microsoft.PPIProjection"
WIRELESS_DISPLAY_FOLDER = "Microsoft.PPIProjection_cw5n1h2txyewy"
WIRELESS_DISPLAY_PACKAGE_PREFIX = "Microsoft-Windows-WirelessDisplay-FOD-Package~"
CBS_PACKAGES_KEY = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\Packages"
CBS_STATE_INSTALLED = 0x70

PHONE_LINK_APP = "shell:AppsFolder\\Microsoft.YourPhone_8wekyb3d8bbwe!App"
PHONE_LINK_PROTOCOL = "ms-phone"
PHONE_LINK_STORE = "ms-windows-store://pdp/?ProductId=9NMPJ99VJBWV"


def _log(log_cb: LogCallback, message: str) -> None:
    if log_cb:
        log_cb(message)


def _computer_name() -> str:
    try:
        return socket.gethostname() or os.environ.get("COMPUTERNAME", "")
    except Exception:
        return os.environ.get("COMPUTERNAME", "")


def wireless_display_installed() -> Optional[bool]:
    """檢查 Windows「無線顯示器」選用功能是否已安裝；無法判斷時回傳 None。

    只讀取登錄檔中選用功能的安裝狀態，不需要系統管理員權限。
    """
    if sys.platform != "win32":
        return None
    try:
        import winreg

        found = False
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, CBS_PACKAGES_KEY) as root:
            index = 0
            while True:
                try:
                    name = winreg.EnumKey(root, index)
                except OSError:
                    break
                index += 1
                if not name.startswith(WIRELESS_DISPLAY_PACKAGE_PREFIX):
                    continue
                found = True
                try:
                    with winreg.OpenKey(root, name) as key:
                        state, _ = winreg.QueryValueEx(key, "CurrentState")
                    if int(state) == CBS_STATE_INSTALLED:
                        return True
                except OSError:
                    continue
        if found:
            return False
    except Exception:
        pass
    # 較舊的 Windows 版本內建接收程式，不屬於選用功能
    windir = os.environ.get("WINDIR", r"C:\Windows")
    receiver = os.path.join(windir, "SystemApps", WIRELESS_DISPLAY_FOLDER, "Receiver.exe")
    if os.path.isfile(receiver):
        return True
    return None


def open_windows_wireless_display(log_cb: LogCallback = None) -> tuple[bool, str]:
    """開啟 Windows「無線顯示器」接收視窗；尚未安裝選用功能時改為開啟「選用功能」設定頁並說明安裝步驟。"""
    if sys.platform != "win32":
        msg = tr("此快速通道僅支援 Windows 系統。")
        _log(log_cb, msg)
        return False, msg

    if wireless_display_installed() is False:
        try:
            os.startfile("ms-settings:optionalfeatures")
        except Exception as exc:
            msg = tr("無法自動開啟 Windows 無線投影設定：{error}", error=exc)
            _log(log_cb, msg)
            return False, msg
        _log(log_cb, tr("這台電腦尚未安裝 Windows「無線顯示器」選用功能，已開啟「選用功能」設定頁。"))
        _log(
            log_cb,
            tr("請按「新增選用功能」旁的「檢視功能」，搜尋「無線顯示器」並安裝（需連上網路，約需數分鐘），完成後再按一次「開啟無線投影接收」。"),
        )
        return (
            True,
            tr("尚未安裝 Windows「無線顯示器」選用功能，已開啟「選用功能」設定頁。請搜尋「無線顯示器」並安裝，完成後再按一次「開啟無線投影接收」。"),
        )

    name = _computer_name()
    try:
        os.startfile(WIRELESS_DISPLAY_APP)
        _log(log_cb, tr("已開啟 Windows「無線顯示器」接收視窗，這台電腦的名稱為「{name}」。", name=name))
        _log(
            log_cb,
            tr("請在手機的快速設定按「Smart View」（或「螢幕投放」），選擇「{name}」。手機連上後，接收視窗通常會自動切換成全螢幕。", name=name),
        )
        _log(
            log_cb,
            tr("若手機找不到這台電腦：確認電腦的 Wi-Fi 已開啟、關閉 VPN，並在 Windows「投影到此電腦」設定頁確認已允許投影到這台電腦。"),
        )
        return True, tr("已開啟「無線顯示器」接收視窗，請在手機的快速設定按「Smart View」並選擇「{name}」。", name=name)
    except Exception:
        pass

    try:
        os.startfile("ms-settings:project")
        _log(log_cb, tr("已開啟 Windows「投影到此電腦」設定頁。"))
        _log(log_cb, tr("請按設定頁中的「啟動 [無線顯示器] 應用程式以投影到此電腦」，再從手機的快速設定按「Smart View」進行投影。"))
        return (
            True,
            tr("已開啟 Windows「投影到此電腦」設定頁，請按「啟動 [無線顯示器] 應用程式以投影到此電腦」，再用手機的 Smart View 選擇這台電腦。"),
        )
    except Exception as exc:
        msg = tr("無法自動開啟 Windows 無線投影設定：{error}", error=exc)
        _log(log_cb, msg)
        return False, msg


def phone_link_installed() -> Optional[bool]:
    """以「手機連結」註冊的 ms-phone 通訊協定判斷是否已安裝；無法判斷時回傳 None。"""
    if sys.platform != "win32":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, PHONE_LINK_PROTOCOL):
            return True
    except FileNotFoundError:
        return False
    except Exception:
        return None


def open_phone_link(log_cb: LogCallback = None) -> tuple[bool, str]:
    """開啟 Windows「手機連結」；未安裝時開啟 Microsoft Store 的下載頁面。"""
    if sys.platform != "win32":
        msg = tr("此快速通道僅支援 Windows 系統。")
        _log(log_cb, msg)
        return False, msg

    if phone_link_installed() is False:
        try:
            os.startfile(PHONE_LINK_STORE)
        except Exception as exc:
            msg = tr("無法開啟「手機連結」：{error}", error=exc)
            _log(log_cb, msg)
            return False, msg
        msg = tr("這台電腦沒有安裝「手機連結」，已開啟 Microsoft Store 下載頁面，安裝後再按一次「開啟手機連結」。")
        _log(log_cb, msg)
        return True, msg

    try:
        os.startfile(PHONE_LINK_APP)
    except Exception as exc:
        msg = tr("無法開啟「手機連結」：{error}", error=exc)
        _log(log_cb, msg)
        return False, msg
    _log(log_cb, tr("已開啟「手機連結」。"))
    _log(
        log_cb,
        tr("第一次使用：在電腦選「Android」，再到手機的快速設定按「連結至 Windows」，登入和電腦相同的 Microsoft 帳戶並掃描電腦上的 QR 碼。"),
    )
    _log(
        log_cb,
        tr("之後每次使用：在「手機連結」上方按「應用程式」，開啟手機畫面後即可用滑鼠操作手機（三星等支援機型）。"),
    )
    return True, tr("已開啟「手機連結」，第一次使用請依執行紀錄的步驟和手機配對。")
