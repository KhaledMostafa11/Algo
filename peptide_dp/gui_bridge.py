"""Pure presentation adapters; solvers and model artifacts remain authoritative."""
import re
import json
from copy import deepcopy
from pathlib import Path
from .graph import build_graph


def spectrum_from_fields(W, peaks, intensities, mass_model, original=None):
    """Validate edited input and keep provenance only for unchanged observations.

    A changed real scan retains its domain but loses its scan/truth identifiers:
    otherwise the pilot model could falsely call edited data a training scan.
    """
    try:
        data = {'W': float(W), 'peaks': [float(x.strip()) for x in peaks.split(',') if x.strip()],
                'mass_model': mass_model}
        if intensities.strip():
            data['intensities'] = [float(x.strip()) for x in intensities.split(',') if x.strip()]
    except (ValueError, TypeError):
        raise ValueError('Enter numeric W, fragment masses and optional intensities.') from None
    build_graph(data, .1)
    if original:
        keys = ('W', 'peaks', 'intensities', 'mass_model')
        if all(data.get(k, 'approximate' if k == 'mass_model' else None) ==
               original.get(k, 'approximate' if k == 'mass_model' else None) for k in keys):
            return deepcopy(original)
        if original.get('source'):
            data['source'] = original['source']
            data['input_edited'] = True
    return data


def replay_table(result, algorithm, step):
    """Reveal real solver log updates; Q intermediate values have log precision.

    Final replay uses the exact returned matrix, never a recomputed DP table.
    """
    final = result['M' if algorithm == 'clean' else 'Q']
    if step >= len(result['steps']) - 1:
        return [row[:] for row in final]
    empty = 0 if algorithm == 'clean' else float('-inf')
    table = [[empty] * len(final) for _ in final]
    for line in result['steps'][:max(0, step + 1)]:
        match = re.match(r'[MQ]\((\d+),\s*(\d+)\)\s*(?:=\s*|improved to )(-?[\d.]+)', line)
        if match:
            i, j = map(int, match.group(1, 2))
            table[i][j] = int(float(match[3])) if algorithm == 'clean' else float(match[3])
    return table


def predecessor_lines(result, algorithm):
    """Expose actual recorded witnesses rather than inferring predecessors."""
    graph = result['graph']
    parents = getattr(graph, '_m_parents', {}) if algorithm == 'clean' else result['parent']
    rows = []
    for cell, witnesses in parents.items():
        for prev, a, b in witnesses if algorithm == 'clean' else [witnesses]:
            rows.append(f'{cell} <- {prev}: {graph.names[a]} -> {graph.names[b]}')
    return rows


def evaluation_summary(real_pilot=False):
    """Read saved evaluation evidence; never substitute a live accuracy estimate."""
    root = Path(__file__).parent
    try:
        if real_pilot:
            data = json.loads((root/'results/real_model_evaluation.json').read_text())
            return (f"Saved grouped CV: {data['fit_rows']} nonempty rows, {data['positive_groups']} positive groups.\n"
                    f"Brier {data['model_brier']:.4f}, fold-prevalence {data['training_fold_prevalence_brier']:.4f}.\n"
                    "This reused pilot is exploratory; it is not independent external validation.\n")
        data = json.loads((root/'ml/evaluation.json').read_text())
        metric = data['synthetic_test'][data['selected_model']]
        groups = data['group_counts']
        return (f"Peptide groups train/validation/test: {groups['train']}/{groups['validation']}/{groups['test']}.\n"
                f"Saved synthetic test (nonempty n={metric['n']}): Brier {metric['brier']:.4f}, "
                f"ROC-AUC {metric['roc_auc']:.4f}, PR-AUC {metric['pr_auc']:.4f}.\n")
    except (OSError, ValueError, KeyError, TypeError):
        return 'Saved evaluation details unavailable. No new validation was performed.\n'
