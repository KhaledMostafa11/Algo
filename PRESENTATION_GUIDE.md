# Presentation guide (about 12-15 minutes)

Practice with the demo inside the time limit. Placeholder Speakers 1-5 have consecutive blocks.

## Slide 1: De novo peptide sequencing

Speaker 1. Opening, 35 seconds. Ask how fragment masses can reveal the order of amino acids. Our existing team graph/DP implementation is the foundation. The bonus estimates reliability after sequencing. Sources: Chen et al. 2001, https://arxiv.org/abs/cs/0101016.

## Slide 2: Fragment masses provide incomplete sequence evidence

Speaker 1. 45 seconds. Explain a precursor as the selected intact peptide ion and a fragment as a smaller product ion. Prefix b-ions and suffix y-ions provide complementary sequence evidence. I/L masses coincide. We do not infer protein function or claim clinical validation.

## Slide 3: The input determines a set of peptide candidates

Speaker 1. 40 seconds. Distinguish neutral precursor mass from measured m/z. Real input conversion uses precursor charge from metadata. The optional ML model does not supply sequence evidence or change DP paths.

## Slide 4: Two interpretations represent each observed peak

Speaker 2. 65 seconds. Endpoints are zero and M minus water. Derive b from prefix+proton and y from suffix+water+proton. Pair-preserving ordering handles tied coordinates. Approximate paper coordinates remain available for legacy examples. Source: graph.py and masses.py.

## Slide 5: Clean DP covers every observed peak once

Speaker 2. 60 seconds. State the covered-index invariant, not simply longest path. Read the four recurrence equations from the slide. Explain that noisy peaks make exactly-one coverage too restrictive. Sources: dp_core.compute_M, Chen section 3.

## Slide 6: A small table reconstructs ACD

Speaker 2. 65 seconds. Work through the actual table. Coordinates are 0,71.0371,132.0269,174.0463,235.0361,289.0732. Point to the row and column labels. This is a verified approximate-model example, separate from physical-mass ML training.

## Slide 7: Scored DP can omit unsupported peaks

Speaker 3. 60 seconds. Read the Q updates on the slide. Signed finite scores are now supported. Scores encode a teaching preference for supported edges, with an intensity term. They are not probabilities. No Top-K path claim.

## Slide 8: Independent enumeration checks DP correctness

Speaker 3. 50 seconds. Explain that brute force enumerates paths while DP shares subproblems. Correctness tests establish agreement for tested graphs, not biological uniqueness. Time: M O(k squared), Q O(kE), plus graph and bounded label indexing. Enumeration remains output sensitive with explicit budgets.

## Slide 9: Scored DP tolerates added synthetic noise

Speaker 3. 55 seconds. Read the axes and denominator. The corrected simulator uses one observation per cleavage and randomized missing positions. At delta .01, noise-free candidate-set recovery was 100/100. Wider tolerance increases ambiguity and truncation. Source: results/parameter_sweeps.csv.

## Slide 10: ML estimates reliability after DP finishes

Speaker 4. 60 seconds. Define label one: the truth is in the candidate set after I/L normalization. Empty outputs are reported separately and excluded from classifier fitting. Never use truth length, actual noise count, missing count or seeds as features. Logistic coefficients and scaling are saved as portable JSON.

## Slide 11: Logistic regression improves synthetic reliability

Speaker 4. 60 seconds. Lower Brier is better. Explain reliability as observed recovery versus predicted probability. The group-bootstrap 95% Brier interval is .083-.102. Model selection used validation groups only. Confidence can filter outputs but does not improve DP recovery itself. Source: ml/evaluation.json.

## Slide 12: The experimental pilot reveals a domain gap

Speaker 4. 65 seconds. The pinned 283 KB MGF is a convenience sample, below the initial 500-2000 target. Excluded 25 modified/unsupported annotations. Filter peaks using metadata, fixed mass bounds and intensity only. 102 nonempty real outputs had synthetic-model Brier .849, worse than baselines. A later branch-only real-pilot fit used 8 positive groups; grouped CV Brier .0824 was worse than the .0723 prevalence baseline. It is experimental, not validated calibration. Sources: real_metadata.json, ml/evaluation.json and results/real_model_evaluation.json.

## Slide 13: Live demo exposes the reconstruction process

Speaker 5. 90-second demo. Run python main.py --gui. Show PEPTIDE/PEPTLDE and candidate count two, then noise and missing examples. On demo_real, the synthetic model still shows its warning. The optional real-pilot score is available for explanation; identify it as experimental and in-sample. If the desktop fails, use the verified screenshots and CLI commands in DEMO_GUIDE.md.

## Slide 14: The result is a transparent teaching system

Speaker 5. 45 seconds. Summarize what the project demonstrates and where evidence ends. The simulator is not an instrument model. Review PROJECT_GUIDE.md and DISCUSSION_QA.md before discussion. Sources: Chen et al. 2001; Yilmaz et al. ICML 2022; pinned Casanovo sample; final test and experiment records.
