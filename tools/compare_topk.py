"""Compare the experimental Top-K candidate union with the frozen DP path."""
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from peptide_dp.dp_scored import solve_scored
from peptide_dp.dp_scored_topk import solve_scored_topk
from peptide_dp.masses import normalize_il
from peptide_dp.ml.dataset import load_rows
from peptide_dp.simulator import simulate_spectrum

K = 5
MAX_CANDIDATES = 100


def summarize(rows, real=False):
    base = union = best_path = empty = path_limited = candidate_limited = 0
    candidate_counts = []
    group_base = {}
    group_union = {}
    started = time.perf_counter()
    for row in rows:
        if real:
            spectrum = row
            truth = row['truth']
            group = normalize_il(truth)
            expected = None
        else:
            generation = row['generation']
            spectrum = simulate_spectrum(
                row['truth'], noise_peaks=generation['noise_peaks'],
                missing_count=len(generation['missing_positions']),
                measurement_error=generation['measurement_error'],
                seed=generation['seed'], orientation=generation['orientation'],
                mass_model='physical')
            truth = row['truth']
            group = row['group']
            expected = row['y']

        reference = normalize_il(truth)
        one = solve_scored(spectrum, .1)
        many = solve_scored_topk(spectrum, .1, max_paths=K,
                                 max_candidates=MAX_CANDIDATES)
        in_one = reference in {normalize_il(s) for s in one['sequences']}
        in_union = reference in {normalize_il(s) for s in many['sequences']}
        if expected is not None and int(in_one) != expected:
            raise ValueError('recreated spectrum disagrees with frozen baseline label')
        base += in_one
        union += in_union
        best_path += reference in {
            normalize_il(s) for s in many['sequences'][:len(one['sequences'])]
        }
        empty += not one['sequences']
        path_limited += many['path_truncated']
        candidate_limited += many['candidate_truncated']
        candidate_counts.append(len(many['sequences']))
        group_base[group] = group_base.get(group, False) or in_one
        group_union[group] = group_union.get(group, False) or in_union

    return {
        'rows': len(rows), 'groups': len(group_base),
        'baseline_recovered': base, 'topk_union_recovered': union,
        'topk_best_path_recovered': best_path, 'empty_baseline': empty,
        'path_limit_reached_rows': path_limited,
        'candidate_limit_reached_rows': candidate_limited,
        'median_union_size': statistics.median(candidate_counts),
        'groups_recovered_baseline': sum(group_base.values()),
        'groups_recovered_topk': sum(group_union.values()),
        'elapsed_seconds': round(time.perf_counter() - started, 3),
    }


def main():
    rows = load_rows()
    test = [row for row in rows if row['split'] == 'test']
    real = json.loads((ROOT / 'peptide_dp/data/real_pilot.json').read_text())
    result = {
        'method': 'experimental top five Q paths; candidate union capped at 100',
        'baseline': 'frozen one-path scored DP, delta=0.1',
        'synthetic_test': summarize(test),
        'real_pilot_diagnostic_only': summarize(real, real=True),
        'warning': 'The 103-spectrum real pilot has already been examined; it is not independent validation.',
    }
    output = ROOT / 'peptide_dp/results/topk_experiment.json'
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
