# GUI guide

Run the app from the repository folder:

```powershell
python main.py --gui
```

The window opens with `demo_clean.json` selected and loaded. The GUI shows the DP solving process; it does not train a model.

## Controls across the top

- **W**: neutral mass of the precursor peptide.
- **Peaks**: comma-separated observed fragment masses. `Open JSON...` loads a prepared one-spectrum JSON file; the GUI does not open MGF files or the full 103-spectrum pilot list directly.
- **delta**: full mass tolerance width for matching a graph edge to a residue string. The default is 0.1 Da, so a match may differ by up to 0.05 Da.
- **Algorithm**: `clean` runs the Boolean M dynamic program; `scored` runs the noisy-spectrum Q dynamic program and selects a highest-scoring graph path.
- **Score**: used only by `scored`. `Default` gives each edge a point plus a small intensity bonus. `Short edges` favors shorter residue labels. `Intensity` favors edges touching stronger peaks. Leave this on `Default` for the saved synthetic confidence model.
- **Peptide to simulate**: peptide letters for a teaching spectrum. The default is `ACD`.
- **Missing count**: number of simulated fragment ions to leave out.
- **Noise count**: number of random peaks to add to a simulated spectrum.
- **Sample**: a prepared JSON example. Choose one and press `Load sample` to fill the mass and peak fields. `demo_real.json` is a real Casanovo pilot spectrum; the other demo cases are teaching examples.
- **Mass convention**: `physical` uses proton and water mass corrections. `approximate` uses the legacy simplified coordinates. Loading a sample selects its convention automatically. Keep the supplied setting when running a prepared sample.
- **Confidence model**: `Synthetic (default)` uses the synthetic-trained model when its input conditions match. `Real pilot (experimental)` uses the separate fit to the small annotated real pilot and marks scores from pilot training scans as in-sample.

## Main panels

- **Graph, upper left**: dots are possible fragment positions. Arcs are mass-compatible residue links. Red arcs show the selected path; pale arcs show other possible links.
- **DP table, upper right**: `clean` displays M reachability cells. `scored` displays Q scores. `-inf` means that no path reached the cell. The yellow cell follows the current step in the log.
- **Result, lower left**: model notice first, then candidate sequences, path score and output cap status. It has a scrollbar for long candidate lists. A candidate list is a set of possibilities; it does not prove that every candidate is biologically correct.
- **DP log, lower right**: recurrence updates and the selected path. It has a scrollbar; use the step controls to follow how the result was built.

## Buttons

- **Open JSON...**: load one spectrum saved as a JSON object with `W` and `peaks`.
- **Load sample**: load the selected prepared example.
- **Simulate**: create a spectrum from the peptide and missing/noise counts above.
- **Run**: solve the current spectrum.
- **Run all**: solve each prepared example using the selected algorithm and show candidate recovery against the example annotations.
- **Previous step**, **Next step**, **Play**: move through or animate the DP log and highlight the related table cell/path edge.

## Suggested demo

1. Choose `demo_clean.json`, press `Load sample`, set `clean`, and press `Run`.
2. Point to the graph path, M table, candidate output, and DP log.
3. Change to `scored` and press `Run` to show Q scores and the noisy-input method.
4. Choose `demo_real.json`, press `Load sample`, set `scored`, and press `Run`. The candidate list includes the sample reference `IAHYNKR`. The synthetic confidence option is suppressed for this real spectrum.
5. Select `Real pilot (experimental)` to see the separately trained pilot-model score. This sample was in training, so the GUI labels the score in-sample and shows its grouped-CV Brier against the prevalence baseline. Do not present it as validated confidence.

## What the model messages mean

The synthetic model estimates whether the correct peptide appears anywhere in the returned candidate set. It does not choose or generate the sequence. The real-pilot model was fit to 102 nonempty real feature rows, of which only 8 were positive. Its four-fold peptide-group CV Brier score is 0.082; the fold-training-prevalence baseline is 0.072, where lower is better. The real-pilot score is experimental and did not beat that baseline. The model and evaluation are kept separate from the synthetic model.
