# AI technical handoff: peptide DP and confidence baseline

## Current integration (2026-12-20)

The current source is `final-gui-integration`, based on merged team commit
`1894e4e` from updated `main`. The older `review-and-bonus` branch was not merged
again. `backup/final-gui-integration-start-1894e4e` preserves the starting point.
Local integration commits are authorized; pushing and merging into main await
the user's final review. Historical handoff receipts describe their own snapshots.

The teammate's separate experimental real-pilot model and bounded Top-K prototype
remain intact. The redesigned GUI calls the existing clean/scored solvers and both
model predictors. It adds editable intensities, simulator orientation/error/seed,
an AI results tab, real log-based table replay, recorded predecessor witnesses,
Pause/Reset, asynchronous batch checks and explicit ambiguity/domain warnings.
See `INTEGRATION_REPORT.md` for exact verification and preserved scientific results.


## 0. Read this first: preservation boundary

This repository is **De Novo Peptide Sequencing from Tandem Mass Spectra Using Dynamic Programming**, a university team project for **SBES 252**. It contains a corrected implementation, actual experimental records, an optional synthetic confidence model, final submission materials and study guides.

Repository: https://github.com/KhaledMostafa11/Algo

Preserved branch: `review-and-bonus`.

Scientific implementation baseline: **`1962e12784d6399c1f1e31365061fce002d3d869`**. Its preceding correction/ML commit is `ee382b6`; original team work is `aa6053ce9412577e1fe357e9c53793dcf032d472`, which was main at the historical handoff (current main is 1894e4e). Handoff changes add documentation, frozen data copies, feature export/verification utilities and packaging. They do **not** retrain a model, alter an algorithm, tune a parameter or start an improvement experiment.

Read the final handoff commit with `git log -1 --format=fuller`; do not mistake the scientific baseline hash above for a promise that later handoff documents already existed at that commit. Current verification evidence is `handoff/verification.json`. `DATA_MANIFEST.md` describes exact files, hashes, licensing and publication status. `NEXT_AGENT_PROMPT.md` is the execution prompt for the subsequent improvement phase.

Continue GUI work on **`final-gui-integration` from merged main 1894e4e**; never remerge the older review-and-bonus branch. Do not merge into `main`, force push or create a PR without separate authorization. Team members will review and create their own PR.

## A. Course context, scientific background and objectives

The official two-page statement is `SBES 252 - Project 2.pdf` in the repository root. Read it completely. Its mandatory requirements are:

- A unique team biomedical idea with a clear biological problem, inputs/outputs and justification for DP.
- Defined DP subproblems, correct recurrences, base cases, table construction (bottom-up preferred), reconstruction and time/space analysis.
- A functional, readable, consistently named/documented program, computed DP table, backtracking visualization or printed steps, multiple cases and **GUI visualization**.
- At least three correctness cases, edge/error cases and appropriate parameter comparisons.
- A **5-7 page report** covering biomedical problem, related work, formal problem, DP, correctness, complexity, experiments, limitations and references.
- A **10-15 minute presentation** explaining the problem, illustrating a small DP table, demonstrating the program live, and discussing results/challenges.
- Submission through Google Classroom: source ZIP, PDF report, presentation PPT/PDF and short README. Stress/debugging code is optional supporting material.

ML, real experimental data, Top-K paths, modified-residue detection and Chen's optimized linear-space algorithm are not mandatory statement requirements. The team separately requested the implemented lightweight confidence bonus and an actual real-data attempt. `FINAL_AUDIT.md` maps official requirements to evidence. Team uniqueness/authorship, actual presentation and Classroom upload remain human responsibilities, not automated verification claims. The statement says **Saturday, 22/12/2026, 11:59 pm**; that calendar date is Tuesday. Preserve the discrepancy and have the team confirm the course deadline.

A peptide is an ordered amino-acid residue chain. Neutral peptide mass equals the sum of residue masses plus terminal water. MS/MS selects an intact precursor ion, fragments many copies and measures fragment mass-to-charge ratios (m/z) and intensities. Prefix b-ions and suffix y-ions provide incomplete sequence evidence. Ion orientation, missing evidence, extra peaks and mass-identical alternatives make reconstruction ambiguous.

De novo sequencing infers peptide candidates directly from spectral evidence without requiring the exact sequence in a database. This is a biomedical protein-characterization application, not a validated diagnostic system. DP is the primary algorithm because many candidate reconstructions share compatible partial endpoint states; a table reuses those subproblems instead of enumerating every complete path.

Original research: Ting Chen, Ming-Yang Kao, Matthew Tepel, John Rush and George M. Church, **A Dynamic Programming Approach to De Novo Peptide Sequencing via Tandem Mass Spectrometry**, 2001, https://arxiv.org/abs/cs/0101016. The implementation retains its basic complementary-arm Boolean and scored recurrences. Physical-mass adaptation is described explicitly below. Related approaches discussed in the report include MaxNovo and Casanovo; this program does not implement either system.

## B. Repository map, entry points and module dependencies

```text
.
├── README.md                         installation and quick start
├── AI_HANDOFF.md                     this self-contained technical handoff
├── NEXT_AGENT_PROMPT.md               future-agent execution prompt
├── DATA_MANIFEST.md                   data/model/material sizes, hashes and terms
├── PROJECT_GUIDE.md                   student-friendly technical explanation
├── SOURCE_MAP.md                      final baseline function line ranges
├── DISCUSSION_QA.md                   54 implementation-specific discussion Q&As
├── DEMO_GUIDE.md                      verified 2-3 minute demo and fallback
├── PRESENTATION_GUIDE.md              substantive speaker notes/timing
├── FINAL_AUDIT.md                     official compliance and final evidence
├── SBES 252 - Project 2.pdf           unchanged official statement
├── main.py                           root launcher
├── requirements.txt                  optional training/plots/PDF dependencies
├── requirements-training.txt         exact recorded numerical training versions
├── handoff/
│   ├── baseline_inventory.json       preservation checksums and baseline commits
│   └── verification.json             current verification, without retraining
├── peptide_dp/
│   ├── __init__.py
│   ├── main.py                       argparse CLI and GUI selection
│   ├── masses.py                     constants and exact bounded label matching
│   ├── simulator.py                  seeded mathematical spectra
│   ├── graph.py                      NC graph, pair identities and edges
│   ├── dp_core.py                    clean M, path validation and expansion
│   ├── dp_scored.py                  scored Q and one optimal graph path
│   ├── brute_force.py                independent tiny-graph enumerator
│   ├── example.py                    verified legacy ACD worked example
│   ├── example_output.txt            generated worked graph/table/path
│   ├── gui.py                        Tkinter visualization and worker/polling
│   ├── gui_smoke.py                  optional actual desktop test/capture
│   ├── real_data.py                  pinned MGF acquisition and conversion
│   ├── experiments.py                existing corrected parameter sweeps
│   ├── run_all_checks.py             original assertions, regressions and smoke
│   ├── make_documents.py             ReportLab report/presentation PDF authoring
│   ├── last_checks.txt, repo_verified.txt
│   ├── results.csv                   three legacy examples, both algorithms
│   ├── README.md, REPORT_SOURCE.md, PRESENTATION_SOURCE.md, DEMO_AND_QA.md
│   ├── tests/
│   │   ├── test_project.py           original plain-assert checks
│   │   └── test_regressions.py       21 tests including exhaustive comparisons
│   ├── ml/
│   │   ├── __init__.py
│   │   ├── features.py               inference-only 16-feature definition
│   │   ├── dataset.py                grouped generator and completeness checks
│   │   ├── train.py                  baseline models, selection and evaluation
│   │   ├── inference.py              standard-library JSON-model prediction
│   │   ├── confidence_model.json     selected weights AND scaler in one file
│   │   ├── dataset_metadata.json     generation/split/scope manifest
│   │   ├── evaluation.json           frozen model comparison/results
│   │   └── dataset.jsonl.gz          ignored working copy, restored from snapshot
│   ├── data/
│   │   ├── clean.json, missing.json, noisy.json       original ACD fixtures
│   │   ├── demo_clean.json, demo_noisy.json          physical PEPTIDE examples
│   │   ├── demo_missing.json, demo_ambiguous.json    physical ambiguity examples
│   │   ├── demo_real.json                           one real pilot example
│   │   ├── real_pilot.json                          all 103 processed real inputs
│   │   ├── real_metadata.json                       acquisition/filter record
│   │   ├── CASANOVO_LICENSE.txt                     preserved Apache-2.0 terms
│   │   ├── handoff/
│   │   │   ├── synthetic_ml.jsonl.gz                exact 17,500-row snapshot
│   │   │   ├── casanovo_sample.mgf                  exact 128-spectrum raw sample
│   │   │   ├── real_ml_features.csv                 frozen real feature/label export
│   │   │   └── snapshot_metadata.json               schemas/counts/checksums
│   │   └── raw/casanovo_sample.mgf                  ignored working acquisition
│   ├── results/
│   │   ├── parameter_sweeps.csv, parameter_sweeps.md
│   │   ├── individual_trials.csv                    1,700 existing trial records
│   │   ├── *_accuracy.png                           candidate-set recovery plots
│   │   ├── ml_reliability.png, ml_coverage.png
│   │   ├── demo_expected.json, gui_verification.json
│   │   ├── presentation_validation.json             portable validation receipt
│   │   └── training_environment.json, authoring_environment.json
│   └── deliverables/
│       ├── peptide_sequencing_report.pdf            7 pages
│       ├── presentation.pptx, presentation.pdf      14 landscape slides
│       ├── slide_content.json                      shared presentation content
│       ├── gui_verified.png                         actual desktop screenshot
│       └── fallback_screenshots/*.png                updated offline images
├── tools/
│   ├── restore_handoff_data.py        copy verified snapshots to working paths
│   ├── export_handoff_tables.py       verification replay, not model fitting
│   ├── build_data_manifest.py         actual artifact inventory and checksums
│   ├── build_audit.py, build_guides.py, build_content.py
│   ├── make_figures.py                saved-result scientific plots
│   ├── build_slides.mjs               optional editable PPTX authoring
│   ├── finalize_slides.mjs            optional PPTX validation
│   └── package_submission.py          ZIP and clean extraction checks
└── submission/
    ├── source_code.zip               published source/data/document bundle
    ├── package_verification.json      ZIP size/hash and actual extraction checks
    └── copied PDFs/PPTX/guides        local convenience copies, not duplicated in Git
```

Essential inference dependencies are `masses -> graph -> dp_core/dp_scored -> main/gui`, plus `ml/features -> ml/inference -> confidence_model.json` when requested. `simulator` depends on masses. `real_data` uses metadata and masses; training depends on generator, solvers, features, NumPy/SciPy/sklearn. No raw download, training table, sklearn, GPU or internet is needed for ordinary saved-model inference. Tk is required for the GUI; ReportLab and plotting packages are authoring dependencies.

Line numbers below refer to the unchanged scientific baseline source and are independently listed in `SOURCE_MAP.md`:

| File | Important symbols and line ranges | Role |
|---|---|---|
| `peptide_dp/main.py` | `main` 7-19 | JSON loading, clean/scored dispatch, optional confidence/GUI |
| `masses.py` | constants 10-13; `sequence_mass` 19-21; `normalize_il` 23-24; `_catalogue` 27-37; `_labels` 40-44; `labels_for_mass` 46-50; `build_mass_array` 52-55 | Exact residue evidence and conventions |
| `simulator.py` | `simulate_spectrum` 9-35 | Seeded spectrum/annotation generation |
| `graph.py` | `SpectrumGraph` 5-50; `build_graph` 52-69 | Ordered complementary pairs, original IDs, cached edges |
| `dp_core.py` | `compute_M` 4-28; `validate_path` 30-36; `backtrack_M` 38-74; `path_to_sequences` 90-99; `solve_clean` 101-113 | Clean DP and bounded reconstruction |
| `dp_scored.py` | scores 6-19; `compute_Q` 21-43; `backtrack_Q` 45-65; `solve_scored` 67-75 | Signed finite scores and selected noisy path |
| `brute_force.py` | `FakeGraph` 5-16; `brute_paths` 18-29; `stress_test` 31-40 | Independent clean enumeration |
| `real_data.py` | `parse_mgf` 17-28; `convert_spectrum` 30-45; `acquire` 47-87 | Pinned experimental preprocessing |
| `ml/features.py` | `FEATURE_NAMES` 5-8; `extract_features` 10-23 | Explicit feature order without truth |
| `ml/dataset.py` | `prepare` 11-42; `load_rows` 44-52 | Group split, atomic gzip output, manifest checks |
| `ml/train.py` | `metrics` 19-34; `export` 36-41; `predict_export` 43-46; `train` 48-104 | Scaling/selection, frozen tests, real pilot evaluation |
| `ml/inference.py` | `predict_confidence` 8-31 | Scope check and portable sigmoid arithmetic |
| `gui.py` | `run_gui` 15-153 | Controls, worker thread, results, replay |
| `tests/test_regressions.py` | `RegressionTests` 13-136 | Regression and exhaustive evidence |
| `experiments.py` | `run_sweeps` 22-64; `run_smoke` 108-126 | Existing measured sweeps and legacy cases |
| `make_documents.py` | `report` 38-107; `slides` 109-135 | Final PDF authoring from saved records |

Generated but essential handoff artifacts include the model JSON, frozen input/feature snapshots, evaluation JSON, compact experiment CSVs and final documents. Generated caches, raw working duplicates, authoring drafts and virtual environments are disposable. The snapshot gzip is not a pickled estimator; the model is not an external neural-network weight file.

## C. Original implementation and material corrections

| Original problem and concrete consequence | Exact correction / modified files | Regression and current status |
|---|---|---|
| Simulator emitted `W-suffix_mass`, equal to prefix+18, inconsistent with the graph. Simulated clean ACD failed although the hand-built fixture passed. | `simulator.py`: correct model-specific b/y observations; one orientation per cleavage; seeded random missing positions; physical/approximate options; zero fragments supported. | `test_simulator_orientations`, `test_manual_physical`, `test_random_missing`, `test_single_and_empty`: pass. |
| Per-residue rounded bins omitted exact AA/ACD and accepted I/L at 113.149 with error .06494 > .05. | `masses.py`: enumerate all bounded ordered residue strings, index their exact sums, binary-search inclusive half-width tolerance. No hidden per-bin label cap. | `test_exact_labels`, independent short-label products, `test_tolerance`, `test_il`: pass. |
| Sorting coordinate ties independently broke `x_i/y_i` original peak pairing; clean paths were missed and scored paths could reuse one observed peak. | `graph.py`: sort low interpretations with an ID tie-break and reverse that identical pair order on the high side. `validate_path` checks actual identities. | `test_duplicate_pair_identity` reproduces W=435.10424, peaks [115.04293,115.04293,218.05212], delta=.5 and matches exhaustive clean paths; scored path validates. |
| Q used zero for unreachable and a positive marker, rejecting valid negative-score paths. | `dp_scored.py`: base zero, unreachable negative infinity, finite-score validation, strict connected-arm reconstruction. | `test_scores`, 1,000 independent signed-score comparisons: pass. |
| `solve_clean` rebuilt the returned graph, losing predecessor metadata. | `dp_core.py`: return the original computed graph/table metadata. | `test_returned_metadata`: re-backtracking equals original paths. |
| Recursive clean histories were fully materialized before output caps. Expansion silently truncated strings. | Stream predecessor histories; cap visits/paths/candidates and expose truncation flags. | `test_truncation`, path validation and exhaustive comparisons: pass. Limits are described below. |
| Short-edge score counted alternative labels rather than residue length. | `short_edge_score` uses inverse minimum residue-string length. | Source review and existing scoring sweep; no biological calibration claimed. |
| GUI replay kept rescheduling at the final step; long solves blocked Tk; DP text wrapped columns. | `gui.py`: terminate playback, solve in worker/poll on main thread, unwrapped compact table with horizontal scrolling. | Historical real desktop `gui_smoke`: confidence visible, zero dialogs, zero pending playback callbacks. Screenshot/receipt preserved. |
| Experiments called truth-anywhere membership “accuracy”; simulator defects confounded inputs. | `experiments.py`: corrected physical inputs, random missing locations, strict/I-L candidate-set recovery, emptiness, set size, truncation and runtime. | Existing 17 settings x100 peptides and all 1,700 trial rows saved; no new sweep during handoff. |
| An interrupted generation could feed incomplete rows to training. | `ml/dataset.py`: compressed atomic output and row/group/split manifest validation before fitting. | `test_partial_dataset_rejected`: pass. Full 17,500-row snapshot and original metrics are preserved. |

No listed scientific correction was performed anew during handoff. Existing team files/tests remained the implementation foundation rather than a replacement project. Current handoff verification rechecks the baseline; it does not claim exhaustive correctness for every possible input.

## D. Exact current algorithm and data interfaces

### JSON inputs and result dictionaries

Minimum input is `{"W": <number>, "peaks": [<numbers>]}`. Optional `intensities` must have one finite nonnegative value per peak. `mass_model` is `approximate` when omitted, or explicitly `physical`. `truth`, `simulation`, `source`, scan and charge fields are annotations/metadata; graph inference does not need truth. A peak list may be empty. Invalid masses, resolution and unsupported coordinate bounds are rejected.

Do not treat JSON physical `W` as raw precursor m/z. For a singly charged fragment observation f and neutral precursor W:

```text
H     = 1.007276466621 Da
water = 18.010564684 Da
W     = z * (precursor_mz - H)
b-coordinate = f - H
y-coordinate = W + H - f
terminal = W - water
```

Substitution of b=prefix+H or y=suffix+water+H gives prefix residue mass. Legacy approximate coordinates are `w-1`, `W-w`, endpoint `W-18`. The legacy ACD example and physical ML data use different explicitly marked conventions; do not mix them.

The graph contains `2k+2` nodes named `x0..xk,yk..y0`. Each node stores `(coordinate, name, original_peak_id, intensity)`. `x_i`/`y_i` remain the same original pair even under ties. Edges increase in coordinate, cannot directly join interpretations of the same observed peak, have positive gap **strictly below h**, and require an exact residue label within tolerance. Complete validation also prevents indirect same-peak reuse.

`delta` is full width in Da: `abs(sum(residue masses)-gap) <= delta/2 + 1e-8`. Supported `0<h<=400`, `0<delta<=2`; this is not ppm tolerance. Labels use exact summed tabulated residues, with separate I/L strings. The catalogue uses ceiling `ceil(h+delta/2)`; later candidate output, not label generation, is capped. There is no final hard global precursor-mass filter after combining individually tolerated edge labels; `mass_error_mean` describes the resulting residual. Investigate any future global mass constraint explicitly rather than assuming it exists.

Clean result keys: `M`, `paths`, `sequences`, `steps`, `graph`, `truncated`, `path_truncated`, `candidate_truncated`. Scored keys: `Q`, `parent`, `path`, `sequences`, `score`, `steps`, `graph`, `truncated`, `candidate_truncated`, `score_name`. Graph objects/tables are in-memory Python objects, not directly JSON-serialized full results.

### Clean Boolean M

M(i,j)=1 iff compatible left `x0 -> x_i` and right `y_j -> y0` arms cover exactly one interpretation of each required pair through the processed indices. Base `M(0,0)=1`; other cells initially zero. Set `M(1,0)` using `x0->x1` and `M(0,1)` using `y1->y0`. For j=2..k and i=0..j-2:

```text
M(i,j-1) & E(x_i,x_j)       => M(j,j-1)=1
M(i,j-1) & E(y_j,y_(j-1))   => M(i,j)=1
M(j-1,i) & E(x_(j-1),x_j)   => M(j,i)=1
M(j-1,i) & E(y_j,y_i)       => M(j-1,j)=1
```

Each update extends an arm while preserving compatible coverage. Store predecessor witnesses. A cross edge `x_i->y_j` joins arms; streaming backtracking sorts their edges, validates complete connectivity and checks exactly k distinct observed IDs.

Defaults: 100 paths, 100,000 recursive predecessor visits, 1,000 candidate strings. A budget can terminate enumeration and set flags. The visit budget does not bound table construction or every terminal-state scan. Path listing can otherwise be exponential.

### Scored Q

Q stores the best compatible partial-arm score while permitting omitted pair indices. Set `Q(0,0)=0`; all other entries `-inf`. For increasing j and i<j:

```text
Q(i,j) = max_p [Q(i,p) + s(y_j,y_p)]   for reachable predecessors p<j and y edges
Q(j,i) = max_p [Q(p,i) + s(x_p,x_j)]   for reachable predecessors p<j and x edges
Final  = max_(p,q) [Q(p,q)+s(x_p,y_q)] over reachable cross edges
```

One best parent per cell and one terminal cross edge yield one selected graph path. Finite negative/zero/positive edge scores are supported. No-path result has an empty path/candidate list and score zero; distinguish it by the empty path, not score alone. A connected-arm validator rejects an inconsistent reconstruction rather than guessing missing edges.

Default edge score is `1 + .01*min(endpoint intensities)`, treating auxiliary endpoint intensity as zero. `short_edge_score` is inverse minimum label length; `intensity_score` is `.5 + intensity(a)+intensity(b)`. These are teaching scores, not calibrated biological likelihoods.

Expand labels along the selected path using a bounded Cartesian product. Scored default is 100 strings. The frozen solver has one best path; this branch adds a separate experimental top-five union in `dp_scored_topk.py`, not a replacement. Several returned strings can be alternative labels on one path. Candidate order is not a validated top-1 biological ranking. I/L normalization maps I to L for grouping/evaluation only; candidate strings retain both.

### Correctness assumptions and complexity

Induct on the largest processed pair index: each extension preserves compatible arms; removing the final extension yields a recurrence predecessor. Maximization gives optimal substructure for Q. This reasoning assumes correctly ordered pairs/edges. It establishes graph feasibility or graph-optimal score, not a biologically unique answer, uncapped sequence exhaustiveness or experimental validity.

Pair sorting costs O(k log k). Graph discovery checks O(k squared) pairs plus label lookup/output. Let C_h denote the bounded ordered-label catalogue and B the returned labels per gap; indexing costs O(C_h log C_h), lookup O(log C_h+B), with cache and string-copy costs. M has O(k squared) transitions/table storage with bounded edge-query cost; Q takes O(kE+k squared) work and O(k squared) tables/parents, plus graph/labels and diagnostic logs. Logs can add successful-update-dependent storage. Enumeration is output-sensitive and potentially exponential before budgets. The optimized clean method from the paper is absent.

### Verified worked example

Legacy approximate W=307.0732, peaks [72.0371,175.0463]:

```text
node        x0       x1        x2        y2        y1        y0
coordinate  0        71.0371   132.0269  174.0463  235.0361  289.0732
M           j0 j1 j2
i0           1  0  0
i1           1  0  1
i2           0  0  0
```

M(1,0) follows A on x0->x1; M(1,2) extends D on y2->y0; cross edge x1->y2 contributes C. The reconstructed sequence is ACD. `python -m peptide_dp.example` prints the actual graph/table/backtracking. Physical `demo_clean.json` instead uses PEPTIDE and returns PEPTIDE/PEPTLDE.

## E. Implemented ML pipeline and exact artifact contract

Scientific question: given the spectrum and **returned scored-DP candidate set**, estimate the probability that the set contains the I/L-normalized reference under the evaluated distribution. ML does not replace DP, introduce answer-derived evidence or recover an absent sequence.

Pipeline: spectrum -> graph -> scored DP -> backtracking -> capped strings -> `extract_features` -> standardized linear score -> sigmoid -> confidence or scope/unavailability message. Ground truth is read only after sequencing for labels/eligibility/evaluation.

`peptide_dp/ml/confidence_model.json` is the single saved selected-model artifact. Its keys include `name=logistic`, `version=1.0`, `features`, `coefficients`, `intercept`, `means`, `scales`, `scope`, `target`. The 16 coefficients, means and scales have matching feature order. There is **no separate scaler pickle, joblib estimator, neural checkpoint, real-data model or fitted real calibrator**. Baseline model metrics are saved, but the fitted normalized-score/dummy model artifacts were not independently persisted; regenerate through the existing training script if needed, on a new branch/output copy.

Exact feature order and definitions (`features.py`):

| Index | Name | Definition |
|---:|---|---|
| 0 | `precursor_mass` | Input neutral W in physical scope |
| 1 | `peak_count` | Number of observed peaks |
| 2 | `spacing_mean` | Mean sorted adjacent observed-mass spacing, zero when absent |
| 3 | `spacing_std` | Population spacing standard deviation |
| 4 | `edge_density` | Edge count / max(1,n(n-1)/2), n=graph nodes |
| 5 | `isolated_fraction` | Fraction of nodes incident to no accepted edge |
| 6 | `path_peak_fraction` | Distinct observed IDs used / max(1,peak count) |
| 7 | `score` | Returned scored-path score |
| 8 | `normalized_score` | Score / max(1,path edge count) |
| 9 | `candidate_count` | Returned bounded string count |
| 10 | `length_mean` | Mean candidate residue length |
| 11 | `length_std` | Population candidate-length standard deviation |
| 12 | `mass_error_mean` | Mean absolute candidate residue mass minus graph terminal mass |
| 13 | `edge_ambiguity_mean` | Mean number of residue labels per selected path edge |
| 14 | `multi_residue_fraction` | Fraction of path edges whose shortest label has >1 residues |
| 15 | `truncated` | Numeric output-truncation indicator |

Graph node/edge counts are available but are not separately included in this saved model's feature vector. Do not invent additional features or reorder columns. Empty-list summaries are zero. Actual simulated noise/missing counts, seed, provenance, reference sequence and true length never enter features. Intensities are constant in synthetic generation; intensity-derived variation is not claimed as independent synthetic predictive evidence, although the built-in DP score uses supplied intensities.

Label y=1 means normalized reference in normalized returned candidates; y=0 means absent, including cap-induced absence. `strict_y` preserves exact-string matching. Empty outputs are recorded but excluded from classifier fitting/scoring and receive no GUI confidence. Changing the candidate cap, scorer or preprocessing changes the target/output distribution; do not reuse old probabilities without checking scope and calibration.

Training uses StandardScaler fitted on training rows only, then LogisticRegression with `max_iter=2000`, `random_state=252`. Full features compare C=.1 and 1; normalized-score-only baseline uses C=1. Constant baseline is training prevalence. Validation Brier selects C. Prefer score-only unless full logistic improves validation Brier by .002; choose prevalence if it is no worse. Selected full logistic uses **C=1.0**. The untouched synthetic test set is evaluated after selection. No forest, boosting or deep model was fitted in this baseline.

Exported inference is:

```text
z = intercept + sum_j coefficients[j] * (feature[j]-means[j]) / scales[j]
p = sigmoid(clip(z,-700,700))
```

`ml/inference.py` validates dimensions/finiteness/scales, handles missing/invalid model JSON and uses only the standard library. A model-looking sigmoid does not prove calibration: reliability curves, Brier and log loss were evaluated, without fitting a separate calibrator. Model absence leaves normal sequencing available.

GUI runs the solver on a worker and renders/predicts on its polling callback. Confidence requires physical convention, delta=.1, `default_score`, and at least one predicted candidate length in 5-10. Published experimental pilot inputs are suppressed using their exact `source` marker. **This is a limited guard, not automatic detection of all real or out-of-distribution spectra**; arbitrary newly pasted physical real data may lack that marker. Candidate-cap changes are also not comprehensively checked by the guard. Preserve the warning and investigate scope carefully on the new branch.

Recorded numerical training environment: Python **3.11.3**, NumPy **2.4.4**, SciPy **1.17.1**, scikit-learn **1.8.0**. Plot environment: Matplotlib **3.10.9**, Pillow **12.2.0**. PDF authoring used Python **3.12.14**, ReportLab **4.4.9**, pypdf **6.21.4**, Pillow **13.0.0**. Exact numerical pins are in `requirements-training.txt`; separate environment records are in `results/*_environment.json`. General `requirements.txt` ranges support ordinary authoring; its Pillow `<13` range differs from the preinstalled authoring Pillow 13.0.0 record. This is documented environment history, not a claim that all work occurred in one environment. Prepared inference does not require any numerical/authoring packages.

Seeds: synthetic group generation/shuffle 252; each group index i and variant v uses `252+i*10+v`; model fitting/bootstrap 252; 300 peptide-group bootstrap resamples. Existing experiment seed 252, clean random-DAG seed 252, scored random-DAG seed 101, actual simulated-graph seed 22. Synthetic features/groups are portable snapshots so the receiver need not retrain to inspect exact prior evidence.

## F. Dataset handoff: exact populations, provenance and requirements

### Synthetic mathematical dataset

Source: this project's corrected simulator, not experimental instrument spectra. Published exact feature/label table: `peptide_dp/data/handoff/synthetic_ml.jsonl.gz`, **1,302,988 bytes**, SHA-256 `0c6e98d4a13f52a4ba06495f38af5d7b6c0bed0a17061a84a3223d9f3c39bd12`. Restore it to the original ignored loader path with `python tools/restore_handoff_data.py`.

There are **17,500 rows, 3,500 distinct strict peptide truths and 3,500 I/L-normalized groups**. Lengths are uniformly selected from 5-10; letters are sampled using the insertion order of `AMINO_MASSES`. Normalized duplicates are rejected. Shuffle groups with the same RNG, assign partitions before generating five variants:

| Variant | Noise peaks | Missing cleavage count | Uniform mass-error half-range |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 1 | 2 | 0 | 0 |
| 2 | 5 | 1 | 0 |
| 3 | 8 | 2 | 0 |
| 4 | 4 | 1 | .01 Da |

Physical convention; alternating one b/y observation per retained cleavage; constant intensities; scored/default/delta=.1 and 100 candidates. Missing positions are sampled without replacement. Generation metadata records seed, positions, noise count, error, orientation and provenance. Raw synthetic peak arrays/candidate lists are **not** separately saved for every row; reproduce using `dataset.prepare` with the recorded group/variant configuration. Do not replace `missing_count` with explicit positions when replaying RNG calls: sampling consumes RNG state before peak/noise draws. Use the existing generator to avoid changing the data inadvertently.

JSONL row schema: `group`, `split`, `variant`, `truth`, `generation`, `features` (ordered named numeric values), `y`, `strict_y`, `empty`. Gzip preserves the original complete table. Regeneration is logically deterministic with the pinned setup; gzip timestamps/header metadata can change compressed bytes, so its published SHA identifies the frozen snapshot, not an assertion that every regenerated gzip has identical headers.

| Split | Peptide groups | Spectra | Empty outputs | Nonempty classifier rows | I/L positives including empty | Strict positives |
|---|---:|---:|---:|---:|---:|---:|
| train | 2,450 | 12,250 | 38 | 12,212 | 9,585 | 9,273 |
| validation | 525 | 2,625 | 10 | 2,615 | 2,030 | 1,975 |
| test | 525 | 2,625 | 9 | 2,616 | 2,061 | 2,001 |

Every variant of a normalized peptide stays in one split; intersections are asserted empty. Fitting/transforms see training only; C/selection see validation; test remains untouched. The target concerns a bounded returned set. No separate synthetic intensity realism or independent instrumentation is implied. Synthetic data are team-generated project artifacts; no standalone project redistribution license has been declared. They are supplied for the authorized team handoff, not relabeled as third-party experimental data.

### Public experimental sample and processed pilot

Pinned source:
https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/sample_data/sample_preprocessed_spectra.mgf

Published raw copy: `peptide_dp/data/handoff/casanovo_sample.mgf`, **283,459 bytes**, SHA-256 `8e0df940632be956f0e2a6bb079d6ae4a3ba25bb299d7be8e0d7cb361d4bccad`. Original ignored acquisition path: `peptide_dp/data/raw/casanovo_sample.mgf`. The acquisition script verifies the pinned hash. Upstream LICENSE text was checked against `peptide_dp/data/CASANOVO_LICENSE.txt`; the repository distributes this sample under Apache-2.0. Preserve that license/attribution for the raw sample and derivatives. Original species/run provenance and any broader original-experiment terms were not independently established; do not claim this convenience sample is an entire nine-species benchmark.

Upstream documentation: https://casanovo.readthedocs.io/en/latest/getting_started.html

Related paper: Yilmaz, Fondrie, Bittremieux, Oh and Noble, ICML 2022, https://proceedings.mlr.press/v162/yilmaz22a.html. We use their repository's small example; we do not run or require the Casanovo neural sequencer.

Raw format: MGF `BEGIN IONS` blocks; `PEPMASS` precursor m/z, `CHARGE`, `SEQ` reference annotation, scan/time and fragment m/z-intensity pairs. **128 acquired spectra, 120 distinct raw annotation strings** (including modified annotations). Only standard uppercase unmodified residue sequences are eligible. **25 spectra fail annotation eligibility**. Retain **103 spectra, 100 strict/normalized unique eligible peptides**. There is no real train/validation partition; all are a small external pilot. Three repeated-peptide spectra mean 103 rows are not 103 independent peptide groups.

Preprocessing uses precursor metadata to calculate neutral W, fixed admissible singly charged bounds `[water+H, W-water+H]`, positive intensities, strongest 40 observations (deterministic intensity/mass tie-breaking), mass sorting and intensity/max normalization. Truth never selects peaks. Eligible inputs contain 5,633 raw peaks: 66 fail bounds/intensity and 1,704 are dropped by the top-40 cap, leaving **3,863**. All original 128 spectra contain 6,929 peaks. Unknown fragment charge states, isotopes, losses and other ion types remain noise.

`peptide_dp/data/real_pilot.json` contains all 103 processed input dictionaries: W, physical mass model, peaks, intensities, source marker, scan, precursor charge, raw peak count and truth. `real_metadata.json` records source/hash/license/counts/exclusions. `demo_real.json` is one of these inputs, not a new independent spectrum.

`peptide_dp/data/handoff/real_ml_features.csv` is the handoff's frozen verification export: **103 rows**, 100 normalized groups, `external_test` split, source index/scan, truth, y, strict_y, empty, the exact 16 features and a column `synthetic_probability_diagnostic_only`. The last column is an uncalibrated diagnostic on nonempty rows; it is not an endorsed displayed real probability. The one empty row is retained with y=0 and no diagnostic probability. Use nonempty rows for comparison with `evaluation.json` (102 rows, 8 positives).

`tools/export_handoff_tables.py` replays the existing configuration, exports these tables and asserts the original real recovery/Brier; it does not fit or tune. Replay Brier differs from the saved NumPy result by approximately 3.4e-14 due to arithmetic ordering, within its 1e-12 verification tolerance. Frozen `ml/evaluation.json` is unchanged. Export requires the baseline Git object for provenance hashes; a source ZIP already contains the CSV and does not need to rerun that export.

The large Zenodo archive https://zenodo.org/records/6791263 was investigated (2,408,256,469 bytes) but not downloaded. MassIVE MSV000090982 and Casanovo dataset documentation were investigated. The target 500-2,000 usable spectra was not reached; the available small sample supported an explicitly limited external pilot. No larger archive, Casanovo neural weights, representative real test set or fitted real confidence model exists locally.

### What is needed when

| Task | Required artifacts |
|---|---|
| DP inference | Source modules and an input JSON; no labels/model/table/download |
| Saved confidence | Above plus `ml/confidence_model.json`, supported input scope; no sklearn |
| Inspect exact training data | Published synthetic gzip and `dataset_metadata.json` |
| Train the original configuration | Restore gzip to loader path, numerical dependencies, existing train script |
| Evaluate existing real pilot | `real_pilot.json`; feature CSV permits saved-model verification without preprocessing again |
| Recreate real preprocessing | Published raw MGF or pinned download, `real_data.py`, preserved license |
| Reproduce all original model comparisons | Existing training script recreates nonpersisted baselines; run only in a separate output copy/new branch |
| Author documents | Saved CSV/JSON/figures, ReportLab; optional Artifact Tool for editable PPTX |

## G. Verified baseline results and supporting files

The previous completion summary agrees with the actual saved artifacts. Values below retain full numeric precision where useful; classifier metrics describe the **recovery label**, not peptide top-1 accuracy.

| Synthetic nonempty test model | n / positives | Brier | ROC-AUC | PR-AUC | Log loss | Accuracy |
|---|---|---:|---:|---:|---:|---:|
| Full logistic (selected) | 2616 / 2061 | .09161265346640263 | .8962385966752779 | .9641943989066589 | .30297721753206175 | .8738532110091743 |
| Normalized-score logistic | 2616 / 2061 | .1659256798767766 | .5410051973370751 | .8063676186892609 | .5135187947478086 | .7878440366972477 |
| Training prevalence | 2616 / 2061 | .16715457400727396 | .5 | .7878440366972477 | .5168252260951245 | .7878440366972477 |

Selected test precision=.8886394252357431, recall=.9602134885977681, F1=.9230410447761194; confusion matrix rows true [0,1], columns predicted [0,1]: `[[307,248],[82,1979]]`. Group-bootstrap 95% Brier interval is `[.08309502395399272,.10194433101953851]` from 300 resamples. Calibration/coverage arrays, validation results and dependency versions are in **`peptide_dp/ml/evaluation.json`**. Empty test fraction is 9/2625 and is not hidden in classifier denominators.

Real pilot DP recovery is **8/103 strict and I/L-normalized**, with **one empty output**. On **102 nonempty outputs**:

| Synthetic-trained model | Brier | ROC-AUC | PR-AUC | Log loss |
|---|---:|---:|---:|---:|
| Selected logistic | .8487743859878865 | .7659574468085106 | .2504845426312818 | 8.491446368642922 |
| Normalized-score baseline | .43502092294582995 | .4893617021276596 | .09172163206992572 | 1.0833435766095825 |
| Synthetic training prevalence | .5713548128824272 | .5 | .0784313725490196 | 1.4350583786167415 |

No real-data model or real calibrator was trained. A moderately discriminating ranking does not rescue severe probability error. The GUI suppresses published pilot confidence, and the report describes domain-transfer failure rather than representative real validation.

Existing corrected DP experiments use 100 seeded peptides of length 5-8 for 17 settings. At noise-free delta=.01, candidate-set recovery is 100/100; at .1, 94/100 I/L and 93/100 strict with 13 capped outputs. With two added noise peaks, clean=0/100, scored I/L=93/100. With three missing cleavages, scored I/L=15/100. All settings, candidate counts, emptiness, caps and measured runtimes are in **`results/parameter_sweeps.csv`**, the Markdown companion and **`results/individual_trials.csv`** (1,700 rows). Charts named `*_accuracy.png` are candidate-set-recovery charts despite their retained filenames.

Test evidence: **21 unittest tests**, preserving original assertions; **200** independent random clean DAG comparisons (existing stress module), **1,000** signed-score scored comparisons and **100** simulated-graph comparisons (inside regression tests). These total 1,300 graph comparisons; do not add them again as separate tests or imply exhaustive verification of arbitrary graphs. `last_checks.txt`/`repo_verified.txt` retain prior full-run output. Handoff runs use captured output or in-memory redirection to avoid changing the frozen results CSV.

Prior actual Tk evidence: `results/gui_verification.json` reports confidence displayed, no error dialogs and zero pending playback callbacks; `deliverables/gui_verified.png` is the real screenshot. Sandbox Tcl initialization failed, while desktop execution outside the sandbox succeeded. `presentation_validation.json` records structural/layout/font/notes/import success, 14 slides and the final PPTX SHA. Machine-local diagnostic locations were redacted for portability without changing validation outcomes. Native PowerPoint application execution was not verified.

Submission materials: report **7 pages**, presentation **14 landscape slides** with substantive notes. The source ZIP is tested after clean extraction with site-packages disabled. `submission/package_verification.json` stores its actual current size/SHA/commands. Existing report/presentation/figures and model/evaluation bytes are preserved; the source ZIP is repackaged to include handoff data/docs, with the preceding local ZIP retained in ignored backup storage.

## H. Unresolved real-data problem: evidence versus hypotheses

**Confirmed baseline observations:** The real sample has low candidate-set recall (8/103), few positives and many wrong nonempty sets. Synthetic probabilities are strongly overconfident on that population; selected logistic Brier is worse than both required baselines. Source sample provenance is limited and only 100 eligible peptide groups exist. A separate experimental real-pilot model was fitted later on the branch; its grouped CV is worse than prevalence and does not justify real confidence claims.

**Supported implementation facts that may contribute, without establishing causation:**

- Real preprocessing assumes singly charged b/y interpretations and keeps only the strongest 40 admissible observations. Unknown fragment charges, isotope/loss peaks and missing cleavage evidence remain unresolved.
- Physical and approximate mass models coexist; default JSON without `mass_model` is approximate. A mislabeled input can therefore be interpreted under the wrong convention.
- Edge tolerance is absolute half-width, not ppm. Multi-edge label errors can accumulate; no final global precursor residual constraint filters candidates.
- Default score is largely edge count, with a small endpoint-intensity term. Synthetic intensities are all one; experimental intensity distributions differ.
- Scored DP selects one graph path and at most 100 label strings. It cannot recover a reference lying on another path or beyond a cap. The 400 Da edge ceiling prevents sufficiently large unsupported gaps.
- Training uses a simplified one-observation-per-cleavage generator, uniform noise, seeded random omission and limited mass errors, without instrument fragmentation/isotope/charge realism.
- Current confidence guards are narrow settings/marker checks, not a full out-of-distribution detector.

**Hypotheses requiring new-branch investigation:** incorrect/mismatched real metadata conventions for some records, unsupported fragment charges, top-40 loss of informative weak peaks, inappropriate tolerance, missing fragments, realistic noise composition, score preferences, wrong selected paths, cap-induced label misses, feature-distribution shift and calibration population shift. Do not state that one of these is the demonstrated sole cause. Independent conversion examples passed, so actual real metadata/ion composition should be audited rather than assuming a proven conversion bug.

Changing the classifier alone cannot make a reference appear in a candidate set that DP did not return. First inspect failed/successful real cases and separate path generation, label expansion, caps and confidence errors. Expand an appropriately licensed real dataset when practical, split by normalized peptide across all sources, and reserve independent model-selection/calibration/test groups. The examined current convenience pilot is not a fresh untouched future test set. Only after data/class counts and candidate recovery support it should real-only/mixed learning and real calibration be compared. The next prompt lists those future tasks; none is implemented in this handoff.

## I. Exact Windows PowerShell commands

### Clone, select the preserved branch and verify supplied data

```powershell
git clone https://github.com/KhaledMostafa11/Algo.git
Set-Location Algo
git switch review-and-bonus
git status --short --branch
python tools/restore_handoff_data.py
python tools/restore_handoff_data.py --verify-only
```

Restore validates frozen snapshot checksums and fills the two ignored legacy working paths. It refuses to overwrite a different existing dataset. Inspect/move a conflicting file deliberately instead of deleting it blindly.

### Environment setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install -r requirements-training.txt
```

If `py -3.11` is unavailable, install/register Python 3.11 or invoke an appropriate Python executable without hard-coding another person's machine path. Numerical training pins need Python 3.11+ compatibility. Basic DP/tests/saved-model inference use the standard library; Tk/Tcl must be present for the GUI. `python -m tkinter` checks desktop installation. No Casanovo/PyTorch/GPU installation is needed.

### Run CLI, GUI and existing model without fitting

```powershell
python main.py --file peptide_dp/data/clean.json --delta 0.1 --algo clean
python main.py --file peptide_dp/data/demo_clean.json --delta 0.1 --algo scored --confidence
python main.py --file peptide_dp/data/demo_real.json --delta 0.1 --algo scored --confidence
python main.py --gui
```

The default model loads automatically. Programmatic model loading:

```powershell
@'
import json
from pathlib import Path
from peptide_dp.dp_scored import solve_scored
from peptide_dp.ml.inference import predict_confidence
s = json.loads(Path('peptide_dp/data/demo_clean.json').read_text())
r = solve_scored(s, .1)
print(predict_confidence(s, r, .1))
'@ | python -
```

### Tests and existing saved evidence

```powershell
python -m unittest discover -s peptide_dp/tests -v
python -m peptide_dp.brute_force
python -m peptide_dp.run_all_checks
python -m peptide_dp.gui_smoke
Get-Content peptide_dp/ml/evaluation.json
Get-Content peptide_dp/results/parameter_sweeps.md
```

`run_all_checks` writes `results.csv`; `gui_smoke` writes a screenshot/receipt. For a strictly untouched baseline run them in a clean extraction/copy or use the handoff's captured verification. Do not stage runtime changes merely because a test regenerated timestamps. Historical GUI evidence and current non-GUI checks are labeled separately in `handoff/verification.json`.

### Reproduce existing data/experiments/evaluation later

These are **reproduction instructions for the receiver**, not operations performed as new experiments during handoff. Use a separate branch/output copy: they overwrite working model/results/documents.

```powershell
python tools/restore_handoff_data.py
python -m peptide_dp.real_data
python -m peptide_dp.ml.dataset --groups 3500 --seed 252
python -m peptide_dp.ml.train
python -m peptide_dp.experiments
python tools/export_handoff_tables.py
```

Restored raw MGF avoids a new spectrum download, although `real_data.acquire` still requests the small upstream license. If offline, use the already supplied processed pilot and preserved license. `ml.train` reproduces synthetic baselines/selection/test and the independent real evaluation; there is no separate evaluation-only CLI in the original code. To inspect/evaluate the selected model without retraining, use supplied frozen tables and model arithmetic, or run the verification export. Do not claim a nonexistent model-evaluation command or fitted real estimator.

### Regenerate final materials

```powershell
python tools/make_figures.py
python tools/build_content.py
python -m peptide_dp.make_documents
python tools/build_guides.py
python tools/build_audit.py
python tools/package_submission.py
```

Editable PPTX authoring is optional and requires an existing `@oai/artifact-tool` installation. The included PPTX is directly editable in PowerPoint; PDF regeneration only needs ReportLab. When the optional tool is available:

```powershell
# Set these to installations on YOUR machine; they are not baseline runtime dependencies.
$env:ARTIFACT_TOOL_ROOT = Read-Host 'Path to installed @oai/artifact-tool directory'
node tools/build_slides.mjs
$env:PRESENTATION_SKILL_DIR = Read-Host 'Path to presentation skill directory'
$env:RUNTIME_PYTHON = (Get-Command python).Source
$env:RUNTIME_NODE_MODULES = Split-Path (Split-Path $env:ARTIFACT_TOOL_ROOT -Parent) -Parent
node tools/finalize_slides.mjs
```

The private authoring package is not declared installable from the public pip requirements, and a fresh machine is not assumed to have it. This limits optional exact PPTX regeneration, not ordinary project execution or editability of the supplied file. Static study/audit wording must be reviewed if future settings/results change; not every narrative sentence is dynamically regenerated.

## J. Completed state and next investigation

Completed: corrected clean/scored DP and graph/mass/simulation/backtracking behavior, original and regression/stress tests, GUI, fixed demo inputs, exact synthetic feature/label data, public raw/processed pilot, lightweight model/inference, frozen experiments/evaluation, report/presentation, source ZIP, study guides, handoff documents and portable restoration/export utilities. Algorithms, model parameters, original numeric results and final report/presentation remain the frozen baseline.

Not completed/claimed: representative real-spectrum sequencing performance, calibrated real confidence, real-only/mixed training, a larger experimental benchmark, modification/deisotoping/fragment-charge support, a promoted/default Top-K method (the branch prototype is experimental), biological uniqueness, clinical validation, actual online presentation/Classroom upload, human uniqueness/authorship confirmation, or native PowerPoint application execution. No new forest/boosting/calibration implementation belongs to this handoff.

Next agent should first verify this baseline and create `real-data-improvements`, then audit actual real spectra and metadata/ion compatibility, diagnose where reference candidates disappear, and design fair grouped data/evaluation before fitting more models. Preserve frozen artifacts and compare future changes against them. Read `NEXT_AGENT_PROMPT.md` for the full authorized future-development brief.


### Latest real-pilot audit

On `real-data-improvements`, baseline tests and portable data/model checks pass. The new [`peptide_dp/results/real_failure_audit.md`](peptide_dp/results/real_failure_audit.md) records a frozen 103-spectrum diagnostic: default scored recovery is 8/103; neutral mass error is below 0.1 Da on all 103; the existing intensity score gets 12/103 on the same reused pilot; a relaxed graph reachability check supports at most 86/103 and deliberately does not enforce every DP path constraint. The clean M solver recovers none on this noisy pilot. These findings point to candidate generation/ranking and experimental ion handling as next investigation areas, but do not prove the cause or justify changing the default. No model was refit. Confidence model works offline with Python standard library only. The saved synthetic confidence remains disabled for real pilot spectra.

The portable export replay passed against frozen baseline commit `1962e12784d6399c1f1e31365061fce002d3d869`; source snapshot includes 16 ordered features, 3500 synthetic groups (2450/525/525), 103 eligible real spectra and the pinned MGF hash. The course statement was checked: all listed programming/report/presentation deliverables are present in the baseline; an actual class presentation and Classroom upload are outside repository verification.


### Bounded alternate-path experiment

A separate `peptide_dp/dp_scored_topk.py` prototype now unions candidates from the best five Q paths, capped at 100 total candidates. The default `solve_scored` and GUI are unchanged; the saved confidence model is intentionally out of scope for a multi-path union. Reproduction: restore the frozen dataset, then run `python tools/compare_topk.py`. Results are saved in `peptide_dp/results/topk_experiment.json`: on 2,625 synthetic test variants from 525 held-out peptide groups, candidate-set recovery increased from 2,061 to 2,213 rows, while any-variant group recovery increased 494 to 511. On the already examined real pilot, it increased from 8 to 16 of 103; the best-path recovery stayed at 8. The candidate cap was reached on 2,271 synthetic rows and 67 real rows. This does not establish a real-data improvement or top-ranked accuracy. Keep the prototype opt-in; next work should address candidate cap/ranking and independent experimental evaluation before considering default or GUI use. Regression suite now has 22 tests, including max_paths=1 parity and an exhaustive top-three small-graph check.

### Real-pilot model request completed

A later user request asked for a model trained on the prepared real data. To preserve the synthetic baseline, this was fitted as a second, explicitly experimental model rather than replacing `ml/confidence_model.json`. Run `python -m peptide_dp.ml.train_real_pilot` to reproduce it from the pinned `data/handoff/real_ml_features.csv`; the trainer uses only Python's standard library and checks the CSV SHA-256 before fitting. It excludes the one no-candidate row and the synthetic diagnostic-probability column, trains on 102 rows (8 positives across 8 groups), and keeps peptide groups together in four folds. Held-out grouped CV Brier is 0.08244 versus 0.07228 for the fold-training-prevalence baseline, so this model did not beat the simple baseline and is not calibrated. Do not describe its score as validated real confidence.

The model is `peptide_dp/ml/confidence_model_real_pilot.json`; grouped-CV results are `peptide_dp/results/real_model_evaluation.json`. `peptide_dp/ml/inference.py` exposes `predict_real_pilot_score`. The GUI now has a confidence-model selector; the real-pilot option is marked experimental, displays CV comparison, and flags known pilot scans as in-sample. The default synthetic model remains unchanged. `GUI_GUIDE.md` explains every field, panel, button and model message. Verification on this branch: 23 unit tests pass; `python -m peptide_dp.gui_smoke` exercised both synthetic confidence and the real-pilot in-sample warning. The user-run `run_all_checks` and GUI smoke also generated updated `peptide_dp/results.csv`, `deliverables/gui_verified.png` and `results/gui_verification.json`; these are local verification outputs, not changes to DP scoring.
