"""Regenerate the seven-page report and 16:9 presentation PDF from final results.

Run experiments, ML training and tools/build_content.py first. ReportLab is an
optional authoring dependency; ordinary DP and saved-model inference use stdlib.
"""
import csv,json
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image
from reportlab.graphics.shapes import Drawing,Line,String,Circle

ROOT=Path(__file__).parent;OUT=ROOT/'deliverables'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='Body',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=8))
styles.add(ParagraphStyle(name='Equation',fontName='Courier',fontSize=8.5,leading=12,spaceAfter=6))
styles.add(ParagraphStyle(name='Caption',fontName='Helvetica',fontSize=8,leading=10,spaceAfter=8))
BLUE=colors.HexColor('#153e56')

def footer(canvas,doc):
    canvas.setFont('Helvetica',8);canvas.setFillColor(BLUE)
    canvas.drawString(42,23,'SBES 252 - De novo peptide sequencing');canvas.drawRightString(doc.pagesize[0]-42,23,str(doc.page))

def graph_drawing(width=500,height=100):
    drawing=Drawing(width,height);xs=[25,110,195,280,365,465]
    drawing.add(Line(xs[0],45,xs[-1],45,strokeColor=BLUE))
    for x,label,m in zip(xs,['x0','x1','x2','y2','y1','y0'],['0','71.0371','132.0269','174.0463','235.0361','289.0732']):
        drawing.add(Circle(x,45,4,fillColor=BLUE));drawing.add(String(x-7,64,label,fontSize=10));drawing.add(String(x-17,25,m,fontSize=8))
    for a,b,aa in [(0,1,'A'),(1,3,'C'),(3,5,'D')]:
        drawing.add(Line(xs[a],80,xs[b],80,strokeColor=colors.HexColor('#bb4e32')));drawing.add(String((xs[a]+xs[b])/2,87,aa,fontSize=10))
    return drawing

def table(data,widths=None,font=8):
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),font),('LEADING',(0,0),(-1,-1),font+3),('GRID',(0,0),(-1,-1),.3,colors.HexColor('#bac8cf')),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7f0f4')),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5)]));return t

def report():
    OUT.mkdir(exist_ok=True);r=json.loads((ROOT/'ml/evaluation.json').read_text());m=r['synthetic_test'][r['selected_model']];real=r['real_pilot'];story=[]
    def p(text,style='Body'):story.append(Paragraph(text,styles[style]))
    def h(text):p(text,'Heading2')
    def eq(text):p(escape(text),'Equation')
    def page():story.append(PageBreak())
    p('De Novo Peptide Sequencing from Tandem Mass Spectra','Title');p('Dynamic programming with optional supervised candidate-set confidence','Heading2')
    h('1. Biomedical problem and related work')
    p('Peptides are chains of amino-acid residues. Tandem mass spectrometry fragments many copies of a selected precursor ion and measures product-ion mass-to-charge ratios. De novo sequencing reconstructs residue order without requiring the exact sequence in a database. Missing fragment observations, uncertain prefix/suffix orientation and noise make reconstruction ambiguous. The application is biomedical because peptide identification supports protein characterization and the study of novel sequences. This project is a teaching implementation and has no clinical validation.')
    p('Chen et al. [1] formulate reconstruction using complementary nodes and compatible left/right paths. Their basic Boolean table and scored noisy-data recurrence form our core. Their optimized clean algorithm and modification-detection extension are outside this implementation. MaxNovo [2] illustrates weighted spectrum-graph methods. Casanovo [3] learns spectrum-to-sequence mappings with a transformer. Our lightweight ML extension instead estimates the reliability of an existing DP candidate set.')
    h('2. Formal problem definition')
    p('Inputs are precursor mass W, observed fragment masses, optional intensities, a full tolerance width delta, a mass convention and the fixed residue mass table. Physical inputs use neutral W and singly charged fragment interpretations. Outputs include a graph, M or Q table, reconstructed paths, bounded sequence candidates and explicit truncation flags. Scored mode can additionally return synthetic-domain confidence. Ground truth is used only for evaluation and training labels.')
    p('Clean reconstruction requires exactly one interpretation of each observed peak. Scored reconstruction permits omission of peak pairs and maximizes a finite edge-score sum. DP is appropriate because compatible partial paths share subproblems and optimal continuations depend on their endpoint state. Multiple solutions remain possible, including indistinguishable I/L alternatives.')
    page();h('3. NC-spectrum graph and mass conventions')
    p('For the original approximate model, endpoints are 0 and W-18, and peak w produces coordinates w-1 and W-w. For physical neutral precursor M, let H=1.007276466621 Da and water=18.010564684 Da. A measured singly charged peak f produces the following coordinates:')
    eq('b interpretation = f-H; y interpretation = M+H-f; endpoint = M-water')
    p('For a b-ion f=prefix+H, the first expression equals prefix residue mass. For a y-ion f=suffix+water+H, the second equals M-suffix-water=prefix. Precursor metadata converts m/z to neutral mass by M=z*(m/z-H). No reference sequence is needed for this conversion.')
    p('Each peak pair is sorted into low/high coordinates. Low coordinates are ordered with a deterministic identity tie-break, and high coordinates use the reversed SAME pair order. Thus x_i and y_i retain the same original peak identity even at equal coordinates. Edges require increasing coordinate, different source peak identities, gap below 400 Da and a matching residue string.')
    eq('abs(sum(residue masses in label) - edge gap) <= delta/2 + 1e-8 Da')
    p('The exact bounded label catalogue enumerates every ordered residue string up to the supported mass ceiling, preserving I/L alternatives. Binary search finds all matches; it never accumulates rounded residue bins. Supported h is at most 400 Da and delta is in (0,2] Da. The label catalogue size depends on h and the residue alphabet, and should not be treated as a universal constant for larger mass ceilings.')
    h('Verified ACD worked example (legacy approximate convention)');story.append(graph_drawing())
    p('W=307.0732; peaks 72.0371 and 175.0463. The path x0, x1, y2, y0 spells ACD. Node labels and coordinates above come from the final graph implementation. Physical-model synthetic and experimental evaluations use the exact conversion above.','Caption')
    page();h('4. Dynamic programming formulation')
    p('M(i,j)=1 iff compatible paths x0 to x_i and y_j to y0 cover exactly one of x_p,y_p for every required index through max(i,j). Base M(0,0)=1; all other cells start at zero. Initialize M(1,0) from edge x0 to x1 and M(0,1) from y1 to y0. For j=2..k and i=0..j-2:')
    for line in ['M(i,j-1) and E(x_i,x_j)       => M(j,j-1)=1','M(i,j-1) and E(y_j,y_(j-1))   => M(i,j)=1','M(j-1,i) and E(x_(j-1),x_j)   => M(j,i)=1','M(j-1,i) and E(y_j,y_i)       => M(j-1,j)=1']:eq(line)
    story.append(table([['i / j','0','1','2'],['0','1','0','0'],['1','1','0','1'],['2','0','0','0']],[60]*4,10))
    p('For ACD, edge x0 to x1 marks M(1,0). Extending the right arm y2 to y0 marks M(1,2); cross edge x1 to y2 joins the arms. Stored predecessors reconstruct the complete path. An empty spectrum uses M(0,0) and a possible direct residue-sum edge, supporting a single-residue peptide.')
    p('Q(i,j) stores the best score of compatible arms with at most one node per observed peak. Q(0,0)=0 and unreachable states are -infinity, so finite negative scores remain valid. For j=1..k and i=0..j-1, maximize over reachable predecessors p&lt;j:')
    eq('Q(i,j) = max_p {Q(i,p) + s(y_j,y_p)} for edges y_j -> y_p')
    eq('Q(j,i) = max_p {Q(p,i) + s(x_p,x_j)} for edges x_p -> x_j')
    eq('Final score = max_(p,q) {Q(p,q)+s(x_p,y_q)} over cross edges')
    p('Default s(a,b)=1+0.01*min(intensity(a),intensity(b)), with endpoint intensity zero. Alternative scores prefer shorter minimum residue labels or stronger intensities. Scores express teaching preferences, not biological probabilities. Q retains one best parent per state and returns one selected graph path. Alternative strings expand labels on that path, not Top-K graph paths.')
    page();h('5. Correctness, complexity and software verification')
    p('Assuming ordered complementary pairs and correct edges, induction on the largest processed index establishes the clean state invariant. Each transition extends one compatible arm and covers the next required pair. Removing the last extension of a compatible arm yields one of the four predecessor cases, establishing completeness of the uncapped state table. The analogous maximum recurrence gives optimal substructure for Q. Stored parents and a final cross edge reconstruct an increasing path; a final validator checks endpoints, every edge and actual peak identities.')
    p('This proves graph-level feasibility/optimal score under the stated assumptions. It does not prove the true biological sequence is unique, nor does it guarantee reference inclusion after output caps. Exact mass labels and pair-preserving ties correct two assumptions violated in the original code.')
    story.append(table([['Component','Bound / qualification'],['Graph nodes / pair ordering','2k+2 nodes; O(k log k) sorting'],['Edge discovery','O(k squared) pairs plus exact label lookup/output'],['Clean table M','O(k squared) time and space, with bounded edge lookup'],['Scored Q','O(kE + k squared) work; O(k squared) table/parents'],['Label catalogue','C_h ordered labels; O(C_h log C_h) indexing'],['Backtracking','Streaming; path/candidate/work budgets expose truncation'],['Diagnostic logs','Additional storage depends on successful updates']],[120,390],8))
    p('All-path output can be exponential. Clean backtracking streams histories with a default 100,000 predecessor-visit budget and 100-path cap. Clean candidate output defaults to 1,000 strings; scored output defaults to 100. These limits apply to enumeration, not to construction of the full DP table. The computed graph is returned with its predecessor metadata.')
    h('Actual automated verification')
    p('The integrated suite passes 28 tests (23 backend regressions and five GUI-adapter tests), preserving the original assertions. Independent verification covers 200 random clean DAGs, 1,000 signed-score scored DAGs, and 100 small simulated graphs. Tests include mass boundaries, exact multi-residue labels, I/L, duplicates, no observations, invalid inputs, single residues, truncation, reproducibility, physical conversion and truth-independent inference. Live Tk verification matched 20 example/algorithm/scorer combinations against direct backend results and checked files, intensities, simulation, both models, replay and resizing. Expected invalid inputs produced errors; normal operations produced none. See last_checks.txt and results/gui_verification.json.')
    page();h('6. Corrected experimental analysis')
    p('A fixed seed (252) generates 100 peptides of length 5-8. Physical-model spectra contain one b or y observation per retained cleavage, constant intensities, uniformly sampled added noise and randomly located missing cleavages. Every sweep uses the same peptide population. These are mathematical synthetic tests rather than instrument simulations. Runtime includes solving and is environment-dependent.')
    story.append(Image(str(ROOT/'results/noise_peaks_accuracy.png'),width=390,height=206))
    rows=list(csv.DictReader((ROOT/'results/parameter_sweeps.csv').open()))
    data=[['Sweep','Setting','Exact','I/L','Empty','Mean set','Capped']]
    for x in rows:data.append([x['sweep'].replace('algorithm_on_2_noise','2-noise algo'),x['value'],x['strict_recovered'],x['il_recovered'],x['no_candidate'],f"{float(x['mean_candidates']):.1f}",x['truncated']])
    story.append(table(data,[125,65,46,40,40,55,50],7))
    p('Every count has denominator 100. Recovery means membership anywhere in the returned candidate set, with strict and I/L-normalized matching reported separately. No top-1 sequence order is asserted. At delta .01 noise-free recovery was 100/100; at .1 it was 94/100 I/L-normalized, partly affected by 13 capped outputs. Two added noise peaks yielded 0/100 clean and 93/100 scored recovery. CSVs retain per-peptide trials, truncation, set size, emptiness and runtime.','Caption')
    page();h('7. Hybrid DP and ML confidence estimation')
    p('The bonus asks whether the scored DP candidate set contains the I/L-normalized target peptide. It never replaces DP or reranks candidates. 3,500 unique I/L peptide groups of length 5-10 generate five seeded conditions each (17,500 spectra). Groups are assigned before variant generation: 2,450 train, 525 validation and 525 test. Training excludes empty candidate sets; 9 of 2,625 test inputs were empty and are reported separately.')
    p('Sixteen inference-time features describe precursor mass, peak spacing/count, graph density/isolation, used-peak fraction, score, candidate length/count/mass residuals, edge ambiguity, multi-residue edges and truncation. Truth, true length, actual noise/missing counts, seed and provenance never enter features. Standardization is fitted on training data only. Validation Brier selects between two regularization strengths and the simpler normalized-score baseline. A prevalence baseline is also evaluated. The test set is untouched during selection.')
    data=[['Synthetic nonempty test','Brier','ROC-AUC','PR-AUC','Accuracy']]
    for name,x in r['synthetic_test'].items():data.append([name,f"{x['brier']:.3f}",f"{x['roc_auc']:.3f}",f"{x['pr_auc']:.3f}",f"{x['accuracy']:.3f}"])
    story.append(table(data,[170,75,75,75,75],9))
    p(f"Selected logistic regression: n={m['n']}, positive labels={m['positives']}, log loss={m['log_loss']:.3f}. Group-bootstrap 95% Brier interval: 0.083-0.102 (300 resamples). Accuracy predicts the recovery label, not peptide top-1 sequence accuracy. Full precision/recall/F1, confusion matrices, coverage curves and versions are in ml/evaluation.json.")
    story.append(Image(str(ROOT/'results/ml_reliability.png'),width=510,height=204))
    p('Left: held-out synthetic reliability. Right: real pilot reveals strong overconfidence. Logistic outputs have evaluated reliability, not a guarantee of perfect calibration. Portable JSON stores scaling and coefficients for offline, dependency-free inference. The GUI suppresses confidence for unsupported settings and experimental spectra.','Caption')
    page();h('8. Experimental pilot, discussion and limitations')
    p('A pinned Casanovo public example [3,4] supplies 128 annotated MGF spectra (283,459 bytes). We excluded 25 modified/unsupported annotations, retaining 103 spectra and 3,863 of 6,929 original peaks. This small convenience sample falls below the initial 500-2,000 target and is not a representative nine-species benchmark. The original species/run provenance was not established here. The 2.4 GB Zenodo archive was investigated but not downloaded.')
    p('Precursor mass is neutralized using metadata charge. Fixed mass bounds, strongest-40 selection and intensity normalization use no reference sequence. Fragment charge is unknown: singly charged b/y interpretations are offered, while multiply charged fragments, isotope peaks, losses and unsupported ions remain noise. Reference annotations are used only for eligibility and evaluation. Training/validation peptide overlap was checked and excluded (zero overlaps).')
    p('DP recovered the reference in 8/103 candidate sets under both strict and I/L matching. One input had no candidates. On 102 nonempty outputs, synthetic-trained logistic Brier was 0.849, versus 0.571 for training prevalence and 0.435 for the normalized-score baseline. ROC-AUC was 0.766, but severe overconfidence makes these real-domain probabilities unsuitable. The GUI suppresses synthetic confidence on this real domain. A separate experimental logistic model now fits 102 nonempty pilot rows (8 positive groups). Four-fold peptide-group CV Brier is 0.0824 versus fold-prevalence 0.0723: it does not beat the baseline. The GUI marks training scans in-sample and never describes this score as validated confidence.')
    p('An opt-in Top-K experiment unions labels from up to five Q paths, capped at 100 strings. Saved synthetic test recovery rises from 2061 to 2213/2625 and reused-pilot recovery from 8 to 16/103. Best-path recovery is unchanged. Existing confidence models do not apply to this union; it is not the GUI default. See results/topk_experiment.json.')
    p('Mass-identical I/L, incomplete cleavage evidence and output caps limit identifiability. The simulator omits fragmentation physics, isotope envelopes, neutral losses and charge distributions. Synthetic reliability does not generalize to experimental spectra. Future work should use a representative labeled instrument benchmark, explicit charge handling, modifications, grouped real calibration and stronger scoring. The project remains an educational sequencing and reliability demonstration.')
    h('References')
    for text in ['[1] Chen T et al. A Dynamic Programming Approach to De Novo Peptide Sequencing via Tandem Mass Spectrometry. 2001. https://arxiv.org/abs/cs/0101016',
                 '[2] Gutenbrunner P et al. Spectrum graph-based de-novo sequencing algorithm MaxNovo. bioRxiv, 2021. doi:10.1101/2021.09.04.458985.',
                 '[3] Yilmaz M et al. De Novo Mass Spectrometry Peptide Sequencing with a Transformer Model. ICML 2022. https://proceedings.mlr.press/v162/yilmaz22a.html',
                 '[4] Noble-Lab/casanovo, sample_data/sample_preprocessed_spectra.mgf, commit ec67e980019a721ec91debe1068692ba78e13ac3. Apache-2.0. Download hash and preprocessing: data/real_metadata.json.',
                 '[5] scikit-learn documentation: LogisticRegression, probability calibration and grouped model evaluation. https://scikit-learn.org/stable/']:
        p(escape(text),'Caption')
    doc=SimpleDocTemplate(str(OUT/'peptide_sequencing_report.pdf'),pagesize=(612,792),leftMargin=42,rightMargin=42,topMargin=38,bottomMargin=40)
    doc.build(story,onFirstPage=footer,onLaterPages=footer);return OUT/'peptide_sequencing_report.pdf'

def slides():
    """Companion PDF shares verified text with the editable PPTX builder."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    content=json.loads((OUT/'slide_content.json').read_text());path=OUT/'presentation.pdf';c=canvas.Canvas(str(path),pagesize=(960,540))
    for i,s in enumerate(content):
        c.setFillColor(colors.HexColor('#f6fafb'));c.rect(0,0,960,540,fill=1,stroke=0)
        c.setFillColor(BLUE);c.setFont('Helvetica-Bold',27)
        title=Paragraph(escape(s['title']),ParagraphStyle('t',fontName='Helvetica-Bold',fontSize=27,leading=32,textColor=BLUE))
        title.wrap(860,100);title.drawOn(c,48,440)
        body=s['body'] if isinstance(s['body'],list) else s['body'].split('\n')
        has_visual=bool(s['figure'] or s['kind'] in ('graph','table','recurrence','scored'))
        textwidth=425 if has_visual else 820;y=385
        for line in body:
            par=Paragraph(escape(line),ParagraphStyle('b',fontName='Helvetica',fontSize=18,leading=25,textColor=BLUE))
            w,h=par.wrap(textwidth,160);par.drawOn(c,48,y-h);y-=h+22
        if s['figure']:
            im=ImageReader(str(ROOT/s['figure']));iw,ih=im.getSize();scale=min(410/iw,300/ih);c.drawImage(im,505,100+(300-ih*scale)/2,width=iw*scale,height=ih*scale)
        elif s['kind']=='table':
            t=table([['i / j','0','1','2'],['0','1','0','0'],['1','1','0','1'],['2','0','0','0']],[80]*4,18);t.wrap(360,240);t.drawOn(c,540,210)
        elif s['kind']=='graph':
            d=graph_drawing();d.scale(.8,.8);d.drawOn(c,505,220)
        elif s['kind'] in ('recurrence','scored'):
            lines=['M(i,j-1) & E(xi,xj) => M(j,j-1)','M(i,j-1) & E(yj,yj-1) => M(i,j)','M(j-1,i) & E(xj-1,xj) => M(j,i)','M(j-1,i) & E(yj,yi) => M(j-1,j)'] if s['kind']=='recurrence' else ['Q(i,j)=max_p Q(i,p)+s(yj,yp)','Q(j,i)=max_p Q(p,i)+s(xp,xj)','Final: max Q(p,q)+s(xp,yq)','Only reachable predecessors are used.']
            for n,line in enumerate(lines):c.setFont('Courier',12);c.drawString(500,340-n*48,line)
        c.setFillColor(BLUE);c.setFont('Helvetica',9);c.drawString(48,28,'SBES 252 - Dynamic programming in biomedical applications');c.drawRightString(912,28,str(i+1));c.showPage()
    c.save();return path

if __name__=='__main__':print(report());print(slides())
