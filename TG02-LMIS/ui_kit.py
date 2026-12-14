"""Komponen dan tema UI bersama untuk aplikasi Tkinter."""

from __future__ import annotations

import ctypes
import sys
import tkinter as tk
from tkinter import ttk


def enable_dpi_awareness():
    """Buat rendering tajam di Windows dengan display scaling."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def dpi_scale(root: tk.Misc) -> float:
    try:
        return max(1.0, root.winfo_fpixels("1i") / 96.0)
    except Exception:
        return 1.0


def work_area(root: tk.Misc):
    """Area layar yang tidak tertutup taskbar (Windows)."""
    if sys.platform == "win32":
        try:
            from ctypes import wintypes

            rect = wintypes.RECT()
            if ctypes.windll.user32.SystemParametersInfoW(
                0x0030, 0, ctypes.byref(rect), 0
            ):
                return (
                    rect.left,
                    rect.top,
                    rect.right - rect.left,
                    rect.bottom - rect.top,
                )
        except Exception:
            pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()

BG = "#f4f6fb"
CARD = "#ffffff"
CARD_ALT = "#f8fafc"
BORDER = "#e2e8f0"
NAVY = "#0b1220"
NAVY_SOFT = "#16243b"
NAVY_BORDER = "#243247"
TEXT = "#0f172a"
MUTED = "#64748b"
SUBTLE = "#94a3b8"
ACCENT = "#4f46e5"
ACCENT_DARK = "#4338ca"
ACCENT_SOFT = "#eef2ff"
ACCENT_BORDER = "#c7d2fe"
GOLD = "#f59e0b"
SUCCESS = "#059669"
SUCCESS_SOFT = "#ecfdf5"
WARNING = "#d97706"
DANGER = "#dc2626"
DANGER_SOFT = "#fef2f2"
FONT = "Segoe UI"
MONO = "Consolas"
GROUP = "Kelompok C09"
MEMBERS = (
    "Cornelius Andika",
    "Al Jad Kaukabudduri Hardianto",
    "A. Wildan Kevin Assyaquai",
)


def round_rect(canvas: tk.Canvas, x1, y1, x2, y2, radius, **kwargs):
    radius = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + radius,
        y1,
        x2 - radius,
        y1,
        x2,
        y1,
        x2,
        y1 + radius,
        x2,
        y2 - radius,
        x2,
        y2,
        x2 - radius,
        y2,
        x1 + radius,
        y2,
        x1,
        y2,
        x1,
        y2 - radius,
        x1,
        y1 + radius,
        x1,
        y1,
    ]
    return canvas.create_polygon(points, smooth=True, splinesteps=16, **kwargs)


def apply_ttk(root: tk.Misc):
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure(
        "TCombobox",
        fieldbackground=CARD_ALT,
        background=CARD_ALT,
        bordercolor=BORDER,
        lightcolor=BORDER,
        darkcolor=BORDER,
        arrowcolor=MUTED,
        padding=6,
        relief="flat",
        font=(FONT, 10),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", CARD_ALT)],
        selectbackground=[("readonly", CARD_ALT)],
        selectforeground=[("readonly", TEXT)],
        bordercolor=[("focus", ACCENT)],
    )
    style.configure(
        "Treeview",
        background=CARD,
        fieldbackground=CARD,
        foreground=TEXT,
        rowheight=30,
        font=(FONT, 10),
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        font=(FONT, 9, "bold"),
        background=CARD_ALT,
        foreground=MUTED,
        relief="flat",
        padding=9,
    )
    style.map(
        "Treeview",
        background=[("selected", ACCENT_SOFT)],
        foreground=[("selected", ACCENT_DARK)],
    )
    style.configure(
        "Slim.Vertical.TScrollbar",
        gripcount=0,
        background="#cbd5e1",
        troughcolor=CARD,
        bordercolor=CARD,
        arrowcolor=MUTED,
        width=10,
    )
    return style


def make_card(parent, bg=CARD):
    return tk.Frame(
        parent,
        bg=bg,
        bd=0,
        highlightthickness=1,
        highlightbackground=BORDER,
        highlightcolor=BORDER,
    )


def section_label(parent, text, bg=CARD, fg=MUTED):
    return tk.Label(
        parent,
        text=text,
        font=(FONT, 8, "bold"),
        bg=bg,
        fg=fg,
        anchor="w",
    )


class FlatButton(tk.Button):
    _PALETTES = {
        "primary": (ACCENT, "#ffffff", ACCENT_DARK, "#e0e7ff", "#a5b4fc"),
        "secondary": (ACCENT_SOFT, ACCENT_DARK, "#e0e7ff", "#f1f5f9", SUBTLE),
        "ghost": (CARD, TEXT, "#f1f5f9", "#f1f5f9", SUBTLE),
        "danger": (DANGER_SOFT, DANGER, "#fee2e2", "#f1f5f9", SUBTLE),
    }

    def __init__(self, parent, text, command, kind="primary", compact=False, **kwargs):
        (
            self._bg,
            self._fg,
            self._hover,
            self._disabled_bg,
            self._disabled_fg,
        ) = self._PALETTES.get(kind, self._PALETTES["primary"])
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=self._bg,
            fg=self._fg,
            activebackground=self._hover,
            activeforeground=self._fg,
            disabledforeground=self._disabled_fg,
            relief="flat",
            bd=0,
            padx=10 if compact else 15,
            pady=6 if compact else 9,
            font=(FONT, 9 if compact else 10, "bold"),
            cursor="hand2",
            takefocus=0,
            **kwargs,
        )
        self._hovering = False
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _event=None):
        if str(self["state"]) == "normal":
            self._hovering = True
            self.configure(bg=self._hover)

    def _on_leave(self, _event=None):
        self._hovering = False
        if str(self["state"]) == "normal":
            self.configure(bg=self._bg)

    def set_enabled(self, enabled: bool):
        self.configure(
            state="normal" if enabled else "disabled",
            bg=self._bg if enabled else self._disabled_bg,
            fg=self._fg if enabled else self._disabled_fg,
            cursor="hand2" if enabled else "arrow",
        )
        self._hovering = False

    def set_text(self, text: str):
        self.configure(text=text)


class Segmented(tk.Frame):
    def __init__(
        self,
        parent,
        options,
        variable: tk.StringVar,
        command=None,
        bg=CARD,
        font_size=9,
        padx=11,
        pady=6,
    ):
        super().__init__(parent, bg=bg)
        self._bg = bg
        self._variable = variable
        self._command = command
        self._labels: dict[str, tk.Label] = {}
        self._enabled = True
        for label, value in options:
            widget = tk.Label(
                self,
                text=label,
                bg=CARD_ALT,
                fg=MUTED,
                font=(FONT, font_size, "bold"),
                padx=padx,
                pady=pady,
                cursor="hand2",
            )
            widget.pack(side="left", padx=(0, 3))
            widget.bind("<Button-1>", lambda _event, value=value: self._select(value))
            widget.bind(
                "<Enter>", lambda _event, value=value: self._hover(value, True)
            )
            widget.bind(
                "<Leave>", lambda _event, value=value: self._hover(value, False)
            )
            self._labels[value] = widget
        variable.trace_add("write", lambda *_args: self._refresh())
        self._refresh()

    def _select(self, value):
        if not self._enabled:
            return
        self._variable.set(value)
        if self._command is not None:
            self._command(value)

    def _hover(self, value, entering):
        if not self._enabled or value == self._variable.get():
            return
        widget = self._labels[value]
        widget.configure(bg="#e8edf7" if entering else CARD_ALT)

    def _refresh(self):
        for value, widget in self._labels.items():
            if value == self._variable.get():
                widget.configure(bg=ACCENT, fg="#ffffff", cursor="hand2")
            else:
                widget.configure(
                    bg=CARD_ALT,
                    fg=MUTED if self._enabled else SUBTLE,
                    cursor="hand2" if self._enabled else "arrow",
                )

    def set_enabled(self, enabled: bool):
        self._enabled = enabled
        for widget in self._labels.values():
            widget.configure(cursor="hand2" if enabled else "arrow")
        self._refresh()


class StatusPill(tk.Canvas):
    def __init__(self, parent, bg=CARD, height=28):
        super().__init__(parent, bg=bg, height=height, highlightthickness=0)
        self._height = height
        self._text = ""
        self._fg = "#e2e8f0"
        self._dot = SUCCESS
        self._fill = NAVY_SOFT
        self._outline = NAVY_BORDER
        self._font = (FONT, 9, "bold")
        self.set("Siap", dot=SUBTLE)

    def set(
        self,
        text: str,
        dot=SUCCESS,
        fg="#e2e8f0",
        fill=NAVY_SOFT,
        outline=NAVY_BORDER,
    ):
        self._text = text
        self._fg = fg
        self._dot = dot
        self._fill = fill
        self._outline = outline
        self._draw()

    def _draw(self):
        self.delete("all")
        measure = self.create_text(
            0, 0, text=self._text, anchor="nw", font=self._font
        )
        bbox = self.bbox(measure)
        text_width = bbox[2] - bbox[0] if bbox else 0
        self.delete(measure)
        dot_space = 18 if self._dot else 0
        width = max(58, int(text_width) + dot_space + 24)
        self.configure(width=width)
        round_rect(
            self,
            1,
            2,
            width - 1,
            self._height - 2,
            (self._height - 4) / 2,
            fill=self._fill,
            outline=self._outline,
        )
        text_x = 13
        if self._dot:
            self.create_oval(
                11,
                self._height / 2 - 3,
                17,
                self._height / 2 + 3,
                fill=self._dot,
                outline="",
            )
            text_x = 23
        self.create_text(
            text_x,
            self._height / 2,
            text=self._text,
            anchor="w",
            fill=self._fg,
            font=self._font,
        )


class LogoBadge(tk.Canvas):
    def __init__(self, parent, text, bg=NAVY, size=44, color=ACCENT):
        super().__init__(
            parent, width=size, height=size, bg=bg, highlightthickness=0
        )
        round_rect(
            self, 1, 1, size - 1, size - 1, 12, fill=color, outline=""
        )
        self.create_text(
            size / 2,
            size / 2,
            text=text,
            fill="#ffffff",
            font=(FONT, 13, "bold"),
        )


class ToggleSwitch(tk.Frame):
    def __init__(self, parent, text, variable: tk.BooleanVar, command=None, bg=CARD):
        super().__init__(parent, bg=bg)
        self._variable = variable
        self._command = command
        self._bg = bg
        label = tk.Label(
            self,
            text=text,
            bg=bg,
            fg=TEXT,
            font=(FONT, 9),
            cursor="hand2",
        )
        label.pack(side="left", padx=(0, 6))
        label.bind("<Button-1>", self._toggle)
        self._canvas = tk.Canvas(
            self, width=38, height=22, bg=bg, highlightthickness=0, cursor="hand2"
        )
        self._canvas.pack(side="left")
        self._canvas.bind("<Button-1>", self._toggle)
        variable.trace_add("write", lambda *_args: self._draw())
        self._draw()

    def _toggle(self, _event=None):
        self._variable.set(not self._variable.get())
        if self._command is not None:
            self._command()

    def _draw(self):
        canvas = self._canvas
        canvas.delete("all")
        on = bool(self._variable.get())
        round_rect(
            canvas,
            1,
            2,
            37,
            20,
            9,
            fill=ACCENT if on else "#cbd5e1",
            outline="",
        )
        center = 27 if on else 11
        canvas.create_oval(
            center - 7,
            4,
            center + 7,
            18,
            fill="#ffffff",
            outline="",
        )


class CanvasTooltip:
    def __init__(self, canvas: tk.Canvas, bg=NAVY, fg="#f8fafc"):
        self.canvas = canvas
        self._bg = bg
        self._fg = fg
        self._font = (FONT, 9)
        self._tag = "canvas_tooltip"

    def show(self, x, y, text):
        self.hide()
        canvas = self.canvas
        item = canvas.create_text(
            0,
            0,
            text=text,
            anchor="nw",
            font=self._font,
            fill=self._fg,
            tags=(self._tag,),
        )
        bbox = canvas.bbox(item)
        if bbox is None:
            return
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        x = min(max(8, x + 14), max(8, canvas.winfo_width() - width - 26))
        y = min(max(8, y + 14), max(8, canvas.winfo_height() - height - 20))
        rect = canvas.create_rectangle(
            x,
            y,
            x + width + 16,
            y + height + 12,
            fill=self._bg,
            outline="",
            tags=(self._tag,),
        )
        canvas.tag_lower(rect, item)
        canvas.coords(item, x + 8, y + 6)

    def hide(self):
        self.canvas.delete(self._tag)
