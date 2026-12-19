"""Real Tk controls and backend parity. Requires a desktop and Pillow captures."""
import json
import time
from pathlib import Path
import tkinter as tk
from unittest.mock import patch
from . import gui
from .dp_core import solve_clean, validate_path
from .dp_scored import solve_scored

ROOT = Path(__file__).parent


def run():
    original = tk.Tk
    errors, evidence, failures = [], {}, []

    def factory():
        root = original()
        root.report_callback_exception = lambda kind, value, tb: failures.append(f'{kind.__name__}: {value}')
        original_loop = root.mainloop

        def check():
            try:
                app = root.peptide_app
                state, variables = app['state'], app['vars']

                def wait(predicate):
                    deadline = time.monotonic() + 30
                    while not predicate():
                        root.update()
                        if time.monotonic() > deadline:
                            raise AssertionError('GUI timeout: ' + app['status'].get())
                        time.sleep(.01)
                    root.update()

                def walk(widget):
                    for child in widget.winfo_children():
                        yield child
                        yield from walk(child)

                buttons = {str(w.cget('text')): w for w in walk(root) if w.winfo_class() == 'TButton'}

                def solve():
                    old = state['result']
                    buttons['Run'].invoke()
                    wait(lambda: not state['busy'])
                    assert state['result'] is not old, errors

                def capture(name, tab):
                    variables['tab'].set(tab)
                    app['tabs'][tab].tkraise()
                    root.attributes('-topmost', True); root.lift(); root.focus_force(); root.update()
                    time.sleep(.4)
                    from PIL import ImageGrab
                    x, y = root.winfo_rootx(), root.winfo_rooty()
                    ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height())).save(ROOT/'deliverables'/name)

                wait(lambda: state['result'] is not None and not state['busy'])
                comparisons = []
                for case in ('demo_clean.json', 'demo_noisy.json', 'demo_missing.json', 'demo_ambiguous.json', 'demo_real.json'):
                    print('Checking desktop example:', case, flush=True)
                    variables['case'].set(case); buttons['Load sample'].invoke()
                    data = state['spectrum']
                    for algorithm in ('clean', 'scored'):
                        variables['algorithm'].set(algorithm)
                        for scorer in ('Default', 'Short edges', 'Intensity') if algorithm == 'scored' else ('Default',):
                            variables['scorer'].set(scorer); solve()
                            direct = solve_clean(data, .1) if algorithm == 'clean' else solve_scored(data, .1, gui.SCORES[scorer])
                            result = state['result']
                            for key in ('sequences', 'score', 'path', 'paths', 'M', 'Q', 'parent', 'truncated'):
                                assert result.get(key) == direct.get(key), (case, algorithm, scorer, key)
                            assert result['graph'].nodes == direct['graph'].nodes
                            assert result['graph'].edges() == direct['graph'].edges()
                            path = result.get('path') or (result.get('paths') or [[]])[0]
                            assert not path or validate_path(result['graph'], path)
                            assert state['display_table'] == result['M' if algorithm == 'clean' else 'Q']
                            comparisons.append(f'{case}/{algorithm}/{scorer}')
                evidence['backend_parity_cases'] = comparisons
                variables['case'].set('demo_clean.json'); buttons['Load sample'].invoke()
                variables['algorithm'].set('scored'); variables['scorer'].set('Default'); solve()
                assert 'Synthetic candidate-set confidence:' in app['texts']['ai'].get('1.0', 'end')
                evidence['confidence_displayed'] = True
                capture('gui_verified.png', 'candidates'); capture('gui_ai_verified.png', 'ai')
                buttons['Reset'].invoke()
                assert state['step'] == 0 and state['display_table'][0][0] == 0
                assert sum(v != float('-inf') for row in state['display_table'] for v in row) == 1
                buttons['Next step'].invoke(); buttons['Previous step'].invoke()
                buttons['Play'].invoke(); assert state['timer'] is not None
                buttons['Pause'].invoke(); assert state['timer'] is None
                app['replay'](len(state['steps'])); buttons['Play'].invoke()
                assert state['timer'] is None and state['display_table'] == state['result']['Q']
                evidence['replay_exact_final_table'] = True
                evidence['play_pause_reset_terminate'] = True
                capture('gui_table_verified.png', 'table')
                switch = next(w for w in walk(root) if w.winfo_class() == 'TCheckbutton')
                switch.invoke(); root.update(); assert variables['alternatives'].get()
                with patch.object(gui.filedialog, 'askopenfilename', return_value=str(ROOT/'data/demo_real.json')):
                    buttons['Open JSON...'].invoke()
                variables['confidence'].set('Real pilot (experimental)'); solve()
                text = app['texts']['ai'].get('1.0', 'end')
                assert 'Experimental real-pilot model score:' in text and 'This scan was used for training' in text
                evidence['real_model_displayed'] = True; evidence['real_score_marked_in_sample'] = True
                capture('gui_real_model_verified.png', 'ai')
                variables['confidence'].set('Synthetic (default)'); solve()
                assert 'synthetic confidence suppressed' in app['texts']['ai'].get('1.0', 'end')
                evidence['real_synthetic_suppressed'] = True
                with patch.object(gui.filedialog, 'askopenfilename', return_value=''):
                    buttons['Open JSON...'].invoke()
                variables['peptide'].set('ACD'); variables['missing'].set('1'); variables['noise'].set('1')
                variables['orientation'].set('suffix'); variables['error'].set('.01'); variables['seed'].set('123')
                buttons['Simulate'].invoke()
                assert state['spectrum']['simulation']['orientation'] == 'suffix'
                assert state['spectrum']['simulation']['seed'] == 123
                assert len(state['spectrum']['simulation']['missing_positions']) == 1
                solve(); evidence['simulator_controls'] = True
                variables['intensities'].set(','.join(['2'] * len(state['spectrum']['peaks'])))
                solve(); assert all(v == 2 for v in state['spectrum']['intensities'])
                evidence['intensity_edits_preserved'] = True
                variables['W'].set('nan'); previous = state['result']
                buttons['Run'].invoke(); wait(lambda: not state['busy'])
                assert len(errors) == 1 and state['result'] is previous
                errors.clear()
                with patch.object(gui.filedialog, 'askopenfilename', return_value=str(ROOT/'data/real_pilot.json')):
                    buttons['Open JSON...'].invoke()
                assert len(errors) == 1; errors.clear()
                evidence['invalid_input_and_list_json_rejected'] = True
                variables['case'].set('demo_clean.json'); buttons['Load sample'].invoke()
                buttons['Run all examples'].invoke(); wait(lambda: not state['busy'])
                assert 'Bundled reference checks' in app['texts']['candidates'].get('1.0', 'end')
                evidence['run_all_examples'] = True
                root.geometry('1100x760'); root.update()
                # Window-manager mapping is asynchronous after a native resize.
                wait(lambda: bool(app['graph_canvas'].winfo_ismapped()))
                capture('gui_small_verified.png', 'candidates')
                evidence['resizing_checked'] = True
                evidence['errors'] = errors; evidence['remaining_playback_timer'] = state['timer']
                evidence['screenshots'] = ['deliverables/' + n for n in ('gui_verified.png', 'gui_ai_verified.png', 'gui_table_verified.png', 'gui_real_model_verified.png')]
            except Exception as exc:
                import traceback
                failures.append(traceback.format_exc()); evidence['failure'] = str(exc)
            finally:
                evidence['passed'] = not failures and not errors
                (ROOT/'results/gui_verification.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
                print(json.dumps(evidence, indent=2)); root.destroy()

        root.mainloop = lambda: (root.after(500, check), original_loop())
        return root

    with patch.object(gui.tk, 'Tk', factory), patch.object(gui.messagebox, 'showerror', lambda *args: errors.append(args)):
        gui.run_gui()
    assert not failures and not errors, '\n'.join(failures) or errors


if __name__ == '__main__':
    run()
