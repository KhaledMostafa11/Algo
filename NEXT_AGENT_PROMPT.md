# Next agent: integrated GUI review

Read INTEGRATION_REPORT.md, README.md, GUI_GUIDE.md, AI_HANDOFF.md and the current
Git state first. Use final-gui-integration based on merged main 1894e4e. Do not
merge review-and-bonus again, retrain, replace saved results, push or merge into
main without the user's explicit approval. Preserve both saved models and the
opt-in Top-K experiment. Historical handoff instructions refer to older states.

Run `python -B -m unittest discover -s peptide_dp/tests -v`. Desktop verification
is `python -B -m peptide_dp.gui_smoke` with working Tcl/Tk and Pillow. It writes
screenshots and a GUI receipt. `python main.py --gui` launches offline.
The source ZIP has been exercised after clean extraction with site packages
disabled. Details and known scientific limitations are in INTEGRATION_REPORT.md.
