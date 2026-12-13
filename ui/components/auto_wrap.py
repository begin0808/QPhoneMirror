"""說明文字的自動換行：依分頁可用寬度自行計算斷行，讓中英混排的段落能逐字換行。

Tk 只會在空白處斷行：中文句子裡「App」「USB」前後的空格會變成唯一的斷點，
後面整段沒有空白的中文會被整塊推到下一行，留下很短的上一行。
這裡改用自己的斷行規則：中文可在任兩字之間斷開，英文單字保持完整，
標點避頭尾，項目符號與編號的後續行自動對齊（懸掛縮排）。
"""

from __future__ import annotations

import re
import tkinter as tk
from typing import Callable, List, Optional, Tuple

import customtkinter as ctk


# 不可出現在行首的標點（附著到前一個字）
_NO_LINE_START = set("，。、；：！？）」』】〉》％,.;:!?)]}…～")
# 不可出現在行尾的標點（附著到下一個字）
_NO_LINE_END = set("（「『【〈《([{")
# 段落開頭的縮排、項目符號或編號，後續行要對齊到符號之後
_MARKER = re.compile(r"^(\s*(?:(?:[•・]|\d+\.|\(\d+\)|（\d+）)\s*)?)")
# 連續的英數與半形符號視為一個不可拆開的單字
_TOKEN = re.compile(r" +|[!-~ ]+|.", re.S)

SOFT_BREAK_TAG = "qpm_soft_break"

Measure = Callable[[str], int]


def _tokenize(text: str) -> List[str]:
    tokens: List[str] = []
    for tok in _TOKEN.findall(text):
        if tokens and not tok.isspace() and tok[0] in _NO_LINE_START and not tokens[-1].isspace():
            tokens[-1] += tok
        elif tokens and not tokens[-1].isspace() and tokens[-1][-1] in _NO_LINE_END and not tok.isspace():
            tokens[-1] += tok
        else:
            tokens.append(tok)
    return tokens


def _split_long(token: str, measure: Measure, limit: int) -> List[str]:
    """單一字詞比整行還寬時才逐字拆開。"""
    parts: List[str] = []
    cur = ""
    for ch in token:
        if cur and measure(cur + ch) > limit:
            parts.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        parts.append(cur)
    return parts


def wrap_paragraph(paragraph: str, measure: Measure, limit: int) -> Tuple[List[str], str]:
    """把一段（不含換行）切成多行；回傳各行文字與懸掛縮排用的行首符號。"""
    marker = _MARKER.match(paragraph).group(1)
    if limit <= 0 or measure(paragraph) <= limit:
        return [paragraph], marker

    indent_w = measure(marker) if marker else 0
    body = paragraph[len(marker):]
    tokens = _tokenize(body)
    if marker and tokens:
        # 符號與第一個字綁在一起，避免符號單獨留在行尾
        tokens[0] = marker + tokens[0]

    lines: List[str] = []
    cur = ""
    cur_w = 0
    pending_space = ""

    def line_limit() -> int:
        return limit if not lines else max(limit - indent_w, limit // 2)

    for tok in tokens:
        if tok.isspace():
            if cur:
                pending_space += tok
            continue
        tok_w = measure(tok)
        space_w = measure(pending_space) if pending_space else 0
        if not cur or cur_w + space_w + tok_w <= line_limit():
            if cur:
                cur += pending_space
                cur_w += space_w
            pending_space = ""
            if not cur and tok_w > line_limit():
                pieces = _split_long(tok, measure, line_limit())
                for piece in pieces[:-1]:
                    lines.append(piece)
                cur, cur_w = pieces[-1], measure(pieces[-1])
            else:
                cur += tok
                cur_w += tok_w
            continue
        # 斷行處的空白留在行尾（看不見），複製文字時才能與原文完全相同
        lines.append(cur + pending_space)
        pending_space = ""
        if tok_w > line_limit():
            pieces = _split_long(tok, measure, line_limit())
            for piece in pieces[:-1]:
                lines.append(piece)
            cur, cur_w = pieces[-1], measure(pieces[-1])
        else:
            cur, cur_w = tok, tok_w
    if cur:
        lines.append(cur)
    return lines, marker


def _font_measure(widget: tk.Misc, font_spec: str) -> Measure:
    cache: dict = {}

    def measure(text: str) -> int:
        width = cache.get(text)
        if width is None:
            width = int(widget.tk.call("font", "measure", font_spec, "-displayof", widget, text))
            cache[text] = width
        return width

    return measure


def wrap_text(text: str, measure: Measure, limit: int) -> List[Tuple[List[str], str]]:
    return [wrap_paragraph(p, measure, limit) for p in text.split("\n")]


def _padx_total(widget: tk.Misc) -> int:
    """回傳元件 pack 設定的左右外距總和（未縮放的邏輯像素）。"""
    try:
        padx = widget.pack_info().get("padx", 0)
    except Exception:
        return 0
    if isinstance(padx, (tuple, list)):
        return sum(int(v) for v in padx)
    if isinstance(padx, str):
        return sum(int(v) for v in padx.split())
    return int(padx) * 2


def _find_scroll_canvas(label: tk.Misc) -> tuple[Optional[tk.Canvas], int]:
    """往上找到所在的 CTkScrollableFrame，並累計沿途各層的左右外距與框線寬度。"""
    offset = 0
    widget: Optional[tk.Misc] = label
    while widget is not None:
        if isinstance(widget, ctk.CTkScrollableFrame):
            return widget._parent_canvas, offset
        offset += _padx_total(widget)
        if widget is not label and isinstance(widget, ctk.CTkFrame):
            try:
                offset += int(widget.cget("border_width")) * 2
            except Exception:
                pass
        widget = widget.master
    return None, offset


def enable_auto_wrap(label: ctk.CTkLabel, margin: int = 12, min_width: int = 160) -> None:
    """依所在分頁捲動區的寬度，自行計算斷行後再交給標籤顯示。

    捲動區畫布的寬度只由視窗大小決定，不會隨文字換行而改變，因此不會形成「換行寬度 → 版面寬度」的回饋循環。
    之後以 label.configure(text=...) 更新的文字也會自動套用同樣的斷行。
    僅適用 pack(fill="x") 等由父容器決定寬度的標籤。
    """
    original_configure = label.configure
    state: dict = {"canvas": None, "offset": 0, "width": None, "text": label.cget("text")}

    def _render() -> None:
        width = state["width"]
        if width is None:
            return
        scale = max(1.0, float(label._get_widget_scaling()))
        inner = label._label
        measure = _font_measure(inner, str(inner.cget("font")))
        limit = int(width * scale) - 2
        space_w = max(1, measure(" "))
        out: List[str] = []
        for lines, marker in wrap_text(state["text"], measure, limit):
            indent = " " * round(measure(marker) / space_w) if marker else ""
            out.append(lines[0])
            out.extend(indent + line for line in lines[1:])
        # 保留少許寬度餘裕，避免 Tk 依自己的量測又多斷一次
        original_configure(text="\n".join(out), wraplength=width + 8)

    def _update(_event=None) -> None:
        try:
            if state["canvas"] is None:
                return
            scale = max(1.0, float(label._get_widget_scaling()))
            canvas_width = int(state["canvas"].winfo_width() / scale)
            width = canvas_width - state["offset"] - margin
            if canvas_width <= 1 or width < min_width:
                return
            if state["width"] is None or abs(state["width"] - width) > 3:
                state["width"] = width
                _render()
        except Exception:
            pass

    def _configure(require_redraw: bool = False, **kwargs):
        if "text" in kwargs:
            state["text"] = kwargs.pop("text")
            if state["width"] is None:
                kwargs["text"] = state["text"]
        result = original_configure(require_redraw=require_redraw, **kwargs)
        if state["width"] is not None and kwargs.get("text") is None:
            try:
                _render()
            except Exception:
                pass
        return result

    label.configure = _configure  # type: ignore[method-assign]

    def _attach() -> None:
        # 需等元件都完成 pack 後才能讀取各層外距
        canvas, offset = _find_scroll_canvas(label)
        if canvas is None:
            return
        state["canvas"], state["offset"] = canvas, offset
        canvas.bind("<Configure>", _update, add="+")
        _update()

    label.after_idle(_attach)


def enable_textbox_wrap(textbox: ctk.CTkTextbox, text: str, on_rewrap: Optional[Callable[[], None]] = None) -> None:
    """唯讀說明文字框的斷行：以軟換行（加上標記）排版，複製時會自動去除。

    後續行以 lmargin1 對齊項目符號，不插入任何空白，複製出來的文字與原文完全相同。
    """
    inner: tk.Text = textbox._textbox
    inner.configure(wrap="none")
    inner.tag_configure(SOFT_BREAK_TAG)
    state: dict = {"width": None}

    def _render(limit: int) -> None:
        measure = _font_measure(inner, str(inner.cget("font")))
        inner.delete("1.0", "end")
        paragraphs = wrap_text(text, measure, limit)
        for p_index, (lines, marker) in enumerate(paragraphs):
            if p_index:
                inner.insert("end", "\n")
            indent_tag = ""
            if marker and len(lines) > 1:
                indent_px = measure(marker)
                indent_tag = f"qpm_indent_{indent_px}"
                inner.tag_configure(indent_tag, lmargin1=indent_px)
            for l_index, line in enumerate(lines):
                if l_index:
                    inner.insert("end", "\n", (SOFT_BREAK_TAG,))
                    inner.insert("end", line, (indent_tag,) if indent_tag else ())
                else:
                    inner.insert("end", line)

    def _update(_event=None) -> None:
        try:
            width = inner.winfo_width()
            if width <= 1:
                return
            pad = int(inner.cget("padx")) + int(inner.cget("borderwidth")) + int(inner.cget("highlightthickness"))
            limit = width - pad * 2 - 6
            if limit < 80 or (state["width"] is not None and abs(state["width"] - limit) <= 3):
                return
            state["width"] = limit
            _render(limit)
            if on_rewrap:
                on_rewrap()
        except Exception:
            pass

    def _copy(_event=None) -> str:
        copy_textbox_selection(inner)
        return "break"

    inner.insert("1.0", text)
    inner.bind("<Configure>", _update, add="+")
    inner.bind("<<Copy>>", _copy)


def plain_text(inner: tk.Text, start: str, end: str) -> str:
    """取出指定範圍的文字，略過排版用的軟換行。"""
    parts: List[str] = []
    soft = SOFT_BREAK_TAG in inner.tag_names(start)
    for key, value, _index in inner.dump(start, end, text=True, tag=True):
        if key == "tagon" and value == SOFT_BREAK_TAG:
            soft = True
        elif key == "tagoff" and value == SOFT_BREAK_TAG:
            soft = False
        elif key == "text" and not soft:
            parts.append(value)
    return "".join(parts)


def copy_textbox_selection(inner: tk.Text) -> None:
    try:
        text = plain_text(inner, "sel.first", "sel.last")
    except tk.TclError:
        text = plain_text(inner, "1.0", "end-1c")
    if text:
        inner.clipboard_clear()
        inner.clipboard_append(text)
