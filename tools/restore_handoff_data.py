"""Restore published data snapshots to legacy working paths; never train a model.

Run from any directory: python tools/restore_handoff_data.py [--verify-only].
An existing different working dataset is preserved and reported as an error.
"""
import argparse,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BUNDLE=ROOT/'peptide_dp/data/handoff'

def restore(verify_only=False):
    metadata=json.loads((BUNDLE/'snapshot_metadata.json').read_text(encoding='utf-8'))
    pairs=[('synthetic_ml.jsonl.gz',ROOT/'peptide_dp/ml/dataset.jsonl.gz'),
           ('casanovo_sample.mgf',ROOT/'peptide_dp/data/raw/casanovo_sample.mgf')]
    for name,destination in pairs:
        source=BUNDLE/name
        expected=metadata['artifacts'][name]['sha256']
        if hashlib.sha256(source.read_bytes()).hexdigest()!=expected:raise ValueError('Snapshot checksum mismatch: '+name)
        if destination.exists():
            if hashlib.sha256(destination.read_bytes()).hexdigest()!=expected:
                raise ValueError('Preserving different existing working file: '+str(destination.relative_to(ROOT)))
        elif not verify_only:
            destination.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,destination)
        print(('Verified ' if verify_only else 'Ready ')+name+' -> '+destination.relative_to(ROOT).as_posix())
    return True

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--verify-only',action='store_true');args=parser.parse_args();restore(args.verify_only)
