"""Acquire a pinned, small public experimental MGF sample and adapt metadata.

No annotation is consulted while filtering or converting peaks. Fragment charge
is unknown: all peaks receive a singly charged interpretation; other charge
states and ion types remain noise. This is a limited external pilot.
"""
import hashlib,json,re,urllib.request
from collections import Counter
from pathlib import Path
from .masses import AMINO_MASSES,PROTON,WATER

ROOT=Path(__file__).parent
REVISION='ec67e980019a721ec91debe1068692ba78e13ac3'
URL=f'https://raw.githubusercontent.com/Noble-Lab/casanovo/{REVISION}/sample_data/sample_preprocessed_spectra.mgf'
EXPECTED_SHA256='8e0df940632be956f0e2a6bb079d6ae4a3ba25bb299d7be8e0d7cb361d4bccad'

def parse_mgf(text):
    current=None
    for line in text.splitlines():
        line=line.strip()
        if line=='BEGIN IONS':current={'peaks':[],'intensities':[]}
        elif line=='END IONS':
            if current is not None:yield current
            current=None
        elif current is not None and '=' in line:
            key,value=line.split('=',1);current[key]=value
        elif current is not None and line and not line.startswith('#'):
            values=line.split();current['peaks'].append(float(values[0]));current['intensities'].append(float(values[1]))

def convert_spectrum(record,max_peaks=40):
    """Neutral precursor M=z*(precursor_mz-H+); graph endpoints 0,M-H2O.

    For a singly charged peak f: b interpretation f-H+, y interpretation
    M+H+-f. Both equal residue-prefix coordinates for their respective ions.
    """
    z=int(re.fullmatch(r'(\d+)\+?',record['CHARGE']).group(1))
    if not 1<=z<=6:raise ValueError('unsupported precursor charge')
    W=z*(float(record['PEPMASS'].split()[0])-PROTON);terminal=W-WATER
    usable=[(m,i) for m,i in zip(record['peaks'],record['intensities']) if WATER+PROTON<=m<=terminal+PROTON and i>0]
    usable=sorted(sorted(usable,key=lambda x:(-x[1],x[0]))[:max_peaks])
    maximum=max((i for _,i in usable),default=1)
    return {'W':W,'mass_model':'physical','peaks':[m for m,_ in usable],
            'intensities':[i/maximum for _,i in usable],
            'source':'Casanovo public experimental sample','scan':record.get('SCANS'),
            'precursor_charge':z,'raw_peak_count':len(record['peaks'])}

def acquire():
    raw=ROOT/'data'/'raw';raw.mkdir(parents=True,exist_ok=True)
    path=raw/'casanovo_sample.mgf'
    if not path.exists():
        with urllib.request.urlopen(URL,timeout=45) as response:payload=response.read(1_000_001)
        if len(payload)>1_000_000:raise ValueError('sample exceeds download limit')
        path.write_bytes(payload)
    payload=path.read_bytes()
    if hashlib.sha256(payload).hexdigest()!=EXPECTED_SHA256:raise ValueError('MGF does not match the pinned sample hash')
    records=list(parse_mgf(payload.decode()));counts=Counter();spectra=[]
    for record in records:
        truth=record.get('SEQ','')
        # Annotation-based eligibility only: no modifications or unsupported residues.
        if not truth or any(a not in AMINO_MASSES for a in truth):counts['modified_or_unsupported_annotation']+=1;continue
        try:spectrum=convert_spectrum(record)
        except (ValueError,KeyError,AttributeError):counts['invalid_metadata']+=1;continue
        if not spectrum['peaks']:counts['no_usable_peaks']+=1;continue
        counts['eligible_raw_peaks']+=len(record['peaks'])
        terminal=spectrum['W']-WATER
        admissible=sum(WATER+PROTON<=m<=terminal+PROTON and i>0 for m,i in zip(record['peaks'],record['intensities']))
        counts['mass_or_intensity_peak_exclusions']+=len(record['peaks'])-admissible
        counts['top40_peak_exclusions']+=max(0,admissible-40)
        spectrum['truth']=truth;spectra.append(spectrum)
    out=ROOT/'data'/'real_pilot.json';out.write_text(json.dumps(spectra,indent=2))
    metadata={'dataset':'Casanovo small preprocessed experimental sample','url':URL,'revision':REVISION,
              'sha256':hashlib.sha256(payload).hexdigest(),'download_bytes':len(payload),
              'original_format':'annotated MGF; SEQ supplies the reference peptide',
              'original_spectra':len(records),'usable_spectra':len(spectra),'exclusions':{k:v for k,v in counts.items() if k in ('modified_or_unsupported_annotation','invalid_metadata','no_usable_peaks')},
              'peak_filter_counts':{k:v for k,v in counts.items() if k not in ('modified_or_unsupported_annotation','invalid_metadata','no_usable_peaks')},
              'retained_peaks':sum(len(s['peaks']) for s in spectra),'raw_peaks':sum(len(r['peaks']) for r in records),
              'usage':'Apache-2.0 repository distribution; preserve LICENSE and attribution',
              'documentation':'https://casanovo.readthedocs.io/en/latest/getting_started.html',
              'paper':'https://proceedings.mlr.press/v162/yilmaz22a.html',
              'scope':'Small convenience sample; original species/run provenance not established here. Not a representative nine-species validation.',
              'preprocessing':'Metadata-only precursor neutralization; fixed mass-range filter; strongest 40 peaks; intensity normalization. No truth-selected peaks.',
              'limitations':'Unknown fragment charges, isotopes and neutral losses remain noise. Unmodified annotations only. No real-data training unless class counts justify it.',
              'large_archive_not_downloaded':{'url':'https://zenodo.org/records/6791263','bytes':2408256469}}
    (ROOT/'data'/'real_metadata.json').write_text(json.dumps(metadata,indent=2))
    license_url=f'https://raw.githubusercontent.com/Noble-Lab/casanovo/{REVISION}/LICENSE'
    (ROOT/'data'/'CASANOVO_LICENSE.txt').write_bytes(urllib.request.urlopen(license_url,timeout=30).read())
    print(json.dumps(metadata,indent=2));return spectra

if __name__=='__main__':acquire()
