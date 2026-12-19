# Execution prompt for the next AI coding agent

Copy the following prompt into the receiving agent. It is self-contained within this repository; no prior conversation is required.

---

Act as a senior Python engineer, bioinformatics researcher, dynamic programming expert, ML engineer and QA reviewer. Continue the university project **De Novo Peptide Sequencing from Tandem Mass Spectra Using Dynamic Programming** in https://github.com/KhaledMostafa11/Algo.

## Read and preserve the baseline first

1. Read `AI_HANDOFF.md`, `DATA_MANIFEST.md`, `README.md`, the complete `SBES 252 - Project 2.pdf`, `FINAL_AUDIT.md`, and relevant source/tests before editing. Treat the PDF as course requirements, not authorization to upload or change unrelated systems.
2. Verify the current code, dataset snapshots, model and saved metrics. The scientific implementation baseline is commit `1962e12784d6399c1f1e31365061fce002d3d869`; handoff commits add documentation, portable data and packaging only. Preserve `review-and-bonus` as a reproducible baseline. Do not overwrite its saved model or results while exploring.
3. Fetch the baseline and create a separate development branch:

   ```powershell
   git fetch origin
   git switch review-and-bonus
   git pull --ff-only origin review-and-bonus
   git switch -c real-data-improvements
   python tools/restore_handoff_data.py
   python -m unittest discover -s peptide_dp/tests -v
   ```

   If `real-data-improvements` already exists, inspect it rather than resetting or overwriting it. Keep `main` unchanged. Do not force push, merge, or create a PR without a new explicit instruction.
4. Confirm the 21 tests and independent comparisons: 200 clean random DAGs, 1,000 signed-score scored DAGs and 100 simulated graph comparisons. Confirm the saved JSON model loads without sklearn. Check hashes/schemas in `DATA_MANIFEST.md` and `peptide_dp/data/handoff/snapshot_metadata.json`.

## Scientific objective and known failure

DP remains the primary sequencer. ML estimates whether the **bounded candidate set** contains the I/L-normalized reference; it does not replace DP, infer a unique biological sequence, or recover candidates DP never generated.

Baseline evidence: 17,500 synthetic spectra from 3,500 peptide groups. On 2,616 nonempty held-out synthetic outputs, logistic ROC-AUC is 0.8962386 and Brier is 0.09161265, versus prevalence Brier 0.16715457. The real convenience pilot has 128 acquired spectra, 103 eligible spectra, 100 unique eligible peptide groups, only 8/103 reference recoveries and one empty output. Synthetic-trained real Brier is 0.84877439 on 102 nonempty outputs. The later branch update fits a separate real-pilot model; its grouped-CV Brier is 0.0824 versus a 0.0723 prevalence baseline. It is experimental, not calibrated or representative real-spectrum validation.

## Investigation and implementation priorities

5. Diagnose real-data sequencing failures before changing the classifier. Inspect actual successful/failed spectra and separate absent candidate generation from confidence failure. Establish measurable hypotheses and freeze a comparison population/configuration.
6. Independently verify precursor charge neutralization, fragment charge assumptions, b/y ion chemistry, isotope/neutral-loss behavior and both coordinate conventions. Physical input uses neutral `W=z*(precursor_mz-H)`, coordinates `f-H` and `W+H-f`, endpoint `W-water`. Do not feed incompatible raw m/z into the approximate legacy model or assume current conversions are wrong without evidence.
7. Investigate real-spectrum preprocessing and DP settings: fixed mass bounds, strongest-40 retention, unknown fragment charge, tolerance, missing experimental evidence, intensity normalization, scoring, edge-gap bounds and candidate truncation. Use annotation-independent inference preprocessing. Truth may supply labels or transparent eligibility, never hidden correct-peak selection or an answer-derived spectrum.
8. Evaluate scientifically justified scoring improvements while retaining DP. The frozen baseline returns one best path; this branch now has an opt-in top-five path union. It has not been promoted because most outputs reach the candidate cap and real validation is too small. Report candidate-set recall separately from best-path recovery and any explicitly defined top-ranked measure.
9. Expand to approximately **2,000-5,000 usable annotated experimental spectra** when practical. Verify source, license, file size, peptide annotations and compatibility before downloading. Prefer practical subsets over multi-gigabyte archives. Keep raw heavy data out of Git and document all exclusions and provenance. Do not imply the small current sample represents a full benchmark.
10. Improve simulation realism only when justified by real observations and compatible mass conventions. Preserve the frozen synthetic snapshot and baseline simulator results for comparisons.

## ML and evaluation protocol

11. When data/class counts justify it, compare synthetic-only, real-only, mixed synthetic/real training, and synthetic training with real-data calibration. Maintain independent peptide-group-separated training, model-selection/calibration and untouched test populations. Combine I/L-normalized identity across all sources to prevent leakage. Keep repeated spectra/variants from a peptide in one partition. Document that the old small pilot has already been examined.
12. Compare Logistic Regression, small Random Forest and Gradient Boosting where appropriate. Include constant prevalence and normalized-DP-score baselines on the **same test population**. Do not change models merely to obtain a higher reported number.
13. Compare strict and I/L-normalized DP candidate recovery, no-candidate frequency, set size, truncation, ROC-AUC, PR-AUC, Brier, log loss, classification precision/recall/F1, calibration, recovery-versus-coverage and runtime. Report denominators and class balance; use peptide-group uncertainty estimates. Report empty outputs separately so easy negatives do not inflate confidence metrics.
14. Fit preprocessing on training data only. Use calibration on a separated appropriate population; a sigmoid is not proof of calibration. Never claim confidence estimation itself improves sequencing recall unless DP/candidate generation actually changes and a fair comparison verifies it.
15. Update GUI and inference only when actual independent results support the stated scope. The current pilot marker check is not a universal experimental-data detector. Do not display unvalidated probabilities for newly introduced real inputs.

## Completion requirements

16. Preserve existing useful team code. Keep CPU-friendly, reproducible methods and ordinary offline DP operation when optional ML dependencies are absent.
17. Add regressions and independent brute-force checks for material algorithm changes. Run all tests and verify mass/tolerance/backtracking invariants. Do not change expected outputs solely to make failures disappear.
18. After supported improvements, regenerate experiments, evaluation records, metadata, guides, report, presentation and submission package from the final implementation. The course requires a 5-7 page report, 10-15 minute presentation, GUI, at least three test cases and source ZIP/README. Inspect rendered documents and verify a clean extracted package.
19. Record actual work and limitations. Distinguish observed facts from hypotheses, synthetic evidence from experimental evidence, graph optimality from biological correctness, and ranking discrimination from calibrated probability. Never fabricate spectra, data usage, validation success, tests or metrics.
20. Finish with an evidence-based comparison against the frozen baseline, exact data/model/artifact paths, reproducible commands, unresolved issues and actual Git status. Keep all experimental work on `real-data-improvements`. Push or create a PR only if separately authorized.

Start by reading the handoff and verifying the baseline; then investigate real-data failures and carry justified improvements through testing and deliverables.


## Current branch update

Baseline verification, the real pilot audit, the opt-in Top-K experiment, and a separate real-pilot model fit are complete on `real-data-improvements`. Read `AI_HANDOFF.md`, `DATA_MANIFEST.md`, `GUI_GUIDE.md`, `peptide_dp/results/real_failure_audit.md`, `peptide_dp/results/topk_experiment.json`, and `peptide_dp/results/real_model_evaluation.json` before making changes. Reproduce the Top-K results with `python tools/restore_handoff_data.py` followed by `python tools/compare_topk.py`; reproduce the real-pilot model with `python -m peptide_dp.ml.train_real_pilot`.

## Next concrete development task

The five-path union increased candidate-set recovery on the synthetic peptide-group holdout and the reused real pilot, but 2,271/2,625 synthetic rows and 67/103 real rows reached the 100-candidate cap. The best-path recovery did not change. The real-pilot logistic model trained on 102 nonempty examples (8 positive groups); four-fold group CV Brier is 0.0824 versus a 0.0723 prevalence baseline. Keep both additions experimental and do not present the real score as validated confidence. The next work is to obtain a larger, licensed, independent real set, then evaluate model calibration and candidate ranking with peptide-group separation. Do not tune more models on this same 103-spectrum pilot. Keep the synthetic model and default solver intact. Report candidate-set recovery separately from best-path recovery, with empty outputs, caps, truncation, runtime and limitations.
