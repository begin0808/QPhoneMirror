"""QPhoneMirror 程式一鍵更新：向 GitHub 查詢新版、下載並驗證 SHA-256、解壓縮，再交給新版程式替換。

只替換程式本體（QPhoneMirror.exe、_internal、說明檔）；bin（核心）、config（設定）、captures（截圖與錄影）
完全保留，更新後不必重新下載核心。實際替換由 core/self_update_apply.py 在舊版關閉後執行。
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Callable, Optional, Tuple

import requests

from config.i18n import is_english, tr
from config.settings import APP_VERSION, GITHUB_URL, get_app_dir
from core.self_update_apply import APPLY_FLAG, EXE_NAME, RESULT_FILE_NAME, UPDATE_DIR_NAME, long_path

ProgressCallback = Optional[Callable[[float, str], None]]

RELEASES_API = "https://api.github.com/repos/begin0808/QPhoneMirror/releases/latest"
RELEASES_LATEST_WEB = f"{GITHUB_URL}/releases/latest"
# 測試用：指向本機模擬的發布資訊（正式使用者不會設定這個環境變數）
FEED_OVERRIDE_ENV = "QPM_UPDATE_FEED_URL"

VERSION_RE = re.compile(r"^V(\d{8})(?:-(\d+))?$")
ASSET_RE = re.compile(r"^QPhoneMirror_V\d{8}(?:-\d+)?_Win64_Portable\.zip$", re.IGNORECASE)
VT_SHA_RE = re.compile(r"virustotal\.com/gui/file/([0-9a-fA-F]{64})")
LABEL_SHA_RE = re.compile(r"sha-?256.{0,80}?(?<![0-9a-f])([0-9a-f]{64})(?![0-9a-f])", re.IGNORECASE | re.DOTALL)
HTML_TAG_RE = re.compile(r"<[^>]+>")
HEADERS = {"User-Agent": "QPhoneMirror-Updater"}


class UpdateError(Exception):
    """查詢、下載或準備更新失敗；訊息已是給使用者看的文字。"""


@dataclass
class UpdateInfo:
    version: str
    notes: str
    page_url: str
    asset_name: str = ""
    download_url: str = ""
    sha256: str = ""
    size: int = 0


# ── 版本比較 ──
def parse_version(text: str) -> Optional[Tuple[int, int]]:
    m = VERSION_RE.match((text or "").strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2) or 1)


def is_newer(remote: str, local: str = APP_VERSION) -> bool:
    r, l = parse_version(remote), parse_version(local)
    return bool(r and l and r > l)


def can_self_update() -> bool:
    """只有打包後的免安裝版能自我更新；從原始碼執行時只提供下載頁連結。"""
    return bool(getattr(sys, "frozen", False))


def update_dir() -> Path:
    return get_app_dir() / UPDATE_DIR_NAME


# ── 發布說明 ──
def pick_notes_language(body: str) -> str:
    """發布說明為「中文 --- English」兩段，依介面語言取一段並去掉 Markdown 符號。"""
    body = (body or "").replace("\r\n", "\n")
    parts = re.split(r"\n-{3,}\n", body, maxsplit=1)
    text = parts[1] if (is_english() and len(parts) > 1) else parts[0]
    lines = []
    for line in text.strip().splitlines():
        line = re.sub(r"^#{1,6}\s*", "", line)
        line = line.replace("**", "").replace("`", "")
        line = re.sub(r"^\s*[-*]\s+", "• ", line)
        lines.append(line.rstrip())
    return "\n".join(lines).strip()


def _sha_from_notes(body: str, asset_name: str = "") -> str:
    """從發布說明（Markdown 或 GitHub 發布頁的 HTML）找出壓縮檔的 SHA-256。

    依序找：緊接在壓縮檔名前面的雜湊（檔案校驗區塊）、VirusTotal 報告連結、「SHA-256」字樣後面的雜湊。
    """
    raw = body or ""
    text = html.unescape(HTML_TAG_RE.sub(" ", raw))
    if asset_name:
        m = re.search(rf"(?<![0-9a-f])([0-9a-f]{{64}})\s+\*?{re.escape(asset_name)}", text, re.IGNORECASE)
        if m:
            return m.group(1).lower()
    m = VT_SHA_RE.search(raw)
    if m:
        return m.group(1).lower()
    m = LABEL_SHA_RE.search(text)
    return m.group(1).lower() if m else ""


# ── 查詢最新版 ──
def check_latest(timeout: int = 12) -> UpdateInfo:
    feed = os.environ.get(FEED_OVERRIDE_ENV, "").strip()
    api_url = feed or RELEASES_API
    try:
        resp = requests.get(api_url, headers={**HEADERS, "Accept": "application/vnd.github+json"}, timeout=timeout)
    except Exception as exc:
        raise UpdateError(tr("無法連線到 GitHub 檢查更新，請確認網路連線後再試一次。（{error}）", error=exc)) from exc

    if resp.status_code == 200:
        try:
            data = resp.json()
        except Exception as exc:
            raise UpdateError(tr("GitHub 回傳的更新資訊格式不正確，請稍後再試。")) from exc
        if not isinstance(data, dict):
            raise UpdateError(tr("GitHub 回傳的更新資訊格式不正確，請稍後再試。"))
        tag = str(data.get("tag_name", "")).strip()
        body = str(data.get("body", "") or "")
        info = UpdateInfo(
            version=tag,
            notes=pick_notes_language(body),
            page_url=str(data.get("html_url") or f"{GITHUB_URL}/releases/tag/{tag}"),
        )
        assets = data.get("assets", []) or []
        for asset in assets if isinstance(assets, list) else []:
            if not isinstance(asset, dict):
                continue
            name = str(asset.get("name", ""))
            if ASSET_RE.match(name):
                info.asset_name = name
                info.download_url = str(asset.get("browser_download_url", ""))
                info.size = int(asset.get("size", 0) or 0)
                digest = str(asset.get("digest", "") or "")
                if digest.lower().startswith("sha256:"):
                    info.sha256 = digest.split(":", 1)[1].strip().lower()
                break
        if not info.sha256:
            info.sha256 = _sha_from_notes(body, info.asset_name)
        if not parse_version(tag):
            raise UpdateError(tr("無法辨識最新版的版本號：{tag}", tag=tag or "?"))
        return info

    if feed:
        raise UpdateError(tr("檢查更新失敗（HTTP {code}）。", code=resp.status_code))

    # API 查詢次數受限（學校或公司共用網路常見）：改由下載頁轉址取得最新版本號
    try:
        web = requests.get(RELEASES_LATEST_WEB, headers=HEADERS, allow_redirects=True, timeout=timeout)
        web.raise_for_status()
    except Exception as exc:
        raise UpdateError(tr("無法連線到 GitHub 檢查更新，請確認網路連線後再試一次。（{error}）", error=exc)) from exc
    if "/releases/tag/" not in web.url:
        raise UpdateError(tr("檢查更新失敗（HTTP {code}）。", code=resp.status_code))
    tag = web.url.rstrip("/").split("/releases/tag/")[-1]
    if not parse_version(tag):
        raise UpdateError(tr("無法辨識最新版的版本號：{tag}", tag=tag))
    asset = f"QPhoneMirror_{tag}_Win64_Portable.zip"
    return UpdateInfo(
        version=tag,
        notes="",
        page_url=web.url,
        asset_name=asset,
        download_url=f"{GITHUB_URL}/releases/download/{tag}/{asset}",
        sha256=_sha_from_notes(web.text, asset),
    )


# ── 準備更新 ──
def check_writable(app_dir: Optional[Path] = None) -> bool:
    """確認程式資料夾可寫入（放在 Program Files、防寫隨身碟或還原卡電腦時通常不行）。"""
    app_dir = app_dir or get_app_dir()
    probe_dir = app_dir / UPDATE_DIR_NAME
    try:
        probe_dir.mkdir(parents=True, exist_ok=True)
        probe = probe_dir / f".write_test_{os.getpid()}"
        probe.write_bytes(b"ok")
        probe.unlink()
        return True
    except Exception:
        return False


def download_and_prepare(
    info: UpdateInfo,
    progress_cb: ProgressCallback = None,
    cancel_event: Optional[threading.Event] = None,
) -> Path:
    """下載新版壓縮檔、驗證 SHA-256 並解壓縮到 _update/staging；回傳新版程式資料夾（含 QPhoneMirror.exe）。"""
    if not info.download_url:
        raise UpdateError(tr("找不到新版的免安裝版壓縮檔，請改到下載頁手動下載。"))
    if not re.fullmatch(r"[0-9a-f]{64}", info.sha256 or ""):
        raise UpdateError(tr("找不到新版的 SHA-256 驗證碼，為了安全不會自動安裝，請改到下載頁手動下載。"))

    base = update_dir()
    staging = base / "new"
    for old in (staging, base / "backup"):
        if os.path.lexists(long_path(old)):
            shutil.rmtree(long_path(old), ignore_errors=True)
    base.mkdir(parents=True, exist_ok=True)
    part = base / "download.zip.part"
    part.unlink(missing_ok=True)

    def _emit(p: float, text: str) -> None:
        if progress_cb:
            try:
                progress_cb(p, text)
            except Exception:
                pass

    _emit(0.02, tr("正在下載新版 {version}...", version=info.version))
    hasher = hashlib.sha256()
    try:
        with requests.get(info.download_url, headers=HEADERS, stream=True, timeout=30) as dl, open(part, "wb") as out:
            dl.raise_for_status()
            total = int(dl.headers.get("content-length", 0) or info.size or 0)
            done = 0
            for chunk in dl.iter_content(chunk_size=262144):
                if cancel_event is not None and cancel_event.is_set():
                    raise UpdateError(tr("已取消更新。"))
                if not chunk:
                    continue
                out.write(chunk)
                hasher.update(chunk)
                done += len(chunk)
                if total > 0:
                    _emit(
                        0.02 + 0.83 * min(done / total, 1.0),
                        tr("下載中 {done} / {total} MB...", done=f"{done / 1048576:.1f}", total=f"{total / 1048576:.1f}"),
                    )
    except UpdateError:
        part.unlink(missing_ok=True)
        raise
    except Exception as exc:
        part.unlink(missing_ok=True)
        raise UpdateError(tr("下載新版失敗：{error}", error=exc)) from exc

    if hasher.hexdigest().lower() != info.sha256.lower():
        part.unlink(missing_ok=True)
        raise UpdateError(tr("檔案完整性驗證失敗（SHA-256 不符），請重新下載。"))

    if cancel_event is not None and cancel_event.is_set():
        part.unlink(missing_ok=True)
        raise UpdateError(tr("已取消更新。"))
    _emit(0.88, tr("驗證完成，正在解壓縮新版..."))
    try:
        new_root = _extract(part, staging, cancel_event)
    except UpdateError:
        discard_prepared()
        raise
    except Exception as exc:
        discard_prepared()
        raise UpdateError(tr("解壓縮新版失敗：{error}", error=exc)) from exc
    finally:
        part.unlink(missing_ok=True)
    _emit(1.0, tr("新版已準備完成。"))
    return new_root


def discard_prepared() -> None:
    """取消或失敗時，刪除已解壓縮的新版暫存。"""
    staging = update_dir() / "new"
    if os.path.lexists(long_path(staging)):
        shutil.rmtree(long_path(staging), ignore_errors=True)


def _extract(zip_path: Path, staging: Path, cancel_event: Optional[threading.Event] = None) -> Path:
    """解壓縮到 staging；去掉壓縮檔最外層的「QPhoneMirror_免安裝版_Vxxx」資料夾並使用長路徑格式，
    避免程式資料夾路徑較深時，_internal 內的長檔名超過 Windows 260 字元限制。"""
    with zipfile.ZipFile(zip_path) as zf:
        members = [m for m in zf.infolist() if m.filename.replace("\\", "/").strip("/")]
        names = [m.filename.replace("\\", "/") for m in members]
        for name in names:
            parts = PurePosixPath(name).parts
            if name.startswith("/") or ":" in name or ".." in parts:
                raise UpdateError(tr("新版壓縮檔內容異常，已停止更新。"))
        tops = {n.split("/", 1)[0] for n in names}
        prefix = ""
        if len(tops) == 1 and f"{next(iter(tops))}/{EXE_NAME}" in names:
            prefix = next(iter(tops)) + "/"
        if not any(n == prefix + EXE_NAME for n in names):
            raise UpdateError(tr("新版壓縮檔內找不到 QPhoneMirror.exe，已停止更新。"))
        os.makedirs(long_path(staging), exist_ok=True)
        for member, name in zip(members, names):
            if cancel_event is not None and cancel_event.is_set():
                raise UpdateError(tr("已取消更新。"))
            rel = name[len(prefix):] if prefix and name.startswith(prefix) else name
            if not rel or rel == "/":
                continue
            dest = long_path(staging / Path(*PurePosixPath(rel).parts))
            if name.endswith("/"):
                os.makedirs(dest, exist_ok=True)
                continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with zf.open(member) as src, open(dest, "wb") as dst:
                shutil.copyfileobj(src, dst, 1048576)
    if not os.path.isdir(long_path(staging / "_internal")):
        raise UpdateError(tr("新版壓縮檔內找不到 QPhoneMirror.exe，已停止更新。"))
    return staging


def launch_applier(new_root: Path, to_version: str) -> None:
    """啟動新版程式執行替換；它會等目前的程式關閉後才開始。"""
    env = dict(os.environ)
    env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"
    cmd = [
        str(new_root / EXE_NAME),
        APPLY_FLAG,
        str(get_app_dir()),
        str(os.getpid()),
        APP_VERSION,
        to_version,
    ]
    subprocess.Popen(cmd, cwd=str(new_root), env=env, close_fds=True)


# ── 更新後：讀取結果並清理 ──
def read_update_result() -> Optional[dict]:
    path = update_dir() / RESULT_FILE_NAME
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        data = None
    try:
        path.unlink()
    except Exception:
        pass
    return data if isinstance(data, dict) else None


def cleanup_update_dir(wait_sec: float = 60.0) -> bool:
    """刪除 _update 暫存（替換程式可能還在結束中，檔案暫時被占用，因此重試一段時間）。"""
    base = update_dir()
    deadline = time.monotonic() + wait_sec
    while os.path.lexists(long_path(base)):
        shutil.rmtree(long_path(base), ignore_errors=True)
        if not os.path.lexists(long_path(base)):
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(2.0)
    return True
