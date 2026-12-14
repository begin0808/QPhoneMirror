"""QPhoneMirror 跨平台手機投影工具程式入口點。"""

from __future__ import annotations

import sys
from pathlib import Path

# 確保專案根目錄在模組搜尋路徑中
ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def main() -> None:
    # 一鍵更新的替換階段：由新版程式帶參數執行，替換完成後重新開啟程式，不載入主視窗
    from core.self_update_apply import run_from_argv

    code = run_from_argv(sys.argv[1:])
    if code is not None:
        sys.exit(code)

    import customtkinter as ctk

    from ui.app_window import QPhoneMirrorApp

    ctk.set_default_color_theme("green")
    app = QPhoneMirrorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
