"""Independent exhaustive path checker for tiny generated DAGs."""
import random
from .dp_core import backtrack_M,compute_M

class FakeGraph:
    def __init__(self,k,edges):
        self.k=k; self.edges_set=set(edges); self.coords=list(range(2*k+2)); self.names=[f'x{i}' for i in range(k+1)]+[f'y{i}' for i in range(k,-1,-1)]
        self.nodes=[(i,self.names[i],self._peak(i),1.0) for i in range(2*k+2)]
    def X(self,i): return i
    def Y(self,j): return 2*self.k+1-j
    def has_edge(self,a,b): return (a,b) in self.edges_set
    def edge_labels(self,a,b): return ['A'] if self.has_edge(a,b) else []
    def edges(self): return sorted(self.edges_set)
    def _peak(self,node):
        if node==0 or node==2*self.k+1: return None
        return node-1 if node<=self.k else 2*self.k-node

def brute_paths(graph):
    found=[]; end=graph.Y(0)
    def visit(node,path,chosen):
        if node==end:
            if len(chosen)==graph.k: found.append(tuple(path))
            return
        for a,b in graph.edges():
            if a!=node: continue
            peak=graph.nodes[b][2]
            if peak is not None and peak in chosen: continue
            visit(b,path+[b],chosen|({peak} if peak is not None else set()))
    visit(graph.X(0),[graph.X(0)],set()); return set(found)

def stress_test(cases=200,seed=252):
    rng=random.Random(seed)
    for case in range(cases):
        k=rng.randint(1,6); edges=[]
        for a in range(2*k+2):
            for b in range(a+1,2*k+2):
                if rng.random()<0.25: edges.append((a,b))
        graph=FakeGraph(k,edges); expected=brute_paths(graph); table,_=compute_M(graph); actual=set(map(tuple,backtrack_M(graph,table,max_solutions=10000)))
        if actual!=expected: print(f'MISMATCH case={case}, k={k}, expected={len(expected)}, actual={len(actual)}'); return False
    print(f'Brute-force comparison passed: {cases} random DAGs (seed={seed}).'); return True

if __name__=='__main__': stress_test()
