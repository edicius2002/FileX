# OCR degradation indicators and page segmentation (B7, B8)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/senal-severidad-y-psm.md)

worker1, lane GPU, round 12, `edicius2002/filex-gpu`. Rama a day with `main` (`ce1ad2d`), round 11 merged. **All MEASURED except where it is marked `PENDIENTE`.** Two rows, the two direct continuation of work of previous rounds.

- Raw data: `bench/salidas-severidad-y-curvatura/json/b7_cajas_rapidocr.json` ((new) and `bench/salidas-severidad-y-curvatura/json/b8_psm_sweep_deskew.json` (of the round 10, without repeating)
- New instrument: `b7_cajas_rapidocr.py`, reproducible — see `MANIFIESTO.md`

---

## 1 · B7 — the proxy of boxes YES covers the failure of RapidOCR, with a clean gap

### 1.1 Where did this stay

`bench/severidad-y-curvatura.md` §1 (round 10) found `razon = bytes_salida/bytes_referencia` with two clean gaps over 112 cells of Tesseract and RapidOCR — but **the 20 RapidOCR cells all fell into “normal”»**, with CER 0,2 to 88,6 %: Tesseract's signal was blind to the entire RapidOCR failure mode. The proxy of the
`bytes_esperados` without known truth, with **detector boxes** as a candidate already nominated.

### 1.2 The method

`bench/salidas-severidad-y-curvatura/b7_cajas_rapidocr.py` hook
`TextDetector.__call__` (same class, same technique as
`bench/salidas-presupuesto-vram/n31_fases_child.py` of the round 11 — the GPU already knows how to do this) about the **20 roughs of the round 8** (family `d4`, 200/280 dpi, base/deskew, without generating anything new), and registers by cell:
number of detected boxes and total area of boxes as percentage of the area of the image that reaches the network (**no** of the original PNG — is the area behind the cut/re-scalation, the same array whose cost measured `N31`).

GPU Lock taken for the entire batch, `.venv-ai`, RapidOCR PP-OCRv6 small + R6 (identical to the round 8), a single process (no need to restart between images: here is not measured VRAM, boxes and bytes are measured, determinists regardless of the status of the assignor).

### 1.3 The result — MEASURED: clean gap in `área de cajas`, and also in `n_cajas`

| signal | `escaneado_d4e` (4 cells, CER 49,7-88,6 %) | the rest (16 cells, CER 0,2-28,9 %) | hollow? |
|---|---:|---:|---|
| **box area / page area** | **4,28 % – 9,41 %** | **10,17 % – 13,05 %** | **Yes, clean: [9,41 ; 10,17], 0,76 points** |
| **number of boxes** | **2 – 9** | **10 – 13** | **Yes, clean between 9 and 10** |

**The 20 cells separate exactly in the same two classes that already mattered**: `escaneado_d4e` (the only document where RapidOCR fails really, per `bench/deskew-y-fidelidad.md` §1) remains on the bottom side in ANYWHERE of the two variants of the signal, without a single cell on horseback.
Candidate: `area_cajas_pct < 10` (or, cheaper, `n_cajas < 10` — the document has 12 real lines, `corpus-d4.md` §7.6) → severe.

### 1.4 The honest limit of this signal — MEASURE, and we have to say it

**It does not separate “very good” from “moderate” within the rest.** `escaneado_d4` (CER 18,5-28,9 %, the worst quality of the “normal” group has **10-13 boxes and 10,30-13,05 % area** — **the same range** that `escaneado_d4a/b/c` (CER 0,2-9,6 %, 12 boxes, 10,17-12,66 % the signal detects when the
**DETECTOR** stop finding the 12 real linens (which is just what happens to you `d4e`: 2-9 boxes instead of 12), but he's blind to the
**RECOGNIZER** reads a bad line that did detect well — which is exactly what degrades to `d4` compared with `d4a/b/c` (the intermediate rotation affects the legibility of character, not if the line is detected).

### 1.5 Verdict of B7

**There is a heuristic that covers the RapidOCR failure, and it is from the PAR×tarea, not universal — exactly as the pitfall predicted 78.**
`bytes/referencia` (Tesseract) and `área_cajas/área_página` (RapidOCR) **they're not the same formula**, cover different types of failure (inanition/alucination by output length against detector collapse), and neither has been tested on the other's engine. **What Is Generalizing is PROCEDURES**: hook the engine detection stage, measure something that the engine already calculates without needing known truth (boxes, in this case),
and search for the gap before posting a threshold (pitfall 51) — that worked twice.

**Not tested** if `área_cajas` from RapidOCR generalizes a document outside the family `d4`, or if Tesseract has an equivalent proxy via its own TSV/hOCR box. **PENDING**, and non-trivial cost (required additional corpus for RapidOCR and a new instrumentation for Tesseract).

---

## 2 · B8 — the sweep of `--psm` Closed since round 10, without repeating

### 2.1 What this commission asked, and what already exists

The order asks to sweep `--psm 6` and `--psm 11` on the three catastrophic cells of `-deskew` (`d4`@200, `d4c`@200, `d4c`@280, Tesseract `psm 3`,
`rc=0`, 0 bytes). **This was done in the round 10** —as an optional “if there is no time” part—and **with one more room cell** (also `d4`@280, that in the round 8 it wasn't the most catastrophic but it shares the same mechanism): `bench/salidas-severidad-y-curvatura/b8_psm_sweep_deskew.py`, quoted in `bench/severidad-y-curvatura.md` §3.

**Outcome, already published and not repeated**: the **12 cells** (4 documents × 3 `--psm`) give **0 bytes, `rc=0`**, without exception ESTADO-Y-REPARTO.md from then on it was not updated to reflect this closure because it was not the focus of the round 10 — **corrected here** (§4).

### 2.2 Verification that the result remains valid

The script was re-readed and its output (`json/b8_psm_sweep_deskew.json`, versioned from the round 10) instead of repeating the batch: the three parameters —`spa`,
`TESSDATA_PREFIX` of PDFgear, the same 4 rasters `img/`— are determinists and Tesseract's determinism was already demonstrated in this family (20/20 in the round 8). There is no reason to doubt the number or to spend time on repeating it.

**Conclusion, without change regarding the round 10**: it is not "thing of `psm 3`»;
**is Tesseract in general** about these unscrewed sters, in the three real classes of behavior (`k-oem-acantilados.md` §B24: auto-layout, single block, scattered `B8` in the missing part.

### 2.3 The corpus de R1 — declared, unmade

**Not addressed, and remains unpriored.** The state is identical to that of the rounds 8 and 10: **21 of 23 PDF of the corpus are “one image to a full page»**, 1 has no image (`tipico_texto.pdf`), and **0 represent the other three PENDING cases R1** (several images, partial image, mixed text+ scan). Build three new documents that represent these cases with care — not as hasty filling — is work
of the corpus (as B15/B21 in his day) and not coupo in this round, which was dedicated to the proxy B7. **PENDING**, for the exact reason: it remains expensive and still has no time.

---

## 3 · State of the machine and the four statements

- **Interpreter**: `.venv-ai` (Windows, Python, torch 2.6.0+available for `b7_cajas_rapidocr.py` (needs to need `rapidocr`); `.venv-mcp-filex` (Windows, Python 3.11.9) for the suite and `ci/integridad.py`.
- **Environment**: GPU cleans when you start and finish (freelock, ~9,3 GB free 12 288, desk base line ~2 700-2 900 MiB). The lock was once taken for the sieve `b7_cajas_rapidocr.py` (20 cells, one process, without rebooting between images because VRAM is not measured here) and released upon completion. `docker info` check BEFORE the suite (the commission was warning of two falls this week): **up**. worker2 in the
  round 12 CPU lane fixing `N30`+`C45`, without touching the card.
- **What was left out of it**: if `área_cajas` generalizes outside the family `d4` or Tesseract via its own TSV/hOCR (§1.5, PENDING); the corpus of the three cases R1 without representative (§2.3, declared, not tried, same motive as in previous rounds).
- **It didn't touch** no worker2 file (`verificador.py`, `motores.py`,
  `api.py`, `nucleo.py`, `huella.py`, `sondeo.py`, `confinamiento.py`).
  **`N30` it's not mine** — see §4 about your fault in the suite.

## 4 · Verification

- `docker info`: checked before the suite (the commission was warning of two falls this week) — **up**.
- `ci/integridad.py`: **`Todo en orden`** (`.venv-mcp-filex`, Python 3.11.9).
  This report was recorded in `ESTADO-Y-REPARTO.md` (B7 and B8, 🟡→🟢 both) and the emoji count corrected: `6 ⚫ · 6 🔴 · 9 🟡 · 97 🟢` →
  `6 ⚫ · 6 🔴 · 7 🟡 · 99 🟢`.
- `pytest pruebas/ -q`: **457 passed, 3 skipped, 3 failed, 130 subtests** in 213,4 s (`.venv-mcp-filex`, Windows, Python 3.11.9). **worker2 ran in parallel, throughout the batch, a `pytest` DIRIGIDA
  `test_cerrojo.py` + `test_cancelacion_procesos.py::…test_un_working_…` (fixing `N30`) — confirmed with `wmic process ... get CommandLine`, not deduced — so slowness (213 compared with the ~160 of a quiet machine) is of **containment of real lock, not only CPU**: these tests take mutex and lock files that are from MÁQUINA, not process.
  **The 3 faults, none of mine** (`git status --porcelain -- filex/ pruebas/` empty this round — I didn't touch any files from those two directories):
  - `test_cancelacion.py::ContenedorReal::test_cancelar_mata_el_contenedor_y_no_solo_el_cliente` and `test_cancelacion_procesos.py::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra` — same pair of round 8 (pitfall 101): pass the 2 in isolation (`2 passed in 4,54 s`) just finished the complete suite.
  - `test_watcher_n.py::CerrojoPosix::test_proc_ve_al_escritor_y_replace_no` — **new, infrastructure, not code**: `rc=4294967295`,
    *`Wsl/Service/E_UNEXPECTED`*. `wsl.exe -e echo ok` I was just answering normal after, and the test **it's all alone** (`1 passed in 1,19 s`): the service WSL2 had a transient failure during the most charged batch of the session (coincided with the notice of the order that Docker fell twice this week without notice — here is WSL, same unstable infrastructure pattern under load, not related to `N30`).

## 5 · Files from this session

- `bench/salidas-severidad-y-curvatura/b7_cajas_rapidocr.py` — new,
  `json/b7_cajas_rapidocr.json` (20 cells).
- `bench/senal-severidad-y-psm.md` — this report.

**Committed in `edicius2002/filex-gpu`. No PR has been pushed or opened.**
