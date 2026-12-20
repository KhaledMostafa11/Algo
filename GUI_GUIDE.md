# Integrated GUI guide

Run from the repository root with a Python installation including Tcl/Tk:

```powershell
python main.py --gui
```

No pip packages, network, GPU or retraining are needed for the application.
Optional screenshot verification uses Pillow: `python -m peptide_dp.gui_smoke`.

The supplied design is retained: a blue header, rounded white cards, coral Run
button, scrollable sidebar, residue chips, graph and segmented result tabs.
The window starts at a 1920×1080 target when the screen allows, is capped to the
available display area, and stays resizable with the normal Windows title-bar
controls. The opening clean PEPTIDE example is solved automatically. Method and simulation
controls below the fold are reachable by the sidebar scrollbar or mouse wheel.

## Inputs and controls

- Spectrum: load a bundled example or one spectrum JSON object with `W`, `peaks`,
  optional `intensities`, and `mass_model`. A full pilot list and raw MGF cannot
  be opened here. Use `real_data.py` for metadata-based MGF conversion.
- W: neutral precursor mass in physical mode, not raw precursor m/z. Keep the
  supplied mass convention. Physical b/y fragment interpretations assume charge 1.
- Intensities: optional numeric list aligned with the current fragment list.
  Editing W, peaks or convention retains the supplied intensity field and validates
  lengths. Blank intensities use the backend's unit defaults. Unchanged real scans
  retain their identity; edits remove scan/truth identifiers and preserve domain.
- Method: `clean` requires exactly one interpretation per observation. `scored`
  permits omission and returns one graph path maximizing Default, Short edges or
  Intensity score. Scores are graph preferences, not biological probabilities.
- Delta: full tolerance width in (0,2] Da. At 0.1, the accepted error is 0.05 Da.
- Test spectrum: peptide, missing count, noise count, prefix/suffix/alternating
  orientation, measurement error (0-0.1 Da) and seed call the existing simulator.
- Run: solves and infers in a worker. Run all examples also uses a worker and
  reports I/L-normalized reference inclusion. Its report is a bundled demo check;
  graph/table retain the last individual solve. It does not write experiment files.

## Results and replay

Displayed candidate shows the first returned string, without biological ranking.
Tiles show actual candidate count, graph path score and model availability/estimate.
Candidate output includes runtime, truncation and ambiguity warnings.

The graph uses the returned solver graph and path. Coordinates and x/y names are
real. Alternative links reveal other interpretations/edges. An edge label ending
`/+` has additional labels in the log or candidate expansion. Crowded alternative
labels can overlap; hide alternatives during a live demo. Chips use a simplified
residue-color grouping and provide no additional sequence evidence.

The DP table initially shows the completed actual M or Q. Reset begins replay at
the base case. Next/Previous reveal the actual logged updates and highlight their
cell and edge. Intermediate Q uses the solver log's three-decimal precision;
the final step restores the exact returned table (displayed to two decimals).
Step-by-step also lists actual reconstructed paths and recorded predecessor
witnesses. Play advances once per 450 ms. Pause cancels the timer; Reset and
manual navigation also cancel it. Playback stops at the final step.

## AI results

The persistent summary announces availability; the AI results tab contains model
name/version, domain, scope, saved evaluation and warnings. It predicts recovery
anywhere in the bounded default candidate set. It cannot rank individual peptides.

Synthetic (default) uses the saved logistic JSON/scaler and enforces physical
masses, default scored DP, delta .1 and supported predicted lengths 5-10. Known
Casanovo experimental inputs suppress synthetic percentages. Unmarked external
JSON cannot be automatically authenticated as synthetic: declare real domain
using the existing `source` metadata and do not interpret arbitrary-file estimates
as validated real confidence. No domain detector has been established.

Real pilot (experimental) uses the separate teammate model. Its 102 nonempty
training rows contain only eight positive groups. Four-fold grouped CV Brier
0.0824 is worse than prevalence 0.0723. Recognized training scans are explicitly
in-sample. Scores are exploratory and do not establish real-data calibration.
Missing/invalid models produce availability messages while DP remains usable.
Top-K is a preserved opt-in Python experiment, not a GUI mode; these confidence
artifacts are incompatible with its multi-path union.

See DEMO_GUIDE.md for the live script, SOURCE_MAP.md for current functions,
and peptide_dp/results/gui_verification.json for executed desktop evidence.
