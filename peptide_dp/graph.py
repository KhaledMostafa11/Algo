"""NC-spectrum graph using the ordered x_0..x_k,y_k..y_0 convention."""
from math import isfinite
from .masses import build_mass_array, labels_for_mass

class SpectrumGraph:
    """Directed acyclic spectrum graph with nodes in paper order."""
    def __init__(self,W,peaks,delta=0.5,h=400.0,intensities=None):
        self.W=float(W); self.k=len(peaks); self.delta=float(delta); self.h=float(h)
        self.mass_array=build_mass_array(h,delta)
        # Sort all observed prefix/suffix interpretations together. Names x_i and y_j
        # describe sorted positions, while peak_id retains the original peak source.
        raw=[(0.0,None,None),(W-18.0,None,None)]
        for peak_id,mass in enumerate(peaks):
            raw.extend([(mass-1.0,peak_id,self._intensity(intensities,peak_id)),
                        (W-mass,peak_id,self._intensity(intensities,peak_id))])
        raw.sort(key=lambda item:item[0])
        if raw[0][1] is not None or raw[-1][1] is not None:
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
        mass=self.coords[b]-self.coords[a]
        if mass>=self.h or mass<=0: return []
        idx=round(mass/self.delta)
        if idx>=len(self.mass_array) or not self.mass_array[idx]: return []
        return labels_for_mass(mass,self.delta,self.h)
    def edges(self): return [(a,b) for a in range(len(self.nodes)) for b in range(a+1,len(self.nodes)) if self.has_edge(a,b)]

def build_graph(spectrum,delta=0.5,h=400.0):
    if not isinstance(spectrum,dict) or 'W' not in spectrum or 'peaks' not in spectrum: raise ValueError('spectrum must contain W and peaks')
    try: W=float(spectrum['W']); peaks=[float(x) for x in spectrum['peaks']]
    except (TypeError,ValueError): raise ValueError('W and peak masses must be numbers') from None
    if not isfinite(W) or W<=0: raise ValueError('W must be a finite positive mass')
    if not peaks: raise ValueError('peaks must not be empty')
    if any(not isfinite(w) or w<0 for w in peaks): raise ValueError('peak masses must be finite and nonnegative')
    if any(w>W for w in peaks): raise ValueError('peak masses must not exceed W')
    if not isfinite(delta) or delta<=0: raise ValueError('delta must be finite and positive')
    if h<=0: raise ValueError('h must be positive')
    intensities=spectrum.get('intensities')
    if intensities is not None:
        try: intensities=[float(value) for value in intensities]
        except (TypeError,ValueError): raise ValueError('intensities must be numeric') from None
        if len(intensities)!=len(peaks): raise ValueError('intensities must match the number of peaks')
        if any(not isfinite(value) or value<0 for value in intensities): raise ValueError('intensities must be finite and nonnegative')
    return SpectrumGraph(W,peaks,delta,h,intensities)

def print_graph(graph):
    for index,(coord,name,peak_id,_) in enumerate(graph.nodes): print(f'{name:>3} [{index:2}] {coord:9.3f} Da')
    for a,b in graph.edges(): print(f'{graph.names[a]} -> {graph.names[b]}: {", ".join(graph.edge_labels(a,b))}')
