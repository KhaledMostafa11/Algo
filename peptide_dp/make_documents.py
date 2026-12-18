"""Generate the report and 14-slide presentation as PDFs."""
from pathlib import Path
import csv
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image
from reportlab.graphics.shapes import Drawing,Line,String,Circle
from reportlab.lib import colors

ROOT=Path(__file__).parent; OUT=ROOT/'deliverables'; OUT.mkdir(exist_ok=True)
styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='Cover',parent=styles['Title'],alignment=1,spaceAfter=24)); styles.add(ParagraphStyle(name='Small',parent=styles['BodyText'],fontSize=9,leading=12))
def footer(canvas,doc):
    canvas.saveState(); canvas.setFont('Helvetica',8); canvas.drawString(40,22,'SBES 252 | Peptide sequencing project'); canvas.drawRightString(570,22,str(doc.page)); canvas.restoreState()

def report():
    doc=SimpleDocTemplate(str(OUT/'peptide_sequencing_report.pdf'),pagesize=letter,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=40); story=[Paragraph('De Novo Peptide Sequencing from Tandem Mass Spectra',styles['Cover']),Paragraph('SBES 252 | Dynamic programming in a biomedical application',styles['Normal']),Spacer(1,20)]
    sections=[
      ('Biomedical Problem Description','Proteins are chains of amino acids. Tandem mass spectrometry breaks peptide molecules at different bonds and measures the masses of the resulting charged fragments. A peak may represent a prefix or complementary suffix, and some fragments may be missing. De novo sequencing infers a peptide sequence from measured masses without requiring that it already appear in a protein database. This matters for novel peptides and sequences altered by biological processes.'),
      ('Related Work','Database search compares observed spectra with theoretical spectra from known peptide sequences. It can identify known sequences efficiently, but cannot directly return a sequence absent from the database. Chen, Kao, Tepel, Rush, and Church (2001) model de novo sequencing as a path problem in an NC-spectrum graph. Their dynamic programming algorithm handles ambiguity between prefix and suffix ions and gives extensions for noisy data and modifications. Gutenbrunner et al. (2021) describe MaxNovo, a spectrum-graph method integrated into MaxQuant. It searches a weighted directed acyclic graph and combines node and edge weights with rewards for evidence such as complementary ions and protease compatibility.'),
      ('Formal Problem Definition','Given total peptide mass W, observed ion masses w1 through wk, a mass tolerance delta, and residue masses, construct a graph with complementary nodes N_j and C_j. Their coordinates follow Chen et al.: cord(N0)=0, cord(C0)=W-18, cord(N_j)=w_j-1, and cord(C_j)=W-w_j. A valid reconstruction is a directed path from x0 to y0 that uses exactly one node from each complementary pair. The scored variant seeks a maximum-score path while allowing noisy peak pairs to be omitted.'),
      ('DP Formulation','The paper defines M(i,j) to indicate whether compatible left and right paths exist from x0 to x_i and y_j to y0 while satisfying the one-node rule for covered indices. It initializes M(0,0)=1 and fills the table with four edge-based updates. For noisy data, Q(i,j) stores the maximum score for compatible partial paths, allowing peak pairs to be omitted. Q(0,0)=1 is a reachability marker, not a score contribution. The scored implementation stores predecessor cells and backtracks from the best final cross edge.'),
      ('Correctness Argument','A known peptide produces increasing prefix masses and, under the paper’s coordinate transformation, a directed path. Complementary nodes encode the unresolved prefix/suffix interpretation. Each M transition adds an allowed edge and retains the exactly-one condition, so induction over increasing table indices shows every marked state represents compatible partial paths. Conversely, the last edge of a compatible pair must be one of the four recurrence extensions, so no valid state is missed. Backtracking reverses those transitions. Q applies the same reasoning with maximum scores and allows unused pairs.'),
      ('Complexity Analysis','The four-rule M table has O(k^2)=O(|V|^2) time and space. Backtracking takes O(|V|) time for one path; the basic table method enumerates n paths in O(|V|^2+n|V|). The scored Q recurrence takes O(|V||E|) time and O(|V|^2) space. This implementation stores table predecessors and enumerates alternative witnesses; listing all candidates can take time proportional to the number of paths. It does not implement the paper’s optimized linear-space clean algorithm.'),
      ('Experiments','The parameter sweep used 50 random peptides of length 5–8 with seed 252. At delta 0.1, scored Q recovered 40/50. At two added noise peaks, Q recovered 32/50 (64%) while clean M recovered 0/50. With three missing ions, recovery fell to 0/50. These are simulated tests, not instrument results. The lower table records the three fixed ACD examples; the noisy case is recovered by Q but not M.'),
      ('Discussion & Limitations','Isoleucine and leucine have identical residue masses and remain ambiguous. The code follows the approximate coordinate offsets used in the 2001 paper. The simulator does not model isotope distributions, neutral losses, charge states, or the range of real instrument noise. Modified amino-acid detection is not implemented. The clean all-solution DFS can grow with the number of feasible paths; the paper’s optimized clean method is not included.'),
      ('References','Chen, T., Kao, M.-Y., Tepel, M., Rush, J., & Church, G. M. (2001). A Dynamic Programming Approach to De Novo Peptide Sequencing via Tandem Mass Spectrometry. arXiv:cs/0101016. https://arxiv.org/abs/cs/0101016<br/><br/>Gutenbrunner, P., Kyriakidou, P., Welker, F., & Cox, J. (2021). Spectrum graph-based de-novo sequencing algorithm MaxNovo achieves high peptide identification rates in collisional dissociation MS/MS spectra. bioRxiv. https://doi.org/10.1101/2021.09.04.458985')]
    for i,(title,body) in enumerate(sections):
        if i in (2,4,6,7,8): story.append(PageBreak())
        story.extend([Paragraph(title,styles['Heading2']),Paragraph(body,styles['BodyText']),Spacer(1,8)])
        if title=='Formal Problem Definition':
            drawing=Drawing(480,82); drawing.add(Line(20,34,460,34,strokeColor=colors.black))
            for x,label,mass in zip([35,115,195,275,355,445],['x0','x1','y2','x2','y1','y0'],['0','71','132','174','235','289']):
                drawing.add(Circle(x,34,4,fillColor=colors.HexColor('#2374ab'))); drawing.add(String(x-8,50,label,fontSize=8)); drawing.add(String(x-10,16,mass,fontSize=7))
            drawing.add(String(20,1,'Sorted NC-spectrum graph for the ACD example (coordinates in Da)',fontSize=8)); story.append(drawing)
        if title=='DP Formulation':
            table=Table([['i\\j','0','1','2'],['0','1','0','0'],['1','1','0','1'],['2','0','0','0']],colWidths=[60]*4)
            table.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8f2')),('BACKGROUND',(0,0),(0,-1),colors.HexColor('#dce8f2')),('ALIGN',(0,0),(-1,-1),'CENTER')]))
            story.extend([Paragraph('Worked M table for the clean ACD example',styles['Heading3']),table])
        if title=='Experiments':
            chart=ROOT/'results'/'noise_peaks_accuracy.png'
            if chart.exists(): story.extend([Image(str(chart),width=300,height=169),Paragraph('Noise sweep chart: bars are 0, 2, 4, and 6 added peaks in that order; vertical values are recovery percentages. Exact values are in the table.',styles['Small'])])
            with (ROOT/'results'/'parameter_sweeps.csv').open(encoding='utf-8') as stream: sweep=list(csv.DictReader(stream))
            sweep_rows=[['Sweep','Value','Recovered','Accuracy','Time (s)']]+[[r['sweep'],r['value'],f"{r['recovered']}/{r['n']}",f"{r['accuracy_percent']}%",r['runtime_seconds']] for r in sweep]
            tab=Table(sweep_rows,repeatRows=1,colWidths=[105,65,70,65,65]); tab.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.35,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8f2')),('FONTSIZE',(0,0),(-1,-1),6)])); story.append(tab)
    doc.build(story,onFirstPage=footer,onLaterPages=footer); return OUT/'peptide_sequencing_report.pdf'

def slides():
    file=OUT/'presentation.pdf'; doc=SimpleDocTemplate(str(file),pagesize=letter,rightMargin=58,leftMargin=58,topMargin=65,bottomMargin=45); story=[]
    deck=[('De novo peptide sequencing','How can fragment masses reveal a peptide sequence?'),('The biomedical problem','Tandem mass spectrometry breaks peptide bonds and measures charged fragments. Peaks may be missing, and each peak could be prefix or suffix evidence.'),('Input and output','Input: total mass W and observed peaks. Output: feasible amino-acid sequence candidates. The worked example uses peptide ACD.'),('Why dynamic programming','Many candidate paths share partial paths. The table stores whether a partial left/right reconstruction works, avoiding repeated work.'),('The NC-spectrum graph','Each peak contributes complementary nodes. Coordinates follow the paper; directed edges connect increasing coordinates when the mass difference matches residues.'),('Feasible path','A valid clean reconstruction runs from x0 to y0 and contains exactly one node from each complementary pair.'),('Table M','M(i,j) records compatible left and right partial paths. Base case M(0,0)=1; four updates extend one side using an allowed graph edge.'),('Worked table and backtracking','For the clean ACD sample, the table records reachable partial states. A final edge joins the two partial paths; predecessor states reconstruct the full path.'),('Noisy data: table Q','Q stores the best partial score and permits unused peak pairs. Edge scores can include intensity evidence or a preference for shorter residue combinations.'),('Complexity','Paper bounds: M table O(|V|^2); scored Q O(|V||E|) time and O(|V|^2) space. Clean path listing can additionally depend on the number of answers.'),('Live demo','Run `python -m peptide_dp.main --gui`; load clean.json and click Run. Then choose noisy.json and scored mode. Expected candidates include ACD.'),('Results','50 fixed-seed simulated peptides: with two noise peaks, Q recovered 32/50 (64%) and M recovered 0/50. At delta 0.1, Q recovered 40/50. See the report CSV for every sweep.'),('Limitations','Spectra are simulated. I/L masses are identical. The code omits modified amino-acid detection and the paper’s optimized clean-space implementation.'),('Questions','Why choose one node per peak? What if several paths fit? Why use DP? What changes when peaks are noisy?')]
    for i,(title,body) in enumerate(deck):
        story += [Spacer(1,60),Paragraph(title,styles['Cover']),Paragraph(body,styles['Normal']),Spacer(1,35),Paragraph(f'Speaker {i%5+1} | speaker note: allow 45–60 seconds for this slide.',styles['Small'])]
        if i==4:
            drawing=Drawing(480,90); drawing.add(Line(20,40,460,40,strokeColor=colors.black))
            for x,label in zip([35,115,195,275,355,445],['x0','x1','y2','x2','y1','y0']): drawing.add(Circle(x,40,4,fillColor=colors.HexColor('#2374ab'))); drawing.add(String(x-8,57,label,fontSize=8))
            story.append(drawing)
        if i==7:
            t=Table([['i\\j','0','1','2'],['0','1','0','0'],['1','1','0','1'],['2','0','0','0']],colWidths=[55]*4)
            t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.6,colors.grey),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce8f2')),('ALIGN',(0,0),(-1,-1),'CENTER')]))
            story.append(t)
        if i==11:
            chart=ROOT/'results'/'noise_peaks_accuracy.png'
            if chart.exists(): story.extend([Image(str(chart),width=360,height=203),Paragraph('Bars show recovery for 0, 2, 4, and 6 added peaks; exact percentages are in the experiment CSV.',styles['Small'])])
        if i<len(deck)-1: story.append(PageBreak())
    doc.build(story,onFirstPage=footer,onLaterPages=footer); return file
if __name__=='__main__': print(report()); print(slides())
