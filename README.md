# Peptide sequencing project

Course project: de novo peptide sequencing from tandem mass spectra, based on Chen et al.'s NC-spectrum graph and dynamic-programming tables.

## Run

From the repository root with Python 3:

```powershell
python main.py --file peptide_dp/data/clean.json --delta 0.1 --algo clean
python main.py --file peptide_dp/data/noisy.json --delta 0.1 --algo scored
python main.py --gui
```

Run all checks and sample cases:

```powershell
python -m peptide_dp.run_all_checks
```

Rebuild the 50-peptide parameter sweeps and PNG charts, then regenerate the report and slides:

```powershell
python -m peptide_dp.experiments
python -m peptide_dp.make_documents
```

See [the detailed project README](peptide_dp/README.md), [two-minute demo and FAQ](peptide_dp/DEMO_AND_QA.md), [six-page report](peptide_dp/deliverables/peptide_sequencing_report.pdf), and [14-slide presentation](peptide_dp/deliverables/presentation.pdf).

The data are simulated examples. The clean method is for clean spectra; the scored method is intended to tolerate extra peaks. Results and implementation limits are documented in the report.
