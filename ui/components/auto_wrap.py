"""讓佔滿整列寬度的 CTkLabel 依分頁可用寬度自動換行，避免視窗縮小或英文句子較長時文字被切掉。"""

from __future__ import annotations

import re
import tkinter as tk
from typing import Optional

import customtkinter as ctk


# 行首編號（如「1. 」）後的空格改為不換行空格：Tk 只在空白處斷行，中文整句沒有空白時會在編號後斷開
_LIST_MARKER = re.compile(r"(^|\n)(\d+\.) ", re.M)


def _keep_list_markers(text: str) -> str:
    return _LIST_MARKER.sub(lambda m: f"{m.group(1)}{m.group(2)}\u00a0", text)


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
    """依所在分頁捲動區的寬度更新 wraplength。

    捲動區畫布的寬度只由視窗大小決定，不會隨文字換行而改變，因此不會形成「換行寬度 → 版面寬度」的回饋循環。
    僅適用 pack(fill="x") 等由父容器決定寬度的標籤。
    """
    state: dict = {"canvas": None, "offset": 0, "width": None}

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
                label.configure(wraplength=width)
        except Exception:
            pass

    def _attach() -> None:
        # 需等元件都完成 pack 後才能讀取各層外距
        try:
            text = label.cget("text")
            fixed = _keep_list_markers(text)
            if fixed != text:
                label.configure(text=fixed)
        except Exception:
            pass
        canvas, offset = _find_scroll_canvas(label)
        if canvas is None:
            return
        state["canvas"], state["offset"] = canvas, offset
        canvas.bind("<Configure>", _update, add="+")
        _update()

    label.after_idle(_attach)
