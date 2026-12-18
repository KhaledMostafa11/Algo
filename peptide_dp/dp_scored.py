"""Scored noisy-spectrum dynamic program following Compute-Q in Chen et al."""
from .graph import build_graph

def default_score(graph,a,b):
    """Give each supported edge one point plus a small observed-intensity bonus."""
    return 1.0+0.01*min(graph.nodes[a][3] or 0.0,graph.nodes[b][3] or 0.0)
def short_edge_score(graph,a,b):
    """Prefer edges represented by fewer residue masses."""
    return 1.0/(1+max(0,len(graph.edge_labels(a,b))-1))
def intensity_score(graph,a,b):
    """Prefer edges touching stronger observed peaks."""
    return 0.5+(graph.nodes[a][3] or 0.0)+(graph.nodes[b][3] or 0.0)

def compute_Q(graph,score_fn=None):
    """Compute Q(i,j) with at-most-one complementary node per index."""
    if score_fn is not None and not callable(score_fn): raise ValueError('score_fn must be callable')
    score_fn=score_fn or default_score; k=graph.k
    Q=[[0.0]*(k+1) for _ in range(k+1)]; Q[0][0]=1.0; parent={}; steps=['Q(0,0)=1 (reachable marker)']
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
                if Q[i][p]>0:
                    update(i,j,Q[i][p]+score_fn(graph,a,b),(i,p),a,b)
            for p,a,b in x_predecessors[j]:
                if Q[p][i]>0:
                    update(j,i,Q[p][i]+score_fn(graph,a,b),(p,i),a,b)
    return Q,parent,steps

def backtrack_Q(graph,Q,parent,score_fn=None):
    """Choose the best cross edge and follow stored predecessor cells."""
    if score_fn is not None and not callable(score_fn): raise ValueError('score_fn must be callable')
    score_fn=score_fn or default_score; k=graph.k; best=0.0; best_cell=None; cross=None
    for p in range(k+1):
        for q in range(k+1):
            a,b=graph.X(p),graph.Y(q)
            if Q[p][q]>0 and graph.has_edge(a,b):
                value=Q[p][q]+score_fn(graph,a,b)-1.0
                if value>best: best=value; best_cell=(p,q); cross=(a,b)
    if best_cell is None: return 0.0,[]
    edges=[cross]; cell=best_cell; seen=set()
    while cell in parent and cell not in seen:
        seen.add(cell); previous,a,b=parent[cell]; edges.append((a,b)); cell=previous
    edges.sort(key=lambda edge:graph.coords[edge[0]])
    path=[edges[0][0]]
    for a,b in edges:
        if path[-1]!=a:
            # The parent arcs describe two disjoint monotone arms, merged at their terminal cross edge.
            if b not in path: path.append(a)
        path.append(b)
    compact=[]
    for node in path:
        if not compact or compact[-1]!=node: compact.append(node)
    return best,compact

def solve_scored(spectrum,delta=0.5,score_fn=None):
    graph=build_graph(spectrum,delta); Q,parent,steps=compute_Q(graph,score_fn); score,path=backtrack_Q(graph,Q,parent,score_fn)
    from .dp_core import path_to_sequences
    seqs=path_to_sequences(graph,path) if path else []
    return {'Q':Q,'parent':parent,'path':path,'sequences':seqs,'score':score,'steps':steps}
