"""Inference-only features: never reads truth or simulator metadata."""
from statistics import mean,pstdev
from ..masses import sequence_mass

FEATURE_NAMES=['precursor_mass','peak_count','spacing_mean','spacing_std','edge_density',
               'isolated_fraction','path_peak_fraction','score','normalized_score',
               'candidate_count','length_mean','length_std','mass_error_mean',
               'edge_ambiguity_mean','multi_residue_fraction','truncated']

def extract_features(spectrum,result):
    graph=result['graph'];edges=graph.edges();path=result.get('path',[]);seqs=result['sequences']
    peaks=sorted(spectrum['peaks']);spacing=[b-a for a,b in zip(peaks,peaks[1:])]
    connected={n for edge in edges for n in edge};used={graph.nodes[n][2] for n in path if graph.nodes[n][2] is not None}
    labels=[graph.edge_labels(a,b) for a,b in zip(path,path[1:])]
    lengths=[len(s) for s in seqs];errors=[abs(sequence_mass(s)-graph.terminal_mass) for s in seqs]
    avg=lambda xs:mean(xs) if xs else 0.0
    std=lambda xs:pstdev(xs) if xs else 0.0
    n=len(graph.nodes)
    values=[spectrum['W'],len(peaks),avg(spacing),std(spacing),len(edges)/max(1,n*(n-1)/2),
            (n-len(connected))/n,len(used)/max(1,len(peaks)),result.get('score',0),
            result.get('score',0)/max(1,len(path)-1),len(seqs),avg(lengths),std(lengths),avg(errors),
            avg([len(x) for x in labels]),avg([int(min(map(len,x))>1) for x in labels]),int(result.get('truncated',False))]
    return dict(zip(FEATURE_NAMES,map(float,values)))
