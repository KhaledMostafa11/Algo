"""Run module imports, unit asserts, path stress tests, and every JSON case."""
from importlib import import_module
MODULES=('masses','simulator','graph','dp_core','dp_scored','gui','main','experiments','brute_force','example')
def check_imports():
    for name in MODULES: import_module(f'.{name}',package='peptide_dp')
    print(f'Imports: PASS ({len(MODULES)} modules)')
from .tests.test_project import run as run_tests
from .experiments import run_smoke
from .brute_force import stress_test
if __name__=='__main__':
    import unittest
    check_imports();run_tests()
    suite=unittest.defaultTestLoader.discover(str(__import__('pathlib').Path(__file__).parent/'tests'))
    if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():raise SystemExit(1)
    print('Unit checks: PASS')
    if not stress_test(): raise SystemExit('Brute-force comparison: FAIL')
    cases=run_smoke()
    if not all(row['test_passed'] for row in cases): raise SystemExit('Integration cases: FAIL')
    print('Integration cases: PASS')
