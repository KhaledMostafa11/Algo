"""Generate publication-style figures from saved, measured outputs."""
import csv,json
from pathlib import Path
import os
os.environ.setdefault('MPLCONFIGDIR',str(Path(__file__).resolve().parents[1]/'build'/'mpl'))
Path(os.environ['MPLCONFIGDIR']).mkdir(parents=True,exist_ok=True)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'peptide_dp'/'results'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
rows=list(csv.DictReader((OUT/'parameter_sweeps.csv').open()))
for name in sorted({r['sweep'] for r in rows}):
    group=[r for r in rows if r['sweep']==name]
    fig,ax=plt.subplots(figsize=(7,3.7));bars=ax.bar([r['value'] for r in group],[float(r['candidate_set_recovery_percent']) for r in group],color='#237ca8')
    ax.bar_label(bars,fmt='%.0f%%',padding=3);ax.set_ylim(0,112);ax.set_ylabel('I/L candidate-set recovery (%)');ax.set_xlabel(name.replace('_',' '));fig.tight_layout();fig.savefig(OUT/(name+'_accuracy.png'),dpi=170);plt.close(fig)
r=json.loads((ROOT/'peptide_dp/ml/evaluation.json').read_text());fig,axes=plt.subplots(1,2,figsize=(10,4))
for name,m in r['synthetic_test'].items():axes[0].plot(m['calibration']['predicted'],m['calibration']['observed'],'o-',label=name.replace('_',' '))
axes[0].plot([0,1],[0,1],'--',color='gray');axes[0].set(xlabel='Predicted probability',ylabel='Observed recovery',title='Held-out synthetic reliability',xlim=(0,1),ylim=(0,1));axes[0].legend(fontsize=8)
for name,m in r['real_pilot']['models'].items():axes[1].plot(m['calibration']['predicted'],m['calibration']['observed'],'o-',label=name.replace('_',' '))
axes[1].plot([0,1],[0,1],'--',color='gray');axes[1].set(xlabel='Predicted probability',ylabel='Observed recovery',title='Experimental pilot: domain shift',xlim=(0,1),ylim=(0,1));fig.tight_layout();fig.savefig(OUT/'ml_reliability.png',dpi=170);plt.close(fig)
fig,ax=plt.subplots(figsize=(7,3.8))
for name,m in r['synthetic_test'].items():ax.plot([p['fraction'] for p in m['coverage']],[p['candidate_set_recovery'] for p in m['coverage']],'o-',label=name.replace('_',' '))
ax.set(xlabel='Fraction of nonempty outputs retained',ylabel='I/L candidate-set recovery',ylim=(0,1.05));ax.legend();fig.tight_layout();fig.savefig(OUT/'ml_coverage.png',dpi=170)
print('Generated sweep, reliability, and coverage figures.')
