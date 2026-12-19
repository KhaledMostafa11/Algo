# Live demo guide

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


## Startup

Run from the project root with Python including Tcl/Tk:

```powershell
python main.py --gui
```

The prepared examples and JSON confidence model work offline. Initial sample `demo_clean.json` uses physical PEPTIDE. Select scored mode, Default score and delta 0.1. Click Run and wait for completion.

## Verified examples

- `demo_clean.json`: PEPTIDE / PEPTLDE, two strings and no truncation. This shows I/L ambiguity and synthetic confidence.
- `demo_noisy.json`: PEPTIDE with four added noise observations. Compare clean with scored to explain the different coverage assumptions.
- `demo_missing.json`: ACD with a missing cleavage, yielding multi-residue ambiguity. Length three is outside the confidence-training scope.
- `demo_ambiguous.json`: ILIL with a missing cleavage, showing mass-identical alternatives and possible truncation.
- `demo_real.json`: an actual processed experimental sample. Synthetic-model confidence is suppressed with a domain warning. The separate real-pilot selector can show an experimental score and marks this training scan in-sample.

Exact current candidate previews, counts and truncation are generated in `peptide_dp/results/demo_expected.json`. Avoid claiming any arbitrary first string is top-1.

## Two-to-three minute script

**0:00-0:25:** Explain neutral precursor W and fragment observations. Run the initial physical clean example with scored mode. Point to PEPTIDE and PEPTLDE.

**0:25-0:55:** Show complementary nodes and red reconstruction edges. Residues label mass gaps, not absolute peaks. Show Q and click Next step and Previous step. Play stops at the last logged update. These controls highlight updates over the final table; they do not reconstruct every historical table snapshot.

**0:55-1:20:** Point to candidate count, score, truncation and synthetic confidence. The percentage concerns inclusion in the whole set, not correctness of every listed sequence. ML does not change DP.

**1:20-1:50:** Load `demo_noisy.json` and compare clean/scored. Selecting the filename alone does not load it: press Load sample, then Run. Show `demo_missing.json` to explain missing evidence and longer labels.

**1:50-2:20:** Load `demo_real.json` in physical/scored mode. Explain metadata conversion, unknown fragment charges and why synthetic confidence is suppressed. If showing `Real pilot (experimental)`, point out the 8 positive groups, worse-than-prevalence grouped CV Brier, and in-sample warning. Do not call that score validated confidence.

**2:20-2:40:** For the numerical M example, load legacy `clean.json`, approximate convention, clean mode and delta .1. Highlight M(1,0), M(1,2), cross edge x1->y2 and ACD.

## Offline fallback

```powershell
python main.py --file peptide_dp/data/clean.json --delta 0.1 --algo clean
python main.py --file peptide_dp/data/demo_clean.json --delta 0.1 --algo scored --confidence
python main.py --file peptide_dp/data/demo_real.json --delta 0.1 --algo scored --confidence
python -m peptide_dp.run_all_checks
```

Show `peptide_dp/deliverables/gui_verified.png`, `presentation.pdf`, `example_output.txt` and saved CSV/JSON evidence. The GUI screenshot comes from an actual verified desktop run.

## Troubleshooting and local verification

- If Tk fails, repair Python with Tcl/Tk enabled and run `python -m tkinter`. Sandbox initialization failed during development, while the actual desktop run succeeded.
- Run `python -m peptide_dp.gui_smoke` to exercise solving, confidence, step navigation and playback termination. It opens then closes a window and saves its evidence.
- Missing confidence can be expected: unsupported convention/tolerance/score, predicted lengths outside 5-10, absent model, empty candidates and experimental inputs each show a message.
- Clean enumeration runs in a worker. Limits report incomplete output explicitly.
- Many candidates indicate ambiguity. Discuss counts and truncation instead of calling the first string correct.

Likely questions: Why one node per peak? Why omit noise? Why I/L? What is the score? Does confidence improve sequencing? Why did real calibration fail? See DISCUSSION_QA.md.

## Integrated 90-second walkthrough

1. Launch the app. Point to the automatically solved clean example and two I/L
   alternatives. Choose scored / Default / delta .1 and Run.
2. Show Candidates and the returned graph path. Open AI results for synthetic
   candidate-set confidence and its saved evaluation scope.
3. Reset in Step-by-step, advance a few updates, open DP table, then Play/Pause.
   The log supplies real transitions and predecessor witnesses.
4. Load demo_noisy.json and Run scored. Explain why clean may fail. Load
   demo_missing.json for multi-residue ambiguity and demo_ambiguous.json for I/L.
5. Load demo_real.json, Run scored with synthetic model: read the domain warning.
   Select Real pilot (experimental), Run, then show AI results and the persistent
   in-sample/failed-baseline warning. This is not validated real confidence.

Use the four verified PNG screenshots if desktop presentation fails. The 14-slide
speaker guide allocates roughly 12-15 minutes including this demo. Actual delivery
and rehearsal timing remain human tasks.
