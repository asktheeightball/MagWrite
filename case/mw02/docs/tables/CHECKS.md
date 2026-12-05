# Kernel checks

Generated from `evidence/checks.json` and `evidence/clearances.json`. Geometry revision `8ee28b5f8d`.
Raw replies: `evidence/raw/<script>.json`. A check passes when every overlap the kernel reports matches a named rule
(the allow-list in `evidence.py`) and nothing was left unchecked or truncated.

## Interference

| Script | States or samples | Passed | Overlaps allowed, by rule |
|---|---|---|---|
| `chk_static1` | 5 | 5 | thread forming: 205 |
| `chk_static2` | 5 | 5 | thread forming: 205 |
| `chk_static3` | 2 | 2 | detent in transit: 2, thread forming: 82 |
| `chk_sweep_lid` | 24 | 24 | designed stop: 2, detent in transit: 38, thread forming: 984 |

Total: 36 interference checks, 36 passed, 0 failed. 66 results from another revision are ignored.

### Every state and sample

| Script | State | Bodies checked | Overlaps reported | Passed |
|---|---|---|---|---|
| `chk_static1` | closed | 129 | 41 | yes |
| `chk_static1` | closed, Echo Mini | 129 | 41 | yes |
| `chk_static1` | closed, no player | 127 | 41 | yes |
| `chk_static1` | closed, cables in | 135 | 41 | yes |
| `chk_static1` | open 115 | 129 | 41 | yes |
| `chk_static2` | open 115, door open, R4 | 129 | 41 | yes |
| `chk_static2` | open 115, door open, Echo Mini | 129 | 41 | yes |
| `chk_static2` | open 115, door open, bay empty | 127 | 41 | yes |
| `chk_static2` | open 115, latches open, keyboard out | 129 | 41 | yes |
| `chk_static2` | open 115, cartridge out | 129 | 41 | yes |
| `chk_static3` | open 115, cables in | 135 | 41 | yes |
| `chk_static3` | open 60 | 129 | 43 | yes |
| `chk_sweep_lid` | lid 5 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 10 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 15 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 20 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 25 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 30 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 35 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 40 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 45 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 50 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 55 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 60 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 65 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 70 | 128 | 41 | yes |
| `chk_sweep_lid` | lid 75 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 80 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 85 | 128 | 41 | yes |
| `chk_sweep_lid` | lid 90 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 95 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 100 | 128 | 41 | yes |
| `chk_sweep_lid` | lid 105 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 110 | 128 | 43 | yes |
| `chk_sweep_lid` | lid 115 | 128 | 41 | yes |
| `chk_sweep_lid` | lid 116 (1 deg past the stop: the stop rib, and the pawls 1 deg out of their notch, must be the only overlaps) | 128 | 43 | yes |
