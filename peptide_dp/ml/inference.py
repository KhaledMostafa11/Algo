"""Dependency-free prediction from an exported logistic model JSON."""
import json,math
from pathlib import Path
from .features import FEATURE_NAMES,extract_features

DEFAULT_MODEL=Path(__file__).parent/'confidence_model.json'

def predict_confidence(spectrum,result,delta=.1,model_path=DEFAULT_MODEL):
    if spectrum.get('source')=='Casanovo public experimental sample':
        return {'available':False,'message':'Experimental spectrum: synthetic confidence suppressed because the real pilot showed poor calibration.'}
    if not result['sequences']:return {'available':False,'message':'No candidate; confidence not applicable.'}
    if spectrum.get('mass_model','approximate')!='physical' or abs(delta-.1)>1e-12 or result.get('score_name')!='default_score':
        return {'available':False,'message':'Outside model scope: requires physical masses, delta=0.1, default scored DP.'}
    if not any(5<=len(s)<=10 for s in result['sequences']):
        return {'available':False,'message':'Outside model scope: predicted lengths outside training range 5-10.'}
    try:
        model=json.loads(Path(model_path).read_text())
        names=model['features'];n=len(names)
        if any(name not in FEATURE_NAMES for name in names):raise ValueError('unknown feature')
        if any(len(model[key])!=n for key in ('coefficients','means','scales')):raise ValueError('model dimensions')
        if any(not math.isfinite(x) for key in ('coefficients','means','scales') for x in model[key]):raise ValueError('nonfinite model')
        if not math.isfinite(model['intercept']) or any(x<=0 for x in model['scales']):raise ValueError('invalid model scaling')
        model['name'];model['version']
    except (OSError,ValueError,KeyError,TypeError):return {'available':False,'message':'Optional confidence model unavailable or invalid; DP output is unchanged.'}
    features=extract_features(spectrum,result)
    value=model['intercept']+sum(c*(features[n]-m)/s for n,c,m,s in zip(model['features'],model['coefficients'],model['means'],model['scales']))
    p=1/(1+math.exp(-max(-700,min(700,value))))
    return {'available':True,'confidence':p,'model':model['name'],'version':model['version'],
            'candidate_count':len(result['sequences']),
            'scope':'Synthetic physical-model spectra, length 5-10; reliability estimated on held-out synthetic peptides. Real-spectrum confidence is experimental.',
            'message':'Candidate-set confidence; not probability of each listed sequence.'}
