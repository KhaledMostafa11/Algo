# Corrected parameter sweeps

100 peptides, seed 252; physical singly charged fragments. All recovery is candidate-set membership. No meaningful top-1 order is defined. Missing cleavages are randomly sampled with fixed seeds.

| Sweep | Setting | Strict / n | I/L / n | Empty | Mean candidates | Truncated | Seconds |
|---|---|---|---|---|---|---|---|
| delta | 0.01 | 100/100 | 100/100 | 0 | 4.77 | 0 | 0.209 |
| delta | 0.1 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.165 |
| delta | 0.5 | 90/100 | 91/100 | 0 | 26.10 | 13 | 0.213 |
| delta | 1.0 | 90/100 | 91/100 | 0 | 26.10 | 13 | 0.260 |
| noise_peaks | 0 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.060 |
| noise_peaks | 2 | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.089 |
| noise_peaks | 4 | 91/100 | 92/100 | 0 | 25.99 | 13 | 0.122 |
| noise_peaks | 6 | 90/100 | 91/100 | 0 | 25.91 | 13 | 0.186 |
| missing_ions | 0 | 93/100 | 94/100 | 0 | 25.96 | 13 | 0.059 |
| missing_ions | 1 | 81/100 | 83/100 | 0 | 55.09 | 37 | 0.046 |
| missing_ions | 2 | 58/100 | 60/100 | 4 | 78.07 | 65 | 0.030 |
| missing_ions | 3 | 13/100 | 15/100 | 27 | 71.00 | 68 | 0.020 |
| scoring | default | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.075 |
| scoring | short_edge | 96/100 | 97/100 | 0 | 26.50 | 13 | 0.091 |
| scoring | intensity | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.080 |
| algorithm_on_2_noise | clean | 0/100 | 0/100 | 100 | 0.00 | 0 | 0.062 |
| algorithm_on_2_noise | scored | 92/100 | 93/100 | 0 | 25.99 | 13 | 0.078 |
