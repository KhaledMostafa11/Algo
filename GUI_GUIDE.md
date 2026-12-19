# GUI guide

Run the app from the repository folder:

```powershell
python main.py --gui
```

The window opens with `demo_clean.json` selected, loaded, and solved so the graph and candidate list are visible right away. Spectrum and method controls are grouped in a scrollable left panel; the graph and result tabs stay visible on the right. The interface uses a pale blue background, dark headings, white work areas, and a coral Run button. The GUI shows the DP solving process; it does not train a model.

## The four steps in the window

- **1. Spectrum**: select a bundled example and press `Load sample`, open a single-spectrum JSON, or enter precursor mass **W** and comma-separated fragment masses. The GUI does not open MGF files or the full pilot list directly. `demo_real.json` is a real Casanovo pilot spectrum; the other examples are teaching cases.
- **2. Method**: `clean` lists valid candidates. `scored` ranks paths using the selected path score. **Tolerance delta** is the full mass tolerance width; the default 0.1 Da allows a difference up to 0.05 Da. Keep the sample's **Mass convention** when solving a prepared example. The candidate-set estimate is not sequencing accuracy: the synthetic option is calibrated on simulated data, and the real-pilot option is experimental.
- **Optional: make a test spectrum**: enter a peptide and choose how many peaks to omit or add as noise, then press `Simulate`.
- **Run** solves the current spectrum. **Run all examples** checks the bundled examples against their known simulated answers.

## Results

- **Spectrum graph**: dots are possible fragment positions and arcs are residue links. Red arcs show one selected candidate path. Alternative links are hidden initially; check `Show alternative links` to display them.
- **Candidates**: candidate sequences first, then path score, output limit, and model estimate when available. A candidate list contains possibilities; it does not confirm which peptide is biologically correct.
- **DP table**: `clean` shows M reachability cells; `scored` shows Q scores. `-inf` means no path reached that cell.
- **Step-by-step**: recurrence updates and backtracking. Use `Previous step`, `Next step`, and `Play`; the current cell and graph edge are highlighted where available.

## Suggested demo

1. Choose `demo_clean.json`, press `Load sample`, set `clean`, and press `Run`.
2. Point to the graph path, M table, candidate output, and DP log.
3. Change to `scored` and press `Run` to show Q scores and the noisy-input method.
4. Choose `demo_real.json`, press `Load sample`, set `scored`, and press `Run`. The candidate list includes the sample reference `IAHYNKR`. The synthetic confidence option is suppressed for this real spectrum.
5. Select `Real pilot (experimental)` to see the separately trained pilot-model score. This sample was in training, so the GUI labels the score in-sample and shows its grouped-CV Brier against the prevalence baseline. Do not present it as validated confidence.

## What the model messages mean

The synthetic model estimates whether the correct peptide appears anywhere in the returned candidate set. It does not choose or generate the sequence. The real-pilot model was fit to 102 nonempty real feature rows, of which only 8 were positive. Its four-fold peptide-group CV Brier score is 0.082; the fold-training-prevalence baseline is 0.072, where lower is better. The real-pilot score is experimental and did not beat that baseline. The model and evaluation are kept separate from the synthetic model.
