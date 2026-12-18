"""Print the small worked ACD graph and clean reconstruction."""
from .simulator import simulate_spectrum
from .graph import build_graph,print_graph
from .dp_core import solve_clean,print_table,print_backtrack

def main():
    spectrum={'W':307.0732,'peaks':[72.0371,175.0463],'truth':'ACD'}
    graph=build_graph(spectrum,delta=0.1)
    print('NC-spectrum graph:'); print_graph(graph)
    result=solve_clean(spectrum,delta=0.1)
    print('\nM table:'); print_table(result['M'])
    print('\nBacktracking:'); print_backtrack(graph,result['paths'])
    print('\nSequences:',', '.join(result['sequences']))

if __name__=='__main__': main()
