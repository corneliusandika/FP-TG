"""GUI Tugas Praktikum TG03 - The Knight's Tour."""

from __future__ import annotations

import os
import queue
import random
import threading
import time
import tkinter as tk
from tkinter import filedialog, ttk

from knight_tour import TourResult, find_another_tour, find_tour, validate_tour
from ui_kit import (
    ACCENT,
    ACCENT_DARK,
    ACCENT_SOFT,
    BG,
    BORDER,
    CARD,
    CARD_ALT,
    DANGER,
    DANGER_SOFT,
    FONT,
    GROUP,
    MEMBERS,
    MUTED,
    MONO,
    NAVY,
    SUBTLE,
    SUCCESS,
    SUCCESS_SOFT,
    TEXT,
    WARNING,
    FlatButton,
    LogoBadge,
    Segmented,
    StatusPill,
    ToggleSwitch,
    apply_ttk,
    dpi_scale,
    enable_dpi_awareness,
    make_card,
    section_label,
    work_area,
)

SIZE_VALUES = tuple(str(value) for value in range(5, 13))
TIME_LIMIT = 12.0
BOARD_LIGHT = "#f0d9b5"
BOARD_DARK = "#b58863"
CLOSING = "#be185d"


def format_time(seconds: float) -> str:
    return f"{seconds * 1000:.1f} ms" if seconds < 1 else f"{seconds:.2f} detik"


def move_count(result: TourResult) -> int:
    """Open tour n² - 1 gerakan, closed tour ditambah satu gerakan kembali."""
    return len(result.path) - (0 if result.closed else 1)


def square_name(row: int, col: int, size: int) -> str:
    if size <= 26:
        return f"{chr(97 + col)}{size - row}"
    return f"({row}, {col})"


class KnightTourApp(tk.Tk):
    def __init__(self):
        enable_dpi_awareness()
        super().__init__()
        self.title("TG03 - The Knight's Tour")
        scale = dpi_scale(self)
        work_x, work_y, work_w, work_h = work_area(self)
        width = min(int(1280 * scale), work_w - 80)
        height = min(int(830 * scale), work_h - 100)
        x = work_x + max(0, (work_w - width) // 2)
        y = work_y + max(0, (work_h - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(
            min(int(1120 * scale), work_w - 40),
            min(int(720 * scale), work_h - 100),
        )
        self.configure(bg=BG)

        self.size = 8
        self.start = (0, 0)
        self.result: TourResult | None = None
        self.known_paths: list[list[tuple[int, int]]] = []
        self.reveal_count = 0
        self.hover: tuple[int, int] | None = None
        self.solving = False
        self.generation = 0
        self.cancel_event = threading.Event()
        self.queue: queue.Queue = queue.Queue()
        self.anim_job: str | None = None
        self.animating = False
        self.search_job: str | None = None
        self.search_started = 0.0
        self._syncing_timeline = False

        apply_ttk(self)
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._sync_control_states()
        self.after(80, self.draw_board)

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = tk.Frame(self, bg=NAVY)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)
        LogoBadge(header, "KT", bg=NAVY, size=46, color=ACCENT).grid(
            row=0, column=0, rowspan=2, padx=(24, 14), pady=16
        )
        tk.Label(
            header,
            text="The Knight's Tour",
            font=(FONT, 19, "bold"),
            bg=NAVY,
            fg="#f8fafc",
        ).grid(row=0, column=1, sticky="w", pady=(17, 0))
        tk.Label(
            header,
            text="Teori Graph  •  TG03 Graph Traversals  •  Tugas Praktikum  •  " + GROUP,
            font=(FONT, 9),
            bg=NAVY,
            fg="#94a3b8",
        ).grid(row=1, column=1, sticky="w", pady=(2, 16))
        self.header_pill = StatusPill(header, bg=NAVY)
        self.header_pill.set("Siap", dot=SUBTLE)
        self.header_pill.grid(row=0, column=2, rowspan=2, padx=24, sticky="e")

        body = tk.Frame(self, bg=BG)
        body.grid(row=1, column=0, sticky="nsew", padx=24, pady=(14, 8))
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, minsize=380)
        body.rowconfigure(0, weight=1)

        self._build_board(body)
        side = tk.Frame(body, bg=BG)
        side.grid(row=0, column=1, sticky="nsew")
        side.columnconfigure(0, weight=1)
        side.rowconfigure(1, weight=1)
        self._build_settings(side)
        self._build_stats(side)
        self._build_footer()
        self._update_start_label()
        self.update_board_info()

    def _build_board(self, parent):
        board_card = make_card(parent)
        board_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        board_card.columnconfigure(0, weight=1)
        board_card.rowconfigure(1, weight=1)

        board_header = tk.Frame(board_card, bg=CARD)
        board_header.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 2))
        tk.Label(
            board_header,
            text="Papan Permainan",
            font=(FONT, 12, "bold"),
            bg=CARD,
            fg=TEXT,
        ).pack(side="left")
        self.board_info_var = tk.StringVar()
        tk.Label(
            board_header,
            textvariable=self.board_info_var,
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
        ).pack(side="right")

        self.board_canvas = tk.Canvas(
            board_card, bg=CARD, highlightthickness=0, cursor="hand2"
        )
        self.board_canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 8))
        self.board_canvas.bind("<Configure>", lambda _event: self.draw_board())
        self.board_canvas.bind("<Button-1>", self._on_board_click)
        self.board_canvas.bind("<Motion>", self._on_board_motion)
        self.board_canvas.bind("<Leave>", self._on_board_leave)

        timeline = tk.Frame(
            board_card,
            bg=CARD_ALT,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        timeline.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 12))
        timeline.columnconfigure(3, weight=1)

        self.play_button = FlatButton(
            timeline, "▶", self.toggle_animation, kind="primary", compact=True, width=3
        )
        self.play_button.grid(row=0, column=0, padx=(10, 4), pady=(8, 2))
        self.back_button = FlatButton(
            timeline, "«", lambda: self.step(-1), kind="secondary", compact=True, width=3
        )
        self.back_button.grid(row=0, column=1, padx=(0, 4), pady=(8, 2))
        self.forward_button = FlatButton(
            timeline, "»", lambda: self.step(1), kind="secondary", compact=True, width=3
        )
        self.forward_button.grid(row=0, column=2, padx=(0, 6), pady=(8, 2))

        self.timeline_scale = tk.Scale(
            timeline,
            from_=0,
            to=1,
            orient="horizontal",
            showvalue=False,
            resolution=1,
            command=self._on_timeline,
            bg=ACCENT,
            troughcolor="#dbe3ef",
            activebackground=ACCENT_DARK,
            highlightthickness=0,
            bd=0,
            sliderrelief="flat",
            sliderlength=18,
            width=12,
        )
        self.timeline_scale.grid(row=0, column=3, sticky="ew", pady=(8, 2))

        self.step_label_var = tk.StringVar(value="0 / 0")
        tk.Label(
            timeline,
            textvariable=self.step_label_var,
            font=(MONO, 9, "bold"),
            bg=CARD_ALT,
            fg=MUTED,
            width=9,
            anchor="e",
        ).grid(row=0, column=4, padx=(4, 10), pady=(8, 2))

        controls = tk.Frame(timeline, bg=CARD_ALT)
        controls.grid(row=1, column=0, columnspan=5, sticky="ew", padx=10, pady=(0, 8))
        tk.Label(
            controls,
            text="Kecepatan",
            font=(FONT, 9),
            bg=CARD_ALT,
            fg=MUTED,
        ).pack(side="left")
        self.delay_var = tk.IntVar(value=90)
        self.delay_label_var = tk.StringVar()
        self.show_numbers_var = tk.BooleanVar(value=True)
        self.show_route_var = tk.BooleanVar(value=True)
        speed_scale = tk.Scale(
            controls,
            from_=30,
            to=500,
            resolution=10,
            orient="horizontal",
            variable=self.delay_var,
            showvalue=False,
            command=lambda _value: self._update_delay_label(),
            bg=ACCENT,
            troughcolor="#dbe3ef",
            activebackground=ACCENT_DARK,
            highlightthickness=0,
            bd=0,
            sliderrelief="flat",
            sliderlength=16,
            width=10,
            length=150,
        )
        speed_scale.pack(side="left", padx=(6, 6))
        tk.Label(
            controls,
            textvariable=self.delay_label_var,
            font=(FONT, 8),
            bg=CARD_ALT,
            fg=MUTED,
            width=7,
            anchor="w",
        ).pack(side="left")
        self._update_delay_label()

        self.route_toggle = ToggleSwitch(
            controls, "Rute", self.show_route_var, command=self.draw_board, bg=CARD_ALT
        )
        self.route_toggle.pack(side="right", padx=(14, 0))
        self.numbers_toggle = ToggleSwitch(
            controls, "Nomor", self.show_numbers_var, command=self.draw_board, bg=CARD_ALT
        )
        self.numbers_toggle.pack(side="right")

    def _build_settings(self, parent):
        settings = make_card(parent)
        settings.grid(row=0, column=0, sticky="ew", pady=(0, 12))

        header = tk.Frame(settings, bg=CARD)
        header.pack(fill="x", padx=16, pady=(12, 2))
        tk.Label(
            header,
            text="Pengaturan",
            font=(FONT, 12, "bold"),
            bg=CARD,
            fg=TEXT,
        ).pack(side="left")

        body = tk.Frame(settings, bg=CARD)
        body.pack(fill="x", padx=16, pady=(4, 14))

        size_row = tk.Frame(body, bg=CARD)
        size_row.pack(fill="x", pady=(0, 8))
        tk.Label(
            size_row,
            text="Ukuran papan",
            font=(FONT, 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(side="left")
        self.size_var = tk.StringVar(value=str(self.size))
        self.size_combo = ttk.Combobox(
            size_row,
            textvariable=self.size_var,
            values=SIZE_VALUES,
            state="readonly",
            width=6,
        )
        self.size_combo.pack(side="right")
        self.size_combo.bind("<<ComboboxSelected>>", self._on_size_change)

        section_label(body, "MODE").pack(anchor="w")
        self.mode_var = tk.StringVar(value="open")
        self.mode_segmented = Segmented(
            body,
            (("Open tour", "open"), ("Closed tour", "closed")),
            self.mode_var,
            command=lambda _value: self._on_mode_change(),
            bg=CARD,
            padx=12,
            pady=7,
        )
        self.mode_segmented.pack(anchor="w", pady=(3, 10))

        section_label(body, "POSISI AWAL").pack(anchor="w")
        start_box = tk.Frame(
            body,
            bg=CARD_ALT,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        start_box.pack(fill="x", pady=(3, 10))
        self.start_var = tk.StringVar()
        tk.Label(
            start_box,
            textvariable=self.start_var,
            font=(MONO, 10, "bold"),
            bg=CARD_ALT,
            fg=TEXT,
            anchor="w",
        ).pack(side="left", padx=12, pady=9)
        self.random_button = FlatButton(
            start_box, "Acak", self.random_start, kind="secondary", compact=True
        )
        self.random_button.pack(side="right", padx=6, pady=5)

        self.solve_button = FlatButton(
            body, "Cari Rute", self.start_solve, kind="primary"
        )
        self.solve_button.pack(fill="x", pady=(2, 7))

        actions = tk.Frame(body, bg=CARD)
        actions.pack(fill="x")
        self.another_button = FlatButton(
            actions, "Rute lain", self.find_another, kind="secondary"
        )
        self.another_button.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.export_button = FlatButton(
            actions, "Ekspor", self.export_result, kind="secondary"
        )
        self.export_button.pack(side="left", fill="x", expand=True, padx=(4, 4))
        self.reset_button = FlatButton(actions, "Reset", self.reset, kind="secondary")
        self.reset_button.pack(side="left", fill="x", expand=True, padx=(4, 0))

        tk.Label(
            body,
            text="Klik kotak pada papan untuk memilih posisi awal.",
            font=(FONT, 8),
            bg=CARD,
            fg=SUBTLE,
            wraplength=330,
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

    def _build_stats(self, parent):
        stats = make_card(parent)
        stats.grid(row=1, column=0, sticky="nsew")

        header = tk.Frame(stats, bg=CARD)
        header.pack(fill="x", padx=16, pady=(12, 2))
        tk.Label(
            header,
            text="Hasil Pencarian",
            font=(FONT, 12, "bold"),
            bg=CARD,
            fg=TEXT,
        ).pack(side="left")
        self.validation_pill = StatusPill(header, bg=CARD, height=26)
        self.validation_pill.pack(side="right")
        self.validation_pill.set(
            "Belum ada", dot=SUBTLE, fg=MUTED, fill=CARD_ALT, outline=BORDER
        )

        self.status_var = tk.StringVar(value="Pilih posisi awal lalu cari rute.")
        self.result_status_label = tk.Label(
            stats,
            textvariable=self.status_var,
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
            anchor="w",
            justify="left",
            wraplength=330,
        )
        self.result_status_label.pack(fill="x", padx=16, pady=(4, 8))

        tiles = tk.Frame(stats, bg=CARD)
        tiles.pack(fill="x", padx=16)
        tiles.columnconfigure(0, weight=1)
        tiles.columnconfigure(1, weight=1)

        self.route_var = tk.StringVar(value="—")
        self.time_var = tk.StringVar(value="—")
        self.nodes_var = tk.StringVar(value="—")
        self.strategy_var = tk.StringVar(value="—")
        tile_specs = (
            ("Panjang rute", self.route_var, 0, 0),
            ("Waktu", self.time_var, 0, 1),
            ("Node", self.nodes_var, 1, 0),
            ("Strategi", self.strategy_var, 1, 1),
        )
        for label, variable, row, column in tile_specs:
            tile = tk.Frame(
                tiles,
                bg=CARD_ALT,
                highlightthickness=1,
                highlightbackground="#eef2f7",
            )
            tile.grid(
                row=row,
                column=column,
                sticky="nsew",
                padx=(0, 6) if column == 0 else (0, 0),
                pady=(0, 6),
            )
            section_label(tile, label, bg=CARD_ALT).pack(
                anchor="w", padx=10, pady=(7, 0)
            )
            tk.Label(
                tile,
                textvariable=variable,
                font=(FONT, 10, "bold"),
                bg=CARD_ALT,
                fg=TEXT,
                anchor="w",
                justify="left",
                wraplength=140,
            ).pack(anchor="w", padx=10, pady=(1, 8))

        legend = tk.Frame(stats, bg=CARD)
        legend.pack(fill="x", padx=16, pady=(6, 12))
        for color, text in (
            (SUCCESS, "awal"),
            (DANGER, "akhir"),
            (ACCENT, "rute"),
            (NAVY, "kuda"),
            (CLOSING, "kembali ke awal"),
        ):
            tk.Label(
                legend, text="●", font=(FONT, 10), bg=CARD, fg=color
            ).pack(side="left")
            tk.Label(
                legend, text=text, font=(FONT, 8), bg=CARD, fg=MUTED
            ).pack(side="left", padx=(2, 12))

    def _build_footer(self):
        footer = tk.Frame(self, bg=BG)
        footer.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 10))
        footer.columnconfigure(0, weight=1)
        tk.Label(
            footer,
            text="Papan minimal 5×5  •  closed tour hanya untuk ukuran genap",
            font=(FONT, 8),
            bg=BG,
            fg=SUBTLE,
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        tk.Label(
            footer,
            text="  •  ".join(MEMBERS),
            font=(FONT, 8),
            bg=BG,
            fg=SUBTLE,
        ).grid(row=0, column=1, sticky="e")

    def _update_delay_label(self):
        self.delay_label_var.set(f"{self.delay_var.get()} ms")

    def _on_size_change(self, _event=None):
        self.pause_animation()
        self.size = int(self.size_var.get())
        self.start = (
            min(self.start[0], self.size - 1),
            min(self.start[1], self.size - 1),
        )
        self.clear_result()
        self._update_start_label()
        self.update_board_info()
        self.draw_board()
        self._sync_control_states()

    def _on_mode_change(self):
        self.pause_animation()
        self.clear_result()
        self.update_board_info()
        self.draw_board()
        self._sync_control_states()

    def _update_start_label(self):
        row, col = self.start
        self.start_var.set(f"({row}, {col})  •  {square_name(row, col, self.size)}")

    def update_board_info(self):
        size = self.size
        closed = (
            self.result.closed
            if self.result is not None
            else self.mode_var.get() == "closed"
        )
        mode = "Closed tour" if closed else "Open tour"
        info = f"{size} x {size}  •  {mode}"
        if self.result and self.result.success:
            info += f"  •  {self.reveal_count}/{size * size} kotak"
        self.board_info_var.set(info)

    def _cell_at(self, x: int, y: int):
        width = self.board_canvas.winfo_width()
        height = self.board_canvas.winfo_height()
        margin = 26
        board_size = min(width, height) - 2 * margin
        if board_size <= 0:
            return None
        origin_x = (width - board_size) / 2
        origin_y = (height - board_size) / 2
        if not (
            origin_x <= x < origin_x + board_size
            and origin_y <= y < origin_y + board_size
        ):
            return None
        cell = board_size / self.size
        row = int((y - origin_y) // cell)
        col = int((x - origin_x) // cell)
        return row, col

    def _on_board_click(self, event):
        if self.solving:
            return
        cell = self._cell_at(event.x, event.y)
        if cell is None:
            return
        self.pause_animation()
        self.start = cell
        self.clear_result()
        self._update_start_label()
        self.update_board_info()
        self.draw_board()

    def _on_board_motion(self, event):
        if self.solving:
            return
        cell = self._cell_at(event.x, event.y)
        if cell != self.hover:
            self.hover = cell
            self.draw_board()

    def _on_board_leave(self, _event):
        if self.hover is not None:
            self.hover = None
            self.draw_board()

    def draw_board(self):
        canvas = self.board_canvas
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 80 or height < 80:
            return

        size = self.size
        margin = 26
        board_size = min(width, height) - 2 * margin
        if board_size <= 0:
            return
        origin_x = (width - board_size) / 2
        origin_y = (height - board_size) / 2
        cell = board_size / size

        for row in range(size):
            for col in range(size):
                x1 = origin_x + col * cell
                y1 = origin_y + row * cell
                fill = BOARD_LIGHT if (row + col) % 2 == 0 else BOARD_DARK
                canvas.create_rectangle(x1, y1, x1 + cell, y1 + cell, fill=fill, outline="")

        canvas.create_rectangle(
            origin_x - 1,
            origin_y - 1,
            origin_x + board_size + 1,
            origin_y + board_size + 1,
            outline=BORDER,
        )

        for col in range(size):
            canvas.create_text(
                origin_x + col * cell + cell / 2,
                origin_y + board_size + 13,
                text=chr(97 + col),
                fill=SUBTLE,
                font=(FONT, 8),
            )
        for row in range(size):
            canvas.create_text(
                origin_x - 13,
                origin_y + row * cell + cell / 2,
                text=str(size - row),
                fill=SUBTLE,
                font=(FONT, 8),
            )

        path = self.result.path if self.result and self.result.success else []
        reveal = min(self.reveal_count, len(path)) if path else 0
        show_numbers = self.show_numbers_var.get()

        if reveal >= 2 and self.show_route_var.get():
            points = []
            for row, col in path[:reveal]:
                points.extend(
                    (origin_x + col * cell + cell / 2, origin_y + row * cell + cell / 2)
                )
            canvas.create_line(
                *points,
                fill=ACCENT,
                width=max(2, cell * (0.032 if show_numbers else 0.05)),
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND,
                arrow=tk.LAST,
                arrowshape=(cell * 0.2, cell * 0.24, cell * 0.08),
            )
            if self.result.closed and reveal == len(path):
                canvas.create_line(
                    *points[-2:],
                    *points[:2],
                    fill=CLOSING,
                    width=max(3, cell * 0.06),
                )
            if not show_numbers:
                dot = cell * 0.1
                canvas.create_oval(
                    points[0] - dot,
                    points[1] - dot,
                    points[0] + dot,
                    points[1] + dot,
                    fill=SUCCESS,
                    outline="",
                )

        if show_numbers:
            for index, (row, col) in enumerate(path[:reveal]):
                center_x = origin_x + col * cell + cell / 2
                center_y = origin_y + row * cell + cell / 2
                radius = cell * 0.30
                is_start = index == 0
                is_end = reveal == len(path) and index == len(path) - 1
                if is_start:
                    fill, outline = "#dcfce7", SUCCESS
                elif is_end:
                    fill, outline = "#fee2e2", DANGER
                else:
                    fill, outline = "#ffffff", "#bfdbfe"
                canvas.create_oval(
                    center_x - radius,
                    center_y - radius,
                    center_x + radius,
                    center_y + radius,
                    fill=fill,
                    outline=outline,
                )
                canvas.create_text(
                    center_x,
                    center_y,
                    text=str(index + 1),
                    fill=TEXT,
                    font=(FONT, max(7, int(cell * 0.27)), "bold"),
                )

        start_x = origin_x + self.start[1] * cell
        start_y = origin_y + self.start[0] * cell
        canvas.create_rectangle(
            start_x + 2,
            start_y + 2,
            start_x + cell - 2,
            start_y + cell - 2,
            outline=SUCCESS,
            width=3,
        )

        if reveal == len(path) and path:
            end_row, end_col = path[-1]
            end_x = origin_x + end_col * cell
            end_y = origin_y + end_row * cell
            canvas.create_rectangle(
                end_x + 2,
                end_y + 2,
                end_x + cell - 2,
                end_y + cell - 2,
                outline=DANGER,
                width=3,
            )

        head_row = head_col = None
        if path and reveal > 0 and (self.animating or reveal < len(path)):
            head_row, head_col = path[reveal - 1]
            center_x = origin_x + head_col * cell + cell / 2
            center_y = origin_y + head_row * cell + cell / 2
            canvas.create_oval(
                center_x - cell * 0.40,
                center_y - cell * 0.40,
                center_x + cell * 0.40,
                center_y + cell * 0.40,
                outline=ACCENT,
                width=2,
            )
            canvas.create_oval(
                center_x - cell * 0.31,
                center_y - cell * 0.31,
                center_x + cell * 0.31,
                center_y + cell * 0.31,
                fill=NAVY,
                outline=ACCENT_DARK,
            )
            canvas.create_text(
                center_x,
                center_y,
                text="♞",
                fill="#ffffff",
                font=(FONT, max(8, int(cell * 0.32)), "bold"),
            )

        if self.hover is not None and not self.solving:
            hover_row, hover_col = self.hover
            if 0 <= hover_row < size and 0 <= hover_col < size:
                x1 = origin_x + hover_col * cell
                y1 = origin_y + hover_row * cell
                canvas.create_rectangle(
                    x1 + 2,
                    y1 + 2,
                    x1 + cell - 2,
                    y1 + cell - 2,
                    outline=ACCENT,
                    width=2,
                    dash=(4, 2),
                )

    def _set_status(self, text, color=TEXT):
        self.status_var.set(text)
        self.result_status_label.configure(fg=color)

    def _set_validation(self, text, dot, fg, fill, outline):
        self.validation_pill.set(text, dot=dot, fg=fg, fill=fill, outline=outline)

    def clear_result(self):
        self.result = None
        self.known_paths = []
        self.reveal_count = 0
        self._set_status("Pilih posisi awal lalu cari rute.", MUTED)
        self._set_validation("Belum ada", SUBTLE, MUTED, CARD_ALT, BORDER)
        self.route_var.set("—")
        self.time_var.set("—")
        self.nodes_var.set("—")
        self.strategy_var.set("—")
        self._configure_timeline(0, 0)
        self.header_pill.set("Siap", dot=SUBTLE)
        self._sync_control_states()

    def _configure_timeline(self, maximum, value):
        self._syncing_timeline = True
        if maximum > 0:
            self.timeline_scale.configure(
                from_=1, to=maximum, state="normal"
            )
            self.timeline_scale.set(value)
            self.step_label_var.set(f"{value} / {maximum}")
        else:
            self.timeline_scale.configure(from_=0, to=1, state="disabled")
            self.timeline_scale.set(0)
            self.step_label_var.set("0 / 0")
        self._syncing_timeline = False

    def _sync_control_states(self):
        has_result = bool(self.result and self.result.success)
        solving = self.solving
        self.size_combo.configure(state="disabled" if solving else "readonly")
        self.mode_segmented.set_enabled(not solving)
        self.random_button.set_enabled(not solving)
        self.solve_button.set_enabled(not solving)
        self.solve_button.set_text("Mencari..." if solving else "Cari Rute")
        ready = has_result and not solving
        for button in (
            self.another_button,
            self.export_button,
            self.play_button,
            self.back_button,
            self.forward_button,
        ):
            button.set_enabled(ready)
        self.timeline_scale.configure(
            state="normal" if ready else "disabled", bg=ACCENT if ready else SUBTLE
        )

    def random_start(self):
        if self.solving:
            return
        self.pause_animation()
        rng = random.SystemRandom()
        self.start = (rng.randrange(self.size), rng.randrange(self.size))
        self.clear_result()
        self._update_start_label()
        self.update_board_info()
        self.draw_board()

    def start_solve(self):
        if self.solving:
            return
        self.pause_animation()
        size = int(self.size_var.get())
        closed = self.mode_var.get() == "closed"
        if closed and size % 2 == 1:
            self.header_pill.set("Papan ganjil", dot=DANGER)
            self._set_status(
                "Closed tour membutuhkan papan berukuran genap. "
                "Pilih 6, 8, 10, atau 12.",
                DANGER,
            )
            return

        self.clear_result()
        self._begin_search(size, closed)

    def find_another(self):
        """Cari rute yang berbeda dari kotak awal dan mode yang sama."""
        if self.solving or not (self.result and self.result.success):
            return
        self.pause_animation()
        self._begin_search(self.result.size, self.result.closed)

    def _begin_search(self, size, closed):
        self.solving = True
        self.generation += 1
        generation = self.generation
        self.cancel_event = threading.Event()
        cancel_event = self.cancel_event
        self.search_started = time.monotonic()
        self.header_pill.set("Mencari...", dot=WARNING)
        self._set_status(
            "Mencari rute dengan Warnsdorff + backtracking...", WARNING
        )
        self._sync_control_states()
        self._schedule_search_tick()

        start = self.start
        thread = threading.Thread(
            target=self._worker,
            args=(generation, size, start, closed, list(self.known_paths), cancel_event),
            daemon=True,
        )
        thread.start()
        self.after(80, self._poll, generation)

    def _schedule_search_tick(self):
        if self.search_job is not None:
            self.after_cancel(self.search_job)
        self.search_job = self.after(120, self._tick_search)

    def _tick_search(self):
        self.search_job = None
        if not self.solving:
            return
        elapsed = time.monotonic() - self.search_started
        dots = "." * (int(elapsed * 4) % 3 + 1)
        self.header_pill.set(f"Mencari{dots} {elapsed:.1f}s", dot=WARNING)
        self.search_job = self.after(120, self._tick_search)

    def _worker(self, generation, size, start, closed, known, cancel_event):
        try:
            if known:
                result = find_another_tour(
                    size, start, closed, known, TIME_LIMIT, cancel_event.is_set
                )
            else:
                result = find_tour(
                    size, start, closed, TIME_LIMIT, cancel_event.is_set
                )
        except Exception as exc:
            result = TourResult(
                False,
                [],
                size,
                start,
                closed,
                0,
                0.0,
                "-",
                f"Terjadi kesalahan: {exc}",
            )
        self.queue.put((generation, result))

    def _poll(self, generation):
        if generation != self.generation:
            return
        try:
            item_generation, result = self.queue.get_nowait()
        except queue.Empty:
            if self.solving:
                self.after(80, self._poll, generation)
            return
        if item_generation != self.generation:
            if self.solving:
                self.after(80, self._poll, generation)
            return

        self.solving = False
        if self.search_job is not None:
            self.after_cancel(self.search_job)
            self.search_job = None
        if not result.success and self.known_paths:
            # Rute sebelumnya tetap ditampilkan.
            self.header_pill.set("Tidak ada rute lain", dot=WARNING)
            self._set_status("Tidak menemukan rute lain dari kotak ini. Rute terakhir tetap ditampilkan.", WARNING)
            self._sync_control_states()
            return
        self.result = result if result.success else None
        self.reveal_count = len(result.path) if result.success else 0
        if result.success:
            self.known_paths.append(result.path)

        if result.success:
            valid, _message = validate_tour(result.path, result.size, result.closed)
            self._set_validation(
                "Rute valid" if valid else "Perlu dicek",
                SUCCESS if valid else DANGER,
                SUCCESS if valid else DANGER,
                SUCCESS_SOFT if valid else DANGER_SOFT,
                "#a7f3d0" if valid else "#fecaca",
            )
            mode = "closed" if result.closed else "open"
            number = len(self.known_paths)
            order = f"ke-{number} " if number > 1 else ""
            self._set_status(
                f"Rute {mode} {result.size}×{result.size} {order}ditemukan "
                f"dalam {format_time(result.elapsed)}.",
                SUCCESS,
            )
            self.header_pill.set(
                f"{len(result.path)} kotak  •  {format_time(result.elapsed)}",
                dot=SUCCESS,
            )
            self.route_var.set(f"{move_count(result)} gerakan")
            self.time_var.set(format_time(result.elapsed))
            self.nodes_var.set(f"{result.nodes:,}".replace(",", "."))
            self.strategy_var.set(result.strategy)
            self._configure_timeline(len(result.path), len(result.path))
        else:
            self._set_validation(
                "Tidak ditemukan", DANGER, DANGER, DANGER_SOFT, "#fecaca"
            )
            self._set_status(result.message or "Rute tidak ditemukan.", DANGER)
            self.header_pill.set("Tidak ditemukan", dot=DANGER)
            self.route_var.set("—")
            self.time_var.set(format_time(result.elapsed))
            self.nodes_var.set(f"{result.nodes:,}".replace(",", "."))
            self.strategy_var.set(result.strategy)
            self._configure_timeline(0, 0)

        self._sync_control_states()
        self.play_button.set_text("▶")
        self.update_board_info()
        self.draw_board()

    def _on_timeline(self, value):
        if self._syncing_timeline or not (self.result and self.result.success):
            return
        max_step = len(self.result.path)
        step = max(1, min(int(float(value)), max_step))
        if step == self.reveal_count:
            self.step_label_var.set(f"{step} / {max_step}")
            return
        if self.animating:
            self.pause_animation()
        self.reveal_count = step
        self.step_label_var.set(f"{step} / {max_step}")
        self.update_board_info()
        self.draw_board()

    def toggle_animation(self):
        if not (self.result and self.result.success):
            return
        if self.animating:
            self.pause_animation()
            return
        if self.reveal_count >= len(self.result.path):
            self.reveal_count = 1
        self.animating = True
        self.play_button.set_text("❚❚")
        self._configure_timeline(len(self.result.path), self.reveal_count)
        self.update_board_info()
        self.draw_board()
        self._schedule_animation()

    def _schedule_animation(self):
        self.anim_job = self.after(max(20, self.delay_var.get()), self._animate_step)

    def _animate_step(self):
        self.anim_job = None
        if not self.animating or not self.result:
            return
        if self.reveal_count >= len(self.result.path):
            self._finish_animation()
            return
        self.reveal_count += 1
        self._configure_timeline(len(self.result.path), self.reveal_count)
        self.update_board_info()
        self.draw_board()
        self._schedule_animation()

    def pause_animation(self):
        self.animating = False
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
            self.anim_job = None
        if self.result and self.result.success:
            self.play_button.set_text("▶")

    def _finish_animation(self):
        self.animating = False
        self.anim_job = None
        if not self.result:
            return
        self.reveal_count = len(self.result.path)
        self.play_button.set_text("▶")
        self._configure_timeline(len(self.result.path), self.reveal_count)
        self.update_board_info()
        self.draw_board()

    def step(self, delta):
        if not (self.result and self.result.success):
            return
        self.pause_animation()
        step = max(1, min(self.reveal_count + delta, len(self.result.path)))
        self.reveal_count = step
        self._configure_timeline(len(self.result.path), step)
        self.update_board_info()
        self.draw_board()

    def reset(self):
        self.generation += 1
        self.cancel_event.set()
        while True:
            try:
                self.queue.get_nowait()
            except queue.Empty:
                break
        if self.search_job is not None:
            self.after_cancel(self.search_job)
            self.search_job = None
        self.solving = False
        self.pause_animation()
        self.clear_result()
        self.update_board_info()
        self.draw_board()

    def export_result(self):
        if not (self.result and self.result.success):
            self._set_status("Cari rute terlebih dahulu sebelum mengekspor.", DANGER)
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Simpan hasil Knight's Tour",
            defaultextension=".txt",
            initialfile="hasil-knight-tour.txt",
            filetypes=[("Text file", "*.txt"), ("Semua file", "*.*")],
        )
        if not path:
            return

        result = self.result
        size = result.size
        mode = "Closed tour" if result.closed else "Open tour"
        start_name = square_name(result.start[0], result.start[1], size)
        lines = [
            "HASIL THE KNIGHT'S TOUR",
            "=" * 50,
            f"Papan        : {size} x {size}",
            f"Mode         : {mode}",
            f"Posisi awal  : ({result.start[0]}, {result.start[1]}) / {start_name}",
            f"Panjang rute : {len(result.path)} kotak, {move_count(result)} gerakan",
            f"Waktu        : {format_time(result.elapsed)}",
            f"Node         : {result.nodes}",
            f"Strategi     : {result.strategy}",
            "",
            "Papan (urutan kunjungan):",
        ]
        width = len(str(size * size))
        numbers = {
            (row, col): index + 1 for index, (row, col) in enumerate(result.path)
        }
        for row in range(size):
            cells = []
            for col in range(size):
                number = numbers.get((row, col))
                cells.append(f"{number:>{width}}" if number else "." * width)
            lines.append("  ".join(cells))
        lines.append("")
        lines.append("Rute lengkap:")
        for index, (row, col) in enumerate(result.path, start=1):
            lines.append(
                f"{index:>{width}}. ({row}, {col})  {square_name(row, col, size)}"
            )
        if result.closed:
            lines.append(f"Gerakan penutup: {square_name(*result.path[-1], size)} -> {start_name}")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        self._set_status(f"✓ Hasil disimpan: {os.path.basename(path)}", SUCCESS)

    def _on_close(self):
        self.generation += 1
        self.cancel_event.set()
        if self.anim_job is not None:
            self.after_cancel(self.anim_job)
        if self.search_job is not None:
            self.after_cancel(self.search_job)
        self.destroy()


def main():
    app = KnightTourApp()
    app.mainloop()


if __name__ == "__main__":
    main()
