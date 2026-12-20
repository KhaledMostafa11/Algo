"""Build the offline university deck from actual solver output and saved results.

Run: python -B tools/build_html_presentation.py. Does not train or run sweeps.
"""
import base64
import csv
import hashlib
import json
import re
import sys
from html import escape as esc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from peptide_dp.dp_core import solve_clean

P = ROOT/'peptide_dp'
OUT = ROOT/'submission/Peptide_Sequencing_Presentation.html'
SPECTRUM = {'W': 307.0732, 'peaks': [72.0371, 175.0463]}
result = solve_clean(SPECTRUM, .1)
graph = result['graph']
assert result['sequences'] == ['ACD']
updates = [line for line in result['steps'] if line.startswith('M(')]
snapshots, table = [], [[0]*len(result['M']) for _ in result['M']]
for line in updates:
    match = re.match(r'M\((\d+),\s*(\d+)\)\s*=\s*(\d+)', line)
    assert match, line
    i, j, value = map(int, match.groups())
    table[i][j] = value
    snapshots.append({'table':[row[:] for row in table], 'cell':[i,j], 'log':line})
assert table == result['M']
snapshots.append({'table':[row[:] for row in table], 'cell':[1,2],
                  'log':'Join x1 to y2 by C, then read the connected path: ACD.'})
rows = list(csv.DictReader((P/'results/parameter_sweeps.csv').open()))
by_sweep = lambda name: [r for r in rows if r['sweep'] == name]
demo = json.loads((P/'results/demo_expected.json').read_text())
evaluation = json.loads((P/'ml/evaluation.json').read_text())
pilot = json.loads((P/'results/real_model_evaluation.json').read_text())
selected = evaluation['synthetic_test'][evaluation['selected_model']]


def graph_svg(prefix, interactive=False):
    """Diagram coordinates, edges and labels are taken from the returned graph."""
    x = lambda n: 44 + graph.coords[n]/graph.terminal_mass*850
    out = ['<svg class="nc-graph" viewBox="0 0 940 270" role="img" aria-label="Actual ACD NC-spectrum graph">',
           '<line x1="38" y1="150" x2="902" y2="150" stroke="#c9d8de" stroke-width="3"/>']
    for pair, color in (([graph.X(1),graph.Y(1)],'#8dabad'),([graph.X(2),graph.Y(2)],'#92a3bb')):
        a,b=pair
        out.append(f'<path d="M{x(a):.2f} 215 Q{(x(a)+x(b))/2:.2f} 260 {x(b):.2f} 215" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="5 5"/>')
    for a,b in zip(result['paths'][0], result['paths'][0][1:]):
        labels=graph.edge_labels(a,b)
        height=40 if b-a<2 else 25
        attr=f' data-dp-edge="{a}-{b}"' if interactive else ''
        out.append(f'<g{attr}><path d="M{x(a):.2f} 145 Q{(x(a)+x(b))/2:.2f} {height} {x(b):.2f} 145" fill="none" stroke="#267e80" stroke-width="4"/><text x="{(x(a)+x(b))/2:.2f}" y="{(145+height)/2-14}" text-anchor="middle" fill="#216c70" font-size="25" font-weight="700">{esc("/".join(labels))}</text></g>')
    for n,(coord,name,peak_id,_) in enumerate(graph.nodes):
        out.append(f'<circle cx="{x(n):.2f}" cy="150" r="7" fill="#16394d"/><text x="{x(n):.2f}" y="184" text-anchor="middle" font-size="22" fill="#16394d">{name[0]}<tspan baseline-shift="sub" font-size="15">{name[1:]}</tspan></text><text x="{x(n):.2f}" y="210" text-anchor="middle" font-size="17" fill="#647b89">{coord:.4f}</text>')
    out.append('<text x="465" y="263" text-anchor="middle" font-size="17" fill="#647b89">Dashed links pair interpretations from the same observed peak</text></svg>')
    return ''.join(out)


def line_chart(sweep, xlabel):
    data=by_sweep(sweep); w,h=440,310;left,right,top,bottom=52,409,30,248
    xx=lambda i:left+i*(right-left)/(len(data)-1)
    yy=lambda value:bottom-float(value)/100*(bottom-top)
    out=[f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Scored DP recovery by {esc(xlabel)}">']
    for y in (0,50,100):
        out.append(f'<line x1="{left}" y1="{yy(y)}" x2="{right}" y2="{yy(y)}" stroke="#dce5e9"/><text x="39" y="{yy(y)+6}" font-size="17" text-anchor="end" fill="#647b89">{y}</text>')
    coords=' '.join(f'{xx(i)},{yy(r["candidate_set_recovery_percent"])}' for i,r in enumerate(data))
    out.append(f'<polyline points="{coords}" stroke="#267e80" fill="none" stroke-width="4"/>')
    for i,r in enumerate(data):
        y=yy(r['candidate_set_recovery_percent']);x=xx(i);value=float(r['candidate_set_recovery_percent'])
        label_x=x+7 if i==0 else x
        anchor='start' if i==0 else 'middle'
        out.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#267e80"/><text x="{label_x}" y="{y-15}" text-anchor="{anchor}" fill="#16394d" font-size="20" font-weight="700">{value:g}%</text><text x="{x}" y="278" text-anchor="middle" font-size="19" fill="#647b89">{r["value"]}</text>')
    out.append(f'<text x="230" y="307" text-anchor="middle" font-size="19" fill="#647b89">{esc(xlabel)}</text></svg>')
    return ''.join(out)


def comparison_chart():
    out=['<svg viewBox="0 0 390 310" role="img" aria-label="Two noise peaks: clean 0 percent, scored 93 percent candidate-set recovery">']
    for i,r in enumerate(by_sweep('algorithm_on_2_noise')):
        value=float(r['candidate_set_recovery_percent']);y=65+i*115
        out.append(f'<text x="18" y="{y}" font-size="23" fill="#16394d">{r["value"].title()}</text><rect x="18" y="{y+15}" width="305" height="28" rx="4" fill="#e7eef0"/><rect x="18" y="{y+15}" width="{value/100*305}" height="28" rx="4" fill="{"#df865f" if i==0 else "#267e80"}"/><text x="335" y="{y+38}" font-size="24" text-anchor="start" font-weight="700" fill="#16394d">{value:g}%</text>')
    out.append('<text x="18" y="294" font-size="19" fill="#647b89">Two added noise peaks, n = 100</text></svg>')
    return ''.join(out)


SLIDES=[]
def add(member,title,subtitle,body,seconds,script,concepts,source):
    SLIDES.append(dict(member=member,title=title,subtitle=subtitle,body=body,seconds=seconds,
                       script=script,concepts=concepts,source=source))

add(1,'De Novo Peptide Sequencing<br>from Tandem Mass Spectra<br>Using Dynamic Programming',
    'SBES 252 · Algorithms in Biomedical Applications',
    '<p class="cover-line">Reconstructing sequence candidates from incomplete fragment evidence</p><div class="team">Member 1 <span>/</span> Member 2 <span>/</span> Member 3 <span>/</span> Member 4 <span>/</span> Member 5</div><p class="cover-meta">Biomedical modeling &nbsp; / &nbsp; Graphs &nbsp; / &nbsp; Dynamic programming</p>',30,
    'Our question is how fragment masses can reveal an unknown peptide sequence. We turn the spectrum into a graph, solve compatible partial paths with dynamic programming, and reconstruct bounded candidate sequences. Our program exposes the table and backtracking so we can explain every stage.',
    'State the project question. DP is the core algorithm. Member labels are placeholders because team names were not verified.',
    'Official SBES 252 project statement; final project report, pp. 1–7')
add(1,'From a peptide to a tandem mass spectrum','A peptide is an ordered chain of amino-acid residues.',
    '<div class="two-col"><div><div class="sequence large"><b>P</b><b>E</b><b>P</b><b>T</b><b>I</b><b>D</b><b>E</b></div><p class="lead">The selected intact ion is the <strong>precursor</strong>.</p><p>Fragmentation breaks copies of that peptide into charged fragments.</p><p>MS/MS measures fragment <strong>m/z</strong> and intensity.</p></div><div class="fragment-diagram reveal"><div class="fragment"><span>Prefix b-ion</span><strong>PEP</strong><i>│</i><strong>TIDE</strong><span>Suffix y-ion</span></div><svg viewBox="0 0 600 235" role="img" aria-label="Schematic mass spectrum, not experimental data"><path d="M35 200 H570" stroke="#9dafba" stroke-width="2"/><path d="M85 200 V145 M151 200 V60 M217 200 V115 M281 200 V35 M356 200 V85 M437 200 V135 M510 200 V65" stroke="#267e80" stroke-width="6"/><text x="303" y="232" text-anchor="middle" fill="#647b89" font-size="20">Fragment m/z</text><text x="33" y="25" fill="#647b89" font-size="18">Intensity</text></svg><p class="caption">Conceptual sketch of fragmentation and a spectrum; no measured values.</p></div></div>',60,
    'An amino acid is a building block and a peptide is an ordered chain. Residue masses exclude terminal water. The mass spectrometer selects an intact charged precursor and fragments many copies. Prefix b-ions and suffix y-ions offer partial sequence evidence. The schematic only explains the process. Real observations include ion charges and many other products, so raw m/z needs the declared mass convention.',
    'Peptide versus residue; neutral mass versus m/z; precursor; product ion; b/y orientation.',
    'Project report §1–3; masses.py; real_data.py')
add(1,'The reconstruction problem','De novo sequencing proposes sequences directly from fragment evidence.',
    '<div class="two-col"><div><h3>Inputs</h3><ul><li>Precursor mass W and observed fragment masses</li><li>Mass convention, tolerance δ and optional intensities</li></ul><h3>Outputs</h3><ul><li>NC-spectrum graph and DP table</li><li>Reconstructed paths, candidate strings and truncation flags</li></ul></div><div><h3>Why reconstruction is difficult</h3><ul class="spaced"><li><strong>Noise:</strong> extra peaks can suggest false links.</li><li><strong>Missing fragments:</strong> a gap may span several residues.</li><li><strong>Mass ambiguity:</strong> I and L have identical residue masses.</li></ul><p class="callout">Biomedical motivation: identify peptides without requiring their exact sequence in a database.</p></div></div>',60,
    'We know masses, not the sequence. The output is a set of explanations, and a valid graph path need not identify one unique biological peptide. Missing cleavage evidence can create multi-residue edges. Isoleucine and leucine cannot be distinguished by this mass evidence alone. De novo identification supports protein characterization and novel-sequence studies; this teaching project has no clinical validation.',
    'Inputs/outputs; candidate-set recovery versus unique identification; noise/missing evidence; I/L ambiguity.',
    'Project report §1–2 and §8; PROJECT_GUIDE.md §1')
add(2,'The complete sequencing pipeline','The same backend supplies CLI output and the integrated desktop interface.',
    '<div class="pipeline reveal"><div><em>01</em><h3>Spectrum</h3><p>Prepared JSON<br>or simulator</p></div><i>→</i><div><em>02</em><h3>Validate</h3><p>Masses, bounds<br>and convention</p></div><i>→</i><div><em>03</em><h3>NC graph</h3><p>Paired nodes<br>and mass edges</p></div><i>→</i><div><em>04</em><h3>M or Q</h3><p>Bottom-up<br>state updates</p></div><i>→</i><div><em>05</em><h3>Reconstruct</h3><p>Backtrack<br>and expand labels</p></div></div><div class="strip"><strong>Real-data preparation</strong><span>Precursor charge metadata, fixed mass bounds, strongest-40 peaks and normalized intensities.</span></div><p class="lead">Reference sequences supply evaluation labels only. They do not choose peaks, graph edges or DP paths.</p>',45,
    'Prepared JSON or the simulator enters shared validation and graph construction. Clean mode computes M; noisy mode computes Q. Backtracking gives paths, and label expansion produces strings. The desktop renders the actual returned objects. Real data is prepared with metadata and intensity rules before solving. Reference annotations only determine eligibility and later evaluation labels.',
    'Shared backend; metadata-only preprocessing; no ground-truth leakage.',
    'graph.build_graph; dp_core.solve_clean; dp_scored.solve_scored; real_data.convert_spectrum')
add(2,'NC-spectrum graph construction','Each observation has two complementary interpretations.',
    '<div class="two-col"><div><h3>Physical mass convention</h3><div class="equation">b interpretation: f − H<br>y interpretation: W + H − f</div><p>Boundary nodes: <strong>0</strong> and <strong>W − water</strong>.</p><p class="small">H = 1.007276466621 Da<br>water = 18.010564684 Da<br>W is neutral precursor mass; fragments are interpreted as singly charged.</p></div><div><h3>From interpretations to valid edges</h3><ol><li>Sort each low/high pair, preserving its peak identity.</li><li>Order x nodes and reverse the matching y order.</li><li>Accept increasing edges with residue-sum matches.</li></ol><div class="equation compact">| mass(label) − edge gap | ≤ δ / 2 + ε</div><p class="small">At δ = 0.1 Da: ±0.05 Da. Gaps are below 400 Da; labels may contain multiple residues.</p></div></div><p class="callout">A feasible path cannot use both interpretations of the same observed peak.</p>',65,
    'For physical inputs f minus proton mass is a b interpretation. W plus proton mass minus f is a y interpretation. The backend sorts low and high interpretations together and retains original peak IDs, including ties. A directed edge must increase in mass, avoid reusing a peak identity and match an exact summed residue mass within half the full tolerance width. Exact multi-residue labels are allowed below the supported 400 Da ceiling.',
    'Pair identity versus node order; H/water; full tolerance width; exact mass sums; directed acyclic graph.',
    'graph.py: SpectrumGraph and build_graph; masses.py: constants and labels_for_mass; Chen et al. (2001)')
node_rows=''.join(f'<tr><td>{name[0]}<sub>{name[1:]}</sub></td><td>{coord:.4f}</td></tr>' for coord,name,_,_ in graph.nodes)
add(2,'A spectrum becomes a labeled graph','Verified ACD teaching example: legacy approximate convention, δ = 0.1 Da.',
    f'<div class="example-input"><span>W = 307.0732 Da</span><span>Observed peaks: 72.0371, 175.0463 Da</span><span>End = W − 18</span></div><div class="graph-wide">{graph_svg("worked")}</div><div class="mass-links"><div><b>A</b><span>71.0371 − 0<br>= 71.0371 Da</span></div><div><b>C</b><span>174.0463 − 71.0371<br>= 103.0092 Da</span></div><div><b>D</b><span>289.0732 − 174.0463<br>= 115.0269 Da</span></div></div><p class="caption">This small example uses w − 1 and W − w. Experimental preprocessing and synthetic evaluation use the physical convention.</p>',50,
    'Here we deliberately use the existing tiny approximate-model example, not a physical spectrum. Each observation generates low/high coordinates. Read the labeled path: the first gap matches A, the middle matches C, and the last matches D. The x1/y1 pair belongs to the first observed peak, and x2/y2 to the second. We choose x1 and y2, using each observation once.',
    'Compute coordinates/gaps; identify complementary pairs; keep legacy and physical conventions separate.',
    'example.py; actual solve_clean output embedded at build time; AMINO_MASSES')
add(3,'Why dynamic programming?','Many partial paths have the same relevant endpoint state.',
    '<div class="two-col"><div><h3>Brute force</h3><p class="lead">Enumerate complete paths and check every compatible choice.</p><p>Alternative interpretations and residue labels can multiply rapidly.</p><div class="branch-sketch">One spectrum<br><span>↙ &nbsp; ↓ &nbsp; ↘</span><br>Many overlapping partial paths</div></div><div><h3>Dynamic programming</h3><p class="lead">Reuse compatible left/right endpoint states.</p><ul><li><strong>Overlap:</strong> different histories reach the same state.</li><li><strong>Optimal substructure:</strong> Q extends the best compatible predecessor.</li><li><strong>Reachability:</strong> M records whether a compatible predecessor exists.</li></ul></div></div><p class="callout">DP shares state computation. Enumerating every final candidate may still be exponential.</p>',45,
    'Brute force repeats work across paths. Dynamic programming keeps the boundary information needed to continue compatible left and right arms. M answers whether a state is reachable, while Q retains the best score for that state. Because extensions depend on the state, we can reuse the result. This speeds state computation but does not make unrestricted output enumeration cheap.',
    'Overlapping subproblems; feasible versus optimal state; state computation versus output complexity.',
    'dp_core.compute_M; dp_scored.compute_Q; brute_force.py')
add(3,'Clean DP: compatible arms and four extensions','M(i,j) = 1 when x₀→xᵢ and yⱼ→y₀ cover every peak index through max(i,j), exactly once.',
    '<div class="clean-layout"><div><h3>Base and constraints</h3><p><strong>M(0,0) = 1</strong><br>All other cells begin at 0.</p><p>Seed the first x/y extensions when their graph edges exist.</p><p>Exactly one interpretation per observed peak in a completed path.</p><p class="small">For j ≥ 2 and 0 ≤ i ≤ j − 2.<br>E(a,b) means an accepted directed edge.</p></div><div class="rules"><div><span>1</span><p>M(i,j−1) ∧ E(xᵢ,xⱼ)<br><strong>⇒ M(j,j−1) = 1</strong></p></div><div><span>2</span><p>M(i,j−1) ∧ E(yⱼ,yⱼ₋₁)<br><strong>⇒ M(i,j) = 1</strong></p></div><div><span>3</span><p>M(j−1,i) ∧ E(xⱼ₋₁,xⱼ)<br><strong>⇒ M(j,i) = 1</strong></p></div><div><span>4</span><p>M(j−1,i) ∧ E(yⱼ,yᵢ)<br><strong>⇒ M(j−1,j) = 1</strong></p></div></div></div>',65,
    'M records compatible left and right arms. It covers every peak index up to the larger index exactly once. The empty arms make M zero-zero true. The j equals one extensions are seeded explicitly. The four rules extend either arm while preserving compatibility. The Boolean table is built bottom-up in increasing maximum index. Complete backtracking additionally checks that every observed peak is used once.',
    'State invariant; all four rules; j=1 seeds; bottom-up order; exactly-one coverage.',
    'dp_core.compute_M and validate_path(exactly_one=True); project report §4; Chen et al. (2001)')
add(3,'Scored DP: omit noise and maximize support','Q stores the highest score for compatible arms, with at most one interpretation per peak.',
    '<div class="scored-layout"><div class="equation big-equation">Q(i,j) = max<sub>p&lt;j, E(yⱼ,yₚ)</sub> [ Q(i,p) + s(yⱼ,yₚ) ]<br><br>Q(j,i) = max<sub>p&lt;j, E(xₚ,xⱼ)</sub> [ Q(p,i) + s(xₚ,xⱼ) ]</div><div><p><strong>Q(0,0) = 0.</strong> Unreachable states are −∞.<br>Only reachable predecessors can extend; 0 ≤ i &lt; j.</p><div class="equation compact">Default s(a,b) = 1 + 0.01 × min(Iₐ, Iᵦ)</div><p class="small">Boundary intensity is 0. Alternative scorers prefer short labels or stronger peaks.</p></div></div><div class="strip"><strong>Final join</strong><span>max over accepted xₚ→yᑫ of Q(p,q) + s(xₚ,yᑫ)</span></div><p class="caption">Backtrack one best graph path. Its labels may expand into several candidate sequences. The graph score is not a probability.</p>',60,
    'The noisy solver can skip unsupported peak pairs. Q uses negative infinity for unreachable states so even signed finite scorers work. For each larger index, extend either arm using accepted edges and reachable states. Default scoring rewards an edge plus a small intensity bonus. A final cross edge joins the arms. The best graph score chooses one path, not a uniquely correct biological sequence.',
    'Q recurrence and index domains; −infinity versus zero; finite scores; final join; one best graph path.',
    'dp_scored.compute_Q, default_score and backtrack_Q; project report §4')
add(4,'Build the actual M table, one update at a time','Only successful updates are logged. Unchanged cells remain 0.',
    f'<div class="dp-layout"><div><table id="dp-table" aria-label="Interactive M table"><thead><tr><th>i / j</th><th>0</th><th>1</th><th>2</th></tr></thead><tbody>'+''.join('<tr><th>'+str(i)+'</th>'+''.join(f'<td data-cell="{i},{j}">0</td>' for j in range(3))+'</tr>' for i in range(3))+f'</tbody></table><div class="dp-controls"><button id="dpPrev">← Previous</button><button id="dpNext" class="primary">Next update →</button><button id="dpReset">Reset</button></div><p id="dp-counter" class="caption"></p></div><div>{graph_svg("interactive",True)}<div class="dp-log" id="dp-log" aria-live="polite"></div><p id="dp-explain"></p></div></div><p class="caption">Same approximate ACD example as slide 6. The snapshots come from compute_M logs and match the final returned table exactly.</p>',60,
    'Initialize M zero-zero to one. Press Next update: x0 to x1 adds A and sets M one-zero. Press again: the y2 to y0 edge adds D to the right arm and sets M one-two. The C cross edge joins x1 to y2. We reconstruct ACD. The table contains successful reachability updates, not counts of peptides. Previous and Reset let us revisit the exact same solver trace.',
    'Explain each cell and predecessor; identify which edge belongs to each arm; final cross-edge join.',
    'Generated from solve_clean({W:307.0732, peaks:[72.0371,175.0463]}, δ=.1); dp_core.compute_M')
add(4,'Backtracking turns compatible arms into candidates','Follow recorded predecessors, join the arms, validate the complete path, then expand edge labels.',
    f'<div class="two-col"><div><h3>Recorded ACD witnesses</h3><div class="equation">M(1,2) ← M(1,0)<br><span class="muted">right edge y₂ → y₀ : D</span><br><br>M(1,0) ← M(0,0)<br><span class="muted">left edge x₀ → x₁ : A</span></div><p>Cross edge x₁ → y₂ contributes <strong>C</strong>.</p></div><div><h3>Reconstruction and ambiguity</h3><div class="sequence"><b>A</b><b>C</b><b>D</b></div><p>Validate endpoints, accepted edges and peak identities.</p><div class="equation compact">PEPTIDE<br>PEPTLDE</div><p class="small">Two real outputs of demo_clean.json.<br>I and L both have residue mass 113.08406 Da.</p></div></div><p class="callout">Bounded label expansion reports truncation. Candidate order does not establish a biological ranking.</p>',45,
    'Read the stored witnesses backwards, but order their edges by mass to obtain a connected path. C is the cross edge that joins the A left arm to the D right arm. Path validation checks endpoints, accepted edges and original observation identities. The larger clean demo returns PEPTIDE and PEPTLDE because the I/L masses coincide. Multiple strings can come from a single graph path.',
    'Predecessor witnesses; cross-edge join; path validation; label expansion; I/L; truncation.',
    'dp_core.backtrack_M, validate_path, path_to_sequences; actual demo_expected.json')
add(4,'Correctness, complexity and independent checks','The guarantees concern the modeled graph and returned score, under the stated constraints.',
    '<div class="two-col"><div><h3>Inductive argument</h3><ol><li>Empty arms satisfy the base invariant.</li><li>Every extension preserves compatible arms.</li><li>Removing the last extension gives a predecessor form.</li><li>Reachability gives M; maximization gives Q.</li></ol><p class="small">Final path validation checks the reconstructed object.</p></div><div><table class="complexity"><thead><tr><th>Computation</th><th>Time</th><th>Table space</th></tr></thead><tbody><tr><td>Clean M</td><td>O(k²)</td><td>O(k²)</td></tr><tr><td>Scored Q</td><td>O(kE + k²)</td><td>O(k²)</td></tr></tbody></table><p class="small">k: observed peaks; V = 2k + 2; E: accepted edges.<br>Graph construction examines O(k²) pairs, plus exact-label lookup/output. Catalogue indexing, cached labels and logs add cost. All-path enumeration can be exponential.</p></div></div><div class="strip verification"><strong>28 tests</strong><span>Includes 200 clean random DAGs, 1,000 signed-score scored comparisons and 100 small simulated graphs against exhaustive enumeration.</span></div>',55,
    'Induct on the largest processed index. A valid recurrence extends compatible arms, while removing the final extension provides the converse. Maximization gives the analogous score argument. M uses quadratic table work; Q work depends on accepted edges. These are table bounds, with graph and exact-label indexing separate. Catalogue size C_h has indexing O(C_h log C_h), and cached labels plus logs require storage. Enumeration can be exponential and is bounded by path, candidate and predecessor-work limits. Independent brute force agrees on the tested small cases. Tests establish functional agreement, not universal biological identification.',
    'Inductive invariant; graph/table/output cost separation; exact-label catalogue; test scope and limitations.',
    'Project report §5; tests/test_regressions.py; tests/test_gui_bridge.py; last_checks.txt')
delta_note=' · '.join(f'δ={r["value"]}: {float(r["candidate_set_recovery_percent"]):g}%' for r in by_sweep('delta'))
add(5,'Noise is tolerated; missing evidence remains difficult','Saved synthetic experiments: I/L-normalized candidate-set recovery, n = 100 peptides per setting.',
    f'<div class="charts"><div><h3>Clean vs. scored DP</h3>{comparison_chart()}</div><div><h3>Scored DP with extra noise</h3>{line_chart("noise_peaks","Added noise peaks")}</div><div><h3>Scored DP with missing evidence</h3>{line_chart("missing_ions","Missing cleavages")}</div></div><div class="strip"><strong>Tolerance sweep</strong><span>{delta_note}</span></div><p class="caption">Same seeded peptide population per sweep. Recovery means reference inclusion anywhere in the capped set, not top-1 accuracy. At δ=.1, 13/100 outputs were capped. Scored sweeps use Default scoring.</p>',45,
    'At two noise peaks, clean DP recovers zero of 100 references while scored DP recovers 93. Increasing added noise from zero to six changes scored recovery from 94 to 91 percent. Missing three cleavages is much harder: only 15 percent recovery. The tolerance sweep also shows that wider matching increases ambiguity and caps can hide references. These are mathematical synthetic experiments using the same seed and peptide population. No simulated result establishes real-instrument performance.',
    'Denominators; candidate-set recovery; cap effects; clean/scored coverage; synthetic scope.',
    'Saved results/parameter_sweeps.csv and individual_trials.csv; experiments.py; seed 252')
image_uri='data:image/png;base64,'+base64.b64encode((P/'deliverables/gui_verified.png').read_bytes()).decode()
add(5,'Live GUI demonstration','The integrated interface renders the actual backend graph, table and reconstructed candidates.',
    f'<div class="gui-layout"><figure><img src="{image_uri}" alt="Verified integrated Windows GUI showing PEPTIDE, two candidates, and its actual graph path"><figcaption>Actual Windows/Tk verification screenshot.</figcaption></figure><div><h3>50-second live sequence</h3><ol class="demo-list"><li>Load demo_clean.json.<br>Choose scored / Default / δ=.1.</li><li>Run: two strings,<br>PEPTIDE and PEPTLDE.</li><li>Inspect graph and DP table.<br>Reset, Next, Play, then Pause.</li><li>Load demo_missing.json.<br>Run: ACD, CAD and SSD.</li></ol><p class="small">Launch: <code>python main.py --gui</code><br>Use this embedded screenshot if the live desktop is unavailable.</p></div></div>',65,
    'Spend about ten seconds orienting the audience: inputs and methods are on the left, the actual graph and results on the right. Then perform the fifty-second live sequence. PEPTIDE gives two I/L alternatives. Show the table, reset replay and advance a cell. Play and Pause demonstrate controlled replay. The missing-fragment example returns ACD, CAD and SSD, illustrating multi-residue ambiguity. Avoid reading the full candidate log. If desktop access fails, use the screenshot and state that it is a previously verified run.',
    'Know all live controls; exact expected outputs; actual graph/table consistency; screenshot fallback.',
    'deliverables/gui_verified.png; results/gui_verification.json; results/demo_expected.json')
add(5,'Conclusions and scientific boundaries','DP provides an inspectable reconstruction from mass evidence.',
    '<div class="two-col"><div><h3>What the project demonstrates</h3><ul class="spaced"><li>Identity-preserving spectrum graph construction</li><li>Clean and scored bottom-up DP with validated backtracking</li><li>Reproducible experiments and an offline visual interface</li></ul></div><div><h3>What remains difficult</h3><ul class="spaced"><li>I/L and multi-residue ambiguity, missing evidence and output caps</li><li>Unknown fragment charges, modifications, isotopes and neutral losses</li><li>Real pilot: reference inclusion in only <strong>8/103</strong> default candidate sets</li></ul></div></div><p class="callout">A valid or highest-scoring graph path is a modeled explanation. Biological identification requires additional evidence.</p>',25,
    'Our contribution is an inspectable teaching system: mass-consistent graphs, DP and validated backtracking. I/L ambiguity, missing evidence and unmodeled ion chemistry remain difficult. The default real pilot recovers eight of 103 references, so this convenience sample does not establish general real-world performance. The final slide presents the optional bonus.',
    'Graph feasibility versus biological truth; real-pilot size/domain; output limitations.',
    'Project report §8; ml/evaluation.json real_pilot; results/real_failure_audit.md')
add(5,'Optional bonus: Candidate-set confidence','DP generates the candidate set. Logistic regression estimates its reliability.',
    '<div class="bonus-pipeline reveal"><div><h3>Spectrum</h3><p>Observed mass evidence</p></div><i>→</i><div><h3>Dynamic programming</h3><p>Candidate sequences + graph</p></div><i>→</i><div><h3>Logistic regression</h3><p>Candidate-set confidence</p></div></div><div class="two-col bonus-notes"><div><h3>Synthetic investigation</h3><p>Uses features available at inference time.<br>Evaluation separates peptide groups.</p></div><div><h3>Experimental pilot</h3><p>Separate, limited model.<br>Grouped CV did not beat prevalence.<br>Training scans are marked in-sample.</p></div></div><p class="callout">Confidence estimates concern reference inclusion in the set. They do not select a unique peptide or establish real-world sequencing accuracy.</p>',25,
    'DP still generates the sequences. Logistic regression estimates whether the bounded candidate set contains the reference, using inference-time features. Synthetic evaluation separates peptide groups. The separate experimental pilot did not beat prevalence in grouped CV and marks training scans in-sample. This supports a limited reliability demonstration, not a validated real-data confidence claim.',
    'Candidate-set label; inference-time features; synthetic/real separation; limited exploratory pilot.',
    'ml/features.py; ml/inference.py; saved ml/evaluation.json; results/real_model_evaluation.json')

assert len(SLIDES)==16 and [s['member'] for s in SLIDES] == [1]*3+[2]*3+[3]*3+[4]*3+[5]*4
assert sum(s['seconds'] for s in SLIDES)==800
# Typeset q as a true subscript and keep real/synthetic terminology unambiguous.
SLIDES[3]['body']=SLIDES[3]['body'].replace('Reference sequences supply evaluation labels only. They do not choose peaks, graph edges or DP paths.', 'Reference sequences never guide the solver. Annotations determine eligibility and evaluation labels.')
SLIDES[8]['body']=SLIDES[8]['body'].replace('yᑫ', 'y<sub>q</sub>')
SLIDES[10]['body']=SLIDES[10]['body'].replace('Two real outputs of demo_clean.json.', 'Actual outputs of synthetic demo_clean.json.')
SLIDES[11]['body']+='<p class="caption">Edge cases: empty observations, duplicate masses, I/L ties, invalid inputs and output caps.</p>'
sections=[]
for i,s in enumerate(SLIDES):
    title_tag='h1' if i==0 else 'h2'
    sections.append(f'<section class="slide {"cover" if i==0 else ""}" id="slide-{i+1}" data-member="{s["member"]}" aria-label="Slide {i+1}: {esc(re.sub("<.*?>"," ",s["title"]))}" aria-hidden="true"><header><span>SBES 252 / Biomedical algorithms</span><span>Member {s["member"]} &nbsp; · &nbsp; {s["seconds"]}s</span></header><{title_tag}>{s["title"]}</{title_tag}><p class="subtitle">{s["subtitle"]}</p><div class="slide-body">{s["body"]}</div><footer><span>{esc(s["source"])}</span><span>{i+1:02d} / 16</span></footer></section>')
payload={'source_sha256':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in
         ['peptide_dp/dp_core.py','peptide_dp/dp_scored.py','peptide_dp/graph.py',
          'peptide_dp/results/parameter_sweeps.csv','peptide_dp/results/demo_expected.json',
          'peptide_dp/results/real_model_evaluation.json','peptide_dp/deliverables/gui_verified.png']},
         'snapshots':snapshots,'final_table':result['M'],'path':result['paths'][0],
         'nodes':graph.nodes,'candidates':result['sequences'],
         'slides':[{k:v for k,v in s.items() if k!='body'} for s in SLIDES],
         'total_seconds':sum(s['seconds'] for s in SLIDES)}
template=(ROOT/'tools/html_deck_template.html').read_text(encoding='utf-8')
html=template.replace('<!-- SLIDES -->','\n'.join(sections)).replace('/* PRESENTATION_DATA */',json.dumps(payload,ensure_ascii=False).replace('</',r'<\/'))
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html,encoding='utf-8',newline='\n')

# The guide matches this HTML deck; preserve legacy deck notes separately.
guide=['# Presenter guide: final HTML presentation','',
       'Primary deck: submission/Peptide_Sequencing_Presentation.html. 16 slides, 16:9, fully offline.',
       'Target: 13 min 20 sec of content + about 20 sec of handoffs = 13 min 40 sec. The live demo is included, not additional. Actual rehearsal timing remains unverified.','',
       '| Presenter | Slides | Content time | Focus |','|---|---|---|---|']
focus=['Biomedical background and problem definition','Pipeline and graph construction','DP rationale and formulations','Table execution, backtracking and verification','Experiments, live demo, limitations and an optional confidence model']
for member in range(1,6):
    indices=[i+1 for i,s in enumerate(SLIDES) if s['member']==member]
    seconds=sum(s['seconds'] for s in SLIDES if s['member']==member)
    guide.append(f'| Member {member} | {indices[0]}–{indices[-1]} | {seconds//60}:{seconds%60:02d} | {focus[member-1]} |')
guide += ['', '## Presentation controls','',
          'Open the HTML directly in Edge/Chrome/Firefox. Arrow keys or Space move slides. Home/End jump to the beginning/end. On slide 10, use its Previous/Next update/Reset buttons for the actual DP trace. N toggles presenter notes, F toggles fullscreen, P opens print. Navigation buttons and progress are always available. Escape exits fullscreen. Notes are also embedded offline in the HTML.','',
          'Print uses one complete 16:9 slide per page and the final DP table. Enable background graphics in the browser print dialog if needed. Existing 14-slide PPTX/PDF remain unchanged; this guide describes the new HTML. Legacy timed notes remain in slide_content.json and the native PPTX notes.','']
for i,s in enumerate(SLIDES):
    guide += [f'## Slide {i+1}: '+re.sub('<.*?>',' ',s['title']), '',
              f'**Member {s["member"]} · {s["seconds"]} seconds**','',s['script'],'',
              '**Understand:** '+s['concepts'],'','**Evidence:** '+s['source'],'']
transitions=[
    'Member 1 to Member 2: “We have defined the missing and ambiguous evidence. Now we turn those masses into a graph.”',
    'Member 2 to Member 3: “The graph gives possible residue links. We now need a systematic way to combine compatible links.”',
    'Member 3 to Member 4: “These recurrences define the computation. Let us follow their actual table updates on ACD.”',
    'Member 4 to Member 5: “We have checked graph correctness. We will now examine recovery under noisy and incomplete evidence.”']
guide += ['## Presenter handoffs','']+['- '+x for x in transitions]+['',
    '## Live GUI demonstration: 50 seconds inside slide 14','',
    'Prepare the app before the talk: `python main.py --gui`. Keep the HTML in another window.','',
    '1. Load demo_clean.json, set scored / Default / delta .1, and Run. Expected: PEPTIDE and PEPTLDE, two candidates, no truncation.',
    '2. Show the returned graph and DP table. Open Step-by-step, Reset, Next, Play and Pause. Intermediate Q values use the solver log precision.',
    '3. Load demo_missing.json, keep scored / Default / delta .1 and Run. Expected: ACD, CAD and SSD, three candidates, no truncation.',
    '4. Return to the HTML before slide 15. If the desktop fails, use the actual embedded verified screenshot and describe these expected outputs without pretending to run it live.','',
    'Optional Q&A: demo_noisy.json gives PEPTIDE/PEPTLDE in scored mode; demo_ambiguous.json gives 16 strings; demo_real.json gives 48 strings including IAHYNKR. Do not expand the timed demo to include all cases. The real-pilot model is experimental and in-sample for its training scans.','',
    '## Scientific references','',
    '- Chen T et al. A Dynamic Programming Approach to De Novo Peptide Sequencing via Tandem Mass Spectrometry. 2001. https://arxiv.org/abs/cs/0101016',
    '- Official SBES 252 project statement (two pages), project report (seven pages), PROJECT_GUIDE.md and SOURCE_MAP.md.',
    '- Saved experiment CSVs, model evaluation JSONs and GUI verification receipt cited on the relevant slides.',
    '- Casanovo public sample attribution/license: peptide_dp/data/real_metadata.json and CASANOVO_LICENSE.txt.','']
(ROOT/'PRESENTATION_GUIDE.md').write_text('\n'.join(guide),encoding='utf-8',newline='\n')
print(f'Built {len(SLIDES)} slides; {payload["total_seconds"]} content seconds; {OUT.stat().st_size:,} bytes.')
