# Presenter guide: final HTML presentation

Primary deck: submission/Peptide_Sequencing_Presentation.html. 16 slides, 16:9, fully offline.
Target: 13 min 20 sec of content + about 20 sec of handoffs = 13 min 40 sec. The live demo is included, not additional. Actual rehearsal timing remains unverified.

| Presenter | Slides | Content time | Focus |
|---|---|---|---|
| Member 1 | 1–3 | 2:30 | Biomedical background and problem definition |
| Member 2 | 4–6 | 2:40 | Pipeline and graph construction |
| Member 3 | 7–9 | 2:50 | DP rationale and formulations |
| Member 4 | 10–12 | 2:40 | Table execution, backtracking and verification |
| Member 5 | 13–16 | 2:40 | Experiments, live demo, limitations and an optional confidence model |

## Presentation controls

Open the HTML directly in Edge/Chrome/Firefox. Arrow keys or Space move slides. Home/End jump to the beginning/end. On slide 10, use its Previous/Next update/Reset buttons for the actual DP trace. N toggles presenter notes, F toggles fullscreen, P opens print. Navigation buttons and progress are always available. Escape exits fullscreen. Notes are also embedded offline in the HTML.

Print uses one complete 16:9 slide per page and the final DP table. Enable background graphics in the browser print dialog if needed. Existing 14-slide PPTX/PDF remain unchanged; this guide describes the new HTML. Legacy timed notes remain in slide_content.json and the native PPTX notes.

## Code discussion split

Each member should be ready to explain the files in their row, trace one example through the code, and answer one question about the limits of that part. Names can be added once the team agrees on them.

Printable copy: [Code discussion assignments PDF](peptide_dp/deliverables/code_discussion_assignments.pdf). Rebuild it with `python tools/build_code_discussion_pdf.py`.

| Member | Files | What to explain |
|---|---|---|
| 1 | `peptide_dp/masses.py`, `simulator.py`, `real_data.py` | How residue masses and tolerances work; how a spectrum is simulated or converted from the experimental MGF; what preprocessing keeps or removes. |
| 2 | `peptide_dp/graph.py` | How each observed peak creates complementary prefix/suffix nodes; how edges get residue labels; why repeated observations and I/L ambiguity matter. |
| 3 | `peptide_dp/dp_core.py`, `dp_scored.py`, `dp_scored_topk.py`, `brute_force.py` | The clean M table, scored Q table, backtracking, the optional Top-K experiment, and how small cases are checked independently. |
| 4 | `peptide_dp/main.py`, `gui.py`, `gui_bridge.py`, `ui_kit.py`, `gui_smoke.py` | How input reaches the solver; how the graph, candidates and DP trace are shown; how the interface validates edits and handles playback. |
| 5 | `peptide_dp/ml/`, `experiments.py`, `run_all_checks.py`, `tests/`, `tools/` | What candidate-set confidence means, how model evaluation and parameter sweeps work, what the tests cover, and how the project materials are built. |

**Simple flow for the discussion:** Member 1 explains the spectrum and mass rules; Member 2 turns it into a graph; Member 3 solves the graph; Member 4 shows the result in the program; Member 5 explains the evaluation and optional confidence estimate. The model estimates whether the reference is somewhere in the returned candidate set; it does not create or sequence candidates.

## Slide 1: De Novo Peptide Sequencing from Tandem Mass Spectra Using Dynamic Programming

**Member 1 · 30 seconds**

Our question is how fragment masses can reveal an unknown peptide sequence. We turn the spectrum into a graph, solve compatible partial paths with dynamic programming, and reconstruct bounded candidate sequences. Our program exposes the table and backtracking so we can explain every stage.

**Understand:** State the project question. DP is the core algorithm. Member labels are placeholders because team names were not verified.

**Evidence:** Official SBES 252 project statement; final project report, pp. 1–7

## Slide 2: From a peptide to a tandem mass spectrum

**Member 1 · 60 seconds**

An amino acid is a building block and a peptide is an ordered chain. Residue masses exclude terminal water. The mass spectrometer selects an intact charged precursor and fragments many copies. Prefix b-ions and suffix y-ions offer partial sequence evidence. The schematic only explains the process. Real observations include ion charges and many other products, so raw m/z needs the declared mass convention.

**Understand:** Peptide versus residue; neutral mass versus m/z; precursor; product ion; b/y orientation.

**Evidence:** Project report §1–3; masses.py; real_data.py

## Slide 3: The reconstruction problem

**Member 1 · 60 seconds**

We know masses, not the sequence. The output is a set of explanations, and a valid graph path need not identify one unique biological peptide. Missing cleavage evidence can create multi-residue edges. Isoleucine and leucine cannot be distinguished by this mass evidence alone. De novo identification supports protein characterization and novel-sequence studies; this teaching project has no clinical validation.

**Understand:** Inputs/outputs; candidate-set recovery versus unique identification; noise/missing evidence; I/L ambiguity.

**Evidence:** Project report §1–2 and §8; PROJECT_GUIDE.md §1

## Slide 4: The complete sequencing pipeline

**Member 2 · 45 seconds**

Prepared JSON or the simulator enters shared validation and graph construction. Clean mode computes M; noisy mode computes Q. Backtracking gives paths, and label expansion produces strings. The desktop renders the actual returned objects. Real data is prepared with metadata and intensity rules before solving. Reference annotations only determine eligibility and later evaluation labels.

**Understand:** Shared backend; metadata-only preprocessing; no ground-truth leakage.

**Evidence:** graph.build_graph; dp_core.solve_clean; dp_scored.solve_scored; real_data.convert_spectrum

## Slide 5: NC-spectrum graph construction

**Member 2 · 65 seconds**

For physical inputs f minus proton mass is a b interpretation. W plus proton mass minus f is a y interpretation. The backend sorts low and high interpretations together and retains original peak IDs, including ties. A directed edge must increase in mass, avoid reusing a peak identity and match an exact summed residue mass within half the full tolerance width. Exact multi-residue labels are allowed below the supported 400 Da ceiling.

**Understand:** Pair identity versus node order; H/water; full tolerance width; exact mass sums; directed acyclic graph.

**Evidence:** graph.py: SpectrumGraph and build_graph; masses.py: constants and labels_for_mass; Chen et al. (2001)

## Slide 6: A spectrum becomes a labeled graph

**Member 2 · 50 seconds**

Here we deliberately use the existing tiny approximate-model example, not a physical spectrum. Each observation generates low/high coordinates. Read the labeled path: the first gap matches A, the middle matches C, and the last matches D. The x1/y1 pair belongs to the first observed peak, and x2/y2 to the second. We choose x1 and y2, using each observation once.

**Understand:** Compute coordinates/gaps; identify complementary pairs; keep legacy and physical conventions separate.

**Evidence:** example.py; actual solve_clean output embedded at build time; AMINO_MASSES

## Slide 7: Why dynamic programming?

**Member 3 · 45 seconds**

Brute force repeats work across paths. Dynamic programming keeps the boundary information needed to continue compatible left and right arms. M answers whether a state is reachable, while Q retains the best score for that state. Because extensions depend on the state, we can reuse the result. This speeds state computation but does not make unrestricted output enumeration cheap.

**Understand:** Overlapping subproblems; feasible versus optimal state; state computation versus output complexity.

**Evidence:** dp_core.compute_M; dp_scored.compute_Q; brute_force.py

## Slide 8: Clean DP: compatible arms and four extensions

**Member 3 · 65 seconds**

M records compatible left and right arms. It covers every peak index up to the larger index exactly once. The empty arms make M zero-zero true. The j equals one extensions are seeded explicitly. The four rules extend either arm while preserving compatibility. The Boolean table is built bottom-up in increasing maximum index. Complete backtracking additionally checks that every observed peak is used once.

**Understand:** State invariant; all four rules; j=1 seeds; bottom-up order; exactly-one coverage.

**Evidence:** dp_core.compute_M and validate_path(exactly_one=True); project report §4; Chen et al. (2001)

## Slide 9: Scored DP: omit noise and maximize support

**Member 3 · 60 seconds**

The noisy solver can skip unsupported peak pairs. Q uses negative infinity for unreachable states so even signed finite scorers work. For each larger index, extend either arm using accepted edges and reachable states. Default scoring rewards an edge plus a small intensity bonus. A final cross edge joins the arms. The best graph score chooses one path, not a uniquely correct biological sequence.

**Understand:** Q recurrence and index domains; −infinity versus zero; finite scores; final join; one best graph path.

**Evidence:** dp_scored.compute_Q, default_score and backtrack_Q; project report §4

## Slide 10: Build the actual M table, one update at a time

**Member 4 · 60 seconds**

Initialize M zero-zero to one. Press Next update: x0 to x1 adds A and sets M one-zero. Press again: the y2 to y0 edge adds D to the right arm and sets M one-two. The C cross edge joins x1 to y2. We reconstruct ACD. The table contains successful reachability updates, not counts of peptides. Previous and Reset let us revisit the exact same solver trace.

**Understand:** Explain each cell and predecessor; identify which edge belongs to each arm; final cross-edge join.

**Evidence:** Generated from solve_clean({W:307.0732, peaks:[72.0371,175.0463]}, δ=.1); dp_core.compute_M

## Slide 11: Backtracking turns compatible arms into candidates

**Member 4 · 45 seconds**

Read the stored witnesses backwards, but order their edges by mass to obtain a connected path. C is the cross edge that joins the A left arm to the D right arm. Path validation checks endpoints, accepted edges and original observation identities. The larger clean demo returns PEPTIDE and PEPTLDE because the I/L masses coincide. Multiple strings can come from a single graph path.

**Understand:** Predecessor witnesses; cross-edge join; path validation; label expansion; I/L; truncation.

**Evidence:** dp_core.backtrack_M, validate_path, path_to_sequences; actual demo_expected.json

## Slide 12: Correctness, complexity and independent checks

**Member 4 · 55 seconds**

Induct on the largest processed index. A valid recurrence extends compatible arms, while removing the final extension provides the converse. Maximization gives the analogous score argument. M uses quadratic table work; Q work depends on accepted edges. These are table bounds, with graph and exact-label indexing separate. Catalogue size C_h has indexing O(C_h log C_h), and cached labels plus logs require storage. Enumeration can be exponential and is bounded by path, candidate and predecessor-work limits. Independent brute force agrees on the tested small cases. Tests establish functional agreement, not universal biological identification.

**Understand:** Inductive invariant; graph/table/output cost separation; exact-label catalogue; test scope and limitations.

**Evidence:** Project report §5; tests/test_regressions.py; tests/test_gui_bridge.py; last_checks.txt

## Slide 13: Noise is tolerated; missing evidence remains difficult

**Member 5 · 45 seconds**

At two noise peaks, clean DP recovers zero of 100 references while scored DP recovers 93. Increasing added noise from zero to six changes scored recovery from 94 to 91 percent. Missing three cleavages is much harder: only 15 percent recovery. The tolerance sweep also shows that wider matching increases ambiguity and caps can hide references. These are mathematical synthetic experiments using the same seed and peptide population. No simulated result establishes real-instrument performance.

**Understand:** Denominators; candidate-set recovery; cap effects; clean/scored coverage; synthetic scope.

**Evidence:** Saved results/parameter_sweeps.csv and individual_trials.csv; experiments.py; seed 252

## Slide 14: Live GUI demonstration

**Member 5 · 65 seconds**

Spend about ten seconds orienting the audience: inputs and methods are on the left, the actual graph and results on the right. Then perform the fifty-second live sequence. PEPTIDE gives two I/L alternatives. Show the table, reset replay and advance a cell. Play and Pause demonstrate controlled replay. The missing-fragment example returns ACD, CAD and SSD, illustrating multi-residue ambiguity. Avoid reading the full candidate log. If desktop access fails, use the screenshot and state that it is a previously verified run.

**Understand:** Know all live controls; exact expected outputs; actual graph/table consistency; screenshot fallback.

**Evidence:** deliverables/gui_verified.png; results/gui_verification.json; results/demo_expected.json

## Slide 15: Conclusions and scientific boundaries

**Member 5 · 25 seconds**

Our contribution is an inspectable teaching system: mass-consistent graphs, DP and validated backtracking. I/L ambiguity, missing evidence and unmodeled ion chemistry remain difficult. The default real pilot recovers eight of 103 references, so this convenience sample does not establish general real-world performance. The final slide presents the optional bonus.

**Understand:** Graph feasibility versus biological truth; real-pilot size/domain; output limitations.

**Evidence:** Project report §8; ml/evaluation.json real_pilot; results/real_failure_audit.md

## Slide 16: Optional bonus: Candidate-set confidence

**Member 5 · 25 seconds**

DP still generates the sequences. Logistic regression estimates whether the bounded candidate set contains the reference, using inference-time features. Synthetic evaluation separates peptide groups. The separate experimental pilot did not beat prevalence in grouped CV and marks training scans in-sample. This supports a limited reliability demonstration, not a validated real-data confidence claim.

**Understand:** Candidate-set label; inference-time features; synthetic/real separation; limited exploratory pilot.

**Evidence:** ml/features.py; ml/inference.py; saved ml/evaluation.json; results/real_model_evaluation.json

## Presenter handoffs

- Member 1 to Member 2: “We have defined the missing and ambiguous evidence. Now we turn those masses into a graph.”
- Member 2 to Member 3: “The graph gives possible residue links. We now need a systematic way to combine compatible links.”
- Member 3 to Member 4: “These recurrences define the computation. Let us follow their actual table updates on ACD.”
- Member 4 to Member 5: “We have checked graph correctness. We will now examine recovery under noisy and incomplete evidence.”

## Live GUI demonstration: 50 seconds inside slide 14

Prepare the app before the talk: `python main.py --gui`. Keep the HTML in another window.

1. Load demo_clean.json, set scored / Default / delta .1, and Run. Expected: PEPTIDE and PEPTLDE, two candidates, no truncation.
2. Show the returned graph and DP table. Open Step-by-step, Reset, Next, Play and Pause. Intermediate Q values use the solver log precision.
3. Load demo_missing.json, keep scored / Default / delta .1 and Run. Expected: ACD, CAD and SSD, three candidates, no truncation.
4. Return to the HTML before slide 15. If the desktop fails, use the actual embedded verified screenshot and describe these expected outputs without pretending to run it live.

Optional Q&A: demo_noisy.json gives PEPTIDE/PEPTLDE in scored mode; demo_ambiguous.json gives 16 strings; demo_real.json gives 48 strings including IAHYNKR. Do not expand the timed demo to include all cases. The real-pilot model is experimental and in-sample for its training scans.

## Scientific references

- Chen T et al. A Dynamic Programming Approach to De Novo Peptide Sequencing via Tandem Mass Spectrometry. 2001. https://arxiv.org/abs/cs/0101016
- Official SBES 252 project statement (two pages), project report (seven pages), PROJECT_GUIDE.md and SOURCE_MAP.md.
- Saved experiment CSVs, model evaluation JSONs and GUI verification receipt cited on the relevant slides.
- Casanovo public sample attribution/license: peptide_dp/data/real_metadata.json and CASANOVO_LICENSE.txt.
