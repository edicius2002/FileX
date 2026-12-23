# OCR integration, accuracy, and performance

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/PLAN-OCR-GPU.md)

The local OCR pilot was updated on 23 December 2026 using [v0.1.0](https://github.com/edicius2002/FileX/tree/v0.1.0) as its baseline. The [user guide](GUIA-DE-USO.md#6-experimental-ocr) explains how to extract text with `filex ocr`. This pilot evaluated reference pages separately from the 232 conversion entries in that baseline. Accuracy and speed on other machines remain unverified.

## Comparing engines on the same input

We ran each configuration once under concurrent load. All 20 SHA-256 digests matched across the five runs. Ghostscript 10.08.0 rasterized the first page of each PDF at its native resolution. The [B11 index](bench/salidas-ocr-produccion/img_b11/indice.json) contains 21 documents. We excluded `tipico_texto` because it lacked a reliable reference.

[Character error rate (CER)](bench/metrica-ocr.md) divides the edit distance by the character count of the normalized reference text, retaining accents. We report the mean across pages. Lower values indicate greater accuracy.

| Engine | Device | Pages | Mean CER | Median time per page | Worker startup |
|---|---|---:|---:|---:|---:|
| RapidOCR 3.9.2, ONNX Runtime 1.29.0 | CUDA | 20 | 9,00 % | 379 ms | 1,82 s |
| RapidOCR 3.9.2, ONNX Runtime 1.29.0 | CPU | 20 | 9,01 % | 1.267 ms | 1,37 s |
| PaddleOCR 3.8.0, PaddlePaddle 3.3.1 | CPU | 20 | 10,37 % | 5.818 ms | 3,62 s |
| EasyOCR 1.7.2, PyTorch 2.9.1 | CPU | 20 | 26,16 % | 6.241 ms | 9,75 s |
| Tesseract 5.5.0, spa+eng | CPU | 20 | 26,91 % | 489 ms | 0,13 s |

The time per page includes communication with the worker and the first inference of the lot. Excludes the start, rasterization and calculation of the metric. Tesseract launches an executable per page. RapidOCR median reason was 3,35× in favor of CUDA. In short documents the start weights.
The sample does not allow to promise that acceleration in total time.

RapidOCR and PaddleOCR obtained zero CER in the three historical controls.
In difficult leaves the choice depends on the document. These are percentages of CER.

| Sample | RapidOCR CUDA | RapidOCR CPU | PaddleOCR | EasyOCR | Tesseract |
|---|---:|---:|---:|---:|---:|
| escaneado_d4a | 7,4 | 7,4 | 0,2 | 0,3 | 0,2 |
| escaneado_d4e | 77,5 | 77,5 | 80,9 | 72,8 | 100 |
| escaneado_d4f | 15,9 | 15,9 | 0,5 | 17,6 | 2,0 |
| realista_d5e | 34,2 | 34,2 | 34,2 | 38,4 | 90,4 |

**Pilot decision.** Use RapidOCR Small + R6 by default. Keep the motor manual choice. Automatic detection of difficult pages requires other tests. The CER is only known if there is a reference transcript.

## How to repeat the tests

After preparing the environments and obtaining the corpus of Git LFS, it runs from the clone root in PowerShell. Each JSON report includes hashes and metrics per sample.
The Comparator accepts `--repeticiones 3` to repeat each page in the same process.

```powershell
$py = ".\.venv-motores\python.exe"
& $py -X utf8 scripts/comparar_ocr.py --completo --motor rapidocr=.venv-ocr/Scripts/python.exe --motor tesseract=.venv-ocr-tess/Scripts/python.exe --motor easyocr=.venv-ocr-easy/Scripts/python.exe --motor paddleocr=.venv-ocr-paddle/Scripts/python.exe
& $py -X utf8 scripts/comparar_ocr.py --completo --dispositivo cuda --motor rapidocr=.venv-ocr/Scripts/python.exe
& $py -X utf8 -m unittest pruebas.test_ocr pruebas.test_ocr_motores pruebas.test_hito6
```

### Compare the three engines with CUDA

The figures in the first EasyOCR and PaddleOCR table correspond to CPU. To compare the three GPU implementations, different environments are used, the same weights as on CPU and the clone comparison. CLI supports the three engines with the same weights
`--dispositivo cuda`. The automatic selection of CUDA is preserved for RapidOCR.
Tesseract 5.5.0 remains as control on CPU.

In Windows, first prepares the environments of the [guide](GUIA-DE-USO.md#6-experimental-ocr).
The following preparers read the local models and leave the CPU environments intact. They require additional downloads of several GB.

```powershell
.\scripts\preparar-easy-gpu.ps1
.\scripts\preparar-paddle-gpu.ps1
$py = ".\.venv-motores\python.exe"
& $py -X utf8 scripts/comparar_ocr.py --completo --dispositivo cuda --repeticiones 3 --esperar-gpu 300 --motor rapidocr=.venv-ocr/Scripts/python.exe --motor easyocr=.venv-ocr-easy-gpu/Scripts/python.exe --motor paddleocr=.venv-ocr-paddle-gpu/Scripts/python.exe
```

The comparer processes the engines one by one. Wait until the time indicated in seconds by motor to obtain the lock and check the free memory.
Check the admission of the larger image before loading weights. Demand the requested provider in each reading. If any combination fails, the process ends with code other than zero `completo` only covers the selected selection. To compare machines, check the prints by document, because CUDA first processes the larger images. The optional filter
`--max-mpx 2.5` excludes `escaneado_d4f`. Apply the same filter to all pasts you want to compare.

The median, p95 and the first reading are reported separately. The p95 uses the nearest range. The three readings of each page share process.
The field `pico_asignado_mib` comes from the PyTorch or Paddle tensor counter and excludes the memory that the driver and other libraries manage on their own. A zero value does not credit the use of GPU.

### RapidOCR Profile

To check the actual provider, provide a readable text image.
The probe instrumentalizes the RapidOCR sessions 3.9.2 in a temporary process and counts the nodes of the profile of ONNX Runtime. It does not retain the text or profile.

```powershell
& $py -X utf8 scripts/sondar_ocr_cuda.py pagina.png
```

In the PNG control `escaneado_d1`, the probe recorded 190 CUDA detection operations, 179 classification and 181 there were also two reconnaissance operations on CPU. The free VRAM went from 6.634 to 5.729 MiB between two global readings. The peak and the exclusive consumption of the process remain unmeasured.

In a PDF `escaneado_d1` and `escaneado_d4`, the CLI retained the order and refused to overwrite the TXT. With CUDA 626 characters 1.360 Free MiB, `auto` used CPU with notice and produced 625. CUDA's mandatory request was rejected due to insufficient memory.

## Second measurement on the RTX 5060 Laptop

The comparison order was used with three repetitions. Each combination processed the 20 full pages, 60 readings on a recycled motor worker subject to memory admission. CPU execution was measured separately. The entry-by-document prints were compared and the CER was calculated with accents. The figures of this round have their own control to avoid mixing times between past.

| Engine | Mean CER | Medium-term | Median | p95 | Startup |
|---|---:|---:|---:|---:|---:|
| RapidOCR CUDA | 9,00 % | 0,92 % | 380 ms | 464 ms | 8,29 s |
| PaddleOCR CUDA | 10,37 % | 1,51 % | 237 ms | 296 ms | 4,76 s |
| EasyOCR CUDA | 26,17 % | 20,55 % | 902 ms | 1.830 ms | 7,52 s |
| RapidOCR CPU | 9,01 % | 0,92 % | 1.718 ms | 2.656 ms | 2,12 s |

PaddleOCR 3.8.0 and PaddlePaddle 3.3.1 for CUDA 13 the supplier reported
`gpu:0` and a peak 435 MiB of tensors. In the median reading PaddleOCR took a 38 % less than RapidOCR. RapidOCR got 1,37 points less than CER half.
PaddleOCR improved `escaneado_d4f` (0,50 % compared with 15,94 % in RapidOCR), but it worsened `escaneado_d5c` (27,52 % compared with 0,67 %). Each of the three engines completed the 60 GPU readings without empty results. The editing distance per page was repeated in the three readings of each combination.

EasyOCR 1.7.2 with PyTorch 2.9.1+cu130 and torchvision 0.24.1+cu130 loaded the weights of the detector and the recognizer in CUDA. PyTorch reported 3.320 EasyOCR scored less CER than RapidOCR CUDA in the `escaneado_d4a` (0,34 % compared with 7,38 %) and `escaneado_d4e` (73,15 % compared with 77,52 %).
The error of this last page amerita manual review with either.

### Full command time with RapidOCR

It was measured since the launch `python -m filex --raiz . ocr` until the process is exited, including Ghostscript to 200 dpi, engine loading and publication of TXT. Each test used a new process with `--json` and explicit device.
CPU, CUDA, CUDA, CPU, CPU and CUDA alternated. The second PDF repeats five times the two pages of the first one. The number of pages and characters of the TXT were checked against the metadata of each page in the twelve executions.

| PDF | Median CPU | Midsize CUDA | Faster device |
|---|---:|---:|---|
| 2 pages | 5,86 s | 6,28 s | CPU |
| 10 pages | 20,09 s | 11,14 s | CUDA |

In this machine it is reasonable to use CPU in short documents and CUDA in batches.
Two sample sizes do not determine the crossing point for other documents.
Automatic mode still decides for memory availability.

### Full command with the three engines in CUDA

In an independent batch the same ten-page PDF was executed with
`--motor` explicit in the Windows session with access to the three private environments. The provider, the ten pages and the characters counts against the TXT were checked in each execution.

| Engine | Three full times in seconds | Median |
|---|---|---:|
| PaddleOCR | 31,68 · 12,43 · 12,88 | 12,88 s |
| RapidOCR | 15,53 · 12,43 · 13,42 | 13,42 s |
| EasyOCR | 37,98 · 21,22 · 19,60 | 21,22 s |

An additional execution of RapidOCR was rejected before the remaining inference 5.263 Free MiB. It was repeated when the margin was recovered. There were load variations and part of the batch coincided with the local suite 0,54 s between the two best mediums is small compared with that variation.
It keeps RapidOCR by default for its lesser average CER. PaddleOCR is an alternative to measure in batches where the read speed matters.

## Synthetic benchmark of 240 pages

**MEASURED on 22/12/2026.** The bank `sintetico-1` complements B11. Genera 240 different texts in eight templates, each combined with six conditions and five variants 0 reserve for development (48 pages) and the other four for evaluation (192). Share templates and vocabulary.
These controlled pages are not equivalent to 240 independent.
Three typographs are used. Texts and alterations are generated with fixed seeds. Images are deleted when leaving.

In Windows Arial, Times New Roman and Courier New, Pillow were used 13.0.0 and FreeType 2.14.3. The three Linux Liberation sources are also supported.
A change of source or rasterizer can modify the images. Compare the encoded pixels and reference prints by document before you collect results.
The same ones were retained 240 input and reference prints for each motor.

```powershell
$py = ".\.venv-ocr\Scripts\python.exe"
& $py -X utf8 scripts/banco_ocr.py --grupo todos --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
```

The generator uses Pillow from the RapidOCR environment. Each reading occurs in the selected engine environment `--grupo desarrollo` executed 48 fast controls.
To isolate a family uses `--grupo evaluacion --tipo columnas`, for example.
The JSON report includes hashes, versions, metrics per case and group.
The output code is different from zero if any combination fails.

### Evaluation results

A page and engine reading was made on the RTX 5060 Laptop, in series, with other CPU works in parallel. They were completed 720 empty-chain readings. The median time uses the 240 pages by motor and excludes start and generation. The rest of the table corresponds to the 192 evaluation.

| CUDA motor | Mean CER | Word Error | Pages with all the exact figures | Median time per page |
|---|---:|---:|---:|---:|
| RapidOCR | 7,48 % | 9,90 % | 175/192 | 323 ms |
| PaddleOCR | 7,50 % | 9,97 % | 177/192 | 132 ms |
| EasyOCR | 13,67 % | 21,99 % | 63/192 | 319 ms |

The word error uses the same accented normalization as the CER. The numbers are copied separately in order of appearance, with signs, decimal score, dates, hours and percentages. The count of exact pages requires that the complete sequence be matched. It does not check the visual position of each quantity.

| CER for family, 24 pages each | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| Agenda | 0,00 % | 0,02 % | 7,91 % |
| Article | 0,52 % | 0,56 % | 7,14 % |
| Bilingual | 0,02 % | 0,02 % | 9,38 % |
| Charter | 0,25 % | 0,29 % | 6,82 % |
| Two columns | 54,98 % | 54,98 % | 56,95 % |
| Bill | 0,08 % | 0,10 % | 3,99 % |
| Inventory | 0,30 % | 0,27 % | 5,39 % |
| Table | 3,73 % | 3,72 % | 11,81 % |

The conditions include clean image, reduction, four-degree tilt, blur, shadow and noise. The average per page excluding two-reel newsletters was 0,70 %, 0,71 % and 7,49 %, respectively. This exclusion is a later diagnosis. The main comparison keeps all pages.

**MEASURED IN A SECOND IMPLEMENTATION OF THE 24 column pages** with
`--grupo evaluacion --tipo columnas` and the same three engines. The main reference runs through each column above. When evaluating the same readings against an alternative reference by rows, the CER went down to 4,10 %, 4,10 % and 10,12 %. This contrast identifies the reading order as a priority. The original reference was not changed or the output was reordered to improve the result.

### Reading order by geometry

**MEASURED · Ronda 1, 22/12/2026.** In [the worker](filex/sidecar.py) the margins and heights of the text boxes are compared. If there are two groups of separate lines and with common vertical path, the left column is first read and then the right, leaving header and foot outside the body.
When boxes are missing, there is overlap or there are short or numerical cells, the order that the engine delivers is preserved.

The reference continues to read by columns 24 evaluation pages had the same image and reference text prints between the three engines.
The previous column reproduces the historical measurement of this same family.

| CUDA motor | Previous CER | Current CER | Current Word Error | Exact figures |
|---|---:|---:|---:|---:|
| RapidOCR | 54,98 % | 0,38 % | 2,28 % | 24/24 |
| PaddleOCR | 54,98 % | 5,75 % | 8,60 % | 23/24 |
| EasyOCR | 56,95 % | 33,20 % | 41,53 % | 16/24 |

**Complete evaluation of this round** · A motor reading in each of the 192 evaluation pages. They matched the prints of the images and the references between motors. No reading was empty.

| CUDA motor | CER | Word Error | Pages with all the exact figures |
|---|---:|---:|---:|
| RapidOCR | 0,89 % | 2,22 % | 178/192 |
| PaddleOCR | 1,35 % | 2,84 % | 179/192 |
| EasyOCR | 10,26 % | 17,66 % | 66/192 |

**Figures by family** · Pages where the full sequence of figures coincided with the reference, including dates and signs. Each group has 24 pages. A low CER can hide errors in the amounts or amounts.

| Family | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| Agenda | 23 | 24 | 5 |
| Article | 23 | 23 | 13 |
| Bilingual | 24 | 24 | 9 |
| Charter | 24 | 24 | 2 |
| Two columns | 24 | 23 | 16 |
| Bill | 23 | 24 | 14 |
| Inventory | 16 | 15 | 0 |
| Table | 21 | 22 | 7 |

In inventories, RapidOCR and PaddleOCR had a CER from 0,33 % and yet failed at least eight and nine pages respectively.
The following validation should include quantities and inventory codes with separate reference, in addition to invoice amounts.

**Reproductibility of the bank** · By changing the PATH from the generating process, Pillow 13.0.0 found RAQM and changed the composition of the text 192 references followed the same, but changed the 192 images. The readings were excluded with those PNGs. The bank now fixes `ImageFont.Layout.BASIC` and declares the composition in the report. With the same sources and FreeType, the 192 SHAPLORES-256 originals were reproduced both with available RAQM
compare the prints and reference before gathering batches.

**Effect of order with the same detections** · To isolate the change, each image was processed once by motor and the text was punctured before and after the boxes were reordered. The previous CER in this test may differ from the historical one, which comes from another execution.

| CUDA motor | CER before in columns | CER after | Pages that improve | They're getting worse | Accurate figures before and after |
|---|---:|---:|---:|---:|---:|
| RapidOCR | 54,94 % | 0,38 % | 24/24 | 0 | 22 → 24 |
| PaddleOCR | 54,96 % | 5,75 % | 22/24 | 0 | 21 → 23 |
| EasyOCR | 56,34 % | 33,20 % | 11/24 | 0 | 16 → 16 |

The other column pages were identical. In the three engines the text of the other was retained exactly 168 pages, 144 of a column and 24 tables 576 the RapidOCR and EasyOCR comparison was completed in batches after several waits for GPU memory. The original prints of each image and reference were checked and a single reading was collected by motor and page.

| CUDA motor | Global CER Before → after | Global Word Error Before → after |
|---|---:|---:|
| RapidOCR | 7,71 % → 0,89 % | 10,20 % → 2,22 % |
| PaddleOCR | 7,50 % → 1,35 % | 10,05 % → 2,84 % |
| EasyOCR | 13,15 % → 10,26 % | 21,06 % → 17,66 % |

EasyOCR control on CPU reproduced both CERs and the 11 changes in these 24 pages.
His error of words after change was 41,67 % on CPU.

PaddleOCR's first attempt was interrupted
`factura-desenfoque-4`. The reason was undetermined. Repeat in CUDA and control on CPU read them 157 characters from that page without errors.
The comparator already distinguishes intake, inference, supplier and invalid response.

In development, RapidOCR moved from 56,12 % to 0,18 % of CER in six pages of columns. Metrics of the other 42 pages were kept page by page, including the six tables. When comparing with the historical table, they changed some results on noisy pages. In three of them CPU control reproduced errors even before reordering the lines.
The times of this round were not used to compare performance because the machine performed other tasks.

```powershell
$py = ".\.venv-ocr\Scripts\python.exe"
& $py -X utf8 scripts/banco_ocr.py --grupo evaluacion --tipo columnas --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
& $py -X utf8 scripts/banco_ocr.py --grupo evaluacion --motor rapidocr --motor paddleocr --motor easyocr --dispositivo cuda --esperar-gpu 300
foreach ($motor in "rapidocr","paddleocr","easyocr") {
    & $py -X utf8 scripts/auditar_orden_ocr.py --grupo evaluacion --motor $motor --dispositivo cuda --esperar-gpu 300
}
```

**PENDING** · Confirm in real documents. A two-reel table with long sentences in both cells may look like an article. Pages with three columns or interlaced sections require additional controls.

## C2 · Historical FoNDUE broadsheets

The whole [FoNDUE Spanish chapbooks](https://github.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/tree/7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d) de Unrolling the Cordel (University of Geneva, CC0) offers real 19th century scans with manually corrected transcripts by its authors.
The entirety of the [test](https://github.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/blob/7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d/Split/test.txt) before measuring the revision `786d22e` from FileX **four folds**, three in Spanish (14 pages) and one in Catalan (4 pages). They are independent of B11 and synthetic bench. The complete training material is not known
the pages of the same fold share typography and layout.
The 1.159 lines contain 27.714 characters 5.466 standardized words.

Names and dimensions were validated against each XML `Data/Groundtruth`.
The reference follows the lines in the ALTO order, including the pageing figures. The period spelling is preserved. The evaluator checks the joint footprint of the 36 originals before decoded. Convert PNG RGB to native size, without cutting or correcting the contrast. PNGs are temporary. The local JSON keeps footprints, versions and counts per page.
It allows text, coordinates and routes.

### CPU measurement

A page-only inference. The CER and WER are average per page of the editing distance divided by the length of the reference in characters or words. It is normalized to NFCs and tiny, replacing score and separators with a space. Unicode letters and numbers are retained to also preserve the Catalan graph. Normalization differs from that of B11.

For the figures and words with `áéíóúàèòïüñ` the editing distances are added by page between sequences of complete elements. Insertions count even on pages without figures. An error in another letter of a accented word also counts. The date is checked as a complete phrase normalized on the first page of Moreno 026. The figures are above all numbering
publishing. A single example of date is not enough to estimate reliability in invoices or forms. Empty readings include spaces chains.

**Round 4, 22/12/2026.** With Pillow 13.0.0 the same 18 PNG, JPEG, XML and reference prints in both reports. CPU and CPU providers were checked and 36 readings, one per page and engine. Tesseract’s first start in the restricted environment was unable to access Python 3.12 and did not produce readings. The lot was executed with access to the interpreter of the environment
`.venv-ocr-tess`. The tests matched other loads of the machines.

**Round 5, 22/12/2026.** Two independent passes were started on the 18 original with four threads per motor. EasyOCR required access to the Python 3.12 the first attempt failed before reading pages. PaddleOCR and EasyOCR completed the first attempts 18 CPU readings each. JPEG, XML, PNG, and reference against the round were checked 4. The past coincided with other loads,
so the readings are compared without classifying the engines by speed.

| CPU motor | Mean CER | Medium-term | WER half | Editions in figures (17) | Editions in words with diacritics (659) | Actual date | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|
| RapidOCR Small + R6, ONNX Runtime 1.29.0 | 45,78 % | 65,66 % | 58,77 % | 20 | 421 | 1/1 | 0/18 |
| Tesseract 5.5.0, spa+eng | 21,44 % | 3,11 % | 33,20 % | 86 | 241 | 1/1 | 0/18 |
| PaddleOCR, PP-OCRv6 small, PaddlePaddle 3.3.1 | 46,75 % | 65,64 % | 60,19 % | 35 | 420 | 1/1 | 0/18 |
| EasyOCR 1.7.2 | 70,50 % | 71,12 % | 91,74 % | 159 | 518 | 1/1 | 0/18 |

| CPU motor | CER Castor (14) | WER Castor (14) | CER Catalan (4) | WER Catalan (4) |
|---|---:|---:|---:|---:|
| RapidOCR | 40,78 % | 52,17 % | 63,30 % | 81,90 % |
| Tesseract | 19,86 % | 31,81 % | 26,97 % | 38,07 % |
| PaddleOCR | 42,05 % | 53,93 % | 63,19 % | 82,09 % |
| EasyOCR | 71,48 % | 93,15 % | 67,05 % | 86,80 % |

In this collection of two-stage prints, Tesseract had the least average error of characters and words. RapidOCR had fewer editions of figures.
The CER overcame the 50 % in 12 pages with RapidOCR, 12 with PaddleOCR, 4 with Tesseract and 17 with EasyOCR. The worst page of the four was `Moreno_292_1` (83,74 %, 99,76 %, 101,46 % and 113,59 %, respectively). Insertions can raise the distance above the size of the reference.
The CER `Moreno_078_2` was 71,9 % with RapidOCR and 1,5 % with Tesseract. It is worth checking the reading order in these pages. The distance itself does not distinguish between disordered lines and recognition errors. This sample does not justify changing the default engine for all documents.

### Guidance controls

The four front covers of the originals were taken as control of the 0°. They were measured separately after turning them 90°, 180° and 270° each row compares the same four references. The entry tracks between motors were checked for each angle. There were no empty readings.

| Giro | CER RapidOCR | WER RapidOCR | CER Tesseract | WER Tesseract |
|---|---:|---:|---:|---:|
| 0° | 49,88 % | 61,99 % | 60,81 % | 90,99 % |
| 90° | 68,31 % | 91,64 % | 77,04 % | 110,20 % |
| 180° | 69,20 % | 96,44 % | 83,47 % | 125,72 % |
| 270° | 69,15 % | 92,75 % | 41,77 % | 59,57 % |

On the covers the result depends on the turn. The CER descent from Tesseract to 270° concentrates on `Varios_105_1` (55,65 % to 5,54 %) and
`Moreno_292_1` (101,46 % to 74,76 %). Four covers do not allow to choose a common rotation for input documents.

**White page control.** The fold collection is blank. The first auxiliary test was interrupted to release memory.
After the main batches, a uniform white PNG RGB was passed 640 × 900 pixels by `filex.ocr._leer` on CPU, one motor at a time. The four returned zero characters and the " page without recognized text».
These four synthetic readings are excluded from FoNDUE metrics.

**Follow-up.** The spins of PaddleOCR and EasyOCR were measured in R10.
Book empty scans with noise and documents with dates, amounts and inventory codes to evaluate administrative use.

### Reproduction

The evaluator writes the report at the end of each past. If a reading fails, the JSON can contain previous rows with `completo=false`. To compare a motor in the originals is required `completo=true`, 18 different documents in the order provided, a document reading, CPU supplier and the same JPEG, XML, PNG prints and reference as in the round 4.

From PowerShell, with the local OCR environments already prepared, this optional download saves only the 18 JPEG and its 18 XML in a new temporary folder (13,9 MB). The evaluator also accepts a local copy of the `Data/Groundtruth`.
No connection required to measure.

```powershell
$rev = '7a8f90bc654bf4ca6d7cd7ee5a03623a42bbc70d'
$url = "https://raw.githubusercontent.com/DesenrollandoElCordel/FoNDUE-Spanish-chapbooks-Dataset/$rev/Data/Groundtruth"
$dir = (New-Item -ItemType Directory -Path (Join-Path $env:TEMP ([guid]::NewGuid().ToString()))).FullName
$pliegos = [ordered]@{Moreno_026=8; Moreno_078=4; Moreno_292=2; Varios_105=4}
foreach ($pliego in $pliegos.Keys) {
    $ext = if ($pliego -eq 'Moreno_292') { 'jpeg' } else { 'jpg' }
    foreach ($pagina in 1..$pliegos[$pliego]) {
        foreach ($tipo in @($ext, 'xml')) {
            $nombre = "${pliego}_$pagina.$tipo"
            Invoke-WebRequest -UseBasicParsing "$url/$nombre" -OutFile (Join-Path $dir $nombre)
        }
    }
}
$py = ".\.venv-ocr\Scripts\python.exe"
foreach ($giro in @(0,90,180,270)) {
    & $py -X utf8 scripts/evaluar_ocr_real.py $dir --giro $giro --motor rapidocr --motor tesseract
    if ($LASTEXITCODE) { throw "Evaluación incompleta con giro de $giro grados" }
}
foreach ($motor in @("paddleocr","easyocr")) {
    & $py -X utf8 scripts/evaluar_ocr_real.py $dir --motor $motor --giro 0
    if ($LASTEXITCODE) { throw "Evaluación incompleta de $motor" }
}
& $py -X utf8 -m unittest pruebas.test_ocr_real
```

It only preserves the arguments `--motor` corresponding to installed environments.
With zero spin, the 18 with other spins only the four rotated covers are used in the anti-horn sense. These derivative controls are reported separately and do not increase the size of the actual sample.

## Round 6 · Numbers and reading order in two historical tables

**CPU measurement 22/12/2026.** Two real cuts were used [A Century of Population Growth, U.S. Census Bureau, June 1909](https://www.census.gov/library/publications/1909/decennial/century-populaton-growth.html).
It's the tables 11 and 12 of the [chapter IV](https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf#page=7), printed pages 57 and 58, pages 7 and 8 only aggregate data from New England and Middle states were used. Each block includes ten states and two regional rows, without headers. The first shows population in twelve censuses of the 1790 to 1900. The second shows density in 1790 and 1900.

The 168 quantities were translated visually before running the engines.
The 24 population subtotals were checked adding the states of each region and decade. Densities are not added [evaluator](scripts/evaluar_tablas_ocr.py) check the PDF print before racsterizing in gray to 300 dpi. Cut the blocks and mask the oblique edges of the table 11 without straightening it.
The four additional controls are isolating each regional row in the same image.

| Block | CPU motor | Led figures | Presents | In order | Unique Tags | Exactly Rows |
|---|---|---:|---:|---:|---:|---:|
| Population | RapidOCR | 145 | 140/144 | 56/144 | 12/12 | 2/12 |
| Population | Tesseract | 162 | 70/144 | 70/144 | 8/12 | 0/12 |
| Density | RapidOCR | 24 | 22/24 | 22/24 | 12/12 | 10/12 |
| Density | Tesseract | 14 | 10/24 | 10/24 | 5/12 | 0/12 |

The figures are extracted with the pattern of the [synthetic bench](scripts/banco_ocr.py).
Signs, thousands of commas and decimal points are respected. A space within a figure can divide it. “Press” counts matchings of full amounts, limited to the repetitions of the reference. “In order” measures the longest, left-to-right and top-down common sequence.
You may omit inserts and do not require the row name to be correct.

An exact row requires that your label appear once and that all the figures from it to the next recognized label or the end match in quantity, content and order.
A lost label can harm the previous row. The criterion allows complete displaced rows. JSON indicates separately if the labels appear in the expected order and gives the detail in row in reference order.
The evaluation uses plain text and does not verify cell coordinates.

In population, the only two exact rows of RapidOCR were the subtotals.
To the **isolate regional ranks** preserved 22/24 figures in order and one of the two complete rows. Tesseract retained 9/24 and no full row.
Density controls were retained 4/4 and 0/4 figures in order, respectively. These controls reuse the blocks and do not expand the sample. The auxiliary CER that returns the comparer combines blocks and controls and does not measure the association between rows and quantities.

The six prints of image and reference between motors and RapidOCR Small CPU suppliers were checked + R6 (ONNX Runtime 1.29.0) and Tesseract 5.5.0 (spa+eng). The twelve readings returned text. Tesseract’s first start failed due to lack of access to Python 3.12 in the restricted environment.
Only that engine with access to its interpreter was repeated. Ghostscripts were used 10.08.0 and Pillow 13.0.0. There were other charges on the machine.

**Limit.** The difference between 140 figures present and 56 in order shows why it is appropriate to review the assignment to rows when reusing the TXT. They are two fragments of a single book in English, transcribed without second independent annotation. Real inventories are pending in Spanish, alphanumeric codes, amounts and dates. This essay does not certify those uses.

### Order testing by row

When seeing the order errors, a variant for known tables was tested.
The [test](scripts/ensayar_filas_ocr.py) estimates the inclination from pairs of boxes and groups their centers by height. Within each row order from left to right. Both results use a single RapidOCR reading on CPU per block. It was found that they keep the same lines, including repeats, and that the usual order reproduces the metrics of the first measurement on the same images.

| Block | Numbers present | In usual order → by rows | Precise standard rows → by rows |
|---|---:|---:|---:|
| Population | 140/144 | 56 → 140 | 2 → 9 of 12 |
| Density | 22/24 | 22 → 22 | 10 → 10 of 12 |

The two blocks were reused after observing their errors. The result is exploratory and does not change the TXT of production. The variant presupposes horizontal rows with little inclination. It is missing to contrast it in tables reserved for other documents, check amounts, empty cells and matched lines, and detect when it is appropriate to keep reading by prose columns.

### Repeat the table test

The optional download is from 2,77 MB. The test supports a local copy of the chapter and runs out of network in the already prepared OCR environments. By default, it runs Tesseract and then RapidOCR. To measure them separately adds `--motor tesseract` or `--motor rapidocr`. Comparing reports requires `completo=true` in each engine and the same six inputs `muestras`.

```powershell
$pdf = Join-Path $env:TEMP ("censo-" + [guid]::NewGuid().ToString() + ".pdf")
Invoke-WebRequest -UseBasicParsing "https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf" -OutFile $pdf
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 scripts/evaluar_tablas_ocr.py $pdf
if ($LASTEXITCODE) { throw "Ensayo de tablas incompleto" }
& $py -X utf8 -m unittest pruebas.test_tablas_ocr
$informe = Join-Path $env:TEMP ("filas-" + [guid]::NewGuid().ToString() + ".json")
& $py -X utf8 -m scripts.ensayar_filas_ocr $pdf $informe --gs .\.venv-motores\Library\bin\gswin64c.exe
```

## Round 7 · Spanish inventories and two-column prose

The 23/12/2026 stocks of Dominican Republic National Property [March 2019, page 4](https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-2019.pdf#page=4) and [March 2024, page 2](https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-2024.pdf#page=2).
The [test](scripts/evaluar_r7_ocr.py) check the SHA prints-256 of the two PDFs and of the 101 native text rows extracted with Ghostscript before running the OCR. Cuts and divisions of the table were fixed by visual inspection. Headers, totals and footers were excluded.
Both reports come from the same body and have similar designs.
They're digital documents rasterized to 300 dpi, no scanner noise.

Each cut passes once by RapidOCR on CPU. The usual order and the test are compared by rows of the round 6 without changing its rules. It is verified that both return the same boxes, including the repetitions. The reference grid only intervenes when you point. Each box is assigned by its center and a box is required by occupied cell with identical text, including spaces,
initial signs and zeros. A merged or split box can penalize the result even if its characters are correct. An exact row requires the eight adjacent cells and in order, including the product description.
The count of cells in order uses the longest common sequence of exact positions and distinguishes repeat values.

| Inventory | Precise standard rows → by rows | Precise cell phones in regular order → by rows | Dates | Codes | Amounts | Imports |
|---|---:|---:|---:|---:|---:|---:|
| March 2019 | 43 → 43 of 52 | 407 → 407 of 416 | 104/104 | 52/52 | 52/52 | 104/104 |
| March 2024 | 46 → 46 of 49 | 389 → 389 of 392 | 98/98 | 49/49 | 49/49 | 98/98 |

The two orders are tied in 89 of 101 the ranks 12 differences correspond to product descriptions. In 2024 there was a 395 boxes for 392 cells.
The dates, codes, quantities and amounts coincided in both orders.
He measured himself with RapidOCR 3.9.2, ONNX Runtime 1.29.0, Ghostscript 10.08.0 and Pillow 13.0.0.

In the synthetic inventory, both orders retained the six rows of four columns, with 19 exact occupied cells and no box in the five gaps. TXT does not mark the empty columns. In the synthetic prose the usual order retained the sequence of the eight positions per column. The row variant altered it. Only four lines literally coincided with the reference and the subsequent sequence of exact lines in order dropped from
4-3. The usual order is maintained in production. A scanned inventory of another entity with either empty or split cells is to be tested.

### Repeat inventory measurement

From the clone root, with the local environments of OCR and Ghostscript prepared, they are downloaded 720 kB only if the PDFs are missing. The report includes prints, versions and counts without retaining the text of the readings.

```powershell
$dir = ".filex-cache/r7-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$base = "https://wp.bn.gob.do/wp-content/uploads/2024/05/Inventario-de-Almacen-Enero-Marzo-"
if (!(Test-Path "$dir/bn.pdf")) { Invoke-WebRequest -UseBasicParsing ($base + "2019.pdf") -OutFile "$dir/bn.pdf" }
if (!(Test-Path "$dir/bn24.pdf")) { Invoke-WebRequest -UseBasicParsing ($base + "2024.pdf") -OutFile "$dir/bn24.pdf" }
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r7_ocr "$dir/bn.pdf" "$dir/bn24.pdf" "$dir/resultado.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R7 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Round 8 · Scanned inventory and prose reading order

The 23/12/2026 took the first page of [july inventory 2018 of the Directorate General of the Dominican Republic](https://ganaderia.portales-dev.ogtic.gob.do/wp-content/uploads/2026/05/Inventario-en-Almacn-Julio-2018.pdf#page=1).
It's a CamScanner scan 13 front rows, above the seal and the signature. For English prose two cuts of the pages were chosen 1 and 9 of the [chapter IV of the census 1909](https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf).
The PDF was already used for the round tables 6 on another page.

The [test R8](scripts/evaluar_r8_ocr.py) check the SHAs-256 the PDFs and run RapidOCR once for cutting on CPU. The same boxes are used in both orders, without adjusting rules. The grid divisions and the figures were taken by visual inspection 13 multipliers of quantity per price match their totals by checking them with decimals.

| Reorder | Occupied positions | In usual order | In order by rows | Outputs | Aussentants |
|---|---:|---:|---:|---:|---:|
| I'd win 400 dpi | 117 | 117 | 117 | 0 | 0 |
| Prose to two columns, p. 1 to 300 dpi | 16 | 16 | 9 | 0 | 0 |
| Prose to a column, p. 9 to 300 dpi | 13 | 13 | 13 | 0 | 0 |

The table measures the longest common sequence of **positions**, even if the text has errors. Order by rows for inventory and columns for prose are expected. The center of each box is assigned to a position only when you point. Two or more centers in the same occupied position count as a starting cell, although they could also indicate a duplication.
The [controls](pruebas/test_ocr_r8.py) simulate a partition, a busy gap, a default and a box outside the grid.

In both orders they were read literally and in sequence 13 institutional codes, 26 amounts (prices and totals), 26 dates, 13 quantities and 13 stocks. A single box was required for value, including signs and separators. The National Property Code Column had 13 the TXT remains unmarked. From the descriptions, the units and the prose were only evaluated the position.

The usual order in production is preserved. In this sample, order by rows intercalated the two prose columns and did not improve the table. They are to measure intercalated gaps in the same column, cells of several lines and actual partitions in other scans.

### Repeat the measurement R8

RapidOCR was used 3.9.2, PP-OCRv6 small + R6, ONNX Runtime 1.29.0 with
`CPUExecutionProvider`, Ghostscript 10.08.0 and Pillow 13.0.0. JSON includes versions, prints, cuts and counts, without reading text.

```powershell
$dir = ".filex-cache/r8-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$ganaderia = "https://ganaderia.portales-dev.ogtic.gob.do/wp-content/uploads/2026/05/Inventario-en-Almacn-Julio-2018.pdf"
$censo = ".filex-cache/r6-ocr/censo.pdf"
if (!(Test-Path "$dir/ganaderia.pdf")) { Invoke-WebRequest -UseBasicParsing $ganaderia -OutFile "$dir/ganaderia.pdf" }
if (!(Test-Path $censo)) {
    $censo = "$dir/censo.pdf"
    if (!(Test-Path $censo)) { Invoke-WebRequest -UseBasicParsing "https://www2.census.gov/library/publications/1909/decennial/century-populaton-growth-part05.pdf" -OutFile $censo }
}
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r8_ocr "$dir/ganaderia.pdf" $censo "$dir/informe.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R8 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r8 pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Round 9 · Split numbers, multiline labels, and gaps between codes

The 23/12/2026 the controls were expanded with three unscrew cuts with the previous tables. The two PDFs were used R8. The [test R9](scripts/evaluar_r9_ocr.py) checks back your prints and uses the same boxes on both orders. The reference was visually transcribed.
The selection was exploratory, including the search for real partitions.

| Reorder | Expected positions | In usual order | By rows | With several boxes | No box |
|---|---:|---:|---:|---:|---:|
| Livestock, p. 3 to 400 dpi | 133 | 133 | 133 | 0 | 0 |
| Census, table 11, south, p. 7 to 300 dpi | 37 | 37 | 37 | 1 | 0 |
| Census, table 8, p. 4 to 300 dpi | 84 | 73 | 73 | 14 | 11 |
| Prose to two columns of R8, p. 1 to 300 dpi | 16 | 16 | 9 | 0 | 0 |

The order is measured with the longest common sequence of positions R8.
The Maryland and Virginia labels occupy two lines each. Each line has its own position before the figures, without adding fictitious gaps.
Figures are literally compared, including separators and initial zeros.
A single box is required to credit a hit.

- **Inventory.** In the 14 front rows, both orders kept the 28 dates, dates 21 codes, the 14 quantities and 14 stocks 28 acertified amounts 26. In two, a comma was read as a point. The total printed line was respected 10 (`26,599.98`) in the reference though 4 × 6.650,00 gives 26.600,00. None of the seven National Property gaps received a box, including the two between the row codes 8 and 11.
- **Population.** They're right 25 of the 28 figures 1790 to 1820. Although 37 positions appear in order, there are 38 boxes. An additional center fell into a numerical position. The coincidence of the following does not guarantee a clean reading.
- **Surface.** The order of seven columns and the accuracy of the years and totals were measured 11 years and the remaining one was misreaded 12 totals were exact in one box. Nine had several boxes.
  Only one recovered when the texts were in the reading order (`820,` and `377` in the row 1800). This check uses the reference grid and does not modify the output. Several boxes can also indicate noise or duplication, as checked by [control without motor](pruebas/test_ocr_r9.py).

Prosa control loses seven positions in rows again. The usual order is maintained. TXT still does not identify gaps or rebuild cells.

### Repeat the measurement R9

Versions used R8 and CPU supplier. With the PDFs downloaded according to the previous section, run the following in PowerShell from the clone root.

```powershell
$dir = ".filex-cache/r9-ocr"
New-Item -ItemType Directory -Path $dir -Force | Out-Null
$censo = ".filex-cache/r6-ocr/censo.pdf"
if (!(Test-Path $censo)) { $censo = ".filex-cache/r8-ocr/censo.pdf" }
$py = ".\.venv-ocr\Scripts\python.exe"
$env:OMP_THREAD_LIMIT = "4"
& $py -X utf8 -m scripts.evaluar_r9_ocr .filex-cache/r8-ocr/ganaderia.pdf $censo "$dir/informe.json" --gs .\.venv-motores\Library\bin\gswin64c.exe
if ($LASTEXITCODE) { throw "Ensayo R9 incompleto" }
& $py -X utf8 -m unittest pruebas.test_ocr_r9 pruebas.test_ocr_r8 pruebas.test_ocr_r7 pruebas.test_tablas_ocr
```

## Round 11 · OCR on CPU

**MEASURED · 23/12/2026.** The bank performed a start, a first reading and two warm reads by motor and document. Cells show the median hot in seconds and the maximum sampling RSS in MiB, including children.
Local weights were used 27 readings of the nine full series returned text. There were other conversions on the machine during testing.

| Engine | escaneado_d2 | escaneado_d1 | escaneado_d4f |
|---|---:|---:|---:|
| RapidOCR | 3,68 / 230 | 6,67 / 362 | 21,97 / 680 |
| PaddleOCR | 7,51 / 526 | 12,71 / 731 | 37,25 / 1337 |
| EasyOCR | 6,03 / 1185 | 14,32 / 1797 | 89,67 / 4366 |

The initial attempt was over the joint deadline 480 s in EasyOCR with d4f.
The cell collects the repetition of that document with the time limit of its own 360 s.
Reports are in `.filex-cache/r11/prueba-ocr.json` and `easy-d4f.json`.
To repeat, use `scripts/medir_rendimiento_ocr.py` with `--lotes 1 --lecturas 2` and a `--motor nombre=python` by environment. The bank interpreter requires psubtle.

**PENDING.** Measure the batches without load 1, 10 and 50 pages and twenty warm reads of each size. The short sample only confirms that the three engines process the documents. It does not allow to compare percentiles with R10.

**CLI.** The two-page test checks the order of the figures when extracting the new text layer and protecting an existing output. With the d2 scan of the corpus to 100 dpi re-read 297 characters. Lack of validating manual selection and geometry in documents from other sources
`--por-filas` and `--completar-texto` are activated on request. Examples and limits are detailed in [the guide](GUIA-DE-USO.md#6-experimental-ocr).

**MEASURED · Inventory of R8.** With `--motor tesseract --paginas 1 --forzar-ocr` three PDFs were generated for the same original. Ghostscript extracted the full text layer 13 totals of reference [Livestock](scripts/evaluar_r8_ocr.py) like complete chains, without other digits, commas or contiguous points.

| Resolution | Characters extracted | Imports present | Exactly in his cell |
|---|---:|---:|---:|
| 200 dpi | 8.724 | 5/13 | 2/13 |
| 300 dpi | 9.503 | 11/13 | 11/13 |
| 400 dpi | 7.837 | 13/13 | 13/13 |

For the last column used `txtwrite` with `-dTextFormat=0`. The center of each was projected `bbox` to the grid R8 to 400 dpi and a single fragment was required with the exact value in the row and column of amount. The match in a viewer and the quality of the other rows remain unmeasured.
In the reserved cut 13 rows to 400 dpi, RapidOCR retained the order of the 117 boxes and boxes 26 price and amount figures in both the usual mode and the algorithm `--por-filas`.
The 13 empty cells were left without a box. The test is limited to an inventory.

## Round 10 · OCR on CPU

The 23/12/2026 the spins of the cover were compared `Moreno_078_1` with unrevolved control R5. The prints of the originals, references and images rotated were checked. The angles are anti-horn.
The sample of a single document prevents the generalization of other pages.

| Giro | EasyOCR CER / WER | PaddleOCR CER / WER |
|---|---|---|
| 0° | 57,55 % / 82,18 % | 61,22 % / 81,19 % |
| 90° | 85,10 % / 100,00 % | 69,59 % / 99,01 % |
| 180° | 77,35 % / 102,97 % | 69,39 % / 98,02 % |
| 270° | 86,53 % / 100,00 % | 69,59 % / 87,13 % |

None of the eight readings were left empty. Insertions can lead the error of words above the 100 %. With the four covers 90°, EasyOCR registered 83,67 % CER and 100 % WER. To repeat a spin you can use `python scripts/evaluar_ocr_real.py Groundtruth --giro 90 --motor paddleocr --portada Moreno_078_1`.

**Margins.** The [white control](scripts/evaluar_blancos_ocr.py) use four lower margins without annotated lines and a uniform PNG.
Tesseract, RapidOCR, PaddleOCR and EasyOCR returned zero characters and notice in the twenty readings. Complete blank scans are missing.
Example of execution with the original locals and Pillow installed in the essay interpreter, `python -m scripts.evaluar_blancos_ocr Groundtruth --motor easyocr`.

**Local profiles.** The four CPU engines with local weights exceeded control `TEXTO 2026` from Ghostscript and reused their profile. The prints were compared within each environment. EasyOCR returned an execution error in two controls with `OMP_THREAD_LIMIT=2`. Two readings of the CLI were completed without that variable keeping two threads in both WMP and MKL. The profile check is repeated before the document and does not store transcripts.
The blocking of connections in the worker reaches the Python sockets.
Clean installation, system network isolation and measurement of CUDA profiles are still pending.

**Performance under load.** The [benchmark](scripts/medir_rendimiento_ocr.py) opened three Tesseract workers 5.5.0 on CPU. Each lot repeated the same scan `escaneado_d2` of 647 × 850 to 100 dpi 81 readings were not empty outputs. Medium and percentile 95 the startup was 603,01 and 961,79 ms. In twenty warm reads were 1.454,13 and 1.755,76 ms.
The time of each lot includes booting and excludes rasterization.

| Pages | Median time per page | p95 per page | Total | Maximum sampling RSS |
|---:|---:|---:|---:|---:|
| 1 | 2.006,12 ms | 2.006,12 ms | 2,968 s | 58,51 MiB |
| 10 | 1.213,45 ms | 1.824,86 ms | 13,003 s | 58,53 MiB |
| 50 | 1.361,99 ms | 2.067,32 ms | 74,549 s | 59,86 MiB |

Memory includes the children's processes during readings. Sampling can lose peaks. There were concurrent conversions. RapidOCR exhausted the short test period. Another unloaded batch is required to compare engines, sizes and VRAM in CUDA. To repeat the measurement with Ghostscript in PATH and psutil available in the bank interpreter you can run
`python scripts/medir_rendimiento_ocr.py --motor tesseract=.venv-ocr-tess/Scripts/python.exe --documentos escaneado_d2`.

**Second Tidal of Tesseract.** After finishing the suite and conversions, the full bank was repeated with `OMP_THREAD_LIMIT=2` and without limiting
`--documentos`. They're complete 243 readings and none remained empty.
The average CPU occupation of the machine by batch was of the 39,4 %, 38,7 % and 27,5 % the times refer to three different documents. The content and the resolution vary together.

| Sample | Mpx | dpi | Medium opening / p95 (ms) | Medium heat / p95 (ms) |
|---|---:|---:|---:|---:|
| d2 | 0,55 | 100 | 302,77 / 421,74 | 594,79 / 737,87 |
| d1 | 1,26 | 150 | 313,07 / 323,88 | 606,44 / 709,27 |
| d4f | 3,23 | 240 | 283,09 / 304,78 | 1.603,75 / 2.090,83 |

| Sample | Pages | Midnight (ms) | p95 (ms) | Total with starter (s) | Maximum RSS (MiB) |
|---|---:|---:|---:|---:|---:|
| d2 | 1 | 536,25 | 536,25 | 0,958 | 58,49 |
| d2 | 10 | 543,88 | 655,09 | 5,819 | 59,84 |
| d2 | 50 | 589,59 | 990,21 | 31,763 | 59,87 |
| d1 | 1 | 613,51 | 613,51 | 0,927 | 60,78 |
| d1 | 10 | 698,31 | 885,49 | 7,417 | 60,80 |
| d1 | 50 | 712,75 | 957,51 | 36,522 | 60,55 |
| d4f | 1 | 1.458,34 | 1.458,34 | 1,763 | 70,53 |
| d4f | 10 | 1.573,39 | 1.659,38 | 15,902 | 70,60 |
| d4f | 50 | 1.540,65 | 1.624,90 | 77,577 | 70,52 |

**PDF.** A native page, one scan and another native retained that order in the TXT with 177, 81 and 177 characters. RapidOCR was used on CPU.
The selection is limited before drawing. The maximum is 100 pages, 32.768 pixels on the side, 50 Mpx per page and 500 Mpx by selection.
The native layer is limited to 16 MiB. A minimum of ten alphanumeric characters avoids rasterization the page and generates a notice. A page with image and text foot may require `--forzar-ocr`.

In the [PDF essay for sale](scripts/comprobar_pdf_buscable.py), Tesseract generated a page with six words to 144 dpi. Ghostscript extracted all in order and identified six by their coordinates with a maximum deviation of a pixel at the beginning and base line.
ImageMagick counted zero different pixels on 1.200 × 600 in gray.
The controls rejected an altered number and a displaced layer.
You will have to check the selection with mouse, search on a viewer and real documents before integrating this output into the CLI.

## Equipment and limits

**MEASURED** in this HP OMEN 16-am0xxx with Windows 11 Home x64 10.0.26300 and Python 3.11.18.

| Resource | Result | Consequences for the first test |
|---|---|---|
| CPU and RAM | Intel Core i7-14650HX, 16 cores, 24 threads, 31,64 GiB usable | Compare CPU with 4 and 8 threads and a worker. |
| Figures | Intel UHD and NVIDIA RTX 5060 Laptop, computing capacity 12.0 | Select the NVIDIA device explicitly and register the effective supplier. |
| NVIDIA Memory | 8.151 Totals. Two readings 1.278 and 1.283 Free MiB | Post the CUDA test until you have a margin. Use CPU in automatic mode if installed. |
| Controller and toolkit | 592.27, CUDA 13.1 announced by `nvidia-smi`, active toolkit 11.2.152 according to `nvcc.exe` | Replace compatible DLLs with the private environment of OCR and preserve the global toolkit intact. |
| Environment | Without RapidOCR, ONNX Runtime, PyTorch, PaddleOCR or EasyOCR in `.venv-motores` | Prepare optional environments independent of the converter. |

Testing only reading, without loading models. Free figures change with session.

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Model
Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors
Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,OSArchitecture,TotalVisibleMemorySize
Get-CimInstance Win32_VideoController | Select-Object Name
nvidia-smi --query-gpu=name,memory.total,memory.free,driver_version,compute_cap --format=csv
nvidia-smi | Select-Object -First 4
nvcc.exe --version
.\.venv-motores\python.exe -c "import importlib.util as u; print({n:bool(u.find_spec(n)) for n in ('rapidocr','onnxruntime','torch','paddleocr','easyocr')})"
```

**MEASURED** with formulas of [sidecar.py](filex/sidecar.py) and margin 500 MiB. These are estimates of cold admission inherited from the [RTX 3060 of 12.288 MiB](CLAUDE.md).
The Royal Peak of the 5060 remains **PENDING**. The row of 8,882 Mpx reproduces the size of the raster `escaneado_d4` to 400 dpi.

| Input | RapidOCR | PaddleOCR | EasyOCR |
|---|---:|---:|---:|
| 2,32 Mpx | 1.473 MiB | 2.370 MiB | 3.647 MiB |
| 8,70 Mpx, A4 approximate to 300 dpi | 2.033 MiB | 6.957 MiB | 10.537 MiB |
| 8,882 Mpx | 2.033 MiB | 7.088 MiB | 10.734 MiB |

```powershell
.\.venv-motores\python.exe -c "from filex import sidecar as s; print({k:[m.coste_previsto(x)+s.MARGEN_MIB for x in (2.32,8.70,8.882)] for k,m in s.MOTORES.items()})"
```

The [common guard](filex/gpu.py) requires by default 6.000 Free MiB and warn below 7.500. The CLI keeps the lock during the life of the CUDA worker.
Rejects unknown memory at startup and also applies page admission.

## Projects evaluated and references

Sources consulted 22/12/2026. Licences are the main code.
Verify separate pesos and libraries before redistributing them.

| Project and license | Proposed implementation |
|---|---|
| [RapidOCR](https://github.com/RapidAI/RapidOCR) · Apache-2.0 | Reuse the Small Recipe + R6 of FileX [model matrix](https://github.com/RapidAI/RapidOCRDocs/blob/main/docs/model_list.md) collects Spanish. Check the weights chosen by the current selectors `CH`, the dictionary and the accents. The previous report documents that `latin` failed with v6 Small. |
| [ONNX Runtime](https://github.com/microsoft/onnxruntime) · MIT | Evaluate [1.29.0](https://github.com/microsoft/onnxruntime/releases/tag/v1.29.0), listed 120a in Windows x64 for CUDA 12.8 and 13.x and offers [wheel CPython 3.11](https://pypi.org/project/onnxruntime-gpu/1.29.0/). Verify which variant contains the actual binary. The previous machine had a silent fall to CPU with that version. |
| [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) · Apache-2.0 | Second candidate for difficult documents if you check PaddlePaddle GPU for Windows and this architecture. Compare precision and memory to 150 and 200 dpi before testing larger pages. |
| [EasyOCR](https://github.com/JaidedAI/EasyOCR) · Apache-2.0 | Spanish and English comparison for small images. The historical model exceeds the total memory of this GPU in A4 to 300 dpi. Use a compatible pair [torch and torchvision](https://pytorch.org/get-started/previous-versions/). |
| [OCRmyPDF](https://github.com/ocrmypdf/OCRmyPDF) · MPL-2.0 | For PDF, try a [add-on delivery text and boxes](https://ocrmypdf.readthedocs.io/en/latest/plugins.html). [ocrmypdf-paddleocr](https://github.com/clefru/ocrmypdf-paddleocr) · MPL-2.0 serves as a reference for GPU. Verify compatibility of your API and dependencies before adopting it. |

The preparer installs [RapidOCR 3.9.2](https://github.com/RapidAI/RapidOCR/releases/tag/v3.9.2) with ONNX Runtime [preload of DLL](https://onnxruntime.ai/docs/execution-providers/CUDA-ExecutionProvider.html) use the private environment in CUDA. [Tesseract](https://github.com/tesseract-ocr/tesseract) was tested as a CPU comparison. OCRmyPDF remains for a future text layer.

## Work pending

- **Portability.** Repeat the installation from zero on other machines with and without GPU. Check the inference with blocked network. Create OCR profiles by model, weight hashes, rasterizer, adapter, device and versions.
  Requiring a short test on the target machine before reusing them.
- **Quality.** Investigate difficult cases, measure word error, check numbers, dates, tilds and rotations, and separate adjustment and evaluation sets.
  Current notices detect textless pages, but read errors can be passed.
- **Speed and memory.** Repeat three boots and twenty readings by size in controlled conditions. Medium measurement, p95, total time, maximum RAM and minimum free VRAM for batches 1, 10 and 50 pages. The current automatic mode chooses for availability, without estimating the time gain of each document.
- **PDF.** Combine text and image in different areas of the same page.
  For PDF search, save boxes and check alignment, search, selection and visual fidelity of each page.
- **Integrations.** Once the contract has been validated, expand to MCP and folder monitor. Check how Windows solves external executables before admitting untrustworthy work directories.

## Local reproduction appendix

On Windows 11 with Python 3.11.18, Ghostscript 10.08.0 and the corpus of Git LFS, the worker module passed the 55 tests when regenerating the stresters and activating the actual CUDA test under the lock. The following control reproduces the part without GPU. For the five sizes `escaneado_d4` the original hashes changed compared with Ghostscript 10.07.0. Just like the metadata Software
and their CRC in memory coincided the five.

At the output, each image line indicates resolution, megapixels, rough coincidence and matching the metadata. Then a page is simulated 8,70 Mpx with 1.269 Free MiB, without a resident model, and the module tests are executed. PNGs are removed with the temporary directory.

```powershell
@'
import os
os.environ.pop("FILEX_PRUEBAS_SIDECAR", None)
import hashlib, json, subprocess, tempfile, unittest, zlib
from pathlib import Path
from unittest.mock import patch
from pruebas import test_hito6
from filex import sidecar

gs = Path(".venv-motores/Library/bin/gswin64c.exe").resolve()
version = subprocess.check_output([gs, "--version"], text=True).strip()
indice = json.loads(Path("bench/salidas-hito6/img/indice.json").read_text("utf-8"))

def bloque(v):
    b = b"tEXtSoftware\0GPL Ghostscript " + v.encode("ascii")
    return b + zlib.crc32(b).to_bytes(4, "big")

with tempfile.TemporaryDirectory() as tmp, patch.object(test_hito6, "IMG_H6", tmp):
    for f in indice:
        if f["doc"] != "escaneado_d4":
            continue
        png = Path(tmp) / Path(f["png"]).name
        subprocess.run([gs, "-q", "-dNOPAUSE", "-dBATCH", "-dSAFER",
            "-sDEVICE=pnggray", "-r" + str(f["ppp"]), "-dFirstPage=1",
            "-dLastPage=1", "-sOutputFile=" + str(png),
            "corpus/pdf/escaneado_d4.pdf"], check=True, timeout=60)
        datos = png.read_bytes()
        normal = datos.replace(bloque(version), bloque("10.07.0"), 1)
        print(f["ppp"], round(sidecar.megapixeles(str(png)), 3),
              hashlib.sha256(datos).hexdigest() == f["sha256_g5"],
              hashlib.sha256(normal).hexdigest() == f["sha256_g5"])
    for nombre, motor in sidecar.MOTORES.items():
        d = sidecar.decidir(motor, 8.70, 1269)
        print(nombre, d.coste_previsto_mib + d.margen_mib, d.veredicto)
    pruebas = unittest.defaultTestLoader.loadTestsFromModule(test_hito6)
    resultado = unittest.TextTestRunner().run(pruebas)
    raise SystemExit(0 if resultado.wasSuccessful() else 1)
'@ | .\.venv-motores\python.exe -X utf8 -
```
