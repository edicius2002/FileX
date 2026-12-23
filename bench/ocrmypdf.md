# OCRmyPDF preprocessing under WSL

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/ocrmypdf.md)

Agent A `AGENTES-PRUEBAS-PENDIENTES.md` §4.1. Environment: WSL2 / Ubuntu 26.04 LTS (2 vCPU, 1,9 GiB per user decision in your `.wslconfig`). No GPU: OCRmyPDF is CPU.

**The hole that was meant to be covered:** in the variant of difficulty 3 3 tested OCR engines failed (RapidOCR 65,8 %, PaddleOCR 75,9 %, EasyOCR 57,0 % the hypothesis was that the preprocessing of OCRmyPDF (`--deskew`, `--clean`, `--remove-background`,
`--rotate-pages`) rescue the document.

> **Result in a line:** the preprocessing of OCRmyPDF **don't rescue anything** — two of their four flags are broken or inert in this version, but when they mount the controls to prove it, something else came up: **the difficulty 3 yes, it is solved, with CER 2,5 %, and what blocked it was the measurement harness itself**, that rastered 200 dpi an original 100 dpi. The finding is not of catalogue or preprocessing: it is that **the
> rasterization resolution is a first order parameter and was badly fixed.**

Reproductible with numbered scripts `bench/salidas-ocrmypdf/` (00 → 71) and its
`logs/`.

---

## 1. What was installed and how much he occupied

**It was already installed** of an earlier attempt on this same task (20/08 09:49). There was no need to install anything; directories `bench/salidas-ocrmypdf/{img,logs}` they were empty, so the previous attempt had not **nothing profitable** except the WSL packages themselves.

| Component | Version |
|---|---|
| ocrmypdf | 16.13.0+dfsg1 |
| tesseract | 5.5.0 (leptonica 1.86.0) |
| tessdata | `eng`, `spa`, `osd` |
| unpaper | 7.0.0 |
| Ghostscript | 10.06.0 |
| pngquant | 4.0.3 |

Cost on disk (`71_disco.sh`):

| Measured | Size |
|---|---:|
| The 11 direct packages (`dpkg Installed-Size`) | **25,1 MB** |
| Findings **complete** of units (302 packages) | **502 MB** |
| `/usr/share/tesseract-ocr` (models) | 17 MB |
| `/usr/lib/python3/dist-packages/ocrmypdf` | 1,4 MB |
| `/usr/bin/unpaper` | 80 KB |

The 502 MB match the tab estimate. Eye: much is Ghostscript + Python + Qt/image that a desktop Ubuntu already has; in a clean container the actual cost round that figure.

## 2. Started?

Yes. `ocrmypdf -l spa --force-ocr corpus/escaneado_d3.pdf out.pdf` end up with rc=0 in ~1,5 s.

Three notices/falls that do matter for integration:

1. **`--remove-background` does not exist.** It's not a bug in the environment, it's dead code:
   ```
   File "/usr/lib/python3/dist-packages/ocrmypdf/_pipeline.py", line 576,
       in preprocess_remove_background
     raise NotImplementedError("--remove-background is temporarily not implemented")
   NotImplementedError: --remove-background is temporarily not implemented
   ```
   Abort with rc=15 in the 4 variants. The flag remains announced in `--help`.

2. **Ghostscript permanent warning** in each invocation:
   `Ghostscript 10.6.x contains JPEG encoding errors that may corrupt images. OCRmyPDF will attempt to mitigate, but this version is strongly not recommended.` — Ubuntu 26.04 bring gs 10.06.0, which is at the same time the latest version and which OCRmyPDF unites. There is no clean output by apt.

3. **`--deskew` it's a non-op** (see §3.2). It doesn't fail: return 0,000° always.

## 3. Precision

Reference (idéntica in the 4 variants), 79 standardized characters:
`DOCUMENTO ESCANEADO / Texto que solo existe como pixeles. / Debe recuperarse con OCR.` Metric: `bench/scripts/ocr_eval.py`, the same phase 2.

### 3.1 Phase 2 — OCRmyPDF as a full engine (baseline)

CER % / editing distance. Real motor: Tesseract 5.5 on CPU.

| recipe | pathologico | d1 | d2 | **d3** |
|---|---:|---:|---:|---:|
| `--force-ocr` (base) | 0,0 % / 0 | 0,0 % / 0 | 30,4 % / 24 | **100,0 % / 79** |
| `+ --deskew` | 0,0 % / 0 | 0,0 % / 0 | 30,4 % / 24 | **100,0 % / 79** |
| `+ --clean-final` | 0,0 % / 0 | 0,0 % / 0 | 30,4 % / 24 | **100,0 % / 79** |
| `+ --rotate-pages` | 0,0 % / 0 | 0,0 % / 0 | 30,4 % / 24 | **100,0 % / 79** |
| `+ los tres juntos` | 0,0 % / 0 | 0,0 % / 0 | 30,4 % / 24 | **100,0 % / 79** |
| `+ --oversample 300` | 0,0 % / 0 | 0,0 % / 0 | 0,0 % / 0 | 78,5 % / 62 |
| `+ --oversample 400` | 0,0 % / 0 | 0,0 % / 0 | 0,0 % / 0 | 100,0 % / 79 |
| `+ --remove-background` | — | — | — | **does not run (rc=15)** |
| `--clean-final --unpaper-args` aggressive | — | — | 100,0 % / 79 | 100,0 % / 79 |

As expected, **he won't win**: is perfect until d1, degraded in d2 and in d3 the sidecar departs **literally empty** (CER 100 %). With `--oversample 300` get out 23 characters of garbage (`RES E o) 14? Y A o | U % 4 ó ñ e A 3`), it's worse than not to get anything out.

Detail no menor: Force unpaper with its real filters (`--unpaper-args` without
`--no-grayfilter --no-blackfilter`) **destroys** the page — d2 passes from 30,4 % to 100 % of CER.

### 3.2 Why flags do nothing — check pixel to pixel

I compared the PNG rasterized from each recipe against the `base` (RMSE, `magick compare`):

| recipe | d3 | d2 | pathologico |
|---|---:|---:|---:|
| `--deskew` | **0** | **0** | **0** |
| `--clean-final` | **0** | **0** | 434 |
| `--rotate-pages` | **0** | **0** | **0** |
| `--oversample 300` | 1547 | 1186 | 732 |

That is: **`--deskew`, `--clean-final` and `--rotate-pages` produces a bit-to-bit output image identical to not using them**. The verbous logs (`logs/12_diagnostico.log`) explain each case:

- **`--deskew` → `Deskew angle: 0.000`.** OCRmyPDF delegates to
  `ocrmypdf/_exec/tesseract.py::get_deskew`, # That's what he's throwing `tesseract --psm 2` and set the field `Deskew angle`. **Critical control** (`14_control_deskew.sh`): on a synthetic page *sharp, high contrast, 300 dpi, turned exactly 5°*, `tesseract --psm 2` returns:
  ```
  Orientation: 0
  WritingDirection: 0
  TextlineOrder: 2
  Deskew angle: 0.0000
  ```
  It's not that d3 is too bad: **the `--deskew` OCRmyPDF with the Tesseract default engine does not correct thin tilt, never.** The `-deskew 40%` ImageMagick, instead, finds and corrects the angle in the 4 variants.

- **`--clean-final`.** OCRmyPDF calls for a paper deactivating precisely the filters that would clean noise:
  `unpaper --layout none --mask-scan-size 100 --no-border-align --no-mask-center --no-grayfilter --no-blackfilter --no-deskew`. About gaussian noise in JPEG q25 that is a non-op. Hand-activating destroys the text (§3.1).

- **`--rotate-pages`.** It works properly and decides well: `page is facing ⇧, confidence 1.19 - no change`. Just handle multiples of 90°, there's nothing to rotate here, so your contribution is zero by design.

- **`--oversample`** is the only flag with measurable effect on the image. And it is exactly the cheap hypothesis of the phase 4: re-rasterize other dpi.

### 3.3 Phase 3 — the main test: OCRmyPDF as preprocessor

PDF outputs of each rasterized recipe to **200 dpi in gray scale** —identical to the way the images of the phase were generated 2— and passed by RapidOCR (`.venv-ai`) and PaddleOCR (`.venv-paddle`), with the same motor configuration as `bench/scripts/ocr_motor.py`.

**Validation of control:** `ctrlppp200` = Original PDF without touching, rasterized to 200 dpi.
Play the published brands **exactly**, 4 of 4: RapidOCR d2 1,3 % / d3 65,8 %;
PaddleOCR d2 0,0 % / d3 75,9 %. The measuring chain is faithful.

CER %, RapidOCR:

| recipe | pathologico | d1 | d2 | **d3** |
|---|---:|---:|---:|---:|
| **ctrlppp200 (mark)** | 1,3 | 0,0 | **1,3** | **65,8** |
| base (OCRmyPDF without flags) | 1,3 | 0,0 | 44,3 | 73,4 |
| `--deskew` | 1,3 | 0,0 | 44,3 | 73,4 |
| `--clean-final` | 1,3 | 0,0 | 44,3 | 73,4 |
| `--rotate-pages` | 1,3 | 0,0 | 44,3 | 73,4 |
| the three of us together | 1,3 | 0,0 | 44,3 | 73,4 |
| `--oversample 300` | 1,3 | 0,0 | 1,3 | **58,2** |
| `--oversample 400` | 1,3 | 0,0 | 1,3 | 59,5 |
| deskew magick (without OCRmyPDF) | 1,3 | 0,0 | 0,0 | 73,4 |

CER %, PaddleOCR:

| recipe | pathologico | d1 | d2 | **d3** |
|---|---:|---:|---:|---:|
| **ctrlppp200 (mark)** | 0,0 | 0,0 | 0,0 | **75,9** |
| base and **all** preprocessed recipes | 0,0 | 0,0 | 0,0 | **75,9** |
| `--oversample 300 / 400` | 0,0 | 0,0 | 0,0 | 75,9 |
| **deskew magick (without OCRmyPDF)** | 0,0 | 0,0 | 0,0 | **20,3** |

**Response to the specific question of the task:**

- ¿Lower the 65,8 % of RapidOCR in d3? Marginally, **to 58,2 %**, and only with
  `--oversample`, that is not preprocessed but re-rasterization.
- ¿Lower the 75,9 % of PaddleOCR? **No, not a point.** All the preprocessed flags give 75,9 % precisely because, as evidenced §3.2, they don't alter the image.
- **Worse still: the pass by OCRmyPDF *degraded*.** RapidOCR in d2 pass from 1,3 % to 44,3 % of CER only by going through the cycle→JPEG q95→Ghostscript→PDF/A by OCRmyPDF. Its passage is not neutral.
- The only preprocessed that does help —`magick -deskew`, 20,3 % in PaddleOCR— **it's not OCRmyPDF**, and it's just what OCRmyPDF doesn't know how to do.

### 3.4 Phase 4 — isolate the cause: dpi matrix × deskew

On the **Original PDF**, without OCRmyPDF by means `escaneado_d3` (original: 100 dpi, tilted 5°, cross-check 38–72 %, JPEG q25):

| rasterization dpi | RapidOCR | RapidOCR +deskew | **PaddleOCR** | PaddleOCR +deskew |
|---|---:|---:|---:|---:|
| 75 | 75,9 | **53,2** | 11,4 | 10,1 |
| **100 (native)** | 77,2 | 54,4 | **2,5** | 3,8 |
| 125 | 75,9 | 77,2 | 5,1 | **2,5** |
| 150 | 75,9 | 77,2 | 31,6 | 5,1 |
| 175 | 75,9 | 75,9 | 75,9 | **2,5** |
| **200 ← the harness** | **65,8** | 73,4 | **75,9** | 20,3 |
| 250 | 70,9 | 72,2 | 75,9 | 55,7 |
| 300 | 77,2 | 75,9 | 75,9 | 58,2 |
| image embedded, **without rasterization** | 77,2 | — | **2,5** | — |

Text really recovered by PaddleOCR in d3:

| condition | output | CER |
|---|---|---:|
| 200 dpi (the mark) | `DOCUMENTO ESCANEADO` | 75,9 % |
| **100 dpi (native)** | `DOCUMENTO ESCANEADO Texto que sola existe como pikeles. Debe recuperarse con OCR.` | **2,5 %** |
| image embedded such as | identical to the previous | **2,5 %** |
| 200 dpi + deskew magick | `DOCUMENTO ESCANEADO texto que solo existe como uperarse con OCR` | 20,3 % |

Two mistakes of a character (`solo`→`sola`, `pixeles`→`pikeles`) on 79. The document "no one solved" **it's solved and perfectly readable**. Confirmed three times independently (`ctrlppp100`, `m_ppp100`, `nat`), with identical output.

**Diagnosis of the cause.** The gain is not from the preprocessed:

1. **Practically all the gain is not to oversample.** To native ppps, the deskew no longer brings anything (2,5 % without him, 3,8 % with him): the resolution explains the 73,4 recovered CER points, and preprocessed, zero. The arne of the phase 2 I was rasterization 200 dpi a PDF whose image is embedded 100 dpi: one **×2 interpolation** which converts the JPEG q25 grain into smudges of a stroke and plunges the detector.
   Rasterization native ppps (or simply extracting the embedded image) carries PaddleOCR from 75,9 % to 2,5 %. Cost: zero — it's *less* task.
2. **The actual deskew provides robustness, not the minimum.** `magick -deskew 40%` lower the 200 dpi 75,9 % to 20,3 % and flatten the curve: with deskew, PaddleOCR keeps ≤5,1 % between 75 and 175 dpi, while without him he collapses suddenly from 150 dpi. It is the insurance against choosing dpi bad, not the source of profit.
3. **None of this is provided by OCRmyPDF.** Your `--deskew` it's inert and its `--oversample` goes in the opposite direction (sube dpi, which is just what hurts).

**Motor asymmetry, which is a separate finding:** RapidOCR **does not resolve d3 to any resolution** (better case 53,2 % to 75 dpi + deskew). PaddleOCR yes, with soot. It is not a preprocessed problem but model: RapidOCR runs PP-OCRv5 *mobile*, PaddleOCR runs PP-OCRv6 *medium*. In severe degradation the difference is that it separates "iligible" from "legiable"".

## 4. Speed

n=9, median, inside WSL on its native FS (`~/ocrx`). All `SUCIA` by active remote desktop session (GPU topics 26–44 %); is structural, and in any case OCRmyPDF does not use GPU, so it only affects the containment of CPU.

| task | median | range |
|---|---:|---|
| d3 `--force-ocr` (base) | **1 480 ms** | 1 120–1 781 |
| d3 `--deskew` | 1 671 ms | 1 503–1 751 |
| d3 `--clean-final` | 2 095 ms | 1 551–2 660 |
| d3 `--rotate-pages` | 4 645 ms | 3 964–5 964 |
| d3 `--oversample 300` | 8 247 ms | 7 661–10 867 |
| d3 deskew+clean+rotate | 5 914 ms | 5 423–7 376 |
| pathologico (8,5 MB) base | 7 150 ms | 5 441–7 572 |
| tipico_texto `--skip-text` | 956 ms | 717–10 490 |

**Cost measured of flags that do nothing:** `--rotate-pages` triple time (1 480 → 4 645 ms) to decide "no change"; the complete package quadrupled it (5 914 ms) without changing a single pixel output.

Invocated **from Windows** via `wsl.exe`, that is what FileX would pay (arnés)
`bench/lib/harness.sh`, n=9):

| task | median | tag |
|---|---:|---|
| `wsl -- ocrmypdf --version` (cost of the bridge) | 625 ms | DIRTY (picture 44 %) |
| `wsl -- ocrmypdf` d3, entrance `/mnt/d` | **2 181 ms** | DIRTY (picture 26 %) |
| `wsl -- ocrmypdf` d3, entry to FS native | **1 832 ms** | DIRTY (picture 27 %) |
| `magick -density 100` d3 (native Windows) | **544 ms** | DIRTY (picture 26 %) |
| `magick -density 100 -deskew 40%` d3 (native Windows) | **1 635 ms** | DIRTY (picture 28 %) |

On the **known pitfall `/mnt/d`**: within WSL, d3 costs 1 480 ms in `~` and 1 299 ms in `/mnt/d`; pathologico (8,5 MB) 7 150 ms in `~` and 5 708 ms in
`/mnt/d`. **With files of this size penalizing `/mnt/d` it does not manifest** — it's buried under the ~430 ms of booting of Python and the work of Tesseract. From Windows it is seen: 2 181 ms (`/mnt/d`) compared with 1 832 ms (FS native), ~350 ms. Still, everything was measured in the native FS by precaution.

## 5. VRAM of peak

**It does not apply to OCRmyPDF: it is 100 % CPU** (Tesseract without compiling against GPU). It was not measured, and the GPU lock was not taken for the phases 1 and 2.

It was measured, and documented here because it is the cost of the chain composed of the phase 3 (GPU lock acquired and released in `31_run_ocr.sh` and `42_run_matriz.sh`):

| engine | VRAM base | peak | cost |
|---|---:|---:|---:|
| RapidOCR CUDA | 1 632 MiB | 4 047 MiB | **2 415 MiB** |
| PaddleOCR CUDA | 1 640 MiB | 12 025 MiB | **10 385 MiB** |

**Notice for FileX:** PaddleOCR arrived **12 025 MiB on 12 288 MiB available** — to 263 MiB to exhaust the card. The beak is caused by large images of the control matrix (3 882×5 100 to 600 dpi, that PaddleOCR re-sects it only by overcoming `max_side_limit=4000`).
Strengthen the conclusion of §3.4 from another angle: **rasterization above what is needed not only makes the precision worse, almost tomb the GPU.**

## 6. Cold charge compared with hot

| measured | time |
|---|---:|
| d3 `--force-ocr` cold (first invocation) | **2 871 ms** |
| d3 `--force-ocr` hot (second) | **1 592 ms** |
| fixed cost of start: `ocrmypdf --version`, without work | **434 ms** |

The cold differential→hot is ~1 280 ms (Python import, `libgs`, tessdata
`spa`+`osd` from disk). It was not possible to purge `/proc/sys/vm/drop_caches` (without a password-free sweat, so the "cold" is that of a page cache already warm: **the real cold of a machine starter will be greater**.

The **floor 434 ms by invocation** is relevant to FileX: OCRmyPDF is a single-shooting process, without server mode 500 documents are 500 Python boots.
Compare with RapidOCR/PaddleOCR, which pay the charge once (21–52 s RapidOCR, 34–168 s PaddleOCR cold the first time) and then amortize.

## 7. Verification `.venv-ai` (rule 3)

After all the work:

```
torch 2.6.0+cu124
cuda_disponible True
dispositivo NVIDIA GeForce RTX 3060
```

`.venv-paddle`: `paddle 3.2.0`, `compilado_con_cuda True`, `gpus 1`.
Freed GPU Lock. **Nothing was installed in any venv** — only executed.
All the installed lives in the WSL namespace, already present before beginning.

## 8. Verdict

### ¿OCRmyPDF enters FileX? Not as a preprocessor. Maybe as a PDF/A packager.

**As a preprocessor of OCR: NO.** It is the direct answer to the question of the task, and not by means of CER but by construction:

- `--remove-background`: `NotImplementedError`. Does not exist.
- `--deskew`: inert `tesseract --psm 2`, which returns `Deskew angle: 0.0000` even on a perfect synthetic page spin 5° exact.
- `--clean-final`: called with the deactivated useful filters; activate them destroys the text.
- `--rotate-pages`: correct but only multiples of 90°, irrelevant here, and it costs ×3.
- Neto: **output image identical bit to bit** in d1–d3, and CER of the chain identical to not using it — when not worse (RapidOCR d2: 1,3 % → 44,3 %).

Of the four flags that motivated the test, **one is unimplemented, one is a non-op, one is inapplicable and the fourth one hurts if it is given power.**

**As a motor: NO**, as planned 100 % in d3 (side empty).

**As a PDF/A packager with a text layer: YES, with reservations.** It's the only thing that does good and that no other component of the bank does: input PDF → PDF/A-2b with a snug text layer, `--skip-text` not to step on the existing text, sidecar `.txt`. If FileX needs to issue *PDFs* (not only extracted text), OCRmyPDF is the tool, and the engine plugin would allow you to plug PaddleOCR instead of Tesseract
integration: 502 MB, WSL or container, ~430 ms of start per document, and a Ghostscript permanent notice `stderr` that's the part that's got to be filtered **it doesn't touch the gap 5**.

### The conclusion is NOT "add OCRmyPDF" or "add a preprocessed stage"

It's the third option, which wasn't in the script:

> **FileX should choose the rasterization resolution from the actual ppps of the embedded image, and by default NOT oversample.**

This is an architectural finding, and it is cheaper than the two alternatives:

- **It's a decision, not a stage.** It doesn't add a binary, not a dependency, or a pass of image. It's read the ppps of the `XObject` of the PDF and not multiply them
  *less* CPU that is done now, and less VRAM (§5).
- **Its effect is of another order of magnitude.** PaddleOCR in difficulty 3: **75,9 % → 2,5 % of CER**. The best real preprocessed measured (`magick -deskew`) reaches 20,3 %. The correct resolution wins the best preprocessed by eight times.
- **Optimal road, also known:** for a single scanned image PDF, the best result is obtained **extracting the embedded image without rasterization at all** (`pdfimages -png`) — 2,5 % CER, without Ghostscript, without interpolation and without deciding dpi.

**A cheap deskew does deserve to enter, but as a second dish.** `magick -deskew 40%` (1 635 ms in native Windows, without WSL) does not improve the optimal, but **flatten the curve**: with deskew, PaddleOCR is still ≤5,1 % CER between 75 and 175 dpi; without him he collapses 75,9 % starting at 150. It is the security net for when the PDF's declared ppps lie or cannot be read. It is a call to ImageMagick, already present in the project — **no
justifies bringing OCRmyPDF or WSL.**

### Consequences for `HUECOS.md` hollow 5

**The gap 5 it is reopened, but for a different reason than it was sought, and the figures of the phase need to be revised 2.** Difficulty marks 3 (RapidOCR 65,8 %, PaddleOCR 75,9 %, EasyOCR 57,0 %) **do not measure the engines' ability to a degraded document**:
they measure a lot of a ×2 of interpolation introduced by harness. `ctrlppp200` reproduces those marks exactly (4 of 4), so the chain is faithful and the bias is located. **Recommendation: repeat phase 2 rasterization native ppps**, with what the conclusion "no one solves the difficulty 3" it happens to be "PaddleOCR solves it with 2,5 % of CER; RapidOCR does not solve it to any resolution" — which also gives a real criterion
engine selection for FileX.

---

## Files

Scripts (execute in order), in `bench/salidas-ocrmypdf/`:

| script | what it does |
|---|---|
| `00_entorno.sh` | version and size inventory installed (WSL) |
| `10_recetas.sh` | 11 recipes × 4 variants → preprocessed steelcars + PDF (WSL) |
| `11_inspeccion.sh` | exact error `--remove-background` and raw texts |
| `12_porque_no_cambia.sh` | traces `-v 1`: deskew 0,000 / unpaper command line |
| `13_deskew_unpaper.sh` | source `preprocess_deskew` + aggressive paper |
| `14_control_deskew.sh` | **control**: page synthetical spinning 5° |
| `20/21_rasterizar*.sh` | get the WSL PDFs and rasterizes 200 dpi + dpi controls |
| `30_ocr_cadena.py` | pass the images by RapidOCR/PaddleOCR and calculate CER |
| `31_run_ocr.sh` | phase 3 with GPU lock |
| `40/41_*.sh` | dpi × deskew matrix + image extraction embedded |
| `42_run_matriz.sh` | phase 4 with GPU lock |
| `50_velocidad.sh` | median n=9 inside WSL, cold/heat, `/mnt/d` |
| `60_tablas.py`, `61_cer_motor.sh` | CER tables |
| `70_cierre.sh`, `71_disco.sh` | cost on disk, WSL bridge, venvs verification |

Outputs: `pdf/` (41 PDF of OCRmyPDF + `pdf/ctrl/` with the originals), `img/` (65 PNG a 200 dpi),
`img2/` (69 PNG of the dpi matrix × deskew), `sidecar/` (text by Tesseract),
`texto/` (RapidOCR/PaddleOCR text + `*_cer.json`), `logs/` (all traces).
