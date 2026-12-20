# Data and model handoff manifest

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


## Integrity convention and publication

All paths are relative to the repository root. The table records actual local working bytes and published Git-normalized bytes. Existing Windows CRLF text is normalized to LF by .gitattributes when committed/cloned; its Git bytes/SHA can therefore differ from local working bytes without changing data. Gzip, MGF, PDF, PNG and PPTX are byte-preserved. SHA-256 below refers to the **published Git content**, suitable for a fresh clone. Frozen compressed/raw snapshot hashes are also in snapshot_metadata.json.

Yes means tracked or included in the final local integration commit. Historical handoff receipts retain their original snapshot meanings. No Git LFS is used. A model/scaler pickle does not exist: scaling and weights are together in confidence_model.json. Baseline score/dummy fitted artifacts and real calibrators do not exist. A separate experimental real-pilot logistic artifact now exists; its grouped CV did not beat prevalence.

| Artifact | Path | Local bytes | Git bytes | SHA-256 (published) | Git tracked |
|---|---|---:|---:|---|---|
| Synthetic frozen feature/label table | `peptide_dp/data/handoff/synthetic_ml.jsonl.gz` | 1302988 | 1302988 | `0c6e98d4a13f52a4ba06495f38af5d7b6c0bed0a17061a84a3223d9f3c39bd12` | Yes |
| Raw annotated experimental sample | `peptide_dp/data/handoff/casanovo_sample.mgf` | 283459 | 283459 | `8e0df940632be956f0e2a6bb079d6ae4a3ba25bb299d7be8e0d7cb361d4bccad` | Yes |
| Real feature/label table | `peptide_dp/data/handoff/real_ml_features.csv` | 29570 | 29570 | `2299e64aa193af37d24deae5befb400f9120364a2db7b362e679ac07c89da721` | Yes |
| Snapshot schemas/counts/hashes | `peptide_dp/data/handoff/snapshot_metadata.json` | 2078 | 2078 | `4c9b6a01a87d18f1b5396ef559edc656dc718fcc0edde23d6b0c80e109d73252` | Yes |
| Processed experimental inputs | `peptide_dp/data/real_pilot.json` | 224756 | 224756 | `1be814796b1019595bc7ff6e1fdf592b4b9f0661ebc1896b4e39e136268cec40` | Yes |
| Real acquisition/filter manifest | `peptide_dp/data/real_metadata.json` | 1579 | 1579 | `0144063a1a9cabb1653747fa702b4f9f5518401d14c0f0e9177914cce2bf6598` | Yes |
| Upstream license | `peptide_dp/data/CASANOVO_LICENSE.txt` | 11342 | 11342 | `906edb891a16f6bf5852adc53046a393d4a934026b584fffa29ef65b49db4311` | Yes |
| Selected logistic/scaler artifact | `peptide_dp/ml/confidence_model.json` | 1880 | 1880 | `191e095fea86ad4cd62a2ae81e89778f632efbb8b926959d630f8969bbdb1d9b` | Yes |
| Synthetic generation/split metadata | `peptide_dp/ml/dataset_metadata.json` | 710 | 710 | `0f2042d78a26c9e456cccd26c6659d507dea9588d7ce12fab1bc5a54d18b14b0` | Yes |
| Frozen model evaluation | `peptide_dp/ml/evaluation.json` | 14627 | 14627 | `c0347e24ef96385d16544068440688d71496b2b5efe6dd2260e641cf2b14ee29` | Yes |
| Recorded numerical environment | `peptide_dp/results/training_environment.json` | 140 | 140 | `3e861a880e8e5e27d6505da30521eeafc419e4e4d971bb712ce6281ed06e45f6` | Yes |
| Recorded PDF environment | `peptide_dp/results/authoring_environment.json` | 92 | 92 | `3c77a23fdcf129b36954883b5b5d9ecffa426972998fdd69403a2826b88066d2` | Yes |
| Numerical dependency pins | `requirements-training.txt` | 98 | 98 | `bf04382cbc07f697c807b8431f35e2dbee1d3c18f9c1d361f2d7639186974054` | Yes |
| Existing aggregate DP sweeps | `peptide_dp/results/parameter_sweeps.csv` | 1163 | 1163 | `cb2476639131e0a976e322d2fb8666353db9cafb4419e3401d6a0cc6f5a184ab` | Yes |
| Existing individual DP trials | `peptide_dp/results/individual_trials.csv` | 106700 | 106700 | `3db712ea3cc0ae5c0630acb90ad84416e1b9e6522ed2b0d4a09466a4d64d291f` | Yes |
| Legacy-case result table | `peptide_dp/results.csv` | 458 | 458 | `59f52f8975db0ade5f569cfe08df1e2aee418c9c79a0e44cc53c9b41ee069e79` | Yes |
| Verified demo previews | `peptide_dp/results/demo_expected.json` | 931 | 931 | `b00ce318e58389540ec9f195e13a0f77ebde6e6e3367402842dad399d910eedd` | Yes |
| Current desktop GUI receipt | `peptide_dp/results/gui_verification.json` | 1528 | 1485 | `d3edf1e43048005ce1b9989dabcd7c721c0032112791afb28a420b5c9fe93514` | Yes |
| Portable PPTX validation receipt | `peptide_dp/results/presentation_validation.json` | 4974 | 4974 | `bf66e53a5c3008cf7af4eacd1b2de3bec67835a77c9c90b3ad99d703d7646a2f` | Yes |
| Baseline preservation inventory | `handoff/baseline_inventory.json` | 23398 | 23398 | `b2f73da2eaf7b25c92edf14649e3419cc5fd52b15058170fa6529cbfdbbafbc8` | Yes |
| Historical handoff verification | `handoff/verification.json` | 6864 | 6864 | `38f7699a1bbcd5d43c420d842de9f391728898d8af1d23b14020db8c137451ce` | Yes |
| Final report | `peptide_dp/deliverables/peptide_sequencing_report.pdf` | 150171 | 150171 | `480fc3ce49264b9a903ca39feaeed2d2d842d197e94348d3168ffd0c0d7e2a5e` | Yes |
| Editable presentation | `peptide_dp/deliverables/presentation.pptx` | 264757 | 264757 | `376319170dd398bbb960541d33437b6dcbea211ce0c11dcfdee4d7dc95eaa6e3` | Yes |
| Presentation PDF | `peptide_dp/deliverables/presentation.pdf` | 235101 | 235101 | `a735e2c2f7ee1a586eceda928d065785a4eb4b309ca0c504ae67f7d45e13044c` | Yes |
| Presentation content source | `peptide_dp/deliverables/slide_content.json` | 9314 | 9163 | `2e6e14d7c5526ea952fd6dc4a4d022c9b7ab5a3d74b9577140cea72e49509113` | Yes |
| Actual GUI screenshot | `peptide_dp/deliverables/gui_verified.png` | 95728 | 95728 | `0ca47ab4a32836bebf06dde4f674a256790485874e4b7d80c0b6277cf8aea81d` | Yes |
| Official statement | `SBES 252 - Project 2.pdf` | 137081 | 137081 | `2f69601ce25848ed66a8eb31a9520c11b215ee5e09c935cb57e955a0a3eae71b` | Yes |
| Prepared input clean | `peptide_dp/data/clean.json` | 81 | 80 | `d0df6600ff07120497ecb2cac601553a318c6eaf8ccdbf1cdf23056a8e5b7dd9` | Yes |
| Prepared input missing | `peptide_dp/data/missing.json` | 68 | 67 | `72a2b003f7a7262612262b442a7f148ec1384ac0d39b24edaed2ec62ab02d40e` | Yes |
| Prepared input noisy | `peptide_dp/data/noisy.json` | 100 | 99 | `be5df435d014675ee8238c94fe2fb527d7ac7bad5258144fa3ff1e276c22443b` | Yes |
| Prepared input demo_clean | `peptide_dp/data/demo_clean.json` | 553 | 553 | `8118db9f8b79e71cf0113d11e5272991d9f11973c914ccf28dff89d8a6b52952` | Yes |
| Prepared input demo_noisy | `peptide_dp/data/demo_noisy.json` | 713 | 713 | `d99ed84a63610077ca40f4d086bd80172ba2f8571b1e012b6c4da516b76cfe59` | Yes |
| Prepared input demo_missing | `peptide_dp/data/demo_missing.json` | 348 | 348 | `9aceddd73d9bbe3e06cfd565d99e0fbe99ecab0dc296241a3d52defc5bc10474` | Yes |
| Prepared input demo_ambiguous | `peptide_dp/data/demo_ambiguous.json` | 392 | 392 | `ee6ba135311bd49367a21b5845e0d2ddce3559a034b7f84c210d6fd326b320d1` | Yes |
| Prepared input demo_real | `peptide_dp/data/demo_real.json` | 1412 | 1412 | `1dca0a72a32442e2a898106901845c1fdb33564b5bda34028600012399380368` | Yes |

## Source, terms, purpose and regeneration

| Path | Source / license or conditions | Purpose / reproduction |
|---|---|---|
| `peptide_dp/data/handoff/synthetic_ml.jsonl.gz` | Team-generated; no standalone project license declared | 17,500 rows / 3,500 groups; restore or regenerate with dataset.py |
| `peptide_dp/data/handoff/casanovo_sample.mgf` | Pinned Noble-Lab/casanovo sample; Apache-2.0 repository distribution | 128 spectra / 120 raw annotation strings; restore or download pinned URL |
| `peptide_dp/data/handoff/real_ml_features.csv` | Derived from public sample; preserve Apache attribution/terms | 103 rows / 100 groups; verification export, not fitting |
| `peptide_dp/data/handoff/snapshot_metadata.json` | Project metadata; third-party source attribution retained | Snapshot schemas, split counts, input/model hashes and replay check |
| `peptide_dp/data/real_pilot.json` | Derived from public sample; preserve Apache attribution/terms | 103 spectra, truth and metadata; real_data.py conversion |
| `peptide_dp/data/real_metadata.json` | Project metadata with upstream provenance | Exact URL, revision, SHA, exclusion/peak counts and limits |
| `peptide_dp/data/CASANOVO_LICENSE.txt` | Apache License 2.0, preserved upstream text | Retain with raw/processed real data; exact public license checked |
| `peptide_dp/ml/confidence_model.json` | Project-generated; no standalone project license declared | 16 coefficients, intercept, means, scales, order and scope; inference needs only this model file |
| `peptide_dp/ml/dataset_metadata.json` | Project-generated | 3500 groups, 17500 spectra, seed 252, explicit partition counts |
| `peptide_dp/ml/evaluation.json` | Project-generated results; upstream data attribution retained | Synthetic/real metrics, model comparisons, calibration/coverage, bootstrap and versions |
| `peptide_dp/results/training_environment.json` | Project metadata | Python/numpy/scipy/sklearn/plot/Pillow versions |
| `peptide_dp/results/authoring_environment.json` | Project metadata | Python/reportlab/pypdf/Pillow versions |
| `requirements-training.txt` | Dependency packages retain their own licenses | Exact recorded numerical pins for later reproduction |
| `peptide_dp/results/parameter_sweeps.csv` | Project-generated | 17 settings x100 cases; reproduction: python -m peptide_dp.experiments |
| `peptide_dp/results/individual_trials.csv` | Project-generated | 1700 rows; membership, emptiness, size, truncation and runtime |
| `peptide_dp/results.csv` | Project-generated | Three original cases x two algorithms; check runner can overwrite runtime values |
| `peptide_dp/results/demo_expected.json` | Project-generated / real sample attribution | Five demo candidate previews/counts; existing scored/default/.1 |
| `peptide_dp/results/gui_verification.json` | Project-generated | Prior desktop test, not a new GUI run during handoff |
| `peptide_dp/results/presentation_validation.json` | Project-generated | Validation flags and presentation SHA retained; local runtime paths redacted |
| `handoff/baseline_inventory.json` | Project metadata | Baseline working/Git hashes and original local ZIP hash |
| `handoff/verification.json` | Project metadata | 21 tests/1300 comparisons, demos, preserved files and no training |
| `peptide_dp/deliverables/peptide_sequencing_report.pdf` | Team report with cited external sources | 7 pages; unchanged from scientific baseline |
| `peptide_dp/deliverables/presentation.pptx` | Team presentation with sources/notes | 14 slides; unchanged from scientific baseline |
| `peptide_dp/deliverables/presentation.pdf` | Team presentation with cited sources | 14 landscape pages; unchanged |
| `peptide_dp/deliverables/slide_content.json` | Project-generated content and source notes | Shared PDF/PPTX text/notes; unchanged |
| `peptide_dp/deliverables/gui_verified.png` | Project-generated application screenshot | Prior actual desktop run; unchanged |
| `SBES 252 - Project 2.pdf` | Course-provided statement; no open redistribution license supplied | User-provided for this authorized course/team handoff; no broader license asserted |
| `peptide_dp/data/clean.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/missing.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/noisy.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/demo_clean.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/demo_noisy.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/demo_missing.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/demo_ambiguous.json` | Team-generated mathematical example | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |
| `peptide_dp/data/demo_real.json` | Derived public sample; Apache attribution retained | One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data |

## Synthetic dataset details

The frozen gzip is the complete 17500-row JSONL feature/label table, with 3500 strict truths and 3500 I/L-normalized groups. Row keys: group, split, variant, truth, generation, features, y, strict_y, empty. No experimental spectrum was relabeled synthetic. No separate per-row raw synthetic spectrum file was persisted; seeds/configuration permit reconstruction.

| Partition | Groups | Rows | Empty | Nonempty | I/L positives | Strict positives |
|---|---:|---:|---:|---:|---:|---:|
| train | 2450 | 12250 | 38 | 12212 | 9585 | 9273 |
| validation | 525 | 2625 | 10 | 2615 | 2030 | 1975 |
| test | 525 | 2625 | 9 | 2616 | 2061 | 2001 |

Groups are split before five variants; seed 252 and group/variant seed 252+i*10+v. See AI_HANDOFF for all five conditions and the exact 16-feature order. Ground truth/generation metadata are excluded from inference features. y=normalized reference inclusion in the bounded returned set; strict_y uses exact strings. Empty outputs are not classifier-fitting/scoring rows.

Restore without fitting: `python tools/restore_handoff_data.py`. Expected loader location is ignored `peptide_dp/ml/dataset.jsonl.gz`. Regenerate later on a separate branch/output copy: `python -m peptide_dp.ml.dataset --groups 3500 --seed 252`. Gzip metadata can vary on regeneration; the table hash identifies this exact frozen snapshot. A row/group/split manifest check rejects incomplete generation.

Synthetic data/model/code are team-generated project artifacts; the repository does not declare a standalone project license. Do not invent a universal open-source license. The team authorized this publication/handoff. Third-party materials retain their own conditions.

## Experimental data details

Pinned MGF: https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/sample_data/sample_preprocessed_spectra.mgf

Pinned license: https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/LICENSE

Repository distributes this sample under Apache-2.0; upstream license text was checked against the preserved copy (newline-normalized match). Retain CASANOVO_LICENSE.txt and attribution with raw/processed/feature derivatives. Original species/run and broader original-experiment provenance/terms were not independently established; this is a public repository convenience sample, not a verified representative nine-species redistribution.

Related paper: https://proceedings.mlr.press/v162/yilmaz22a.html . Documentation: https://casanovo.readthedocs.io/en/latest/getting_started.html .

128 raw spectra, 120 raw annotation strings; 25 modified/unsupported annotations excluded; 103 eligible spectra and 100 unique eligible peptide groups. Eligible raw peaks=5633; fixed-bound/nonpositive-intensity exclusions=66; top-40 omissions=1704; retained=3863. All original spectra have 6929 peaks. SEQ supplies truth, PEPMASS precursor m/z, CHARGE precursor charge. Preprocessing is metadata/intensity based and never uses truth to pick correct peaks.

Processed real_pilot.json schema: W, mass_model=physical, peaks, intensities, source, scan, precursor_charge, raw_peak_count, truth. The CSV feature export has source_index, scan, group, split=external_test, truth, y, strict_y, empty, the ordered 16 features and synthetic_probability_diagnostic_only. All 103 rows are retained; the one empty row has no diagnostic probability. Only the 102 nonempty rows enter saved confidence metrics. Eight positives do not justify a real-trained model.

Restore raw working path `peptide_dp/data/raw/casanovo_sample.mgf` from the tracked copy with the restore utility. Acquisition/preprocessing later: `python -m peptide_dp.real_data` (checks pinned MGF SHA and requests its small license). Offline, use supplied processed data/license; no download is needed for demos or saved-model inference. Feature replay later: `python tools/export_handoff_tables.py` (requires baseline Git history; no fit/tuning).

Large source investigated, not downloaded: https://zenodo.org/records/6791263 , archive size 2408256469 bytes. MassIVE MSV000090982 was investigated, not imported as a complete dataset. No multi-gigabyte archive or Casanovo neural weights are committed.

## New branch diagnostics

No new spectra were added. On `real-data-improvements`, the opt-in Top-K comparison, real-pilot audit, and separate experimental fit are:

| Artifact | Size | SHA-256 | Scope |
|---|---:|---|---|
| `peptide_dp/results/topk_experiment.json` | 1,074 bytes | `0fee0757669b305faeb8706985b0980b65ec6f64db9b1fb70eb97d2c96bb46fb` | Replayed frozen synthetic test groups and existing real pilot; no training or data changes |
| `peptide_dp/results/real_failure_audit.md` | 3,384 bytes | `e5b59ff6acc326c9fab4e3656b106d48ae90ffecc9a6a8936c8261cb01039b3a` | Diagnostic interpretation of existing 103-spectrum pilot |
| `peptide_dp/ml/confidence_model_real_pilot.json` | 4,157 bytes | `7f3256ab13cb6418ab70e6b2e749e7b0d69fdfa0efb39b46eee6eaa323497bf1` | Separate experimental logistic fit on 102 nonempty real feature rows; 8 positives |
| `peptide_dp/results/real_model_evaluation.json` | 1,526 bytes | `24f3605ee63c04c61c68f8cce8b44288f949c4667119833a46fea332ed90e92a` | Four-fold peptide-group CV; Brier compared with fold prevalence |
| Current integration preservation receipt | `peptide_dp/results/integration_verification.json` | 6275 | 6275 | `4485171c06fa596bdd4990af503a2067f235ca347e82f8aa3a590253467c3e71` | Yes |
| Synthetic AI screenshot | `peptide_dp/deliverables/gui_ai_verified.png` | 105710 | 105710 | `5aa62604ea776679d7dfe249970b45404248501b669f314db7ef56b86234dc7f` | Yes |
| DP table screenshot | `peptide_dp/deliverables/gui_table_verified.png` | 106294 | 106294 | `66e7a22a6d81db34ea164f2128603cd71f459383fea27455841c2a7765c85b19` | Yes |
| Real-pilot AI screenshot | `peptide_dp/deliverables/gui_real_model_verified.png` | 123796 | 123796 | `525c4d309e1f247461d99a156a9fe8d53e02bda8ed7443c4a0858a49f4aa3a61` | Yes |

Reproduce the comparison after restoring the ignored synthetic working table: `python tools/restore_handoff_data.py`, then `python tools/compare_topk.py`. The real pilot is reused diagnostic data, not an independent validation set.

## What is excluded and why

- `.venv/`, `__pycache__/`, `.cache/`, environment/credential files: not project artifacts.
- `build/`: temporary renders, extraction checks and original local submission ZIP backup.
- `peptide_dp/ml/dataset.jsonl*`: ignored working copies/temp generation; exact published copy lives in data/handoff/synthetic_ml.jsonl.gz.
- `peptide_dp/data/raw/`: ignored working acquisition duplicates; the permitted small exact sample is tracked in data/handoff/.
- Most `submission/*`: local convenience duplicate PDFs/guides. Canonical report/presentation are tracked under peptide_dp/deliverables/. Only source_code.zip and package_verification.json are exceptions and published.
- The frozen baseline has no separately saved prevalence/score-only estimator or real calibrator. This branch adds a separate experimental real-pilot fit, but no validated real calibrator or larger raw benchmark. Raw per-row synthetic spectra are not stored. Use documented reproduction rather than guessing filenames.

## Published source ZIP and checksum self-reference

`submission/source_code.zip` and `submission/package_verification.json` are tracked handoff artifacts. The external receipt provides the ZIP actual byte size, SHA-256, CRC/byte checks and successful clean-extraction commands. They are omitted from the source ZIP itself by the existing packager, preventing recursive ZIP inclusion. This manifest is inside the ZIP, so its ZIP-size/checksum row deliberately points to that external receipt rather than creating a self-referential digest.

The legacy receipt description says synthetic feature rows are excluded; this means only the ignored dataset.jsonl working copy. The published data/handoff/synthetic_ml.jsonl.gz is included and was checked in the archive.

Regenerate after documentation changes: `python tools/package_submission.py`. It excludes submission/ working duplicates, heavy raw paths, synthetic working rows, drafts/caches and credentials. It includes the new small handoff snapshots, model, code, guides and final materials. Read the receipt instead of assuming an earlier archive hash remains current.

## Portable verification example

For byte-preserved data/model clones, use Get-FileHash; for existing CRLF working text compare the published Git blob explicitly:

```powershell
Get-FileHash peptide_dp/data/handoff/synthetic_ml.jsonl.gz -Algorithm SHA256
python -c "import hashlib,subprocess; print(hashlib.sha256(subprocess.check_output(['git','show','HEAD:peptide_dp/ml/confidence_model.json'])).hexdigest())"
```

The manifest itself and the source archive are not given impossible self-hashes. handoff/baseline_inventory.json additionally records pre-handoff local and Git hashes for all 90 scientific-baseline files. No algorithm/model/evaluation artifact was changed by this handoff.

## Final HTML presentation delivery

The current primary presentation is the self-contained 16-slide HTML deck. The existing 14-slide PPTX/PDF remain byte-preserved. The five-presenter guide targets 13:40 including the GUI demo and handoffs. Browser verification used actual offline Edge renders, checked every slide, controls, fullscreen and solver-derived DP states, and produced a 16-page print check. No algorithm, model fitting or saved scientific experiment changed.

| Artifact | Bytes | SHA-256 (LF text) |
|---|---:|---|
| submission/Peptide_Sequencing_Presentation.html | 189442 | 97a0efdad9fd171a2578dc3ed51949a4eaff85bbc838077f18e639f228678004 |
| peptide_dp/results/html_presentation_verification.json | 3383 | d00d36a26be1a61c6d1f035b9ff1da6114f76781d8c194c8d2084b555c079021 |
| PRESENTATION_GUIDE.md | 14817 | 0c80b2d132190dcaaccff9adf9c4fb4b5ead2b60d0943b522231da14b8f43085 |
