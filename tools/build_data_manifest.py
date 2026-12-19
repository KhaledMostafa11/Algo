"""Document actual handoff data/model artifacts with portable Git checksums."""
import hashlib,json,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASELINE='1962e12784d6399c1f1e31365061fce002d3d869'

def published_bytes(path):
    data=path.read_bytes()
    return data.replace(b'\r\n',b'\n') if path.suffix in ('.json','.csv','.txt','.md','.py','.mjs') else data

def build():
    groups=[
      ('Synthetic frozen feature/label table','peptide_dp/data/handoff/synthetic_ml.jsonl.gz','Team-generated; no standalone project license declared','17,500 rows / 3,500 groups; restore or regenerate with dataset.py'),
      ('Raw annotated experimental sample','peptide_dp/data/handoff/casanovo_sample.mgf','Pinned Noble-Lab/casanovo sample; Apache-2.0 repository distribution','128 spectra / 120 raw annotation strings; restore or download pinned URL'),
      ('Real feature/label table','peptide_dp/data/handoff/real_ml_features.csv','Derived from public sample; preserve Apache attribution/terms','103 rows / 100 groups; verification export, not fitting'),
      ('Snapshot schemas/counts/hashes','peptide_dp/data/handoff/snapshot_metadata.json','Project metadata; third-party source attribution retained','Snapshot schemas, split counts, input/model hashes and replay check'),
      ('Processed experimental inputs','peptide_dp/data/real_pilot.json','Derived from public sample; preserve Apache attribution/terms','103 spectra, truth and metadata; real_data.py conversion'),
      ('Real acquisition/filter manifest','peptide_dp/data/real_metadata.json','Project metadata with upstream provenance','Exact URL, revision, SHA, exclusion/peak counts and limits'),
      ('Upstream license','peptide_dp/data/CASANOVO_LICENSE.txt','Apache License 2.0, preserved upstream text','Retain with raw/processed real data; exact public license checked'),
      ('Selected logistic/scaler artifact','peptide_dp/ml/confidence_model.json','Project-generated; no standalone project license declared','16 coefficients, intercept, means, scales, order and scope; inference needs only this model file'),
      ('Synthetic generation/split metadata','peptide_dp/ml/dataset_metadata.json','Project-generated','3500 groups, 17500 spectra, seed 252, explicit partition counts'),
      ('Frozen model evaluation','peptide_dp/ml/evaluation.json','Project-generated results; upstream data attribution retained','Synthetic/real metrics, model comparisons, calibration/coverage, bootstrap and versions'),
      ('Recorded numerical environment','peptide_dp/results/training_environment.json','Project metadata','Python/numpy/scipy/sklearn/plot/Pillow versions'),
      ('Recorded PDF environment','peptide_dp/results/authoring_environment.json','Project metadata','Python/reportlab/pypdf/Pillow versions'),
      ('Numerical dependency pins','requirements-training.txt','Dependency packages retain their own licenses','Exact recorded numerical pins for later reproduction'),
      ('Existing aggregate DP sweeps','peptide_dp/results/parameter_sweeps.csv','Project-generated','17 settings x100 cases; reproduction: python -m peptide_dp.experiments'),
      ('Existing individual DP trials','peptide_dp/results/individual_trials.csv','Project-generated','1700 rows; membership, emptiness, size, truncation and runtime'),
      ('Legacy-case result table','peptide_dp/results.csv','Project-generated','Three original cases x two algorithms; check runner can overwrite runtime values'),
      ('Verified demo previews','peptide_dp/results/demo_expected.json','Project-generated / real sample attribution','Five demo candidate previews/counts; existing scored/default/.1'),
      ('Historical actual GUI receipt','peptide_dp/results/gui_verification.json','Project-generated','Prior desktop test, not a new GUI run during handoff'),
      ('Portable PPTX validation receipt','peptide_dp/results/presentation_validation.json','Project-generated','Validation flags and presentation SHA retained; local runtime paths redacted'),
      ('Baseline preservation inventory','handoff/baseline_inventory.json','Project metadata','Baseline working/Git hashes and original local ZIP hash'),
      ('Current handoff verification','handoff/verification.json','Project metadata','21 tests/1300 comparisons, demos, preserved files and no training'),
      ('Final report','peptide_dp/deliverables/peptide_sequencing_report.pdf','Team report with cited external sources','7 pages; unchanged from scientific baseline'),
      ('Editable presentation','peptide_dp/deliverables/presentation.pptx','Team presentation with sources/notes','14 slides; unchanged from scientific baseline'),
      ('Presentation PDF','peptide_dp/deliverables/presentation.pdf','Team presentation with cited sources','14 landscape pages; unchanged'),
      ('Presentation content source','peptide_dp/deliverables/slide_content.json','Project-generated content and source notes','Shared PDF/PPTX text/notes; unchanged'),
      ('Actual GUI screenshot','peptide_dp/deliverables/gui_verified.png','Project-generated application screenshot','Prior actual desktop run; unchanged'),
      ('Official statement','SBES 252 - Project 2.pdf','Course-provided statement; no open redistribution license supplied','User-provided for this authorized course/team handoff; no broader license asserted'),
    ]
    for name in ('clean','missing','noisy','demo_clean','demo_noisy','demo_missing','demo_ambiguous','demo_real'):
        groups.append(('Prepared input '+name,'peptide_dp/data/'+name+'.json',
                       'Derived public sample; Apache attribution retained' if name=='demo_real' else 'Team-generated mathematical example',
                       'One JSON input; demo_real is a duplicate of an existing pilot spectrum, not independent data'))
    lines=['# Data and model handoff manifest','','## Integrity convention and publication','',
           'All paths are relative to the repository root. The table records actual local working bytes and published Git-normalized bytes. Existing Windows CRLF text is normalized to LF by .gitattributes when committed/cloned; its Git bytes/SHA can therefore differ from local working bytes without changing data. Gzip, MGF, PDF, PNG and PPTX are byte-preserved. SHA-256 below refers to the **published Git content**, suitable for a fresh clone. Frozen compressed/raw snapshot hashes are also in snapshot_metadata.json.','',
           'Yes means included in the final review-and-bonus handoff commit, either already tracked or added for this handoff. No Git LFS is used. A model/scaler pickle does not exist: scaling and weights are together in confidence_model.json. Baseline score/dummy fitted artifacts, real-trained models and real calibrators do not exist; saved comparison metrics do.','',
           '| Artifact | Path | Local bytes | Git bytes | SHA-256 (published) | Git tracked |','|---|---|---:|---:|---|---|']
    for name,rel,license,purpose in groups:
        path=ROOT/rel;payload=published_bytes(path)
        lines.append(f'| {name} | `{rel}` | {path.stat().st_size} | {len(payload)} | `{hashlib.sha256(payload).hexdigest()}` | Yes |')
    lines+=['','## Source, terms, purpose and regeneration','','| Path | Source / license or conditions | Purpose / reproduction |','|---|---|---|']
    for name,rel,license,purpose in groups:lines.append(f'| `{rel}` | {license} | {purpose} |')
    lines+=['','## Synthetic dataset details','',
            'The frozen gzip is the complete 17500-row JSONL feature/label table, with 3500 strict truths and 3500 I/L-normalized groups. Row keys: group, split, variant, truth, generation, features, y, strict_y, empty. No experimental spectrum was relabeled synthetic. No separate per-row raw synthetic spectrum file was persisted; seeds/configuration permit reconstruction.','',
            '| Partition | Groups | Rows | Empty | Nonempty | I/L positives | Strict positives |','|---|---:|---:|---:|---:|---:|---:|',
            '| train | 2450 | 12250 | 38 | 12212 | 9585 | 9273 |','| validation | 525 | 2625 | 10 | 2615 | 2030 | 1975 |','| test | 525 | 2625 | 9 | 2616 | 2061 | 2001 |','',
            'Groups are split before five variants; seed 252 and group/variant seed 252+i*10+v. See AI_HANDOFF for all five conditions and the exact 16-feature order. Ground truth/generation metadata are excluded from inference features. y=normalized reference inclusion in the bounded returned set; strict_y uses exact strings. Empty outputs are not classifier-fitting/scoring rows.','',
            'Restore without fitting: `python tools/restore_handoff_data.py`. Expected loader location is ignored `peptide_dp/ml/dataset.jsonl.gz`. Regenerate later on a separate branch/output copy: `python -m peptide_dp.ml.dataset --groups 3500 --seed 252`. Gzip metadata can vary on regeneration; the table hash identifies this exact frozen snapshot. A row/group/split manifest check rejects incomplete generation.','',
            'Synthetic data/model/code are team-generated project artifacts; the repository does not declare a standalone project license. Do not invent a universal open-source license. The team authorized this publication/handoff. Third-party materials retain their own conditions.','',
            '## Experimental data details','',
            'Pinned MGF: https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/sample_data/sample_preprocessed_spectra.mgf','',
            'Pinned license: https://raw.githubusercontent.com/Noble-Lab/casanovo/ec67e980019a721ec91debe1068692ba78e13ac3/LICENSE','',
            'Repository distributes this sample under Apache-2.0; upstream license text was checked against the preserved copy (newline-normalized match). Retain CASANOVO_LICENSE.txt and attribution with raw/processed/feature derivatives. Original species/run and broader original-experiment provenance/terms were not independently established; this is a public repository convenience sample, not a verified representative nine-species redistribution.','',
            'Related paper: https://proceedings.mlr.press/v162/yilmaz22a.html . Documentation: https://casanovo.readthedocs.io/en/latest/getting_started.html .','',
            '128 raw spectra, 120 raw annotation strings; 25 modified/unsupported annotations excluded; 103 eligible spectra and 100 unique eligible peptide groups. Eligible raw peaks=5633; fixed-bound/nonpositive-intensity exclusions=66; top-40 omissions=1704; retained=3863. All original spectra have 6929 peaks. SEQ supplies truth, PEPMASS precursor m/z, CHARGE precursor charge. Preprocessing is metadata/intensity based and never uses truth to pick correct peaks.','',
            'Processed real_pilot.json schema: W, mass_model=physical, peaks, intensities, source, scan, precursor_charge, raw_peak_count, truth. The CSV feature export has source_index, scan, group, split=external_test, truth, y, strict_y, empty, the ordered 16 features and synthetic_probability_diagnostic_only. All 103 rows are retained; the one empty row has no diagnostic probability. Only the 102 nonempty rows enter saved confidence metrics. Eight positives do not justify a real-trained model.','',
            'Restore raw working path `peptide_dp/data/raw/casanovo_sample.mgf` from the tracked copy with the restore utility. Acquisition/preprocessing later: `python -m peptide_dp.real_data` (checks pinned MGF SHA and requests its small license). Offline, use supplied processed data/license; no download is needed for demos or saved-model inference. Feature replay later: `python tools/export_handoff_tables.py` (requires baseline Git history; no fit/tuning).','',
            'Large source investigated, not downloaded: https://zenodo.org/records/6791263 , archive size 2408256469 bytes. MassIVE MSV000090982 was investigated, not imported as a complete dataset. No multi-gigabyte archive or Casanovo neural weights are committed.','',
            '## What is excluded and why','',
            '- `.venv/`, `__pycache__/`, `.cache/`, environment/credential files: not project artifacts.',
            '- `build/`: temporary renders, extraction checks and original local submission ZIP backup.',
            '- `peptide_dp/ml/dataset.jsonl*`: ignored working copies/temp generation; exact published copy lives in data/handoff/synthetic_ml.jsonl.gz.',
            '- `peptide_dp/data/raw/`: ignored working acquisition duplicates; the permitted small exact sample is tracked in data/handoff/.',
            '- Most `submission/*`: local convenience duplicate PDFs/guides. Canonical report/presentation are tracked under peptide_dp/deliverables/. Only source_code.zip and package_verification.json are exceptions and published.',
            '- No separately fitted baseline model files, raw per-row synthetic spectra, real-only/mixed estimator, fitted real calibrator or larger raw benchmark exist. Use documented reproduction rather than guessing filenames.','',
            '## Published source ZIP and checksum self-reference','',
            '`submission/source_code.zip` and `submission/package_verification.json` are tracked handoff artifacts. The external receipt provides the ZIP actual byte size, SHA-256, CRC/byte checks and successful clean-extraction commands. They are omitted from the source ZIP itself by the existing packager, preventing recursive ZIP inclusion. This manifest is inside the ZIP, so its ZIP-size/checksum row deliberately points to that external receipt rather than creating a self-referential digest.','',
            'The legacy receipt description says synthetic feature rows are excluded; this means only the ignored dataset.jsonl working copy. The published data/handoff/synthetic_ml.jsonl.gz is included and was checked in the archive.', '',
            'Regenerate after documentation changes: `python tools/package_submission.py`. It excludes submission/ working duplicates, heavy raw paths, synthetic working rows, drafts/caches and credentials. It includes the new small handoff snapshots, model, code, guides and final materials. Read the receipt instead of assuming an earlier archive hash remains current.','',
            '## Portable verification example','',
            'For byte-preserved data/model clones, use Get-FileHash; for existing CRLF working text compare the published Git blob explicitly:','',
            '```powershell',
            'Get-FileHash peptide_dp/data/handoff/synthetic_ml.jsonl.gz -Algorithm SHA256',
            'python -c "import hashlib,subprocess; print(hashlib.sha256(subprocess.check_output([\'git\',\'show\',\'HEAD:peptide_dp/ml/confidence_model.json\'])).hexdigest())"','```','',
            'The manifest itself and the source archive are not given impossible self-hashes. handoff/baseline_inventory.json additionally records pre-handoff local and Git hashes for all 90 scientific-baseline files. No algorithm/model/evaluation artifact was changed by this handoff.','']
    (ROOT/'DATA_MANIFEST.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    print('Manifest covers',len(groups),'important actual artifacts.')

if __name__=='__main__':build()
