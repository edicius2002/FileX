# `bench/salidas-quinto-punto/` — raw data of the order P3

**Agent P3** (C9 + C10 + C11 + C12). 21 August 2026.
Report: `bench/contrato-quinto-punto.md`.

**355 KB, all text.** The generated binary is **deleted**; down with the go
`sha256`, size and **the exact order that reproduces them**. Nothing here was written outside this directory: disposable work directories (`tmp/`) they are erased after each subcommand is finished, and the root of the repository was cleaned (`git status` without new files other than this order).

---

## Instruments

| File | Description |
|---|---|
| `medir_p5.py` | The measuring bank. **Copy adapted** of `bench/salidas-verificador-gs/medir_gs.py`, which is V1 and it's not touching: `coste`, `ordenes`, `fuga`, `multi`, `i9`, `familia`, `p9`, `v2`, `txtvacio`, `contrato53`, `fallos5`. Take it **the two noise witnesses** (monohile for drift, process release for level) |
| `txtvacio2.py` | Probe dedicated to the `txtwrite` that returns void: 250 runs × 3 routes (old library, file, current probe) on the same PDF |
| `fixtures/*.svg` | Three Hand-written Control SVGs I9: without `<text>`, text 2 characters and `text-anchor="middle"` |

## Results

| File | Contents | Report section |
|---|---|---|
| `coste_p5.json` | Point cyst 5: census 1/2/10/100/1000 inputs, `mtime` the directory, and the full contract in five configurations=15 | §2 |
| `ordenes39.json` | The **39 orders of the corrected gold standard** in disposable directory with census before/after. Positive points 5 and multi-ficher output count | §3 |
| `fuga.json` | The **two cases reproduced by E1** (DASH and `magick → .html`) with the verdict 4 points and the 5 | §3.1 |
| `multi.json` | Four outputs **legitimately multi-ficher** (HLS, sequence `%03d` FFmpeg, sequence `%d` of Ghostscript, DASH declared on the order) | §3.2 |
| `contrato53.json` | The 53 gold standard outputs by contract of **five** points, 2 engines × 2 census modes | §3.3 |
| `fallos5.json` | The 5 documented failures with the contract of five points, 2 engines. **12 of 12** | §3.3 |
| `i9.json` | Discrimination I9 on 6 cases and their cost per raster size, with comparison against `magick`. Medium=9 | §4 |
| `familia.json` | The 10 family members/controls “the container is correct and the content is not,” with which it catches them | §5 |
| `p9.json` | **32 actual OCR layers** (8 documents × 2 languages × 2 resolutions) and **19 legitimate text layers**, with the signs and the agreement `spa`/`eng` | §6 |
| `texto/*.txt` | The text extracted from each of the 32 OCR layers. It is what makes the §6 without re-passing the OCR | §6 |
| `v2.json` | The complete fidelity suite on the 53 outputs, **with and without V2**, with the detail by output | §7 |
| `txtvacio.json` | First tan: 60 runs × 3 PDF × 2 paths | §8 |
| `txtvacio2.json` | Decisive batch: **250 runs × 3 paths** on `corpus/pdf/tipico_texto.pdf` | §8 |

---

## Binaries erased, with their order of reproduction

Everyone regenerates from the repository. None of them are versioned.

| File | Bytes | `sha256` | Order exact |
|---|---:|---|---|
| `fixtures/e1_800.png` | 144 574 | `9921bc7b7e668cb5978c55509d1af90971162b21f111d5f348dbcb3dc0dd1833` | `magick -density 144 bench/salidas-aristas/c8/in/e1.svg -resize 800x400 fixtures/e1_800.png` |
| `fixtures/e1_1920.png` | 434 323 | `9bf84c98393d4c3d3ce8b3a61e82b404b7d233a490e92c3ffe37fb8ccf183ddc` | `magick -density 345 bench/salidas-aristas/c8/in/e1.svg -resize 1920x960 fixtures/e1_1920.png` |
| `fixtures/sin_texto.png`, `texto_corto.png`, `texto_medio.png` | 2 577 / 760 / 1 186 | — (preserved: 4,4 KB) | `python medir_p5.py i9` regenerates |
| `tmp/**` (32 PDF with OCR coating, 20 Sequence PNG, DASH and HLS segments, PDF manufactured) | ~9 MB | — | each subcommission of `medir_p5.py` creates them in `tmp/` and **erased them when the next one started**; none survive the batch |

**Full reproduction**, in this order and from `bench/salidas-quinto-punto/`:

```
python medir_p5.py coste        #  ~3 min
python medir_p5.py ordenes      #  ~2 min   (reejecuta las 39 ordenes del patron oro)
python medir_p5.py fuga         #  ~15 s
python medir_p5.py multi        #  ~30 s
python medir_p5.py i9           #  ~4 min
python medir_p5.py familia      #  ~1 min
python medir_p5.py p9           #  ~8 min   (32 pasadas de OCR con Ghostscript)
python medir_p5.py v2           #  ~2 min
python medir_p5.py contrato53   #  ~3 min
python medir_p5.py fallos5      #  ~20 s
python txtvacio2.py 250         #  ~4 min
```

`p9` needs to need `TESSDATA_PREFIX`; the bank fixed it **only in the environment of the child process**, pointing to `C:\Program Files\PDFgear\tessdata` (bring it in `eng` and
`spa`). **No system environment variable has been touched.**

## What this directory does NOT contain

- **No output from another agent.** It has not been written in `bench/salidas-aristas/` (read), not in `bench/salidas-referencia/` (gold standard), or in
  `bench/salidas-verificador-gs/` (harnesses of V1), nor in `corpus/`.
- **No master document** no report other than
  `bench/contrato-quinto-punto.md`.
