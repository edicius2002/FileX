# Batch B · Measured audio bitrate and C25

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/aristas-y-tasa-audio.md)

**Environment:** Git Bash of Windows, `D:\\utils\\ffmpeg\\bin\\ffmpeg.EXE`, build N-121159-g0bd5a7d371-20250921. CPU only; unused GPU. Finite processes (`-t 8` or `-t 2`) and top of the harness 20 s. Temporary directory listed before/after. Tanda **DIRTY**: there were no medians>=9 neither witnesses, so the ms are only traceability.

## N28 — `-b:a` order is not a top quote

**MEASURED.** Barrido de 45 cells: AAC, libopus and libmp3lame; rates 8/32/96/128/192 kb/s; WAV mono, FLAC and MKV of two tracks (`rc=0`, bytes>0): 40/45; the five faults are MP3 with two tracks.

| Codecid | Cells | Detour on the floor... max | Signore |
|---|---:|---:|---|
| AAC | 15 | −54,79 % … **+112,62 %** | mixed |
| libopus | 15 | −21,31 % … **+50,48 %** | mixed |
| libmp3lame | 10 | +0,57 % … **+302,29 %** | positive |

AAC order 8 kb/s on two tracks delivery 15,6 and 17,0 kb/s; Opus order 32 delivery up to 48,2; MP3 order 8 fixed 32,2. **REFUTED:** `contenedor − n_audio × bitrate_audio_bps` can overestimate video.

**Conclusion MEASURED:** the rest N28 do not hold as a general demonstration `BITRATE_VIDEO_TOL=0,60` he doesn't absorb it 96 kb/s exceeds +25,74 % by track: on video 200 kb/s adds 12,36 points; added to the legitimate maximum of known video (+56,30 %) rebasa 60 %. **PENDING:** publish/measure bitrate obtained by track, or retain `informativo` I didn't change V10 without deciding on that policy.

## C25

| Output | Result | rc | Bytes | Status |
|---|---|---:|---:|---|
| `gxf` | write | 0 | 206 416 | **CLOSED** |
| `mlp` | pilot; `-strict -2` write | 0 | 62 410 | **CLOSED** |
| `thd` | pilot; `-strict -2` write | 0 | 62 410 | **CLOSED** |
| `amv` | two attempts, including profile 160×120/15 fps/mono 22 050 | −22 EINVAL | 0 | **PENDING** |

MLP/THD refutes “no engine writes it”: the rc `-733130664 (Experimental feature)` I asked `-strict -2`. AMV arrives `block_size 1470` and EINVAL behind the profile; two exhausted attempts.

**Crude.** RGB of third: 64×48, 8 bits, 3 B/pixel (9 216 B). `-depth 8` da rc=0 and standardized MRI 0,00110054; `-depth 16` gives `unexpected end-of-file`, rc=1, 0 B. Deriving bytes/pixel depth and chosen by MRI, no rc.

**Bayer MEDIDO/PENDENT.** `bayer` and `bayera` write/leen rc=0 (3 072 B raw; 1 049 B PNG), but there is no independent CFA reference: no fidelity.

**`received no packets` MEASURED.** The `resid_p2b.json` current **15**, no 11: 14 rc −22 and 1 rc −40. They're rules P2 M/R/C/F-out (an M/C/F/out); they are not a single cause. Seeds P2 rotten: refurbishment **PENDING**, they do not declare themselves dead again.

## Outputs

| File | Size | SHA-256 | Command |
|---|---:|---|---|
| `bench/salidas-aristas-tasa/medir.py` | 7 494 B | `ffcbc750b39ff5ae05189db0375b59cdcacc225830fbc6d5ce188046ebdf9ba5` | `python bench/salidas-aristas-tasa/medir.py` from Git Bash |
| `bench/salidas-aristas-tasa/resultado.json` | 62 355 B | `cd3bf4acb01598901d7544ab5c7310b762a0e447176f6bfc1c8b41654d2c65f6` | output of the previous command |

No binary version. Each cell registers order, rc, bytes, stderr and second attempt if it fails.
