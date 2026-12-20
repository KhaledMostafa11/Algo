"""Build presentation content from verified local results, without stale metrics."""
import json,csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'peptide_dp';r=json.loads((P/'ml/evaluation.json').read_text());m=r['synthetic_test'][r['selected_model']];real=r['real_pilot']
slides=[]
def add(title,body,notes,kind='',figure=''):
    slides.append({'title':title,'body':body,'notes':notes,'kind':kind,'figure':figure})
add('De novo peptide sequencing','Dynamic programming with optional ML candidate-set confidence\nSBES 252 biomedical algorithms project',
    'Opening, 35 seconds. Ask how fragment masses can reveal the order of amino acids. Our existing team graph/DP implementation is the foundation. The bonus estimates reliability after sequencing. Sources: Chen et al. 2001, https://arxiv.org/abs/cs/0101016.','cover')
add('Fragment masses provide incomplete sequence evidence',[
    'Peptides are chains of amino-acid residues.',
    'MS/MS measures charged fragments from many peptide molecules.',
    'Unknown ion orientation, missing cleavages and noise create ambiguity.'],
    '45 seconds. Explain a precursor as the selected intact peptide ion and a fragment as a smaller product ion. Prefix b-ions and suffix y-ions provide complementary sequence evidence. I/L masses coincide. We do not infer protein function or claim clinical validation.')
add('The input determines a set of peptide candidates',[
    'Input: precursor mass, observed fragment masses, tolerance and optional intensities.',
    'Output: graph paths, peptide candidates, table and reconstruction steps.',
    'Several sequences may explain the same observations.'],
    '40 seconds. Distinguish neutral precursor mass from measured m/z. Real input conversion uses precursor charge from metadata. The optional ML model does not supply sequence evidence or change DP paths.')
add('Two interpretations represent each observed peak',[
    'Physical model: b coordinate = f - proton mass.',
    'Physical model: y coordinate = M + proton mass - f.',
    'Edges increase in coordinate and match exact residue sums.'],
    '65 seconds. Endpoints are zero and M minus water. Derive b from prefix+proton and y from suffix+water+proton. Pair-preserving ordering handles tied coordinates. Approximate paper coordinates remain available for legacy examples. Source: graph.py and masses.py.','graph')
add('Clean DP covers every observed peak once',[
    'M(i,j) represents compatible left and right partial paths.',
    'Base: M(0,0)=1, other cells initially zero.',
    'Four bottom-up transitions extend one arm while covering the next pair.'],
    '60 seconds. State the covered-index invariant, not simply longest path. Read the four recurrence equations from the slide. Explain that noisy peaks make exactly-one coverage too restrictive. Sources: dp_core.compute_M, Chen section 3.','recurrence')
add('A small table reconstructs ACD',[
    'Legacy example: W=307.0732; peaks 72.0371 and 175.0463.',
    'M(1,0) follows x0 to x1. M(1,2) extends y2 to y0.',
    'Cross edge x1 to y2 joins A, C and D.'],
    '65 seconds. Work through the actual table. Coordinates are 0,71.0371,132.0269,174.0463,235.0361,289.0732. Point to the row and column labels. This is a verified approximate-model example, separate from physical-mass ML training.','table')
add('Scored DP can omit unsupported peaks',[
    'Q stores the best score for compatible partial paths.',
    'Unreachable = -infinity, base Q(0,0)=0.',
    'Maximize edge-score sum, then backtrack one selected graph path.'],
    '60 seconds. Read the Q updates on the slide. Signed finite scores are now supported. Scores encode a teaching preference for supported edges, with an intensity term. They are not probabilities. Default GUI remains one-path. An opt-in five-path experiment preserves best-path recovery and enlarges the bounded candidate union.','scored')
add('Independent enumeration checks DP correctness',[
    '28 tests include the original assertions and GUI adapters.',
    '200 random clean DAG comparisons and 1,000 signed-score scored comparisons pass.',
    '100 small simulated graph comparisons also pass.'],
    '50 seconds. Explain that brute force enumerates paths while DP shares subproblems. Correctness tests establish agreement for tested graphs, not biological uniqueness. Time: M O(k squared), Q O(kE), plus graph and bounded label indexing. Enumeration remains output sensitive with explicit budgets.')
add('Scored DP tolerates added synthetic noise',[
    'Two added noise peaks: clean recovery 0/100, scored I/L recovery 93/100.',
    'Three missing cleavages: scored I/L recovery 15/100.',
    'Recovery means reference inclusion in the capped candidate set.'],
    '55 seconds. Read the axes and denominator. The corrected simulator uses one observation per cleavage and randomized missing positions. At delta .01, noise-free candidate-set recovery was 100/100. Wider tolerance increases ambiguity and truncation. Source: results/parameter_sweeps.csv.','', 'results/noise_peaks_accuracy.png')
add('ML estimates reliability after DP finishes',[
    '3,500 peptide groups produce 17,500 synthetic spectra.',
    'Split 70/15/15 by I/L-normalized peptide before generating variants.',
    'Inference features use spectrum, graph, score, path and candidate ambiguity.'],
    '60 seconds. Define label one: the truth is in the candidate set after I/L normalization. Empty outputs are reported separately and excluded from classifier fitting. Never use truth length, actual noise count, missing count or seeds as features. Logistic coefficients and scaling are saved as portable JSON.')
add('Logistic regression improves synthetic reliability',[
    f"Held-out nonempty outputs: {m['n']}; ROC-AUC {m['roc_auc']:.3f}.",
    f"Brier score {m['brier']:.3f}, versus prevalence baseline 0.167.",
    'Classifier accuracy describes recovery-label prediction, not peptide top-1 accuracy.'],
    '60 seconds. Lower Brier is better. Explain reliability as observed recovery versus predicted probability. The group-bootstrap 95% Brier interval is .083-.102. Model selection used validation groups only. Confidence can filter outputs but does not improve DP recovery itself. Source: ml/evaluation.json.','', 'results/ml_reliability.png')
add('The experimental pilot reveals a domain gap',[
    'Casanovo public sample: 128 spectra, 103 unmodified usable annotations.',
    f"DP reference inclusion: {real['il_recovered']}/{real['evaluated_spectra']}; one no-candidate output.",
    'Pilot-model grouped CV Brier 0.0824 is worse than prevalence 0.0723.'],
    '65 seconds. The pinned 283 KB MGF is a convenience sample, below the initial 500-2000 target. Excluded 25 modified/unsupported annotations. Filter peaks using metadata, fixed mass bounds and intensity only. 102 nonempty real outputs had logistic Brier .849, worse than baselines. A separate pilot logistic fit now uses 102 nonempty rows with eight positive groups. Four-fold grouped CV Brier .0824 is worse than fold-prevalence .0723. No validated real calibration. Saved Top-K diagnostic: synthetic union recovery 2061 to 2213/2625 and reused-pilot recovery 8 to 16/103. This pilot is not independent validation. Sources: results/real_model_evaluation.json and results/topk_experiment.json. Sources: real_metadata.json and ml/evaluation.json.')
add('Live demo exposes the reconstruction process',[
    'Load demo_clean.json, choose scored and run.',
    'Inspect the graph, replayed table updates and candidate-set confidence.',
    'Compare noisy, missing and real examples.'],
    '90-second demo. Run python main.py --gui. Show PEPTIDE/PEPTLDE and candidate count two, then noise and missing examples. Show the optional real-pilot score with its in-sample and failed-baseline warnings. It is an experimental score, not validated confidence. If the desktop fails, use the verified screenshot and CLI commands in DEMO_GUIDE.md.','', 'deliverables/gui_verified.png')
add('The result is a transparent teaching system',[
    'DP remains the primary sequencing algorithm.',
    'Mass and pairing regressions are corrected, and output limits are explicit.',
    'Real spectra require further charge, modification and calibration work.'],
    '45 seconds. Summarize what the project demonstrates and where evidence ends. The simulator is not an instrument model. Review PROJECT_GUIDE.md and DISCUSSION_QA.md before discussion. Sources: Chen et al. 2001; Yilmaz et al. ICML 2022; pinned Casanovo sample; final test and experiment records.')
(P/'deliverables/slide_content.json').write_text(json.dumps(slides,indent=2))
print('Prepared',len(slides),'slides and substantive speaker notes.')
