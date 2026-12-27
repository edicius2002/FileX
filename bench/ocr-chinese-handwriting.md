# Chinese handwriting pilot

**MEASURED on two development photographs.** Keep handwriting in manual
review. A 90° counterclockwise copy of the mixed note gave v6 a detection
in one more column. On the vertical fragment, reading separate strips
surfaced two regions missed on the full page, with very little text in one
of them. The specialist BiMai reader hit its generation limit on all three
fragment trials. No engine has earned automatic selection.

**PENDING.** Neither photograph has an independent transcription. Character
error, correct names, line completeness, exact reading order, review time
and blind performance are unknown. These are two pages with multiple
dependent views. Output length, matching strings, detector scores and
script counts cannot establish accuracy.

## Input and replay checks

**MEASURED.** Both full PNGs matched the decoded RGB pixels and dimensions
of the corresponding WebP originals. Neither PNG declared DPI. Each smaller
PNG matched exactly once across the four quarter turns. The mixed Chinese
crop matched a window in the 90° counterclockwise frame. The fragment crop
matched the original orientation. These checks identify equivalent pixels,
not the historical sequence of editing commands.

The [replay script](scripts/manuscritos_chino.py) checked each input PNG
SHA-256 against its OCR row. Seven rows came from existing runs, including
both complete v6-small CUDA baselines, four BiMai runs and one GLM CUDA
run. Nineteen new CPU rows covered 13 v6 views and three crops each for
GLM and TongGu. All 26 passed. The replay preserves source row hashes,
literal strings, detector indices, polygons, available scores and legacy
permutations privately. A hash match binds the cache to an image. It
cannot certify the provenance of old model files or prompts.

**MEASURED method.** Manual upright windows follow visible columns from
right to left, with a separate window for Latin writing or the upper paper
tab. Project each quadrilateral's centre into that frame. One matching
window counts as covered. Multiple matches stay ambiguous. A target with
no centre and no ambiguous candidate is a possible omission. A detection
may span adjacent writing or cover only one stroke. A missed window says
nothing about how many characters are missing. Text-only readers have
null spatial coverage. No agreement between engines creates a reference.

## Mixed note

**MEASURED with PP-OCRv6 small + R6.** Each angle is relative to the
original. Both separate crop pairs contain identical pixels up to rotation.
Times are single observations in seconds.

| View | Device | Chinese windows hit | Latin boxes | Other boxes | Seconds |
| --- | --- | ---: | ---: | ---: | ---: |
| Full 0° | cached CUDA | 3/4 | 4 | 0 | 0.82 |
| Full 90° | CPU | 4/4 | 4 | 1 | 13.24 |
| Chinese 0° | CPU | 3/4 | — | 0 | 6.32 |
| Chinese 90° | CPU | 4/4 | — | 0 | 6.64 |
| Latin 0° | CPU | — | 3 | 0 | 6.12 |
| Latin 90° | CPU | — | 3 | 0 | 5.87 |

The rotated full page has five Chinese boxes across four windows. Join
literals within each column top to bottom for comparison only. Both the
full pair and the Chinese crop pair match exactly in all three shared
columns. The leftmost column lacks a detection at 0° in both pairs.
Changing from full page to crop at the same angle changes one shared
column's literal. The Latin crops disagree despite equal box counts.

The cached 0° legacy vertical rendering reverses all three wide Chinese
strings. Each differs from its literal. This explains a direction conflict
without requiring a recognizer to change its prediction. Retain the
unmodified readings and offer the upright crop for comparison. Do not
apply a heading reversal to these handwritten lines by default.

## Vertical fragment

**MEASURED.** The manual review marked possible clipping along the top of
all six body columns, at the lower end of the fourth and on the left of the
sixth. These are visual risk flags. Separately, the cached crop trims the
top of all six review windows, the right of the first, the bottom of the
fourth and the left of the sixth. It excludes the upper tab. The pilot
therefore took all six strips and the tab from the full, unrotated page.
Some strips overlap to retain slanting strokes.

| v6 view | Device | Body windows hit | Ambiguous | No candidate | Tab | Seconds |
| --- | --- | ---: | ---: | --- | --- | ---: |
| Full | cached CUDA | 4/6 | 1 | third | missed | 0.73 |
| Cached body crop | CPU | 3/6 | 1 | second, third | outside | 5.76 |
| Six individual strips | CPU | 5/6 | 1 | none | outside | 105.21 total |
| Upper tab | CPU | — | 0 | — | hit | 13.23 |

The ambiguous centre lies in both the fourth and fifth windows. Each strip
produced some text, but the third returned just one nonspace character.
The tab yielded two. Only one of four uniquely shared columns had the same
joined literal on the full page and isolated strip. The strip counts include
eight boxes, with two each in the second and fourth. Preserve the full page,
flag the cut edges and inspect the third column and tab first. Combining
all strip strings would risk duplication and loss of context.

## Readers without boxes

**MEASURED.** Each cell gives nonblank lines, surplus identical lines,
longest run of an identical line, the engine's truncation flag and elapsed
seconds. For counting only, trim each line and discard blanks. Surplus is
line count minus distinct line count. Keep the literal separately.
Repetition can be legitimate. A negative limit flag cannot detect early
stopping or omitted content. v6 has no generation flag and had zero
surplus lines in all 15 runs.

| Reader | View | Lines | Surplus | Run | Limit | Seconds |
| --- | --- | ---: | ---: | ---: | --- | ---: |
| BiMai CPU, cached | Mixed Chinese 90° | 4 | 0 | 1 | no | 28.10 |
| BiMai CPU, cached | Fragment full | 11 | 5 | 6 | yes | 35.65 |
| BiMai Vulkan, cached | Fragment full | 16 | 9 | 10 | yes | 42.71 |
| BiMai CPU, cached | Fragment crop | 24 | 22 | 23 | yes | 40.61 |
| GLM CUDA, cached | Fragment full | 8 | 0 | 1 | no | 123.01 |
| GLM CPU | Mixed Chinese 0° | 5 | 0 | 1 | no | 17.70 |
| GLM CPU | Mixed Chinese 90° | 4 | 0 | 1 | no | 18.06 |
| GLM CPU | Fragment crop | 6 | 0 | 1 | no | 24.44 |
| TongGu CPU | Mixed Chinese 0° | 1 | 0 | 1 | no | 13.14 |
| TongGu CPU | Mixed Chinese 90° | 1 | 0 | 1 | no | 20.82 |
| TongGu CPU | Fragment crop | 1 | 0 | 1 | no | 25.94 |

TongGu returned only one nonspace character for the unrotated mixed
crop. The rotated run returned 23 in a single line. Neither line breaks
nor token counts locate a missing column. All six new generations reached
an end token before the 64-token cap. The cached BiMai calligraphy model
used a limit of 80 on the resized full fragment and 96 on the crops.
Its three truncated outputs are unsuitable as transcriptions.

**PENDING.** No second specialist with compatible local weights was
identified in the pilot model stores. GLM and TongGu remain review
candidates. A fair ranking requires independent labels for legible spans,
cut glyphs and uncertain characters, plus the same device and sampling
conditions. No external downloads or held-out pages were used.

## Cost and reproduction

**MEASURED, SUCIA.** One observation per view under concurrent load. These
are cost records, insufficient for speed rankings. BiMai includes loading.
Historical GLM and v6 loading boundaries are uncertain. CPU timings above
exclude a single initialization per process of 3.21 s for v6, 18.44 s for
GLM and 26.08 s for TongGu. CPU peak process working sets reported by
Windows were 6,691 MiB for GLM and 4,513 MiB for TongGu. The v6 memory
probe returned null. The two noise controls (Python arithmetic and
`ffprobe -version`) ranged from 163–235 ms and 68–967 ms across the CPU
runs. The startup probe alone varied more than tenfold.

The CPU v6 run used RapidOCR 3.9.2, ONNX Runtime 1.29.0, OpenCV 5.1.0
and the existing hash-checked R6 loader. All three sessions reported the
CPU provider. Capture raw predictions before vertical rendering, with two
intra-op threads, one inter-op thread and one OpenCV thread. The separate
GLM and TongGu processes used local safetensors, Transformers 5.3.0,
Torch 2.9.1+cpu, float32, three threads, the native chat template, the
`Text Recognition:` prompt and greedy decoding with the key/value cache
enabled. CPU inference had a 200 s process cap for v6 and 440 s per
generative reader. The pilot retained private inputs, inference drivers
and rows in its own ignored cache.

**MEASURED replay.** From the repository root, use Python 3.11+ and
Pillow (tested with 13.0.0). The command performs no inference. Supply
a private layout file, the directory of PNGs and an explicit list of
verified result files. Omitting result files and adding `--export` prepares
the lossless PNGs. Each invocation prints a fresh directory name under
`.filex-cache` containing a private `report.json`. Keep that directory local.

```powershell
python -B -m unittest pruebas.test_manuscritos_chino pruebas.test_evidencia_chino pruebas.test_chino_pp
python -B -m bench.scripts.manuscritos_chino --layout $layout --samples $samples --export
python -B -m bench.scripts.manuscritos_chino --layout $layout --samples $samples $rows
```

The layout JSON has `mixed` and `fragment` objects. Both supply `sample`
(an opaque ID), `original` (source path), `columns` (rightmost first) and
`edges` (one list of suspect sides per column). Add a `latin` rectangle
for the mixed page and a `tab` rectangle for the fragment. All rectangles
use half-open left, top, right, bottom bounds in the upright frame.
Input files are `<sample>.png` and `<sample>_ZH.png`. Use the exported PNG
stem as the row's `sample`, plus the encoded image `sha256`, literal `text`
and elapsed `ms`. v6 rows use the [evidence format](ocr-chinese-evidence.md)
with `variant` set to `v6-small`, `provider` and `boxes`. Text-only rows
supply `model`, `device` and an optional boolean `truncated`. Missing
metadata stays null. The synthetic controls exercise rotation, ambiguous
and altered crops, mixed assignments, repeated lines, empty detections,
clipped windows and stale inputs without private fixtures.
