# Discussion questions and answers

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


These answers describe the final implementation and measured evidence.

## Biomedical background

**1. What problem are we solving?** Infer peptide residue candidates from fragment masses without requiring the exact peptide in a database.

**2. What is a residue?** An amino acid as incorporated in a peptide. Sum residue masses and add terminal water to obtain neutral peptide mass.

**3. What distinguishes mass from m/z?** m/z depends on charge. Neutral precursor M=z*(precursor_mz-proton mass).

**4. What are b/y ions?** Simplified singly charged b is prefix+proton; y is suffix+water+proton.

**5. Why is this biomedical?** Peptide identification supports protein characterization and novel peptide research. This project does not establish diagnostic or clinical utility.

## Graphs and dynamic programming

**6. Why two nodes per peak?** Ion orientation is unknown, so both prefix and complementary suffix interpretations are offered.

**7. Why exactly one in clean DP?** The clean assumption treats every supplied peak as genuine evidence that must be interpreted once.

**8. Why is clean DP insufficient for noise?** Extra unsupported peaks can make exact coverage impossible. Q permits omission.

**9. Why DP rather than brute force?** Many paths share compatible partial endpoints. DP stores those subproblems instead of enumerating complete possibilities repeatedly.

**10. Why not Dijkstra?** It solves shortest paths under its weight conditions, not complementary-pair-constrained reconstruction. Our scorer also permits signed finite weights.

**11. What is M(i,j)?** Feasibility of compatible x0-to-x_i and y_j-to-y0 arms satisfying exactly-one coverage through their processed indices.

**12. How do the four rules arise?** Take the largest covered index, identify which arm ends there and remove its last edge. The predecessor is one of two orientations on either side. See the equations in PROJECT_GUIDE.

**13. What are the bases?** M(0,0)=1; other M cells start at zero. Q(0,0)=0; other Q cells start at negative infinity.

**14. What overlaps?** Multiple later extensions reuse an earlier compatible endpoint state.

**15. What is optimal substructure?** A worse compatible partial score cannot improve an identical continuation with the same endpoints. Q keeps the maximum.

**16. How is a path recovered?** Select a feasible/best cross edge, follow parents, merge monotone arms and validate endpoints, edges and original peak identities.

**17. Does DP guarantee the biological sequence?** It guarantees graph feasibility or graph-optimal score under assumptions. Missing evidence, ambiguity, scoring and caps can prevent reference inclusion or uniqueness.

**18. What is the score?** A teaching preference for supported edges with a small intensity bonus. It is not a biological probability.

**19. Are negative scores supported?** Yes. Reachability uses negative infinity rather than zero. All edge scores must be finite.

**20. What is the complexity?** M is O(k squared); Q is O(kE+k squared). Graph discovery, exact bounded label indexing, diagnostic logs and enumeration add costs.

**21. Is this Chen's optimized clean algorithm?** No. The basic table method is retained. The statement does not require the optimized linear-space method or modification detection.

## Masses, ambiguity and edge cases

**22. What is the tolerance?** Delta is full width in Da. Accept exact label mass within delta/2 plus 1e-8 floating-point epsilon. It is not ppm.

**23. Why was filtering alone insufficient?** Per-residue rounding omitted AA and ACD before filtering. The exact ordered-label catalogue fixes generation within the bounded ceiling.

**24. How are duplicate peaks handled?** Preserve observed IDs and reverse the SAME pair order on the high side, including ties. Validate actual IDs on the complete path.

**25. What if fragments are missing?** Multi-residue edges can bridge supported gaps below 400 Da. Ambiguity and truncation grow; larger unsupported gaps can prevent reconstruction.

**26. Can I and L be distinguished?** Not by these residue masses. Keep both strings and additionally report I/L-normalized identity.

**27. Are candidates exhaustive?** Only within the supported graph when no limit truncated output. Path, candidate and traversal budgets are explicit.

**28. Are there Top-K graph paths?** The default scored mode selects one graph path, potentially with several label strings. A separate experimental function unions strings from its best five paths with a 100-candidate cap. It is not in the GUI/default solver and does not establish top-ranked accuracy.

**29. What about one residue or no fragments?** Zero observations are valid. A direct endpoint edge can reconstruct a supported residue or short sequence.

## Machine learning

**30. Why add ML?** Estimate candidate-set reliability and help select outputs deserving confidence or caution. DP execution does not require it.

**31. Does ML improve sequencing accuracy?** It does not alter candidate generation. It can retain a more reliable subset but cannot recover an absent candidate.

**32. Does 90% confidence mean 90% peptide accuracy?** It estimates whole-set inclusion under the evaluated distribution. It is not a probability that each listed sequence is correct, and calibration must be assessed.

**33. What is label one?** The I/L-normalized reference occurs in the normalized returned candidate set. Strict string matching is recorded separately.

**34. How are empty sets handled?** Report their frequency, display no confidence and exclude them from classifier fitting/scoring to avoid trivial negatives inflating metrics.

**35. Which features are available?** Spectrum summaries, graph structure, actual score/path evidence, candidate count and predicted lengths, mass residuals, ambiguity and truncation.

**36. What would leak the answer?** Truth sequence or length, actual noise/missing counts, seed or true peak provenance. None enter feature extraction.

**37. How is leakage prevented?** Split 3,500 I/L-normalized peptide groups before generating five variants each. Every variant stays in its group partition. Assert no split intersection.

**38. Why logistic regression?** It is lightweight, interpretable and exportable to dependency-free JSON inference. It improved held-out synthetic probability error over the required baselines.

**39. Which baselines?** Constant training prevalence and a one-feature logistic normalized-score baseline, evaluated on the same untouched test rows.

**40. What were synthetic results?** On 2,616 nonempty test rows, Brier .092, ROC-AUC .896, PR-AUC .964 and recovery-label classifier accuracy .874.

**41. What does Brier measure?** Mean squared probability error; lower is better. The peptide-group bootstrap interval is about .083-.102.

**42. Why PR-AUC and class balance?** Threshold accuracy can conceal imbalance. PR-AUC emphasizes positive-label ranking and should be read alongside prevalence.

**43. Is the model calibrated?** Synthetic held-out reliability is evaluated. No perfect-calibration claim is made. Experimental probabilities are strongly overconfident.

## Real data and software evidence

**44. What real data were used?** A pinned 283 KB Casanovo example containing 128 annotated MGF spectra, with 103 unmodified usable annotations after 25 exclusions.

**45. Why fewer than 500?** A small public convenience sample avoids a multi-gigabyte download. The initial target was not reached and the limited population is explicit.

**46. Did truth select the correct peaks?** No. Conversion, mass bounds and strongest-40 filtering use metadata and intensity only. Truth is limited to eligibility, labels and evaluation.

**47. What remains incompatible?** Unknown fragment charge states, isotopes and neutral losses remain noise; modified annotations are excluded. The pilot is not a representative instrument benchmark.

**48. What happened on real data?** DP recovered 8/103 references. One output was empty. Logistic Brier .849 on 102 nonempty outputs shows poor probability transfer despite ROC-AUC .766.

**49. Did you fit real or mixed models?** A separate experimental real-pilot logistic model was later fit from 102 nonempty rows with eight positives across eight peptide groups. Four-fold peptide-group CV Brier is 0.0824 versus 0.0723 for the fold-prevalence baseline. It does not beat that baseline and is not a validated real confidence model. The original synthetic model remains unchanged.

**50. Why suppress synthetic confidence on real inputs?** The synthetic model has poor real-pilot calibration. The GUI keeps it suppressed. An optional real-pilot model score is available for inspection, but it is experimental, shows its CV comparison, and flags pilot scans used in training as in-sample.

**51. How was correctness tested?** Twenty-one regression tests, 200 clean random DAGs, 1,000 signed-score scored DAGs, 100 simulated graph comparisons and actual Tk callbacks.

**52. What major bugs were corrected?** Suffix observations, rounded mass matching, duplicate pairing, negative-score reachability, lost graph metadata, eager backtracking and nonterminating playback.

**53. What next?** Representative real data, charge/deisotoping support, modifications, stronger scoring and independent grouped real calibration.

**54. What needs human confirmation?** Team idea uniqueness, authorship compliance, final speaker timing and the actual online presentation/submission. The PDF's written weekday/date also disagree.

## Integrated GUI discussion

**Does Displayed candidate mean best biological sequence?** No. It is the first
returned string. Scored DP maximizes one graph-path score; edge-label expansion
can produce several strings, and clean enumeration is not a ranker.

**Why does Q change during replay?** The solver records every improvement.
Intermediate displays replay those rounded log values; the last step uses exact
returned Q. The GUI never executes a second DP algorithm to invent table states.

**What changed after the original handoff?** The teammate added a separate real
pilot fit and an opt-in bounded five-path Q experiment. The pilot fit did not
beat prevalence in grouped CV. Top-K improved saved candidate-set inclusion but
requires new validation/calibration before using confidence on its union.

**Did GUI integration retrain or improve sequencing accuracy?** No. The saved
scientific artifacts and algorithms remain unchanged. Verification establishes
interface/backend parity and control behavior, not a new biological result.
