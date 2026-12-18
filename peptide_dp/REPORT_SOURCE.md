# Report source

The final report PDF is generated from `make_documents.py`. Its nine requested sections, figures, worked M table, experiment results and references are assembled in the `report()` function. Regenerate it after changing code or experiment results with:

```powershell
python -m peptide_dp.experiments
python -m peptide_dp.make_documents
```

The final rendered file is `deliverables/peptide_sequencing_report.pdf`.
