"""Experimental bounded alternative to the one-path scored solver."""
from .dp_scored import default_score, _score
from .dp_core import path_to_sequences, validate_path
from .graph import build_graph


def solve_scored_topk(spectrum, delta=0.5, score_fn=None, max_paths=5,
                      max_candidates=100):
    """Collect candidates from the best few distinct Q paths.

    The ordinary ``solve_scored`` remains the default. This experimental
    version keeps at most ``max_paths`` partial paths per Q cell and returns
    a bounded union of their sequence labels.
    """
    if type(max_paths) is not int or max_paths <= 0:
        raise ValueError('max_paths must be positive')
    if type(max_candidates) is not int or max_candidates <= 0:
        raise ValueError('max_candidates must be positive')
    selected = score_fn or default_score
    if not callable(selected):
        raise ValueError('score_fn must be callable')

    graph = build_graph(spectrum, delta)
    graph._sequence_truncated = False
    k = graph.k
    # Each Q cell stores distinct (score, edge-list) alternatives in rank order.
    states = [[[] for _ in range(k + 1)] for _ in range(k + 1)]
    states[0][0] = [(0.0, ())]
    Q = [[float('-inf')] * (k + 1) for _ in range(k + 1)]
    Q[0][0] = 0.0
    path_truncated = False

    y_predecessors = {j: [] for j in range(k + 1)}
    x_predecessors = {j: [] for j in range(k + 1)}
    y_index = {graph.Y(j): j for j in range(k + 1)}
    x_index = {graph.X(j): j for j in range(k + 1)}
    for a, b in graph.edges():
        if a in y_index and b in y_index and y_index[a] > y_index[b]:
            y_predecessors[y_index[a]].append((y_index[b], a, b))
        if a in x_index and b in x_index and x_index[b] > x_index[a]:
            x_predecessors[x_index[b]].append((x_index[a], a, b))

    def keep_best(cell, additions):
        nonlocal path_truncated
        merged = {edges: value for value, edges in cell}
        for value, edges in additions:
            if edges not in merged or value > merged[edges]:
                merged[edges] = value
        ranked = sorted(((value, edges) for edges, value in merged.items()),
                        key=lambda item: -item[0])
        if len(ranked) > max_paths:
            path_truncated = True
            ranked = ranked[:max_paths]
        return ranked

    for j in range(1, k + 1):
        for i in range(j):
            for p, a, b in y_predecessors[j]:
                additions = [(value + _score(selected, graph, a, b), edges + ((a, b),))
                             for value, edges in states[i][p]]
                states[i][j] = keep_best(states[i][j], additions)
            for p, a, b in x_predecessors[j]:
                additions = [(value + _score(selected, graph, a, b), edges + ((a, b),))
                             for value, edges in states[p][i]]
                states[j][i] = keep_best(states[j][i], additions)

    for i in range(k + 1):
        for j in range(k + 1):
            if states[i][j]:
                Q[i][j] = states[i][j][0][0]

    finals = []
    for p in range(k + 1):
        for q in range(k + 1):
            a, b = graph.X(p), graph.Y(q)
            if not graph.has_edge(a, b):
                continue
            edge_score = _score(selected, graph, a, b)
            finals.extend((value + edge_score, edges + ((a, b),))
                          for value, edges in states[p][q])
    finals = keep_best([], finals)

    paths = []
    path_scores = []
    for value, edges in finals:
        ordered = sorted(edges, key=lambda edge: graph.coords[edge[0]])
        path = [graph.X(0)]
        for a, b in ordered:
            if path[-1] != a:
                break
            path.append(b)
        if validate_path(graph, path) and path not in paths:
            paths.append(path)
            path_scores.append(value)

    sequences = []
    seen = set()
    for path in paths:
        remaining = max_candidates - len(sequences)
        if remaining <= 0:
            graph._sequence_truncated = True
            break
        labels = path_to_sequences(graph, path, remaining)
        for sequence in labels:
            if sequence not in seen:
                seen.add(sequence)
                sequences.append(sequence)
    truncated = path_truncated or graph._sequence_truncated

    best_path = paths[0] if paths else []
    best_score = path_scores[0] if path_scores else 0.0
    return {
        'Q': Q, 'parent': {}, 'path': best_path, 'paths': paths,
        'path_scores': path_scores,
        'sequences': sequences, 'score': best_score, 'steps': [],
        'graph': graph, 'truncated': truncated,
        'candidate_truncated': graph._sequence_truncated,
        'path_truncated': path_truncated,
        # Confidence features trained on a single optimal path do not apply to
        # the union of several paths.
        'score_name': 'experimental_topk',
    }
