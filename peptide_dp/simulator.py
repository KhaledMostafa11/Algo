"""Create small reproducible spectra for demonstrations."""
import random
from .masses import AMINO_MASSES

def simulate_spectrum(peptide, missing_ions=(), noise_peaks=0, seed=None):
    if not peptide or any(a not in AMINO_MASSES for a in peptide): raise ValueError('peptide must contain standard amino-acid letters')
    if not isinstance(noise_peaks,int) or noise_peaks < 0: raise ValueError('noise_peaks must be a nonnegative integer')
    if any(not isinstance(i,int) or i<1 or i>=len(peptide) for i in missing_ions): raise ValueError('missing_ions must contain cleavage positions from 1 through peptide length minus 1')
    residues=[AMINO_MASSES[aa] for aa in peptide]; total=sum(residues); W=total+18.0
    peaks=[]
    for cut in range(1,len(peptide)):
        if cut in missing_ions: continue
        prefix_mass=sum(residues[:cut]); suffix_mass=sum(residues[cut:])
        # These +1 and terminal offsets follow the paper's approximate NC coordinates.
        peaks.append(round(prefix_mass+1.0,4))
        if cut%2==0: peaks.append(round(W-suffix_mass,4))
    rng=random.Random(seed)
    for _ in range(noise_peaks): peaks.append(round(rng.uniform(30,max(31,W-20)),4))
    peaks.sort()
    return {'W':round(W,4),'peaks':peaks,'intensities':[1.0]*len(peaks),'truth':peptide}
