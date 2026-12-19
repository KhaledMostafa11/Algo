# Live demo guide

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
