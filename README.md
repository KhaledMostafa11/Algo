# De Novo Peptide Sequencing with Dynamic Programming

NC-spectrum graph sequencing with clean/scored DP and optional synthetic candidate-set confidence. DP remains the primary algorithm.

## Setup (PowerShell, Python 3.10+)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

The prepared CLI, tests and saved-model inference use the standard library. GUI needs working Tcl/Tk (included in the standard Windows Python installer). The requirements support optional training, figures and PDF authoring. The offline demonstration needs no GPU, network or large dataset.

```powershell
python main.py --gui
python main.py --file peptide_dp/data/demo_clean.json --delta 0.1 --algo scored --confidence
python main.py --file peptide_dp/data/clean.json --delta 0.1 --algo clean
python -m peptide_dp.run_all_checks
python -m unittest discover -s peptide_dp/tests -v
python -m peptide_dp.gui_smoke
```

## Reproduce measured outputs

```powershell
python -m peptide_dp.experiments
python -m peptide_dp.real_data
python -m peptide_dp.ml.dataset --groups 3500 --seed 252
python -m peptide_dp.ml.train
python tools/make_figures.py
python tools/build_content.py
python -m peptide_dp.make_documents
python tools/build_guides.py
python tools/package_submission.py
```

Recorded training used Python 3.11.3. `python -m pip install -r requirements-training.txt` pins the numerical training dependencies; exact training/authoring versions are in `peptide_dp/results/*_environment.json`.

`real_data` downloads a pinned 283 KB sample when absent. A processed pilot and license are included. Raw downloads and synthetic feature rows are ignored by Git. The saved model does not require sklearn for inference.

Prepared deliverables are in `peptide_dp/deliverables`: seven-page report, editable PPTX, 16:9 presentation PDF and verified GUI image. Optional PPTX regeneration uses `tools/build_slides.mjs` and an existing `@oai/artifact-tool` installation supplied through `ARTIFACT_TOOL_ROOT`; ordinary project operation and PDF regeneration do not require it.

Study `PROJECT_GUIDE.md`, `SOURCE_MAP.md`, `DISCUSSION_QA.md`, `PRESENTATION_GUIDE.md`, `DEMO_GUIDE.md` and `FINAL_AUDIT.md`.

## Scientific scope

Recovery means membership in a bounded candidate set, reported both strictly and with I/L normalization. No Top-K graph-path or unique biological reconstruction claim is made. Synthetic confidence failed to calibrate on the small experimental pilot, so those inputs suppress percentages. This is not clinical or representative real-data validation. Official team uniqueness, authorship and actual live presentation require human confirmation.
