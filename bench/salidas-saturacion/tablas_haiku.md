## Model: Haiku 4.5 — n = 360 runs

### Global

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 120 | **93 %** [0.87–0.97] | 100 % | 92 % | 0 % |
| C · 14 tools. · 4.749 tok | 120 | **100 %** [0.97–1.00] | 100 % | 92 % | 0 % |
| B · 8 tools. · 2.306 tok | 120 | **82 %** [0.74–0.88] | 85 % | 86 % | 15 % |

### Group 1 · unequivocal (control))

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |

### Group 2 · ambiguous with track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 40 | **100 %** [0.91–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 40 | **100 %** [0.91–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 40 | **70 %** [0.55–0.82] | 78 % | 75 % | 22 % |

### Group 3 · chained

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 20 | **95 %** [0.76–0.99] | 100 % | 100 % | 0 % |

### Group 4 · ambiguous without track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 30 | **73 %** [0.56–0.86] | 100 % | 67 % | 0 % |
| C · 14 tools. · 4.749 tok | 30 | **100 %** [0.89–1.00] | 100 % | 67 % | 0 % |
| B · 8 tools. · 2.306 tok | 30 | **70 %** [0.52–0.83] | 70 % | 77 % | 30 % |

### By task (strict success)

| Task | Group | A (27) | C (14) | B (8) |
|---|---:|---:|---:|---:|
| E1a | 1 | 100 % | 100 % | 100 % |
| E1b | 1 | 100 % | 100 % | 100 % |
| E1c | 1 | 100 % | 100 % | 100 % |
| E2a | 2 | 100 % | 100 % | 70 % |
| E2b | 2 | 100 % | 100 % | 100 % |
| E2c | 2 | 100 % | 100 % | 100 % |
| E2d | 2 | 100 % | 100 % | 10 % |
| E3a | 3 | 100 % | 100 % | 100 % |
| E3b | 3 | 100 % | 100 % | 90 % |
| E4a | 4 | 100 % | 100 % | 10 % |
| E4b | 4 | 20 % | 100 % | 100 % |
| E4c | 4 | 100 % | 100 % | 100 % |

### Contrasts (Elective bilateral firmher)

| Metric | A (27) | C (14) | p. (A vs. C) | B (8) | p. (A vs. B) |
|---|---:|---:|---:|---:|---:|
| strict | 93 % | 100 % | 0.007 **\*** | 82 % | 0.010 **\*** |
| permissive success | 100 % | 100 % | 1.000 | 85 % | 0.000 **\*** |
| full compliance request | 92 % | 92 % | 1.000 | 86 % | 0.220 |
| choice pitfall | 0 % | 0 % | 1.000 | 15 % | 0.000 **\*** |

### Cost of decision (not conversion))

| Registry | Cost half USD/petual | Average strength | Average substantive calls |
|---|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 0.0066 | 12.2 s | 1.08 |
| C · 14 tools. · 4.749 tok | 0.0065 | 12.1 s | 1.08 |
| B · 8 tools. · 2.306 tok | 0.0168 | 18.1 s | 1.17 |

### Class distribution

| Registry | abstention | incomplete | best | resolves | secuencia_exacta | pitfall |
|---|---|---|---|---|---|---|
| A · 27 tools. · 7.886 tok | 10 | 0 | 82 | 8 | 20 | 0 |
| C · 14 tools. · 4.749 tok | 10 | 0 | 90 | 0 | 20 | 0 |
| B · 8 tools. · 2.306 tok | 2 | 1 | 77 | 3 | 19 | 18 |
