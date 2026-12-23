# FileX development rounds

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/PLAN-RONDAS.md)

Updated 23 December 2026. The plan starts at `30a5627` and records deliverables and dependencies. The [roadmap](PENDIENTE.md) tracks individual issues. See [Round 12](bench/ronda-12.md) for the latest checks.

## Local results

### Round 11 local · Priority P1

**MEASURED · 23 December 2026.** On `nucleo/r11-p1`, all 233 direct entries retained their Round 10 verdict and coverage. Of 243 multi-step routes, completed routes rose from 166 to 206, partial results fell from 45 to zero and warnings rose from 32 to 37. The five additional warnings concern single-frame JPG outputs. No route failed. The [Round 11 report](bench/ronda-11.md) distinguishes properties verified by FileX from checks specific to the samples.

The CLI now supports searchable PDFs with Tesseract, optional row-based OCR and combining native and recognized text on one page. We tested [three CPU input sizes and three resolutions of the Round 8 inventory](PLAN-OCR-GPU.md#round-11--ocr-on-cpu).

**PENDING at the end of Round 11.** Validation on a second physical machine, native Linux, isolated installation of all six engines and compatible CUDA and NVENC on Windows. At this point the pull request still reflected rounds 1–8.

### Round 10 local · Priority P1

**23 December 2026.** Branch `nucleo/r10-p1` started at `d615d96`. At that time PR #38 reflected the previous snapshot. We tested all 233 entries with a fresh cache, Python 3.11 and six engines on Windows. The five skips for identity conversions or blocked operations were unchanged. All other 228 entries returned `ok`. Only the five Calibre pairs changed. We refreshed 173 installation probes with contract fingerprint `9804c11b617a0c69` and imported the 233 entries into another cache. The import preserved verdicts and coverage without rerunning conversions. Offline package installation and all nine integrity checks passed.

**Windows regression tests.** The full suite ran 838 cases in 651.56 seconds, with 831 passes, seven skips and zero failures. We reran 58 OCR, PDF and audit tests, including two added during the run. The five geometry tests passed after generating the PNG at 400 dpi. The remaining six skips involved three NVENC tests, one CUDA test, a conversion that no longer rasterizes and replacement of an open Windows file. The GPU had 3,977 MiB free, below the 6,000 MiB threshold. The [CPU tests](PLAN-OCR-GPU.md#round-10--ocr-on-cpu) covered profiles, rotation, scanned margins, PDF files and memory use.

**Books.** The EPUB, MOBI6 and KF8 reader checks text order, authors, title, alternative text and any declared table of contents. It recognizes a generated index only when links and anchors agree. Changing a digit triggered D9 on all five samples. Truncating the end of a PalmDB file produced G2. Encrypted files received partial coverage.

The reference image's MOBI6 writer dropped the `alt` attribute. FileX now preserves it for each occurrence inside the Calibre process before calculating positions and compressing the output. This depends on MobiMLizer internals. We read back all three descriptions even when the same image appeared in three chapters. For all five illustrated outputs, visual comparisons remain separate from general coverage. MOBI6 recompresses images.

**Routes.** With the old signatures invalidated, the planner initially selected 251 multi-step routes. After refreshing the probes for six installed engines, the 1,225 pairs comprised 35 identity pairs, 731 unreachable pairs, 216 direct routes and 243 multi-step routes. Seven routes changed since Round 9 and retained `ok` before and after the change. We reran all 243 multi-step routes. The [auditor](scripts/auditar_cadenas.py) uses certification samples.

Run `python scripts/matriz_rutas.py --instalacion --grupo A3 --ejecutar --auditar --salida A3.json` and repeat with group `B3` and a separate output filename. The three images without a raster reference require Tesseract with English language data.

| Result of R9 | Result of R10 | Multi-step routes | End contract |
|---|---|---:|---|
| Correct | Correct | 147 | Bookmarks, images or icons |
| Partial | Correct | 19 | The collection of books was completed |
| Partial | Partial | 20 | Bookmarks AZW3 and MOBI from ten formats |
| Partial | Partial | 20 | Images from GIF to AVIF, PDF, TIFF and WebP |
| Partial | Partial | 5 | JPG closer to the last GIF picture |
| Warning | Warning | 19 | ICO limited to 256 pixels |
| Warning | Warning | 13 | Preventive or effective selection of the first page |

The 101 markers' cloves, 3 by OCR, 119 miniatures and 20 ICO passed after repeating four contrasts of image. The threshold of 0,12 of error relative to ink. For DOCX → PNG → JPG error came down 0,144802 to 0,034653 matching color space, alpha channel and reduction filter. The text also coincided 19 ICO with notice contained 137 pictures and they clogged 5.226.496 pixels
did not require reduction. In the six MOBI warnings, the first three-page was chosen AZW3 and the EPUB had a page. In the five JPG video outputs only one picture is represented, the 25 AVI and the 24 the remaining.
In the other twenty video destinations, the 24 or 25 pictures of each output. Of the twenty partial books, eighteen came from Pandoc EPUB and two from Calibre EPUB.
These controls do not show that the sound, the times, the typography or all the words of the original are preserved.

**Formats.** The OpenDML reader checks segments, sizes, indices and track accounts for the profile DIB24 described in PENDING. In PDF, supplements are allowed `/XRefStm` of unspoilt compressed objects between the board and the flow. Ghostscript 10.08 in strict mode confirmed the pages of 105 and 104 pixels of the hybrid review and the four of the following revision 24 PDF of the corpus retained its result
retains P1 to switch directly board and flow with `/Prev`. Ghostscript rejected four controls in strict mode and when repairing them he returned four pages instead of one.

**Distribution.** Docker's recipe is maintained with a digestive basis for this local court. A reconstruction changes the image's identity and demands measuring its edges. No image was uploaded or the record changed.

### Round 9 · Results on 23 December 2026

**Cutting rounds 1–8.** The [PR #38](https://github.com/edicius2002/FileX/pull/38) it's in draft against `main` in `f6ed2ab`. They passed integrity, Linux with Python 3.11, 3.12 and 3.13, Windows with 3.11 and the [manual comparison of Linux](https://github.com/edicius2002/FileX/actions/runs/51303703778).
They were measured 53 modules suitable for both executioners. In the absence of Calibre, the essay that needs intermediate books is omitted. Windows probe eslayers the bytes of the headers by printing them on the console. The following work is in `nucleo/r9-fidelidad` and is outside that PR.

**Image.** Before the change the `ok` incorrect of LibreOffice with two slides, both visible and with the second hidden
`7f4b13d`, PPTX → PNG direct gave P1 in both cases and `ok` with one.
The count uses the slides of the presentation. An orphan part of the ZIP did not increase it and a broken reference gave notice. In the test of two visible slides, the pages 1 and 2 by PDF produced different PNG and index 3 the previous output was retained. The PDF number can exclude hidden slides.

**PDF.** The widening of the [revision tests](pruebas/test_pdf_r8.py) with two successive updates of a PDF with compressed objects. Physical positions were contrasted with each XRef flow and its link
`/Prev`. Ghostscript to 72 dpi confirmed two pages of 104 and 106 pixels wide after the first update, and 104 and 107 after the second.
Seven controls with obsolete references, invalid ranges, incoherent size, truncated or overreviews were left unreliable.
The reader limits the set to 16 revisions, 4.096 rows and 2 Inflated data mib. It does not support hybrid chains or generation changes.

**OpenDML.** In [two tracks DIB24 intercalated](pruebas/test_avi_r9.py) agreed 24 FFmpeg decoded tables in four variants.
When the second segment was removed, FFprobe announced four track-reading tables and read two. Independent control rejected 1.288 truncated, extra segment and 14 damage, including cross-indices. Replace a table without changing its length kept valid indexes. The lab profile supports up to 16 tracks DIB24 of equal geometry to two frames per second.
The general verifier remains unaccredited.

**Books.** The [reader of the samples](scripts/verificar_libros.py) confirmed title, authors, text, index and four resources in the five partial pairs. The two without MOBI retained the PNG byte by byte.
The three with MOBI6 lost the three alternatives and saved JPEG with differences of up to 2 on 255 the controls detected substitute resources and damage to the cover and the guide. PPTX and ODP retained notices D9. Remove only visible feet in control copies kept descriptions and gave `ok`. Change a refund D9.

**OCR.** In [three new cuts](PLAN-OCR-GPU.md#round-9--split-numbers-multiline-labels-and-gaps-between-codes) the order and the value were separated. RapidOCR on CPU respected seven gaps and corrected 26 of 28 in the census, the amounts of the inventory were correct 25 of 28 population figures and no twelve surface totals in one box.
The usual order is maintained, with 16 of 16 positions in the control prose compared with nine when ordered by rows.

**Concurrent start.** When you split the matrix between four threads, one started FileX without ImageMagick 40 outcomes and outcomes 40 chains passed into an independent process [regression test](pruebas/test_sondeo.py) isolated two possible readings during startup, one without the key
`contrato` and another without the engine class `ca60fcf` each structure is published complete. The cache of footprints was emptied before each of three strands of four threads. The twelve boots found the same six engines and the same steps in the same 1.225 pairs.

**Certification.** In Windows x64 with Python 3.11.18, corpus LFS and Docker Desktop with `filex-c13@3def4d4b4071`, the two round certifications coincided in verdict and coverage with the 233 round inputs 8.
There was a 223 complete, five partials of Calibre and five omissions 173 probes in `5a8f6e9`. The correction of the contestation maintained its signatures and the final report was renamed in full in a new cache.
Debian in a networkless container coincided in the 156 common entries.

**Final matrix in `ca60fcf`.** Planned 35 identities, 731 pairs without route, 216 direct and 243 chains. The chains were executed again 243 in four threads with the six engines available in each 203 documentaries were 138 `ok`, 39 and partial 26 in the warnings 40 native, nine `ok`, 25 partial and six notices, the total was 147 passed, 64 partial, 32 warnings and zero failures 19 ICO and ICO warnings 13
they changed seven routes from TEX, to AVIF, BMP, GIF, ICO, ODT, PNG and WebP. No change of verdict.
The control by step leaves open the fidelity of the final content.

**Tests and limits.** With the matrix and parallel-directed tests, Windows executed 805 cases 461,021 s with seven omissions and zero failures.
The execution began before integrating the three OCR and simultaneous start-up tests. These four cases went apart, as did the geometry of the ster of 8,882 Mpx 809 unique cases passed 803. Three NVENC baseline tests, the CUDA worker, a missing rasterization route and the replacement of an open entry into Windows were left out.
In WSL2 five tests were passed with Windows Docker client and the temporary route adapter, including that replacement 26 the package was installed without a network and kept the five JSONs.
The four video samples were completely decoded, 24 pictures per sample 4.353 Free MiB was used CPU on H.264, HEVC and AV1 8 and 10 bits. Native Linux, other compatible physical and NVENC devices are still pending. The three new test modules of this branch expect measurement in GitHub executioners.

In addition to the [path matrix](#reproduction), run with the six available engines and a new cache by environment. For the OCR, follow the [CPU procedure](PLAN-OCR-GPU.md#repeat-the-measurement-r9).

```powershell
python -X utf8 -m filex certificar --repetir --exportar .filex-cache/r9-certificacion.json
python -X utf8 -m unittest discover -s pruebas -v
python -X utf8 -m unittest pruebas.test_sondeo.ArranqueSimultaneo pruebas.test_pdf_r8 pruebas.test_avi_r9 pruebas.test_libros_r9 pruebas.test_ocr_r9 pruebas.test_rutas_contenido.Documentos
python -X utf8 -m scripts.medir_nvenc .filex-cache/r9-video.json
python -X utf8 ci/paquete.py --sin-red
python -X utf8 ci/integridad.py
```

### Original work allocation for Round 9

| Against | Task | Closure criteria |
|---|---|---|
| Image | Prioritize the direct LibreOffice PNG when the presentation has several slides | Hide one and several slides, also hidden. Warning of the missed ones. Check the explicit selection and previous destination. |
| OCR | Find scanned tables with split cells, multiline text and gap between values | Separate order and accuracy of the figures. Keep the order of the prose to two columns. |
| Books | Review the five partials of Calibre, loss of alternatives in MOBI and the visible foot of the presentations | Contrast text, resources and guide with independent readers. Keep notices of loss. |
| Containers | Extend OpenDML to various tracks and PDFs to compressed revisions | Compare box by page and box per page. Keep truncated controls and obsolete references. |
| Portability | Repeat on another native Linux and computer, with available memory and NVENC compatible controller | Compare 233 inputs, first PCM track, documentary copy and real coding of four samples. |

### Round 8 · Results on 23 December 2026

**Images.** By Ghostscript, PPTX → PDF → JPG and PPTX → PDF → PNG delivered a single image. The first by default produced P1. Indicate
`--pagina 1` or `--pagina 2`, pixels matched the corresponding reference and the result was `ok`. Ask the page 3 the previous file was kept intact. In three-page PDF, indexes, CLI and service were also checked. TIFF retains the sequence [content tests](pruebas/test_rutas_contenido.py).

**Direct route slope.** In the measured installation, PPTX → PNG uses LibreOffice and delivered an image with `ok` for two slides. To choose a specific one can be used `--pagina N`, that passes by PDF. ODP could be generated, but the installed catalog lacked reader to return to image.
The attempts with ODP preserved the output.

**Density.** In Debian, the Intermediate PNG of SVG → PNG → PDF inherited pixels per centimeter. Reading PDF to 150 dpi, a image of 80 × 40 remained 31 × 16. Indicating inches before applying density were recovered 80 × 40. The scale of a PNG of 300 × 150 when writing the PDF to 75 and 150 dpi in the three environments.

**Matrix and certification.** With the code `b686d84` and the 173 probes of
`d7547b9`, planned 1.225 pairs in Windows 216 direct, 243 multi-step routes, 35 identities and 731 pairs without route. It only changed the route of TEX → ODT, which passed through DOCX instead of HTML 243 chains executed, 147 they're `ok`, 64 and left partial and 32 they gave notice.
The warnings were 19 ICO by size and 13 first-page selections.
These include the previous two BMPs, five routes AZW3 and five others from MOBI to AVIF, GIF, JPG, PNG or WebP and one from EPUB to JPG. The last eleven were as complete in the round 7. Step control leaves the comparison of the final content of each string pending.

In Windows and Ubuntu 26.04 in WSL2 the verdicts and the coverage of the 233 direct inputs per motor. In each environment there were 223 complete, five partials of Calibre and five omitted, without failures or notices 233 in another cache by environment. In Debian without network, the 156 common entries, 155 complete and a missing.
The six engines shared machines and the three documentaries shared Docker Desktop. Native Linux and a second physical machine are still pending.

**Tests.** In Windows they were executed 793 cases with seven omissions and zero failures 8,882 Mpx and the RapidOCR CUDA.
In total, 788 approved and five omitted. Three depend on the historical combination of GPU, one of a missing route and one of replacing an open entry, which Windows prevented 64 ubuntu-led tests, including road replacement, and 43 in Debian. It also passed the isolated installation of the package on Windows without a network.

**Video.** The four samples in each system kept codec, pixel format and 24 decodificable tables, including AV1 10 bits 5.508 Free MiB and in the first execution of Ubuntu 4.988 MiB, below the 6.000 MiB of reserve required for the probe. CPU was used in both, also when repeating in Ubuntu. Ubuntu NVENC check corresponds to the round 7.

**PDF and AVI.** In [four mixed or incremental PDFs](pruebas/test_pdf_r8.py) the counts changed from 6, 6, 2 and 3 to 2, 4, 4 and 4, in the order read by Ghostscript. Nine damage or limits controls gave P1. They are supported up to 16 classic Zero Generation Reviews with 4.096 accumulated rows or a complete revision with compressed XRef. They were validated 23 trees 24 PDF of the corpus. The scan above 8 MiB required an estimate.
The reader accepts the additional field `DocChecksum` of LibreOffice.
The [openDML index control](scripts/verificar_opendml.py) rejected them 844 truncated, 15 internal damage and a leftover segment. Pixels with FFmpeg were clogged even when replacing a color without changing the length, if the indexes themselves accept. The test is limited to a track DIB24 to two tables per second and left out of the general verifier.

**Books.** In Pandoc 3.9.0.2 the order of three authors of EPUB to PPTX and ODP was corrected. Three alternative texts were maintained in accessible descriptions and additional title. The visible foot continues to give D9. In [the book essay](pruebas/test_libros_r8.py) AZW3 retained the three alternatives and MOBI6 lost all three. Upon withdrawing the explicit guide to the index, the final page was retained in the body.

**OCR.** In [the 13 ranks of Livestock](PLAN-OCR-GPU.md#round-8--scanned-inventory-and-prose-reading-order) RapidOCR on CPU kept 117 positions, positions 91 values and values 13 the descriptions and units were evaluated by position. The row test lowered the order of order 16 to 9 prose positions to two columns and retained 13 of 13 to a column, the usual order is maintained.

### Round 7 · Results on 23 December 2026

**Tests in Windows.** With the last review they were executed 773 cases, 766 approved, seven omitted and zero failures. Separate geometry tests and the RapidOCR CUDA worker with the raster 8,882 Mpx. Balance of 768 approved and five omitted in Windows. There are three tests of the historical combination of GPU and controller, one of the non-applicable route rasterization and replacement of the open file that
Windows stopped. This last one happened in Ubuntu. The nine integrity controls passed.

**Certification of the revision `a5a470c`.** In Windows and in Ubuntu bass WSL2 the verdicts and the coverage of the 233 there were six engines innings 223 complete, five partials, five omitted and zero environmental warnings or failures. Each imported 233 inputs into a new cache and it was found that it only changed the import mark.
The 173 reference probes were renewed on Windows. In the non-network Debian container the native part coincided, with 155 complete and a missing.
Passed 26 debian-led tests, 38 in Ubuntu and the isolated installation of the package in Windows without using the network.

**Predetermined matrix.** They recalculated the 1.225 pairs after renewing the probes 216 direct routes, 243 multi-step routes, 35 identities and 731 pairs without route. They were executed all the chains again 158 passed, 64 and partial 21 with notice kept the verdict of the round 6. No faults were made in the samples of the matrix 19 ICO and two BMPs derived from the first PDF page.

**Additional case outside the matrix.** It just changed the PPTX tour → JPG, which used to pass through PNG and now by PDF. In a presentation of two slides, without `pagina`, two consecutive JPEGs with verdict were obtained `ok`. The 65.738 bytes matched exactly with the concatenation of the two outputs of 32.154 and 33.584 ImageMagick read the first one `pagina` 1 and 2,
each result coincided in RGB with the respective page of the PDF. Ask the page 3 failed and preserved the previous file. The verdict of the slide sample does not cover multipage behavior.

**Scope of Ubuntu.** Python was executed 3.14.4 in Ubuntu 26.04 bass WSL2, with FFmpeg 8.0.1, ImageMagick 7.1.2-18 and Ghostscript 10.06.0. Ubuntu packages were extracted in a temporary folder, including AVIF and SVG add-ons. The three documentary engines shared with Windows the image `filex-c13@3def4d4b4071`. A temporary adapter converted with
`wslpath` the origins of assembly for `docker.exe`. The conversion times were located in DrvFs. Linux Lock is per user.
Passed the copy and substitution controls of route and the PCM clips from the first track to WAV and FLAC with and without certification. Repetition is left on a second computer and in Linux native with its own client Docker.

**PDF.** The tree reader supports a review with full classic reference board, zero-generation objects and direct or indirect flow lengths. He stopped counting mentions `/Type /Page` in a literal, a commentary and a flow. In that sample the count dropped from seven to four.
A leaf outside the tree doesn't count either. Ghostscript confirmed the four sheets of each of the four synthetic documents in the order provided.
Eight domestic damages P1. In the 24 PDF of the corpus, FileX and Ghostscript numbered a page. The reader validated the tree in 22. For
`patologico_escaneado.pdf` (more than 8 MiB) and `tipico_texto.pdf` (mixed) used the previous estimate.

**Video.** PNG captures of the six paintings on the first track of a MP4 they matched sequential decoding in RGB. Times were 0, 0,2, 0,6, 1,2, 2 and 3 another larger track was as default. Neither that track nor the cardboard were used for capture.
The destination was maintained when requesting table seven or a picture of a cardboard audio [OpenDML](pruebas/test_avi_r7.py) the pixels of the two test AVIs matched with one and two segments. By deleting the second segment, FFprobe continued to announce four tables and only decoded two.
FileX still does not check OpenDML indices.

**NVENC.** In the RTX 5060 Laptop with driver 592.27, the first attempt was postponed when the 5.020 MiB free, with 6.296 Available MiB, FFmpeg 8.1.2 Windows reported that it required API NVENC 13.1 and found 13.0.
The three families completed the conversion by CPU and the initialization was reinvented. the driver was not changed 26.04 bass WSL2, FFmpeg 8.0.1 H.264 and HEVC. RGB test AV1 chose YUV444P and returned “No capable devices found” even though YUV420P and YUV440P NV12 yes, they did.
The probe and the encoder AV1 now they negotiate together 4:2:0 to 8 or 10 bits.
The [control of encoders](scripts/medir_nvenc.py) he read the FileX label and used FFprobe to decode and count the pictures. The four outputs of each environment kept the 24 pictures and depth requested.

| Input 4:2:0 | Windows | Ubuntu in WSL2 |
|---|---|---|
| 8 bits to H.264 | libx264 | h264_nvenc |
| 8 bits to HEVC | libx265 | hevc_nvenc |
| 8 and 10 bits to AV1 | libsvtav1 | av1_nvenc |

**Audio duration.** Ubuntu's first certification failed in MKV → M4A. MKV declared 2,003 s without individual track duration. In the M4A, the AAC media lasted 2,0387 s and the editing list indicated 2,020 s reproducible after omit 880 samples to 48 kHz. FFprobe confirmed the 2,020 s. This M4A interval is used if the duration of the origin track is missing, there is only one edition at normal speed and the clocks match.
Tolerance remains a plot. Versions were tested 0 and 1 of the list and five time, speed or delay controls incoherent.

**Books.** The five conversions of [three chapters](pruebas/test_libros_r7.py) they kept the body, title and the three authors in order. Two added an index and the other three inherited it. The reader distinguished the guide of two identical phrases within the body and detected the 33 alterations. The three pairs that pass through MOBI lost the alternative texts of the three images. They follow the five partials of Calibre. In PPTX and ODP the authors
they appeared in reverse order. D9 warned when making the alternative text visible and the change of an amount.

**OCR.** In [two inventories in Spanish](PLAN-OCR-GPU.md#round-7--spanish-inventories-and-two-column-prose), RapidOCR on CPU has reached the 202 dates, dates 101 codes, the 101 quantities and 202 both orders have been made 89/101 rows and 796/808 exact cells in order. The twelve differences affected descriptions.
They are two digital PDFs of the same organism. In synthetic controls no text appeared in the five gaps. The variant by row altered the prose to two columns, so the usual order in production was maintained.

#### Original work allocation for Round 7

| Against | Task | Checking to close |
|---|---|---|
| OCR | Reserve inventories in Spanish and tables from other sources before adjusting the order | Compare exact rows, figures, dates and codes. Check empty cells and confirm that the prose to two columns remains in order. |
| Books and presentations | Try more MOBI and MOBI designs KF8, several authors and images with alternative text | Detect alterations in the five partial pairs and distinguish an added index of lost text. Keep D9 to changes in content. |
| Video and documents | Test index with variable frequency, multiple tracks and cardboards. Check OpenDML and PDF page trees | Compare captures with decoded sequences and counts with an independent tool. |
| Portability | Repeat on a second computer and with six engines on native Linux | Contrast the reuse of the report, the documentary copy and the first audio track. Register the NVENC controller and admission. |

Integration will bring together the measurements separately and repeat the entries affected before proposing a version. The publication remains pending.

### Round 6 · Presentations, video, books and tables

**Tests.** The Windows Suite executed 750 cases 743 approved, seven omitted and zero faults 8,882 Mpx of the corpus in the cache two omissions were passed apart, the geometry and the real worker RapidOCR in CUDA. Two new row order tests also passed.
In total, 747 approved and five omitted 752 cases.
Three GPU reference controls, one of rasterized to an applicable non-trace text format and a file replacement that Windows prevented. In the RTX 5060 Laptop with driver 592.27, FileX deferred NVENC probes by measuring 5.158 MiB free versus minimum 6.000 MiB. The availability of the encoders was not determined.
Nine tests of integrity of the repository were passed.

**Direct conversion.** In Windows they were executed 233 the six engines 228 outputs, 223 all the controls of the sample were passed and five were left partial. The two identities and the three exclusions remain omitted 5 only changed EPUB → PPTX, alert to
`ok`. They're renewed 173 probes, reused 233 inputs into another cache and the package was installed in a new, networkless environment. In the Linux container without network they passed 155 of the 156 native entries. PDF → PDF was omitted.
The container uses the same physical machines and does not test the documentary engines.

**Paths.** With the renewed times the calculations were again made 1.225 pairs in the revision `0e27777`. They chose 216 direct, 243 multi-step routes, 35 identities and 731 road-free pairs. The other twelve applicable direct cases are motor alternatives 243 chains, including 21 that changed the route. The balance by step was **158 passed, 64 partial, 21 notices and zero judgements**. Adjustment notices are maintained
of ICO in 19 routes and the first page of PDF in AZW3 and MOBI → BMP.
We need to verify the contents from end to end in the chains.

**Presentations.** All six notices D9 of the matrix disappeared.
EPUB and TXT → ODPs passed to complete. AZW3 and MOBI → PPTX and ODP retain partial Calibre verification in the first step. Pandoc’s fixed filter separates the slide properties. The EPUB certification produces a slide instead of two. In the directed tests, the graphic cover, the illustration was preserved, the body and the date of the book together with the description. D9 detected the change of a
the alternative text Pandoc made visible. In a sample with two authors, Pandoc reversed his order by reading the EPUB.

**Video.** `--fotograma N` select from 1 the picture of the first video track in MP4, MKV, MOV, AVI, WebM or GIF. The extraction is measured separately so that an ordinary conversion does not lose the rest of the pictures.
`python -m scripts.medir_fotogramas informe.json` compared the tables 1, 24 and 48 with sequential decoding in RGB. They coincted the 18 PNG.
The six attempts with index 49 the suite also tested BMP and JPEG, CLI and service on Windows and Linux.

**Books.** The sample reader recovered the title and body of 160 lots in the five partial pairs 12.170 standardized characters and 24 more index in the three pairs with MOBI. The three PalmDB outputs had five text records each 15 changes in the amount in initial, central and final records, and 43 structural damages. A sharp letter was tested between records.
The reader is limited to unencrypted test designs. Overall certification continues to require review of the five pairs.

**OCR.** The [two census tables](PLAN-OCR-GPU.md#round-6--numbers-and-reading-order-in-two-historical-tables) including 168 quantities and 24 rows. RapidOCR and Tesseract processed the two blocks and four derivative controls on CPU. In population, RapidOCR recovered 140 of 144 amounts, but only 56 by ordering the same boxes by row, the 140 they were in order and the exact rows passed from
2 to 9 on 12. Density maintained 10/12 rows. The test developed over the same blocks and is out of production.

### Round 5 local · Integrity and portability `407ea94`

**Final verification.** On the first Windows pass, during the parallel loads, two HEVC conversions exceeded time and a local API connection was interrupted. The three went on in the second run, which included four new book controls. The result was from the 735 tests, 724 passed, 11 omitted and no fault. Four omissions were for the detection of Docker. Repeating the four tests of
cancellation with a new cache, all passed, 728 approved and seven omitted. The installation of the package without a network.

**OCR.** The complete [72 readings of the four engines on CPU](PLAN-OCR-GPU.md#c2--historical-fondue-broadsheets).
In the 18 original, Tesseract had the least character error (21,44 %).
RapidOCR recorded fewer editions in the numbers sequences (20), followed by PaddleOCR (35), Tesseract (86) and EasyOCR (159). The reference only has 17 groups of figures. A real lot of tables and inventories is required.
The concurrence of other tests prevents comparison of performance.

**Certification.** They repeated the 233 Windows entries and matched the 233 round verdicts 4. The new documentary image was built with `docker build --no-cache --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13:r5-7f1b8da docker/`. Docker re-utilized the base by digest and re-executed the package installation `3def4d4b4071`.
With the alternative image `ab4df0b2b395` and an empty cache, `--importar` and
`--completar` reused the 156 native entries and repeated the 77 no documentary, no verdict changed, the regeneration of the 41 documentary probes of the alternative image outside the package.

**Native motors in Linux.** FileX was executed with Python 3.13.14 in a container without a net, with a CPU, 512 MiB and the read-only package. The documentary image included ImageMagick 7.1.2-24 with only reading AVIF and without SVG reader. There were eight AVIF preparation errors and three SVG rejections. In seven other cases a different format was written under the AVIF extension with zero return G3 rejected the seven.

They were installed `libheif-plugin-aomenc`, `libmagickcore-7.q16-10-extra` and
`librsvg2-bin` in a separate image. Debian updated ImageMagick to 7.1.2-36. The [recipe](docker/Dockerfile.nativos) he repeated himself with
`--build-arg BASE=filex-c13:r5-7f1b8da` and agreed on 156 results.

| Environment | Passed | Failures | Preparedness errors | Skipped |
|---|---:|---:|---:|---:|
| Linux, documentary image | 137 | 10 | 8 | 1 |
| Linux, with add-ons | 155 | 0 | 0 | 1 |

In both images they passed 85 FFmpeg and three Ghostscript entries.
PDF excluded → PDF. Docker was not enabled inside the container. This measurement and test of the three documentary engines from Windows are different installations. There is a lack of joint test in native Linux.

The combined balance of the 243 chains is of **156 passed, 60 partial, 27 with notice and zero failures**. The two plans that changed and the 19 ICO outputs. For the other chains the evidence of the round was preserved 4. The matrix includes the origin of the results.

**Books.** The [control reader](scripts/verificar_libros.py) interprets the samples without re-invoking Calibre. In the five partial pairs the title and the phrase were matched with the amount. In the three pairs with MOBI appeared also «Table of Contents Start» [tests](pruebas/test_libros_r5.py) distinguished five amounts and three altered titles and rejected 24 damages
the reader only covers the synthetic files without encrypting this essay 6 and KF8 supports UTF-8 and a PalmDOC record of up to 4.096 bytes. Control KF8 supports up to two pages with a fragment per page. The five edges remain partial in the general verifier.

**Text in ODT.** When comparing the 1.225 plans with the round 4 changed only AZW3 and MOBI → ODT. Both routes were repeated. Calibre created the EPUB and the DOCX, and Pandoc produced the ODT. In the text extracted from the two ODTs appeared once the phrase "FileX 2026Text of test." and the artificial author and the date disappeared. MOBI maintained the index. Both cases passed from notice D9 part by first conversion D9
remaining chains correspond to presentations.

**Document copy N40.** In a gateway 3 MiB synchronized the writing of another thread with the first block of the private copy. Before the change, FileX reached the point of invoking Docker in the three cases. After the change, Windows and Ubuntu in WSL2 the three cases in each environment were rejected. The rewriting of the same size, the truncated and the enlargement was tested. The simulated executioner received no request, the previous output was retained and the extension was maintained
with real Pandoc on Windows, a change after copy left the original text intact. Windows prevented replacing the open route.

In the confined entries the documentary copy is limited to the initial size, the dates are checked and the bytes are copied from the already open descriptor.
Two matching readings do not guarantee an atomic snapshot. Continues native Linux slope. See [the test of concurrence](pruebas/test_documentos_fiabilidad.py).

**Icons.** They repeated the 19 chains with notice I1. They decoded 137 images DIB32 independent 5.240.320 RGBA pixels coincided with the reduction of the intermediates through ImageMagick, in the same order and with the expected dimensions 121 tables of five GIFs, 11 pages of nine TIFF and five PNG. All were opaque. A separate test included alpha 0, 128 and 255 with and without reduction.
The [ICO Cocktail](scripts/validar_ico.py) validates the last step. The reduction and loss notices of animation times remain relevant.

**FFmpeg.** In the Linux container of this same machine, with Python 3.13.14 and FFmpeg 8.1.1-4, they're all over 85 direct conversions by CPU and the six networkless audio tests. In Windows FFmpeg decisions were checked 8.1.2. With 776 Free and 6.000 Minimizing MiB, FileX chose `libx264`,
`libx265` and `libsvtav1`. A non-existent coder name was tested.
The memory and driver error responses were simulated.
After a transient error the following request can try again NVENC.
You will try another controller and repeat on a second physical computer.

### Round 4 · Books, presentations and pages in `0bcd7ac`

**MEASURED on 22/12/2026** in Windows with the six reference engines.
Certification 233 inputs 222 complete, five partials of Calibre, a warning D9, five exclusions and no faults. The new step EPUB → Pandoc PPTX turned a sample generated from Markdown.
When inspecting the XML, the first slide contained an ISO date from the metadata. The second contained the original title and paragraph D9 continued to draw attention to the additional text.

The renewing of the 173 probes, 41 the import in another cache of the same machine re-utilized the 233 entries with identical verdicts were maintained 232 of the previous verdicts, including each omission 1.225 pairs of the matrix, 35 are identical and 731 they have no route with the current limit 208 direct pairs and 251 chains. In the installation with probes are 216 and 243. There are 144 multi-step routes
two leaps, 90 three and nine of four 72 tours with respect to the catalogue 459 achievable pairs.

| Chain measures | Total | `ok` | `ok_parcial` | `aviso` | Failure |
|---|---:|---:|---:|---:|---:|
| Documents with Docker | 203 | 147 | 33 | 23 | 0 |
| Native motors | 40 | 9 | 25 | 6 | 0 |
| Total | 243 | 156 | 58 | 29 | 0 |

The 243 chains were executed again. Engines and steps were matched with the final plan. The verdicts correspond to each step. Content controls from origin to destination are still needed to generalize the results.
The seven chains that failed now deliver file with notice.

Of the 29 warnings, 19 are ICO, two of the page in BMP and eight of text D9.
Of the 18 chains with D9 in the previous round, six went to complete, ten to part and two kept D9 (AZW3 and MOBI → ODT). The other six text notices were given when creating presentations, including the five failed and EPUB → ODP. EPUB → PPTX is counted separately as direct conversion.

In repetition AZW3 and MOBI → ODT was extracted the text from each step.
Pandoc added title, `Unknown` and date as they moved from EPUB to HTML. When creating the ODT they repeated title and author. The paragraph of the test was retained.
That duplication must be avoided without deleting any repetitions of the document.

**Targeted test of the seven conversions that failed in the round 3**

- AZW3 and MOBI → BMP delivered the first page of the intermediate PDF with a warning P1. The second was also extracted on explicit request. In a three-page solid PDF, each pixel was clipped from the three selections. A non-existent page left the previous file intact.
  The conversion to ICO kept the three images in the original order.
- TXT → ODP and AZW3 or MOBI → PPTX or ODP passed through EPUB without separating the book from their images. In the illustrations test, text, amounts and traces of EPUB, PPTX and ODP resources were collected. Identity control of the images starts in the intermediate EPUB. By making the MOBI sample, Calibre had already transformed a PNG into JPEG.
- In the image `filex-c13@3def4d4b4071`, Pandoc 3.9.0.2 with Lua rejected five missing or external images without posting the PPTX. The relationship between resources and slides was also checked [the adapter's tests](pruebas/test_recursos_r4.py).

**Titles and authors** · The [metadata bank](scripts/medir_metadatos.py) compares the steps common to the 18 chains with D9 the previous round and additional controls 10 Pandoc 14 alternative steps with Calibre kept the standard text without notices, including two intentional repetitions of a title and an author. It remains to check the fidelity of the document properties
`Unknown` or `salida` in empty properties and Pandoc may lose the title and the author when passing from DOCX to ODT. Planning takes into account the sequences that duplicate metadata and those that lose format when passing through TXT.

**OCR** · The [independent bank of FoNDUE](PLAN-OCR-GPU.md#c2--historical-fondue-broadsheets) includes 18 four-fold pages with corrected references. It is measured apart from conversions and synthetic bank. The two engines read the same pages on CPU. The fingerprints of the originals, PNGs, references and XMLs were checked.

| Engine | Character error | Word Error | Editions in the sequences of figures |
|---|---:|---:|---:|
| Tesseract | 21,44 % | 33,20 % | 86 |
| RapidOCR | 45,78 % | 58,77 % | 20 |

References only include 17 groups of figures. The inserts explain that the editions can exceed that total. These print samples of the nineteenth century are not enough to choose a value reading engine.

They're complete 60 readings on CPU, 36 original and 24 turn controls.
There were no empty outputs. Other document families, blank pages, PaddleOCR and EasyOCR are missing [validation between machines and performance](#round-4--portability-and-performance).

**Integration** · The Windows Suite has registered 724 and seven omissions.
Three sub-cases of the same test were missed that simulated the Calibre output by taking the last argument as a destination. With the cover option at the end, the simulation wrote in another name `77eb9b7`, the complete certification module was repeated and the seven tests passed.
They all stayed 717 approved and seven omitted. Nine integrity controls and isolated installation of the network package passed.

### Round 3 · Review of chains in `ffede1c`

**MEASURED on 22/12/2026** in Windows with the six reference engines. Direct certification was repeated without reusing inputs 222 complete, five partials of Calibre and five omitted, without notices or failures.
In another cache of the same machines the reused 232 inputs were renewed 172 probes and the isolated installation without network was checked.

| Group | Pairs | `ok` | `ok_parcial` | `aviso` | Failure |
|---|---:|---:|---:|---:|---:|
| Documents with Docker | 204 | 141 | 25 | 31 | 7 |
| Native motors | 40 | 9 | 25 | 6 | 0 |
| Total | 244 | 150 | 50 | 37 | 7 |

The previous counts remain in [the historical matrix](#roadmap).
In the final installation they were chosen 215 direct pairs and 244 chained (142 two steps, 90 of three and 12 the catalogue without probes chose 207 direct and 252 chained (147, 91 and 14). Changed 78 plans for the catalogue and 30 chains with respect to measurement `708695d`. They kept it 35 identical pairs and 731 without route.

After the complete sweep, they repeated 99 tours, including tours 12 that changed with the last calibration, the ICO, BMP, PPTX and ODP destinations and the routes that pass through GIF 145 measurements with the same steps and motors. Each tour was taken with the final plan, without duplicate pairs or omitted. The state reflects the controls of each step. Integral fidelity
only in the samples described.

**Changes compared with the 25 previous judgements**

- The 19 ICO conversions produce a readable output with proportional adjustment notice. Each GIF image is preserved as a static image 121 inputs to the five videos 256 × 144 with the directory.
- TXT → PPTX works by ODT, with HTML or DOCX before Markdown. Controls included two sections, tilds, lists and quantities.
- They're still failing TXT → ODP and AZW3 or MOBI → PPTX or ODP. Pandoc returns 99 in Markdown → PPTX. The resources of the intermediate book are missing.
- AZW3 and MOBI → BMP failed again as they passed through TIFF. ImageMagick wrote several BMPs and missed the unique output (G1). The previous result by PNG was only the first page.

**Pages and tables** · The pixels of a three-page PDF and the two- and three-page PDFs generated from the AZW3 and MOBI.
Passing through TIFF, the eight ICO images coincided in order with their reduced pages. PNG only showed the first of each document. TIFF is prioritized compared with PNG or JPEG for PDF → ICO or BMP. You will need to define the selection of page or the delivery of several BMPs.

In the 30 video routes were compared RGB miniatures 32 × 18 against each GIF recomposed table. Prior to the adjustment, the nearest position was agreed 77 of 121 PDF and PDF pages 81 of 121 TIFF. After re-establishing the tables before writing pages, the 121 miniatures matched exactly in both formats. AVIF, WebP and ICO also retained the nearest position in the 121 the five JPEGs looked more like the last picture.
These measures do not credit the duration or the fidelity to full resolution.

**Partial and warning** · There are 19 routes with ICO notice and 18 with text differences D9. D9 activated in 20 steps. AZW3 → ODT and MOBI → ODT's been activated twice.
Eight notices of D9 before they were hidden by a partial of Calibre in a previous step. The summary now prioritises the notice 18 warnings D9 previous, eight were resolved by contrasting cells or anchors, six were complete and two retained a later partial. Visible additions of metadata remain pending 50 partisans are distributed between 25 documentaries and 25 routes by GIF.

**Return** · During integration they were executed 705 test with the corpus.
Passed 698 and seven cases were omitted from the same cases as in the [local controls](#docker-and-local-controls). Following the latest planning, tables and priority changes, 126 specific tests, all approved. Both counts overlap.

```sh
python -X utf8 scripts/medir_gif.py --comparar-cuadros
python -X utf8 -m unittest pruebas.test_cuadros_r3 pruebas.test_grafo_rasteriza pruebas.test_rutas_contenido.Imagen pruebas.test_ico_r3 pruebas.test_d9_r3 pruebas.test_verificacion_cobertura pruebas.test_presentaciones_r3 pruebas.test_rutas_portables.Catalogo pruebas.test_sondeo
```

### Starting point of the rounds

**MEASURED** on Windows, Python 3.11.18, with the [environment of the README](README.md#measured-coverage) and concurrent work. Figures describe quality and coverage. Times of this round include loading of other tasks.

| Task | Result | Pending |
|---|---|---|
| A1 | Pandoc retained the text after updating the original on Windows and WSL2. In WSL2 the route was replaced, and both of them removed the private copy. | Native Linux and changes during copying WSL2 drvFs and Windows Docker client were used. |
| B1 and B2 | Four correct PCM clutters. Four FLAC matched with PCM24 and the maximum error regarding floating samples was less than one step PCM24. The four truncated controls were distinguished. | Other physical machines. |
| C1 | [Comparison on 24 pages per motor](PLAN-OCR-GPU.md#reading-order-by-geometry) with original reference by columns. | Validation of independent real documents. |
| I1 | Reproductive matrix with two disjoint lists and comparison of the local plan with the reference. | Verify the content of each route, including any alternative selected when changing costs. |
| A2 | The three documentary alternatives retained the test text. The five book conversions exceeded re-reading and modified encryption control. | An independent reader and internal verification of MOBI and AZW3. |
| I2 | The certification recovered the four cases of FLAC 222 complete, five partials, five omissions and zero failures 172 probes. | Check in a different physical installation. |
| C3 | The interval was selected 2–3 of a four-page PDF with Ghostscript and RapidOCR on CPU. JSON retained the source numbering. | Mixed PDF, pre-storage limits and desirable layer. |
| I3 | They were classified 244 couples chained without duplicates 33 tours that changed plan. | Jumping verdicts still require independent stretches from end to end. |

### Docker and local controls

**C51** · It was preserved `filex-c13` (`3def4d4b4071`) and built
`filex-c13:r4-708695d` (`50acccc9bfde`) with Docker 29.7.2. The compilation re-utilized the packet installation layer. The identity change invalidated 40 probes, 16 of LibreOffice, 16 Pandoc and eight of Calibre. With the new image and an empty cache, `--importar` and `--completar` reused the 156 native entries and re-evaluated the 76 documentaries were obtained 67 complete, five partials and four omitted from the documentary.
The 40 probes were regenerated outside the package to preserve the reference.
They are to test the installation without previous layers and another machine, and to decide whether a fixed image is distributed.

```powershell
docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13:r4-708695d docker/
# In a test session, with a previous report of the reference image.
$env:FILEX_IMAGEN_DOC = "filex-c13:r4-708695d"
$env:FILEX_CACHE_DIR = "$PWD\.filex-cache\prueba-c51"
python -X utf8 -m filex certificar --importar informe.json --completar --exportar c51.json
```

**Local return `708695d`** · With the corpus LFS and the six engines,
`python -X utf8 -m unittest discover -s pruebas -v` executed 678 tests on Windows 671 and seven were omitted. Three required the GPU reference configuration, one required a rasterization route to text, another the optional OCR worker, another a missing ray and the last one replace an open entry in Windows. The isolated package passed `python ci/paquete.py --sin-red`, including checking your five probing files.
After adjusting the bank's composition in `0d848c8`, passed their eight specific tests with `python -X utf8 -m unittest pruebas.test_banco_ocr -v`.
The 192 PNG evaluation coincided byte with reference both with available RAQM and without it.
In `3c90ea1` the affected modules were repeated
`python -X utf8 -m unittest -v pruebas.test_banco_ocr pruebas.test_rutas_portables.DocumentosEnDocker`.
Passed 12 of 13 tests. Windows prevented the replacement of open entry.
This repetition includes the two new content controls in PPTX.

### Roadmap

**MEASURED** on 35 extensions. The two configurations retain 35 identical pairs and 731 without route. Each row of this table counts format pairs.
Direct certification counts each separate engine option.

| Configuration | Direct | Two steps | Three steps | Four steps | A3 | B3 |
|---|---:|---:|---:|---:|---:|---:|
| Catalogue without additional probes | 207 | 147 | 92 | 13 | 209 | 43 |
| Six engines with renewed probes | 215 | 142 | 91 | 11 | 204 | 40 |

When crossing the chosen pairs with motor certification, the 215 direct routes of the installation correspond to 210 and five partials.
The other 17 incoming of the report 232 are 12 complete alternatives that the planner did not choose as direct and the five omissions 731 road-free pairs do not generate a conversion that can be certified.

In the first local measurement, 109 pairs changed from paces or engine to the catalog. Eight became direct. An example of bridge change is DOCX → EPUB → TXT instead of DOCX → MD → TXT. The alternative test with Markdown isolates that chain so that the cost-choice does not conceal its result.

**Initial sweep** · The execution of the 244 installation plans after adjustment A6 and before multiple ICO control. A sample generated by origin and initial motor was used. Table figures are vereditable from the steps.

| Group | Plans | `ok` | `ok_parcial` | `aviso` | Failure |
|---|---:|---:|---:|---:|---:|
| A3 · Documentaries | 204 | 135 | 31 | 17 | 21 |
| B3 · Native | 40 | 9 | 30 | 0 | 1 |
| Total | 244 | 144 | 61 | 17 | 22 |

**A3** · The 13 documentary origins failed when writing ICO. AZW3 and MOBI also failed to BMP as they passed by PDF and TIFF. In the MOBI control, ImageMagick produced three BMPs numbered and missed the single file requested.
The other six routes failed by converting Markdown to PPTX, with origin AZW3, MOBI or TXT and PPTX or ODP destination. Pandoc returned 99. In TXT and AZW3 markdown referenced missing images of the intermediate EPUB.

**B3** · De 40 native plans executed, nine gave `ok` and the 30 that they passed through animated GIF `ok_parcial`. Failed PDF → TIFF → ICO by dimensions. In separate controls with intermediate PNG, the size and two color bands were compared in eleven pairs of PDF and SVG A4 to 150 dpi produced 1.240 × 1.754 pixels, off the limit of ICO 20 dpi was obtained an icon of 165 × 234. No change in default size.

**Post-sweet correction** · `python -X utf8 scripts/medir_gif.py` registered 24 GIF video and video frames 25 for AVIF, WebP, PDF and TIFF kept the count. JPEG produced a video image. The five ICOs published as partial declared width 64 though 121 tables
320. After contrasting each entry of the directory with the DIB or PNG headers, the five cases returned G2 and none published the file. In this version, the command returns different code from zero when playing those rejections.
The size control does not show visual fidelity or frame order.

**Balance after renewing the ICO probes** · In `708695d`, plan 85 pairs differ from the base catalog. Between the two local measurements changed 33 chains. These chains, previous failures and all ICO destinations were re-executed in total 50 for the other 194 the measurement of the same route was preserved 244 routes match
with the final plan. The balance combines the two past.

| Group | Plans | `ok` | `ok_parcial` | `aviso` | Failure |
|---|---:|---:|---:|---:|---:|
| A3 · Documentaries | 204 | 136 | 31 | 18 | 19 |
| B3 · Native | 40 | 9 | 25 | 0 | 6 |
| Total | 244 | 145 | 56 | 18 | 25 |

The 25 judgements are distributed between 14 engine rejections when writing ICO, five incoherent ICOs detained by G2 and six presentation routes that require missing images. TIFF switch to PNG allowed to produce a BMP from MOBI and AZW3. It remains to confirm which page retains each output and how FileX should treat multipage documents with unique image destination.

**Alternatives to PPTX** · Eight four-step chains were forged.
TXT → ODT → HTML → MD → PPTX and TXT → ODT → DOCX → MD → PPTX produced a slide with `FileX 2026` and the full sentence. In the other six, TXT, MOBI and AZW3 they went through EPUB, then HTML or DOCX and finally Markdown.
Pandoc returned 99 when writing PPTX. The two routes that resulted do not replace predetermined planning or modify the balance of the 244 pairs. Add ODP at the end would require a fifth step.

Of the 56 partial chains, 25 they pass through GIF and end in AVIF, JPEG, PDF, TIFF or WebP 31 recorded 30 partial Calibre and Markdown to PPTX with Pandoc. A string brings together two partial steps 18 notices come from six Pandoc conversions.

| Step with notice | Chain affected |
|---|---:|
| HTML → EPUB | 7 |
| MD → PPTX | 3 |
| MD → EPUB | 3 |
| EPUB → DOCX | 3 |
| MD → DOCX | 1 |
| MD → ODT | 1 |

**Control D9** · They repeated the 18 routes and matched all the steps and verdicts. In another past, the text was compared D9 after standardizing Unicode and removing spaces. Four differences were observed in the samples.

| Source | Paths | Difference in step with notice |
|---|---:|---|
| CSV, XLSX | 3 | Two Markdown separators disappear 24 scripts when writing PPTX. |
| PPTX | 5 | Disappear the identifier `{#slide-1}` as you move from Markdown to DOCX, EPUB or ODT. |
| RTF, TEX | 7 | When writing EPUB from HTML the extracted text incorporates `salidasalida`. |
| TXT | 3 | When writing DOCX from EPUB the extracted text incorporates `salidaUnknown`. |

Six-check packages were opened. From CSV and XLSX the nine PPTX cells retained row, column and value. From PPTX, DOCX retains the header and its paragraph without the Markdown identifier. From RTF and TEX the HTML title `salida` appears on the cover and as header of the chapter in EPUB.
From TXT, the title `salida` and the author `Unknown` of the EPUB metadata go to visible DOCX paragraphs with styles `Title` and `Author`.

Notices are kept because adds can be visible
`DocumentosEnDocker.test_tabla_de_csv_y_xlsx_conserva_celdas_y_orden_en_pptx` passed in both origins. We need to check cases with empty rows, combined cells, links to the identifier and deliberately repeated titles.
Removing scripts, keys or words in general could hide changes.

**Priorities registered before the round review 3**

1. Check the conservation of pages and resources by converting books into images or presentations. Solve the transfer of the cover on the routes used by EPUB → Markdown → PPTX. Evaluate whether ODT for TXT should be prioritized → PPTX in documents with lists, tables and several sections.
2. Define the output size ICO and the selection of frame. Keep the rejections if the directory does not match the actual content.
3. Validate the four differences D9 and the 56 partial results per leap. Crossing the 145 results `ok` with independent content controls before attributeing fidelity to the entire chain.

### Reproduction

Run from the clone, with the engines in the PATH and a new name for each report. The JSON executions include the verdicts by step. The field
`contenido` is pending because text, PCM and colors are independent tests. The last two orders execute real conversions with temporary samples. A blockage or failure gives a different output code from zero.

```sh
python -X utf8 -m unittest -v pruebas.test_rutas_portables pruebas.test_rutas_contenido
python -X utf8 scripts/matriz_rutas.py --grupo A3 --salida A3.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --salida B3.json
python -X utf8 scripts/matriz_rutas.py --instalacion --salida instalacion.json
python -X utf8 scripts/matriz_rutas.py --grupo A3 --ejecutar --salida documentos.json
python -X utf8 scripts/matriz_rutas.py --grupo B3 --ejecutar --salida nativas.json
```

## Work allocation

Three technical officers (A, B and C) and one coordination person (I).
The letters identify custom that can be reassigned when changing rounds.
**Progress by unit.** If the second machines is missing, external measurement is pending and independent local works can be followed.

| Round | A · Documents and Docker | B · Conversions and CPUs | C · OCR and GPU | I · Coordination |
|---|---|---|---|---|
| 1 | N40 | Audio and portability | Reading order | Roadmap |
| 2 | Calibre and alternatives | FLAC and PCM controls | Independent evaluation | Integrate verifiers |
| 3 | Documentary chains | Remaining chains | PDF and OCR | Conciliate coverage |
| 4 | C51 and installation | FFmpeg and GPU | Profiles and performance | Compare environments |
| 5 | Clean environment | Regression of formats | OCR return | Certify the candidate |

## Round 1 · Simultaneous start

The four orders are from the same review. Before you start, I register the SHA, the identity of the Docker image and the versions of the engines.
In each work tree, it is verified that the LFS corpus contains real files and assigns a cache and a directory of own results.

### A1 · `cpu/r1-n40` · Reference Docker

- [x] Check [the limit N39](bench/toctou-fd.md) and the test
  `EntradaDeContenedor` in `pruebas/test_rutas_portables.py`. Book
  `filex/nucleo.py`, `filex/trabajo.py` and new test N40 for A.
- [ ] With controlled test files, check in Windows and Linux that the content received matches the validated or that the operation is safely rejected. Keep traces of the actual concurrence and cleaning.
- [ ] Delivering on a platform the attempts, the cases with confirmed participation, the rejections and discrepancies. If no contest was observed, the test is unfinished. A discrepancy blocks the affected integration.

### B1 · `cpu/r1-audio` · FFmpeg by CPU

- [ ] Run `python -X utf8 -m unittest -v pruebas.test_rutas_portables.FidelidadAudio` in the second machine. Register system, interpreter, FFmpeg and track chosen.
- [ ] Deliver four PCM cleaves from the first track of a MP4 of two tracks, towards WAV and FLAC, with and without certification. Demand equality byte a byte.
- [x] If only the first machines is available, prepare samples A6 of B2 in `pruebas/test_rutas_contenido.py`. Local repetition does not close B1.

### C1 · `gpu/r1-columnas` · Unique access to CUDA

- [x] Book `filex/sidecar.py`, `filex/ocr.py` and the OCR tests. Keep the text boxes and rebuild the column order. Adjust only with development. Include controls of a column and headers of full width.
- [x] Compare before and after with the original reference by columns and the same engines and images [the bank and its orders](PLAN-OCR-GPU.md#synthetic-benchmark-of-240-pages).
  Inform by motor the error of characters and words, exact and empty figures.
- [x] Measure the effect of the order by page and family 24 column pages improved 24 with RapidOCR, 22 with PaddleOCR and 11 with EasyOCR.
  No worse 168 text was retained in the three engines.
- [ ] To reach improvement in the 24 pages of two columns with each motor.
  Two are missing with PaddleOCR and 13 with EasyOCR. Keep the original reference.

### I1 · `nucleo/r1-matriz` · Conversion-free planning

- [x] Create a reproducible enumerator in `scripts/matriz_rutas.py` keep going
  `Catalogo.test_todos_los_pares_del_catalogo_de_adaptadores`. Register review, engines, origin, destination, steps, download motive and warnings.
- [x] Contrast the 1.225 base catalog pairs with previous count 35 equals, 731 without route, 207 direct and 252 chained (147 two steps, 92 of three and 13 explain differences by installation or profile.
- [x] Crossing with `pruebas/test_rutas_contenido.py` and existing reports.
  Distinguish calculated plan, execution, content verification and blockage.
  Deliver two unsuitable lists for A3 and B3. Recalculate if the graph changes.

## Round 2 · Direct conversions and OCR precision

| Task | It can start when | Delivery to close |
|---|---|---|
| A2 · Books and documents | A1 release the reference Docker | Five pairs of Calibre with text and internal properties checked in full and degraded samples. Separately measure DOCX → MD → TXT with Pandoc, EPUB → PDF with Calibre and EPUB → HTML with Pandoc. Register each original engine blocked even if your alternative works. |
| B2 · FLAC | There are samples of the four origins | Compare the effective accuracy of M4A, MOV, MP4 and WebM to FLAC. Document why each notice is kept or changed A6 and add a degraded control. |
| C2 · Quality OCR | The reservation of real documents can start R1. The final evaluation requires C1 freeze | Independent Corpus with revised references. Report errors, dates, figures, tilds, rotations and empty pages per engine. Keep real results separate from synthetics. |
| I2 · Verification | A2 or B2 provides its cases | Separate integration of changes in `filex/verificador.py` and `filex/contrato.py`. Compare 12 cases with reference. Keep the two exclusions apart by identical format. |

A2 and B2 deliver tests in separate modules. I2 is the only one responsible for editing the two shared files. Any notice or partial result that the evidence still warrants.

## Round 3 · Chains and PDFs

- [ ] **A3**, after I1 and documentary changes I2, run every plan using Docker. Check text, amounts, tables and pages in complex documents.
- [ ] **B3**, after I1 and audio-visual changes in I2, execute the rest.
  Check tracks, frames, transparency and depth as appropriate.
  Include OpenDML, ICO with various sizes and frame selection. Register the pending decisions on video → image out of the success account.
- [ ] **C3**, after C1, work in `filex/ocr_pdf.py` and `filex/ocr.py`. Limit resources before rasterization, selecting pages and retaining native text in mixed PDFs. Separately check the lookable layer, alignment, selection and visual fidelity. Include several PDF trees.
- [x] **I3** collect both lists by pair and review. Register the real road, verdict by step, final property limped and motif of each block. If a route changed from I1, register the new plan and repeat it. Close the count without duplicates or pairs without classification. Report how many remain unchecked.

## Round 4 · Portability and performance

- [x] **A4 · Docker**, when finishing the uses of the reference image in A1, A2 and A3, preserves its identifier and reconstructs C51 with another label. Check the renewal of the 40 documentary probes.
- [ ] **A4 · Portability**. Try clean installation on Linux with six engines and other physical machines. By importing a report with
  `--completar`, compare reused and repeated entries with incompatible.
- [ ] **B4** FFmpeg test with other controllers and compilations. Distinguishing memory lack, absence of the encoder and initialization failure. Verify the alternative by CPU. Coordinate changes `filex/gpu.py` with C4.
- [ ] **C4** checks installations with and without GPU, networkless inference and device profiles. Validate weights, model, rasterizer, adapter and versions with a short test. Measure three boots and twenty readings by size and engine.
  In batches 1, 10 and 50 pages record median, p95, total, maximum RAM and minimum free VRAM.
- [ ] **I4** compare platforms and registers real omissions. In a single GPU, book first B4 and then C4 under the project lock. During performance measurements, suspend the concurrent loads on that machine.

## Round 5 · Integration and release candidate

- [ ] The integrator freezes a revision, collects accepted changes, refreshes affected probes and records outstanding limitations. A checks installation, B reviews format regressions and C repeats OCR on the frozen revision. Schedule resource-intensive tests separately.
- [ ] The integrator runs the [integration checks](PENDIENTE.md#integration-checks). Compare the original 232 entries with the baseline of 218 passes, five partial results, four warnings, five skips and zero errors. Investigate regressions and document inventory changes. Measure EPUB → PPTX separately and test D9 against modified text. Report OCR and multi-step routes independently.
- [ ] Check the full suite with the corpus, all nine integrity checks, isolated package installation and CI on Linux and Windows. Choose a version and update the guide, changelog and metadata before validating the final revision. Verify the remote SHA after integration. Publishing a tag requires a separate decision.

## Handoffs between rounds

Use a separate branch and output directory for each task, following the [resource allocation guidelines](CONTRIBUTING.md#2-coordinate-work-by-resource). The integrator consolidates `PENDIENTE.md`, CI inventories and shared probes. When a change affects someone else's file, provide the test and coordinate the handoff. Keep personal reports and caches outside Git.

Include the task ID, SHA, owner, changed files, command, interpreter, environment, load, sample, result, reasons for skips, evidence and next dependency. Distinguish **MEASURED** findings from **PENDING** work. For a blocked task, record the missing dependency and identify work that can proceed.

**Independent follow-up.** The [historical inventory](PENDIENTE.md#3-historical-inventory-status) tracks C28, C36, C7 and external SnapOtter checks. In this plan, MCP and the folder watcher depended on a validated OCR contract and review of Windows executable resolution. See [Round 12](bench/ronda-12.md) for later integration results.
