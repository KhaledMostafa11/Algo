"""Reproducible parameter sweeps over simulated peptide spectra."""
import csv,random,time,struct,zlib
from pathlib import Path
from .simulator import simulate_spectrum
from .dp_core import solve_clean
from .dp_scored import solve_scored,default_score,short_edge_score,intensity_score
from .masses import AMINO_MASSES

ROOT=Path(__file__).parent; ALPHABET='ACDEFGHIKLMNPQRSTVWY'

def random_peptides(count=50,seed=252):
    rng=random.Random(seed)
    return [''.join(rng.choice(ALPHABET) for _ in range(rng.randint(5,8))) for _ in range(count)]

def _trial(peptide,missing,noise,seed,delta,algo='scored',score_fn=None):
    spectrum=simulate_spectrum(peptide,missing_ions=missing,noise_peaks=noise,seed=seed)
    started=time.perf_counter()
    result=(solve_clean(spectrum,delta) if algo=='clean' else solve_scored(spectrum,delta,score_fn))
    elapsed=time.perf_counter()-started
    return peptide in result['sequences'],elapsed,result

def run_sweeps(count=100,seed=252):
    """Paired synthetic sweeps. Recovery is candidate-set membership, not top-1."""
    from .masses import normalize_il
    from statistics import mean
    peptides=random_peptides(count,seed);rows=[];trials=[]
    def sweep(label,values,make_case):
        for value in values:
            runs=[]
            for index,peptide in enumerate(peptides):
                missing,noise,delta,algo,fn=make_case(value,index)
                spectrum=simulate_spectrum(peptide,missing_count=missing,noise_peaks=noise,seed=seed+index,mass_model='physical')
                started=time.perf_counter();result=solve_clean(spectrum,delta) if algo=='clean' else solve_scored(spectrum,delta,fn)
                elapsed=time.perf_counter()-started;sequences=result['sequences']
                row={'sweep':label,'value':str(value),'peptide':peptide,'algorithm':algo,
                     'strict_recovered':int(peptide in sequences),
                     'il_recovered':int(normalize_il(peptide) in {normalize_il(s) for s in sequences}),
                     'no_candidate':int(not sequences),'candidate_count':len(sequences),
                     'truncated':int(result['truncated']),'runtime_seconds':elapsed}
                runs.append(row);trials.append(row)
            rows.append({'sweep':label,'value':str(value),'n':count,
                         'strict_recovered':sum(r['strict_recovered'] for r in runs),
                         'il_recovered':sum(r['il_recovered'] for r in runs),
                         'candidate_set_recovery_percent':100*mean(r['il_recovered'] for r in runs),
                         'no_candidate':sum(r['no_candidate'] for r in runs),
                         'mean_candidates':mean(r['candidate_count'] for r in runs),
                         'truncated':sum(r['truncated'] for r in runs),
                         'runtime_seconds':sum(r['runtime_seconds'] for r in runs)})
    sweep('delta',[.01,.1,.5,1.],lambda v,i:(0,0,v,'scored',None))
    sweep('noise_peaks',[0,2,4,6],lambda v,i:(0,v,.1,'scored',None))
    sweep('missing_ions',[0,1,2,3],lambda v,i:(v,0,.1,'scored',None))
    funcs={'default':default_score,'short_edge':short_edge_score,'intensity':intensity_score}
    sweep('scoring',list(funcs),lambda v,i:(0,2,.1,'scored',funcs[v]))
    sweep('algorithm_on_2_noise',['clean','scored'],lambda v,i:(0,2,.1,v,None))
    out=ROOT/'results';out.mkdir(exist_ok=True)
    for filename,data in [('parameter_sweeps.csv',rows),('individual_trials.csv',trials)]:
        with (out/filename).open('w',newline='',encoding='utf-8') as stream:
            writer=csv.DictWriter(stream,fieldnames=data[0]);writer.writeheader();writer.writerows(data)
    _write_charts(rows,out)
    lines=['# Corrected parameter sweeps','',f'{count} peptides, seed {seed}; physical singly charged fragments. All recovery is candidate-set membership. No meaningful top-1 order is defined. Missing cleavages are randomly sampled with fixed seeds.','',
           '| Sweep | Setting | Strict / n | I/L / n | Empty | Mean candidates | Truncated | Seconds |',
           '|---|---|---|---|---|---|---|---|']
    for r in rows:lines.append(f"| {r['sweep']} | {r['value']} | {r['strict_recovered']}/{count} | {r['il_recovered']}/{count} | {r['no_candidate']} | {r['mean_candidates']:.2f} | {r['truncated']} | {r['runtime_seconds']:.3f} |")
    (out/'parameter_sweeps.md').write_text('\n'.join(lines)+'\n',encoding='utf-8');return rows

def _write_charts(rows,out):
    """Render bar charts as valid PNG using only Python's standard library."""
    groups={name:[r for r in rows if r['sweep']==name] for name in ('delta','noise_peaks','missing_ions','scoring','algorithm_on_2_noise')}
    for name,group in groups.items():
        _bar_png(out/f'{name}_accuracy.png',[float(r['candidate_set_recovery_percent']) for r in group],[r['value'] for r in group])

def _bar_png(path,values,labels):
    width,height=640,380; pixels=bytearray([255,255,255]*(width*height))
    def pixel(x,y,color):
        if 0<=x<width and 0<=y<height:
            pos=(y*width+x)*3; pixels[pos:pos+3]=bytes(color)
    font={'0':['01110','10001','10011','10101','11001','10001','01110'],'1':['00100','01100','00100','00100','00100','00100','01110'],'2':['01110','10001','00001','00010','00100','01000','11111'],'3':['11110','00001','00001','00110','00001','00001','11110'],'4':['00010','00110','01010','10010','11111','00010','00010'],'5':['11111','10000','10000','11110','00001','00001','11110'],'6':['01110','10000','10000','11110','10001','10001','01110'],'7':['11111','00001','00010','00100','01000','01000','01000'],'8':['01110','10001','10001','01110','10001','10001','01110'],'9':['01110','10001','10001','01111','00001','00001','01110'],'A':['01110','10001','10001','11111','10001','10001','10001'],'B':['11110','10001','10001','11110','10001','10001','11110'],'C':['01111','10000','10000','10000','10000','10000','01111'],'D':['11110','10001','10001','10001','10001','10001','11110'],'E':['11111','10000','10000','11110','10000','10000','11111'],'F':['11111','10000','10000','11110','10000','10000','10000'],'G':['01111','10000','10000','10111','10001','10001','01111'],'H':['10001','10001','10001','11111','10001','10001','10001'],'I':['11111','00100','00100','00100','00100','00100','11111'],'L':['10000','10000','10000','10000','10000','10000','11111'],'N':['10001','11001','10101','10011','10001','10001','10001'],'O':['01110','10001','10001','10001','10001','10001','01110'],'P':['11110','10001','10001','11110','10000','10000','10000'],'R':['11110','10001','10001','11110','10100','10010','10001'],'S':['01111','10000','10000','01110','00001','00001','11110'],'T':['11111','00100','00100','00100','00100','00100','00100'],'U':['10001','10001','10001','10001','10001','10001','01110'],'V':['10001','10001','10001','10001','10001','01010','00100'],'Y':['10001','10001','01010','00100','00100','00100','00100'],'_':['00000','00000','00000','00000','00000','00000','11111'],'-':['00000','00000','00000','11111','00000','00000','00000'],'%':['11001','11010','00100','01000','10110','00110','00000']}
    def text(x,y,value,scale=2):
        for char in str(value).upper():
            if char==' ':
                x+=4*scale; continue
            bitmap=font.get(char, ['00000']*6+['00100'] if char=='.' else font['-'])
            for row,line in enumerate(bitmap):
                for col,bit in enumerate(line):
                    if bit=='1':
                        for dx in range(scale):
                            for dy in range(scale): pixel(x+col*scale+dx,y+row*scale+dy,(35,45,55))
            x+=6*scale
    top,bottom=35,height-62
    for y in range(top,bottom): pixel(58,y,(50,50,50))
    for x in range(58,width-15): pixel(x,bottom,(50,50,50))
    maxval=100; slot=(width-100)/max(1,len(values)); colorset=[(55,126,184),(77,175,74),(255,127,0),(152,78,163)]
    for tick in (0,50,100):
        yy=bottom-int((bottom-top)*tick/100)
        for xx in range(58,width-15): pixel(xx,yy,(225,230,235))
        text(15,yy-5,str(tick))
    for i,value in enumerate(values):
        left=int(62+i*slot+slot*.2); right=int(62+(i+1)*slot-slot*.2); top=int(bottom-(bottom-35)*value/maxval)
        for x in range(left,right):
            for y in range(top,bottom): pixel(x,y,colorset[i%len(colorset)])
        text((left+right)//2-12,top-16,f'{int(value)}%')
        text((left+right)//2-len(str(labels[i]))*6,bottom+10,str(labels[i]))
    text(245,8,'RECOVERY %')
    raw=b''.join(b'\x00'+bytes(pixels[y*width*3:(y+1)*width*3]) for y in range(height))
    def chunk(kind,data): return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))

def run_smoke():
    """Short deterministic demo cases used by run_all_checks."""
    rows=[]
    for filename in ('clean.json','missing.json','noisy.json'):
        from json import loads
        spectrum=loads((ROOT/'data'/filename).read_text(encoding='utf-8'))
        for algo in ('clean','scored'):
            started=time.perf_counter(); result=solve_clean(spectrum,0.1) if algo=='clean' else solve_scored(spectrum,0.1); elapsed=time.perf_counter()-started
            ok=spectrum['truth'] in result['sequences']
            # Clean M is intentionally tested as unable to tolerate the added-noise case.
            expected=not (filename=='noisy.json' and algo=='clean')
            passed=(ok==expected)
            rows.append({'case':filename,'algorithm':algo,'found':'|'.join(result['sequences']),'correct':ok,'expected_recovery':expected,'test_passed':passed,'runtime_seconds':elapsed})
            note=' (expected no recovery on noisy input)' if not expected else ''
            print(f"{filename:12} {algo:6} {'PASS' if passed else 'FAIL'}{note} table={result.get('M',result.get('Q'))} candidates={','.join(result['sequences']) or '-'} correct={ok}")
            print('Backtracking and DP steps:'); print('\n'.join(result['steps']))
    with (ROOT/'results.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    return rows

if __name__=='__main__': run_sweeps()

# Stress test used during development (separate module keeps normal sweeps brief):
# from .brute_force import stress_test
# stress_test(cases=200, seed=252)
