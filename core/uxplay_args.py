"""uxplay-windows 攜帶版核心的參數檔（arguments.txt）檢查、自動修正與重設。

攜帶版核心把 UxPlay 參數存在 %APPDATA%\\leapbtw\\uxplay-windows\\arguments.txt，
只用半形空白切開參數；遇到不認得的參數、缺少設定值或「-r」不是 R／L 時，
UxPlay 會直接 exit(1)，整個核心在一秒內結束，而且不會跳出任何錯誤視窗。
使用者在系統匣「Edit UxPlay Arguments」把裝置名稱打成有空格、或換行加參數，就會踩到。
這個檔案跟著 Windows 帳號走，換新版 QPhoneMirror 或重新下載核心都不會重設，
所以由程式在開啟接收器前先檢查並修正，讓使用者不必自己找檔案。
"""

from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, List, Optional, Tuple

from config.i18n import tr

DEFAULT_ARGS = "-n uxplay-windows -nh"
ARGS_FILE_NAME = "arguments.txt"
BACKUP_KEEP = 5

# 依 libuxplay（uxplay-windows 2.0.0.1736 內含版本）的 parse_arguments 整理
_NO_VALUE = {
    "-FPSdata", "-a", "-avdec", "-bt709", "-fs", "-h265", "-nh", "-nofreeze", "-nohold", "-o",
    "-rpi", "-rpifb", "-rpigl", "-rpiwl", "-taper", "-v4l2",
}
_REQUIRED_VALUE = {
    "-allow", "-artp", "-as", "-block", "-db", "-f", "-fps", "-md", "-n", "-r", "-reset", "-s", "-scrsv",
    "-vc", "-vd", "-vp", "-vrtp", "-vs",
}
_OPTIONAL_VALUE = {
    "-admp", "-al", "-async", "-ble", "-ca", "-d", "-dacp", "-hls", "-key", "-lang", "-m",
    "-mp4", "-nc", "-p", "-pin", "-pw", "-rc", "-reg", "-restrict", "-srgb", "-vdmp", "-vol", "-vsync",
}
# 可以接兩個值的參數（例如「-admp 5 audio」「-p tcp 7100」）
_TWO_VALUES = {"-p", "-admp", "-vdmp"}
# 負數設定值（例如「-db -30」「-db -30:0」）不是參數
_NEGATIVE_VALUE_RE = re.compile(r"^-\.?\d")
# 這些參數會讓 UxPlay 印出說明或版本後直接結束（-t 已被移除，會以錯誤結束）
_EXIT_OPTIONS = {"-h", "-help", "--help", "-?", "-v", "-t"}
_KNOWN = _NO_VALUE | _REQUIRED_VALUE | _OPTIONAL_VALUE | _EXIT_OPTIONS

# 全形或長得像「-」的符號（中文輸入法常打出來）
_DASH_LIKE = "－—–‐‑−﹣"
_WHITESPACE_RE = re.compile(r"[\s　]+")


@dataclass
class ArgsCheck:
    """檢查結果：fixed 為修正後的內容，fixes 為給使用者看的修正說明（空串列代表不需修正）。"""

    original: str
    fixed: str
    fixes: List[str] = field(default_factory=list)

    @property
    def needs_fix(self) -> bool:
        return bool(self.fixes)


def args_file_path() -> Path:
    """攜帶版核心的參數檔位置（Qt 的 AppDataLocation：%APPDATA%\\leapbtw\\uxplay-windows）。"""
    base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
    return Path(base) / "leapbtw" / "uxplay-windows" / ARGS_FILE_NAME


SETTINGS_KEY = r"Software\leapbtw\uxplay-windows"
BLE_VALUE = "ble_enabled"


def has_non_ascii_profile() -> bool:
    """Windows 使用者資料夾（或 AppData）路徑是否含有中文等非英文字元。

    攜帶版核心預設開啟「藍牙探索」，會把 -ble %APPDATA%\\...\\uxplay_status.ble 交給 UxPlay；
    核心以 UTF-8 傳入路徑，UxPlay 卻用系統字碼頁檢查檔案能否寫入，路徑有中文時一定失敗，
    於是 exit(1)，核心不到一秒就結束（使用者名稱是中文的電腦都會遇到）。
    """
    paths = [os.environ.get("USERPROFILE", ""), os.environ.get("APPDATA", ""), str(args_file_path())]
    return any(p and not p.isascii() for p in paths)


def disable_ble_if_needed(log_cb: Optional[Callable[[str], None]] = None) -> bool:
    """使用者資料夾路徑有中文時，關閉核心的藍牙探索（iPhone 仍會透過 Wi-Fi 找到電腦）。

    設定存在核心的 QSettings（HKCU\\Software\\leapbtw\\uxplay-windows 的 ble_enabled）。
    有實際修改才回傳 True 並寫進執行紀錄；已經是關閉狀態就不重複提示。
    """
    if os.name != "nt" or not has_non_ascii_profile():
        return False
    import winreg

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, SETTINGS_KEY) as key:
        try:
            value, _kind = winreg.QueryValueEx(key, BLE_VALUE)
        except FileNotFoundError:
            value = None
        if str(value).strip().lower() == "false":
            return False
        winreg.SetValueEx(key, BLE_VALUE, 0, winreg.REG_SZ, "false")
    if log_cb:
        log_cb(
            tr(
                "這台電腦的 Windows 使用者資料夾名稱含有中文，AirPlay 核心的「藍牙探索」功能在這種路徑下會讓核心無法啟動，"
                "已自動關閉藍牙探索（iPhone 仍會透過 Wi-Fi 找到電腦，不影響投影）。"
            )
        )
    return True


def read_args() -> Optional[str]:
    """讀取參數檔；檔案不存在（核心第一次啟動會自動建立預設值）或讀不到時回傳 None。"""
    path = args_file_path()
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return None


def _qt_tokens(content: str) -> List[str]:
    """與核心相同的切法：去掉頭尾空白後只用半形空白切開（換行、全形空白不會被切開）。"""
    return [t for t in content.strip().split(" ") if t]


def is_default(content: Optional[str]) -> bool:
    return content is None or _qt_tokens(content) == _qt_tokens(DEFAULT_ARGS)


def check_args(content: str, drop_unknown: bool = False) -> ArgsCheck:
    """找出會讓核心直接結束的寫法並產生修正後的內容。

    drop_unknown=False（開啟接收器前）：保留不認得的參數與它後面的值，避免核心改版新增的參數被誤刪。
    drop_unknown=True（核心已經很快結束時）：一併移除不認得的參數。
    """
    fixes: List[str] = []

    def _note(msg: str) -> None:
        if msg not in fixes:
            fixes.append(msg)

    raw_tokens = _qt_tokens(content)
    if any(re.search(r"[\r\n\t\v\f]", t) for t in raw_tokens):
        _note(tr("參數有換行，已改成寫在同一行"))
    if any("　" in t for t in raw_tokens):
        _note(tr("全形空白已改成半形空白"))

    tokens = [t for t in _WHITESPACE_RE.split(content.strip()) if t]
    normalized: List[str] = []
    for tok in tokens:
        if tok[0] in _DASH_LIKE and len(tok) > 1:
            _note(tr("全形的「－」已改成半形的「-」"))
            tok = "-" + tok.lstrip(_DASH_LIKE)
        normalized.append(tok)

    def _is_option(tok: str) -> bool:
        return tok.startswith("-") and not _NEGATIVE_VALUE_RE.match(tok)

    out: List[str] = []
    i, n = 0, len(normalized)
    while i < n:
        tok = normalized[i]
        nxt = normalized[i + 1] if i + 1 < n else None

        if tok == "-n":
            pieces = []
            j = i + 1
            while j < n and not _is_option(normalized[j]):
                pieces.append(normalized[j])
                j += 1
            if not pieces:
                _note(tr("裝置名稱「-n」後面沒有名稱，已移除"))
            else:
                name = "-".join(pieces)
                if len(pieces) > 1:
                    _note(tr("裝置名稱中間不能有空格，已改為「{name}」", name=name))
                out += ["-n", name]
            i = j
            continue

        if tok in _EXIT_OPTIONS:
            _note(tr("已移除會讓核心直接結束的參數「{arg}」", arg=tok))
            i += 1
            continue

        if _is_option(tok) and tok not in _KNOWN:
            # 不認得的參數：開啟前保留（連同後面的值），核心已經結束時才移除
            j = i + 1
            while j < n and not _is_option(normalized[j]):
                j += 1
            if drop_unknown:
                _note(tr("已移除核心不認得的參數「{arg}」", arg=" ".join(normalized[i:j])))
            else:
                out += normalized[i:j]
            i = j
            continue

        if tok in _REQUIRED_VALUE:
            if nxt is None or _is_option(nxt):
                _note(tr("參數「{arg}」後面缺少設定值，已移除", arg=tok))
                i += 1
                continue
            if tok == "-r":
                value = nxt.upper()
                if value not in ("R", "L"):
                    _note(tr("「-r」只能接 R（向右轉）或 L（向左轉），已移除「-r {value}」", value=nxt))
                    i += 2
                    continue
                if value != nxt:
                    _note(tr("「-r {value}」已改成大寫「-r {fixed}」", value=nxt, fixed=value))
                out += ["-r", value]
                i += 2
                continue
            out += [tok, nxt]
            i += 2
            continue

        if tok in _OPTIONAL_VALUE:
            out.append(tok)
            i += 1
            max_values = 2 if tok in _TWO_VALUES else 1
            taken = 0
            while taken < max_values and i < n and not _is_option(normalized[i]):
                if tok == "-p" and taken == 1 and out[-1] not in ("tcp", "udp"):
                    break
                out.append(normalized[i])
                i += 1
                taken += 1
            continue

        if tok in _NO_VALUE:
            out.append(tok)
            i += 1
            continue

        # 沒有對應參數的文字（例如名稱的空格把名稱拆開、或多打的字）：核心會當成不認得的參數而結束
        _note(tr("已移除多出來的文字「{word}」", word=tok))
        i += 1

    fixed = " ".join(out) if out else DEFAULT_ARGS
    if not out and _qt_tokens(content):
        _note(tr("沒有可用的參數，已恢復預設值"))
    return ArgsCheck(original=content, fixed=fixed, fixes=fixes)


def _backup(path: Path) -> Optional[Path]:
    """把目前的參數檔備份成 arguments.txt.bak-日期時間，只保留最近幾份。"""
    if not path.is_file():
        return None
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup = path.with_name(f"{ARGS_FILE_NAME}.bak-{stamp}")
    seq = 1
    while backup.exists():
        # 同一秒內備份兩次時加上序號，不覆蓋前一份
        backup = path.with_name(f"{ARGS_FILE_NAME}.bak-{stamp}-{seq}")
        seq += 1
    backup.write_bytes(path.read_bytes())
    olds = sorted(path.parent.glob(f"{ARGS_FILE_NAME}.bak-*"))
    for old in olds[:-BACKUP_KEEP]:
        try:
            old.unlink()
        except OSError:
            pass
    return backup


def write_args(content: str) -> Tuple[bool, str]:
    """先備份再寫入新的參數；回傳 (是否成功, 備份檔路徑或錯誤訊息)。"""
    path = args_file_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        backup = _backup(path)
        path.write_text(content, encoding="utf-8")
        return True, str(backup) if backup else ""
    except OSError as exc:
        return False, str(exc)


def reset_to_default() -> Tuple[bool, str]:
    """把參數恢復成核心的預設值（舊設定會先備份）。"""
    return write_args(DEFAULT_ARGS)


def repair_args(drop_unknown: bool, log_cb: Optional[Callable[[str], None]] = None) -> bool:
    """檢查參數檔，有問題就自動修正並寫進執行紀錄；有修正時回傳 True。"""
    content = read_args()
    if content is None:
        return False
    result = check_args(content, drop_unknown=drop_unknown)
    if not result.needs_fix:
        return False
    ok, info = write_args(result.fixed)
    if log_cb is None:
        return ok
    if not ok:
        log_cb(tr("AirPlay 核心的參數設定有誤，但無法自動修正：{error}", error=info))
        return False
    log_cb(
        tr(
            "AirPlay 核心的參數設定有誤，已自動修正：{fixes}。修正後的參數：{args}",
            fixes=tr("；").join(result.fixes),
            args=result.fixed,
        )
    )
    if info:
        log_cb(tr("原本的設定已備份到：{path}", path=info))
    return True
