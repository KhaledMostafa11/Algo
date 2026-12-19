"""Simple desktop interface for exploring peptide sequencing results."""
import json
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

DATA = Path(__file__).parent / "data"
SCORES = {"Default": default_score, "Short edges": short_edge_score, "Intensity": intensity_score}
COLORS = {
    "background": "#edf3fc",
    "panel": "#f7faff",
    "white": "#ffffff",
    "navy": "#172233",
    "teal": "#326fce",
    "coral": "#f07d68",
    "text": "#1d2939",
    "muted": "#687990",
    "border": "#d5dfed",
    "path": "#ed806b",
    "active": "#326fce",
    "highlight": "#ffe0d8",
}


def run_gui():
    root = tk.Tk()
    root.title("Peptide sequencing")
    root.geometry("1360x900")
    root.minsize(1040, 700)

    root.configure(background=COLORS["background"])
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass
    style.configure(".", font=("Segoe UI", 10), foreground=COLORS["text"], background=COLORS["background"])
    style.configure("TFrame", background=COLORS["background"])
    style.configure("TLabel", background=COLORS["background"], foreground=COLORS["text"])
    style.configure("Hint.TLabel", foreground=COLORS["muted"])
    style.configure("TLabelframe", background=COLORS["background"], bordercolor=COLORS["border"],
                    relief="solid", borderwidth=1)
    style.configure("TLabelframe.Label", background=COLORS["background"],
                    foreground=COLORS["navy"], font=("Segoe UI", 10, "bold"))
    style.configure("TButton", padding=(10, 5), background=COLORS["white"], foreground=COLORS["text"])
    style.map("TButton", background=[("active", "#e4edfa")])
    style.configure("Accent.TButton", padding=(12, 6), background=COLORS["coral"], foreground=COLORS["white"])
    style.map("Accent.TButton", background=[("active", "#df6d58")])
    style.configure("TEntry", fieldbackground=COLORS["white"], foreground=COLORS["text"])
    style.configure("TCombobox", fieldbackground=COLORS["white"], foreground=COLORS["text"])
    style.configure("TCheckbutton", background=COLORS["background"], foreground=COLORS["text"])
    style.configure("TNotebook", background=COLORS["background"], borderwidth=0)
    style.configure("TNotebook.Tab", padding=(10, 5), background="#e2eaf5", foreground=COLORS["text"])
    style.map("TNotebook.Tab", background=[("selected", COLORS["white"])])
    style.configure("Status.TLabel", background="#e1e9eb", foreground=COLORS["muted"], padding=(8, 5))

    header = tk.Canvas(root, height=96, background=COLORS["background"], highlightthickness=0)
    header.pack(fill="x")
    header.create_text(18, 32, anchor="w", text="Peptide sequencing",
                       font=("Segoe UI", 22, "bold"), fill=COLORS["navy"])
    header.create_rectangle(18, 48, 70, 51, fill=COLORS["coral"], outline="")
    header.create_text(18, 73, anchor="w",
                       text="Choose a spectrum, choose how to solve it, then inspect the candidate paths.",
                       font=("Segoe UI", 10), fill=COLORS["muted"])

    cases = sorted(p.name for p in DATA.glob("*.json")
                   if p.name not in ("real_pilot.json", "real_metadata.json"))
    default_case = "demo_clean.json" if "demo_clean.json" in cases else (cases[0] if cases else "")
    case_var = tk.StringVar(value=default_case)
    w_var = tk.StringVar(value="307.0732")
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

    body = ttk.Frame(root, padding=(12, 12, 12, 8))
    body.pack(fill="both", expand=True)
    sidebar_shell = ttk.Frame(body, width=360)
    sidebar_shell.pack(side="left", fill="y", padx=(0, 12))
    sidebar_shell.pack_propagate(False)
    side_canvas = tk.Canvas(sidebar_shell, background=COLORS["background"], highlightthickness=0, width=340)
    side_scroll = ttk.Scrollbar(sidebar_shell, orient="vertical", command=side_canvas.yview)
    side_canvas.configure(yscrollcommand=side_scroll.set)
    side_canvas.pack(side="left", fill="both", expand=True)
    side_scroll.pack(side="right", fill="y")
    sidebar = ttk.Frame(side_canvas)
    sidebar_window = side_canvas.create_window((0, 0), window=sidebar, anchor="nw")

    def update_sidebar(_event=None):
        side_canvas.configure(scrollregion=side_canvas.bbox("all"))
        side_canvas.itemconfigure(sidebar_window, width=side_canvas.winfo_width())

    sidebar.bind("<Configure>", update_sidebar)
    side_canvas.bind("<Configure>", update_sidebar)
    main_area = ttk.Frame(body)
    main_area.pack(side="left", fill="both", expand=True)
    actions = ttk.Frame(sidebar_shell, padding=(5, 8, 5, 2))
    actions.pack(side="bottom", fill="x")
    ttk.Button(actions, text="Run", style="Accent.TButton", command=lambda: run_solver()).pack(
        fill="x", pady=(0, 5))
    ttk.Button(actions, text="Run all examples", command=lambda: run_all()).pack(fill="x")

    input_box = ttk.LabelFrame(sidebar, text="1. Spectrum", padding=10)
    input_box.pack(fill="x", pady=(0, 8))
    ttk.Label(input_box, text="Example spectrum").grid(row=0, column=0, sticky="w")
    ttk.Combobox(input_box, textvariable=case_var, values=cases, state="readonly", width=25).grid(
        row=1, column=0, sticky="ew", pady=(3, 7))
    sample_buttons = ttk.Frame(input_box)
    sample_buttons.grid(row=2, column=0, sticky="ew")
    ttk.Button(sample_buttons, text="Load sample", command=lambda: load_sample()).pack(side="left", fill="x", expand=True)
    ttk.Button(sample_buttons, text="Open JSON...", command=lambda: choose_file()).pack(side="left", fill="x", expand=True, padx=(5, 0))
    ttk.Label(input_box, text="Precursor mass W").grid(row=3, column=0, sticky="w", pady=(9, 0))
    ttk.Entry(input_box, textvariable=w_var, width=14).grid(row=4, column=0, sticky="ew", pady=(3, 7))
    ttk.Label(input_box, text="Fragment masses (comma separated)").grid(row=5, column=0, sticky="w")
    ttk.Entry(input_box, textvariable=peaks_var).grid(row=6, column=0, sticky="ew", pady=(3, 4))
    ttk.Label(input_box, text="W is the precursor mass. Peaks are measured fragments.",
              style="Hint.TLabel", wraplength=300).grid(row=7, column=0, sticky="w")
    input_box.columnconfigure(0, weight=1)

    options = ttk.LabelFrame(sidebar, text="2. Method", padding=10)
    options.pack(fill="x", pady=(0, 8))
    ttk.Label(options, text="Algorithm").grid(row=0, column=0, sticky="w")
    ttk.Combobox(options, textvariable=algo, values=("clean", "scored"), state="readonly", width=18).grid(
        row=1, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(options, text="Clean lists valid paths. Scored ranks them.", style="Hint.TLabel",
              wraplength=300).grid(row=2, column=0, sticky="w", pady=(0, 6))
    ttk.Label(options, text="Tolerance delta").grid(row=3, column=0, sticky="w")
    ttk.Entry(options, textvariable=delta_var, width=10).grid(row=4, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(options, text="Mass convention").grid(row=5, column=0, sticky="w")
    ttk.Combobox(options, textvariable=model_var, values=("physical", "approximate"),
                 state="readonly", width=18).grid(row=6, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(options, text="Path score").grid(row=7, column=0, sticky="w")
    ttk.Combobox(options, textvariable=score_name, values=list(SCORES), state="readonly", width=18).grid(
        row=8, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(options, text="Candidate-set estimate").grid(row=9, column=0, sticky="w")
    ttk.Combobox(options, textvariable=confidence_model,
                 values=("Synthetic (default)", "Real pilot (experimental)"),
                 state="readonly", width=23).grid(row=10, column=0, sticky="ew", pady=(3, 4))
    ttk.Label(options, text="This estimate is not sequencing accuracy.", style="Hint.TLabel",
              wraplength=300).grid(row=11, column=0, sticky="w")
    options.columnconfigure(0, weight=1)

    simulation = ttk.LabelFrame(sidebar, text="Test spectrum", padding=10)
    simulation.pack(fill="x", pady=(0, 8))
    ttk.Label(simulation, text="Peptide").grid(row=0, column=0, sticky="w")
    ttk.Entry(simulation, textvariable=peptide, width=12).grid(row=1, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(simulation, text="Missing peaks").grid(row=2, column=0, sticky="w")
    ttk.Entry(simulation, textvariable=missing_var, width=8).grid(row=3, column=0, sticky="ew", pady=(3, 5))
    ttk.Label(simulation, text="Extra noise peaks").grid(row=4, column=0, sticky="w")
    ttk.Entry(simulation, textvariable=noise_var, width=8).grid(row=5, column=0, sticky="ew", pady=(3, 6))
    ttk.Button(simulation, text="Simulate", command=lambda: simulate()).grid(row=6, column=0, sticky="ew")
    simulation.columnconfigure(0, weight=1)

    graph_box = ttk.LabelFrame(main_area, text="3. Spectrum graph", padding=8)
    graph_box.pack(fill="x", pady=(0, 8))
    graph_canvas = tk.Canvas(graph_box, background=COLORS["white"], height=230, highlightthickness=0)
    graph_canvas.pack(fill="both", expand=True)
    ttk.Checkbutton(graph_box, text="Show alternative links (can be dense)", variable=alternatives_var,
                    command=lambda: redraw_graph()).pack(anchor="w", pady=(4, 0))
    results_box = ttk.LabelFrame(main_area, text="4. Results and working", padding=8)
    results_box.pack(fill="both", expand=True)
    tabs = ttk.Notebook(results_box)
    tabs.pack(fill="both", expand=True)
    summary_tab = ttk.Frame(tabs, padding=6)
    table_tab = ttk.Frame(tabs, padding=6)
    log_tab = ttk.Frame(tabs, padding=6)
    tabs.add(summary_tab, text="Candidates")
    tabs.add(table_tab, text="DP table")
    tabs.add(log_tab, text="Step-by-step")
    output = tk.Text(summary_tab, wrap="word", height=8, font=("Segoe UI", 10), padx=8, pady=8,
                     background=COLORS["white"], foreground=COLORS["text"], insertbackground=COLORS["teal"],
                     selectbackground="#d4e8e8", relief="flat", highlightthickness=1,
                     highlightbackground=COLORS["border"])
    output.tag_configure("section", font=("Segoe UI", 10, "bold"), foreground=COLORS["navy"])
    output.tag_configure("primary", font=("Segoe UI", 15, "bold"), foreground=COLORS["coral"], spacing1=3, spacing3=3)
    output.tag_configure("candidate", font=("Segoe UI", 11, "bold"), foreground=COLORS["text"], spacing1=2)
    output.tag_configure("confidence", foreground=COLORS["muted"], background="#f1f5fb", lmargin1=7,
                         lmargin2=7, rmargin=7, spacing1=4, spacing3=4)
    output.pack(side="left", fill="both", expand=True)
    out_scroll = ttk.Scrollbar(summary_tab, orient="vertical", command=output.yview)
    out_scroll.pack(side="right", fill="y")
    output.configure(yscrollcommand=out_scroll.set)
    table_text = tk.Text(table_tab, wrap="none", font=("Consolas", 10), background=COLORS["white"],
                         foreground=COLORS["text"], insertbackground=COLORS["teal"], relief="flat")
    table_text.pack(side="left", fill="both", expand=True)
    table_y = ttk.Scrollbar(table_tab, orient="vertical", command=table_text.yview)
    table_x = ttk.Scrollbar(table_tab, orient="horizontal", command=table_text.xview)
    table_y.pack(side="right", fill="y")
    table_x.pack(side="bottom", fill="x")
    table_text.configure(yscrollcommand=table_y.set, xscrollcommand=table_x.set)
    log = tk.Text(log_tab, wrap="word", font=("Consolas", 9), background=COLORS["white"],
                  foreground=COLORS["text"], insertbackground=COLORS["teal"], relief="flat")
    log.pack(side="left", fill="both", expand=True)
    log_scroll = ttk.Scrollbar(log_tab, orient="vertical", command=log.yview)
    log_scroll.pack(side="right", fill="y")
    log.configure(yscrollcommand=log_scroll.set)
    step_controls = ttk.Frame(log_tab)
    step_controls.pack(fill="x", side="bottom", pady=(5, 0))
    ttk.Button(step_controls, text="Previous step", command=lambda: replay(-1)).pack(side="left")
    ttk.Button(step_controls, text="Next step", command=lambda: replay(1)).pack(side="left", padx=5)
    ttk.Button(step_controls, text="Play", command=lambda: play()).pack(side="left")

    state = {"spectrum": None, "result": None, "graph": None, "steps": [], "step": 0,
             "cells": {}, "busy": False, "timer": None, "algorithm": "clean"}

    def _populate(data):
        model_var.set(data.get("mass_model", "approximate"))
        w_var.set(str(data["W"]))
        peaks_var.set(",".join(map(str, data["peaks"])))
        state["spectrum"] = data
        status.set(f"Loaded {len(data['peaks'])} observed peaks.")

    def load_sample():
        try:
            _populate(json.loads((DATA / case_var.get()).read_text(encoding="utf-8")))
        except Exception as exc:
            messagebox.showerror("Could not load sample", str(exc))

    def choose_file():
        name = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if name:
            try:
                _populate(json.loads(Path(name).read_text(encoding="utf-8")))
            except Exception as exc:
                messagebox.showerror("Could not load file", str(exc))

    def simulate():
        try:
            data = simulate_spectrum(peptide.get().strip().upper(), missing_count=int(missing_var.get()),
                                     noise_peaks=int(noise_var.get()), seed=252,
                                     mass_model=model_var.get())
            _populate(data)
            status.set(f"Test spectrum made from {data['truth']}; {len(data['peaks'])} peaks observed.")
        except Exception as exc:
            messagebox.showerror("Could not simulate", str(exc))

    def get_spectrum():
        if (state["spectrum"] is not None
                and model_var.get() == state["spectrum"].get("mass_model", "approximate")
                and w_var.get() == str(state["spectrum"]["W"])
                and peaks_var.get() == ",".join(map(str, state["spectrum"]["peaks"]))):
            return state["spectrum"]
        try:
            return {"W": float(w_var.get()), "mass_model": model_var.get(),
                    "peaks": [float(x.strip()) for x in peaks_var.get().split(",") if x.strip()]}
        except ValueError:
            raise ValueError("Enter a numeric W and comma-separated fragment masses.") from None

    def run_solver():
        if state["busy"]:
            return
        try:
            data = get_spectrum()
            delta = float(delta_var.get())
            selected = algo.get()
            score_fn = SCORES[score_name.get()]
            build_graph(data, delta)
            if state["timer"] is not None:
                root.after_cancel(state["timer"])
                state["timer"] = None
            state["busy"] = True
            status.set("Solving spectrum...")
            messages = queue.Queue()

            def worker():
                try:
                    result = solve_clean(data, delta) if selected == "clean" else solve_scored(data, delta, score_fn)
                    messages.put((True, result))
                except Exception as exc:
                    messages.put((False, exc))

            def poll():
                try:
                    ok, value = messages.get_nowait()
                except queue.Empty:
                    root.after(40, poll)
                    return
                state["busy"] = False
                if not ok:
                    messagebox.showerror("Could not solve spectrum", str(value))
                    return
                graph = value["graph"]
                state.update(spectrum=data, result=value, graph=graph, steps=value["steps"], step=0,
                             algorithm=selected)
                _show_result(selected, value, graph)
                if selected == "scored":
                    if confidence_model.get() == "Real pilot (experimental)":
                        confidence = predict_real_pilot_score(data, value, delta)
                        if confidence["available"]:
                            notice = f"Experimental real-pilot model score: {confidence['score']:.1%}\n"
                            notice += (f"Training examples: {confidence['training_rows']}; positive peptide groups: "
                                       f"{confidence['positive_groups']}\n")
                            if confidence["cv_brier"] is not None:
                                notice += (f"Grouped CV Brier: {confidence['cv_brier']:.3f}; prevalence baseline: "
                                           f"{confidence['prevalence_brier']:.3f}\n")
                            if confidence["in_sample"]:
                                notice += "This scan was used for training; this score is in-sample.\n"
                            notice += confidence["message"] + "\n\n"
                        else:
                            notice = "Real-pilot model: " + confidence["message"] + "\n\n"
                    else:
                        confidence = predict_confidence(data, value, delta)
                        if confidence["available"]:
                            notice = (f"Synthetic candidate-set confidence: {confidence['confidence']:.1%}\n"
                                      f"Model: {confidence['model']} {confidence['version']}\n"
                                      f"{confidence['scope']}\n\n")
                        else:
                            notice = "ML: " + confidence["message"] + "\n\n"
                    output.insert("end", "\nModel estimate\n", "section")
                    output.insert("end", notice, "confidence")
                    output.see("1.0")

            threading.Thread(target=worker, daemon=True).start()
            root.after(40, poll)
        except Exception as exc:
            state["busy"] = False
            messagebox.showerror("Could not solve spectrum", str(exc))

    def _show_result(selected, result, graph):
        table = result["M"] if selected == "clean" else result["Q"]
        table_text.delete("1.0", "end")
        state["cells"] = {}
        table_text.tag_configure("active", background=COLORS["highlight"])
        table_text.insert("end", "     " + " ".join(f"{j:>5}" for j in range(len(table))) + "\n")
        for i, row in enumerate(table):
            table_text.insert("end", f"{i:>3}  ")
            for j, value in enumerate(row):
                start = table_text.index("end-1c")
                table_text.insert("end", f"{value:5.2f}" if isinstance(value, float) else f"{value:5}")
                end = table_text.index("end-1c")
                state["cells"][(i, j)] = (start, end)
                table_text.insert("end", " ")
            table_text.insert("end", "\n")
        found = ", ".join(result["sequences"]) or "(no candidate found)"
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
        output.insert("end", f"\nPath score: {score_text}\n")
        output.insert("end", f"Candidates returned: {len(result['sequences'])}; output truncated: "
                              f"{'yes' if result.get('truncated', False) else 'no'}\n")
        output.insert("end", "\nThe graph shows one candidate path. Open DP table or Step-by-step to inspect the calculation.\n",
                      "confidence")
        log.delete("1.0", "end")
        log.insert("end", "\n".join(result["steps"]) + "\n\nBacktracking:\n")
        if selected == "clean":
            log.insert("end", "\n".join(print_backtrack(graph, result["paths"])) or "No path")
        else:
            log.insert("end", "Path: " + " -> ".join(graph.names[n] for n in result["path"])
                       if result["path"] else "No path")
        redraw_graph()
        status.set("Done. Choose a results tab to inspect the answer and how it was found.")

    def _draw_graph(graph, path, active_edge=None):
        graph_canvas.delete("all")
        width = max(graph_canvas.winfo_width(), 360)
        height = max(graph_canvas.winfo_height(), 180)
        y = height * .48
        left, right = 35, width - 30
        lo, hi = min(graph.coords), max(graph.coords)
        span = max(hi - lo, 1)

        def xpos(node):
            return left + (graph.coords[node] - lo) / span * (right - left)

        graph_canvas.create_line(left, y, right, y, fill=COLORS["muted"], width=2)
        path_edges = set(zip(path, path[1:]))
        for a, b in graph.edges():
            selected = (a, b) in path_edges
            active = (a, b) == active_edge
            if not (selected or active or alternatives_var.get()):
                continue
            xa, xb = xpos(a), xpos(b)
            color = COLORS["active"] if active else (COLORS["path"] if selected else "#c5cbd1")
            arc_height = min(75, 16 + (xb - xa) * .18)
            graph_canvas.create_arc(xa, y - arc_height, xb, y + arc_height, start=0, extent=180,
                                    style="arc", outline=color, width=2 if selected or active else 1)
            if selected and xb - xa > 45:
                graph_canvas.create_text((xa + xb) / 2, y - arc_height - 8,
                                         text="/".join(graph.edge_labels(a, b)[:2]),
                                         font=("Segoe UI", 8), fill=color)
        visible_nodes = set(path)
        if active_edge:
            visible_nodes.update(active_edge)
        for i, (coord, name, _, _) in enumerate(graph.nodes):
            if i not in visible_nodes and not alternatives_var.get():
                continue
            x = xpos(i)
            graph_canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill=COLORS["navy"], outline="")
            graph_canvas.create_text(x, y + 15, text=name, font=("Segoe UI", 8))
            graph_canvas.create_text(x, y + 29, text=f"{coord:.1f}", font=("Segoe UI", 7), fill=COLORS["muted"])
        graph_canvas.create_text(left, 13, anchor="w", text="Selected candidate path", font=("Segoe UI", 9, "bold"))

    def redraw_graph():
        graph = state["graph"]
        if graph is None:
            graph_canvas.delete("all")
            graph_canvas.create_text(16, 18, anchor="nw",
                                    text="Run a spectrum to see fragment masses and the selected path.",
                                    font=("Segoe UI", 10), fill=COLORS["muted"])
            return
        result = state["result"]
        path = result.get("paths", [result.get("path", [])])[0] if result.get("paths") else result.get("path", [])
        _draw_graph(graph, path)

    def replay(offset):
        if state["result"] is None or not state["steps"]:
            return
        state["step"] = max(0, min(len(state["steps"]) - 1, state["step"] + offset))
        line = state["steps"][state["step"]]
        log.see(f"{state['step'] + 1}.0")
        status.set(line)
        for start, end in state["cells"].values():
            table_text.tag_remove("active", start, end)
        match = re.search(r"(?:M|Q)\((\d+),\s*(\d+)\)", line)
        if match:
            cell = tuple(map(int, match.groups()))
            if cell in state["cells"]:
                table_text.tag_add("active", *state["cells"][cell])
        edge = re.search(r"([xy]\d+)\s*->\s*([xy]\d+)", line)
        graph = state["graph"]
        if edge and edge.group(1) in graph.lookup and edge.group(2) in graph.lookup:
            active = (graph.lookup[edge.group(1)], graph.lookup[edge.group(2)])
            path = state["result"].get("path", [])
            if not path and state["result"].get("paths"):
                path = state["result"]["paths"][0]
            _draw_graph(graph, path, active)

    def play():
        if state["step"] < len(state["steps"]) - 1:
            replay(1)
            state["timer"] = root.after(450, play)
        else:
            state["timer"] = None

    def run_all():
        rows = []
        try:
            for case in cases:
                data = json.loads((DATA / case).read_text(encoding="utf-8"))
                result = (solve_clean(data, float(delta_var.get())) if algo.get() == "clean"
                          else solve_scored(data, float(delta_var.get()), SCORES[score_name.get()]))
                truth = data.get("truth", "")
                rows.append((case, truth or "-", ", ".join(result["sequences"]) or "-",
                             "yes" if truth in result["sequences"] else "no"))
            output.delete("1.0", "end")
            output.insert("end", "Sample-set check (candidate contains the known simulated answer?)\n\n")
            output.insert("end", "Case                 Expected    Found                         Correct\n")
            output.insert("end", "\n".join(f"{a:20} {b:10} {c:30} {d}" for a, b, c, d in rows))
            status.set("Finished the bundled sample cases. This is a demo check, not model accuracy.")
        except Exception as exc:
            messagebox.showerror("Could not run all cases", str(exc))

    ttk.Label(root, textvariable=status, style="Status.TLabel", anchor="w").pack(fill="x", side="bottom")
    graph_canvas.bind("<Configure>", lambda _event: redraw_graph())
    if cases:
        load_sample()
    root.after_idle(redraw_graph)
    if cases:
        root.after(150, run_solver)
    root.mainloop()
