"""QPhoneMirror 一鍵打包腳本（自動更新當日版本號並產出免裝 Python 的獨立 .exe 攜帶版）。

用法：python build_exe.py                     版本號為當日日期（例如 V20261212）
      python build_exe.py --version V20261212-2  同一天需要再次發布時，手動指定版本號
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent
ASSETS_DIR = ROOT / "assets"
ICON_PATH = ASSETS_DIR / "qphonemirror.ico"
DIST_NAME = "QPhoneMirror_免安裝版"
# 版本號格式：V + 8 位日期，同日重新發布時可加上 -2、-3 等序號
VERSION_PATTERN = r"V\d{8}(?:-\d+)?"

# 專用的乾淨打包環境：只安裝 requirements.txt，避免把系統 Python 上不相干的套件（如 cryptography、setuptools）打包進去
BUILD_VENV = ROOT / ".venv-build"
IN_VENV_FLAG = "QPM_BUILD_IN_VENV"
# 發布資料夾內屬於使用者的資料：打包前移到備份資料夾，壓縮檔產生後再搬回
USER_DATA_ITEMS = ("captures", "config", "bin")


def ensure_clean_build_env() -> None:
    """若目前不是在專用打包環境中執行，就建立或更新 .venv-build，並改用它重新執行本腳本。

    加上 --use-current-python 參數可略過此步驟（直接使用目前的 Python 打包）。
    """
    if os.environ.get(IN_VENV_FLAG) == "1" or "--use-current-python" in sys.argv:
        return
    venv_python = BUILD_VENV / "Scripts" / "python.exe"
    if not venv_python.is_file():
        print(f"正在建立乾淨的打包環境：{BUILD_VENV} ...")
        subprocess.run([sys.executable, "-m", "venv", str(BUILD_VENV)], check=True)
    print("正在安裝或確認打包所需套件（依 requirements.txt）...")
    subprocess.run(
        [str(venv_python), "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", str(ROOT / "requirements.txt")],
        check=True,
    )
    env = dict(os.environ)
    env[IN_VENV_FLAG] = "1"
    result = subprocess.run([str(venv_python), str(Path(__file__).resolve()), *sys.argv[1:]], env=env, cwd=str(ROOT))
    sys.exit(result.returncode)


def is_folder_in_use(folder: Path) -> bool:
    """嘗試把資料夾改名再改回來；若 QPhoneMirror.exe 或其核心正在執行，Windows 會拒絕改名。"""
    if not folder.exists():
        return False
    probe = folder.with_name(folder.name + "_inuse_check")
    try:
        os.replace(folder, probe)
        os.replace(probe, folder)
        return False
    except OSError:
        return True


def backup_user_data(release_dir: Path) -> Optional[Path]:
    """把發布資料夾中的錄影、設定與已下載核心移到 dist/ 下的備份資料夾，回傳備份位置（沒有資料時回傳 None）。"""
    if not release_dir.exists():
        return None
    to_move = []
    for name in USER_DATA_ITEMS:
        item = release_dir / name
        if item.is_dir() and any(p.is_file() for p in item.rglob("*")):
            to_move.append(item)
    if not to_move:
        return None
    backup_dir = ROOT / "dist" / f"_使用者資料備份_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    backup_dir.mkdir(parents=True)
    for item in to_move:
        os.replace(item, backup_dir / item.name)
    return backup_dir


def restore_user_data(backup_dir: Path, release_dir: Path) -> None:
    """把備份資料夾中的使用者資料搬回新的發布資料夾（取代打包時建立的空資料夾）。"""
    for item in sorted(backup_dir.iterdir()):
        target = release_dir / item.name
        if target.exists():
            shutil.rmtree(target)
        os.replace(item, target)
    backup_dir.rmdir()


def requested_version() -> Optional[str]:
    """讀取 --version 參數（例如 --version V20261212-2）；格式不符時直接結束打包。"""
    args = sys.argv[1:]
    for idx, arg in enumerate(args):
        if arg.startswith("--version="):
            value = arg.split("=", 1)[1]
        elif arg == "--version" and idx + 1 < len(args):
            value = args[idx + 1]
        else:
            continue
        if not re.fullmatch(VERSION_PATTERN, value):
            print(f"版本號格式不正確：{value}（應為 V + 8 位日期，可加 -序號，例如 V20261212-2）")
            sys.exit(2)
        return value
    return None


def sync_build_version() -> str:
    """將 config/settings.py 與中英文說明檔的版本號更新為當日日期 (VYYYYMMDD)，或 --version 指定的版本號。"""
    today_ver = requested_version() or f"V{datetime.now().strftime('%Y%m%d')}"
    today_year = datetime.now().strftime("%Y")

    settings_file = ROOT / "config" / "settings.py"
    if settings_file.is_file():
        content = settings_file.read_text(encoding="utf-8")
        content = re.sub(rf'APP_VERSION\s*=\s*"{VERSION_PATTERN}"', f'APP_VERSION = "{today_ver}"', content)
        content = re.sub(r'COPYRIGHT_YEAR\s*=\s*"\d{4}"', f'COPYRIGHT_YEAR = "{today_year}"', content)
        settings_file.write_text(content, encoding="utf-8")

    readme_file = ROOT / "README_使用說明.txt"
    if readme_file.is_file():
        r_content = readme_file.read_text(encoding="utf-8")
        r_content = re.sub(rf"版本：{VERSION_PATTERN}", f"版本：{today_ver}", r_content)
        readme_file.write_text(r_content, encoding="utf-8")

    readme_en = ROOT / "README_English.txt"
    if readme_en.is_file():
        e_content = readme_en.read_text(encoding="utf-8")
        e_content = re.sub(rf"Version: {VERSION_PATTERN}", f"Version: {today_ver}", e_content)
        e_content = re.sub(r"\(c\) \d{4} Studio0808", f"(c) {today_year} Studio0808", e_content)
        readme_en.write_text(e_content, encoding="utf-8")

    return today_ver


def generate_cute_icon(icon_path: Path) -> Path:
    """使用 Pillow 繪製可愛馬卡龍薄荷＋櫻花粉圓角手機圖示 (.ico)。"""
    from PIL import Image, ImageDraw

    icon_path.parent.mkdir(parents=True, exist_ok=True)
    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 薄荷綠大圓角背景
    draw.rounded_rectangle([14, 14, 242, 242], radius=64, fill="#56C596")
    # 奶油白圓角手機外框
    draw.rounded_rectangle([68, 36, 188, 220], radius=30, fill="#FFFDF9", outline="#3D405B", width=6)
    # 櫻花粉螢幕內頁
    draw.rounded_rectangle([82, 58, 174, 188], radius=16, fill="#FF8BA7")
    # 可愛表情細節
    draw.ellipse([104, 102, 118, 116], fill="#FFFDF9")
    draw.ellipse([138, 102, 152, 116], fill="#FFFDF9")
    draw.arc([110, 114, 146, 142], start=15, end=165, fill="#FFFDF9", width=5)
    # 底部 Home 圓點
    draw.ellipse([120, 198, 136, 212], fill="#56C596")

    img.save(
        icon_path,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    return icon_path


def build() -> None:
    version = sync_build_version()
    print(f"正在準備打包 QPhoneMirror.exe ({version}) ...")
    generate_cute_icon(ICON_PATH)
    print(f"已產生專屬彩色圖示：{ICON_PATH}")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--onedir",
        "--name",
        "QPhoneMirror",
        "--icon",
        str(ICON_PATH),
        "--collect-all",
        "customtkinter",
        "--collect-all",
        "soundcard",
        "--exclude-module",
        "matplotlib",
        "--exclude-module",
        "scipy",
        "--exclude-module",
        "pandas",
        "--exclude-module",
        "pytest",
        "--exclude-module",
        "IPython",
        "--exclude-module",
        "yaml",
        "--exclude-module",
        "bcrypt",
        "--exclude-module",
        "simplejson",
        # 執行時只需要視窗圖示；README 截圖（assets/screenshots）不打包進 exe
        "--add-data",
        f"{ICON_PATH};assets",
        str(ROOT / "main.py"),
    ]

    print("正在執行 PyInstaller 封裝...")
    res = subprocess.run(cmd, cwd=str(ROOT))
    if res.returncode != 0:
        print("PyInstaller 打包失敗，請檢查上方錯誤訊息。")
        sys.exit(res.returncode)

    built_dir = ROOT / "dist" / "QPhoneMirror"
    # 發布資料夾名稱加上版本號（例如 QPhoneMirror_免安裝版_V20261211），
    # 每次打包產生新資料夾，不必改名或覆蓋使用者正在使用、可能被檔案總管開啟的舊版資料夾
    release_dir = ROOT / "dist" / f"{DIST_NAME}_{version}"
    if is_folder_in_use(release_dir):
        print(f"\n[注意] 無法覆寫 {release_dir}：偵測到 QPhoneMirror.exe 或其核心正在執行中。")
        print("請先關閉已開啟的 QPhoneMirror 視窗（以及投影、錄影視窗），再重新執行 python build_exe.py。")
        sys.exit(2)

    # 先把使用者在發布資料夾中的錄影、設定與已下載核心移到備份，確保壓縮檔乾淨且不會刪到使用者資料
    backup_dir = backup_user_data(release_dir)
    if backup_dir is not None:
        print(f"已暫時將發布資料夾中的使用者資料（錄影、設定、核心）移至：{backup_dir}")

    try:
        zip_path, digest_hex = _assemble_release(built_dir, release_dir, version)
    finally:
        if backup_dir is not None:
            try:
                restore_user_data(backup_dir, release_dir)
                print("已將使用者資料搬回免安裝版資料夾。")
            except Exception as exc:
                print(f"[注意] 使用者資料搬回失敗（{exc}），資料仍完整保留在：{backup_dir}")

    print(f"\n打包完成！（版本 {version}）")
    print(f"免安裝版資料夾位置：{release_dir}")
    print(f"執行檔位置：{release_dir / 'QPhoneMirror.exe'}")
    print(f"GitHub Release 壓縮檔：{zip_path} ({zip_path.stat().st_size / (1024 * 1024):.1f} MB)")
    print(f"SHA-256：{digest_hex}")


def _assemble_release(built_dir: Path, release_dir: Path, version: str) -> tuple[Path, str]:
    """把 PyInstaller 產物整理成乾淨的免安裝資料夾，並產生發布用壓縮檔與 SHA-256。"""
    if release_dir.exists():
        shutil.rmtree(release_dir)
    built_dir.rename(release_dir)

    # 發布版維持零預裝第三方執行檔（由使用者於程式內一鍵下載官方核心，兼顧輕量與開源授權合規）
    target_bin = release_dir / "bin"
    if target_bin.exists():
        shutil.rmtree(target_bin, ignore_errors=True)
    (target_bin / "scrcpy").mkdir(parents=True, exist_ok=True)
    (target_bin / "uxplay").mkdir(parents=True, exist_ok=True)
    (target_bin / "ffmpeg").mkdir(parents=True, exist_ok=True)
    # 確保發布包不含個人設定與暫存錄影檔
    cfg_dir = release_dir / "config"
    if cfg_dir.exists():
        shutil.rmtree(cfg_dir, ignore_errors=True)
    cfg_dir.mkdir(parents=True, exist_ok=True)
    cap_dir = release_dir / "captures"
    if cap_dir.exists():
        shutil.rmtree(cap_dir, ignore_errors=True)
    cap_dir.mkdir(parents=True, exist_ok=True)

    for readme_name in ("README_使用說明.txt", "README_English.txt"):
        readme_src = ROOT / readme_name
        if readme_src.exists():
            shutil.copy2(readme_src, release_dir / readme_src.name)

    license_src = ROOT / "LICENSE"
    if license_src.exists():
        shutil.copy2(license_src, release_dir / license_src.name)

    # 產生供 GitHub Releases 直接上傳的乾淨免安裝壓縮檔與 SHA-256 校驗碼
    zip_name = f"QPhoneMirror_{version}_Win64_Portable.zip"
    zip_path = ROOT / "dist" / zip_name
    if zip_path.exists():
        zip_path.unlink()

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for item in sorted(release_dir.rglob("*")):
            rel = item.relative_to(release_dir.parent)
            if item.is_dir():
                # 保留空資料夾結構 (bin/scrcpy, bin/uxplay, bin/ffmpeg, config, captures)
                if not any(item.iterdir()):
                    zf.writestr(str(rel).replace("\\", "/") + "/", "")
            else:
                zf.write(item, arcname=str(rel).replace("\\", "/"))

    sha256 = hashlib.sha256()
    with open(zip_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            sha256.update(chunk)
    digest_hex = sha256.hexdigest()
    sha_path = ROOT / "dist" / f"{zip_name}.sha256"
    sha_path.write_text(f"{digest_hex}  {zip_name}\n", encoding="utf-8")
    return zip_path, digest_hex


if __name__ == "__main__":
    ensure_clean_build_env()
    build()
