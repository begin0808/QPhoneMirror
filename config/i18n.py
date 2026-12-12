"""QPhoneMirror 介面語言（繁體中文／English）。

- 程式碼中的介面文字一律以繁體中文原文撰寫，並以 tr() 包住；英文模式時依中文原文查 locale_en.EN 對照表。
- 查不到英文對照時直接顯示中文原文，不會出錯（scripts 檢查工具會找出缺漏的對照）。
- 語言於程式啟動時決定，切換後需重新啟動才會套用，避免各分頁半新半舊。
- 設定檔未指定語言時，依 Windows 顯示語言自動選擇：中文系統為繁體中文，其他為英文。
"""

from __future__ import annotations

import json
import sys
from typing import Any, Optional

from config.settings import get_settings_path

LANG_ZH = "zh_TW"
LANG_EN = "en"
SUPPORTED_LANGUAGES = (LANG_ZH, LANG_EN)

# 下拉選單顯示名稱固定以各自語言呈現，讓看不懂目前語言的使用者也能找到自己的語言
LANGUAGE_DISPLAY_NAMES = {
    LANG_ZH: "繁體中文",
    LANG_EN: "English",
}

_current: Optional[str] = None


def detect_system_language() -> str:
    """依 Windows 顯示語言判斷預設介面語言（主要語言編號 0x04 為中文）。"""
    if sys.platform == "win32":
        try:
            import ctypes

            lang_id = int(ctypes.windll.kernel32.GetUserDefaultUILanguage())
            return LANG_ZH if (lang_id & 0x3FF) == 0x04 else LANG_EN
        except Exception:
            pass
    return LANG_ZH


def _read_saved_language() -> str:
    try:
        raw = json.loads(get_settings_path().read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            value = str(raw.get("language", "")).strip()
            if value in SUPPORTED_LANGUAGES:
                return value
    except Exception:
        pass
    return ""


def get_language() -> str:
    """回傳目前介面語言；第一次呼叫時讀取設定檔，未設定則依系統語言決定。"""
    global _current
    if _current is None:
        _current = _read_saved_language() or detect_system_language()
    return _current


def set_language(code: str) -> None:
    """直接指定本次執行的介面語言（供測試與截圖工具使用；一般切換請寫入設定檔後重新啟動）。"""
    global _current
    _current = code if code in SUPPORTED_LANGUAGES else LANG_ZH


def is_english() -> bool:
    return get_language() == LANG_EN


def tr(text: str, **kwargs: Any) -> str:
    """翻譯介面文字：text 為繁體中文原文，kwargs 為 {name} 形式的佔位值。"""
    result = text
    if is_english():
        from config.locale_en import EN

        result = EN.get(text, text)
    if kwargs:
        try:
            return result.format(**kwargs)
        except (KeyError, IndexError, ValueError):
            return text.format(**kwargs)
    return result
