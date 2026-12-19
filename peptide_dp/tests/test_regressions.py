"""Regression and independent exhaustive verification of the final algorithms."""
import itertools,json,random,unittest
from pathlib import Path
from peptide_dp.masses import *
from peptide_dp.simulator import simulate_spectrum
from peptide_dp.graph import build_graph
from peptide_dp.dp_core import *
from peptide_dp.dp_scored import *
from peptide_dp.brute_force import FakeGraph,brute_paths
from peptide_dp.real_data import convert_spectrum,parse_mgf
from peptide_dp.ml.features import extract_features

class RegressionTests(unittest.TestCase):
    def test_partial_dataset_rejected(self):
        import tempfile,gzip
        from peptide_dp.ml.dataset import load_rows
        with tempfile.TemporaryDirectory() as directory:
            data=Path(directory)/'rows.gz';metadata=Path(directory)/'metadata.json'
            with gzip.open(data,'wt',encoding='utf-8') as stream:stream.write(json.dumps({'group':'ACD','split':'train'})+'\n')
            metadata.write_text(json.dumps({'spectra':2,'counts':{'train':2,'validation':0,'test':0},'peptide_groups':1}))
            with self.assertRaisesRegex(ValueError,'manifest'):load_rows(data,metadata)
    def test_original_assertions(self):
        from peptide_dp.tests.test_project import run
        run()
    def test_exact_labels(self):
        for s in ('AA','AAA','ACD','GGGG','IL','PEP'):
            self.assertIn(s,labels_for_mass(sequence_mass(s),.1))
    def test_all_short_labels_independent(self):
        for parts in itertools.product('AGILCP',repeat=3):
            s=''.join(parts);self.assertIn(s,labels_for_mass(sequence_mass(s),.01))
    def test_tolerance(self):
        m=AMINO_MASSES['A']
        self.assertIn('A',labels_for_mass(m+.05,.1))
        self.assertNotIn('A',labels_for_mass(m+.05001,.1))
        self.assertNotIn('I',labels_for_mass(113.149,.1))
        for m in (113.149,289.07324,200.,399.9):
            for s in labels_for_mass(m,.1):self.assertLessEqual(abs(sequence_mass(s)-m),.05+EPSILON)
    def test_il(self):
        self.assertEqual(AMINO_MASSES['I'],AMINO_MASSES['L'])
        self.assertTrue({'I','L'}<=set(labels_for_mass(AMINO_MASSES['I'],.01)))
    def test_simulator_orientations(self):
        for model in ('approximate','physical'):
            for orientation in ('prefix','suffix','alternating'):
                x=simulate_spectrum('ACD',orientation=orientation,mass_model=model)
                self.assertIn('ACD',solve_clean(x,.01)['sequences'])
    def test_manual_physical(self):
        x=simulate_spectrum('ACD',mass_model='physical')
        self.assertAlmostEqual(x['W'],289.07324+WATER,places=5)
        self.assertAlmostEqual(x['peaks'][0],AMINO_MASSES['A']+PROTON,places=5)
        g=build_graph(x,.01)
        self.assertAlmostEqual(g.terminal_mass,289.07324,places=5)
    def test_random_missing(self):
        a=simulate_spectrum('PEPTIDE',missing_count=2,seed=42)
        self.assertEqual(a,simulate_spectrum('PEPTIDE',missing_count=2,seed=42))
        self.assertEqual(len(a['simulation']['missing_positions']),2)
    def test_single_and_empty(self):
        self.assertIn('A',solve_clean(simulate_spectrum('A'),.01)['sequences'])
        self.assertIn('A',solve_scored(simulate_spectrum('A'),.01)['sequences'])
        self.assertEqual(solve_scored({'W':1000.,'peaks':[]})['sequences'],[])
    def test_invalid(self):
        for x in ({},{'W':float('nan'),'peaks':[]},{'W':100,'peaks':[-1]}, {'W':100,'peaks':[90]}, {'W':100,'peaks':[30],'intensities':[]}):
            with self.assertRaises(ValueError):build_graph(x)
        for d in (0,-1,float('nan'),3):
            with self.assertRaises(ValueError):build_graph(simulate_spectrum('ACD'),d)
    def test_duplicate_pair_identity(self):
        g=build_graph({'W':435.10424,'peaks':[115.04293,115.04293,218.05212]},.5)
        for i in range(1,g.k+1):self.assertEqual(g.nodes[g.X(i)][2],g.nodes[g.Y(i)][2])
        M,_=compute_M(g);self.assertEqual(set(map(tuple,backtrack_M(g,M,10000))),brute_paths(g))
        r=solve_scored({'W':435.10424,'peaks':[115.04293,115.04293,218.05212]},.5)
        self.assertTrue(validate_path(r['graph'],r['path']))
    def test_returned_metadata(self):
        r=solve_clean(simulate_spectrum('ACD'),.1)
        self.assertEqual(r['paths'],backtrack_M(r['graph'],r['M']))
    def test_path_validation(self):
        g=build_graph(simulate_spectrum('ACD'),.1)
        self.assertFalse(validate_path(g,[g.Y(0),g.X(0)]))
        self.assertEqual(path_to_sequences(g,[]),[])
        with self.assertRaises(ValueError):path_to_sequences(g,[-1])
    def test_truncation(self):
        r=solve_scored(simulate_spectrum('ILILIL',missing_count=1,seed=3),.1,max_candidates=1)
        self.assertLessEqual(len(r['sequences']),1);self.assertTrue(r['truncated'])
        r=solve_clean(simulate_spectrum('ACD'),.1,work_limit=1)
        self.assertTrue(r['path_truncated'])
    def test_scores(self):
        x=simulate_spectrum('ACD')
        r=solve_scored(x,.1,lambda g,a,b:-2.)
        self.assertTrue(validate_path(r['graph'],r['path']));self.assertLess(r['score'],0)
        with self.assertRaises(ValueError):solve_scored(x,.1,lambda g,a,b:float('nan'))
    def test_scored_topk_is_bounded_and_keeps_baseline(self):
        from peptide_dp.dp_scored_topk import solve_scored_topk
        x=simulate_spectrum('PEPTIDE',noise_peaks=3,seed=45,mass_model='physical')
        baseline=solve_scored(x,.1)
        single=solve_scored_topk(x,.1,max_paths=1)
        self.assertEqual(single['path'],baseline['path'])
        self.assertEqual(single['sequences'],baseline['sequences'])
        many=solve_scored_topk(x,.1,max_paths=4,max_candidates=20)
        self.assertLessEqual(len(many['paths']),4)
        self.assertLessEqual(len(many['sequences']),20)
        self.assertTrue(all(validate_path(many['graph'],path) for path in many['paths']))
        self.assertIn('experimental',many['score_name'])
        with self.assertRaises(ValueError):solve_scored_topk(x,.1,max_paths=0)
        small=simulate_spectrum('ACD',noise_peaks=1,seed=2)
        bounded=solve_scored_topk(small,.1,max_paths=3)
        graph=bounded['graph'];edges=graph.edges();scores=[]
        def visit(node,used,total):
            if node==graph.Y(0):
                scores.append(total);return
            for a,b in edges:
                if a!=node:continue
                peak=graph.nodes[b][2]
                if peak is not None and peak in used:continue
                visit(b,used|({peak} if peak is not None else set()),
                      total+default_score(graph,a,b))
        visit(graph.X(0),set(),0.0)
        self.assertEqual(bounded['path_scores'],sorted(scores,reverse=True)[:3])
    def test_real_pilot_model_is_separate_and_marked_in_sample(self):
        from peptide_dp.ml.inference import predict_real_pilot_score
        real=json.loads((Path(__file__).parents[1]/'data'/'demo_real.json').read_text())
        result=solve_scored(real,.1)
        estimate=predict_real_pilot_score(real,result,.1)
        self.assertTrue(estimate['available'])
        self.assertTrue(estimate['in_sample'])
        self.assertTrue(0<=estimate['score']<=1)
        synthetic=simulate_spectrum('PEPTIDE',mass_model='physical')
        self.assertFalse(predict_real_pilot_score(synthetic,solve_scored(synthetic,.1))['available'])
    def test_no_truth_leak(self):
        x=simulate_spectrum('PEPTIDE',noise_peaks=3,seed=4,mass_model='physical');a=solve_scored(x,.1)
        features=extract_features(x,a);x.pop('truth');x.pop('simulation');b=solve_scored(x,.1)
        self.assertEqual(a['sequences'],b['sequences']);self.assertEqual(features,extract_features(x,b))
    def test_mgf_conversion(self):
        neutral=sequence_mass('ACD')+WATER
        record={'CHARGE':'2+','PEPMASS':str(neutral/2+PROTON),'peaks':[AMINO_MASSES['A']+PROTON,AMINO_MASSES['D']+WATER+PROTON],'intensities':[1.,1.], 'SEQ':'WRONG'}
        x=convert_spectrum(record);self.assertAlmostEqual(x['W'],neutral)
        g=build_graph(x,.01)
        self.assertTrue(any(abs(c-(AMINO_MASSES['A']+AMINO_MASSES['C']))<1e-7 for c in g.coords))
        record['SEQ']='OTHER';self.assertEqual(x,convert_spectrum(record))
    def test_scored_bruteforce(self):
        rng=random.Random(101)
        for case in range(1000):
            k=rng.randint(0,5);g=FakeGraph(k,[])
            g.edges_set={(a,b) for a in range(2*k+2) for b in range(a+1,2*k+2) if (g.nodes[a][2] is None or g.nodes[a][2]!=g.nodes[b][2]) and rng.random()<.25}
            weights={e:rng.choice([-2.,-.5,0.,1.,3.]) for e in g.edges_set};fn=lambda g,a,b:weights[(a,b)]
            edges=g.edges();expected=[float('-inf')]
            def visit(n,used,total):
                if n==g.Y(0):expected[0]=max(expected[0],total);return
                for a,b in edges:
                    if a!=n:continue
                    pid=g.nodes[b][2]
                    if pid is not None and pid in used:continue
                    visit(b,used|({pid} if pid is not None else set()),total+weights[(a,b)])
            visit(g.X(0),set(),0);Q,parent,_=compute_Q(g,fn);score,path=backtrack_Q(g,Q,parent,fn)
            if expected[0]==float('-inf'):self.assertEqual(path,[])
            else:self.assertAlmostEqual(score,expected[0]);self.assertTrue(validate_path(g,path))
    def test_random_spectra_bruteforce(self):
        rng=random.Random(22)
        for i in range(100):
            peptide=''.join(rng.choice('ACDEGK') for _ in range(rng.randint(2,5)))
            x=simulate_spectrum(peptide,noise_peaks=i%2,seed=i);g=build_graph(x,.1);M,_=compute_M(g)
            self.assertEqual(set(map(tuple,backtrack_M(g,M,10000))),brute_paths(g))
    def test_model_export_and_scope(self):
        from peptide_dp.ml.inference import predict_confidence
        x=simulate_spectrum('ACD');r=solve_scored(x,.1)
        self.assertFalse(predict_confidence(x,r)['available'])
        x=simulate_spectrum('ACD',mass_model='physical');r=solve_scored(x,.1)
        self.assertFalse(predict_confidence(x,r)['available'])  # length 3 is outside training scope
        x=simulate_spectrum('PEPTIDE',mass_model='physical');r=solve_scored(x,.1)
        missing=predict_confidence(x,r,model_path='does-not-exist.json');self.assertFalse(missing['available'])
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            invalid=Path(directory)/'model.json';invalid.write_text('{}')
            self.assertFalse(predict_confidence(x,r,model_path=invalid)['available'])
        if (Path(__file__).parents[1]/'ml'/'confidence_model.json').exists():
            p=predict_confidence(x,r);self.assertTrue(p['available']);self.assertTrue(0<=p['confidence']<=1)

if __name__=='__main__':unittest.main()
