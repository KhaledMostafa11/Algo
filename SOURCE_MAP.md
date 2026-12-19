# Current source map

Generated from Python AST. Refer to PROJECT_GUIDE.md for the full pipeline.

## peptide_dp/__init__.py


## peptide_dp/brute_force.py

- `FakeGraph` lines 5-16: See PROJECT_GUIDE.md.
- `brute_paths` lines 18-29: See PROJECT_GUIDE.md.
- `stress_test` lines 31-40: See PROJECT_GUIDE.md.

## peptide_dp/dp_core.py

- `compute_M` lines 4-28: Compute the paper's four-rule M table for the clean spectrum case.
- `validate_path` lines 30-36: Check endpoints, every edge, and actual observed-peak identities.
- `backtrack_M` lines 38-74: Stream predecessor histories; report limits on the computed graph.
- `print_table` lines 76-79: Print a labeled M table.
- `print_backtrack` lines 81-88: Print each recovered graph path edge by edge.
- `path_to_sequences` lines 90-99: Bounded Cartesian product of exact edge labels, with explicit metadata.
- `solve_clean` lines 101-113: See PROJECT_GUIDE.md.

## peptide_dp/dp_scored.py

- `default_score` lines 6-8: Give each supported edge one point plus a small observed-intensity bonus.
- `short_edge_score` lines 9-11: Prefer edges with a shorter minimum residue label.
- `intensity_score` lines 12-14: Prefer edges touching stronger observed peaks.
- `_score` lines 16-19: See PROJECT_GUIDE.md.
- `compute_Q` lines 21-43: Compute Q(i,j) with at-most-one complementary node per index.
- `backtrack_Q` lines 45-65: Choose the best cross edge and follow stored predecessor cells.
- `solve_scored` lines 67-75: See PROJECT_GUIDE.md.

## peptide_dp/dp_scored_topk.py

- `solve_scored_topk` lines 7-122: Collect candidates from the best few distinct Q paths.

## peptide_dp/example.py

- `main` lines 6-13: See PROJECT_GUIDE.md.

## peptide_dp/experiments.py

- `random_peptides` lines 11-13: See PROJECT_GUIDE.md.
- `_trial` lines 15-20: See PROJECT_GUIDE.md.
- `run_sweeps` lines 22-64: Paired synthetic sweeps. Recovery is candidate-set membership, not top-1.
- `_write_charts` lines 66-70: Render bar charts as valid PNG using only Python's standard library.
- `_bar_png` lines 72-106: See PROJECT_GUIDE.md.
- `run_smoke` lines 108-126: Short deterministic demo cases used by run_all_checks.

## peptide_dp/graph.py

- `SpectrumGraph` lines 5-50: Directed acyclic spectrum graph with nodes in paper order.
- `build_graph` lines 52-69: See PROJECT_GUIDE.md.
- `print_graph` lines 71-73: See PROJECT_GUIDE.md.

## peptide_dp/gui.py

- `residue_colors` lines 44-48: See PROJECT_GUIDE.md.
- `run_gui` lines 51-807: See PROJECT_GUIDE.md.
  - `draw_header` lines 71-89
  - `label` lines 118-119
  - `entry` lines 121-122
  - `combo` lines 124-128
  - `button` lines 130-131
  - `title_row` lines 133-144
  - `update_sidebar` lines 176-178
  - `wheel` lines 183-185
  - `bind_wheel` lines 187-189
  - `unbind_wheel` lines 191-193
  - `draw_chips` lines 292-309
  - `auto_hide` lines 347-355
  - `text_widget` lines 357-360
  - `set_busy` lines 405-408
  - `_populate` lines 411-418
  - `load_sample` lines 420-426
  - `choose_file` lines 428-436
  - `simulate` lines 438-449
  - `get_spectrum` lines 451-453
  - `pause` lines 455-458
  - `run_solver` lines 460-555
  - `render_table` lines 557-572
  - `_show_result` lines 574-618
  - `_draw_graph` lines 620-673
  - `redraw_graph` lines 675-685
  - `replay` lines 687-714
  - `reset` lines 716-718
  - `play` lines 720-726
  - `run_all` lines 728-771
  - `adapt` lines 775-786

## peptide_dp/gui_bridge.py

- `spectrum_from_fields` lines 9-31: Validate edited input and keep provenance only for unchanged observations.
- `replay_table` lines 34-49: Reveal real solver log updates; Q intermediate values have log precision.
- `predecessor_lines` lines 52-60: Expose actual recorded witnesses rather than inferring predecessors.
- `evaluation_summary` lines 63-79: Read saved evaluation evidence; never substitute a live accuracy estimate.

## peptide_dp/gui_smoke.py

- `run` lines 14-152: See PROJECT_GUIDE.md.

## peptide_dp/main.py

- `main` lines 7-19: See PROJECT_GUIDE.md.

## peptide_dp/make_documents.py

- `footer` lines 21-23: See PROJECT_GUIDE.md.
- `graph_drawing` lines 25-32: See PROJECT_GUIDE.md.
- `table` lines 34-36: See PROJECT_GUIDE.md.
- `report` lines 38-108: See PROJECT_GUIDE.md.
- `slides` lines 110-136: Companion PDF shares verified text with the editable PPTX builder.

## peptide_dp/masses.py

- `validate_resolution` lines 15-17: See PROJECT_GUIDE.md.
- `sequence_mass` lines 19-21: Unmodified monoisotopic residue mass, without terminal water.
- `normalize_il` lines 23-24: See PROJECT_GUIDE.md.
- `_catalogue` lines 27-37: Enumerate every ordered bounded label, preserving I/L alternatives.
- `_labels` lines 40-44: See PROJECT_GUIDE.md.
- `labels_for_mass` lines 46-50: All labels with abs(exact residue sum - m) <= delta/2, inclusive.
- `build_mass_array` lines 52-55: Exact reachability at bin centers, avoiding accumulated rounding.

## peptide_dp/ml/__init__.py


## peptide_dp/ml/dataset.py

- `prepare` lines 11-42: See PROJECT_GUIDE.md.
- `load_rows` lines 44-52: Reject partial or mismatched generation before fitting any model.

## peptide_dp/ml/features.py

- `extract_features` lines 10-23: See PROJECT_GUIDE.md.

## peptide_dp/ml/inference.py

- `predict_confidence` lines 9-32: See PROJECT_GUIDE.md.
- `predict_real_pilot_score` lines 34-63: Return an explicitly experimental score from the small Casanovo pilot fit.

## peptide_dp/ml/train.py

- `metrics` lines 19-34: See PROJECT_GUIDE.md.
- `export` lines 36-41: See PROJECT_GUIDE.md.
- `predict_export` lines 43-46: See PROJECT_GUIDE.md.
- `train` lines 48-104: See PROJECT_GUIDE.md.

## peptide_dp/ml/train_real_pilot.py

- `sigmoid` lines 24-26: See PROJECT_GUIDE.md.
- `solve_linear` lines 29-47: Solve a small dense system using Gaussian elimination with pivoting.
- `fit` lines 50-95: Fit L2-regularized logistic regression; scaling uses training rows only.
- `predict` lines 98-103: See PROJECT_GUIDE.md.
- `grouped_folds` lines 106-121: Assign whole peptide groups to folds, spreading positives first.
- `train` lines 124-212: See PROJECT_GUIDE.md.

## peptide_dp/real_data.py

- `parse_mgf` lines 17-28: See PROJECT_GUIDE.md.
- `convert_spectrum` lines 30-45: Neutral precursor M=z*(precursor_mz-H+); graph endpoints 0,M-H2O.
- `acquire` lines 47-87: See PROJECT_GUIDE.md.

## peptide_dp/run_all_checks.py

- `check_imports` lines 4-6: See PROJECT_GUIDE.md.

## peptide_dp/simulator.py

- `simulate_spectrum` lines 9-35: See PROJECT_GUIDE.md.

## peptide_dp/tests/test_gui_bridge.py

- `GuiBridgeTests` lines 13-64: See PROJECT_GUIDE.md.

## peptide_dp/tests/test_project.py

- `run` lines 9-39: See PROJECT_GUIDE.md.

## peptide_dp/tests/test_regressions.py

- `RegressionTests` lines 13-173: See PROJECT_GUIDE.md.

## peptide_dp/ui_kit.py

- `_rgb` lines 15-17: See PROJECT_GUIDE.md.
- `_hex` lines 20-21: See PROJECT_GUIDE.md.
- `_blend` lines 24-25: See PROJECT_GUIDE.md.
- `mix` lines 28-30: Blend two #rrggbb colours; t=0 gives color_a, t=1 gives color_b.
- `_sd_round` lines 34-37: See PROJECT_GUIDE.md.
- `_cov` lines 40-42: Anti-aliasing coverage from a signed distance (negative = inside).
- `_shade` lines 45-58: See PROJECT_GUIDE.md.
- `Kit` lines 61-165: Holds scale, palette, fonts and a sprite cache for one Tk root.
- `Card` lines 168-199: White rounded panel with a soft shadow; widgets go into ``card.body``.
- `Tile` lines 202-224: Small rounded stat tile: a muted label and a bold value.
- `apply_theme` lines 228-326: See PROJECT_GUIDE.md.
