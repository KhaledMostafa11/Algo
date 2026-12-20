# De Novo Peptide Sequencing

A small Python project for sequencing peptides from fragment masses. It builds a mass graph, uses dynamic programming to find candidate sequences, and includes a desktop interface for exploring spectra and candidate paths.

## Run it

Use Python 3.11 on Windows. The command line and tests use the standard library; the desktop interface requires Tcl/Tk.

```powershell
python main.py --gui
python main.py --file peptide_dp/data/demo_clean.json --delta 0.1 --algo clean
python main.py --file peptide_dp/data/demo_real.json --delta 0.1 --algo scored --confidence
```

The GUI opens in a resizable window, sized for a 1920 x 1080 display when space allows. Use its **Open JSON** button to load a spectrum file. The real example `peptide_dp/data/demo_real.json` is one processed spectrum from the included Casanovo sample; the GUI accepts one JSON spectrum at a time, not an MGF file.

## Data and confidence model

Prepared data can be restored with:

```powershell
python tools/restore_handoff_data.py
python tools/restore_handoff_data.py --verify-only
```

The repository includes synthetic training data and an experimental Casanovo sample. The default confidence model was trained on synthetic spectra. It estimates whether the known sequence appears in the bounded candidate set; it is not the probability that the top candidate is correct. The separate **Real pilot (experimental)** model uses a small sample and is not validated for real-data performance. Keep these limits in mind when interpreting scores. See [DATA_MANIFEST.md](DATA_MANIFEST.md), [GUI_GUIDE.md](GUI_GUIDE.md), and [PROJECT_GUIDE.md](PROJECT_GUIDE.md) for details.

## Checks

```powershell
python -m unittest discover -s peptide_dp/tests -v
python -m peptide_dp.run_all_checks
python -m peptide_dp.gui_smoke
```

## Project materials

- [Project guide](PROJECT_GUIDE.md)
- [GUI guide](GUI_GUIDE.md)
- [Data manifest](DATA_MANIFEST.md)
- [Demo walkthrough](DEMO_GUIDE.md)
- [Discussion questions](DISCUSSION_QA.md)
- [Presentation guide](PRESENTATION_GUIDE.md)
- [Five-member code discussion assignments (PDF)](peptide_dp/deliverables/code_discussion_assignments.pdf)
- [HTML presentation](submission/Peptide_Sequencing_Presentation.html)
- [Final audit](FINAL_AUDIT.md)
- [PDF report](peptide_dp/deliverables/peptide_sequencing_report.pdf)
- [Presentation files](peptide_dp/deliverables/)

The confidence model is an optional ranking aid. The dynamic-programming sequencer produces the candidate paths; model scores do not add candidates missing from those paths.
