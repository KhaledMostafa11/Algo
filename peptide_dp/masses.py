"""Residue masses and mass-lattice helpers (monoisotopic residue masses)."""
from functools import lru_cache
from math import isfinite
# Standard monoisotopic residue masses (residue, not free amino-acid, masses;
# values follow the commonly used Unimod/ExPASy mass tables).
AMINO_MASSES = {'G':57.02146,'A':71.03711,'S':87.03203,'P':97.05276,'V':99.06841,'T':101.04768,'C':103.00919,'I':113.08406,'L':113.08406,'N':114.04293,'D':115.02694,'Q':128.05858,'K':128.09496,'E':129.04259,'M':131.04049,'H':137.05891,'F':147.06841,'R':156.10111,'Y':163.06333,'W':186.07931}

def build_mass_array(h=400.0, delta=0.5):
    """Return reachable mass bins using the paper's low-to-high recurrence."""
    if not isfinite(h) or not isfinite(delta) or h <= 0 or delta <= 0: raise ValueError('h and delta must be finite and positive')
    size=int(round(h/delta))+1; reachable=[False]*size; reachable[0]=True
    for i in range(1,size):
        mass=i*delta
        reachable[i]=any(abs(mass-r)<=delta/2 or (i-round(r/delta)>=0 and reachable[i-round(r/delta)]) for r in AMINO_MASSES.values())
    return reachable

@lru_cache(maxsize=8)
def _sequence_lattice(h,delta):
    """Build bounded sequence labels once per mass resolution."""
    size=int(round(h/delta))+1; table=[[] for _ in range(size)]; table[0]=['']
    residue_bins=[(aa,round(mass/delta)) for aa,mass in AMINO_MASSES.items()]
    limit=80
    for index in range(1,size):
        mass=index*delta; found=[]
        for aa,residue in AMINO_MASSES.items():
            if abs(mass-residue)<=delta/2: found.append(aa)
        for aa,steps in residue_bins:
            previous=index-steps
            if previous>=0 and table[previous]:
                found.extend(seq+aa for seq in table[previous] if seq)
        table[index]=list(dict.fromkeys(found[:limit]))
    return table

def labels_for_mass(m, delta=0.5, h=400.0):
    """Return residue strings whose total mass falls within half a bin of m.

    Isoleucine and leucine deliberately remain separate strings even though
    their monoisotopic residue masses are identical.
    """
    if not isfinite(m) or not isfinite(delta) or not isfinite(h) or m<0 or delta<=0 or h<=0: raise ValueError('mass must be nonnegative; delta and h must be positive')
    if m>h: return []
    idx=round(m/delta); table=_sequence_lattice(float(h),float(delta))
    return list(table[idx]) if idx<len(table) else []
