"""Scored noisy-spectrum dynamic program following Compute-Q in Chen et al."""
from .graph import build_graph
from math import isfinite
from .dp_core import validate_path

def default_score(graph,a,b):
    """Give each supported edge one point plus a small observed-intensity bonus."""
    return 1.0+0.01*min(graph.nodes[a][3] or 0.0,graph.nodes[b][3] or 0.0)
def short_edge_score(graph,a,b):
    """Prefer edges with a shorter minimum residue label."""
    return 1.0/min(map(len,graph.edge_labels(a,b)))
def intensity_score(graph,a,b):
    """Prefer edges touching stronger observed peaks."""
    return 0.5+(graph.nodes[a][3] or 0.0)+(graph.nodes[b][3] or 0.0)

def _score(fn,graph,a,b):
    value=float(fn(graph,a,b))
    if not isfinite(value):raise ValueError('edge scores must be finite')
    return value

def compute_Q(graph,score_fn=None):
    """Compute Q(i,j) with at-most-one complementary node per index."""
    if score_fn is not None and not callable(score_fn): raise ValueError('score_fn must be callable')
    score_fn=score_fn or default_score; k=graph.k
    Q=[[float('-inf')]*(k+1) for _ in range(k+1)]; Q[0][0]=0.0; parent={}; steps=['Q(0,0)=0; unreachable cells=-inf']
    y_predecessors={j:[] for j in range(k+1)}; x_predecessors={j:[] for j in range(k+1)}
    y_index={graph.Y(j):j for j in range(k+1)}; x_index={graph.X(j):j for j in range(k+1)}
    for a,b in graph.edges():
        if a in y_index and b in y_index and y_index[a]>y_index[b]: y_predecessors[y_index[a]].append((y_index[b],a,b))
        if a in x_index and b in x_index and x_index[b]>x_index[a]: x_predecessors[x_index[b]].append((x_index[a],a,b))
    def update(i,j,value,prev,a,b):
        if value>Q[i][j]:
            Q[i][j]=value; parent[(i,j)]=(prev,a,b)
            steps.append(f'Q({i},{j}) improved to {value:.3f} via {graph.names[a]} -> {graph.names[b]}')
    for j in range(1,k+1):
        for i in range(j):
            for p,a,b in y_predecessors[j]:
                if Q[i][p]!=float('-inf'):
                    update(i,j,Q[i][p]+_score(score_fn,graph,a,b),(i,p),a,b)
            for p,a,b in x_predecessors[j]:
                if Q[p][i]!=float('-inf'):
                    update(j,i,Q[p][i]+_score(score_fn,graph,a,b),(p,i),a,b)
    return Q,parent,steps

def backtrack_Q(graph,Q,parent,score_fn=None):
    """Choose the best cross edge and follow stored predecessor cells."""
    if score_fn is not None and not callable(score_fn): raise ValueError('score_fn must be callable')
    score_fn=score_fn or default_score; k=graph.k; best=float('-inf'); best_cell=None; cross=None
    for p in range(k+1):
        for q in range(k+1):
            a,b=graph.X(p),graph.Y(q)
            if Q[p][q]!=float('-inf') and graph.has_edge(a,b):
                value=Q[p][q]+_score(score_fn,graph,a,b)
                if value>best: best=value; best_cell=(p,q); cross=(a,b)
    if best_cell is None: return 0.0,[]
    edges=[cross]; cell=best_cell; seen=set()
    while cell in parent and cell not in seen:
        seen.add(cell); previous,a,b=parent[cell]; edges.append((a,b)); cell=previous
    edges.sort(key=lambda edge:graph.coords[edge[0]])
    path=[graph.X(0)]
    for a,b in edges:
        if path[-1]!=a:raise RuntimeError('Disconnected DP predecessor arms')
        path.append(b)
    if not validate_path(graph,path):raise RuntimeError('DP reconstructed an invalid path')
    return best,path

def solve_scored(spectrum,delta=0.5,score_fn=None,max_candidates=100):
    if type(max_candidates) is not int or max_candidates<=0:raise ValueError('max_candidates must be positive')
    graph=build_graph(spectrum,delta);graph._sequence_truncated=False
    selected=score_fn or default_score
    if not callable(selected):raise ValueError('score_fn must be callable')
    Q,parent,steps=compute_Q(graph,selected);score,path=backtrack_Q(graph,Q,parent,selected)
    from .dp_core import path_to_sequences
    seqs=path_to_sequences(graph,path,max_candidates) if path else []
    return {'Q':Q,'parent':parent,'path':path,'sequences':seqs,'score':score,'steps':steps,'graph':graph,'truncated':graph._sequence_truncated,'candidate_truncated':graph._sequence_truncated,'score_name':selected.__name__ if hasattr(selected,'__name__') else 'custom'}
