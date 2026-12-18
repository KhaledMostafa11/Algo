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

def backtrack_M(graph,M,max_solutions=100):
    """Backtrack from compatible table states and terminal cross edges."""
    if not isinstance(max_solutions,int) or max_solutions<=0: raise ValueError('max_solutions must be a positive integer')
    out=[]; parents=getattr(graph,'_m_parents',{})
    def trace(cell,seen=frozenset()):
        if cell==(0,0): return [[]]
        if cell in seen: return []
        paths=[]
        for previous,a,b in parents.get(cell,[]):
            for prefix in trace(previous,seen|{cell}): paths.append(prefix+[(a,b)])
        return paths
    for i in range(graph.k+1):
        for j in range(graph.k+1):
            if not M[i][j] or not graph.has_edge(graph.X(i),graph.Y(j)): continue
            cross=(graph.X(i),graph.Y(j))
            for partial in trace((i,j)):
                edges=partial+[cross]; edges.sort(key=lambda e:graph.coords[e[0]])
                path=[graph.X(0)]; valid=True
                for a,b in edges:
                    if path[-1]!=a: valid=False; break
                    path.append(b)
                if not valid or path[-1]!=graph.Y(0): continue
                used=[graph.nodes[node][2] for node in path if graph.nodes[node][2] is not None]
                if len(used)!=graph.k or len(set(used))!=graph.k: continue
                if path not in out: out.append(path)
                if len(out)>=max_solutions: return out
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

def path_to_sequences(graph,path):
    if not isinstance(path,(list,tuple)) or any(not isinstance(node,int) or node<0 or node>=len(graph.nodes) for node in path): raise ValueError('path must be a list of valid graph node indices')
    sequences=['']
    for a,b in zip(path,path[1:]):
        labels=graph.edge_labels(a,b)
        if not labels: return []
        sequences=[prefix+label for prefix in sequences for label in labels][:100]
    return sequences

def solve_clean(spectrum,delta=0.5):
    graph=build_graph(spectrum,delta); M,steps=compute_M(graph); paths=backtrack_M(graph,M)
    seqs=sorted({seq for path in paths for seq in path_to_sequences(graph,path)})
    return {'M':M,'paths':paths,'sequences':seqs,'steps':steps,'graph':build_graph(spectrum,delta)}
