# Real pilot failure audit

This is a diagnostic of the frozen Casanovo pilot. It does not change the DP, model, or original reported results. The sample has 103 eligible spectra from 100 I/L-normalized peptide groups, so these observations are useful for choosing the next investigation, not for selecting a production score.

## What was checked

- Replayed the saved default scored solver at delta 0.1 and compared its candidate set to each reference sequence.
- Checked reference neutral precursor mass against the annotated peptide mass plus water.
- Compared the two other scoring functions already in the code on the same inputs. This is exploratory; the same pilot was used for the comparison, so it is not independent validation.
- Ran a relaxed graph reachability check: starting at x0, can any increasing path through graph edges spell the I/L-normalized reference by concatenating edge labels and end at y0? This check does not enforce all DP one-node and observed-peak identity rules. Its result is an upper bound on graph support, not evidence that the current solver should return that sequence.
- Ran the clean M solver as a check of the clean-input method on this noisy experimental sample.

## Results

| Check | Result |
|---|---:|
| Eligible experimental spectra | 103 / 128 raw |
| Default scored DP, reference candidates (strict and I/L-normalized) | 8 / 103 |
| Default scored DP, no candidate | 1 / 103 |
| Relaxed graph reachability upper bound | 86 / 103 |
| Reference neutral mass error, median / maximum absolute | 0.00042 / 0.01055 Da |
| References within 0.1 Da precursor error | 103 / 103 |
| Existing intensity score, reference candidates | 12 / 103 |
| Existing shortest-label score, reference candidates | 6 / 103 |
| Clean M solver, reference candidates | 0 / 103 |

The saved synthetic confidence model had real-pilot Brier score 0.849 on 102 nonempty outputs, with only 8 recovered references. It is therefore suppressed for the known experimental pilot. Eight positive cases do not justify fitting or calibrating a real-data model.

## Conclusion and next work

The precursor mass convention is consistent with these annotations at the tested 0.1 Da tolerance. That does not rule out ion assignment, charge, modification, isotopes, or fragmentation problems. The large gap between relaxed graph support (86) and default returned references (8) suggests candidate ranking/selection deserves investigation, while the 17 references outside even the relaxed check may need better peak coverage, ion handling, or graph construction. The relaxed check's limitations mean this is a direction for debugging, not a proven causal split.

The intensity score is an existing option and gives 4 more recoveries on this same pilot. Keep it as an experiment only: this sample has already been examined, and the result is too small and reused to justify changing the default. Do not fit a real confidence model, tune a score on this pilot, or claim experimental performance from this result. Next, test a bounded alternative that retains more than one competitive scored path, compare it against the frozen one-path baseline on independent peptide groups, and obtain a larger annotated experimental set with verified licensing if practical. Track candidate-set recovery, top-ranked recovery, empty outputs, candidate counts, truncation, and runtime separately.
