# FileX benchmarks and measurement conditions

[December 2026 comparison](bench/comparativa-2026.md) covers routing, audio preservation, batch failures and OCR across a shared set of fixtures.

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/BENCHMARKS.md)

This historical summary draws on the 100 reports tracked under [bench/](bench/) on 4 September 2026. The original review began on 3 September. Each figure was checked against its source section, following [the measurement guidelines](CLAUDE.md) and pitfall 55. Sample sizes, equipment and input characteristics determine how to interpret each result. For current coverage, see the [README](README.md#measured-coverage).

## Summary

| # | Measurement | Interpretation | Source |
|---|---|---|---|
| 1 | In-process header verification took 24.2 ms across 39 reference commands, **0.032%** of 74.865 s of conversion time. With `ffprobe` or `magick identify`, the ratio rose to 9.6%. Verification took longer than conversion in 15 of 39 cases. | The verification method determines the overhead. | [Verification cost](bench/coste-verificacion.md) §3 |
| 2 | In-process header reads were **145× faster** than subprocess calls. Median times were 0.372 ms and 54.06 ms per file across 53 outputs and 15 repetitions. | Process startup dominated the cost. | [Header reads](bench/coste-verificacion.md) §§0, 4 |
| 3 | GPU acceleration provided a **7.68× speedup** for one long video and **4.10×** for a batch of eight short clips. | Report clip length and batch size with each speedup. | [NVENC](bench/hito2-nvenc.md) §5 |
| 4 | FileX added **3.6%** (27.2 ms) to a direct `ffmpeg` NVENC run of 753.5 ms (nine runs, five-second clip). | Most of the GPU speedup remained available. | [NVENC](bench/hito2-nvenc.md) §5 |
| 5 | Locking took **0.319%** of conversion time. The mutex, file lock and NTFS identity check took 1,169.7 µs (20,000 samples per cell) against a 367.0 ms `png→webp` conversion (11 samples). | Coordination between `filex` processes added little overhead in this test. | [Lock measurements](bench/cerrojo-unico.md) §5 |
| 6 | On the same machine and day, containerized FileX handled **7/7** conversions. Gotenberg handled **6/7** and failed on `epub→pdf`. FileX took **7.21× as long** by median (11 runs per route). | FileX covered one additional conversion at higher latency. | [Coverage](bench/gotenberg-y-mcp.md) C35 and [latency](bench/oraculo-y-gotenberg.md) §2.2 |

---

## 1. Cost of checking the five verification criteria

**The central figure: 0,032 %.** The 39 orders of the gold standard convert 74.865 ms;
check them out 39 with the motor in process costs 24,2 ms. By category, the ratio goes from 0,14 % (pdf) to 0,36 % (data), and **the worst individual ratio of 39 is the 3,14 %** — there's no case to verify that you come near to cost what to convert. *(`bench/coste-verificacion.md` §2 and §3.)*

**The saving that cannot be separated from the figure:** that figure requires reading headers in process `ffprobe`/`magick identify` —the "obvious" implementation that a reader would give for granted—the cost per file goes up to 54,06 ms (**145× more expensive**) and, in sustained batch, the ratio to verify/convert rises to **9,6 %** on the 39 orders; **15 of the 39 (38 %)**, check with subprocesses costs **more** to convert, to **397 %** in
`flac → wav`. Parallelism does not save it: the climbing is stagnating in ×1,79 with 24 threads on 12 cores, because the neck is the creation of process, not the CPU or the disk.
*(`bench/coste-verificacion.md` §3 and §5; the 145× also in §0 and §4.)*

**What the verification catches, and at what cost.** Reproduced with the two engines (in process and by subprocess), the verifier catches the five actual faults documented in the project, with **0 false positives on 53 gold standard outputs**:

| Failure | Source | Cost of detecting it (in process)) |
|---|---|---:|
| PNG with extension `.avif` | ConvertX | 22,4 ms (cold; hot, equal to the rest) |
| Lose an audio track (`ffmpeg` without `-map 0`) | ConvertX and SnapOtter | 0,99 ms |
| Degradation 16 to 8 uninformed bits | SnapOtter | 0,28 ms |
| Non-solicited re-size with bars | `image-worker-mcp` | 0,43 ms |
| File for 0 bytes declared successful | `video-audio-mcp` | 0,25 ms |

*(`bench/coste-verificacion.md` §6.)* The first three are exactly the faults that
`bench/competidores.md` §5.1, §5.2 and §5.5 documented by making the actual corpus convert to SnapOtter and ConvertX (see §4 down).

**A failure that neither the signature vocabulary catches, and that does catch a rule of law 0 cost.**
`magick x.png y.group4` (and others 21 pseudoforms of ImageMagick) returns `rc=0` and deliver a **PNG** with the desired extension — the same pattern as the `.avif` convertX, produced by a front-line engine, 22 times in the same session. Neither the old signature vocabulary nor the enlarged one detects it (0 of 22): we need the rule **G6** (*the output shares signature with the entrance and it was not that what was requested*), that you don't need to know anything about the target format
and **costs 0** because the two firms are already calculated, about the 53 gold standard outputs, G6 it doesn't give a false positive. *(`bench/firmas-contrato.md` §7.1.)*

**The fifth point (that the engine wrote nothing out of the declared) has a measured cost and depends on the confinement.** With disposable work directory (number only after), the full contract passes from 0,4254 ms to 0,4722 ms: **+11,0 %**. No disposable directory, about a real shared directory 1.000 files, the census before+after costs 3,66 ms: **×8,6 the entire contract**, and it comes out of the hot road.
*(`bench/contrato-quinto-punto.md` §2.2.)*

**How much it would cost a third party to replicate this.** The complete verifier (without external dependencies: only the Python standard library) are 1.503 lines, of which only the 26 % (333 lines) is the logic of the four points; the 53 % (671 lines) is to write the header pairs of each format — PNG, JPEG, WebP, GIF, TIFF, ISO-BMFF, EBML, Ogg, RIFF, FLAC, MP3, PDF, CSV/JSON — which is what buys the factor 145×. And the first version, written to
the letter of the contract, gave a **17-19 % of false positives** before corrections: the actual implementation cost is not the specification, it is the part that is not seen until you run against a gold standard. *(`bench/coste-verificacion.md` §1.2 and §7.)*

---

## 2. Video acceleration with NVENC by input size

**Central refutation: the lot dilutes, does not concentrate.** `HUECOS.md` I had declared the lot as *«the only stage where the 8,39× HEVC decides something»*. Measured with the real track (`Servicio.batch`, the one that uses the four surfaces) on a folder 8 clips 5 s:
GPU 7.645,6 ms versus CPU 31.330,0 ms (n=3), **×4,10** (a second independent harness gave ×4,43: the order of magnitude is reproduced **same batch**, a loose conversion 20 S da **×7,68** (14.588,6 ms compared with 1.899,7 ms). *(`bench/hito2-nvenc.md` §5.)*

**The mechanism, measured, not supposed:** the startup `ffmpeg`, the confinement and the census of the point 5 are fixed costs that a short clip does not come to amortize:

| Duration of clip | `hevc_nvenc` | `libx265` | Winner (batch A) | Winner (batch B) |
|---:|---:|---:|---:|---:|
| 1 s | 660,4 ms | 3.871,5 ms | ×5,86 | ×2,44 |
| 2 s | 753,1 ms | 2.158,6 ms | ×2,87 | ×3,39 |
| 5 s | 775,1 ms | 3.934,1 ms | ×5,08 | ×4,68 |
| 10 s | 1.184,9 ms | 8.347,4 ms | **×7,04** | **×6,38** |
| 20 s | 1.932,5 ms | 15.202,3 ms | **×7,87** | **×6,83** |

**Mandatory balance:** cells 10 s and 20 s reproduced between the two tandas; those of 1 s and 2 s no (×5,86 compared with ×2,44 on the same file) — below ~5 the difference is the ground of the instrument, not a measure. *(`bench/hito2-nvenc.md` §5, same section.)*

**FileX cost over the crude engine, isolated (n=9, clip 5 s):**

| Via | `ffmpeg` raw | `FileX.convertir` whole | Fixed |
|---|---:|---:|---:|
| `hevc_nvenc` | 753,5 ms | 780,7 ms | **+27,2 ms (+3,6 %)** |
| `libx265` | 4.047,4 ms | 4.488,8 ms | +441,4 ms (+10,9 %) |

*(`bench/hito2-nvenc.md` §5.)*

**NVENC's bitrate deviation is not a constant, and you have to say it with the bitrate that was measured.** Faced with the target requested: +9,82 % to 8 Mbps, +15,11 % to 2 Mbps, **+24,59 % to 1 Mbps** — the deviation **grows** when you lower the bitrate, `libx265` in the same sweep goes +2,10 % to +10,35 %. And a design cave: FileX da contract `ok` to eight cells, including +24,59 %, because today there is only bitrate rule for tracks **audio**, of
video — is declared as open, unhindered. *(`bench/hito2-nvenc.md` §4.3.)*

---

## 3. Machine-wide lock overhead

**0,319 % of a conversion.** The current primitive (mutex `Global\` with explicit DACL + bytes range lock + NTFS identity of destination) costs 1.169,7 μs (nn=20.000 per cell) on a conversion `png→webp` of 367,0 ms measured in the same batch (n=11). The mutex itself costs
**18,1 µs**: for that price the two primitives are taken, because none covers what the other covers (the mutex crosses between Windows users; the file lock works in POSIX and says who has it). *(`bench/cerrojo-unico.md` §1.2 and §5.)*

**It recovers alone, without logic of orphans:** a `taskkill /F` half of conversion leaves the next process to enter **551,9 µs**, because the operating system lets the lock down when the owner dies — the alternative (`O_CREAT|O_EXCL`) I would have left an eternal orphan.
*(`bench/cerrojo-de-maquina.md` §4.)*

**Overwrite an existing destination: ×18,0 faster than before** (556,5 μs versus 10.041,1 μs), because the previous path copied 17 KB where now renames with
`os.replace`. Crossing volume there is a real charge +712,3 µs (+7,7 %), that on the reference conversion is the 0,18 % additional. *(`bench/ventana-antes-del-move.md` §5.1.)*

---

## 4. Comparison with other converters

**What was discovered by making the royal corpus** (96 invocations, 38 matrix cases, against the already lifted containers of SnapOtter and ConvertX): **SnapOtter 18/19 cases, ConvertX 15/19** (16/19 if you count as success `.avif` which is actually a PNG, which is just what is not to be done). The actual AVIF of SnapOtter weighs 3.137 B; the PNG with extension `.avif` convertX, 42.855 B — **13,7 times bigger**, and revolves in any
the two engines, also, silently discard the second audio track of a two track MKV — the same bug, in the two, for the same cause (`ffmpeg` without `-map 0`). *(`bench/competidores.md` §3, §5.1 and §5.5.)*

**Except that it governs this entire section:** snapOtter and ConvertX containers ran into a Docker VM with **2 vCPU and 1,86 GiB**, deliberately strangled. Their times are only comparable to each other — **never** against native times of
`bench/results.md`, and against FileX running out of that VM. The report itself says it in his §0 and this healing respects him: **does not exist, in `bench/`, a direct measurement of native FileX speed against SnapOtter or ConvertX** — only the comparison of those two competitors to each other, and the comparison of FileX-in-container against Gotenberg that follows below.
*(`bench/competidores.md` §0.)*

**Compared with Gotenberg, the only direct comparison between FileX and a real competitor.** With the same underlying engine (LibreOffice) on the two tracks, so that the measured difference is architecture and not motor, on the same seven entries of the documentary bank:

| Input → PDF | Gotenberg | `filex-c13` |
|---|---:|---:|
| `docx`, `html`, `md`, `odt`, `rtf`, `txt` | 200, with bytes | `rc=0`, with bytes |
| `epub` | **500 · 0 B** | `rc=0` · 26.817 B (Calibre) |

**Coverage: Gotenberg 6/7, `filex-c13` 7/7.** *(`bench/gotenberg-y-mcp.md`, section C35.)*

And in latency, `txt → pdf`, n=11 by way, same moment and same machine:

| Via | median | p90 |
|---|---:|---:|
| Gotenberg | **483,2 ms** | 3.597,8 ms |
| `filex-c13` | **3.481,5 ms** | 5.862,4 ms |

**`filex-c13` is ×7,21 slower than Gotenberg, by midwife.** *(`bench/oraculo-y-gotenberg.md` §2.2.)* **Mandatory balance, as declared by the report itself:** the batch was tagged
`SUCIA` (CPU shared with another lane of work on the same machine); it is published because the comparison is relative within the same batch and the effect is large (an order of magnitude beyond the declared noise), not because the batch was clean. The report itself closes the balance with the two halves: *«against (−1 edge); latency, in favor (×7 faster)»* — the decision to make compensation is from the project, not from this figure.
*(`bench/oraculo-y-gotenberg.md` §2.1 and §2.4.)*

---

## 5. Integration costs measured in a container

The only two engines that don't bring any image raised from the project (`qpdf` and
`tesseract`, that close 2 of the 7 cases `no_evaluable` gold standard) cost, added to the image of ConvertX: **8 lines of Dockerfile, 28,1 s of construction (17,3 of
`apt-get`) and +50 MB (+0,9 %)** on a image of 5,73 GB. Includes `tesseract-ocr-spa`, that solves the distribution of `tessdata` in Spanish without copying files by hand.
*(`bench/invocacion-aristas.md` §9.)*

**The border of the ephemeral container (un `docker run` per conversion) costs 864 ms per conversion** (median=9) — the 13,2 % of a `docx→pdf` (6.523 (ms) and 4,2 % of a
`epub→pdf` (20.615 ms) with Calibre. The rest is the engine, not the start of the container: *«don't you have to optimize the `docker run`, we need to optimize Calibre, or not call it»*. Besides, and without confusing it with the previous cost: the cold start **Docker** after rebooting the devil itself is a one-time event, not a cost per conversion — **34.672 ms** the first time compared with a normal median 6.523 ms. *(`bench/hito5-documental.md` §3.2 and §8, rows 6
and 7.)*

---

## 6. Cost of exposing FileX to an AI agent (MCP)

Relayer for who thinks to use FileX **from an agent** (Claude or another), not only from the command line.

**FileX's full MCP catalog —5 tools (`convert`, `inspect`, `list_targets`,
`batch`, `job`), 215 conversion edges, 6 engines—it costs 1.605 tokens.** Add three new engines to the registry only adds the catalogue +102 tokens (+6,8 %), without new tools: the cost grows with the edges, not with the API surface. **MEASURED** twice by independent tracks with the same result. *(`bench/hito4-mcp.md` executive summary #1, §2 and §3; `bench/gotenberg-y-mcp.md`, section C36.)*

**In a bank 15 requests to a real agent (Claude Haiku) using FileX MCP tools: 0 % of silent failures, compared with the 15–17 % that gives a worse-designed reference catalog** (without `enum` of valid formats in the scheme of each tool). **Power balance that the report itself declares**: with n=15 (n=3 per case), «0 % of silent failure” is not distinguished from a 5 % — only safely discards a failure of the order of 15–17 %,
which is just what to rule out. Measured with one model (Haiku); a related measurement indicates that Sonnet fails **more** (17 %) with the scuetool catalog, and repeat this bank with Sonnet is left `PENDIENTE`. *(`bench/hito4-mcp.md` §4.1 and §4.4.)*

**Read the header of a current file (`inspect`) to not copy it before moving it to an external probe costs 2,0× to 284× less than copy + `ffprobe`**, according to size: 2,0× in a PNG 0,04 MB to 284,4× in a TIFF 68,7 MB (with a PNG almost empty in 2,6× and a MP4 of 15,5 MB 27,6×, in the same sweep of five files); the same `inspect` costs 0,21–0,59 ms.
**MEASURED**, with an explicit correction of the project itself: an earlier measurement had estimated the "of-the-art" margin 30× more than 3.000×» by mistake only “open and read 64 KiB, not a `inspect` complete — the number here is corrected.
*(`bench/hito4-mcp.md` §6.4 and executive summary #6.)*

**A third point of exclusion, process and not machine, with the same irrisory cost pattern:** the set of current destinations that prevents two simultaneous conversions within the same process from the same output file (the actual error that prompted it: three concurrent requests with three entries other than the same output route ended three in `completed` with approved verdict — two `ok`, a `ok_parcial`— and only a real file
on disk) costs **3,2 μs — the 0,0013 % of a conversion ~250 ms**. **MEASURED**, n=20.000.
*(`bench/hito7-superficies.md`, also quoted in `CLAUDE.md` pitfall 26.)*

---

## 7. Scope and limitations

This healing was selective, not exhaustive for laziness. Out, it was left with its motive:

- **Any OCR number** (election `ppp`, factor `k` by motor, PaddleOCR VRAM or EasyOCR, `--psm` of Tesseract). They are the numerical thick of `bench/` — dozens of reports — but they respond to *«how to calibrate OCR within FileX»*, no *«I should use FileX»*. Whoever needs it has `bench/k-por-motor.md`, `bench/ppp-y-normalizacion.md`,
  `bench/suelo-ppp.md` and company.
- **A speed comparison between Native FileX (without container) and SnapOtter or ConvertX.** There is no measure `bench/`: the only thing measured is SnapOtter against ConvertX to each other (`bench/competidores.md`, in a restricted VM) and FileX-in-container against Gotenberg (`bench/oraculo-y-gotenberg.md`, inventing the first comparison would have violated the explicit rule of this commission. **It's like a real gap, declared, not
  measured this round.**
- **Figures `bench/gpu-fase1.md`/`bench/gpu-fase2.md` as originally published.** The ×8,39 from HEVC that he met there **rebutted by incomplete** in
  `bench/hito2-nvenc.md` §5 (it was real for a long, loose clip, but it was cited as the batch scenario, which is just the one that the GPU loses.
- **The cost of `min(alfa)`, PSNR, RMSE and other fidelity rules (C group)).** They're between 70× and 8.200× the contract 5 points (`bench/verificador-fidelidad.md` §2.2) and only paid if pixel to pixel is asked to compare — they are not part of the argument of “verifying is cheap”, which is about the declaration contract, not about content fidelity.
- **Infrastructure bugs found during the construction of FileX** (containers
  `soffice` that survive 37 minutes to a `taskkill /F /T`, Docker Desktop taking a while 45 minutes to start again). They are real and are in `bench/hito5-documental.md` §4.4 and §2.1, but they document robustness of the construction work itself, not a figure that helps decide whether to use it.
- **Any number of `bench/` without `n` declared or marked `PENDIENTE`/`INFERIDO`.**

---

*Each figure of this document was reopened in its source file and confirmed literally before it was published here — the discipline of the pitfall 55 of `CLAUDE.md`. This document does not replace `bench/`: it's a map to him.*

## Report index

This index covers all 114 reports, including work published after the original September summary.

### Conversion and verification

- [Comparison with SnapOtter and ConvertX](bench/competidores.md)
- [Cost of verifying conversion outputs](bench/coste-verificacion.md)
- [Declared conversions and actual engine support](bench/aristas-nominales.md)
- [Document conversion routes and CSV output](bench/aristas-documentales-cierre.md)
- [FATE coverage and remaining C28 and C16 cases](bench/fate-completo.md)
- [FATE samples and supported conversion routes (C28, C16)](bench/fate-y-aristas.md)
- [Fidelity across multi-step conversions](bench/fidelidad-caminos.md)
- [FileX native reference results](bench/referencia-nativa.md)
- [FileX output verification and fidelity metrics](bench/verificador-fidelidad.md)
- [Format signature markers and remaining exceptions](bench/firmas-cierre.md)
- [Format signature terminology in the verification contract](bench/firmas-contrato.md)
- [Generalization of the A7 fidelity signal beyond its original corpus](bench/fidelidad-y-nucleo.md)
- [Invocation errors and actual engine capabilities](bench/invocacion-aristas.md)
- [Milestone 3 · Moving verification into the core](bench/hito3-mudanza.md)
- [Milestone 5 · Containerized document conversion](bench/hito5-documental.md)
- [Milestone 6 · Sidecar acceptance criteria](bench/hito6-sidecar.md)
- [Page segmentation, rasterization and resolution](bench/psm-y-rasterizador.md)
- [Phase 2 · Measurements on physical hardware](bench/results.md)
- [Probing 62 ImageMagick conversions](bench/sondeo-imagemagick.md)
- [Rasterization metadata for declared conversions](bench/rasteriza-declaradas.md)
- [Reclassification of 445 conversion entries (C49)](bench/aristas-reclasificacion.md)
- [Resolution curves and normalization checks](bench/ppp-y-normalizacion.md)
- [Round 6 · Memory use and PCD, TGA and CUR files](bench/pcd-y-memoria.md)
- [Round 7 · Agreement checks, probe refreshes and issues C43, C20 and C23](bench/acuerdo-y-cruce.md)
- [Severe degradation and page curvature (B7, B20)](bench/severidad-y-curvatura.md)
- [The fifth verification criterion and its detection rule](bench/contrato-quinto-punto.md)
- [The resvg format family, V8 requirements and G6](bench/contrato-familia-resvg.md)
- [Timing between file detection and moving the output](bench/ventana-antes-del-move.md)
- [Timing checks and Gotenberg latency (N9, C35)](bench/oraculo-y-gotenberg.md)
- [Two outstanding issues in the engine probe implementation](bench/deuda-sondeo.md)
- [Verification of packaged images and documents](bench/cobertura-paquetes.md)

### Engineering and reproducibility

- [21 August · First review of project findings](bench/consolidacion-21ago.md)
- [21 August · Second review of project findings](bench/consolidacion-2-21ago.md)
- [21 August · Third review of project findings](bench/consolidacion-3-21ago.md)
- [22 August · Fourth review and outstanding reports](bench/consolidacion-4-22ago.md)
- [A shared mechanism for machine-wide locking](bench/cerrojo-unico.md)
- [Continuous integration on hosted Windows runners](bench/ci-windows-hosted.md)
- [Cross-process cancellation and thread lifecycle](bench/cancelacion-entre-procesos.md)
- [Cross-process locking for destination files](bench/cerrojo-de-maquina.md)
- [Docker environment for comparison projects](bench/docker.md)
- [File descriptor handling for symlink race prevention (N38)](bench/toctou-fd.md)
- [Fingerprinting data tables (N15)](bench/huella-y-tablas.md)
- [Intermittent failures in the process cancellation test (N36)](bench/cancelacion-inestable.md)
- [Manual approval for the self-hosted runner (C44)](bench/runner-autoalojado.md)
- [Platform-specific results and remaining cases (N29, B23)](bench/vivo-y-residuos.md)
- [Public documentation and evidence review](bench/documentacion-publica.md)
- [Reliability of three concurrency tests (N30)](bench/pruebas-de-carrera-y-acciones.md)
- [Round 1 · CPU and Docker measurements (N32, C36, B3)](bench/suelo-y-mcp.md)
- [Round 3 · Inventory accuracy and C41](bench/saneo-inventario.md)
- [Round 4 · CI compatibility and contract checks (C42, C27, C20)](bench/ci-y-contrato.md)
- [Round 5 · Interpreter fingerprints and runner coverage](bench/huella-y-runner.md)
- [Symlink race conditions in Linux file access (C5)](bench/symlink-toctou.md)
- [Temporary PDF files on Windows and compressed pages](bench/temporales-pdf.md)
- [Windows runner logs and failure modes across five modules](bench/ci-windows-trazas.md)
- [Writable formats and exceptions in the conversion inventory (C50, C28)](bench/aristas-escribibles.md)

### GPU and media

- [Audio bitrate and multi-file output patterns (N28, C22)](bench/patron-multifichero.md)
- [AVI routes and content comparison](bench/rutas-avi.md)
- [Batch B · Measured audio bitrate and C25](bench/aristas-y-tasa-audio.md)
- [Estimating the VRAM budget (N31, N26)](bench/presupuesto-vram.md)
- [GPU evaluation · Phase 1](bench/gpu-fase1.md)
- [GPU lock interoperability across interpreters](bench/lock-entre-interpretes.md)
- [GPU locking from Python (C38, C39)](bench/lock-desde-python.md)
- [Machine-wide GPU locking and its limits](bench/lock-de-maquina.md)
- [Milestone 2 · NVENC probing and fallback](bench/hito2-nvenc.md)
- [Per-track bitrate and remaining C25 cases (N28)](bench/bitrate-por-pista.md)
- [Probing 70 FFmpeg conversions](bench/sondeo-ffmpeg.md)
- [Video bitrate and locking during encoding (N4)](bench/bitrate-y-lock.md)

### Interfaces and services

- [Authority handling in file URIs (N37)](bench/uri-authority.md)
- [Cancellation and separation of the service and protocol layers](bench/cancelacion-y-servicio.md)
- [Capabilities of the MCP Python SDK](bench/sdk-mcp-capacidades.md)
- [Command-line interface refinements](bench/pulido-cli.md)
- [Concurrent access to cached roots (N34)](bench/roots-concurrencia.md)
- [Excessive denials for mixed roots (N35)](bench/raices-mixtas.md)
- [Filesystem boundaries and error reporting in MCP servers](bench/mcp-refs-confinamiento.md)
- [Five open questions from the MCP evaluation](bench/mcp-cabos-sueltos.md)
- [Folder watcher and agreement checks on the CPU and Docker runner](bench/cierre-watcher-y-acuerdo.md)
- [Folder watching outside Windows and incomplete files](bench/watcher-y-desechables.md)
- [Gotenberg evaluation and MCP inventory (C35, C36)](bench/gotenberg-y-mcp.md)
- [MCP follow-up on C4 and C5](bench/mcp-cabos-2.md)
- [MCP inventory and declared limits (C36, C28, C16)](bench/mcp-cabos-y-techos.md)
- [MCP Tasks (SEP-1686) and the FileX job identifier](bench/tasks-protocolo.md)
- [MCP tool selection with a large catalog](bench/saturacion-herramientas.md)
- [MCP usability comparison of MarkItDown and Docling](bench/mcp-ergonomia.md)
- [Milestone 4 · MCP integration](bench/hito4-mcp.md)
- [Milestone 7 · Folder watcher, HTTP API and R10](bench/hito7-superficies.md)
- [Multimedia MCP server responses after conversion](bench/mcp-refs-multimedia.md)
- [Path restrictions in three multimedia MCP servers and validation costs](bench/confinamiento-multimedia.md)
- [Probing containerized document conversions](bench/sondeo-documental.md)
- [Reproducible container dependencies](bench/contenedor-publicable.md)
- [Verification of container shutdown](bench/contenedor-parar.md)

### OCR and document recognition

The [historical Chinese OCR reports](ESTADO-Y-REPARTO.md#historical-chinese-ocr-reports) cover vertical layout, handwriting, local evidence and the CLI and MCP audits.

- [Deskew and OCR fidelity on the d4 corpus (B8)](bench/deskew-y-fidelidad.md)
- [Engine-specific scale factors across four documents](bench/k-por-motor.md)
- [Four additional Tesseract configurations (B23)](bench/k-tesseract-y-configs-faltantes.md)
- [Ghostscript page segmentation and raw formats](bench/psm-gs-y-crudos.md)
- [Ghostscript pixel verification and OCR](bench/verificador-ghostscript.md)
- [GPU evaluation · Phase 2 and OCR feasibility](bench/gpu-fase2.md)
- [OCR degradation indicators and page segmentation (B7, B8)](bench/senal-severidad-y-psm.md)
- [OCR metric definition and migration costs](bench/metrica-ocr.md)
- [OCR resolution sweep from 100 to 150 dpi](bench/suelo-ppp.md)
- [OCR results at native resolution](bench/ocr-ppp-nativos.md)
- [OCR scale factor and engine mode sensitivity (B16, B23, B24)](bench/k-oem-acantilados.md)
- [OCR scale factors above 1.60](bench/k-borde-rejilla.md)
- [OCRmyPDF preprocessing under WSL](bench/ocrmypdf.md)
- [PNG pHYs metadata in PaddleOCR, RapidOCR and EasyOCR](bench/phys-multimotor.md)
- [RapidOCR memory peaks during text recognition (B22)](bench/cajas-rapidocr.md)
- [Round 11 · Conversion coverage and CPU OCR](bench/ronda-11.md)
- [Round 12 · OCR through MCP and the folder watcher](bench/ronda-12.md)
- [Round 13 · Table reading order, searchable PDFs and transparency](bench/ronda-13.md)
- [Running Marker with the GPU lock held (B3)](bench/marker-con-lock.md)
- [Tesseract page segmentation modes 3 and 11 at low resolution](bench/psm-suelo-ppp.md)
- [The d5 corpus, the 100 dpi threshold and rasterization](bench/corpus-d5.md)
- [The escaneado_d4 OCR sample and PaddleOCR asymmetry](bench/corpus-d4.md)
- [Underestimation in the RapidOCR VRAM model (N27)](bench/vram-rapidocr.md)
- [Worker recycling costs in the production OCR sidecar](bench/ocr-produccion-sidecar.md)
