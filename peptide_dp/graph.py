"""NC-spectrum graph using the ordered x_0..x_k,y_k..y_0 convention."""
from math import isfinite
from .masses import labels_for_mass, validate_resolution, PROTON, WATER

class SpectrumGraph:
    """Directed acyclic spectrum graph with nodes in paper order."""
    def __init__(self,W,peaks,delta=0.5,h=400.0,intensities=None,mass_model='approximate'):
        self.W=float(W); self.k=len(peaks); self.delta=float(delta); self.h=float(h)
        validate_resolution(h,delta)
        self._edge_cache={}
        if mass_model not in ('approximate','physical'):raise ValueError('unknown mass_model')
        self.mass_model=mass_model
        self.terminal_mass=W-(WATER if mass_model=='physical' else 18.0)
        # Sort all observed prefix/suffix interpretations together. Names x_i and y_j
        # describe sorted positions, while peak_id retains the original peak source.
        pairs=[]
        for peak_id,mass in enumerate(peaks):
            coordinates=(mass-PROTON,W+PROTON-mass) if mass_model=='physical' else (mass-1.0,W-mass)
            a,b=sorted(coordinates)
            pairs.append((a,b,peak_id,self._intensity(intensities,peak_id)))
        pairs.sort(key=lambda p:(p[0],p[2]))
        # Reverse the same pair order on the high side, including coordinate ties.
        raw=[(0.0,None,None)]+[(a,pid,intensity) for a,b,pid,intensity in pairs]
        raw += [(b,pid,intensity) for a,b,pid,intensity in reversed(pairs)]+[(self.terminal_mass,None,None)]
        if any(a<0 or b>self.terminal_mass for a,b,_,_ in pairs):
            raise ValueError('peak coordinates fall outside the peptide boundary nodes')
        ordered=[]
        for index,(coord,peak_id,intensity) in enumerate(raw):
            name=f'x{index}' if index<=self.k else f'y{2*self.k+1-index}'
            ordered.append((coord,name,peak_id,intensity))
        self.nodes=ordered; self.coords=[node[0] for node in ordered]; self.names=[node[1] for node in ordered]
        self.lookup={name:i for i,(_,name,_,_) in enumerate(ordered)}
        if any(self.coords[i]>self.coords[i+1] for i in range(len(self.coords)-1)):
            raise ValueError('node coordinates are inconsistent; check W and the peak masses')
    @staticmethod
    def _intensity(intensities,index): return intensities[index] if intensities is not None and index<len(intensities) else 1.0
    def X(self,i): return self.lookup[f'x{i}']
    def Y(self,j): return self.lookup[f'y{j}']
    def has_edge(self,a,b): return bool(self.edge_labels(a,b))
    def edge_labels(self,a,b):
        if not (0<=a<b<len(self.nodes)): return []
        source=self.nodes[a][2]; target=self.nodes[b][2]
        if source is not None and source==target: return []
        if (a,b) in self._edge_cache: return list(self._edge_cache[(a,b)])
        mass=self.coords[b]-self.coords[a]
        if mass>=self.h or mass<=0: return []
        labels=tuple(labels_for_mass(mass,self.delta,self.h))
        self._edge_cache[(a,b)]=labels
        return list(labels)
    def edges(self): return [(a,b) for a in range(len(self.nodes)) for b in range(a+1,len(self.nodes)) if self.has_edge(a,b)]

def build_graph(spectrum,delta=0.5,h=400.0):
    if not isinstance(spectrum,dict) or 'W' not in spectrum or 'peaks' not in spectrum: raise ValueError('spectrum must contain W and peaks')
    if not isinstance(spectrum['peaks'],(list,tuple)):raise ValueError('peaks must be a list or tuple')
    validate_resolution(h,delta)
    try: W=float(spectrum['W']); peaks=[float(x) for x in spectrum['peaks']]
    except (TypeError,ValueError): raise ValueError('W and peak masses must be numbers') from None
    if not isfinite(W) or W<=18: raise ValueError('W must be finite and greater than 18 Da')
    if any(not isfinite(w) or w<0 for w in peaks): raise ValueError('peak masses must be finite and nonnegative')
    if any(w>W for w in peaks): raise ValueError('peak masses must not exceed W')
    if not isfinite(delta) or delta<=0: raise ValueError('delta must be finite and positive')
    validate_resolution(h,delta)
    intensities=spectrum.get('intensities')
    if intensities is not None:
        try: intensities=[float(value) for value in intensities]
        except (TypeError,ValueError): raise ValueError('intensities must be numeric') from None
        if len(intensities)!=len(peaks): raise ValueError('intensities must match the number of peaks')
        if any(not isfinite(value) or value<0 for value in intensities): raise ValueError('intensities must be finite and nonnegative')
    return SpectrumGraph(W,peaks,delta,h,intensities,spectrum.get('mass_model','approximate'))

def print_graph(graph):
    for index,(coord,name,peak_id,_) in enumerate(graph.nodes): print(f'{name:>3} [{index:2}] {coord:9.3f} Da')
    for a,b in graph.edges(): print(f'{graph.names[a]} -> {graph.names[b]}: {", ".join(graph.edge_labels(a,b))}')
