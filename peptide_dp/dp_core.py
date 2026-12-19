"""Clean spectrum solver. Paths are checked against the paper's one-node rule."""
from .graph import build_graph

def compute_M(graph):
    """Compute the paper's four-rule M table for the clean spectrum case."""
    k=graph.k; table=[[0]*(k+1) for _ in range(k+1)]; table[0][0]=1; parents={(0,0):[]}
    steps=['M(0, 0) = 1: empty left and right paths']
    def edge(a,b): return graph.has_edge(graph.X(a),graph.X(b))
    def redge(a,b): return graph.has_edge(graph.Y(a),graph.Y(b))
    def set_cell(i,j,previous,a,b,description):
        if not table[i][j]: steps.append(description)
        table[i][j]=1; parents.setdefault((i,j),[]).append((previous,a,b))
    if k:
        if edge(0,1): set_cell(1,0,(0,0),graph.X(0),graph.X(1),'M(1,0)=1 because M(0,0)=1 and x0 -> x1 is an edge')
        if redge(1,0): set_cell(0,1,(0,0),graph.Y(1),graph.Y(0),'M(0,1)=1 because M(0,0)=1 and y1 -> y0 is an edge')
    for j in range(2,k+1):
        for i in range(0,j-1):
            if table[i][j-1] and edge(i,j):
                set_cell(j,j-1,(i,j-1),graph.X(i),graph.X(j),f'M({j},{j-1})=1 from M({i},{j-1}) and x{i}->x{j}')
            if table[i][j-1] and redge(j,j-1):
                set_cell(i,j,(i,j-1),graph.Y(j),graph.Y(j-1),f'M({i},{j})=1 from M({i},{j-1}) and y{j}->y{j-1}')
            if table[j-1][i] and edge(j-1,j):
                set_cell(j,i,(j-1,i),graph.X(j-1),graph.X(j),f'M({j},{i})=1 from M({j-1},{i}) and x{j-1}->x{j}')
            if table[j-1][i] and redge(j,i):
                set_cell(j-1,j,(j-1,i),graph.Y(j),graph.Y(i),f'M({j-1},{j})=1 from M({j-1},{i}) and y{j}->y{i}')
    graph._m_parents=parents
    for a,b in graph.edges(): steps.append(f'Graph edge {graph.names[a]} -> {graph.names[b]}: {", ".join(graph.edge_labels(a,b))}')
    return table,steps

def validate_path(graph,path,exactly_one=False):
    """Check endpoints, every edge, and actual observed-peak identities."""
    if not isinstance(path,(list,tuple)) or any(type(n) is not int or not 0<=n<len(graph.nodes) for n in path):return False
    if not path or path[0]!=graph.X(0) or path[-1]!=graph.Y(0): return False
    if any(not graph.has_edge(a,b) for a,b in zip(path,path[1:])): return False
    used=[graph.nodes[n][2] for n in path if graph.nodes[n][2] is not None]
    return len(used)==len(set(used)) and (not exactly_one or len(used)==graph.k)

def backtrack_M(graph,M,max_solutions=100,work_limit=100000):
    """Stream predecessor histories; report limits on the computed graph.

    Both an output limit and a predecessor-visit budget bound enumeration.
    Truncation means additional solutions may exist, not that they must exist.
    """
    if type(max_solutions) is not int or max_solutions<=0: raise ValueError('max_solutions must be positive')
    if type(work_limit) is not int or work_limit<=0: raise ValueError('work_limit must be positive')
    out=[];unique=set();parents=getattr(graph,'_m_parents',{});visits=0
    graph._m_truncated=False
    def trace(cell):
        nonlocal visits
        visits+=1
        if visits>work_limit:
            graph._m_truncated=True;return
        if cell==(0,0):
            yield [];return
        for previous,a,b in parents.get(cell,[]):
            for prefix in trace(previous): yield prefix+[(a,b)]
            if visits>work_limit:return
    for i in range(graph.k+1):
        for j in range(graph.k+1):
            if not M[i][j] or not graph.has_edge(graph.X(i),graph.Y(j)):continue
            for partial in trace((i,j)):
                edges=sorted(partial+[(graph.X(i),graph.Y(j))],key=lambda e:graph.coords[e[0]])
                path=[graph.X(0)]
                for a,b in edges:
                    if path[-1]!=a:break
                    path.append(b)
                else:
                    key=tuple(path)
                    if validate_path(graph,path,True) and key not in unique:
                        if len(out)==max_solutions:
                            graph._m_truncated=True;return out
                        out.append(path);unique.add(key)
            if visits>work_limit:return out
    return out

def print_table(M):
    """Print a labeled M table."""
    print('      '+''.join(f'{j:>4}' for j in range(len(M))))
    for i,row in enumerate(M): print(f'{i:>4}  '+''.join(f'{value:>4}' for value in row))

def print_backtrack(graph,paths):
    """Print each recovered graph path edge by edge."""
    lines=[]
    for number,path in enumerate(paths,1):
        lines.append(f'Path {number}:')
        for a,b in zip(path,path[1:]): lines.append(f'  {graph.names[a]} -> {graph.names[b]} ({", ".join(graph.edge_labels(a,b))})')
    if not paths: lines.append('No feasible path found.')
    print('\n'.join(lines)); return lines

def path_to_sequences(graph,path,max_sequences=100):
    """Bounded Cartesian product of exact edge labels, with explicit metadata."""
    from itertools import product,islice
    if type(max_sequences) is not int or max_sequences<=0:raise ValueError('max_sequences must be positive')
    if not isinstance(path,(list,tuple)) or any(type(n) is not int or not 0<=n<len(graph.nodes) for n in path):raise ValueError('invalid path node')
    if not validate_path(graph,path): return []
    choices=[graph.edge_labels(a,b) for a,b in zip(path,path[1:])]
    strings=[''.join(parts) for parts in islice(product(*choices),max_sequences+1)]
    if len(strings)>max_sequences:graph._sequence_truncated=True
    return strings[:max_sequences]

def solve_clean(spectrum,delta=0.5,max_paths=100,max_candidates=1000,work_limit=100000):
    if type(max_candidates) is not int or max_candidates<=0:raise ValueError('max_candidates must be positive')
    graph=build_graph(spectrum,delta);graph._sequence_truncated=False
    M,steps=compute_M(graph);paths=backtrack_M(graph,M,max_paths,work_limit)
    seqs=set()
    for path in paths:
        seqs.update(path_to_sequences(graph,path,max_candidates))
        if len(seqs)>max_candidates:
            graph._sequence_truncated=True;break
    sequences=sorted(seqs)[:max_candidates]
    return {'M':M,'paths':paths,'sequences':sequences,'steps':steps,'graph':graph,
            'truncated':graph._m_truncated or graph._sequence_truncated,
            'path_truncated':graph._m_truncated,'candidate_truncated':graph._sequence_truncated}
