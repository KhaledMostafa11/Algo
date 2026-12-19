"""Desktop interface for exploring peptide sequencing results.

Layout: a pastel header, a left column of rounded cards (spectrum, method, test spectrum)
with pinned Run buttons, and on the right one candidate as colour-coded residue chips,
the spectrum graph and the results tabs.  Drawing helpers live in ``ui_kit``.
"""
import json
import time
import queue
import re
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from .dp_core import print_backtrack, solve_clean
from .dp_scored import default_score, intensity_score, short_edge_score, solve_scored
from .graph import build_graph
from .ml.inference import predict_confidence, predict_real_pilot_score
from .simulator import simulate_spectrum
from .gui_bridge import spectrum_from_fields, replay_table, predecessor_lines, evaluation_summary
from .ui_kit import Card, Kit, Tile, apply_theme, mix

DATA = Path(__file__).parent / "data"
SCORES = {"Default": default_score, "Short edges": short_edge_score, "Intensity": intensity_score}
COLORS = {
    "background": "#E9EFF9", "header_top": "#D6E2F7", "white": "#FFFFFF", "field": "#F3F6FC",
    "navy": "#0F172A", "text": "#1E293B", "muted": "#64748B", "border": "#E1E8F4", "shadow": "#1E3A8A",
    "blue": "#2F6BFF", "blue_ink": "#2447B8", "soft_blue": "#EAF0FD",
    "coral": "#FF7F63", "coral_ink": "#D6492B", "coral_soft": "#FFEDE8",
    "button": "#EE5A3C", "button_hover": "#DF4A2C", "button_press": "#C93F23",
    "path": "#FF7F63", "active": "#2F6BFF", "highlight": "#FFEDE8",
}
# Residue chip colours (fill, ink) by chemical class.
RESIDUE_CLASSES = {
    "nonpolar": ("#E3ECFF", "#2447B8", "AVILMFWP"),
    "polar": ("#DDF4E8", "#12683F", "STNQCYG"),
    "basic": ("#FFE6DE", "#B3391D", "KRH"),
    "acidic": ("#F1E5FF", "#6B2DB3", "DE"),
}
NEUTRAL_CHIP = ("#EEF1F6", "#475569")


def residue_colors(letter):
    for fill, ink, letters in RESIDUE_CLASSES.values():
        if letter.upper() in letters:
            return fill, ink
    return NEUTRAL_CHIP


def run_gui():
    try:  # sharp text on high-DPI Windows screens
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError, ImportError):
        pass
    root = tk.Tk()
    root.title("Peptide sequencing")
    C = COLORS
    kit = Kit(root, C)
    S, F = kit.S, kit.font
    root.geometry(f"{min(S(1360), root.winfo_screenwidth() - 60)}x{min(S(900), root.winfo_screenheight() - 90)}")
    root.minsize(S(1040), S(740))
    root.configure(background=C["background"])
    apply_theme(kit)

    # ------------------------------------------------------------------ header
    header = tk.Canvas(root, height=S(92), background=C["background"], highlightthickness=0)
    header.pack(fill="x")

    def draw_header(_event=None):
        header.delete("all")
        w, h = header.winfo_width(), header.winfo_height()
        for y in range(h):
            header.create_line(0, y, w, y, fill=mix(C["header_top"], C["background"], y / max(h - 1, 1)))
        size, x0, y0 = S(46), S(22), S(22)
        logo = kit.rounded(size, size, S(13), C["button"], mix(C["header_top"], C["background"], .25))
        header.create_image(x0, y0, image=logo, anchor="nw")
        g = lambda a, b: (x0 + size * a, y0 + size * b)
        points = [g(.24, .64), g(.40, .34), g(.60, .62), g(.77, .30)]
        header.create_line(*[v for p in points for v in p], fill="white", width=S(3), capstyle="round",
                           joinstyle="round")
        for px, py in points:
            header.create_oval(px - S(4), py - S(4), px + S(4), py + S(4), fill="white", outline=C["button"], width=S(2))
        header.create_text(x0 + size + S(16), y0 + S(9), anchor="w", text="Peptide sequencing",
                           font=F(20, "bold"), fill=C["navy"])
        header.create_text(x0 + size + S(16), y0 + S(38), anchor="w",
                           text="De novo sequencing with dynamic programming. Pick a spectrum, pick a method, "
                                "inspect the candidate paths.", font=F(10), fill=C["muted"])

    header.bind("<Configure>", draw_header)

    # --------------------------------------------------------------- variables
    cases = sorted(p.name for p in DATA.glob("*.json")
                   if p.name not in ("real_pilot.json", "real_metadata.json"))
    default_case = "demo_clean.json" if "demo_clean.json" in cases else (cases[0] if cases else "")
    case_var = tk.StringVar(value=default_case)
    w_var = tk.StringVar(value="307.0732")
    intensities_var = tk.StringVar(value="")
    orientation_var = tk.StringVar(value="alternating")
    error_var = tk.StringVar(value="0")
    seed_var = tk.StringVar(value="252")
    ai_status = tk.StringVar(value="AI: run scored DP to inspect model availability.")
    peaks_var = tk.StringVar(value="72.0371,175.0463")
    delta_var = tk.StringVar(value="0.1")
    algo = tk.StringVar(value="clean")
    score_name = tk.StringVar(value="Default")
    model_var = tk.StringVar(value="physical")
    confidence_model = tk.StringVar(value="Synthetic (default)")
    peptide = tk.StringVar(value="ACD")
    missing_var = tk.StringVar(value="0")
    noise_var = tk.StringVar(value="0")
    alternatives_var = tk.BooleanVar(value=False)
    status = tk.StringVar(value="Ready. Load an example or enter your own spectrum.")
    tab_var = tk.StringVar(value="candidates")

    # ---------------------------------------------------------------- widgets
    def label(parent, text, style="Field.TLabel", **kw):
        return ttk.Label(parent, text=text, style=style, **kw)

    def entry(parent, var, **kw):
        return ttk.Entry(parent, textvariable=var, style="Field.TEntry", font=F(10), **kw)

    def combo(parent, var, values, **kw):
        box = ttk.Combobox(parent, textvariable=var, values=values, state="readonly",
                           style="Field.TCombobox", font=F(10), cursor="hand2", **kw)
        box.bind("<<ComboboxSelected>>", lambda _e: box.selection_clear())
        return box

    def button(parent, text, command, style="Secondary.TButton"):
        return ttk.Button(parent, text=text, command=command, style=style, cursor="hand2")

    def title_row(parent, number, text, note=None):
        row = ttk.Frame(parent, style="Card.TFrame")
        if number:
            d = S(26)
            badge = tk.Canvas(row, width=d, height=d, background=C["white"], highlightthickness=0)
            badge.create_image(0, 0, image=kit.circle(d, C["coral_soft"], C["white"]), anchor="nw")
            badge.create_text(d / 2, d / 2, text=number, font=F(10, "bold"), fill=C["coral_ink"])
            badge.pack(side="left", padx=(0, S(10)))
        ttk.Label(row, text=text, style="CardTitle.TLabel").pack(side="left")
        if note:
            ttk.Label(row, text=note, style="Sub.TLabel").pack(side="left", padx=(S(10), 0), pady=(S(2), 0))
        return row

    # ---------------------------------------------------------------- layout
    status_bar = ttk.Frame(root)
    status_bar.pack(fill="x", side="bottom")
    tk.Frame(status_bar, height=1, background=C["border"]).pack(fill="x")
    ttk.Label(status_bar, textvariable=status, style="Status.TLabel", anchor="w").pack(fill="x")

    body = ttk.Frame(root, padding=(S(12), S(2), S(20), S(6)))
    body.pack(fill="both", expand=True)
    sidebar_shell = ttk.Frame(body, width=S(380))
    sidebar_shell.pack(side="left", fill="y", padx=(0, S(4)))
    sidebar_shell.pack_propagate(False)
    main_area = ttk.Frame(body)
    main_area.pack(side="left", fill="both", expand=True)

    # pinned actions (bottom of the left column)
    actions = Card(sidebar_shell, kit, fit=True, pad=12)
    actions.pack(side="bottom", fill="x")
    run_button = button(actions.body, "Run", lambda: run_solver(), "Primary.TButton")
    run_button.pack(fill="x")
    button(actions.body, "Run all examples", lambda: run_all()).pack(fill="x", pady=(S(8), 0))

    side_canvas = tk.Canvas(sidebar_shell, background=C["background"], highlightthickness=0)
    side_scroll = ttk.Scrollbar(sidebar_shell, orient="vertical", command=side_canvas.yview,
                                style="Page.Vertical.TScrollbar")
    side_canvas.configure(yscrollcommand=side_scroll.set)
    side_scroll.pack(side="right", fill="y")
    side_canvas.pack(side="left", fill="both", expand=True)
    sidebar = ttk.Frame(side_canvas)
    sidebar_window = side_canvas.create_window((0, 0), window=sidebar, anchor="nw")

    def update_sidebar(_event=None):
        side_canvas.configure(scrollregion=side_canvas.bbox("all"))
        side_canvas.itemconfigure(sidebar_window, width=side_canvas.winfo_width())

    sidebar.bind("<Configure>", update_sidebar)
    side_canvas.bind("<Configure>", update_sidebar)

    def wheel(event):
        if side_canvas.bbox("all") and side_canvas.bbox("all")[3] > side_canvas.winfo_height():
            side_canvas.yview_scroll(-1 if (event.num == 4 or event.delta > 0) else 1, "units")

    def bind_wheel(_event):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            side_canvas.bind_all(seq, wheel)

    def unbind_wheel(_event):
        for seq in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            side_canvas.unbind_all(seq)

    side_canvas.bind("<Enter>", bind_wheel)
    side_canvas.bind("<Leave>", unbind_wheel)

    hint_wrap = S(300)

    # 1. Spectrum
    spectrum_card = Card(sidebar, kit)
    spectrum_card.pack(fill="x")
    box = spectrum_card.body
    box.columnconfigure(0, weight=1)
    title_row(box, "1", "Spectrum").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, S(12)))
    label(box, "Example spectrum").grid(row=1, column=0, columnspan=2, sticky="w")
    combo(box, case_var, cases).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(S(4), S(8)))
    button(box, "Load sample", lambda: load_sample()).grid(row=3, column=0, sticky="ew", padx=(0, S(4)))
    button(box, "Open JSON...", lambda: choose_file()).grid(row=3, column=1, sticky="ew", padx=(S(4), 0))
    box.columnconfigure(1, weight=1)
    label(box, "Precursor mass W").grid(row=4, column=0, columnspan=2, sticky="w", pady=(S(14), 0))
    entry(box, w_var).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(S(4), S(8)))
    label(box, "Fragment masses (comma separated)").grid(row=6, column=0, columnspan=2, sticky="w")
    entry(box, peaks_var).grid(row=7, column=0, columnspan=2, sticky="ew", pady=(S(4), S(6)))
    label(box, "W is the precursor mass. Peaks are measured fragments.", "Hint.TLabel",
          wraplength=hint_wrap).grid(row=8, column=0, columnspan=2, sticky="w")

    label(box, "Intensities (optional; one per fragment)").grid(row=9, column=0, columnspan=2, sticky="w", pady=(S(8), 0))
    entry(box, intensities_var).grid(row=10, column=0, columnspan=2, sticky="ew", pady=(S(4), 0))

    # 2. Method
    method_card = Card(sidebar, kit)
    method_card.pack(fill="x", pady=(S(2), 0))
    box = method_card.body
    box.columnconfigure(0, weight=1)
    title_row(box, "2", "Method").grid(row=0, column=0, sticky="w", pady=(0, S(12)))
    label(box, "Algorithm").grid(row=1, column=0, sticky="w")
    combo(box, algo, ("clean", "scored")).grid(row=2, column=0, sticky="ew", pady=(S(4), S(4)))
    label(box, "Clean: feasible paths. Scored: one best graph path.", "Hint.TLabel",
          wraplength=hint_wrap).grid(row=3, column=0, sticky="w")
    label(box, "Tolerance delta").grid(row=4, column=0, sticky="w", pady=(S(12), 0))
    entry(box, delta_var).grid(row=5, column=0, sticky="ew", pady=(S(4), S(0)))
    label(box, "Mass convention").grid(row=6, column=0, sticky="w", pady=(S(12), 0))
    combo(box, model_var, ("physical", "approximate")).grid(row=7, column=0, sticky="ew", pady=(S(4), 0))
    label(box, "Path score").grid(row=8, column=0, sticky="w", pady=(S(12), 0))
    combo(box, score_name, list(SCORES)).grid(row=9, column=0, sticky="ew", pady=(S(4), 0))
    label(box, "Candidate-set estimate").grid(row=10, column=0, sticky="w", pady=(S(12), 0))
    combo(box, confidence_model, ("Synthetic (default)", "Real pilot (experimental)")).grid(
        row=11, column=0, sticky="ew", pady=(S(4), S(4)))
    label(box, "This estimate is not sequencing accuracy.", "Hint.TLabel",
          wraplength=hint_wrap).grid(row=12, column=0, sticky="w")

    # Test spectrum
    sim_card = Card(sidebar, kit)
    sim_card.pack(fill="x", pady=(S(2), S(4)))
    box = sim_card.body
    box.columnconfigure(0, weight=1)
    box.columnconfigure(1, weight=1)
    title_row(box, None, "Test spectrum", "optional").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, S(12)))
    label(box, "Peptide").grid(row=1, column=0, columnspan=2, sticky="w")
    entry(box, peptide).grid(row=2, column=0, columnspan=2, sticky="ew", pady=(S(4), S(8)))
    label(box, "Missing peaks").grid(row=3, column=0, sticky="w")
    label(box, "Extra noise peaks").grid(row=3, column=1, sticky="w", padx=(S(8), 0))
    entry(box, missing_var, width=6).grid(row=4, column=0, sticky="ew", pady=(S(4), S(10)))
    entry(box, noise_var, width=6).grid(row=4, column=1, sticky="ew", pady=(S(4), S(10)), padx=(S(8), 0))
    button(box, "Simulate", lambda: simulate()).grid(row=5, column=0, columnspan=2, sticky="ew")

    for row, title, var in ((6, "Orientation", orientation_var), (8, "Mass error (0-0.1 Da)", error_var), (10, "Seed", seed_var)):
        label(box, title).grid(row=row, column=0, columnspan=2, sticky="w", pady=(S(8), 0))
        widget = combo(box, var, ("alternating", "prefix", "suffix")) if row == 6 else entry(box, var)
        widget.grid(row=row+1, column=0, columnspan=2, sticky="ew")

    # -------------------------------------------------- right: displayed candidate
    summary_card = Card(main_area, kit)
    summary_card.pack(fill="x")
    sbox = summary_card.body
    sbox.columnconfigure(1, weight=1)
    ttk.Label(sbox, text="Displayed candidate", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
    summary_sub = ttk.Label(sbox, text="Run a spectrum to see the result.", style="Sub.TLabel")
    summary_sub.grid(row=0, column=1, sticky="w", padx=(S(12), 0), pady=(S(2), 0))
    legend = tk.Canvas(sbox, height=S(18), width=S(300), background=C["white"], highlightthickness=0)
    legend.grid(row=0, column=2, sticky="e")
    x = S(4)
    for name, (fill, ink, _letters) in RESIDUE_CLASSES.items():
        legend.create_image(x, S(4), image=kit.circle(S(10), ink, C["white"]), anchor="nw")
        item = legend.create_text(x + S(16), S(9), anchor="w", text=name, font=F(9), fill=C["muted"])
        x = legend.bbox(item)[2] + S(14)
    legend.configure(width=x)
    chips = tk.Canvas(sbox, height=S(46), background=C["white"], highlightthickness=0)
    chips.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(S(10), S(10)))
    tile_row = ttk.Frame(sbox, style="Card.TFrame")
    tile_row.grid(row=2, column=0, columnspan=3, sticky="ew")
    tiles = {}
    for i, (key, text) in enumerate((("count", "Candidates"), ("score", "Path score"), ("model", "Model estimate"))):
        tile_row.columnconfigure(i, weight=1, uniform="tiles")
        tiles[key] = Tile(tile_row, kit, text)
        tiles[key].grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else S(5), 0 if i == 2 else S(5)))

    ttk.Label(sbox, textvariable=ai_status, style="Hint.TLabel", wraplength=S(780)).grid(
        row=3, column=0, columnspan=3, sticky="w", pady=(S(6), 0))

    def draw_chips(_event=None):
        chips.delete("all")
        seq = state.get("top")
        w, h = chips.winfo_width(), chips.winfo_height()
        if not seq:
            chips.create_text(2, h / 2, anchor="w", font=F(10), fill=C["muted"],
                              text=state.get("top_note", "One returned candidate appears here; no biological ranking."))
            return
        n = len(seq)
        size = int(max(S(16), min(S(44), (w - 2) / (n * 1.14))))
        gap = max(2, int(size * .14))
        font = F(max(8, int(size * .46)), "bold", px=True)
        for i, letter in enumerate(seq):
            fill, ink = residue_colors(letter)
            x0 = 1 + i * (size + gap)
            chips.create_image(x0, (h - size) / 2, image=kit.chip(size, fill, mix(fill, ink, .25), C["white"]),
                               anchor="nw")
            chips.create_text(x0 + size / 2, h / 2, text=letter.upper(), font=font, fill=ink)

    chips.bind("<Configure>", draw_chips)

    # ------------------------------------------------------ right: graph card
    graph_card = Card(main_area, kit)
    graph_card.pack(fill="x", pady=(S(2), 0))
    gbox = graph_card.body
    gbox.columnconfigure(0, weight=1)
    ttk.Label(gbox, text="Spectrum graph", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w")
    ttk.Checkbutton(gbox, text="  Show alternative links", variable=alternatives_var, style="Switch.TCheckbutton",
                    cursor="hand2", command=lambda: redraw_graph()).grid(row=0, column=1, sticky="e")
    graph_canvas = tk.Canvas(gbox, background=C["white"], height=S(168), highlightthickness=0)
    graph_canvas.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(S(6), 0))

    # ----------------------------------------------------- right: results tabs
    results_card = Card(main_area, kit, fit=False)
    results_card.pack(fill="both", expand=True, pady=(S(2), 0))
    rbox = results_card.body
    rbox.rowconfigure(1, weight=1)
    rbox.columnconfigure(0, weight=1)
    tab_bar = ttk.Frame(rbox, style="Card.TFrame")
    tab_bar.grid(row=0, column=0, sticky="w", pady=(0, S(8)))
    panes = ttk.Frame(rbox, style="Card.TFrame")
    panes.grid(row=1, column=0, sticky="nsew")
    panes.rowconfigure(0, weight=1)
    panes.columnconfigure(0, weight=1)
    tab_frames = {}
    for key, text in (("candidates", "Candidates"), ("table", "DP table"), ("log", "Step-by-step"), ("ai", "AI results")):
        ttk.Radiobutton(tab_bar, text=text, value=key, variable=tab_var, style="Seg.TRadiobutton",
                        cursor="hand2", command=lambda: tab_frames[tab_var.get()].tkraise()).pack(
            side="left", padx=(0, S(4)))
        frame = ttk.Frame(panes, style="Card.TFrame")
        frame.grid(row=0, column=0, sticky="nsew")
        tab_frames[key] = frame
    summary_tab, table_tab, log_tab = tab_frames["candidates"], tab_frames["table"], tab_frames["log"]
    summary_tab.tkraise()

    def auto_hide(bar, widget, **pack):
        """Scrollbar callback that hides the bar while everything fits."""
        def callback(first, last):
            bar.set(first, last)
            if float(first) <= 0 and float(last) >= 1:
                bar.pack_forget()
            elif not bar.winfo_ismapped():
                bar.pack(before=widget, **pack)
        return callback

    def text_widget(parent, mono=False, wrap="word", size=10):
        return tk.Text(parent, wrap=wrap, font=F(size, mono=mono), padx=S(4), pady=S(4), background=C["white"],
                       foreground=C["text"], insertbackground=C["navy"], selectbackground=C["coral_soft"],
                       selectforeground=C["navy"], relief="flat", highlightthickness=0, borderwidth=0)

    output = text_widget(summary_tab)
    output.tag_configure("section", font=F(10, "bold"), foreground=C["navy"], spacing1=S(6))
    output.tag_configure("primary", font=F(16, "bold"), foreground=C["coral_ink"], spacing1=S(3), spacing3=S(3))
    output.tag_configure("candidate", font=F(12, "bold"), foreground=C["text"], spacing1=S(2))
    output.tag_configure("confidence", foreground=C["muted"], background=C["field"], lmargin1=S(8),
                         lmargin2=S(8), rmargin=S(8), spacing1=S(5), spacing3=S(5))
    out_scroll = ttk.Scrollbar(summary_tab, orient="vertical", command=output.yview, style="Slim.Vertical.TScrollbar")
    output.pack(side="left", fill="both", expand=True)
    output.configure(yscrollcommand=auto_hide(out_scroll, output, side="right", fill="y"))

    ai_output = text_widget(tab_frames["ai"])
    ai_scroll = ttk.Scrollbar(tab_frames["ai"], command=ai_output.yview, style="Slim.Vertical.TScrollbar")
    ai_scroll.pack(side="right", fill="y")
    ai_output.pack(fill="both", expand=True)
    ai_output.configure(yscrollcommand=ai_scroll.set)
    ai_output.insert("end", ai_status.get())

    table_text = text_widget(table_tab, mono=True, wrap="none")
    table_y = ttk.Scrollbar(table_tab, orient="vertical", command=table_text.yview, style="Slim.Vertical.TScrollbar")
    table_x = ttk.Scrollbar(table_tab, orient="horizontal", command=table_text.xview,
                            style="Slim.Horizontal.TScrollbar")
    table_text.pack(side="left", fill="both", expand=True)
    table_text.configure(yscrollcommand=auto_hide(table_y, table_text, side="right", fill="y"),
                         xscrollcommand=auto_hide(table_x, table_text, side="bottom", fill="x"))
    table_text.tag_configure("head", foreground=C["muted"])
    table_text.tag_configure("dim", foreground="#B4BFD3")

    step_controls = ttk.Frame(log_tab, style="Card.TFrame")
    step_controls.pack(fill="x", side="bottom", pady=(S(8), 0))
    button(step_controls, "Previous step", lambda: replay(-1)).pack(side="left")
    button(step_controls, "Next step", lambda: replay(1)).pack(side="left", padx=S(6))
    button(step_controls, "Play", lambda: play()).pack(side="left")
    button(step_controls, "Pause", lambda: pause()).pack(side="left", padx=S(6))
    button(step_controls, "Reset", lambda: reset()).pack(side="left")
    log = text_widget(log_tab, mono=True, size=9)
    log_scroll = ttk.Scrollbar(log_tab, orient="vertical", command=log.yview, style="Slim.Vertical.TScrollbar")
    log.pack(side="left", fill="both", expand=True)
    log.configure(yscrollcommand=auto_hide(log_scroll, log, side="right", fill="y"))
    log.tag_configure("current", background=C["coral_soft"], foreground=C["navy"])

    state = {"spectrum": None, "result": None, "graph": None, "steps": [], "step": 0,
             "cells": {}, "busy": False, "timer": None, "algorithm": "clean", "top": "", "top_note": None, "runtime": 0, "display_table": None}

    def set_busy(busy):
        """Use a captured input snapshot and prevent overlapping solver jobs."""
        state["busy"] = busy
        run_button.state(["disabled"] if busy else ["!disabled"])

    # ---------------------------------------------------------------- logic
    def _populate(data):
        build_graph(data, float(delta_var.get()))
        model_var.set(data.get("mass_model", "approximate"))
        w_var.set(str(data["W"]))
        peaks_var.set(",".join(map(str, data["peaks"])))
        intensities_var.set(",".join(map(str, data.get("intensities", []))))
        state["spectrum"] = data
        status.set(f"Loaded {len(data['peaks'])} observed peaks.")

    def load_sample():
        if state["busy"]:
            return
        try:
            _populate(json.loads((DATA / case_var.get()).read_text(encoding="utf-8")))
        except Exception as exc:
            messagebox.showerror("Could not load sample", str(exc))

    def choose_file():
        if state["busy"]:
            return
        name = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if name:
            try:
                _populate(json.loads(Path(name).read_text(encoding="utf-8")))
            except Exception as exc:
                messagebox.showerror("Could not load file", str(exc))

    def simulate():
        if state["busy"]:
            return
        try:
            data = simulate_spectrum(peptide.get().strip().upper(), missing_count=int(missing_var.get()),
                                     noise_peaks=int(noise_var.get()), seed=int(seed_var.get()),
                                     orientation=orientation_var.get(), measurement_error=float(error_var.get()),
                                     mass_model=model_var.get())
            _populate(data)
            status.set(f"Test spectrum made from {data['truth']}; {len(data['peaks'])} peaks observed.")
        except Exception as exc:
            messagebox.showerror("Could not simulate", str(exc))

    def get_spectrum():
        return spectrum_from_fields(w_var.get(), peaks_var.get(), intensities_var.get(),
                                    model_var.get(), state["spectrum"])

    def pause():
        if state["timer"] is not None:
            root.after_cancel(state["timer"])
            state["timer"] = None

    def run_solver():
        if state["busy"]:
            return
        try:
            data = get_spectrum()
            delta = float(delta_var.get())
            selected_model = confidence_model.get()
            selected = algo.get()
            score_fn = SCORES[score_name.get()]
            if state["timer"] is not None:
                root.after_cancel(state["timer"])
                state["timer"] = None
            set_busy(True)
            status.set("Solving spectrum...")
            messages = queue.Queue()

            def worker():
                try:
                    started = time.perf_counter()
                    result = solve_clean(data, delta) if selected == "clean" else solve_scored(data, delta, score_fn)
                    confidence = None
                    if selected == "scored":
                        predictor = predict_real_pilot_score if selected_model == "Real pilot (experimental)" else predict_confidence
                        try:
                            confidence = predictor(data, result, delta)
                            confidence['evaluation_text'] = evaluation_summary(selected_model == "Real pilot (experimental)")
                        except Exception as exc:
                            confidence = {"available": False, "message": "Model inference failed: " + str(exc)}
                    messages.put((True, (result, confidence, time.perf_counter() - started)))
                except Exception as exc:
                    messages.put((False, exc))

            def poll():
                try:
                    ok, value = messages.get_nowait()
                except queue.Empty:
                    root.after(40, poll)
                    return
                set_busy(False)
                if not ok:
                    status.set("Solve failed; previous result retained.")
                    messagebox.showerror("Could not solve spectrum", str(value))
                    return
                value, confidence, elapsed = value
                state["runtime"] = elapsed
                graph = value["graph"]
                state.update(spectrum=data, result=value, graph=graph, steps=value["steps"], step=0,
                             algorithm=selected)
                _show_result(selected, value, graph)
                if selected == "scored":
                    estimate, tile_label = "n/a", "Model estimate"
                    if selected_model == "Real pilot (experimental)":
                        tile_label = "Pilot score (experimental)"
                        if confidence["available"]:
                            estimate = f"{confidence['score']:.1%}"
                            notice = f"Experimental real-pilot model score: {confidence['score']:.1%}\n"
                            if confidence["in_sample"]:
                                notice += "This scan was used for training; this score is in-sample.\n"
                            notice += "Not validated confidence; CV did not beat prevalence.\n"
                            notice += f"Model: {confidence['model']} {confidence['version']}\nDomain: Casanovo experimental pilot\n"
                            notice += (f"Training examples: {confidence['training_rows']}; positive peptide groups: "
                                       f"{confidence['positive_groups']}\n")
                            if confidence["cv_brier"] is not None:
                                notice += (f"Grouped CV Brier: {confidence['cv_brier']:.3f}; prevalence baseline: "
                                           f"{confidence['prevalence_brier']:.3f}\n")
                            notice += confidence["message"] + "\n\n"
                        else:
                            notice = "Real-pilot model: " + confidence["message"] + "\n\n"
                    else:
                        if confidence["available"]:
                            estimate = f"{confidence['confidence']:.1%}"
                            notice = (f"Synthetic candidate-set confidence: {confidence['confidence']:.1%}\n"
                                      f"Model: {confidence['model']} {confidence['version']}\n"
                                      f"{confidence['scope']}\n\n")
                        else:
                            notice = "ML: " + confidence["message"] + "\n\n"
                    tiles["model"].set(estimate, label=tile_label)
                    ai_status.set((("AI: experimental, in-sample training scan; CV worse than prevalence. See AI results."
                                    if confidence.get("in_sample") else
                                    "AI: experimental pilot score; CV worse than prevalence. See AI results.")
                                   if selected_model == "Real pilot (experimental)" else
                                   "AI: synthetic candidate-set estimate; open AI results for scope.")
                                  if confidence["available"] else "AI unavailable: " + confidence["message"])
                    ai_output.delete("1.0", "end")
                    ai_output.insert("end", "AI RESULTS — " + selected_model + "\n\n" + notice + confidence.get('evaluation_text', '') + "\n" +
                        "DP supplies the candidates. This model does not rank individual sequences.\n"
                        "Training annotations are not inference features. No generalization to real spectra is established.")
                    output.insert("end", "\nModel estimate\n", "section")
                    output.insert("end", notice, "confidence")
                    output.see("1.0")

            threading.Thread(target=worker, daemon=True).start()
            root.after(40, poll)
        except Exception as exc:
            set_busy(False)
            messagebox.showerror("Could not solve spectrum", str(exc))

    def render_table(table):
        table_text.delete("1.0", "end")
        state["cells"] = {}
        table_text.tag_configure("active", background=C["highlight"], foreground=C["navy"])
        table_text.insert("end", "     " + " ".join(f"{j:>5}" for j in range(len(table))) + "\n", "head")
        for i, row in enumerate(table):
            table_text.insert("end", f"{i:>3}  ", "head")
            for j, value in enumerate(row):
                start = table_text.index("end-1c")
                table_text.insert("end", f"{value:5.2f}" if isinstance(value, float) else f"{value:5}")
                end = table_text.index("end-1c")
                if isinstance(value, float) and value == float("-inf"):
                    table_text.tag_add("dim", start, end)
                state["cells"][(i, j)] = (start, end)
                table_text.insert("end", " ")
            table_text.insert("end", "\n")

    def _show_result(selected, result, graph):
        table = result["M"] if selected == "clean" else result["Q"]
        state["display_table"] = [row[:] for row in table]
        render_table(table)
        output.delete("1.0", "end")
        output.insert("end", "SEQUENCING RESULT\n", "section")
        output.insert("end", f"{selected.title()} algorithm\n\n")
        output.insert("end", "Candidate sequences\n", "section")
        if result["sequences"]:
            for index, sequence in enumerate(result["sequences"], start=1):
                output.insert("end", f"{index}. {sequence}\n", "primary" if index == 1 else "candidate")
        else:
            output.insert("end", "No candidate sequence found.\n", "candidate")
        path_score = result.get("score")
        score_text = f"{path_score:.2f}" if isinstance(path_score, (int, float)) else "n/a"
        truncated = "yes" if result.get("truncated", False) else "no"
        output.insert("end", f"\nPath score: {score_text}\nRuntime (solve + optional inference): {state['runtime']:.3f} s\n")
        output.insert("end", "Candidate order is not a biological ranking. I/L and multi-residue edge labels may be ambiguous.\n")
        output.insert("end", "One graph path is shown; its edge labels may expand to several sequences.\n")
        output.insert("end", f"Candidates returned: {len(result['sequences'])}; output truncated: {truncated}\n")
        output.insert("end", "\nThe graph shows one candidate path. Open DP table or Step-by-step to inspect the calculation.\n",
                      "confidence")
        log.delete("1.0", "end")
        log.insert("end", "\n".join(result["steps"]) + "\n\nBacktracking:\n")
        if selected == "clean":
            log.insert("end", "\n".join(print_backtrack(graph, result["paths"])) or "No path")
        else:
            log.insert("end", "Path: " + " -> ".join(graph.names[n] for n in result["path"])
                       if result["path"] else "No path")
        log.insert("end", "\n\nRecorded predecessor witnesses:\n" + "\n".join(predecessor_lines(result, selected)))
        ai_status.set("AI unavailable: clean DP; choose scored to inspect candidate-set estimates.")
        ai_output.delete("1.0", "end")
        ai_output.insert("end", ai_status.get())
        # summary card
        count = len(result["sequences"])
        state["top"] = result["sequences"][0] if count else ""
        state["top_note"] = None if count else "No candidate sequence found for this spectrum."
        summary_sub.configure(text=f"{selected.title()} algorithm, {count} candidate{'' if count == 1 else 's'}"
                                   f"{', output truncated' if truncated == 'yes' else ''}")
        tiles["count"].set(str(count))
        tiles["score"].set(score_text)
        tiles["model"].set("n/a", label="Model estimate")
        draw_chips()
        redraw_graph()
        status.set("Done. Choose a results tab to inspect the answer and how it was found.")

    def _draw_graph(graph, path, active_edge=None):
        graph_canvas.delete("all")
        width = max(graph_canvas.winfo_width(), 360)
        height = max(graph_canvas.winfo_height(), S(100))
        y = height - S(44)  # labels sit below the baseline, arcs above
        left, right = S(34), width - S(34)
        lo, hi = min(graph.coords), max(graph.coords)
        span = max(hi - lo, 1)

        def xpos(node):
            return left + (graph.coords[node] - lo) / span * (right - left)

        graph_canvas.create_line(left - S(10), y, right + S(10), y, fill="#D3DCEC", width=S(2), capstyle="round")
        path_edges = set(zip(path, path[1:]))
        arcs = []
        for a, b in graph.edges():
            selected, active = (a, b) in path_edges, (a, b) == active_edge
            if selected or active or alternatives_var.get():
                arcs.append((selected or active, active, a, b))
        for _on, active, a, b in sorted(arcs, key=lambda t: (t[0], t[1])):  # selected arcs drawn on top
            selected = (a, b) in path_edges
            xa, xb = xpos(a), xpos(b)
            color = C["active"] if active else (C["path"] if selected else "#D3DCEC")
            arc_height = min(y - S(14), S(14) + (xb - xa) * .17)
            graph_canvas.create_arc(xa, y - arc_height, xb, y + arc_height, start=0, extent=180, style="arc",
                                    outline=color, width=S(3) if selected or active else S(1))
            if (selected or active) and xb - xa > S(34):
                labels = graph.edge_labels(a, b)
                text = "/".join(labels[:2]) + ("/+" if len(labels) > 2 else "")
                cx, cy = (xa + xb) / 2, y - arc_height
                item = graph_canvas.create_text(cx, cy, text=text, font=F(9, "bold"), fill=color)
                x0, y0, x1, y1 = graph_canvas.bbox(item)
                pw, ph = int(x1 - x0 + S(12)), int(y1 - y0 + S(2))
                pill = kit.rounded(pw, ph, ph // 2, C["white"], C["white"], color, 1.5)
                graph_canvas.create_image(cx, cy, image=pill, anchor="center")
                graph_canvas.tag_raise(item)
        visible_nodes = set(path)
        if active_edge:
            visible_nodes.update(active_edge)
        last_label = -10 ** 6
        for i in sorted(range(len(graph.nodes)), key=xpos):
            coord, name = graph.nodes[i][0], graph.nodes[i][1]
            on_path = i in visible_nodes
            if not on_path and not alternatives_var.get():
                continue
            x = xpos(i)
            r = S(6) if on_path else S(4)
            graph_canvas.create_oval(x - r, y - r, x + r, y + r, fill=C["navy"] if on_path else "#B4BFD3",
                                     outline=C["white"], width=S(2))
            if on_path or x - last_label > S(40):  # crowded alternative nodes stay unlabeled
                graph_canvas.create_text(x, y + S(18), text=name, font=F(9, "bold"),
                                         fill=C["text"] if on_path else C["muted"])
                graph_canvas.create_text(x, y + S(32), text=f"{coord:.1f}", font=F(8), fill=C["muted"])
                last_label = x

    def redraw_graph():
        graph = state["graph"]
        if graph is None:
            graph_canvas.delete("all")
            graph_canvas.create_text(S(4), graph_canvas.winfo_height() / 2, anchor="w",
                                     text="Run a spectrum to see fragment masses and the selected path.",
                                     font=F(10), fill=C["muted"])
            return
        result = state["result"]
        path = result.get("paths", [result.get("path", [])])[0] if result.get("paths") else result.get("path", [])
        _draw_graph(graph, path)

    def replay(offset):
        if state["result"] is None or not state["steps"]:
            return
        pause()
        state["step"] = max(0, min(len(state["steps"]) - 1, state["step"] + offset))
        state["display_table"] = replay_table(state["result"], state["algorithm"], state["step"])
        render_table(state["display_table"])
        line = state["steps"][state["step"]]
        log.tag_remove("current", "1.0", "end")
        log.tag_add("current", f"{state['step'] + 1}.0", f"{state['step'] + 1}.end+1c")
        log.see(f"{state['step'] + 1}.0")
        status.set(f"Step {state['step']+1}/{len(state['steps'])}: {line} (Q replay uses 3-decimal solver logs)")
        for start, end in state["cells"].values():
            table_text.tag_remove("active", start, end)
        match = re.search(r"(?:M|Q)\((\d+),\s*(\d+)\)", line)
        if match:
            cell = tuple(map(int, match.groups()))
            if cell in state["cells"]:
                table_text.tag_add("active", *state["cells"][cell])
        redraw_graph()
        edge = re.search(r"([xy]\d+)\s*->\s*([xy]\d+)", line)
        graph = state["graph"]
        if edge and edge.group(1) in graph.lookup and edge.group(2) in graph.lookup:
            active = (graph.lookup[edge.group(1)], graph.lookup[edge.group(2)])
            path = state["result"].get("path", [])
            if not path and state["result"].get("paths"):
                path = state["result"]["paths"][0]
            _draw_graph(graph, path, active)

    def reset():
        state["step"] = 0
        replay(0)

    def play():
        pause()
        if state["step"] < len(state["steps"]) - 1:
            replay(1)
            state["timer"] = root.after(450, play)
        else:
            state["timer"] = None

    def run_all():
        if state["busy"]:
            return
        try:
            delta, selected, scorer = float(delta_var.get()), algo.get(), SCORES[score_name.get()]
        except Exception as exc:
            messagebox.showerror("Could not run all cases", str(exc))
            return
        pause()
        set_busy(True)
        status.set("Checking bundled examples...")
        messages = queue.Queue()
        def worker():
            try:
                rows = []
                for case in cases:
                    data = json.loads((DATA / case).read_text(encoding="utf-8"))
                    result = solve_clean(data, delta) if selected == "clean" else solve_scored(data, delta, scorer)
                    truth = data.get("truth", "")
                    found = any(s.replace("I", "L") == truth.replace("I", "L") for s in result["sequences"]) if truth else None
                    rows.append(f"{case} | reference: {truth or '-'} | recovered (I/L normalized): {found} | "
                                f"candidates: {len(result['sequences'])} | truncated: {result['truncated']}\n"
                                + ", ".join(result["sequences"]))
                messages.put((True, "\n\n".join(rows)))
            except Exception as exc:
                messages.put((False, exc))
        def poll():
            try:
                ok, value = messages.get_nowait()
            except queue.Empty:
                root.after(40, poll)
                return
            set_busy(False)
            if not ok:
                status.set("Sample check failed.")
                messagebox.showerror("Could not run all cases", str(value))
                return
            output.delete("1.0", "end")
            output.insert("end", "Bundled reference checks — demonstration, not model accuracy\n\n" + value)
            tab_var.set("candidates")
            summary_tab.tkraise()
            status.set("Finished bundled checks. Graph/table retain the last individual solve.")
        threading.Thread(target=worker, daemon=True).start()
        root.after(40, poll)

    graph_canvas.bind("<Configure>", lambda _event: redraw_graph())

    def adapt(event):
        """Keep small windows usable: shorter graph, and no legend when the summary is narrow."""
        if event.widget is root:
            wanted = S(168) if root.winfo_height() >= S(840) else S(118)
            if int(graph_canvas.cget("height")) != wanted:
                graph_canvas.configure(height=wanted)
                graph_card.refit()
        elif event.widget is main_area:
            if event.width < S(800):
                legend.grid_remove()
            else:
                legend.grid()

    root.bind("<Configure>", adapt)
    main_area.bind("<Configure>", adapt)
    root.bind("<Return>", lambda e: run_solver() if e.widget.winfo_class() != "Text" else None)
    if cases:
        load_sample()
    root.after_idle(redraw_graph)
    if cases:
        root.after(150, run_solver)
    # Narrow inspection surface for real-desktop integration verification.
    root.peptide_app = {"state": state, "vars": {
        "case": case_var, "W": w_var, "peaks": peaks_var, "intensities": intensities_var,
        "delta": delta_var, "algorithm": algo, "scorer": score_name, "mass_model": model_var,
        "confidence": confidence_model, "peptide": peptide, "missing": missing_var,
        "noise": noise_var, "orientation": orientation_var, "error": error_var, "seed": seed_var,
        "alternatives": alternatives_var, "tab": tab_var},
        "run": run_solver, "populate": _populate, "replay": replay, "pause": pause, "reset": reset,
        "texts": {"candidates": output, "ai": ai_output, "log": log, "table": table_text},
        "tabs": tab_frames, "graph_canvas": graph_canvas, "status": status}
    root.protocol("WM_DELETE_WINDOW", lambda: (pause(), root.destroy()))
    root.mainloop()
