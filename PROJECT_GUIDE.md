# Project guide and discussion study roadmap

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


## 1. Biomedical background

An amino acid is a molecular building block. A peptide is an ordered chain of amino-acid residues joined by peptide bonds. Residue masses exclude terminal water. Neutral peptide mass equals the sum of residue masses plus water. A precursor is the intact peptide ion selected for fragmentation. A fragment ion is a charged product of breaking that peptide. A mass spectrum lists mass-to-charge (m/z) positions and intensities.

Tandem mass spectrometry selects a precursor, fragments many copies and measures product ions. Prefix b-ions and suffix y-ions provide partial sequence evidence. In the physical singly charged model, b=prefix+proton and y=suffix+water+proton. De novo sequencing reconstructs candidates directly from these masses without requiring the exact peptide in a reference database. This supports novel peptide characterization. Our program does not establish protein function, clinical diagnosis or physiological state.

Inputs are precursor mass W, fragment observations, a mass convention, tolerance delta and optional intensities. Outputs include a graph, DP table, paths, bounded candidate strings, a noisy-mode score and optional synthetic candidate-set confidence. Several candidates may be equally feasible. DP is appropriate because many compatible partial paths share the same endpoint subproblems.

## 2. Complete execution pipeline

```mermaid
flowchart TD
  A[JSON, pasted masses or simulator] --> B[Validate masses and convention]
  R[Experimental annotated MGF] --> S[Metadata-only conversion and fixed peak filter]
  S --> B
  B --> C[Complementary NC-spectrum graph]
  C --> D[Bottom-up clean M or scored Q]
  D --> E[Backtracking and path validation]
  E --> F[Bounded residue-label expansion]
  F --> G[Candidates, scores, truncation flags]
  G --> H[Optional inference-only features]
  H --> I[Synthetic confidence or scope warning]
  G --> J[CLI or Tkinter visualization]
  I --> J
```

For training only, annotations create recovery labels after DP finishes. Truth never selects peaks, adds graph edges, ranks candidates or enters feature extraction. The prepared GUI needs neither network access nor ML libraries.

## 3. Repository structure

```text
main.py                         CLI/GUI launcher
requirements.txt                optional training and authoring dependencies
SBES 252 - Project 2.pdf         unchanged official statement
peptide_dp/
  masses.py                     exact residue sums and constants
  simulator.py                  reproducible mathematical spectra
  graph.py                      identity-preserving complementary graph
  dp_core.py                    clean table, streaming paths, label expansion
  dp_scored.py                  scored table and validated best graph path
  brute_force.py                independent clean enumerator/random DAGs
  real_data.py                  pinned MGF acquisition and physical conversion
  main.py, gui.py                interfaces and real Tk callbacks
  ui_kit.py                     supplied visual theme/cards/sprites only
  gui_bridge.py                 validated fields, logged replay, saved evaluation
  dp_scored_topk.py              opt-in bounded multi-path union (not GUI default)
  gui_smoke.py                   optional actual desktop verification
  tests/                        original assertions and regression comparisons
  ml/                           features, grouped data, training, JSON inference
    train_real_pilot.py          separate exploratory grouped-CV pilot fit
    confidence_model_real_pilot.json  preserved experimental artifact
  data/                         legacy examples, physical demos, processed pilot
  results/                      measured CSVs, charts and GUI receipt
  deliverables/                 final report, PPTX/PDF and verified GUI image
  experiments.py                corrected synthetic sweeps
  make_documents.py             report and presentation PDF generation
tools/                          figures, content, PPTX and package preparation
```

Ignored raw downloads, synthetic feature rows, build renders, virtual environments and submission packages are not source files. The final ZIP excludes these heavy or temporary artifacts.

## 4. Important code: what enters, what happens, what comes out

| File and function | Inputs and outputs | Important behavior and connections |
|---|---|---|
| masses.sequence_mass | Sequence to residue mass | Excludes terminal water; shared by simulator, features and tests |
| masses._catalogue / _labels | Bounded ceiling/query to exact labels | Enumerates ordered strings and binary-searches exact summed masses |
| simulator.simulate_spectrum | Peptide, noise/missing/error settings and seed to spectrum | Offers one model-consistent orientation per cleavage, plus evaluation metadata |
| graph.SpectrumGraph / build_graph | Spectrum and tolerance to ordered graph | Preserves peak IDs; deterministic pair ordering; caches edge labels |
| dp_core.compute_M | Graph to Boolean table and logs | Four bottom-up clean recurrence extensions and predecessor witnesses |
| dp_core.backtrack_M | Computed graph/table to bounded paths | Streams predecessor histories with output and work limits |
| dp_core.validate_path | Graph/path to Boolean | Checks endpoints, edges and actual peak-identity uniqueness |
| dp_core.path_to_sequences | Valid path to bounded strings | Cartesian product of exact edge labels; reports truncation |
| dp_core.solve_clean | Spectrum to clean result dictionary | Returns original computed graph and its metadata |
| dp_scored.compute_Q / backtrack_Q | Graph and scorer to table/parents/best path | Negative-infinity reachability supports signed finite scores |
| brute_force.brute_paths | Small graph to exhaustive clean path set | Independent ground-truth comparison for graph feasibility |
| real_data.convert_spectrum | MGF metadata/peaks to physical input | Neutralizes precursor and filters using metadata/intensities only |
| ml.features.extract_features | Spectrum/result to 16 numeric features | Never reads truth or generation metadata |
| ml.dataset.prepare | Group count and seed to feature rows/manifest | Splits I/L-normalized groups before generating variants |
| ml.train.train | Prepared rows to models and evaluation | Training-only scaling, validation selection, untouched test evaluation |
| ml.inference.predict_confidence | Spectrum/result/model to probability or message | Standard-library JSON arithmetic; checks supported scope |
| gui.run_gui | User entries to visualization | Worker solves off the Tk thread; main thread renders results |

Exact final function line ranges are generated in `SOURCE_MAP.md`. Follow a call from `main.main` to a solver, graph, table, backtracking and output. Study scientific and algorithmic functions before GUI boilerplate.

## 5. Dynamic programming in depth

### Exact masses and tolerance

`sequence_mass` sums monoisotopic residues. `_catalogue` recursively enumerates every ordered string up to the bounded edge ceiling. The shortest residue is about 57 Da, keeping the supported 400 Da catalogue small. `_labels` uses binary search around the exact gap. Acceptance is:

```text
abs(label_mass - gap) <= delta/2 + 1e-8 Da
```

Delta is a full tolerance width, not a ppm value. The epsilon handles floating-point representation. No per-residue bin rounding or hidden label cap occurs. I and L remain distinct strings with the same mass. Supported h is at most 400 Da and delta is in (0,2]. Increasing the ceiling arbitrarily would make ordered-label enumeration expensive. Candidate caps apply after graph label construction.

### Simulator and complementary graph

The simulator accepts explicit or seeded random missing positions, added uniform noise, bounded mass error, orientation and mass convention. It emits constant intensities and separate truth/generation metadata. It is a mathematical teaching simulator, not an instrument acquisition model. One orientation per cleavage avoids counting complementary observations twice. Single-residue peptides legitimately have zero internal fragments.

Legacy approximate coordinates are w-1 and W-w, ending at W-18. Physical coordinates are f-H and M+H-f, ending at M-water. Here H=1.007276466621 and water=18.010564684 Da. Precursor m/z converts to neutral M=z*(m/z-H). Substituting b=prefix+H or y=suffix+water+H gives prefix residue coordinates directly. Independent ACD calculations verify the conversion in the tests.

Every peak ID is stored on both interpretations. Low coordinates are sorted with an identity tie-break and high coordinates reverse the SAME pair order. Thus x_i and y_i remain complementary even at ties. Edges increase in coordinate, have positive gap below 400 Da and accepted residue labels. Direct same-peak edges are forbidden. Complete path validation also prevents indirect reuse of a peak.

### Clean Boolean table M

M(i,j)=1 means compatible arms x0 to x_i and y_j to y0 cover exactly one of each required complementary pair through max(i,j). Start M(0,0)=1 and other cells zero. Initialize M(1,0) and M(0,1) from their edges.

For j=2..k and i=0..j-2:

```text
M(i,j-1) and E(x_i,x_j)       => M(j,j-1)=1
M(i,j-1) and E(y_j,y_(j-1))   => M(i,j)=1
M(j-1,i) and E(x_(j-1),x_j)   => M(j,i)=1
M(j-1,i) and E(y_j,y_i)       => M(j-1,j)=1
```

Each transition extends an arm while covering the next required pair. Multiple later extensions reuse an earlier compatible endpoint state: these are overlapping subproblems. M answers feasibility rather than optimizing a numerical score.

### Scored table Q

Q uses compatible arm endpoints while allowing pair indices to be omitted. Set Q(0,0)=0 and unreachable states=-infinity. For increasing j and i<j:

```text
Q(i,j) = max_p [Q(i,p) + s(y_j,y_p)] over reachable y edges, p<j
Q(j,i) = max_p [Q(p,i) + s(x_p,x_j)] over reachable x edges, p<j
Final = max_(p,q) [Q(p,q)+s(x_p,y_q)] over terminal cross edges
```

One best parent per state suffices for one optimal graph path. Ties select a deterministic first witness. Optimal substructure means a worse compatible partial score cannot improve an identical continuation with the same endpoints.

Default score is one point per supported edge plus a small minimum-intensity bonus; endpoint intensity is zero. The short-label score uses minimum residue-string length. These are teaching preferences, not probabilities or calibrated fragmentation likelihoods. All finite signed scores are supported.

### Backtracking and output limits

M stores predecessor witnesses and streams histories. Its defaults are a 100-path limit, 100,000 predecessor-visit budget and 1,000 candidate strings. Q stores one best parent and expands at most 100 strings on its chosen path. Explicit flags report possible truncation. Default scored solving remains one-path; `dp_scored_topk.py` provides a separate experimental bounded union. Budgets constrain enumeration, not construction of the DP table.

### Correctness and complexity

Induct on the largest processed index. Each transition preserves compatible arms and the pair invariant. Removing the final arm extension yields one of the predecessor forms. Maximization gives the analogous scored argument. These proofs assume correct edges and complementary ordering, now covered by regressions. Complete reconstruction validates endpoints, edges and peak identities.

This establishes graph feasibility or graph-optimal score, not biological uniqueness or recovery after caps. Let k be peak count, V=2k+2 and E accepted edges. Pair sorting costs O(k log k). Edge discovery checks O(k squared) pairs plus exact label output. M costs O(k squared) time/space with bounded edge queries. Q takes O(kE+k squared) work and O(k squared) table/parent space. Catalogue indexing and diagnostic logs add costs. All-path output may be exponential. Chen's optimized clean algorithm is not implemented.

### Verified ACD example

For approximate W=307.0732 and peaks [72.0371,175.0463]:

```text
node       x0       x1        x2        y2        y1        y0
coordinate 0       71.0371   132.0269  174.0463  235.0361  289.0732

M      j0 j1 j2
i0      1  0  0
i1      1  0  1
i2      0  0  0
```

The A edge x0->x1 marks M(1,0). The D edge y2->y0 marks M(1,2). Cross edge x1->y2 contributes C, joining ACD. `example_output.txt` is generated from final code. The physical PEPTIDE example is the longer confidence demonstration.

## 6. Machine learning in depth

ML predicts whether the scored candidate set contains the I/L-normalized reference. It never generates, corrects or reranks sequences. Strict membership is also evaluated. Empty sets receive no confidence; their frequency is reported outside classifier metrics.

3,500 distinct I/L peptide groups of length 5-10 produce five seeded conditions each: 17,500 spectra. Conditions span clean/noisy/missing evidence and one small-error condition. Intensities remain constant. Split groups before variants: 2,450 training, 525 validation, 525 test. No peptide group overlaps. Nine empty test outputs leave 2,616 nonempty classifier test rows.

The 16 inference features describe precursor mass, peak count and spacing, graph density/isolation, used-peak fraction, score/normalized score, candidate count/length variation, candidate mass residuals, label ambiguity, multi-residue edges and truncation. Truth, true length, actual missing/noise counts, seed and provenance are excluded.

Standardization fits training rows only. Compare constant training prevalence, a logistic normalized-score baseline and full logistic regression. Two C values use validation Brier; full features must improve by .002 over the simpler score model. The test set remains untouched. Logistic regression combines weighted standardized evidence and applies a sigmoid. A sigmoid does not prove calibration, so held-out reliability is evaluated. No GPU or deep learning is used.

JSON exports coefficients and scaling for standard-library offline inference. Missing models leave DP operational. Confidence requires physical convention, delta=.1, default scored mode and supported predicted lengths. Experimental sample inputs suppress percentages because external testing showed overconfidence.

ROC-AUC measures ranking; PR-AUC emphasizes positives. Brier measures squared probability error; log loss penalizes confident errors. Accuracy/precision/recall/F1 classify the recovery label at .5, not a peptide string. Reliability curves compare predicted probability with observed recovery. Coverage curves keep the most confident fraction of nonempty sets. A 300-repeat peptide-group bootstrap preserves correlation among variants.

### Real experimental data

The pinned Casanovo example contains 128 annotated MGF spectra. Excluding 25 modified/unsupported annotations leaves 103 spectra and 3,863 retained peaks. Only 283,459 bytes were downloaded. The investigated Zenodo archive is 2.4 GB and was not downloaded. This convenience pilot falls below the 500-2,000 target; original species/run provenance was not established here. Preserve the Apache-2.0 license and attribution in `data/CASANOVO_LICENSE.txt` and `real_metadata.json`.

Preprocessing neutralizes precursor m/z from metadata charge, applies fixed mass bounds, retains the strongest 40 peaks and normalizes intensity. It never uses truth to select b/y evidence. Unknown fragment charges, losses and isotopes remain noise. Annotation use is limited to eligibility and labels. The frozen baseline kept the pilot external. A later user-requested experimental logistic fit used the 102 nonempty pilot rows; grouped CV Brier was 0.0824 versus a 0.0723 prevalence baseline, so it is not a reliable real confidence model.

## 7. Original issues and corrections

| Issue | Correction | Verification |
|---|---|---|
| Suffix used W-suffix | Model-specific consistent b/y observations | All orientations recover ACD |
| Rounded bins omitted AA/ACD | Exact ordered-label index | Exact and independent short-string tests |
| Labels outside tolerance | Exact sum matching | Boundary and false-label tests |
| Coordinate ties broke pairing | Reverse identical pair order | Duplicate counterexample and enumeration |
| Zero reachability blocked negative scores | -infinity and true zero base | 1,000 signed-score comparisons |
| Returned graph rebuilt | Preserve computed graph/parents | Re-backtracking parity |
| Histories materialized exponentially | Streaming and explicit budgets | Work/candidate-limit tests |
| Short-edge score counted labels | Minimum residue-label length | Source and sweep comparison |
| Play never terminated | Stop at final step | Live Tk receipt: zero pending callbacks |
| Solving blocked Tk | Worker plus main-thread polling | Actual confidence display test |
| Misleading accuracy terminology | Strict/I-L candidate-set recovery | Per-peptide CSVs |
| Stale figures and results | Regenerate from measured artifacts | Final PDF/PPTX inspections |

Useful original modules, function names, tests, legacy examples and GUI/CLI features remain the foundation. Physical mass support adapts graph inputs without replacing DP. A bounded experimental Top-K path union exists separately; the default solver remains one-path.

## 8. Understand final results

See `peptide_dp/results/parameter_sweeps.md` for every measured row and runtime. Each sweep has 100 peptides. At delta=.01 noise-free candidate-set recovery is 100/100. At delta=.1 it is 94/100 I/L-normalized with 13 capped outputs. Two noise peaks yield 0/100 clean and 93/100 scored recovery. Three missing cleavages yield 15/100 scored recovery. Wider tolerances and missing evidence admit ambiguity and increase truncation. No meaningful top-1 ordering is asserted.

On 2,616 nonempty synthetic test rows, logistic Brier=.091613, ROC-AUC=.896239, PR-AUC=.964194 and classifier accuracy=.873853. Constant prevalence Brier=.167155; normalized-score Brier=.165926. The group-bootstrap 95% Brier interval is approximately .083-.102. Full precision/recall/F1, confusion matrices, class balance, reliability and coverage are in `ml/evaluation.json`.

The real pilot recovered 8/103 references; one output was empty. On 102 nonempty outputs, the synthetic logistic Brier=.848774, worse than constant prevalence=.571355 and normalized score=.435021. Its ROC-AUC=.765957 does not rescue poor probability calibration. The separate pilot-trained model has four-fold grouped CV Brier=.0824, worse than its .0723 fold-prevalence baseline. Confidence filtering does not increase DP generation capability. No clinical or representative experimental validation follows.

## 9. Run and reproduce

Use the exact PowerShell commands in root README. `run_all_checks` preserves original assertions, runs the regression suite and clean stress tests, then evaluates three fixed examples. `unittest discover` includes signed-score and actual-spectrum exhaustive comparisons. `gui_smoke` opens a real window and saves a verification receipt and screenshot. Dataset generation precedes retraining; plots and content follow experiments/evaluation; PDFs and the ZIP follow content.

The prepared project works offline without raw MGF, feature rows, sklearn or the optional PPTX authoring engine. PDF regeneration uses ReportLab. Optional editable-PPTX regeneration uses `tools/build_slides.mjs` with an existing Artifact Tool installation indicated by `ARTIFACT_TOOL_ROOT`.

## 10. Discussion priorities

**High:** mass tolerance/catalogue; simulator conventions; graph pair ordering; compute_M/backtrack_M; compute_Q/backtrack_Q; validate_path; the ACD table. Derive states and transitions and state assumptions.

**Medium:** independent exhaustive tests; real_data.convert_spectrum; ML features, group splitting, training selection and JSON inference. Explain leakage boundaries and failed real-domain calibration.

**Low:** repetitive Tk layout, CLI formatting, bitmap fallback charts, ReportLab layout, package and PPTX utilities. Know their roles and commands without memorizing boilerplate. `SOURCE_MAP.md` gives final function line ranges.

## References

- Chen et al. 2001: https://arxiv.org/abs/cs/0101016
- Yilmaz et al. ICML 2022: https://proceedings.mlr.press/v162/yilmaz22a.html
- Casanovo sample: https://casanovo.readthedocs.io/en/latest/getting_started.html
- Download hash/license: `peptide_dp/data/real_metadata.json`
- Logistic regression/calibration: https://scikit-learn.org/stable/
