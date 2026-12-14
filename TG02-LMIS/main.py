"""GUI Tugas Praktikum TG02 - Largest Monotonically Increasing Subsequence."""

from __future__ import annotations

import random
import time
import tkinter as tk
from tkinter import filedialog, ttk

from lmis import (
    Analysis,
    LmisResult,
    analyze,
    build_solution_tree,
    build_tree,
    parse_sequence,
    solve,
)
from ui_kit import (
    ACCENT,
    ACCENT_DARK,
    ACCENT_SOFT,
    BG,
    BORDER,
    CARD,
    CARD_ALT,
    DANGER,
    FONT,
    GOLD,
    GROUP,
    MEMBERS,
    MUTED,
    MONO,
    NAVY,
    SUBTLE,
    SUCCESS,
    SUCCESS_SOFT,
    TEXT,
    CanvasTooltip,
    FlatButton,
    LogoBadge,
    Segmented,
    StatusPill,
    apply_ttk,
    dpi_scale,
    enable_dpi_awareness,
    make_card,
    round_rect,
    section_label,
    work_area,
)

DIRECTION_OPTIONS = (("Menaik", "increasing"), ("Menurun", "decreasing"))
RULE_OPTIONS = (("Strict <", "strict"), ("Non-strict ≤", "non_strict"))
METHOD_OPTIONS = (("DP O(n²)", "dp"), ("Patience O(n log n)", "patience"))
TABS = (("grafik", "Grafik"), ("pohon", "Pohon"), ("induk", "Predecessor"), ("langkah", "Langkah"))
EXAMPLE_TEXT = "4, 1, 13, 7, 0, 2, 8, 11, 3"
MAX_TREE_NODES = 400  # di atas ini hanya cabang LMIS yang digambar
MAX_TREE_SOLUTIONS = 30
MAX_SHOWN_VALUES = 24
TREE_DELAY = 1000  # jeda animasi pohon dalam milidetik


def format_count(number: int) -> str:
    digits = len(str(number)) if number < 10**4000 else 4000
    if digits > 15:
        return f"lebih dari 10^{digits - 1}"
    return f"{number:,}".replace(",", ".")


def nice_ticks(low: int, high: int, target: int = 5) -> list[int]:
    """Angka sumbu kelipatan 1, 2, atau 5 (x 10^k) yang mencakup low..high."""
    raw = max(1, -((low - high) // target))
    base = 10 ** (len(str(raw)) - 1)
    step = next(m * base for m in (1, 2, 5, 10) if m * base >= raw)
    first, last = low // step, -(-high // step)
    return [number * step for number in range(first, last + 1)]


def auto_scroll(bar):
    """Scrollbar hanya muncul jika isi kanvas lebih besar dari layar."""

    def update(first, last):
        if float(first) <= 0 and float(last) >= 1:
            bar.grid_remove()
        else:
            bar.grid()
        bar.set(first, last)

    return update


class LmisApp(tk.Tk):
    def __init__(self):
        enable_dpi_awareness()
        super().__init__()
        self.title("TG02 - Largest Monotonically Increasing Subsequence")
        scale = dpi_scale(self)
        work_x, work_y, work_w, work_h = work_area(self)
        width = min(int(1240 * scale), work_w - 80)
        height = min(int(820 * scale), work_h - 100)
        x = work_x + max(0, (work_w - width) // 2)
        y = work_y + max(0, (work_h - height) // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(
            min(int(1080 * scale), work_w - 40),
            min(int(700 * scale), work_h - 100),
        )
        self.configure(bg=BG)

        self.result: LmisResult | None = None
        self.analysis: Analysis | None = None
        self.solution_index = 0
        self.full_nodes = []
        self.solution_nodes = []
        self.tree_step = 0  # banyaknya bilangan yang sudah masuk ke pohon
        self.tree_job: str | None = None
        self._syncing_tree = False
        self.active_tab = "grafik"
        self.tab_widgets = {}
        self.views = {}
        apply_ttk(self)
        self._build_ui()
        self.after(80, self._draw_initial_views)
        self.after(180, self.load_example)

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = tk.Frame(self, bg=NAVY)
        header.grid(row=0, column=0, sticky="ew")
        header.columnconfigure(1, weight=1)
        LogoBadge(header, "LM", bg=NAVY, size=46, color=ACCENT).grid(
            row=0, column=0, rowspan=2, padx=(24, 14), pady=16
        )
        tk.Label(
            header,
            text="Largest Monotonically Increasing Subsequence",
            font=(FONT, 19, "bold"),
            bg=NAVY,
            fg="#f8fafc",
        ).grid(row=0, column=1, sticky="w", pady=(17, 0))
        tk.Label(
            header,
            text="Teori Graph  •  TG02 Tree  •  Tugas Praktikum 1  •  " + GROUP,
            font=(FONT, 9),
            bg=NAVY,
            fg="#94a3b8",
        ).grid(row=1, column=1, sticky="w", pady=(2, 16))
        self.header_pill = StatusPill(header, bg=NAVY)
        self.header_pill.grid(row=0, column=2, rowspan=2, padx=24, sticky="e")

        body = tk.Frame(self, bg=BG)
        body.grid(row=1, column=0, sticky="nsew", padx=24, pady=(16, 10))
        body.columnconfigure(0, weight=1)
        body.rowconfigure(2, weight=1)

        self._build_controls(body)
        self._build_summary(body)
        self._build_tabs(body)
        self._build_footer()

    def _build_controls(self, parent):
        controls = make_card(parent)
        controls.grid(row=0, column=0, sticky="ew")
        controls.columnconfigure(1, weight=1)

        section_label(controls, "DERET BILANGAN").grid(
            row=0, column=0, padx=(18, 12), pady=(14, 6), sticky="w"
        )

        self.entry_wrap = tk.Frame(
            controls,
            bg=CARD_ALT,
            highlightthickness=1,
            highlightbackground=BORDER,
            highlightcolor=ACCENT,
        )
        self.entry_wrap.grid(row=0, column=1, sticky="ew", pady=(14, 6))
        self.entry_wrap.columnconfigure(0, weight=1)
        self.entry_var = tk.StringVar(value=EXAMPLE_TEXT)
        self.entry = tk.Entry(
            self.entry_wrap,
            textvariable=self.entry_var,
            font=(MONO, 14),
            bg=CARD_ALT,
            fg=TEXT,
            relief="flat",
            bd=0,
            insertbackground=TEXT,
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=12, pady=9)
        self.entry.bind("<Return>", lambda _event: self.calculate())
        self.entry.bind("<FocusIn>", lambda _event: self.entry_wrap.configure(highlightbackground=ACCENT))
        self.entry.bind("<FocusOut>", lambda _event: self.entry_wrap.configure(highlightbackground=BORDER))

        buttons = tk.Frame(controls, bg=CARD)
        buttons.grid(row=0, column=2, padx=(12, 18), pady=(14, 6), sticky="e")
        FlatButton(buttons, "Hitung", self.calculate, kind="primary").pack(
            side="left", padx=(0, 7)
        )
        FlatButton(buttons, "Contoh", self.load_example, kind="secondary").pack(
            side="left", padx=(0, 7)
        )
        FlatButton(buttons, "Acak", self.load_random, kind="secondary").pack(
            side="left", padx=(0, 7)
        )
        FlatButton(buttons, "Ekspor", self.export_result, kind="secondary").pack(
            side="left"
        )

        options = tk.Frame(controls, bg=CARD)
        options.grid(row=1, column=0, columnspan=3, sticky="ew", padx=18, pady=(2, 14))
        options.columnconfigure(3, weight=1)

        self.direction_var = tk.StringVar(value="increasing")
        self.rule_var = tk.StringVar(value="strict")
        self.method_var = tk.StringVar(value="dp")

        groups = (
            ("ARAH", self.direction_var, DIRECTION_OPTIONS),
            ("ATURAN", self.rule_var, RULE_OPTIONS),
            ("METODE", self.method_var, METHOD_OPTIONS),
        )
        for column, (label, variable, values) in enumerate(groups):
            group = tk.Frame(options, bg=CARD)
            group.grid(row=0, column=column, sticky="w", padx=(0, 26))
            section_label(group, label).pack(anchor="w")
            Segmented(
                group,
                values,
                variable,
                command=lambda _value: self.calculate(),
            ).pack(anchor="w", pady=(3, 0))

        tk.Label(
            options,
            text="Perubahan opsi langsung menghitung ulang",
            font=(FONT, 9),
            bg=CARD,
            fg=SUBTLE,
        ).grid(row=0, column=3, sticky="e", padx=(0, 2))

    def _build_summary(self, parent):
        summary = tk.Frame(parent, bg=BG)
        summary.grid(row=1, column=0, sticky="ew", pady=(10, 10))
        summary.columnconfigure(1, weight=1)

        length_card = make_card(summary)
        length_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        section_label(length_card, "PANJANG LMIS").pack(
            anchor="w", padx=16, pady=(12, 0)
        )
        length_row = tk.Frame(length_card, bg=CARD)
        length_row.pack(anchor="w", padx=16, pady=(0, 12))
        self.length_var = tk.StringVar(value="—")
        tk.Label(
            length_row,
            textvariable=self.length_var,
            font=(FONT, 32, "bold"),
            bg=CARD,
            fg=ACCENT,
        ).pack(side="left")
        tk.Label(
            length_row,
            text="elemen",
            font=(FONT, 10),
            bg=CARD,
            fg=MUTED,
        ).pack(side="left", anchor="s", padx=(8, 0), pady=(0, 6))

        sequence_card = make_card(summary)
        sequence_card.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        sequence_head = tk.Frame(sequence_card, bg=CARD)
        sequence_head.pack(fill="x", padx=16, pady=(12, 0))
        section_label(sequence_head, "SUBSEQUENCE").pack(side="left")
        self.rule_chip = tk.Label(
            sequence_head,
            text="strict menaik",
            font=(FONT, 8, "bold"),
            bg=ACCENT_SOFT,
            fg=ACCENT_DARK,
            padx=8,
            pady=2,
        )
        self.rule_chip.pack(side="right")
        self.next_button = FlatButton(
            sequence_head, "»", lambda: self.change_solution(1),
            kind="secondary", compact=True,
        )
        self.next_button.pack(side="right", padx=(4, 14))
        self.solution_var = tk.StringVar(value="")
        tk.Label(
            sequence_head,
            textvariable=self.solution_var,
            font=(FONT, 9, "bold"),
            bg=CARD,
            fg=MUTED,
        ).pack(side="right", padx=4)
        self.prev_button = FlatButton(
            sequence_head, "«", lambda: self.change_solution(-1),
            kind="secondary", compact=True,
        )
        self.prev_button.pack(side="right")
        self.subsequence_var = tk.StringVar(value="Tekan Hitung untuk melihat hasil.")
        tk.Label(
            sequence_card,
            textvariable=self.subsequence_var,
            font=(FONT, 15, "bold"),
            bg=CARD,
            fg=TEXT,
            anchor="w",
            justify="left",
            wraplength=540,
        ).pack(fill="x", padx=16, pady=(6, 2))
        self.indices_var = tk.StringVar(value="")
        tk.Label(
            sequence_card,
            textvariable=self.indices_var,
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
            anchor="w",
        ).pack(fill="x", padx=16, pady=(0, 12))

        stats_card = make_card(summary)
        stats_card.grid(row=0, column=2, sticky="nsew")
        section_label(stats_card, "RINGKASAN").grid(
            row=0, column=0, columnspan=2, sticky="w", padx=16, pady=(12, 4)
        )
        self.total_var = tk.StringVar(value="—")
        self.time_var = tk.StringVar(value="—")
        self.method_stat_var = tk.StringVar(value="—")
        stat_rows = (
            ("Total nilai", self.total_var),
            ("Waktu hitung", self.time_var),
            ("Metode", self.method_stat_var),
        )
        for row, (label, variable) in enumerate(stat_rows, start=1):
            tk.Label(
                stats_card,
                text=label,
                font=(FONT, 9),
                bg=CARD,
                fg=MUTED,
                anchor="w",
            ).grid(row=row, column=0, sticky="w", padx=(16, 18), pady=2)
            tk.Label(
                stats_card,
                textvariable=variable,
                font=(FONT, 9, "bold"),
                bg=CARD,
                fg=TEXT,
                anchor="e",
            ).grid(row=row, column=1, sticky="e", padx=(0, 16), pady=2)
        stats_card.grid_rowconfigure(4, minsize=10)

    def _build_tabs(self, parent):
        tabs_card = make_card(parent)
        tabs_card.grid(row=2, column=0, sticky="nsew")
        tabs_card.columnconfigure(0, weight=1)
        tabs_card.rowconfigure(1, weight=1)

        tab_bar = tk.Frame(tabs_card, bg=CARD)
        tab_bar.grid(row=0, column=0, sticky="ew", padx=14, pady=(2, 0))
        for key, label in TABS:
            holder = tk.Frame(tab_bar, bg=CARD)
            holder.pack(side="left", padx=(0, 6))
            text = tk.Label(
                holder,
                text=label,
                font=(FONT, 10, "bold"),
                bg=CARD,
                fg=MUTED,
                padx=10,
                pady=10,
                cursor="hand2",
            )
            text.pack()
            underline = tk.Frame(holder, bg=CARD, height=3)
            underline.pack(fill="x")
            text.bind("<Button-1>", lambda _event, key=key: self.show_tab(key))
            self.tab_widgets[key] = (text, underline)

        content = tk.Frame(tabs_card, bg=CARD)
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        chart_view = tk.Frame(content, bg=CARD)
        chart_view.grid(row=0, column=0, sticky="nsew")
        self.views["grafik"] = chart_view
        self.chart_canvas = tk.Canvas(chart_view, bg=CARD, highlightthickness=0)
        self.chart_canvas.pack(fill="both", expand=True, padx=8, pady=8)
        self.chart_canvas.bind(
            "<Configure>", lambda _event: self.draw_chart(self.result)
        )
        self.chart_tooltip = CanvasTooltip(self.chart_canvas)

        self._build_full_tree(content)

        tree_view = tk.Frame(content, bg=CARD)
        tree_view.grid(row=0, column=0, sticky="nsew")
        self.views["induk"] = tree_view
        tree_head = tk.Frame(tree_view, bg=CARD)
        tree_head.pack(fill="x", padx=16, pady=(8, 0))
        tk.Label(
            tree_head,
            text="Pohon predecessor",
            font=(FONT, 11, "bold"),
            bg=CARD,
            fg=TEXT,
        ).pack(side="left")
        tk.Label(
            tree_head,
            text="setiap node menunjuk ke induknya • jalur emas = LMIS",
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
        ).pack(side="right")
        self.tree_canvas = tk.Canvas(tree_view, bg=CARD, highlightthickness=0)
        self.tree_canvas.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.tree_canvas.bind(
            "<Configure>", lambda _event: self.draw_tree(self.result)
        )
        self.tree_tooltip = CanvasTooltip(self.tree_canvas)

        steps_view = tk.Frame(content, bg=CARD)
        steps_view.grid(row=0, column=0, sticky="nsew")
        self.views["langkah"] = steps_view
        steps_head = tk.Frame(steps_view, bg=CARD)
        steps_head.pack(fill="x", padx=16, pady=(8, 4))
        tk.Label(
            steps_head,
            text="Langkah perhitungan",
            font=(FONT, 11, "bold"),
            bg=CARD,
            fg=TEXT,
        ).pack(side="left")
        tk.Label(
            steps_head,
            text="baris biru = elemen terpilih",
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
        ).pack(side="right")

        tree_frame = tk.Frame(steps_view, bg=CARD)
        tree_frame.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)

        columns = ("index", "value", "length", "previous", "note")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        headings = {
            "index": ("i", 52, "center"),
            "value": ("Nilai", 80, "center"),
            "length": ("Panjang", 84, "center"),
            "previous": ("Induk", 72, "center"),
            "note": ("Keterangan", 640, "w"),
        }
        for key, (title, width, anchor) in headings.items():
            self.tree.heading(key, text=title)
            self.tree.column(key, width=width, anchor=anchor, stretch=(key == "note"))
        self.tree.tag_configure("chosen", background=ACCENT_SOFT, foreground=ACCENT_DARK)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            tree_frame, orient="vertical", command=self.tree.yview, style="Slim.Vertical.TScrollbar"
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.show_tab("grafik")

    def _build_full_tree(self, content):
        view = tk.Frame(content, bg=CARD)
        view.grid(row=0, column=0, sticky="nsew")
        view.columnconfigure(0, weight=1)
        view.rowconfigure(1, weight=1)
        self.views["pohon"] = view

        head = tk.Frame(view, bg=CARD)
        head.grid(row=0, column=0, columnspan=2, sticky="ew", padx=16, pady=(8, 2))
        self.tree_info_var = tk.StringVar(value="Pohon subsequence")
        tk.Label(
            head,
            textvariable=self.tree_info_var,
            font=(FONT, 9),
            bg=CARD,
            fg=MUTED,
        ).pack(side="left")
        self.branch_var = tk.StringVar(value="all")
        self.branch_segmented = Segmented(
            head,
            (("Semua cabang", "all"), ("Hanya LMIS", "best")),
            self.branch_var,
            command=lambda _value: self._show_complete_tree(),
        )
        self.branch_segmented.pack(side="right")

        self.full_canvas = tk.Canvas(view, bg=CARD, highlightthickness=0)
        self.full_canvas.grid(row=1, column=0, sticky="nsew", padx=(8, 0))
        scroll_y = ttk.Scrollbar(view, orient="vertical", command=self.full_canvas.yview)
        scroll_y.grid(row=1, column=1, sticky="ns")
        scroll_x = ttk.Scrollbar(view, orient="horizontal", command=self.full_canvas.xview)
        scroll_x.grid(row=2, column=0, sticky="ew", padx=(8, 0))
        self.full_canvas.configure(
            xscrollcommand=auto_scroll(scroll_x), yscrollcommand=auto_scroll(scroll_y)
        )
        self.full_canvas.bind("<Configure>", lambda _event: self.draw_full_tree())
        self.full_canvas.bind(
            "<MouseWheel>",
            lambda event: self.full_canvas.yview_scroll(-event.delta // 120, "units"),
        )
        self.full_canvas.bind(
            "<Shift-MouseWheel>",
            lambda event: self.full_canvas.xview_scroll(-event.delta // 120, "units"),
        )

        self.tree_bar = bar = tk.Frame(
            view, bg=CARD_ALT, highlightthickness=1, highlightbackground=BORDER
        )
        bar.grid(row=3, column=0, columnspan=2, sticky="ew", padx=14, pady=(4, 10))
        bar.columnconfigure(3, weight=1)
        self.tree_play = FlatButton(
            bar, "▶", self.toggle_tree, kind="primary", compact=True, width=3
        )
        self.tree_play.grid(row=0, column=0, padx=(8, 4), pady=6)
        FlatButton(
            bar, "Mundur", lambda: self.step_tree(-1), kind="secondary", compact=True
        ).grid(row=0, column=1, padx=(0, 4))
        FlatButton(
            bar, "Maju", lambda: self.step_tree(1), kind="secondary", compact=True
        ).grid(row=0, column=2, padx=(0, 10))
        self.tree_scale = tk.Scale(
            bar,
            from_=0,
            to=1,
            orient="horizontal",
            showvalue=False,
            resolution=1,
            command=self._on_tree_scale,
            bg=ACCENT,
            troughcolor="#dbe3ef",
            activebackground=ACCENT_DARK,
            highlightthickness=0,
            bd=0,
            sliderrelief="flat",
            sliderlength=18,
            width=12,
        )
        self.tree_scale.grid(row=0, column=3, sticky="ew")
        self.tree_step_var = tk.StringVar()
        tk.Label(
            bar,
            textvariable=self.tree_step_var,
            font=(MONO, 9, "bold"),
            bg=CARD_ALT,
            fg=MUTED,
            width=9,
            anchor="e",
        ).grid(row=0, column=4, padx=(4, 10))

    def pause_tree(self):
        if self.tree_job is not None:
            self.after_cancel(self.tree_job)
            self.tree_job = None
        self.tree_play.set_text("▶")

    def _show_complete_tree(self):
        self.pause_tree()
        self.tree_step = len(self.result.values) if self.result else 0
        self.draw_full_tree()

    def toggle_tree(self):
        """Putar pertumbuhan pohon, satu bilangan setiap langkah."""
        if self.result is None:
            return
        if self.tree_job is not None:
            self.pause_tree()
            return
        if self.tree_step >= len(self.result.values):
            self.tree_step = 0
            self.draw_full_tree()
        self.tree_play.set_text("❚❚")
        self.tree_job = self.after(TREE_DELAY, self._animate_tree)

    def _animate_tree(self):
        self.tree_job = None
        self.tree_step += 1
        self.draw_full_tree()
        if self.tree_step < len(self.result.values):
            self.tree_job = self.after(TREE_DELAY, self._animate_tree)
        else:
            self.pause_tree()

    def step_tree(self, delta: int):
        if self.result is None:
            return
        self.pause_tree()
        self.tree_step = max(0, min(self.tree_step + delta, len(self.result.values)))
        self.draw_full_tree()

    def _on_tree_scale(self, value):
        step = int(float(value))
        if self._syncing_tree or self.result is None or step == self.tree_step:
            return
        self.pause_tree()
        self.tree_step = step
        self.draw_full_tree()

    def _build_footer(self):
        footer = tk.Frame(self, bg=BG)
        footer.grid(row=2, column=0, sticky="ew", padx=26, pady=(0, 10))
        footer.columnconfigure(0, weight=1)
        self.status_var = tk.StringVar(value="Siap. Masukkan deret bilangan lalu tekan Hitung.")
        self.status_label = tk.Label(
            footer,
            textvariable=self.status_var,
            font=(FONT, 9),
            bg=BG,
            fg=MUTED,
            anchor="w",
        )
        self.status_label.grid(row=0, column=0, sticky="w")
        tk.Label(
            footer,
            text="  •  ".join(MEMBERS),
            font=(FONT, 8),
            bg=BG,
            fg=SUBTLE,
        ).grid(row=0, column=1, sticky="e")

    def _draw_initial_views(self):
        self.draw_chart(self.result)
        self.draw_full_tree()
        self.draw_tree(self.result)

    def _set_status(self, message, color=MUTED):
        self.status_var.set(message)
        self.status_label.configure(fg=color)

    def show_tab(self, key):
        self.active_tab = key
        if key != "pohon":
            self.pause_tree()
        for tab_key, (label, underline) in self.tab_widgets.items():
            active = tab_key == key
            label.configure(fg=ACCENT if active else MUTED)
            underline.configure(bg=ACCENT if active else CARD)
        self.views[key].tkraise()
        if key == "grafik":
            self.chart_tooltip.hide()
            self.draw_chart(self.result)
        elif key == "pohon":
            self.draw_full_tree()
        elif key == "induk":
            self.tree_tooltip.hide()
            self.draw_tree(self.result)

    def load_example(self):
        self.entry_var.set(EXAMPLE_TEXT)
        self.calculate()

    def load_random(self):
        rng = random.SystemRandom()
        count = rng.randint(10, 14)
        values = [rng.randint(-5, 30) for _ in range(count)]
        self.entry_var.set(", ".join(str(value) for value in values))
        self.calculate()

    def calculate(self):
        try:
            values = parse_sequence(self.entry_var.get())
        except ValueError as exc:
            self.entry_wrap.configure(highlightbackground=DANGER, highlightcolor=DANGER)
            self.header_pill.set("Input tidak valid", dot=DANGER)
            self._set_status(str(exc), DANGER)
            self.entry.focus_set()
            return

        self.entry_wrap.configure(highlightbackground=BORDER, highlightcolor=ACCENT)
        method = self.method_var.get()
        direction = self.direction_var.get()
        strict = self.rule_var.get() == "strict"

        started = time.perf_counter()
        try:
            result = solve(values, method=method, direction=direction, strict=strict)
        except ValueError as exc:
            self.header_pill.set("Tidak dapat dihitung", dot=DANGER)
            self._set_status(str(exc), DANGER)
            return
        elapsed_ms = (time.perf_counter() - started) * 1000

        self.result = result
        self.analysis = analyze(values, direction, strict)
        solutions = self.analysis.solutions
        if result.indices not in solutions:
            solutions.insert(0, result.indices)
        self.solution_index = solutions.index(result.indices)
        self.solution_nodes = build_solution_tree(solutions[:MAX_TREE_SOLUTIONS])
        if self.analysis.subsequence_count <= MAX_TREE_NODES:
            self.full_nodes = build_tree(values, direction, strict)
        else:
            self.full_nodes = []
        self.pause_tree()
        self.tree_step = len(values)
        self._update_result(result, elapsed_ms)
        self._draw_views()
        self.header_pill.set(
            f"{result.length} elemen  •  {elapsed_ms:.2f} ms",
            dot=SUCCESS,
        )
        self._set_status(
            f"✓ Panjang LMIS {result.length} dari {len(values)} bilangan, "
            f"{format_count(self.analysis.solution_count)} jawaban "
            f"• {result.method} • {elapsed_ms:.2f} ms",
            SUCCESS,
        )

    def _draw_views(self):
        self.draw_chart(self.result)
        self.draw_full_tree()
        self.draw_tree(self.result)

    def change_solution(self, delta: int):
        """Pindah ke jawaban LMIS lain dengan panjang yang sama."""
        if self.result is None or self.analysis is None:
            return
        solutions = self.analysis.solutions
        self.solution_index = (self.solution_index + delta) % len(solutions)
        self.result.indices = list(solutions[self.solution_index])
        self.result.subsequence = [self.result.values[i] for i in self.result.indices]
        self.pause_tree()
        self.tree_step = len(self.result.values)
        self._update_solution()
        self._draw_views()

    def _update_solution(self):
        result = self.result
        self.length_var.set(str(result.length))
        shown = [str(value) for value in result.subsequence[:MAX_SHOWN_VALUES]]
        indices = [str(index) for index in result.indices[:MAX_SHOWN_VALUES]]
        if result.length > MAX_SHOWN_VALUES:
            shown.append("…")
            indices.append("…")
        self.subsequence_var.set(" → ".join(shown))
        self.indices_var.set(
            f"Indeks: {', '.join(indices)}   •   total nilai {result.total}"
        )
        self.total_var.set(str(result.total))

        listed = len(self.analysis.solutions)
        count = self.analysis.solution_count
        label = f"Jawaban {self.solution_index + 1} dari {listed}"
        if count > listed:
            label += " pertama"
        self.solution_var.set(label)
        self.prev_button.set_enabled(listed > 1)
        self.next_button.set_enabled(listed > 1)

        chosen = set(result.indices)
        for item in self.tree.get_children():
            index = int(self.tree.set(item, "index"))
            self.tree.item(item, tags=("chosen",) if index in chosen else ())

    def _update_result(self, result: LmisResult, elapsed_ms: float):
        rule = "strict" if result.strict else "non-strict"
        direction = "menaik" if result.direction == "increasing" else "menurun"
        self.rule_chip.configure(text=f"{rule} {direction}")
        self.time_var.set(f"{elapsed_ms:.2f} ms")
        self.method_stat_var.set(
            "DP O(n²)" if result.method.startswith("Dynamic") else "Patience O(n log n)"
        )

        self.tree.delete(*self.tree.get_children())
        for step in result.steps:
            previous = "—" if step.previous is None else str(step.previous)
            self.tree.insert(
                "",
                "end",
                values=(step.index, step.value, step.length, previous, step.note),
            )
        self._update_solution()
        if self.tree.get_children():
            self.tree.see(self.tree.get_children()[0])

    def _placeholder(self, canvas: tk.Canvas, icon: str, title: str, subtitle: str):
        canvas.delete("all")
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 80 or height < 80:
            return
        center_x = width / 2
        center_y = height / 2 - 12
        round_rect(
            canvas,
            center_x - 34,
            center_y - 42,
            center_x + 34,
            center_y + 26,
            18,
            fill=ACCENT_SOFT,
            outline="",
        )
        canvas.create_text(
            center_x,
            center_y - 8,
            text=icon,
            fill=ACCENT,
            font=(FONT, 24, "bold"),
        )
        canvas.create_text(
            center_x,
            center_y + 48,
            text=title,
            fill=TEXT,
            font=(FONT, 11, "bold"),
        )
        canvas.create_text(
            center_x,
            center_y + 70,
            text=subtitle,
            fill=MUTED,
            font=(FONT, 9),
        )

    def draw_chart(self, result: LmisResult | None):
        canvas = self.chart_canvas
        canvas.delete("all")
        self.chart_tooltip.hide()
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 80 or height < 80:
            return

        if result is None:
            self._placeholder(
                canvas,
                "∑",
                "Belum ada hasil",
                "Masukkan deret bilangan lalu tekan Hitung.",
            )
            return

        values = result.values
        steps = result.steps
        chosen = set(result.indices)
        left, right, top, bottom = 54, 24, 52, 40
        plot_width = width - left - right
        plot_height = height - top - bottom

        ticks = nice_ticks(min(values + [0]), max(values + [1]))
        low, high = ticks[0], ticks[-1]
        if low < 0:  # ruang untuk label nilai negatif di bawah batang
            low -= max(1, (high - low) // 12)

        def y_of(value):
            return top + (high - value) / (high - low) * plot_height

        for value in ticks:
            y = y_of(value)
            canvas.create_line(
                left, y, width - right, y, fill="#edf1f7", dash=(2, 4)
            )
            canvas.create_text(
                left - 9, y, text=str(value), anchor="e", fill=SUBTLE, font=(FONT, 8)
            )

        zero_y = y_of(0)
        canvas.create_line(left, zero_y, width - right, zero_y, fill="#cbd5e1")

        canvas.create_rectangle(left, 15, left + 11, 26, fill=ACCENT, outline="")
        canvas.create_text(
            left + 18, 20, text="elemen LMIS", anchor="w", fill=MUTED, font=(FONT, 9)
        )
        canvas.create_rectangle(
            left + 112, 15, left + 123, 26, fill="#cbd5e1", outline=""
        )
        canvas.create_text(
            left + 130, 20, text="elemen lain", anchor="w", fill=MUTED, font=(FONT, 9)
        )
        canvas.create_line(
            left + 236,
            20,
            left + 260,
            20,
            fill=GOLD,
            width=3,
            dash=(4, 2),
        )
        canvas.create_text(
            left + 268,
            20,
            text="urutan terpilih",
            anchor="w",
            fill=MUTED,
            font=(FONT, 9),
        )
        canvas.create_text(
            width - right,
            20,
            text="indeks →",
            anchor="e",
            fill=SUBTLE,
            font=(FONT, 9),
        )

        slot = plot_width / len(values)
        bar_width = max(3, min(44, slot * 0.60))
        centers = []

        for index, value in enumerate(values):
            center_x = left + slot * (index + 0.5)
            value_y = y_of(value)
            is_chosen = index in chosen
            fill = ACCENT if is_chosen else "#cbd5e1"
            bar_tag = f"bar{index}"
            canvas.create_rectangle(
                center_x - bar_width / 2,
                min(value_y, zero_y),
                center_x + bar_width / 2,
                max(value_y, zero_y),
                fill=fill,
                outline="",
                tags=(bar_tag,),
            )
            label_item = None
            if slot >= 18 or is_chosen:
                if value >= 0:
                    label_item = canvas.create_text(
                        center_x,
                        value_y - 7,
                        text=str(value),
                        anchor="s",
                        fill=TEXT if is_chosen else MUTED,
                        font=(FONT, 8, "bold"),
                        tags=(bar_tag,),
                    )
                else:
                    label_item = canvas.create_text(
                        center_x,
                        value_y + 7,
                        text=str(value),
                        anchor="n",
                        fill=TEXT if is_chosen else MUTED,
                        font=(FONT, 8, "bold"),
                        tags=(bar_tag,),
                    )
            if slot >= 15 or len(values) <= 36:
                canvas.create_text(
                    center_x,
                    height - 18,
                    text=str(index),
                    fill=SUBTLE,
                    font=(FONT, 8),
                )
            canvas.tag_bind(
                bar_tag,
                "<Enter>",
                lambda event, index=index: self._chart_tip(event, index),
            )
            canvas.tag_bind(bar_tag, "<Leave>", lambda _event: self.chart_tooltip.hide())
            if is_chosen:
                centers.append((center_x, value_y))

        if len(centers) > 1:
            flat = [coordinate for point in centers for coordinate in point]
            canvas.create_line(
                *flat, fill=GOLD, width=2, dash=(5, 3), smooth=False
            )
            for center_x, center_y in centers:
                canvas.create_oval(
                    center_x - 3,
                    center_y - 3,
                    center_x + 3,
                    center_y + 3,
                    fill=GOLD,
                    outline="",
                )

    def _chart_tip(self, event, index: int):
        result = self.result
        if result is None or index >= len(result.steps):
            return
        step = result.steps[index]
        chosen = " • dipilih" if index in result.indices else ""
        text = (
            f"i={step.index}  •  nilai={step.value}  •  "
            f"panjang={step.length}{chosen}"
        )
        self.chart_tooltip.show(event.x, event.y, text)

    def draw_full_tree(self):
        """Pohon seperti di slide: akar kosong, tiap jalur satu subsequence."""
        canvas = self.full_canvas
        canvas.delete("all")
        width, height = canvas.winfo_width(), canvas.winfo_height()
        if width < 80 or height < 80 or self.result is None:
            return

        full = bool(self.full_nodes)
        if full:
            self.branch_segmented.pack(side="right")
        else:
            self.branch_segmented.pack_forget()
        show_all = full and self.branch_var.get() == "all"
        nodes = self.full_nodes if show_all else self.solution_nodes
        total = format_count(self.analysis.subsequence_count)
        if show_all:
            info = f"{total} subsequence, satu node = satu subsequence dari akar"
        elif full:
            info = "Hanya cabang yang menuju jawaban LMIS"
        else:
            info = (
                f"{total} subsequence terlalu banyak untuk digambar, "
                "jadi hanya cabang LMIS yang ditampilkan"
            )
        info += "  •  jalur emas = jawaban terpilih"

        count = len(self.result.values)
        step = self.tree_step if show_all else count
        growing = step < count
        if growing:
            added = [node.depth for node in nodes[1:] if node.index == step - 1]
            longest = max((n.depth for n in nodes[1:] if n.index < step), default=0)
            info = (
                f"Langkah {step}: masukkan {self.result.values[step - 1]}, "
                f"{len(added)} cabang baru (hijau)  •  terpanjang sementara {longest}"
                if step
                else "Langkah 0: pohon baru berisi akar kosong"
            )
        self.tree_info_var.set(info)
        if show_all:
            self.tree_bar.grid()
            self._syncing_tree = True
            self.tree_scale.configure(to=count)
            self.tree_scale.set(step)
            self._syncing_tree = False
            self.tree_step_var.set(f"{step} / {count}")
        else:
            self.tree_bar.grid_remove()

        # Daun diberi kolom berurutan, induk di tengah anak-anaknya.
        leaves = sum(1 for node in nodes if not node.children)
        margin, radius = 26, 14
        slot = max(32, (width - 2 * margin) / leaves)
        x_of = [0.0] * len(nodes)
        column = 0

        order, stack = [], [0]
        while stack:
            number = stack.pop()
            order.append(number)
            stack.extend(reversed(nodes[number].children))
        for number in order:
            if not nodes[number].children:
                x_of[number] = margin + slot * (column + 0.5)
                column += 1
        for number in reversed(order):
            children = nodes[number].children
            if children:
                x_of[number] = (x_of[children[0]] + x_of[children[-1]]) / 2

        depth = max(node.depth for node in nodes)
        gap = max(40, (height - 2 * margin) / max(1, depth))
        y_of = [margin + node.depth * gap for node in nodes]

        best = {tuple(path[: k + 1]) for path in self.analysis.solutions
                for k in range(len(path))}
        chosen = tuple(self.result.indices)
        paths = [()] * len(nodes)
        for number in order[1:]:
            node = nodes[number]
            paths[number] = paths[node.parent] + (node.index,)

        if growing:
            order = [n for n in order if n == 0 or nodes[n].index < step]

        def is_new(number):
            return growing and number and nodes[number].index == step - 1

        def is_chosen(number):
            return not growing and chosen[: len(paths[number])] == paths[number]

        for highlighted in (False, True):
            for number in order[1:]:
                if is_chosen(number) != highlighted:
                    continue
                parent = nodes[number].parent
                canvas.create_line(
                    x_of[parent], y_of[parent], x_of[number], y_of[number],
                    fill=GOLD if highlighted
                    else SUCCESS if is_new(number)
                    else "#94a3b8",
                    width=3 if highlighted else 2 if is_new(number) else 1,
                )
        for number in order:
            x, y = x_of[number], y_of[number]
            on_path = is_chosen(number)
            if is_new(number):
                fill, outline = SUCCESS_SOFT, SUCCESS
            elif on_path:
                fill, outline = ACCENT if number else CARD, GOLD
            elif not growing and paths[number] in best:
                fill, outline = ACCENT_SOFT, ACCENT
            else:
                fill, outline = CARD, "#94a3b8"
            canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=fill,
                outline=outline,
                width=2 if on_path or is_new(number) else 1,
            )
            if number:
                text = str(self.result.values[nodes[number].index])
                canvas.create_text(
                    x, y, text=text,
                    fill="#ffffff" if on_path else TEXT,
                    font=(FONT, 9 if len(text) < 4 else 6, "bold"),
                )
        canvas.configure(
            scrollregion=(
                0, 0,
                max(width, 2 * margin + slot * leaves),
                max(height, 2 * margin + depth * gap),
            )
        )

    def draw_tree(self, result: LmisResult | None):
        canvas = self.tree_canvas
        canvas.delete("all")
        self.tree_tooltip.hide()
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        if width < 80 or height < 80:
            return

        if result is None:
            self._placeholder(
                canvas,
                "⌁",
                "Pohon belum tersedia",
                "Hitung LMIS untuk melihat struktur predecessor.",
            )
            return

        steps = result.steps
        total = len(steps)
        display = min(total, 40)
        chosen = set(result.indices)
        chosen_edges = {
            (result.indices[k], result.indices[k + 1])
            for k in range(len(result.indices) - 1)
        }

        left, right, top, bottom = 38, 28, 56, 34
        plot_width = width - left - right
        plot_height = height - top - bottom
        max_depth = max(step.length for step in steps)
        slot = plot_width / max(1, display)
        row_gap = plot_height / (max_depth - 1) if max_depth > 1 else 0
        radius = max(
            8,
            min(
                17,
                slot * 0.32,
                (row_gap * 0.34) if max_depth > 1 else 17,
            ),
        )
        font_size = max(7, int(radius * 0.92))

        def position(index):
            step = steps[index]
            x = left + slot * (index + 0.5)
            if max_depth > 1:
                y = top + (max_depth - step.length) * row_gap
            else:
                y = top + plot_height / 2
            return x, y

        canvas.create_text(
            left,
            24,
            text="Struktur forest dari array predecessor",
            anchor="w",
            fill=MUTED,
            font=(FONT, 9),
        )
        if total > display:
            canvas.create_text(
                width - right,
                24,
                text=f"menampilkan {display} dari {total} elemen",
                anchor="e",
                fill=SUBTLE,
                font=(FONT, 9),
            )

        for depth in range(1, max_depth + 1):
            if max_depth > 1:
                guide_y = top + (max_depth - depth) * row_gap
            else:
                guide_y = top + plot_height / 2
            canvas.create_line(
                left + 14,
                guide_y,
                width - right,
                guide_y,
                fill="#f1f5f9",
                dash=(2, 6),
            )
            canvas.create_text(
                12,
                guide_y,
                text=f"d{depth}",
                anchor="w",
                fill=SUBTLE,
                font=(FONT, 8),
            )

        for index in range(display):
            previous = steps[index].previous
            if previous is None or previous >= display:
                continue
            x1, y1 = position(previous)
            x2, y2 = position(index)
            canvas.create_line(x1, y1, x2, y2, fill="#cbd5e1", width=2)

        # Jawaban lain bisa memakai sisi yang tidak tersimpan di array previous.
        for first, second in chosen_edges:
            if second < display:
                canvas.create_line(
                    *position(first), *position(second), fill=GOLD, width=3
                )

        for index in range(display):
            step = steps[index]
            x, y = position(index)
            is_chosen = index in chosen
            node_tag = f"node{index}"
            if is_chosen:
                canvas.create_oval(
                    x - radius - 3,
                    y - radius - 3,
                    x + radius + 3,
                    y + radius + 3,
                    outline=GOLD,
                    width=2,
                    fill="",
                    tags=(node_tag,),
                )
                canvas.create_oval(
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                    fill=ACCENT,
                    outline=ACCENT_DARK,
                    width=1,
                    tags=(node_tag,),
                )
                text_color = "#ffffff"
            else:
                canvas.create_oval(
                    x - radius,
                    y - radius,
                    x + radius,
                    y + radius,
                    fill=CARD,
                    outline="#cbd5e1",
                    width=1,
                    tags=(node_tag,),
                )
                text_color = TEXT
            canvas.create_text(
                x,
                y,
                text=str(step.value),
                fill=text_color,
                font=(FONT, font_size, "bold"),
                tags=(node_tag,),
            )
            if slot >= 24:
                canvas.create_text(
                    x,
                    y + radius + 10,
                    text=str(index),
                    fill=MUTED,
                    font=(FONT, 7),
                    tags=(node_tag,),
                )
            canvas.tag_bind(
                node_tag,
                "<Enter>",
                lambda event, index=index: self._tree_tip(event, index),
            )
            canvas.tag_bind(node_tag, "<Leave>", lambda _event: self.tree_tooltip.hide())

    def _tree_tip(self, event, index: int):
        result = self.result
        if result is None or index >= len(result.steps):
            return
        step = result.steps[index]
        previous = "—" if step.previous is None else f"indeks {step.previous}"
        chosen = " • LMIS" if index in result.indices else ""
        text = (
            f"i={step.index}  •  nilai={step.value}  •  "
            f"panjang={step.length}  •  induk={previous}{chosen}"
        )
        self.tree_tooltip.show(event.x, event.y, text)

    def export_result(self):
        if self.result is None:
            self._set_status("Hitung LMIS terlebih dahulu sebelum mengekspor.", DANGER)
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Simpan hasil LMIS",
            defaultextension=".txt",
            initialfile="hasil-lmis.txt",
            filetypes=[("Text file", "*.txt"), ("Semua file", "*.*")],
        )
        if not path:
            return

        result = self.result
        rule = "strict" if result.strict else "non-strict"
        lines = [
            "HASIL LARGEST MONOTONICALLY INCREASING SUBSEQUENCE",
            "=" * 56,
            f"Deret        : {', '.join(str(value) for value in result.values)}",
            f"Arah/aturan  : {result.direction} / {rule}",
            f"Metode       : {result.method}",
            f"Panjang LMIS : {result.length}",
            f"Subsequence  : {' -> '.join(str(value) for value in result.subsequence)}",
            f"Indeks       : {', '.join(str(index) for index in result.indices)}",
            f"Total nilai  : {result.total}",
            f"Jumlah LMIS  : {self.analysis.solution_count}",
            "",
            "Semua jawaban"
            + (
                f" ({len(self.analysis.solutions)} pertama):"
                if self.analysis.solution_count > len(self.analysis.solutions)
                else ":"
            ),
            *(
                f"{number:>3}. "
                + " -> ".join(str(result.values[i]) for i in path)
                + f"   (indeks {', '.join(map(str, path))})"
                for number, path in enumerate(self.analysis.solutions, start=1)
            ),
            "",
            "Langkah perhitungan:",
        ]
        for step in result.steps:
            previous = "-" if step.previous is None else str(step.previous)
            lines.append(
                f"i={step.index:>3}  nilai={step.value:>5}  "
                f"panjang={step.length:>3}  induk={previous:>4}  {step.note}"
            )
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines) + "\n")
        self._set_status(f"✓ Hasil disimpan ke {path}", SUCCESS)


def main():
    app = LmisApp()
    app.mainloop()


if __name__ == "__main__":
    main()
