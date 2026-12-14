"""檢查英文介面對照表是否完整：

1. 掃描所有 .py 檔中 tr("中文原文") 的字串，以及以 tr(常數名稱) 引用的模組常數；
2. 加上透過選項表（RES_OPTIONS 等）間接傳入 tr() 的中文顯示名稱；
3. 比對 config/locale_en.py 的 EN 對照表，列出缺漏、多餘、佔位符不一致與英文譯文中殘留中文的項目。
4. 確認「操作說明」英文版 GUIDE_CARDS_EN 與中文版章節數相同，且不含中文。

用法：python tools/check_i18n.py   （有問題時結束碼為 1）
"""

from __future__ import annotations

import ast
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

SCAN_DIRS = ("config", "core", "ui")
CJK = re.compile(r"[㐀-鿿＀-￯　-〿]")
# 這些模組層級常數的中文內容會在執行時經 tr() 翻譯（選項表、遙控按鍵、對話框列、主題名稱等）
INDIRECT_TABLES = {
    "RES_OPTIONS",
    "BITRATE_OPTIONS",
    "ORIENT_OPTIONS",
    "MODE_OPTIONS",
    "QUALITY_OPTIONS",
    "REMOTE_KEYS",
    "CORE_ROWS",
    "THEMES",
}


def _placeholders(text: str) -> set[str]:
    names = set()
    try:
        for _, field, _, _ in string.Formatter().parse(text):
            if field is not None:
                names.add(field)
    except ValueError:
        pass
    return names


def _collect_strings(node: ast.AST) -> list[str]:
    found = []
    for sub in ast.walk(node):
        if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and CJK.search(sub.value):
            found.append(sub.value)
    return found


def collect_keys() -> dict[str, set[str]]:
    """回傳 {中文原文: {出現位置...}}。"""
    keys: dict[str, set[str]] = {}

    def add(text: str, where: str) -> None:
        keys.setdefault(text, set()).add(where)

    for folder in SCAN_DIRS:
        for path in sorted((ROOT / folder).rglob("*.py")):
            if path.name == "locale_en.py":
                continue
            rel = path.relative_to(ROOT).as_posix()
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)

            constants: dict[str, str] = {}
            for stmt in tree.body:
                if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                    name = stmt.targets[0].id
                    if isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
                        constants[name] = stmt.value.value
                    if name in INDIRECT_TABLES:
                        for text in _collect_strings(stmt.value):
                            # THEMES 只翻譯顯示名稱，色票註解等不經 tr()
                            add(text, f"{rel}:{stmt.lineno}")
                elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                    if stmt.target.id in INDIRECT_TABLES and stmt.value is not None:
                        for text in _collect_strings(stmt.value):
                            add(text, f"{rel}:{stmt.lineno}")

            for node in ast.walk(tree):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "tr"):
                    continue
                if not node.args:
                    continue
                arg = node.args[0]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    add(arg.value, f"{rel}:{node.lineno}")
                elif isinstance(arg, ast.Name) and arg.id in constants:
                    add(constants[arg.id], f"{rel}:{node.lineno}")
    return keys


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    from config.locale_en import EN

    keys = collect_keys()
    # THEMES 內只有 display_name 會經 tr()，其餘中文（如註解字串）不需翻譯
    from config.themes import THEMES

    theme_names = {t["display_name"] for t in THEMES.values()}
    for text in list(keys):
        if any("themes.py" in w for w in keys[text]) and text not in theme_names:
            del keys[text]

    problems = 0
    missing = [k for k in keys if k not in EN]
    unused = [k for k in EN if k not in keys]
    mismatched = [k for k in keys if k in EN and _placeholders(k) != _placeholders(EN[k])]
    leftover_cjk = [k for k, v in EN.items() if CJK.search(v)]

    # 「操作說明」英文版為獨立改寫的內容，只檢查章節數與是否殘留中文
    from config.locale_en import GUIDE_CARDS_EN
    from ui.tab_guide import GUIDE_CARDS

    if len(GUIDE_CARDS_EN) != len(GUIDE_CARDS):
        problems += 1
        print(f"== 操作說明章節數不一致：中文 {len(GUIDE_CARDS)} 章，英文 {len(GUIDE_CARDS_EN)} 章")
    for idx, (head, body) in enumerate(GUIDE_CARDS_EN, 1):
        if CJK.search(head + body):
            problems += 1
            print(f"== 操作說明英文版第 {idx} 章含中文")

    for title, items in (
        ("缺少英文對照", missing),
        ("佔位符不一致", mismatched),
        ("英文譯文含中文", leftover_cjk),
    ):
        if items:
            problems += len(items)
            print(f"== {title}（{len(items)}）")
            for k in items:
                print(f"  {sorted(keys.get(k, {'?'}))[0]}  {k!r}")
    if unused:
        print(f"== 對照表中未使用的項目（{len(unused)}，僅供參考）")
        for k in unused:
            print(f"  {k!r}")

    print(f"tr() 文字共 {len(keys)} 條，英文對照 {len(EN)} 條，問題 {problems} 項。")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
