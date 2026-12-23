# Audio bitrate and multi-file output patterns (N28, C22)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/patron-multifichero.md)

**Batch:** A · **resource:** CPU; Unused GPU.
**Cash:** WSL (`python3` and `ffmpeg` natives), not Git Bash; the four existing containers were inspected with `docker ps -a` and none was created. **Tag:** SWITCH: the batch lived with the integral suite and the two noise witnesses were not raised, so times are not published as a performance measure. Functional checks and each `rc` they're all left
registered.

## N28 — the missing data closes the high side

**MEASURED.** Before the change, the probe exposes `bitrate_bps` the container but
`None` on the video and audio tracks of the containers 58: remove a filter type would not have created a magnitude that the probe does not publish.

Preserved `BITRATE_VIDEO_TOL = 0,60` and original inequality: the lower side is compared against the container because the audio only adds. For the high side,
`motores.FFmpeg` publica en `decidido` the value of your `-b:a` as
`bitrate_audio_bps` (by track); V10 discount `n_audio × bitrate_audio_bps` only when that data exists. Without it, the `informativo`:
no output of an external motor is approved by an assumption.

| Pathology with audio | tracks | container b/s | video estimated after subtraction | deviation | V10 before | V10 with data |
|---|---:|---:|---:|---:|---|---|
| `tipico_crf10_supra` | 1 | 14 185 114 | 14 057 114 | +4 585,70 % | information | failure |
| `tipico_diez_veces_mas` | 1 | 19 608 385 | 19 480 385 | +874,02 % | information | failure |
| `dos_pistas_crf10_supra` | 2 | 6 968 640 | 6 712 640 | +2 137,55 % | information | failure |
| `dos_pistas_diez_veces_mas` | 2 | 15 054 757 | 14 798 757 | +639,94 % | information | failure |

**Conclusion MEASURED:** N28 close: **4 of 4** pathological cells previously declared pass to `V10 fallo`; next to the 8 that I already caught the lower side, they're **12 of 12**. The regression test keeps the four historical NVENC detours as non-failure, including +24,59 %; it didn't touch GPU.

**Refuted:** «the audio filter is enough to be removed”; the defect was the absence of track data. The need for a new tolerance is also refuted:
of the 60 % remains the decision.

## C22 — criterion for the fifth point

**MEASURED CITY:** a output is legitimate multi-ficher if your extra files appear **in the destination directory** and are declared by format (`m3u8`) or by the name pattern (`%03d`). No file number or percentage of bytes used as a trigger: N9 any new file out of the destination is still N5/N6, even with `multifichero: true`.

| Case | rc | before → later on at work | to the post | point 5 |
|---|---:|---|---|---|
| HLS `h.m3u8` | 0 | only `destino` → equal | manifesto 114 B + `h000.ts` 244 400 B | N7 and N9 information; 0 notice/fall |
| Sequence `f%03d.png` | 0 | only `destino` → equal | 20 PNG (`f001`…`f020`) | N9 information; 0 notice/fall |

**Conclusion MEASURED:** the two manufactured cases cover exactly the gap of the gold standard (which does not contain multi-ficher outputs) and add **0 false positives**. Initial reproduction gave N8 spurious because the harness measured the size of a directory; remained **REFUTED** and corrected to use
`censar_dir`, which represents directories as `-1`, like the product.

## Changes and verification

- `filex/motores.py`: public `bitrate_audio_bps` in the `decidido` video route.
- `filex/verificador.py`: V10 discounted that rate declared by each track only to decide the higher excess.
- New tests: publication of the data and superior detection with two tracks.
- **MEASURED:** 19 directed bitrate/degradation tests pass; `py_compile` passes; `git diff --check` does not report erroneous spaces.
- **MEASURED:** the complete suite was launched with
  `python3 -m unittest discover -s pruebas -p 'test_*.py' -v` and there's no green left:
  he showed up `test_cancelacion.ContenedorReal.test_cancelar_mata_el_contenedor_y_no_solo_el_cliente`. Segundo intento, aislado: falla igual en 0,978 s con `AssertionError: True is not false: el cliente murió y el CONTENEDOR siguió vivo`. This is unrelated to N28/C22 and it doesn't change in this batch.
- **PENDING:** noise and median witnesses `n>=9`; this silk validated batch, not performance.

## Reproductive outputs

Regenerable binary versions were not versioned. The two output files are:

| file | size | SHA-256 | command |
|---|---:|---|---|
| `bench/salidas-patron-multi/reproducir.py` | 5 343 B | `2431a67b6ccb4780bfdafa8fd1520312dc8d32bed7035171378ed20b4f95374f` | `python3 bench/salidas-patron-multi/reproducir.py` |
| `bench/salidas-patron-multi/resultado.json` | 9 756 B | `6945f7b51b5fb32859349eef1973c0e1e9f59716681e1efe5a31dfac7d8c209f` | output from the previous order; explicit tope 180 s per cell |

Each cell records `rc`, bytes, order and `stderr`; accepted as good only with `rc == 0` and positive bytes N28 and the two of them C22 both conditions.
