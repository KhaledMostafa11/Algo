"""Command line entry point: python -m peptide_dp.main --file data/clean.json"""
import argparse,json
from pathlib import Path
from .dp_core import solve_clean
from .dp_scored import solve_scored

def main():
    parser=argparse.ArgumentParser(description='De novo peptide sequencing demo')
    parser.add_argument('--confidence',action='store_true'); parser.add_argument('--file',default='peptide_dp/data/clean.json'); parser.add_argument('--delta',type=float,default=0.5); parser.add_argument('--algo',choices=['clean','scored'],default='clean'); parser.add_argument('--gui',action='store_true')
    args=parser.parse_args()
    if args.gui:
        from .gui import run_gui
        return run_gui()
    data=json.loads(Path(args.file).read_text(encoding='utf-8')); result=(solve_clean if args.algo=='clean' else solve_scored)(data,args.delta)
    if args.confidence and args.algo=='scored':
        from .ml.inference import predict_confidence
        print('ML:',predict_confidence(data,result,args.delta))
    print('Truncated:',result['truncated'])
    table=result.get('M',result.get('Q')); print('DP table:'); print('\n'.join(' '.join(f'{x:g}' for x in row) for row in table)); print('\nSteps:'); print('\n'.join(result['steps'])); print('\nSequences:',', '.join(result['sequences']) or '(none found)')
if __name__=='__main__': main()
