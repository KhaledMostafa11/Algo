"""Fit and evaluate an experimental model from the annotated real pilot CSV.

Uses only Python's standard library. The fitted artifact is kept separate from
the synthetic confidence model because the real pilot has very few positives.
"""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from .features import FEATURE_NAMES

ROOT = Path(__file__).parents[1]
INPUT = ROOT / 'data' / 'handoff' / 'real_ml_features.csv'
MODEL = ROOT / 'ml' / 'confidence_model_real_pilot.json'
REPORT = ROOT / 'results' / 'real_model_evaluation.json'
FOLDS = 4
L2 = 1.0
EXPECTED_SOURCE_SHA256 = '2299e64aa193af37d24deae5befb400f9120364a2db7b362e679ac07c89da721'


def sigmoid(value):
    value = max(-35.0, min(35.0, value))
    return 1.0 / (1.0 + math.exp(-value))


def solve_linear(matrix, values):
    """Solve a small dense system using Gaussian elimination with pivoting."""
    n = len(values)
    work = [list(matrix[i]) + [values[i]] for i in range(n)]
    for column in range(n):
        pivot = max(range(column, n), key=lambda row: abs(work[row][column]))
        work[column], work[pivot] = work[pivot], work[column]
        if abs(work[column][column]) < 1e-14:
            raise ArithmeticError('logistic-regression Hessian is singular')
        scale = work[column][column]
        work[column] = [value / scale for value in work[column]]
        for row in range(n):
            if row == column:
                continue
            factor = work[row][column]
            if factor:
                work[row] = [a - factor * b
                             for a, b in zip(work[row], work[column])]
    return [work[row][-1] for row in range(n)]


def fit(rows, indices):
    """Fit L2-regularized logistic regression; scaling uses training rows only."""
    width = len(FEATURE_NAMES)
    means = [sum(rows[i]['features'][name] for i in indices) / len(indices)
             for name in FEATURE_NAMES]
    scales = []
    for name, mean in zip(FEATURE_NAMES, means):
        variance = sum((rows[i]['features'][name] - mean) ** 2
                       for i in indices) / len(indices)
        scales.append(math.sqrt(variance) or 1.0)
    design = [[1.0] + [(row['features'][name] - mean) / scale
                       for name, mean, scale in zip(FEATURE_NAMES, means, scales)]
              for row in (rows[i] for i in indices)]
    targets = [rows[i]['y'] for i in indices]
    weights = [0.0] * (width + 1)

    iterations = 0
    for iteration in range(100):
        iterations = iteration + 1
        gradient = [0.0] * (width + 1)
        hessian = [[0.0] * (width + 1) for _ in range(width + 1)]
        for vector, target in zip(design, targets):
            probability = sigmoid(sum(w * x for w, x in zip(weights, vector)))
            error = probability - target
            curvature = probability * (1.0 - probability)
            for a in range(width + 1):
                gradient[a] += error * vector[a]
                for b in range(width + 1):
                    hessian[a][b] += curvature * vector[a] * vector[b]
        for index in range(1, width + 1):
            gradient[index] += L2 * weights[index]
            hessian[index][index] += L2
        hessian[0][0] += 1e-8
        step = solve_linear(hessian, gradient)
        weights = [weight - change for weight, change in zip(weights, step)]
        if max(abs(change) for change in step) < 1e-7:
            break

    return {
        'features': list(FEATURE_NAMES),
        'coefficients': weights[1:],
        'intercept': weights[0],
        'means': means,
        'scales': scales,
        'iterations': iterations,
    }


def predict(model, features):
    value = model['intercept'] + sum(
        coefficient * (features[name] - mean) / scale
        for name, coefficient, mean, scale in zip(
            model['features'], model['coefficients'], model['means'], model['scales']))
    return sigmoid(value)


def grouped_folds(rows):
    """Assign whole peptide groups to folds, spreading positives first."""
    groups = defaultdict(list)
    for index, row in enumerate(rows):
        groups[row['group']].append(index)
    ordered = sorted(groups, key=lambda group: (
        -sum(rows[i]['y'] for i in groups[group]), -len(groups[group]), group))
    folds = [[] for _ in range(FOLDS)]
    positives = [0] * FOLDS
    sizes = [0] * FOLDS
    for group in ordered:
        fold = min(range(FOLDS), key=lambda item: (positives[item], sizes[item], item))
        folds[fold].extend(groups[group])
        positives[fold] += sum(rows[i]['y'] for i in groups[group])
        sizes[fold] += len(groups[group])
    return folds


def train():
    payload = INPUT.read_bytes()
    source_hash = hashlib.sha256(payload).hexdigest()
    if source_hash != EXPECTED_SOURCE_SHA256:
        raise ValueError('real feature CSV does not match the reviewed pilot snapshot')
    with INPUT.open(newline='', encoding='utf-8') as stream:
        source_rows = list(csv.DictReader(stream))
    rows = [{
        'scan': row['scan'],
        'group': row['group'],
        'y': int(row['y']),
        'features': {name: float(row[name]) for name in FEATURE_NAMES},
    } for row in source_rows if int(row['empty']) == 0]
    positive_count = sum(row['y'] for row in rows)
    if not rows or positive_count == 0 or positive_count == len(rows):
        raise ValueError('real pilot needs both recovered and missed references')

    folds = grouped_folds(rows)
    out_of_fold = [0.0] * len(rows)
    fold_reports = []
    baseline_errors = []
    for number, held_out in enumerate(folds):
        training = [index for fold_number, fold in enumerate(folds)
                    if fold_number != number for index in fold]
        model = fit(rows, training)
        for index in held_out:
            out_of_fold[index] = predict(model, rows[index]['features'])
        prevalence = sum(rows[index]['y'] for index in training) / len(training)
        baseline_errors.extend((prevalence - rows[index]['y']) ** 2
                               for index in held_out)
        fold_reports.append({
            'fold': number + 1,
            'training_rows': len(training),
            'training_positives': sum(rows[index]['y'] for index in training),
            'training_groups': len({rows[index]['group'] for index in training}),
            'held_out_rows': len(held_out),
            'held_out_positives': sum(rows[index]['y'] for index in held_out),
            'held_out_groups': len({rows[index]['group'] for index in held_out}),
        })

    model_brier = sum((p - row['y']) ** 2 for p, row in zip(out_of_fold, rows)) / len(rows)
    baseline_brier = sum(baseline_errors) / len(baseline_errors)
    full_model = fit(rows, list(range(len(rows))))
    training_groups = len({row['group'] for row in rows})
    model_artifact = {
        'name': 'real_pilot_logistic_experimental',
        'version': '1.0',
        **full_model,
        'target': 'I/L-normalized reference appears in the DP candidate set',
        'training': {
            'source': 'real_ml_features.csv',
            'source_sha256': source_hash,
            'rows': len(rows),
            'positives': positive_count,
            'groups': training_groups,
            'positive_groups': len({row['group'] for row in rows if row['y']}),
            'empty_outputs_excluded': len(source_rows) - len(rows),
            'l2_penalty': L2,
        },
        'training_scans': sorted(row['scan'] for row in rows if row['scan']),
        'warning': 'Experimental only. Trained on a small pilot; not a validated confidence estimate.',
    }
    report = {
        'model': model_artifact['name'],
        'source_sha256': source_hash,
        'all_rows': len(source_rows),
        'fit_rows': len(rows),
        'positives': positive_count,
        'negative_rows': len(rows) - positive_count,
        'groups': training_groups,
        'positive_groups': model_artifact['training']['positive_groups'],
        'validation': '4-fold grouped by I/L-normalized peptide; no peptide group crosses folds',
        'model_brier': model_brier,
        'training_fold_prevalence_brier': baseline_brier,
        'beats_prevalence_baseline': model_brier < baseline_brier,
        'folds': fold_reports,
        'interpretation': 'Only eight positive peptide groups are available. Treat the fit and its scores as exploratory; no real-data calibration claim is supported.',
    }
    model_artifact['validation'] = {
        'method': report['validation'],
        'brier': model_brier,
        'prevalence_brier': baseline_brier,
        'beats_prevalence_baseline': model_brier < baseline_brier,
    }
    MODEL.write_text(json.dumps(model_artifact, indent=2) + '\n', encoding='utf-8')
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))
    return model_artifact, report


if __name__ == '__main__':
    train()
