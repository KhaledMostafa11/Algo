# Final audit and official compliance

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


## Scope and Git boundary

Official source: `SBES 252 - Project 2.pdf`, two pages, copied byte-for-byte from the supplied PDF. DP remains the primary algorithm. Existing team modules, APIs, legacy examples and tests are the foundation. The team previously merged main at 1894e4e. This integration stays on final-gui-integration and performs no push or merge into main. See `git log --oneline` for local implementation/deliverable commits.

The statement calls GUI visualization mandatory. ML, real data, Top-K, modified-residue detection and the optimized clean algorithm are not mandatory statement requirements. The user separately requested the implemented lightweight confidence bonus and a real-data attempt.

The statement writes Saturday, 22/12/2026, 11:59 pm. December 22, 2026 is Tuesday. Preserve this source discrepancy and have the team confirm the intended deadline with the course. Do not silently change either component.

## Official requirement matrix

PASS is scoped to the evidence below. Human uniqueness, authorship, live delivery and actual Classroom submission remain unverified.

| Official requirement | Initial status | Identified problem | Modification | Final status | Evidence | Verification |
|---|---|---|---|---|---|---|
| Team idea unique | UNVERIFIED | Other teams are not visible | Team confirms uniqueness | UNVERIFIED | Statement p1; human confirmation | No software test can establish this |
| 1a biological/medical problem | PASS | Needs final limits | Clarify peptide identification scope | PASS | Report p1; PROJECT_GUIDE section 1 | Document review |
| 1a inputs and outputs | PARTIAL | Mass convention and candidate semantics unclear | Define physical/legacy conventions and bounded sets | PASS | peptide_dp/graph.py:52-69; report pp1-2 | Conversion and truth-independent tests |
| 1a why DP is appropriate | PASS | Expand shared-state explanation | Explain overlapping compatible arms | PASS | PROJECT_GUIDE section 5; presentation slides 5-7 | Source/document review |
| 1b well-defined subproblems | PARTIAL | Invariant assumptions violated by tied pairing | Repair pairing and state invariants | PASS | peptide_dp/graph.py:5-50; peptide_dp/dp_core.py:4-28 | Independent enumeration |
| 1b correct recurrence | PARTIAL | Signed-score reachability unsupported | Preserve M rules, use -infinity in Q | PASS | peptide_dp/dp_scored.py:21-43 | 1000 signed-score DAGs |
| 1b base cases | PARTIAL | Empty inputs and signed scores mishandled | Allow zero observations and true zero Q base | PASS | peptide_dp/dp_scored.py:21-43; test_single_and_empty | Single residue and no-path tests |
| 1b bottom-up table construction | PASS | No fundamental recurrence rewrite needed | Retain increasing-index construction | PASS | peptide_dp/dp_core.py:4-28; peptide_dp/dp_scored.py:21-43 | Brute-force comparison |
| 1b reconstruct solution | PARTIAL | Eager histories and graph metadata lost | Stream bounded histories; return computed graph | PASS | peptide_dp/dp_core.py:38-74; peptide_dp/dp_scored.py:45-65 | Path, metadata and cap tests |
| 1b complexity analysis | PARTIAL | Paper bounds overstated actual enumerator | Separate table, graph, labels, logs and output | PASS | Report p4; PROJECT_GUIDE section 5 | Source-based analysis |
| 1c complete functional program | PARTIAL | Mass/simulator/pairing bugs | Fix exact matching and model conventions | PASS within documented scope | peptide_dp/masses.py:46-50; peptide_dp/simulator.py:9-35 | Full tests and clean ZIP CLI |
| 1c clean documented consistent code | PARTIAL | Dense original code and missing setup | Preserve modules; add docstrings, guides, requirements | PASS | SOURCE_MAP.md; requirements.txt; README.md | Diff/source review |
| 1c DP computation | PASS | Preserve useful implementation | Retain M/Q core | PASS | dp_core.py; dp_scored.py | Randomized exhaustive checks |
| 1c backtracking visualization or printed steps | PASS | Improve validity and termination | Validate paths and terminate playback | PASS | peptide_dp/gui.py (current callbacks in SOURCE_MAP.md); example_output.txt | Live Tk callbacks and CLI |
| 1c multiple test cases | PASS | Only one peptide in original fixtures | Add clean/noisy/missing/ambiguous/real examples | PASS | data/demo_*.json; results/demo_expected.json | Demo manifest and test suite |
| 1c GUI visualization (mandatory) | UNVERIFIED | Tcl failed inside sandbox; playback loop | Run outside sandbox; fix layout/playback; thread solver | PASS for tested desktop actions | gui.py; gui_smoke.py; results/gui_verification.json | Actual Tk solve, confidence, Next/Previous, Play; screenshot inspected |
| 1d at least three correctness cases | PASS | Broaden beyond ACD | Preserve three fixtures and add regressions | PASS | tests/test_project.py; tests/test_regressions.py | Full check runner |
| 1d edge cases and errors | PARTIAL | Missing duplicate/mass/negative-score coverage | Add regression counterexamples and validation | PASS within documented input scope | tests/test_regressions.py | 28 tests plus subcases |
| 1d parameter comparisons | PASS counts; PARTIAL interpretation | Simulator defects and list-membership called accuracy | Rerun 1700 corrected trials with explicit metrics | PASS | results/individual_trials.csv; parameter_sweeps.csv | 17 settings x100 peptides |
| 1e report 5-7 pages and nine required topics | PARTIAL content; PASS length | Recurrences absent; stale results/diagram | Seven-page measured report with actual equations | PASS | deliverables/peptide_sequencing_report.pdf | Page count, text and all-page render review |
| 1f 10-15 minute presentation | PARTIAL preparation | Portrait pages; generic notes | 14 landscape slides and substantive timed notes | PASS prepared; live duration UNVERIFIED | presentation.pptx/PDF; PRESENTATION_GUIDE.md | All-slide render and rehearsal timing estimate |
| 1f small DP table illustration | PASS | Fix related graph labels | Verified ACD table and reconstruction | PASS | Presentation slide 6; report pp2-3 | example.py and table review |
| 1f live demo, results, challenges | PARTIAL preparation | GUI unverified and stale results | Verified GUI, offline fallback, final results/limits | PASS prepared; live delivery UNVERIFIED | DEMO_GUIDE.md; GUI image; slides 9-14 | Desktop smoke and document review |
| 2 code ZIP, PDF, PPT/PDF, short README | FAIL ZIP absent; PARTIAL others | No final portable package | Create submission directory and clean extraction test | PASS after package verification | submission/source_code.zip; package_verification.json | CRC, byte comparison and -S clean execution |
| 2 readable documented code | PARTIAL | Setup/dependencies and study material incomplete | Add source map, guide, QA, commands and requirements | PASS | README.md; PROJECT_GUIDE.md; SOURCE_MAP.md | Source review and reproduction checks |
| 2 Google Classroom submission | UNVERIFIED | No authorized classroom upload | Prepare package for team upload | UNVERIFIED / not performed | submission/ | Team must submit |
| 2 own solution / authorship condition | UNVERIFIED | Authorship cannot be established by automated tests | Preserve team foundation; require human review | UNVERIFIED | Statement p2; team review | Not an automated technical claim |

## Corrections and actual verification

Fixed inconsistent suffix observations; exact label generation/tolerance; paired ordering at ties; finite signed scores; graph metadata preservation; streaming backtracking and explicit limits; truthful candidate metrics; GUI responsiveness, table layout and animation termination. PROJECT_GUIDE section 7 explains original failure, fix and regression evidence.

- 28 automated tests (23 backend + five GUI adapter tests) pass, preserving original assertions.
- A storage-interrupted regeneration is guarded by compressed atomic dataset output and row/group/split manifest checks; incomplete data is rejected before fitting. The full dataset and evaluation were regenerated successfully.
- Existing independent clean check: 200 random DAGs, seed 252.
- Added independent scored check: 1000 DAGs with signed finite scores, seed 101.
- Added actual simulated graph comparison: 100 cases, seed 22.
- Legacy clean/missing/noisy expectations all pass for both algorithms.
- Actual desktop Tk verification: confidence displayed, no error dialogs, zero remaining playback callbacks. The initial sandbox Tcl failure was diagnosed; desktop execution succeeded outside it.
- Report: seven pages, every page rendered and reviewed. PPTX/PDF: 14 landscape slides; editable text/equations/diagram/table cells and substantive notes. Structural/layout/font/import checks passed. Native PowerPoint application execution was not tested.
- Package script verifies ZIP CRC and extracted file bytes, then runs the full suite and both synthetic/real CLI inference with site-packages disabled. The final receipt is outside the ZIP at submission/package_verification.json.

## Corrected DP experiment results

# Corrected parameter sweeps

100 peptides, seed 252; physical singly charged fragments. All recovery is candidate-set membership. No meaningful top-1 order is defined. Missing cleavages are randomly sampled with fixed seeds.

| Sweep | Setting | Strict / n | I/L / n | Empty | Mean candidates | Truncated | Seconds |
|---|---|---|---|---|---|---|---|
| delta | 0.01 | 100/100 | 100/100 | 0 | 4.77 | 0 | 0.209 |
| delta | 0.1 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.165 |
| delta | 0.5 | 90/100 | 91/100 | 0 | 26.10 | 13 | 0.213 |
| delta | 1.0 | 90/100 | 91/100 | 0 | 26.10 | 13 | 0.260 |
| noise_peaks | 0 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.060 |
| noise_peaks | 2 | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.089 |
| noise_peaks | 4 | 91/100 | 92/100 | 0 | 25.99 | 13 | 0.122 |
| noise_peaks | 6 | 90/100 | 91/100 | 0 | 25.91 | 13 | 0.186 |
| missing_ions | 0 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.059 |
| missing_ions | 1 | 81/100 | 83/100 | 0 | 55.09 | 37 | 0.046 |
| missing_ions | 2 | 58/100 | 60/100 | 4 | 78.07 | 65 | 0.030 |
| missing_ions | 3 | 13/100 | 15/100 | 27 | 71.00 | 68 | 0.020 |
| scoring | default | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.075 |
| scoring | short_edge | 96/100 | 97/100 | 0 | 26.50 | 13 | 0.091 |
| scoring | intensity | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.080 |
| algorithm_on_2_noise | clean | 0/100 | 0/100 | 100 | 0.00 | 0 | 0.062 |
| algorithm_on_2_noise | scored | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.078 |


These are candidate-set membership results, strict and I/L-normalized, not top-1 peptide accuracy. All 1700 individual trials retain counts, truncation and runtime. Synthetic spectra omit instrument fragmentation physics.

## ML and data evidence

Synthetic: 3500 I/L-normalized peptide groups, 17500 spectra, training/validation/test group counts 2450/525/525. Split before variants; no overlaps. Fit scaling on training only, select on validation Brier, evaluate untouched test. Empty test inputs: 9/2625; classifier test n=2616.

| Synthetic nonempty test model | Brier | Log loss | ROC-AUC | PR-AUC | Accuracy |
|---|---|---|---|---|---|
| normalized_score | 0.165926 | 0.513519 | 0.541005 | 0.806368 | 0.787844 |
| logistic | 0.091613 | 0.302977 | 0.896239 | 0.964194 | 0.873853 |
| constant_prevalence | 0.167155 | 0.516825 | 0.500000 | 0.787844 | 0.787844 |

Selected model: logistic. Peptide-group bootstrap 95% Brier interval: [0.08309502395399272, 0.10194433101953851]. Precision, recall, F1, confusion matrices, class balance, reliability/coverage curves and dependency versions are in ml/evaluation.json. The training population is nonempty DP outputs. Classifier accuracy predicts candidate-set recovery, not sequence top-1 correctness.

The model JSON supports offline standard-library inference. Exact scope: physical masses, delta=.1, default scored DP, predicted lengths compatible with 5-10. Unsupported settings and experimental pilot inputs suppress confidence.

Real source: https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/sample_data/sample_preprocessed_spectra.mgf. Downloaded 283459 bytes, SHA-256 8e0df940632be956f0e2a6bb079d6ae4a3ba25bb299d7be8e0d7cb361d4bccad. Annotated MGF SEQ field provides the reference. The repository distributes the file under Apache-2.0; preserve CASANOVO_LICENSE.txt. Original species/run provenance was not established here.

128 original spectra; 25 modified/unsupported annotations excluded; 103 eligible spectra. Of 5633 peaks in eligible inputs, 66 fail fixed mass/intensity bounds and 1704 are omitted by strongest-40 selection, leaving 3863. No reference sequence selects peaks. Precursor metadata supplies charge neutralization; unknown fragment charges/losses/isotopes remain noise. Independent tests verify conversion formulas.

Real pilot: 8/103 strict and I/L candidate-set recovery; one no-candidate output. On 102 nonempty outputs, logistic Brier=.848774, worse than normalized-score=.435021 and synthetic training prevalence=.571355. Logistic ROC-AUC=.765957 does not establish calibrated probability transfer. Zero overlap with training/validation peptide groups. No real or mixed fitting: eight positives in this small convenience pilot do not justify a reliable real model. The pilot falls below the requested initial 500-2000 target and is explicitly partial external evidence, not representative validation.

The 2.4 GB Zenodo archive and MassIVE/Casanovo documentation were investigated. The available pinned 283 KB convenience sample was preferred for practical acquisition. No multi-gigabyte dataset or model weights were downloaded.

## Remaining limitations and readiness

- Graph-optimal reconstruction does not guarantee the biological reference or unique sequence.
- I/L is mass-identical; incomplete evidence and capped output can omit the truth.
- Edge gaps are bounded below 400 Da; modified residues and explicit fragment charge/deisotoping are unsupported.
- The synthetic simulator and constant intensity distribution do not represent instrument physics.
- Real confidence generalization failed. A separate real-pilot fit now exists as an experiment; no calibrated real probability or clinical validation is claimed.
- The small real population is a convenience pilot; original species/run provenance and representative sampling are not verified.
- Live GUI callbacks were tested; every interactive operation and every possible desktop configuration was not tested.
- Prepared slide timing fits approximately 12-15 minutes including the demo; actual team delivery still needs rehearsal.
- Human uniqueness/authorship, course deadline clarification and Classroom upload remain external responsibilities.

The software and prepared package are ready for final team review and rehearsal within the documented teaching scope. This is not an assertion that the human/external requirements are complete.

## Deliverables and study order

- submission/source_code.zip: source, small assets, model, documentation and deliverables.
- submission/peptide_sequencing_report.pdf: seven-page report.
- submission/presentation.pptx and presentation.pdf: 14 landscape slides.
- Root PROJECT_GUIDE.md and SOURCE_MAP.md: explanation and final code references.
- Root DISCUSSION_QA.md: 54 implementation-specific discussion answers.
- Root DEMO_GUIDE.md and PRESENTATION_GUIDE.md: verified examples and speaker guidance.
- peptide_dp/last_checks.txt, results/, ml/evaluation.json and data/real_metadata.json: compact evidence.

Study masses -> simulator -> graph -> clean M -> scored Q -> brute-force tests -> real conversion -> features -> grouping/training -> inference -> GUI. SOURCE_MAP gives function line ranges.

## Experimental branch addition

`peptide_dp/dp_scored_topk.py` adds an opt-in bounded union of the best five scored Q paths. It preserves the original solver and GUI behavior. `python tools/compare_topk.py` reproduces the comparison in `peptide_dp/results/topk_experiment.json`: synthetic test candidate-set recovery rose from 2,061 to 2,213 rows across 525 peptide groups; the 103-spectrum real pilot rose from 8 to 16, while best-path recovery stayed 8. The 100-candidate cap was reached on 2,271/2,625 synthetic test rows and 67/103 real rows. This is a candidate coverage experiment, not a top-ranked accuracy or calibration result, and the real pilot is reused diagnostic data. The option is not promoted to the default, GUI, report or saved confidence model. The regression suite checks max-path-one parity and the top-three path scores against exhaustive enumeration on a small graph.

## Real-pilot model and GUI update

At the user's request, `python -m peptide_dp.ml.train_real_pilot` fits a separate standard-library logistic model from the pinned real feature CSV. It uses 102 nonempty rows, with 8 positive examples across 8 peptide groups. Four-fold peptide-group CV Brier is 0.08244; the fold-prevalence baseline is 0.07228. The fit does not beat that baseline, so it remains an experimental model score, not validated confidence. The original synthetic model and its results remain unchanged. The GUI model selector displays the real-pilot score only when that option is selected and marks pilot training scans in-sample. `GUI_GUIDE.md` documents every field, panel, button and score message. The updated smoke test checks both synthetic confidence and the real-pilot in-sample notice.

## Reproduction

Use root README exact PowerShell commands. Basic CLI, tests and saved-model inference run offline with the standard library. Tk is needed only for desktop visualization; scientific training/authoring dependencies are optional. Regenerate data before training, figures after experiments/evaluation, content/documents afterwards, then refresh guides/audit and package. The editable PPTX authoring tool is optional and is not required to run the delivered project.
