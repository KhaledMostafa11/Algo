"""Reproducible teaching spectra in the approximate NC coordinate model.

One observation per cleavage avoids counting complementary observations twice.
These mathematical spectra are not simulated instrument acquisitions.
"""
import random
from .masses import AMINO_MASSES,sequence_mass,PROTON,WATER

def simulate_spectrum(peptide,missing_ions=(),noise_peaks=0,seed=None,
                      missing_count=0,measurement_error=0.0,orientation='alternating',mass_model='approximate'):
    if not isinstance(peptide,str) or not peptide or any(a not in AMINO_MASSES for a in peptide):
        raise ValueError('peptide must contain standard uppercase amino-acid letters')
    if type(noise_peaks) is not int or noise_peaks<0: raise ValueError('noise_peaks must be a nonnegative integer')
    if type(missing_count) is not int or not 0<=missing_count<len(peptide): raise ValueError('invalid missing_count')
    missing=set(missing_ions)
    if any(type(i) is not int or not 1<=i<len(peptide) for i in missing): raise ValueError('invalid cleavage position')
    if not isinstance(measurement_error,(int,float)) or not 0<=measurement_error<=0.1: raise ValueError('measurement_error must be in [0,0.1] Da')
    if orientation not in ('alternating','prefix','suffix'): raise ValueError('unknown fragment orientation')
    if mass_model not in ('approximate','physical'):raise ValueError('unknown mass_model')
    rng=random.Random(seed);missing.update(rng.sample(range(1,len(peptide)),missing_count))
    W=sequence_mass(peptide)+(WATER if mass_model=='physical' else 18.0); observations=[]
    for cut in range(1,len(peptide)):
        if cut in missing: continue
        prefix=sequence_mass(peptide[:cut])
        suffix=orientation=='suffix' or (orientation=='alternating' and cut%2==0)
        if mass_model=='physical':mass=W-prefix+PROTON if suffix else prefix+PROTON
        else:mass=W-prefix if suffix else prefix+1.0
        observations.append((round(mass+rng.uniform(-measurement_error,measurement_error),6),'fragment',cut))
    for _ in range(noise_peaks): observations.append((round(rng.uniform(20,max(21,W-20)),6),'noise',None))
    observations.sort()
    return {'W':round(W,6),'mass_model':mass_model,'peaks':[x[0] for x in observations],
            'intensities':[1.0]*len(observations),'truth':peptide,
            'simulation':{'seed':seed,'missing_positions':sorted(missing),'noise_peaks':noise_peaks,
                          'measurement_error':measurement_error,'orientation':orientation,
                          'peak_provenance':[x[1] for x in observations]}}
