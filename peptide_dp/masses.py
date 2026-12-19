"""Exact residue-sum matching. delta is a full bin width; tolerance is delta/2.

Every ordered residue string within the bounded edge mass is indexed. No
per-residue rounding or hidden label truncation is used (about 30k strings).
"""
from bisect import bisect_left, bisect_right
from functools import lru_cache
from math import isfinite, ceil

AMINO_MASSES = {'G':57.02146,'A':71.03711,'S':87.03203,'P':97.05276,'V':99.06841,'T':101.04768,'C':103.00919,'I':113.08406,'L':113.08406,'N':114.04293,'D':115.02694,'Q':128.05858,'K':128.09496,'E':129.04259,'M':131.04049,'H':137.05891,'F':147.06841,'R':156.10111,'Y':163.06333,'W':186.07931}
EPSILON=1e-8
PROTON=1.007276466621
WATER=18.010564684

def validate_resolution(h,delta):
    if not isinstance(h,(int,float)) or not isinstance(delta,(int,float)) or not isfinite(h) or not isfinite(delta) or not 0<h<=400 or not 0<delta<=2:
        raise ValueError('h must be in (0,400] Da and delta in (0,2] Da')

def sequence_mass(sequence):
    """Unmodified monoisotopic residue mass, without terminal water."""
    return sum(AMINO_MASSES[a] for a in sequence)

def normalize_il(sequence):
    return sequence.replace('I','L')

@lru_cache(maxsize=8)
def _catalogue(ceiling):
    """Enumerate every ordered bounded label, preserving I/L alternatives."""
    labels=[]
    def extend(prefix,mass):
        for aa,residue in AMINO_MASSES.items():
            total=mass+residue
            if total<=ceiling+EPSILON:
                sequence=prefix+aa
                labels.append((total,sequence)); extend(sequence,total)
    extend('',0.0); labels.sort()
    return tuple(m for m,_ in labels),tuple(s for _,s in labels)

@lru_cache(maxsize=65536)
def _labels(m,delta,h):
    masses,strings=_catalogue(ceil(h+delta/2))
    lo=bisect_left(masses,m-delta/2-EPSILON)
    hi=bisect_right(masses,m+delta/2+EPSILON)
    return tuple(sorted(strings[lo:hi],key=lambda s:(len(s),s)))

def labels_for_mass(m,delta=0.5,h=400.0):
    """All labels with abs(exact residue sum - m) <= delta/2, inclusive."""
    validate_resolution(h,delta)
    if not isfinite(m) or m<0: raise ValueError('mass must be finite and nonnegative')
    return list(_labels(float(m),float(delta),float(h))) if m<=h else []

def build_mass_array(h=400.0,delta=0.5):
    """Exact reachability at bin centers, avoiding accumulated rounding."""
    validate_resolution(h,delta)
    return [True]+[bool(labels_for_mass(i*delta,delta,h)) for i in range(1,int(h/delta)+1)]
