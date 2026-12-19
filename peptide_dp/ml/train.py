"""Train lightweight grouped classifiers and evaluate an untouched test set."""
import json,math,platform
from pathlib import Path
import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (accuracy_score,precision_score,recall_score,f1_score,
                             confusion_matrix,roc_auc_score,average_precision_score,
                             brier_score_loss,log_loss)
from sklearn.calibration import calibration_curve
from .features import FEATURE_NAMES,extract_features
from .dataset import load_rows
from ..dp_scored import solve_scored
from ..masses import normalize_il

ROOT=Path(__file__).parent

def metrics(y,p):
    y=np.asarray(y);p=np.clip(np.asarray(p),1e-9,1-1e-9);pred=p>=.5
    out={'n':len(y),'positives':int(y.sum()),'prevalence':float(y.mean()),
         'accuracy':accuracy_score(y,pred),'precision':precision_score(y,pred,zero_division=0),
         'recall':recall_score(y,pred,zero_division=0),'f1':f1_score(y,pred,zero_division=0),
         'confusion_matrix':confusion_matrix(y,pred,labels=[0,1]).tolist(),
         'brier':brier_score_loss(y,p),'log_loss':log_loss(y,p,labels=[0,1])}
    if len(set(y))==2:out.update(roc_auc=roc_auc_score(y,p),pr_auc=average_precision_score(y,p))
    else:out.update(roc_auc=None,pr_auc=None)
    observed,expected=calibration_curve(y,p,n_bins=8,strategy='quantile')
    out['calibration']={'predicted':expected.tolist(),'observed':observed.tolist()}
    order=np.argsort(-p,kind='stable');out['coverage']=[]
    for fraction in [.25,.5,.75,1.]:
        keep=order[:max(1,math.ceil(len(y)*fraction))]
        out['coverage'].append({'fraction':fraction,'n':len(keep),'candidate_set_recovery':float(y[keep].mean())})
    return out

def export(model,scaler,indices,name):
    return {'name':name,'version':'1.0','features':[FEATURE_NAMES[i] for i in indices],
            'coefficients':model.coef_[0].tolist(),'intercept':float(model.intercept_[0]),
            'means':scaler.mean_.tolist(),'scales':scaler.scale_.tolist(),
            'scope':{'mass_model':'physical','delta':.1,'score':'default_score','lengths':[5,10]},
            'target':'I/L-normalized candidate-set recovery; nonempty outputs only'}

def predict_export(model,X):
    indices=[FEATURE_NAMES.index(n) for n in model['features']]
    v=(X[:,indices]-model['means'])/model['scales']
    return 1/(1+np.exp(-np.clip(v@np.array(model['coefficients'])+model['intercept'],-700,700)))

def train():
    allrows=load_rows()
    groups={split:{r['group'] for r in allrows if r['split']==split} for split in ('train','validation','test')}
    assert not (groups['train']&groups['test'] or groups['train']&groups['validation'] or groups['validation']&groups['test'])
    rows={split:[r for r in allrows if r['split']==split and not r['empty']] for split in groups}
    X={s:np.array([[r['features'][n] for n in FEATURE_NAMES] for r in rs]) for s,rs in rows.items()}
    y={s:np.array([r['y'] for r in rs]) for s,rs in rows.items()}
    prevalence=float(y['train'].mean());models={};validation={};test={}
    for name,indices,cs in [('normalized_score',[FEATURE_NAMES.index('normalized_score')],[1.]),('logistic',list(range(len(FEATURE_NAMES))),[.1,1.])]:
        best=None
        for c in cs:
            scaler=StandardScaler().fit(X['train'][:,indices]);model=LogisticRegression(C=c,max_iter=2000,random_state=252).fit(scaler.transform(X['train'][:,indices]),y['train'])
            artifact=export(model,scaler,indices,name);prob=predict_export(artifact,X['validation']);loss=brier_score_loss(y['validation'],prob)
            if best is None or loss<best[0]:best=(loss,artifact,c)
        models[name]=best[1];validation[name]=metrics(y['validation'],predict_export(best[1],X['validation']));validation[name]['C']=best[2]
    dummy={'name':'constant_prevalence','version':'1.0','features':[],'coefficients':[],'means':[],'scales':[],
           'intercept':math.log(prevalence/(1-prevalence)),'target':'training prevalence baseline'}
    models['constant_prevalence']=dummy
    validation['constant_prevalence']=metrics(y['validation'],np.full(len(y['validation']),prevalence))
    # Prefer the simpler score-only model unless full features improve validation Brier by .002.
    selected='normalized_score'
    if validation['logistic']['brier']+.002<validation[selected]['brier']:selected='logistic'
    if validation['constant_prevalence']['brier']<=validation[selected]['brier']:selected='constant_prevalence'
    for name,model in models.items():test[name]=metrics(y['test'],predict_export(model,X['test']))
    artifact=models[selected];(ROOT/'confidence_model.json').write_text(json.dumps(artifact,indent=2))
    # Group bootstrap: all spectrum variants of each sampled peptide are resampled together.
    rng=np.random.default_rng(252);testgroups=sorted(groups['test']);bygroup={g:[] for g in testgroups}
    for i,r in enumerate(rows['test']):bygroup[r['group']].append(i)
    prob=predict_export(artifact,X['test']);bootstrap=[]
    for _ in range(300):
        ix=[i for g in rng.choice(testgroups,len(testgroups),replace=True) for i in bygroup[g]]
        if ix:bootstrap.append(brier_score_loss(y['test'][ix],prob[ix]))
    results={'selected_model':selected,'selection':'validation Brier, full model requires .002 improvement over score baseline',
             'versions':{'python':platform.python_version(),'sklearn':sklearn.__version__,'numpy':np.__version__},
             'group_overlap':0,'group_counts':{s:len(g) for s,g in groups.items()},
             'nonempty_counts':{s:len(rs) for s,rs in rows.items()},'validation':validation,'synthetic_test':test,
             'selected_brier_group_bootstrap_95ci':np.quantile(bootstrap,[.025,.975]).tolist(),
             'calibration':'Held-out reliability curves evaluated; no claim of perfect calibration or real-domain calibration.'}
    realfile=ROOT.parent/'data'/'real_pilot.json';realrows=[];excluded_overlap=0;empty=0;strict=0
    training_groups=groups['train']|groups['validation']
    if realfile.exists():
        for spectrum in json.loads(realfile.read_text()):
            if normalize_il(spectrum['truth']) in training_groups:excluded_overlap+=1;continue
            result=solve_scored(spectrum,.1);empty+=not result['sequences'];strict+=spectrum['truth'] in result['sequences']
            if result['sequences']:
                target=int(normalize_il(spectrum['truth']) in {normalize_il(s) for s in result['sequences']})
                realrows.append({'features':extract_features(spectrum,result),'y':target,'group':normalize_il(spectrum['truth'])})
        n=len(json.loads(realfile.read_text()))-excluded_overlap
        results['real_pilot']={'evaluated_spectra':n,'excluded_training_overlap':excluded_overlap,'no_candidate':empty,
                               'strict_recovered':strict,'il_recovered':sum(r['y'] for r in realrows),
                               'nonempty':len(realrows),'real_training':False,
                               'limitation':'103-or-fewer convenience spectra, not representative; unknown fragment charges remain noise. No real calibration fit.'}
        if realrows:
            realX=np.array([[r['features'][n] for n in FEATURE_NAMES] for r in realrows]);realy=np.array([r['y'] for r in realrows])
            results['real_pilot']['models']={name:metrics(realy,predict_export(model,realX)) for name,model in models.items()}
        results['real_pilot']['real_training_reason']='Small external pilot; preserve independent evaluation rather than fit a model to this convenience sample.'
    (ROOT/'evaluation.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2));return results

if __name__=='__main__':train()
