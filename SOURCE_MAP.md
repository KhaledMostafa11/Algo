# Final source study map

Line ranges refer to the current source. Read PROJECT_GUIDE.md for inputs, outputs and algorithm explanations.

## peptide_dp/__init__.py


## peptide_dp/brute_force.py

- `FakeGraph` lines 5-16: See PROJECT_GUIDE.md for this module.
- `brute_paths` lines 18-29: See PROJECT_GUIDE.md for this module.
- `stress_test` lines 31-40: See PROJECT_GUIDE.md for this module.

## peptide_dp/dp_core.py

- `compute_M` lines 4-28: Compute the paper's four-rule M table for the clean spectrum case.
- `validate_path` lines 30-36: Check endpoints, every edge, and actual observed-peak identities.
- `backtrack_M` lines 38-74: Stream predecessor histories; report limits on the computed graph.
- `print_table` lines 76-79: Print a labeled M table.
- `print_backtrack` lines 81-88: Print each recovered graph path edge by edge.
- `path_to_sequences` lines 90-99: Bounded Cartesian product of exact edge labels, with explicit metadata.
- `solve_clean` lines 101-113: See PROJECT_GUIDE.md for this module.

## peptide_dp/dp_scored.py

- `default_score` lines 6-8: Give each supported edge one point plus a small observed-intensity bonus.
- `short_edge_score` lines 9-11: Prefer edges with a shorter minimum residue label.
- `intensity_score` lines 12-14: Prefer edges touching stronger observed peaks.
- `_score` lines 16-19: See PROJECT_GUIDE.md for this module.
- `compute_Q` lines 21-43: Compute Q(i,j) with at-most-one complementary node per index.
- `backtrack_Q` lines 45-65: Choose the best cross edge and follow stored predecessor cells.
- `solve_scored` lines 67-75: See PROJECT_GUIDE.md for this module.

## peptide_dp/example.py

- `main` lines 6-13: See PROJECT_GUIDE.md for this module.

## peptide_dp/experiments.py

- `random_peptides` lines 11-13: See PROJECT_GUIDE.md for this module.
- `_trial` lines 15-20: See PROJECT_GUIDE.md for this module.
- `run_sweeps` lines 22-64: Paired synthetic sweeps. Recovery is candidate-set membership, not top-1.
- `_write_charts` lines 66-70: Render bar charts as valid PNG using only Python's standard library.
- `_bar_png` lines 72-106: See PROJECT_GUIDE.md for this module.
- `run_smoke` lines 108-126: Short deterministic demo cases used by run_all_checks.

## peptide_dp/graph.py

- `SpectrumGraph` lines 5-50: Directed acyclic spectrum graph with nodes in paper order.
- `build_graph` lines 52-69: See PROJECT_GUIDE.md for this module.
- `print_graph` lines 71-73: See PROJECT_GUIDE.md for this module.

## peptide_dp/gui.py

- `run_gui` lines 15-153: See PROJECT_GUIDE.md for this module.

## peptide_dp/gui_smoke.py

- `run` lines 15-54: See PROJECT_GUIDE.md for this module.

## peptide_dp/main.py

- `main` lines 7-19: See PROJECT_GUIDE.md for this module.

## peptide_dp/make_documents.py

- `footer` lines 21-23: See PROJECT_GUIDE.md for this module.
- `graph_drawing` lines 25-32: See PROJECT_GUIDE.md for this module.
- `table` lines 34-36: See PROJECT_GUIDE.md for this module.
- `report` lines 38-107: See PROJECT_GUIDE.md for this module.
- `slides` lines 109-135: Companion PDF shares verified text with the editable PPTX builder.

## peptide_dp/masses.py

- `validate_resolution` lines 15-17: See PROJECT_GUIDE.md for this module.
- `sequence_mass` lines 19-21: Unmodified monoisotopic residue mass, without terminal water.
- `normalize_il` lines 23-24: See PROJECT_GUIDE.md for this module.
- `_catalogue` lines 27-37: Enumerate every ordered bounded label, preserving I/L alternatives.
- `_labels` lines 40-44: See PROJECT_GUIDE.md for this module.
- `labels_for_mass` lines 46-50: All labels with abs(exact residue sum - m) <= delta/2, inclusive.
- `build_mass_array` lines 52-55: Exact reachability at bin centers, avoiding accumulated rounding.

## peptide_dp/ml/__init__.py


## peptide_dp/ml/dataset.py

- `prepare` lines 11-42: See PROJECT_GUIDE.md for this module.
- `load_rows` lines 44-52: Reject partial or mismatched generation before fitting any model.

## peptide_dp/ml/features.py

- `extract_features` lines 10-23: See PROJECT_GUIDE.md for this module.

## peptide_dp/ml/inference.py

- `predict_confidence` lines 8-31: See PROJECT_GUIDE.md for this module.

## peptide_dp/ml/train.py

- `metrics` lines 19-34: See PROJECT_GUIDE.md for this module.
- `export` lines 36-41: See PROJECT_GUIDE.md for this module.
- `predict_export` lines 43-46: See PROJECT_GUIDE.md for this module.
- `train` lines 48-104: See PROJECT_GUIDE.md for this module.

## peptide_dp/real_data.py

- `parse_mgf` lines 17-28: See PROJECT_GUIDE.md for this module.
- `convert_spectrum` lines 30-45: Neutral precursor M=z*(precursor_mz-H+); graph endpoints 0,M-H2O.
- `acquire` lines 47-87: See PROJECT_GUIDE.md for this module.

## peptide_dp/run_all_checks.py

- `check_imports` lines 4-6: See PROJECT_GUIDE.md for this module.

## peptide_dp/simulator.py

- `simulate_spectrum` lines 9-35: See PROJECT_GUIDE.md for this module.

## peptide_dp/tests/test_project.py

- `run` lines 9-39: See PROJECT_GUIDE.md for this module.

## peptide_dp/tests/test_regressions.py

- `RegressionTests` lines 13-136: See PROJECT_GUIDE.md for this module.
