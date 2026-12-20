# De Novo Peptide Sequencing with Dynamic Programming

## Final HTML presentation

Open [Peptide_Sequencing_Presentation.html](submission/Peptide_Sequencing_Presentation.html)
directly in a browser. It is a self-contained **16-slide**, 16:9 offline deck with
actual DP replay, saved-result charts, embedded GUI screenshot and presenter notes.
The target duration is **13 minutes 40 seconds**, including the short live GUI demo
and handoffs. [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md) assigns five presenters
and gives scripts, expected outputs and transitions. Exactly one final slide covers AI.

```powershell
Start-Process -FilePath '.\submission\Peptide_Sequencing_Presentation.html'
```

Arrow keys / Space navigate; N opens notes; F toggles fullscreen; P prints.
Slide 10 has separate Previous / Next update / Reset controls. Print lays out one
complete slide per page. Everything works without CDNs, web fonts or network calls.
The existing 14-slide PPTX/PDF remain available unchanged in `peptide_dp/deliverables/`.
The source ZIP includes the HTML and this presenter guide. Rebuild the HTML with
`python -B tools/build_html_presentation.py`; this calls the tiny worked example
and reads saved results without training or rerunning parameter experiments.

## Current integration (2026-12-20)

The current source is `final-gui-integration`, based on merged team commit
`1894e4e` from updated `main`. The older `review-and-bonus` branch was not merged
again. `backup/final-gui-integration-start-1894e4e` preserves the starting point.
The user authorized publication of `final-gui-integration`. Main and PR creation or
merging remain outside this task. Historical handoff receipts describe their own snapshots.

The teammate's separate experimental real-pilot model and bounded Top-K prototype
remain intact. The redesigned GUI calls the existing clean/scored solvers and both
model predictors. It adds editable intensities, simulator orientation/error/seed,
an AI results tab, real log-based table replay, recorded predecessor witnesses,
Pause/Reset, asynchronous batch checks and explicit ambiguity/domain warnings.
See `INTEGRATION_REPORT.md` for exact verification and preserved scientific results.


University SBES 252 project: an NC-spectrum graph with clean Boolean DP, scored
noisy-spectrum DP, backtracking, Tkinter visualization and optional supervised
**candidate-set confidence**. DP remains the sequencer.

## Start here for the team/next AI agent

- [AI_HANDOFF.md](AI_HANDOFF.md): self-contained context, algorithms, exact code
  references, datasets, model contract, measured results and reproduction.
- [NEXT_AGENT_PROMPT.md](NEXT_AGENT_PROMPT.md): copyable next-agent prompt. Current integration work belongs on `final-gui-integration`.
- [DATA_MANIFEST.md](DATA_MANIFEST.md): actual artifact paths, sizes, checksums,
  licensing, publication and restoration instructions.
- [GUI_GUIDE.md](GUI_GUIDE.md): what every GUI control and panel does, with a
  short sample walkthrough.
- [PROJECT_GUIDE.md](PROJECT_GUIDE.md), [SOURCE_MAP.md](SOURCE_MAP.md),
  [DISCUSSION_QA.md](DISCUSSION_QA.md), [DEMO_GUIDE.md](DEMO_GUIDE.md),
  [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md), [FINAL_AUDIT.md](FINAL_AUDIT.md).

Scientific baseline: `1962e12784d6399c1f1e31365061fce002d3d869`; handoff commits
add documentation, portable data and packaging, without algorithm changes,
model fitting or new parameter experiments. Updated main contains the merged teammate implementation at 1894e4e.

## Clone and restore the exact prepared data

```powershell
git clone -b main https://github.com/KhaledMostafa11/Algo.git
Set-Location Algo
python tools/restore_handoff_data.py
python tools/restore_handoff_data.py --verify-only
```

`real-data-improvements` builds on the reviewed `review-and-bonus` baseline. The
repository supplies the complete **17,500-row compressed synthetic ML table**,
a **128-spectrum annotated experimental MGF**, the **103 processed real inputs**,
their feature/label export, generation/split metadata, the synthetic model and
the separate experimental real-pilot model.
Restoration copies checksummed snapshots to the existing ignored working paths;
it refuses to overwrite different data. No large download or retraining is
needed to inspect the baseline or run the prepared demo.

## Installation (Windows PowerShell)

Basic CLI, tests and saved-model inference use Python's standard library. The
GUI needs a Python installation with Tcl/Tk. For optional training/authoring:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-training.txt
```

Recorded training used Python 3.11.3, NumPy 2.4.4, SciPy 1.17.1 and scikit-learn
1.8.0. `requirements-training.txt` pins these numerical packages. Separate exact
training/authoring environment records are in `peptide_dp/results/`. The prepared
model does not need sklearn, a GPU, PyTorch, Casanovo or internet at inference.

## Run and load the current model

```powershell
python main.py --gui
python main.py --file peptide_dp/data/clean.json --delta 0.1 --algo clean
python main.py --file peptide_dp/data/demo_clean.json --delta 0.1 --algo scored --confidence
python main.py --file peptide_dp/data/demo_real.json --delta 0.1 --algo scored --confidence
python -m unittest discover -s peptide_dp/tests -v
python -m peptide_dp.run_all_checks
python -m peptide_dp.gui_smoke
```

`--confidence` automatically loads `peptide_dp/ml/confidence_model.json`; this
single JSON contains coefficients, intercept, feature order **and** scaler
means/scales. No separate pickle/joblib/scaler file is missing. In Python, use
`solve_scored(spectrum,.1)` followed by
`predict_confidence(spectrum,result,.1)` from `peptide_dp.ml.inference`.
The confidence scope is physical masses, default scored DP, delta .1 and supported
predicted lengths. Empty/unsupported inputs show messages. The synthetic model
does not produce confidence for the known real pilot; select the separate
experimental option to inspect the real-pilot model score.

The GUI has a **Confidence model** selector. `Synthetic (default)` uses the
existing synthetic-trained model. `Real pilot (experimental)` uses a separate
model fitted from the real feature CSV:

```powershell
python -m peptide_dp.ml.train_real_pilot
```

This uses Python's standard library, writes
`peptide_dp/ml/confidence_model_real_pilot.json` and
`peptide_dp/results/real_model_evaluation.json`, and leaves the synthetic model
untouched. It fits 102 nonempty spectra with only 8 positive peptide groups.
Four-fold peptide-group CV Brier is 0.0824, worse than the fold-prevalence
baseline 0.0723. The GUI labels this score experimental and marks pilot training
scans as in-sample. Do not present it as validated real-data confidence.

`run_all_checks` writes the legacy results CSV; `gui_smoke` updates desktop
verification artifacts. Run these in a clean copy when preserving every frozen
result byte. The handoff verification captured the checks without altering the
baseline CSV. Current results: **23 tests and 1,300 independent graph comparisons
pass**, and all five prepared scored demos match their saved expected outputs.

An optional experimental candidate expansion is available as
`peptide_dp.dp_scored_topk.solve_scored_topk(spectrum, .1, max_paths=5)`.
It unions candidates from the five best Q paths, with a 100-candidate cap. It is
not used by the GUI or default CLI, and the saved confidence model does not apply
to its union. Run `python tools/compare_topk.py` to reproduce the comparison.
The experiment did not change the default because most outputs hit the cap and
the real pilot is too small to validate a score change.

## Existing results and scientific limits

Synthetic: 3,500 normalized peptide groups, 17,500 spectra, no split overlap.
Selected logistic test ROC-AUC **0.8962386**, Brier **0.09161265** versus prevalence
**0.16715457**, evaluated on 2,616 nonempty test outputs. These classify whether
the reference appears anywhere in the bounded set, not top-1 peptide accuracy.

Experimental: **128 acquired / 103 eligible spectra**, 100 eligible peptide
groups, **8/103 candidate-set recovery**, one empty output. Synthetic-trained
logistic Brier is **0.84877439** on 102 nonempty real outputs. The separate
real-pilot model is an experimental fit; its grouped CV Brier is worse than the
prevalence baseline, so it is not a validated real model or calibrator. The small
convenience sample is not a representative benchmark; original species/run
provenance was not established. Improving the classifier alone cannot recover
sequences absent from DP candidates.

The simulator omits instrument fragmentation/charge/isotope/loss physics. I/L
are mass-identical. Output/edge limits can omit references. An optional bounded
Top-K experiment is not the default or a validated biological ranking. There is
no clinical validation. See the handoff for confirmed facts versus hypotheses
and the limits of both confidence models.

## Reproduce later on a separate branch/output copy

The following commands reproduce existing work; **they are not improvement
experiments performed during this handoff**. Training/generation/authoring overwrite
working artifacts, so preserve the published snapshots and create the new branch
before using them.

```powershell
python tools/restore_handoff_data.py
python -m peptide_dp.real_data
python -m peptide_dp.ml.dataset --groups 3500 --seed 252
python -m peptide_dp.ml.train
python -m peptide_dp.experiments
python tools/export_handoff_tables.py
python tools/make_figures.py
python tools/build_content.py
python -m peptide_dp.make_documents
python tools/build_guides.py
python tools/build_audit.py
python tools/package_submission.py
```

`real_data` verifies the pinned small MGF (and requests its small upstream license);
restoration avoids a new spectrum download. Offline, use the supplied processed
pilot/license. `ml.train` reproduces synthetic and real evaluation and creates the
nonpersisted comparison baselines. No separate evaluation-only training CLI exists.
The feature export is a frozen-pipeline verification replay, with no fitting. It requires the baseline Git history; source-ZIP users already have the exported CSV and can skip that Git-dependent export.

Prepared report/PPTX/PDF are already included. Optional exact editable-PPTX
regeneration uses `tools/build_slides.mjs` and an existing `@oai/artifact-tool`
installation supplied through `ARTIFACT_TOOL_ROOT`; ordinary execution and PDF
regeneration do not need that private authoring tool.

## Submission and preservation

- [Source ZIP](submission/source_code.zip) and
  [clean-extraction verification](submission/package_verification.json).
- [Seven-page report](peptide_dp/deliverables/peptide_sequencing_report.pdf).
- [Editable 14-slide PPTX](peptide_dp/deliverables/presentation.pptx) and
  [presentation PDF](peptide_dp/deliverables/presentation.pdf).
- [Preservation inventory](handoff/baseline_inventory.json) and
  [current verification](handoff/verification.json).

The source ZIP is refreshed to include handoff data/docs; report/presentation,
algorithms, weights and numeric results remain unchanged. Working duplicates,
caches, drafts and virtual environments stay ignored. The public MGF and its
derivatives retain `peptide_dp/data/CASANOVO_LICENSE.txt`; project-generated data
have no separately declared standalone license. No credentials or Git LFS are
required. Team uniqueness/authorship, actual live delivery and Classroom upload
remain human responsibilities.
