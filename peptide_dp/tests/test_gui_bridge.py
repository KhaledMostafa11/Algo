"""Adapter invariants that protect scientific outputs during GUI editing/replay."""
import json
import unittest
from pathlib import Path
from peptide_dp.gui_bridge import spectrum_from_fields, replay_table, predecessor_lines
from peptide_dp.dp_core import solve_clean
from peptide_dp.dp_scored import solve_scored
from peptide_dp.ml.inference import predict_confidence

DATA = Path(__file__).resolve().parents[1]/'data'


class GuiBridgeTests(unittest.TestCase):
    def fields(self, data, **kw):
        values = dict(W=str(data['W']), peaks=','.join(map(str, data['peaks'])),
                      intensities=','.join(map(str, data.get('intensities', []))),
                      mass_model=data.get('mass_model', 'approximate'), original=data)
        values.update(kw)
        return spectrum_from_fields(**values)

    def test_unchanged_real_input_preserves_identity_and_intensities(self):
        data = json.loads((DATA/'demo_real.json').read_text())
        self.assertEqual(self.fields(data), data)
        self.assertIsNot(self.fields(data), data)

    def test_edit_invalidates_reference_and_scan_but_keeps_real_domain(self):
        data = json.loads((DATA/'demo_real.json').read_text())
        edited = self.fields(data, intensities=','.join(['2']*len(data['peaks'])))
        self.assertNotIn('scan', edited)
        self.assertNotIn('truth', edited)
        self.assertEqual(edited['source'], data['source'])
        self.assertTrue(edited['input_edited'])
        self.assertFalse(predict_confidence(edited, solve_scored(edited, .1), .1)['available'])

    def test_invalid_fields_rejected(self):
        data = json.loads((DATA/'demo_clean.json').read_text())
        for changes in ({'W':'nan'}, {'peaks':'abc'}, {'intensities':'1'}, {'intensities':'-1,-1,-1,-1,-1,-1'}, {'mass_model':'bad'}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.fields(data, **changes)

    def test_replay_updates_and_final_match_real_solver(self):
        data = json.loads((DATA/'demo_clean.json').read_text())
        for algo, solver, key, base in (('clean', solve_clean, 'M', 1), ('scored', solve_scored, 'Q', 0)):
            result = solver(data, .1)
            initial = replay_table(result, algo, 0)
            self.assertEqual(initial[0][0], base)
            self.assertNotEqual(initial, result[key])
            self.assertEqual(replay_table(result, algo, len(result['steps'])-1), result[key])
            self.assertTrue(predecessor_lines(result, algo))
            # Every displayed changed cell has a genuine solver update.
            for step in range(len(result['steps'])):
                table = replay_table(result, algo, step)
                for i, row in enumerate(table):
                    for j, value in enumerate(row):
                        if value not in (0, float('-inf')):
                            self.assertLessEqual(value, result[key][i][j] + .0005)

    def test_replay_keeps_intermediate_q_improvements(self):
        result = {'Q': [[0., 2.12349], [float('-inf'), float('-inf')]],
                  'steps':['Q(0,0)=0; unreachable cells=-inf',
                           'Q(0,1) improved to 1.000 via x0 -> x1',
                           'Q(0,1) improved to 2.123 via x0 -> x1']}
        self.assertEqual(replay_table(result, 'scored', 1)[0][1], 1.)
        self.assertEqual(replay_table(result, 'scored', 2), result['Q'])


if __name__ == '__main__':
    unittest.main()
