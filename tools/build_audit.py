"""Official statement reconciliation, with final dynamic source references."""
import ast,hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'peptide_dp'

def ref(file,name):
    tree=ast.parse((P/file).read_text(encoding='utf-8'))
    node=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
    return f'peptide_dp/{file}:{node.lineno}-{node.end_lineno}'

def build():
    rows=[
      ('Team idea unique','UNVERIFIED','Other teams are not visible','Team confirms uniqueness','UNVERIFIED','Statement p1; human confirmation','No software test can establish this'),
      ('1a biological/medical problem','PASS','Needs final limits','Clarify peptide identification scope','PASS','Report p1; PROJECT_GUIDE section 1','Document review'),
      ('1a inputs and outputs','PARTIAL','Mass convention and candidate semantics unclear','Define physical/legacy conventions and bounded sets','PASS',ref('graph.py','build_graph')+'; report pp1-2','Conversion and truth-independent tests'),
      ('1a why DP is appropriate','PASS','Expand shared-state explanation','Explain overlapping compatible arms','PASS','PROJECT_GUIDE section 5; presentation slides 5-7','Source/document review'),
      ('1b well-defined subproblems','PARTIAL','Invariant assumptions violated by tied pairing','Repair pairing and state invariants','PASS',ref('graph.py','SpectrumGraph')+'; '+ref('dp_core.py','compute_M'),'Independent enumeration'),
      ('1b correct recurrence','PARTIAL','Signed-score reachability unsupported','Preserve M rules, use -infinity in Q','PASS',ref('dp_scored.py','compute_Q'),'1000 signed-score DAGs'),
      ('1b base cases','PARTIAL','Empty inputs and signed scores mishandled','Allow zero observations and true zero Q base','PASS',ref('dp_scored.py','compute_Q')+'; test_single_and_empty','Single residue and no-path tests'),
      ('1b bottom-up table construction','PASS','No fundamental recurrence rewrite needed','Retain increasing-index construction','PASS',ref('dp_core.py','compute_M')+'; '+ref('dp_scored.py','compute_Q'),'Brute-force comparison'),
      ('1b reconstruct solution','PARTIAL','Eager histories and graph metadata lost','Stream bounded histories; return computed graph','PASS',ref('dp_core.py','backtrack_M')+'; '+ref('dp_scored.py','backtrack_Q'),'Path, metadata and cap tests'),
      ('1b complexity analysis','PARTIAL','Paper bounds overstated actual enumerator','Separate table, graph, labels, logs and output','PASS','Report p4; PROJECT_GUIDE section 5','Source-based analysis'),
      ('1c complete functional program','PARTIAL','Mass/simulator/pairing bugs','Fix exact matching and model conventions','PASS within documented scope',ref('masses.py','labels_for_mass')+'; '+ref('simulator.py','simulate_spectrum'),'Full tests and clean ZIP CLI'),
      ('1c clean documented consistent code','PARTIAL','Dense original code and missing setup','Preserve modules; add docstrings, guides, requirements','PASS','SOURCE_MAP.md; requirements.txt; README.md','Diff/source review'),
      ('1c DP computation','PASS','Preserve useful implementation','Retain M/Q core','PASS','dp_core.py; dp_scored.py','Randomized exhaustive checks'),
      ('1c backtracking visualization or printed steps','PASS','Improve validity and termination','Validate paths and terminate playback','PASS',ref('gui.py','run_gui')+'; example_output.txt','Live Tk callbacks and CLI'),
      ('1c multiple test cases','PASS','Only one peptide in original fixtures','Add clean/noisy/missing/ambiguous/real examples','PASS','data/demo_*.json; results/demo_expected.json','Demo manifest and test suite'),
      ('1c GUI visualization (mandatory)','UNVERIFIED','Tcl failed inside sandbox; playback loop','Run outside sandbox; fix layout/playback; thread solver','PASS for tested desktop actions','gui.py; gui_smoke.py; results/gui_verification.json','Actual Tk solve, confidence, Next/Previous, Play; screenshot inspected'),
      ('1d at least three correctness cases','PASS','Broaden beyond ACD','Preserve three fixtures and add regressions','PASS','tests/test_project.py; tests/test_regressions.py','Full check runner'),
      ('1d edge cases and errors','PARTIAL','Missing duplicate/mass/negative-score coverage','Add regression counterexamples and validation','PASS within documented input scope','tests/test_regressions.py','21 tests plus subcases'),
      ('1d parameter comparisons','PASS counts; PARTIAL interpretation','Simulator defects and list-membership called accuracy','Rerun 1700 corrected trials with explicit metrics','PASS','results/individual_trials.csv; parameter_sweeps.csv','17 settings x100 peptides'),
      ('1e report 5-7 pages and nine required topics','PARTIAL content; PASS length','Recurrences absent; stale results/diagram','Seven-page measured report with actual equations','PASS','deliverables/peptide_sequencing_report.pdf','Page count, text and all-page render review'),
      ('1f 10-15 minute presentation','PARTIAL preparation','Portrait pages; generic notes','14 landscape slides and substantive timed notes','PASS prepared; live duration UNVERIFIED','presentation.pptx/PDF; PRESENTATION_GUIDE.md','All-slide render and rehearsal timing estimate'),
      ('1f small DP table illustration','PASS','Fix related graph labels','Verified ACD table and reconstruction','PASS','Presentation slide 6; report pp2-3','example.py and table review'),
      ('1f live demo, results, challenges','PARTIAL preparation','GUI unverified and stale results','Verified GUI, offline fallback, final results/limits','PASS prepared; live delivery UNVERIFIED','DEMO_GUIDE.md; GUI image; slides 9-14','Desktop smoke and document review'),
      ('2 code ZIP, PDF, PPT/PDF, short README','FAIL ZIP absent; PARTIAL others','No final portable package','Create submission directory and clean extraction test','PASS after package verification','submission/source_code.zip; package_verification.json','CRC, byte comparison and -S clean execution'),
      ('2 readable documented code','PARTIAL','Setup/dependencies and study material incomplete','Add source map, guide, QA, commands and requirements','PASS','README.md; PROJECT_GUIDE.md; SOURCE_MAP.md','Source review and reproduction checks'),
      ('2 Google Classroom submission','UNVERIFIED','No authorized classroom upload','Prepare package for team upload','UNVERIFIED / not performed','submission/','Team must submit'),
      ('2 own solution / authorship condition','UNVERIFIED','Authorship cannot be established by automated tests','Preserve team foundation; require human review','UNVERIFIED','Statement p2; team review','Not an automated technical claim'),
    ]
    lines=['# Final audit and official compliance','','## Scope and Git boundary','',
           'Official source: `SBES 252 - Project 2.pdf`, two pages, copied byte-for-byte from the supplied PDF. DP remains the primary algorithm. Existing team modules, APIs, legacy examples and tests are the foundation. No merge or push was performed; main remains at original commit aa6053ce9412577e1fe357e9c53793dcf032d472. Work is on review-and-bonus. See `git log --oneline` for local implementation/deliverable commits.','',
           'The statement calls GUI visualization mandatory. ML, real data, Top-K, modified-residue detection and the optimized clean algorithm are not mandatory statement requirements. The user separately requested the implemented lightweight confidence bonus and a real-data attempt.','',
           'The statement writes Saturday, 22/12/2026, 11:59 pm. December 22, 2026 is Tuesday. Preserve this source discrepancy and have the team confirm the intended deadline with the course. Do not silently change either component.','',
           '## Official requirement matrix','','PASS is scoped to the evidence below. Human uniqueness, authorship, live delivery and actual Classroom submission remain unverified.','',
           '| Official requirement | Initial status | Identified problem | Modification | Final status | Evidence | Verification |','|---|---|---|---|---|---|---|']
    for row in rows:lines.append('| '+' | '.join(row)+' |')
    lines+=['','## Corrections and actual verification','',
            'Fixed inconsistent suffix observations; exact label generation/tolerance; paired ordering at ties; finite signed scores; graph metadata preservation; streaming backtracking and explicit limits; truthful candidate metrics; GUI responsiveness, table layout and animation termination. PROJECT_GUIDE section 7 explains original failure, fix and regression evidence.','',
            '- 21 regression tests pass, preserving original assertions.',
            '- A storage-interrupted regeneration is guarded by compressed atomic dataset output and row/group/split manifest checks; incomplete data is rejected before fitting. The full dataset and evaluation were regenerated successfully.',
            '- Existing independent clean check: 200 random DAGs, seed 252.',
            '- Added independent scored check: 1000 DAGs with signed finite scores, seed 101.',
            '- Added actual simulated graph comparison: 100 cases, seed 22.',
            '- Legacy clean/missing/noisy expectations all pass for both algorithms.',
            '- Actual desktop Tk verification: confidence displayed, no error dialogs, zero remaining playback callbacks. The initial sandbox Tcl failure was diagnosed; desktop execution succeeded outside it.',
            '- Report: seven pages, every page rendered and reviewed. PPTX/PDF: 14 landscape slides; editable text/equations/diagram/table cells and substantive notes. Structural/layout/font/import checks passed. Native PowerPoint application execution was not tested.',
            '- Package script verifies ZIP CRC and extracted file bytes, then runs the full suite and both synthetic/real CLI inference with site-packages disabled. The final receipt is outside the ZIP at submission/package_verification.json.',
            '', '## Corrected DP experiment results','', (P/'results/parameter_sweeps.md').read_text(),
            '', 'These are candidate-set membership results, strict and I/L-normalized, not top-1 peptide accuracy. All 1700 individual trials retain counts, truncation and runtime. Synthetic spectra omit instrument fragmentation physics.','',
            '## ML and data evidence','']
    r=json.loads((P/'ml/evaluation.json').read_text());d=json.loads((P/'ml/dataset_metadata.json').read_text());real=json.loads((P/'data/real_metadata.json').read_text())
    lines+=['Synthetic: 3500 I/L-normalized peptide groups, 17500 spectra, training/validation/test group counts 2450/525/525. Split before variants; no overlaps. Fit scaling on training only, select on validation Brier, evaluate untouched test. Empty test inputs: 9/2625; classifier test n=2616.','',
            '| Synthetic nonempty test model | Brier | Log loss | ROC-AUC | PR-AUC | Accuracy |','|---|---|---|---|---|---|']
    for name,m in r['synthetic_test'].items():lines.append(f"| {name} | {m['brier']:.6f} | {m['log_loss']:.6f} | {m['roc_auc']:.6f} | {m['pr_auc']:.6f} | {m['accuracy']:.6f} |")
    lines+=['',f"Selected model: {r['selected_model']}. Peptide-group bootstrap 95% Brier interval: {r['selected_brier_group_bootstrap_95ci']}. Precision, recall, F1, confusion matrices, class balance, reliability/coverage curves and dependency versions are in ml/evaluation.json. The training population is nonempty DP outputs. Classifier accuracy predicts candidate-set recovery, not sequence top-1 correctness.",'',
            'The model JSON supports offline standard-library inference. Exact scope: physical masses, delta=.1, default scored DP, predicted lengths compatible with 5-10. Unsupported settings and experimental pilot inputs suppress confidence.','',
            f"Real source: {real['url']}. Downloaded {real['download_bytes']} bytes, SHA-256 {real['sha256']}. Annotated MGF SEQ field provides the reference. The repository distributes the file under Apache-2.0; preserve CASANOVO_LICENSE.txt. Original species/run provenance was not established here.",'',
            '128 original spectra; 25 modified/unsupported annotations excluded; 103 eligible spectra. Of 5633 peaks in eligible inputs, 66 fail fixed mass/intensity bounds and 1704 are omitted by strongest-40 selection, leaving 3863. No reference sequence selects peaks. Precursor metadata supplies charge neutralization; unknown fragment charges/losses/isotopes remain noise. Independent tests verify conversion formulas.','',
            'Real pilot: 8/103 strict and I/L candidate-set recovery; one no-candidate output. On 102 nonempty outputs, logistic Brier=.848774, worse than normalized-score=.435021 and synthetic training prevalence=.571355. Logistic ROC-AUC=.765957 does not establish calibrated probability transfer. Zero overlap with training/validation peptide groups. No real or mixed fitting: eight positives in this small convenience pilot do not justify a reliable real model. The pilot falls below the requested initial 500-2000 target and is explicitly partial external evidence, not representative validation.','',
            'The 2.4 GB Zenodo archive and MassIVE/Casanovo documentation were investigated. The available pinned 283 KB convenience sample was preferred for practical acquisition. No multi-gigabyte dataset or model weights were downloaded.','',
            '## Remaining limitations and readiness','',
            '- Graph-optimal reconstruction does not guarantee the biological reference or unique sequence.',
            '- I/L is mass-identical; incomplete evidence and capped output can omit the truth.',
            '- Edge gaps are bounded below 400 Da; modified residues and explicit fragment charge/deisotoping are unsupported.',
            '- The synthetic simulator and constant intensity distribution do not represent instrument physics.',
            '- Real confidence generalization failed. No calibrated real probability, real model or clinical validation is claimed.',
            '- The small real population is a convenience pilot; original species/run provenance and representative sampling are not verified.',
            '- Live GUI callbacks were tested; every interactive operation and every possible desktop configuration was not tested.',
            '- Prepared slide timing fits approximately 12-15 minutes including the demo; actual team delivery still needs rehearsal.',
            '- Human uniqueness/authorship, course deadline clarification and Classroom upload remain external responsibilities.','',
            'The software and prepared package are ready for final team review and rehearsal within the documented teaching scope. This is not an assertion that the human/external requirements are complete.','',
            '## Deliverables and study order','',
            '- submission/source_code.zip: source, small assets, model, documentation and deliverables.',
            '- submission/peptide_sequencing_report.pdf: seven-page report.',
            '- submission/presentation.pptx and presentation.pdf: 14 landscape slides.',
            '- Root PROJECT_GUIDE.md and SOURCE_MAP.md: explanation and final code references.',
            '- Root DISCUSSION_QA.md: 54 implementation-specific discussion answers.',
            '- Root DEMO_GUIDE.md and PRESENTATION_GUIDE.md: verified examples and speaker guidance.',
            '- peptide_dp/last_checks.txt, results/, ml/evaluation.json and data/real_metadata.json: compact evidence.',
            '', 'Study masses -> simulator -> graph -> clean M -> scored Q -> brute-force tests -> real conversion -> features -> grouping/training -> inference -> GUI. SOURCE_MAP gives function line ranges.','',
            '## Reproduction','',
            'Use root README exact PowerShell commands. Basic CLI, tests and saved-model inference run offline with the standard library. Tk is needed only for desktop visualization; scientific training/authoring dependencies are optional. Regenerate data before training, figures after experiments/evaluation, content/documents afterwards, then refresh guides/audit and package. The editable PPTX authoring tool is optional and is not required to run the delivered project.','']
    (ROOT/'FINAL_AUDIT.md').write_text('\n'.join(lines),encoding='utf-8');print('Built final official compliance matrix and evidence audit.')
if __name__=='__main__':build()
