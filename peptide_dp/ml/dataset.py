"""Prepare peptide-group-separated synthetic features and binary labels."""
import argparse,json,random,gzip,os
from pathlib import Path
from ..masses import AMINO_MASSES,normalize_il
from ..simulator import simulate_spectrum
from ..dp_scored import solve_scored
from .features import extract_features

ROOT=Path(__file__).parent

def prepare(groups=3500,seed=252):
    rng=random.Random(seed);seen=set();peptides=[]
    while len(peptides)<groups:
        peptide=''.join(rng.choice(tuple(AMINO_MASSES)) for _ in range(rng.randint(5,10)))
        group=normalize_il(peptide)
        if group not in seen:seen.add(group);peptides.append(peptide)
    # Split groups BEFORE generating spectrum variants. The final 15% is untouched test.
    rng.shuffle(peptides);counts={'train':0,'validation':0,'test':0};empty=dict(counts);positive=dict(counts)
    temporary=ROOT/'dataset.jsonl.gz.tmp'
    with gzip.open(temporary,'wt',encoding='utf-8') as stream:
        for index,peptide in enumerate(peptides):
            split='train' if index<int(.7*groups) else ('validation' if index<int(.85*groups) else 'test')
            for variant in range(5):
                noise=(0,2,5,8,4)[variant];missing=(0,0,1,2,1)[variant]
                error=0.0 if variant<4 else .01
                spectrum=simulate_spectrum(peptide,noise_peaks=noise,missing_count=missing,
                           measurement_error=error,seed=seed+index*10+variant,mass_model='physical')
                result=solve_scored(spectrum,.1)
                y=int(normalize_il(peptide) in {normalize_il(s) for s in result['sequences']})
                row={'group':normalize_il(peptide),'split':split,'variant':variant,'truth':peptide,
                     'generation':spectrum['simulation'],'features':extract_features(spectrum,result),
                     'y':y,'strict_y':int(peptide in result['sequences']),'empty':not result['sequences']}
                stream.write(json.dumps(row)+'\n');counts[split]+=1;empty[split]+=row['empty'];positive[split]+=y
            if (index+1)%500==0:print('Generated groups',index+1,flush=True)
    metadata={'seed':seed,'peptide_groups':groups,'spectra':sum(counts.values()),'counts':counts,
              'empty_counts':empty,'positive_counts_including_empty':positive,
              'mass_model':'physical','delta':.1,'score':'default_score','max_candidates':100,
              'length_range':[5,10],'split':'70/15/15 by I/L-normalized peptide; all variants share split',
              'target':'I/L-normalized truth appears in returned candidate set',
              'training_population':'nonempty scored-DP outputs only; no-candidate frequency reported separately'}
    os.replace(temporary,ROOT/'dataset.jsonl.gz')
    (ROOT/'dataset_metadata.json').write_text(json.dumps(metadata,indent=2));print(metadata);return metadata

def load_rows(path=None,metadata_path=None):
    """Reject partial or mismatched generation before fitting any model."""
    path=path or ROOT/'dataset.jsonl.gz';metadata_path=metadata_path or ROOT/'dataset_metadata.json'
    with gzip.open(path,'rt',encoding='utf-8') as stream:rows=[json.loads(line) for line in stream]
    metadata=json.loads(Path(metadata_path).read_text())
    counts={s:sum(r['split']==s for r in rows) for s in ('train','validation','test')}
    if len(rows)!=metadata['spectra'] or counts!=metadata['counts'] or len({r['group'] for r in rows})!=metadata['peptide_groups']:
        raise ValueError('Dataset rows disagree with generation manifest; regenerate before training')
    return rows

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--groups',type=int,default=3500);parser.add_argument('--seed',type=int,default=252)
    args=parser.parse_args();prepare(args.groups,args.seed)
