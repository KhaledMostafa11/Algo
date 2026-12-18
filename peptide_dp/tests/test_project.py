"""Plain assert checks for the mass helper and graph definitions."""
import json
from pathlib import Path
from peptide_dp.masses import AMINO_MASSES,labels_for_mass,build_mass_array
from peptide_dp.graph import build_graph
from peptide_dp.dp_core import solve_clean

ROOT=Path(__file__).resolve().parents[1]
def run():
    assert AMINO_MASSES['I']==AMINO_MASSES['L']
    assert {'I','L'} <= set(labels_for_mass(113.08406,0.01))
    assert build_mass_array(200,0.1)[0]
    data=json.loads((ROOT/'data'/'clean.json').read_text())
    graph=build_graph(data,delta=0.1)
    assert graph.coords[graph.X(0)]==0.0
    assert abs(graph.coords[graph.X(1)]-(data['peaks'][0]-1))<1e-6
    assert graph.has_edge(graph.X(0),graph.X(1))  # mass difference matches alanine
    # A prefix and suffix interpretation from the same observed peak cannot share an edge.
    peak_nodes=[i for i,node in enumerate(graph.nodes) if node[2]==0]
    assert len(peak_nodes)==2 and not graph.has_edge(*sorted(peak_nodes))
    assert not graph.has_edge(graph.X(1),graph.X(0))  # edges point toward increasing coordinates
    unsupported=build_graph({'W':200.0,'peaks':[51.0]},delta=0.1)
    assert not unsupported.has_edge(unsupported.X(0),unsupported.X(1))  # 50 Da is not a residue sum
    result=solve_clean(data,delta=0.1)
    assert 'ACD' in result['sequences']
    # Repeated observed masses remain valid graph input and retain distinct peak identities.
    duplicate=build_graph({'W':307.0732,'peaks':[72.0371,72.0371]},delta=0.1)
    assert duplicate.k==2
    larger=build_graph({'W':2000,'peaks':[100+i*2 for i in range(30)]},delta=1.0)
    assert larger.k==30 and len(larger.coords)==62
    assert solve_clean({'W':307.0732,'peaks':[150.0]},delta=0.1)['sequences']==[]
    for bad in ({'W':0,'peaks':[2]}, {'W':10,'peaks':[]}, {'W':10,'peaks':[-1]}, {'W':100,'peaks':[90]}):
        try: build_graph(bad)
        except ValueError: pass
        else: raise AssertionError('invalid spectrum should raise ValueError')
    for bad_delta in (0,-0.1):
        try: build_graph(data,bad_delta)
        except ValueError: pass
        else: raise AssertionError('nonpositive delta should raise ValueError')

if __name__=='__main__': run(); print('PASS')
