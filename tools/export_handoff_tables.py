"""Export the frozen real pilot's features/labels, without fitting or tuning.

This replays the existing 103 inputs at scored/default/delta=.1 and asserts that
the results agree with the saved baseline. No baseline file is overwritten.
"""
import csv,gzip,hashlib,json,math,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from peptide_dp.dp_scored import solve_scored
from peptide_dp.masses import normalize_il
from peptide_dp.ml.features import FEATURE_NAMES,extract_features

BUNDLE=ROOT/'peptide_dp/data/handoff'
BASELINE='1962e12784d6399c1f1e31365061fce002d3d869'

def git_hash(name):
    return hashlib.sha256(subprocess.check_output(['git','show',BASELINE+':'+name],cwd=ROOT)).hexdigest()

def export():
    BUNDLE.mkdir(parents=True,exist_ok=True)
    model=json.loads((ROOT/'peptide_dp/ml/confidence_model.json').read_text())
    saved=json.loads((ROOT/'peptide_dp/ml/evaluation.json').read_text())['real_pilot']
    inputs=json.loads((ROOT/'peptide_dp/data/real_pilot.json').read_text());rows=[];probabilities=[]
    for index,spectrum in enumerate(inputs):
        result=solve_scored(spectrum,.1);features=extract_features(spectrum,result);empty=not result['sequences']
        target=int(normalize_il(spectrum['truth']) in {normalize_il(s) for s in result['sequences']})
        p=None
        if not empty:
            value=model['intercept']+sum(c*(features[n]-m)/s for n,c,m,s in zip(model['features'],model['coefficients'],model['means'],model['scales']))
            p=1/(1+math.exp(-max(-700,min(700,value))))
            probabilities.append((target,min(1-1e-9,max(1e-9,p))))
        rows.append({'source_index':index,'scan':spectrum.get('scan'),'group':normalize_il(spectrum['truth']),
                     'split':'external_test','truth':spectrum['truth'],'y':target,
                     'strict_y':int(spectrum['truth'] in result['sequences']),'empty':int(empty),
                     **features,'synthetic_probability_diagnostic_only':p})
    brier=sum((p-y)**2 for y,p in probabilities)/len(probabilities)
    assert len(rows)==saved['evaluated_spectra'] and sum(r['empty'] for r in rows)==saved['no_candidate']
    assert sum(r['y'] for r in rows)==saved['il_recovered'] and sum(r['strict_y'] for r in rows)==saved['strict_recovered']
    assert abs(brier-saved['models']['logistic']['brier'])<1e-12
    with (BUNDLE/'real_ml_features.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows)
    with gzip.open(BUNDLE/'synthetic_ml.jsonl.gz','rt',encoding='utf-8') as stream:synthetic=[json.loads(line) for line in stream]
    from peptide_dp.real_data import parse_mgf
    raw=list(parse_mgf((BUNDLE/'casanovo_sample.mgf').read_text(encoding='utf-8')))
    metadata={'baseline_commit':BASELINE,'scope':'Frozen data copy and verification replay only; no model fitting, parameter changes or new experiments.',
              'feature_order':FEATURE_NAMES,'synthetic':{'spectra':len(synthetic),'strict_unique_peptides':len({r['truth'] for r in synthetic}),
              'il_groups':len({r['group'] for r in synthetic}),'split_spectra':{},'split_groups':{},'empty':{},'positives':{},'strict_positives':{}},
              'real':{'raw_spectra':len(raw),'raw_unique_annotation_strings':len({r.get('SEQ','') for r in raw}),
              'eligible_spectra':len(rows),'eligible_unique_il_groups':len({r['group'] for r in rows}),
              'nonempty':len(probabilities),'positives':sum(r['y'] for r in rows),'strict_positives':sum(r['strict_y'] for r in rows),
              'brier_replay':brier,'partition':'external_test only; no real model fit or calibration'},
              'input_git_sha256':git_hash('peptide_dp/data/real_pilot.json'),
              'model_git_sha256':git_hash('peptide_dp/ml/confidence_model.json'),'artifacts':{}}
    for split in ('train','validation','test'):
        subset=[r for r in synthetic if r['split']==split]
        for field,value in [('split_spectra',len(subset)),('split_groups',len({r['group'] for r in subset})),
                            ('empty',sum(r['empty'] for r in subset)),('positives',sum(r['y'] for r in subset)),('strict_positives',sum(r['strict_y'] for r in subset))]:
            metadata['synthetic'][field][split]=value
    for name in ('synthetic_ml.jsonl.gz','casanovo_sample.mgf','real_ml_features.csv'):
        payload=(BUNDLE/name).read_bytes();metadata['artifacts'][name]={'bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()}
    (BUNDLE/'snapshot_metadata.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(metadata,indent=2));return metadata

if __name__=='__main__':export()
