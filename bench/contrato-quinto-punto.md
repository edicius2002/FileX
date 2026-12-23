# The fifth verification criterion and its detection rule

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/contrato-quinto-punto.md)

**Task P3** — C9 (implement and measure **fifth point** of contract and rule **R18**), C10 (the rule of fidelity of **rastered text**), C11 (**validate `P9`** and add `ocr: true` to the order) and C12 (**switch V2**).

**Date:** 21 August 2026.
**Machine:** Windows 10, 12 cores, Python 3.11.9, FFmpeg/ffprobe N-121159, ImageMagick 7.1.2-21 Q16-HDRI, Ghostscript 10.07. **Without GPU and without asking for their lock** (I had it P1).
**No new units:** `bench/scripts/verificador.py` remains the standard library of Python and nothing else.
**Outputs:** `bench/salidas-quinto-punto/` (355 KB, all text, with `MANIFIESTO.md`).

> Each statement is marked **MEASURED** or **PENDING**.
> **Two other agents ran in parallel**, one of them measuring on CPU. All measures carry **the two noise witnesses**; the process launch came to mark **×94** and **exhaust 60 s in `ffprobe -version`**. See §9.

---

## 0. The three mandatory sentences, and six more

1. **Point 5 costs 0,047 and YES enters the hot road — but only with R18.**
   **MEASURED.** The contract goes from **0,4254 ms to 0,4722 ms** (**+11,0 %**) when the engine works in a disposable directory and it is enough to think **after**. About a shared directory 1 000 files, cense before and after costs **3,66 ms**: **×8,6 the entire contract**. **R18 is not a hygiene comfort: it is what keeps the point 5 on the hot road.** *(§2)*
2. **Positive False Adding Point 5 on the 53 gold standard outputs:.**
   **MEASURED.** Re-executing the **39 orders** gold standard in disposable directory (36 they are motor; 3 are from Python, the point 5 no emit **not a warning or a failure**, and **none of the 36 produces more than one file**. What he does add is honesty: **without census, 49 of the 53 decrease `ok` to `ok_parcial`**, 'Cause the point 5 **no post-assessment evaluation**.
   *(§3)*
3. **`resvg` It is NOT an isolated case: it is the tip of a family with at least five members, and one of them remains uncovered after adding I9.** **MEASURED.** SVG→PNG without fonts, video with correct packaging and all black, PDF of rastered text, CSV→JSON loses a column and **stereo audio with a silenced channel to a destination with loss**. The last **he's not catching it**: not the five points of the contract or any of the 15 fidelity rules.
   *(§5)*
4. **I9 catches `resvg` to the first and not mark Inkscape: 6 of 6.** **MEASURED.** 0,00 % ink compared with 20,01 % (Inkscape) and 23,61 % (`magick`). The margin is not narrow: it is binary.
5. **AND I9 costs 40 ms over 400×200 and 2 454 ms over 1920×960.** **MEASURED.** The estimate of the order ('of the order of the 26 ms of the group C») was worth for the case of toy and **by ×94 for the real case**. The **99,6 %** the cost is to read pixels; to analyze the SVG costs
   **0,14 ms**. *(§4)*
6. **And there's a project constant refuting.** **MEASURED.** «Verify in process, not with subprocesses» **not transferred to read pixels from a large raster**: `magick` makes the same measure **138 ms** where the reader is in process **2 834**. The crossing point is at ~0,1 Mpx. *(§4.3)*
7. **`P9` it's refuted as calibrated.** **MEASURED.** Against **32 actual OCR layers** detects **1 of 12 hallucinations (8,3 %)**, and against **14 legitimate text layers assessed** marks **5 false positives (36 %)**. The 5 the only place where it worked. **There's a substitute that separates the 16 cases without a mistake:** the **agreement between two OCR passes with different languages**. *(§6)*
8. **`gs -sDEVICE=txtwrite` I'd make it empty 1,1–4,8 % of the times, and it wasn't Ghostscript:
   was the pipe.** **MEASURED, 430 executions guarded by each route.** It's the observation that
   `verificador-ghostscript.md` §5.9 he didn't get to play 20 - Trying, by pipe:
   **6 vacuums 430**. By temporary file: **0 of 430**, at the same cost, that probe hangs P2 (severity **failure**), P5, P6 and P9. **Fixed.** *(§8)*
9. **The switch V2 saves 46,3 % of the fidelity suite** (70 693 → 37 947 ms above 53 outputs) **without changing a notice**, and go up `ok_parcial` of 8 to 13, that is correct: to shut down a rule reduces coverage, does not approve. *(§7)*

---

## 1. What's implemented

`bench/scripts/verificador.py` remains in **4 185 lines**, without a single external unit.

| New block | Lines | Code |
|---|---:|---:|
| **Point 5** (`censar_dir`, `censar`, `mtime_dir`, `punto5_escritura`, multi-ficher destination table, patterns `%d`) | **176** | 126 |
| **I9 — access to the data** (`svg_textos` with `xml.etree`, `_desfiltrar_fila`, `png_tinta_cajas`, `_leer_plte`, `_lum_png`) | **265** | 228 |
| **I9 — the rule** (`fidelidad_vectorial`, `es_svg`) | **81** | 77 |
| **P9** (`senal_alucinacion` + the rule + the branch `ocr` of P5) | **29** + ~20 | 21 |
| **`_gs_texto` by temporary file** (correction §8) | **36** | 33 |
| Interruptor V2, CLI (`--censo`, `--censar`, `--sin-v2`) and help | ~60 | ~50 |

*(Traceability note: `verificador-ghostscript.md` §6 public 3 859 lines as final state of V1. The top blocks add up ~640 added lines and the current total is 4 185, which implies a starting point of ~3 530. **I couldn't reproduce the number of people 3 859** and I leave it listed. Block sizes are measured over the current file.)*

**Signature changes, for whom the verifier invokes:**

| What | Before | Now |
|---|---|---|
| `verificar(...)` | 4 points | accepts **`censo=`** and execute 5 points `censo`, `cobertura["5_escritura"] = False` |
| `cobertura` of the contract | 5 keys | **6**: adds `5_escritura` |
| `pedido["params"]["ocr"]` | there was no | if applicable `true`, **P5 invests the demand** (the output MUST bring text) and **P9 rises from `aviso` to `fallo`** |
| `verificar_fidelidad(...)` | 13 rules | **15**: are added **I9** and **P9** |
| CLI | — | `--censo F.json`, `--censar DIR...`, `--sin-v2` |
| `_gs_texto` | `-sOutputFile=-` (pipe) | temporary file, deleted in `finally` |

> **Notice for P2:** their numbers come out of a **frozen copy** before all this. What changes about that copy is: (a) the sixth key cover, which **drops to `ok_parcial`** any verification done without census; (b) two new rules of fidelity; (c)) `_gs_texto`, that now is determinist. **No gold standard failure/flight failure changes** (§3.3).

---

## 2. C9 — how much the point costs 5, and what buys R18

### 2.1 The three implementations — **MEASURED** (median=15, `limpia`)

Data: `coste_p5.json`.

| Entries in the directory | `censar_dir` (1 `scandir`) | census **before+after** | `mtime` directory (1 `stat`) |
|---:|---:|---:|---:|
| 1 | **0,0347 ms** | 0,0491 ms | 0,0224 ms |
| 2 | 0,0284 ms | 0,0530 ms | 0,0164 ms |
| 10 | 0,0366 ms | 0,1242 ms | 0,0153 ms |
| 100 | 0,1509 ms | 0,2938 ms | 0,0189 ms |
| 1 000 | **1,5480 ms** | **2,7809 ms** | **0,0163 ms** |

**The census grows with the number of entries; the `mtime` no.** But the `mtime` **it's no use as a point 5**: says *that* something changed, not *what*, and in a directory where the output file has just appeared always changes. It is a cheap trigger for directories that **no** should be touched (e.g. `cwd` of the orchestrator), not a substitute.

### 2.2 The full contract — **MEASURED** (median=15, `limpia`)

| Configuration | Median | Compared with the contract 4 points |
|---|---:|---:|
| **Contracts SIN Point 5** (reference) | **0,4254 ms** | ×1 |
| + point 5 with the census already done (only logic) | 0,4767 ms | ×1,12 |
| **+ point 5 COMPLETE WITH R18** (disposable directory: only registered) | **0,4722 ms** | **×1,11** |
| + point 5 complete **without R18**, directory 2 files | 0,5138 ms | ×1,21 |
| + point 5 complete **without R18**, directory 1 000 files | **3,6614 ms** | **×8,6** |
| *(isolated)* `punto5_escritura`, 0 new files | 0,0314 ms | — |
| *(isolated)* `punto5_escritura`, 1 new file | 0,0366 ms | — |

**The answer to the question of the order, with its number:**

> **Point 5 costs 0,047 ms about the contract, a +11,0 %, and enter the hot road:
> the contract goes from 0,032 % to the 0,036 % to convert.** And that number **depends on R18**: without disposable work directory, about a real directory 1 000 files, point 5 costs **3,24 ms**, which is **×7,6 the contract of four points** and get it out of the hot road. **MEASURED.**

**The logic of the point 5 it's free (0,031–0,037 ms). The cost is the census, and R18 divides it by two and binds it to a directory that only contains what just was written.** It is the same pattern that has three reports in a row: making access to the data is the cost.

### 2.3 What you're checking, exactly

| Rule | What a look | Severity |
|---|---|---|
| **N5** | new files **outside** of the target directory **bytes superan** to those of the file delivered → *content went to another site* | **failure** |
| **N6** | new files out of the destination with **less** bytes that the delivered → *dirt, no loss of content* | warning |
| **N7** | new files **in** the destination besides the declared. **Informative** if fate is multi-ficher by nature (`mpd`, `m3u8`, `html`, `shtml`, `ismv`, `vtt`), if the order is `multifichero: true`, or if the name is declared a **pattern `printf`** (`salida_%03d.png`); **warning** in any other case | information / notice |
| **N8** | files that already existed and the engine **changed** | warning |
| **N9** | which fraction of the written bytes carries the file delivered | **information, always** |

**The two decisions that came out of the data and not from the specification:**

1. **The trigger is the LOCATION, not the size.** N9 looked like the obvious detector of the DASH case (`.mpd` of 1 234 B versus 528 KB segments = 0,2 %). But **a legitimate HLS manifest also carries 0,0 % of the bytes** (114 B `.m3u8` compared with 248 KB segments, measured in §3.2). If N9 outside the trigger, **all streaming output would be a failure**. The casting of bytes only decides the **severity** of a leak already detected by location.
2. **Declaring `multifichero: true` It does not authorize to write in `cwd`.** Measurement: DASH order with `multifichero: true` on the order **keep going N5 failure**, because their segments are not next to the manifesto but in the working directory. It is the difference between "this output are several files" and "this engine writes where it wants to».

---

## 3. C9 — flags the intended cases and leaves the rest alone?

### 3.1 The two cases reproduced by E1 — **MEASURED**

Data: `fuga.json`. Motor with `cwd` = directory of work, output to `DEST/`.

| Case | rc | Contract **4** points | Contract **5** points | Point finder 5 |
|---|---:|---|---|---|
| `ffmpeg -i trivial.mp4 DEST/t.mpd` | 0 | `ok_parcial` | **`fallo`** | **N5 failure:** 2 files (529 261 B) out of destination: `chunk-stream0-00001.m4s`, `init-stream0.m4s`. N9: the `.mpd` take the **0,2 %** of the bytes |
| `magick trivial.png DEST/u.html` | 0 | `fallo` *(for another reason, see below)* | `fallo` | **N6 warning:** 1 file (98 B) outside: `u_map.shtml`. **N7 information:** `html` is declared multi-ficher, `u.png` accompanies |
| *control:* `magick … DEST/v.map` | 0 | `ok_parcial` | `ok_parcial` | none. N9: 100 % |
| *healthy control:* `magick … DEST/w.webp` | 0 | `ok_parcial` | `ok_parcial` | none. N9: 100 % |

**The two cases that motivated the commission are trapped, and with different and justified severity:** DASH loses content (**failure**), image map only dirty the work directory (**warning**).

> **And a side find that should not be confused with a good:** the four-point contract already gave `fallo` to `u.html`, but **for the wrong reason**. The probe does not have HTML vocabulary, it classifies it as CSV and shoots
> `[p3 D2 fallo] numero de campos no constante`. **It's a false positive that happens by chance.** Materials for C14 (expand the vocabulary of signatures), not for the point 5.

### 3.2 Legitimately multi-ficher outputs — **MEASURED**

The gold standard **she doesn't have a** (§3.3), so without these cases the «0 false positives” would prove nothing in the dimension that matters most: `multi.json`.

| Case | Files in the destination | Lockers at work | Point 5 |
|---|---:|---:|---|
| HLS: `ffmpeg … -hls_time 1 DEST/h.m3u8` | 2 | 0 | **N7 information** + N9 information. **No notice** |
| Sequence: `ffmpeg … DEST/f%03d.png` | **20** | 0 | **no find.** N9: 100 % |
| Sequence: `gs -sOutputFile=DEST/p%d.png` about a PDF 2 pages | 2 | 0 | **no find.** N9: 100 % |
| DASH with `multifichero: true` **on the order** | 1 | **2** | **N5 failure** — declare multi-fichero does not authorize writing in the `cwd` |

**Zero warnings and zero judgements in the three legitimate multi-ficher outputs, and the failure remains where it should.** The actual work of the point 5 —distinguish “this is several files because the format is” from “this was written where it did not touch»— **is solved by location more declared pattern, not by count.**

### 3.3 The gold standard: 39 reexecuted orders and 53 verified outputs — **MEASURED**

**Point 5 can not be measured on files that already exist: you have to convert.** Data: `ordenes39.json`.

| | Result |
|---|---|
| Orders of the gold standard | 39 (**36** motor; 3 they're from Python and they don't get away) |
| Executed in disposable directory with census | **36**, all `rc=0` |
| **Spot Findings 5 of severity `fallo` or `aviso`** | **0** |
| **Orders that produce more than one file** | **0** |
| Orders with pattern `%d` in the order (`pdf.2png`, `pdf.2jpg`) | 2 — but the PDF of the corpus has **a** page, so they produce a file |

> **The answer to the second question of the order: the point 5 adds false positives on the gold standard.** With an honest warning: **the gold standard is a loose test for this point**, because it does not contain a multi-ficher output. The test of true discrimination is that of §3.2, manufactured on purpose.

And about the **53 outputs** already existing (`contrato53.json`), with `alfa=True`:

| Engine | Census | ok | warning | ok_parcial | failure | **False positives** |
|---|---|---:|---:|---:|---:|---:|
| process | **without census** | 0 | 3 | **49** | 1 | **0** |
| process | empty census (R18 ideal) | **49** | 3 | 0 | 1 | **0** |
| subprocess | without census | 0 | 4 | 48 | 1 | **0** |
| subprocess | empty census (R18 ideal) | 48 | 4 | 0 | 1 | **0** |

The 3 and 4 notices are the same as usual and the only `fallo` is
`2pistas_mkv-to-DEFAULT.mp4`, **whose expected verdict is `fallo`** (loses an audio track). **Identical to what they published `verificador-fidelidad.md` §5.2 and
`verificador-ghostscript.md` §3.1.**

**What does change, and it's the point price 5: without census, 49 of the 53 pass from `ok` to
`ok_parcial`.** It is not a false positive: it is the verifier saying *«I can't tell if the engine wrote somewhere else, because no one looked when it was playing»*. **Point 5 is the first contract that is not verifiable at a later time**, and that is itself an architectural argument: verification has to be **inside** of conversion, not to be a step that can be done later.

**And the 5 documented failures remain trapped: 12 of 12** with the two engines (`fallos5.json`, 0 discrepancies), including the 4b control that continues to give `ok`.

---

## 4. C10 — the rule I9, and the cost that refutes a constant of the project

### 4.1 How it works

> **I9: if the GS of origin contains elements `<text>` with content, the rasterized output must have ink where they were.**

Two halves, both in process:

1. **The origin.** `xml.etree` (standard library) runs through the SVG, pulls each `<text>` with its
   `x`, `y`, `font-size` and `text-anchor`, and estimates a box **deliberately narrow**:
   vertical `y − 0,75 em` to `y + 0,20 em`, horizontal `x` to `x + 0,50 em × n`, with
   `n ≤ 24` characters. **Trace on purpose:** a generous box covering other figures would give **false negatives** —ink outside of the lid of the absence of letters—which is just the fault that is to be avoided.
2. **The output.** A PNG pixel reader in process (full defiltrated, color types 0/2/3/6, depths 1/2/4/8/16) counts, inside each box, which fraction of pixels is removed from **real back of the box** (the most frequent luminance value) in more than 64 of
   255. Defining the ink against the real background and not against the black makes the rule worth the same for clear text on dark.

Umbrales: **`fallo` below 0,5 % ink**, `aviso` below 2 %.
Not covered: intertwined PNG (back `evaluable: false` for the reason) and destinations other than PNG. **Deciting it is the correct answer; inventing a number not.**

### 4.2 Discrimination? 6 of 6 — **MEASURED**

Data: `i9.json`. The first three are the actual rasterized `bench/salidas-aristas/`.

| Case | `<text>` | Ink in the worst box | Verdict |
|---|---:|---:|---|
| **Inkscape 1.x** (container) | 2 | **20,01 %** | `ok` |
| **`resvg` 0.46.0** (container) | 2 | **0,00 %** | **`fallo`: TEXT PERSON** |
| **`magick` 7.1.2** (Windows) | 2 | **23,61 %** | `ok` |
| control: SVG **without** `<text>` → PNG | 0 | — | `ok_parcial`, «the rule does not apply» |
| control: text **2 characters** (`Ab`) | 1 | 21,49 % | `ok` |
| control: `text-anchor="middle"`, long text | 1 | 18,26 % | `ok` |

**The margin is not narrow, it is binary: 0,00 % compared with 18–24 %.** And the controls cover the two ways in which the cash estimation could fail—a short text that the box is left out of place, and an anchor that is not `start`—; none of them are false positive.

**On the 53 gold standard outputs, I9 not evaluated once** (no one has a SVG as input) and **not add a warning**: the 8 fidelity notices remain exactly the same eight (§7).

### 4.3 The cost — and here you have to rebut something — **MEASURED** (median=9)

| Rasterized | I9 complete | source (`xml.etree`) | output (continued), **in process**) | output (continued), **with `magick`**) |
|---|---:|---:|---:|---:|
| 400×200 (Inkscape) | **48,96 ms** | 0,187 ms | 42,68 ms | 42,40 ms |
| 400×200 (`resvg`) | 59,18 ms | 0,208 ms | 55,78 ms | 37,23 ms |
| 400×200 (`magick`) | 31,90 ms | 0,134 ms | 38,43 ms | 39,03 ms |
| **800×400** | **536,96 ms** | 0,137 ms | 452,11 ms | **66,22 ms** |
| **1920×960** | **2 453,65 ms** | 0,210 ms | **2 833,77 ms** | **138,39 ms** |

**Three readings, and the third contradicts a project design rule:**

1. **The estimate of the order was “the order of the 26 the group C”. The actual cost is 32–59 ms over 400×200 and 2 454 ms over 1920×960.** Works for the small example but falls short by **×94** in a raster 1,8 Mpx. **Mediting instead of estimating changes the conclusion of where the rule lives.**
2. **The 99,6 % cost is to manufacture access to data** (read pixels) and the **0,4 %** is the rule (analyzing the SVG costs 0,14–0,21 ms). It is the fourth step followed by the same project constant: **53 %** in the prototype, **61 %** in the extension of fidelity,
   **70 %** in the V1, **99,6 %** here. The logic of the rule is never the cost.
3. **REFUTED PARCIALMENTE: "to see by reading headers in process, not by subprocesses" is not transferred to read PÍXELES from a large raster.** A 400×200 the two roads are tied (38–56 ms in process, 37–42 ms with `magick`); to 800×400 `magick` win **×6,8**; to 1920×960 win **×20,5**. The crossing point is at **~0,1 Mpx**. It's exactly the same phenomenon as
   `verificador-fidelidad.md` §7.2 scored for the VP8L decoder (« below ~0,3 Mpx wins `magick`; above loses”), now measured in another rule and in another format. **The correct design rule is not "always in process": it is "in process for headers and for small scrapers; with the external probe from ~0,1–0,3 Mpx".** The implementation delivered uses the road in process **because it doesn't add units**, and that choice has a
   price measured.

**PUT UP 03/09/2026 by worker2 (`C23`, round 7) — `bench/acuerdo-y-cruce.md` §2, ONCE points instead of three.** With three points there was no curve, only the suspicion of one: the ratios of the report itself (×2,29 to 0,08 Mpx before the crossing, ×6,8 to 0,32, ×20,5 to 1,84) do not form a recognizable progression with so few data. The new sweep — synthetic determinists PNG (`plasma:fractal` + noise, `-seed` fixed), PROPORCIONAL box to image (semantic memme
raster the same document to more resolution), median of n=9 with warming—confirms the position of the crossing and clarifies the way:

| Mpx | in process (ms) | `magick` (ms) | win |
|---:|---:|---:|---|
| 0,0098 | 4,5 | 53,4 | process ×11,9 |
| 0,0200 | 8,1 | 47,6 | process ×5,9 |
| 0,0399 | 36,5 | 106,2 | process ×2,9 |
| 0,0800 | 59,0 | 134,9 | process ×2,3 |
| **0,1602** | **128,2** | **55,4** | **magick ×2,3** |
| 0,3200 | 135,0 | 63,0 | magick ×2,1 |
| 0,6401 | 303,2 | 102,1 | magick ×3,0 |
| 1,2800 | 483,5 | 98,7 | magick ×4,9 |
| 1,8432 | 950,2 | 117,2 | magick ×8,1 |
| 2,5595 | 1235,2 | 291,6 | magick ×4,2 |
| 5,1200 | 2265,3 | 217,7 | magick ×10,4 |

**The crossing falls between 0,08 and 0,16 Mpx** — confirms «~0,1 Mpx» of §4.3 original with a point on each side, instead of extrapolating it from 0,08 and 0,32. **The form, with eleven points, is closer to LINEAL in Mpx than the three originals suggested**: the cost in process by Mpx is maintained 377–516 ms/Mpx from 1,28 up to 5,12 Mpx (without the abrupt rise the three ancient points hinted between 0,32 and 1,84). `magick`, instead, it is dominated by a cost
**almost fixed** (47–292 ms) across the range: it is not that it grows slowly, it is that decoding and cutting costs the same as starting the process until well passed the 5 Mpx of this test.

**Comparability Notice, with Number:** the absolute figures are NOT those of the §4.3 original — synthetic content against actual SVG scrapers, `standard_deviation` compared with the ink threshold of the I9, machine `C:` under load (63–96 % CPU, declared on the order) compared with the `D:` what is held is DIRECTION (process wins down), `magick` wins up, with growing margin) and the MAGNITUD command of the crossing (~0,1 Mpx in the two tandas), no
the exact ratios point to point.

### 4.4 Where he lives I9? And the question of architecture of D2

D2 thus picked up the finding of E1: *«the contract judges the declaration; the content that disappears needs fidelity»*. The order asked to say whether that is held after implementation or whether it is an excuse. **It is held, and now with a criterion rather than an intuition:**

> **The contract catches the loss of content when the content is DECLARED in metadata** —number of rows, head of a CSV, number of tracks, number of pages—
> **because the probe reads them for points 2, 3 and 4. You need fidelity when the content only exists as pixels or as samples**, 'Cause then we have to decode.

And that **it's not an excuse**, by two measures:

- **The price is three orders of magnitude.** The contract costs 0,43 ms; I9 costs 32 ms in the best case and 2 454 ms in a raster 1,8 Mpx. Meter I9 on the hot road would multiply the contract by **75–5 700**.
- **The test in the other sense is measured in §5:** the family member whose content is lost *yes* is declared in metadata —CSV→JSON loses a column— **he's caught up in the contract** (rule D4), the border is not arbitrary: it falls exactly where the criterion says.

**What needs to be corrected from the formulation of D2** is that the contract cannot judge
*intention* the order does not express. It appears twice in this report and in two different ways: I9 can only demand text because **source** he declares it (`<text>`), and P5 can only demand text after an OCR because now the **order** he declares it (`ocr: true`). **Point 4 the contract is as good as what the order says**, and that's the same gap as C11 closes.

---

## 5. C10 — is `resvg` an isolated case or a family?

**It's a family.** A member was manufactured by modality—“the container is correct and the content is not”—and what catches it was noted: `familia.json`.

| # | Member | Contract (5 points) | Fidelity | Who catches him? |
|---|---|---|---|---|
| 1 | **SVG with `<text>` → PNG without sources** (`resvg`, actual) | `ok_parcial` | **`fallo`** | **I9** (the new rule) |
| 1c | *control:* the same SVG with Inkscape | `ok_parcial` | `ok` | nobody — **correct** |
| 2 | **Video with correct duration, geometry and codec and ALL BLACK** | `ok_parcial` | `aviso` | **V8**, and just like **warning**: 5,39 dB PSNR |
| 3 | **PDF with text → PDF raster** (of the gold standard itself) | `ok_parcial` | **`fallo`** | **P2** (105 → 0 characters) |
| 4 | **CSV → JSON loses a column** | **`fallo`** | `ok_parcial` | **CONTRACT** (D4: head `['id','nombre','notas']` → `['id','nombre']`) |
| 4b | *control:* CSV → JSON loses a row | **`fallo`** | — | **CONTRACT** (D1) |
| 5 | **Stereo audio with the right channel SILENCEDO, destination with loss** | `ok_parcial` | `ok` | **NADIE** |
| 5b | the **same** failure to a destination **without loss** (FLAC) | `ok_parcial` | **`fallo`** | **A4** (PCM does not match) |
| 5c | *control:* the same stereo without silence | `ok_parcial` | `ok` | nobody — **correct** |
| 6 | PDF with annotation `/Annots` → `gs pdfwrite` | `ok_parcial` | `ok` | *he's not a member*: **`gs` preserves the annotation** |

**Five conclusions:**

1. **The family exists and has at least five members in five different modalities** (vectorial, video, PDF, tabular data, audio). `resvg` it's not a rasterizing rarity:
   is the most visible instance of a pattern.
2. **After adding I9 there's still a member discovered, and it's new:** a silenced audio channel to a destination **with loss**. The contract sees 2 channels, correct frequency and correct duration; A4/A5 do not apply because the destination is with loss and there are no PCMs to compare. **Coverage depends on destination, not failure:** the same mistake FLAC catches him A4. It's like it's like **PENDING** with an obvious and unmeasured proposal: compare the **energy
   channel** input and output (`ffmpeg -af astats`, an external probe, group C).
3. **The contract only catches the member whose lost content is declared in metadata** (§4.4). One out of five.
4. **Severity matters as much as detection.** The whole black video comes out like
   **warning**, not as a failure, because V8 is calibrated for “recoding with loss”. A PSNR **5,39 dB** is not an aggressive re-re-ification: it is another image. **PENDING:** a hard ground of PSNR below which V8 it should be `fallo` (the precedent exists: I7 he's already wearing a floor 20 dB for that same reason).
5. **A candidate didn't materialize and we have to say it:** it was expected that `gs pdfwrite` lose annotations of a PDF. **He doesn't lose them** (`/Annots` present at entry and output).
   A discarded hypothesis is a result.

---

## 6. C11 — `P9` refuted, and a substitute that does separate

### 6.1 The Validation Corpus

`P9` («average token length ≥ 3,0 and less than 50 % of single-letter tokens”) was calibrated on **5 points** and declared unvalidated:

- **32 actual OCR layers**, produced with `gs -sDEVICE=pdfocr8`: 8 documents (`patologico_escaneado`, `d1`, `d2`, `d3`, `d4`, `d4c`, `d4e`, `d4f`) × 2 languages (`spa`, `eng`) × 2 resolutions (native and double) ×2 is **the cheap way to make real hallucinations**, and it works: `verificador-ghostscript.md` §5.3 I had already measured that in d3 the CER is monotonously up with the ppps.
- **19 legitimate text layers**: 8 of the repository (corpus, `gs pdfwrite`, Inkscape, Calibre, Pandoc, LibreOffice DOCX/ODT/XLSX) and **10 cut-outs**, which are where they are P9 can give false positive (a table, a formula, initials, a bill, a headline...). They were manufactured with a PDF writer 30 lines in standard library, because in this machine there is no authoring engine.

Data: `p9.json` and `texto/*.txt` (the text of the 32 layers, to be able to re-open them without re-passing the OCR).

### 6.2 The verdict: `P9` it's no use — **MEASURED**

**True reference for OCR layers: CER with tilds > 50 % = noise.**

| | Ruin (CER) > 50 %) | Good (CER) ≤ 50 %) |
|---|---:|---:|
| P9 says "alucination"» | **1** | 0 |
| P9 says, "ok"» | **11** | 20 |

**Sensitivity: 1 of 12 = 8,3 %.** The only case you detect is exactly the one you warmed up on (`escaneado_d3`, `spa`, 100 dpi). **The 11 that eslayers him:**

| Document | language | dpi | CER | long | % 1 letter |
|---|---|---:|---:|---:|---:|
| `escaneado_d3` | spa | 200 | **588,9 %** | 3,14 | 26,2 % |
| `escaneado_d3` | eng | 100 | 366,7 % | 3,74 | 5,4 % |
| `escaneado_d3` | eng | 200 | **1 375,3 %** | 4,06 | 8,5 % |
| `escaneado_d4` | spa | 200 / 400 | 56,9 / 80,8 % | 4,03 / 5,89 | 26,9 / 21,1 % |
| `escaneado_d4` | eng | 200 / 400 | 62,0 / 82,5 % | 4,04 / 4,57 | 21,1 / 17,4 % |
| `escaneado_d4e` | spa | 200 / 400 | 138,4 / 403,0 % | 4,97 / 4,40 | 21,9 / 25,9 % |
| `escaneado_d4e` | eng | 200 / 400 | 433,6 / **1 354,3 %** | 5,61 / 4,39 | 4,1 / 5,8 % |

**Why it fails, and it is a lesson on the signal, not on the threshold:** P9 I mean, hallucination produces **short noise**. High resolutions Ghostscript hallucinates **long and plausible words** (average length 4,4–5,6, above the lawful text of the corpus itself), and sometimes **lots of people**: `escaneado_d4e` to 400 dpi with `eng` returns **7 130 characters** of invention. **Tokens of a letter are a way of hallucination, not *the* hallucination.**

**And on the other side, false positives.** Of the 19 legitimate layers, 14 have ≥ 8 tokens (low below) P9 it is not applicable 14, **P9 marks 5 = 36 %**:

| Rightful text | tokens | long | % 1 letter | P9 |
|---|---:|---:|---:|---|
| `Col A  Col B  Col C / 1 2 3 / 4 5 6` | 12 | 1,50 | 75,0 % | **false positive** |
| `f(x) = a x^2 + b x + c / y = m x + n` | 15 | 1,33 | 86,7 % | **false positive** |
| `J. R. R. T. y C. S. L. / Ed. 3.a, vol. II` | 12 | 2,33 | 8,3 % | **false positive** |
| `a b c d e f g h i j k l` | 12 | 1,00 | 100,0 % | **false positive** |
| `Anexo B / Ref. 4/9 / pag. 2 de 3` | 8 | 2,62 | 37,5 % | **false positive** |
| *(the 8 royal documents: corpus, gs, Inkscape, Calibre, Pandoc, LibreOffice ×3)* | 8–77 | 3,62–7,25 | 3,9–41,4 % | ok |

> **P9, as it is calibrated, it is REFUTED.** 8,3 % of sensitivity over 32 actual and actual OCR layers 36 % of false positives on the legitimate layers where it is pronounced.
> **The 5 calibration points were the only place where it worked.** It is implemented — with severity `aviso` when OCR was not requested and `fallo` when— **and marked in the code as unreliable**, because its specificity on OCR layers is of 100 % (0 false positives on 20 good layers): serves as *warning*, never *criterion*.

**Note on the control that fixed the margin:** V1 used `corpus/pdf/tipico_texto.pdf` as the most difficult legitimate case and measured 4,04 average length and **33,3 %** with the corrected probe of the §8 the same file gives **3,62 and 41,4 %**. **The margin between "legitimate" and "ruid" that P9 had (33,3 % → 61,8 %) was even narrower than it seemed: 41,4 % → 61,8 %.**

### 6.3 The substitute: **agreement between two languages of OCR** — **MEASURED**

If the engine **recognizes**, two passes with different recognizers deliver almost the same; if
**in the**, each invents a different thing `difflib.SequenceMatcher` (standard library) between output `spa` and the `eng` of the same document and resolution:

| Document | dpi | agreement `spa`/`eng` | CER `spa` | truth |
|---|---:|---:|---:|---|
| `patologico_escaneado` | 200 / 400 | **1,000** / **1,000** | 0,0 % | good |
| `escaneado_d1` | 150 / 300 | **1,000** / **1,000** | 0,0 % | good |
| `escaneado_d2` | 100 / 200 | 0,981 / 0,975 | 1,2 % | good |
| `escaneado_d4c` | 200 / 400 | 0,891 / **0,887** | 7,2 / 8,0 % | good |
| `escaneado_d4f` | 240 / 480 | 0,904 / 0,892 | 7,0 / 9,2 % | good |
| `escaneado_d4` | 200 / 400 | 0,577 / **0,700** | 56,9 / 80,8 % | **noise** |
| `escaneado_d3` | 100 / 200 | 0,197 / 0,165 | 97,5 / 588,9 % | **noise** |
| `escaneado_d4e` | 200 / 400 | 0,130 / 0,064 | 138,4 / 403,0 % | **noise** |

**Perfect separation: 16 of 16.** The worst case good da **0,887** and the best bad case ever
**0,700**. With threshold **0,80** there's no mistake, and the band is empty between 0,700 and 0,887 is of 0,19 points — **four times the margin I had P9**.

**Its price, said with all the letters: it costs a second pass of OCR.** About these documents are 240–1 100 more (`verificador-ghostscript.md` §5.4). That puts it clearly in group C, and only for the repair edge. ~~**PENDING:** validating it outside Ghostscript (two languages of the same engine might agree on your own error) and vocabulary documents that `eng` not share.~~

**VALITATION AND REFUTED 03/09/2026 by worker2 (`C20`, round 7) —
`bench/acuerdo-y-cruce.md` §1.** It was tested exactly what was going on: Tesseract 5.5.0
**ESTANDALONE** inside the container `filex-c13` (not the Tesseract compiled inside
`gswin64c.exe`), on the four documents legacy plus the family `escaneado_d4` (spanish with tildes, vocabulary that `eng` he doesn't share). **Separation 16/16 NO reproduced.** Two fault mechanisms, both measured and diagnosed:

1. **Pitfall of silence.** `escaneado_d3` and `escaneado_d4e` give **0 characters in the past DOS** (`--psm 3`). Two empty chains are identical for `difflib` (`SequenceMatcher.ratio() == 1.000`), so the agreement says "perfect" about a real CER of **100 %**. Confirmed that the reason is `--psm`, not the document: with `--psm 6` or `11` the same `d3` stop being silent and go on to hallucinate in place (my own way that
   `CLAUDE.md` already documents: *«silence and hallucination are the same engine with different segmentation mode»*) — but he didn't sweep `--psm` in depth (that would be the pitfall 78 applied to the harness itself: vary two questions at once).
2. **Language pitfall in accentuated vocabulary.** `escaneado_d4a` recognizes almost perfectly (CER) `spa` = **0,17 %**) and still the agreement `spa`/`eng` gives **0,735** —below the threshold 0,80—, because the model `eng` it doesn't fail because of the absence of tilds: **substitute for incorrect letters** for accented glyphs (`ó`→`é`, `ñ`→`N`/`fh`…), not only omits them.
   Tested that it is not a standardization problem: neither retaining diacritics (NFCs) nor discarding them (Blind NFKD) will go up the deal above 0,73.

**With only `escaneado_d4` (intermediate difficulty) and the four legacy the pattern is held** (under the high CER, agreement 1,000 with CER 0,0 %); with the family `d4a`/`d4c`/`d3`/`d4e` complete, two out of eight documents give a FALSE reading (one `bueno` marked `ruido`, two
`ruido` marked `bueno`). This is pitfall 78 confirming your own warning: *a calibrated threshold with a single engine describes that engine* — and here, with one `--psm` and without storage of minimum length.

**Decision: the agreement does not enter as a rule, not even informative.** At least not in this way (`difflib` on raw text, without length save). Medium demonstrable rule is worth more than an entire rule calibrated to eye (pitfall 87): the half that YES stands — an intermediate difficulty document, without extreme accents, with guaranteed minimum length — is not separated from the rest in a way that a single threshold can capture without the two missing guards (minimum
of non-empty characters; comparison that does not penalize the replacement of a single accented character. Implementing and remediing is left **PENDING**, and it's a new commission, not a continuation of this.

### 6.4 `ocr: true` on the order — the signature change

`referencia.json` P5 says *«a PDF scan without a text layer still doesn't have it after converting:
it's not a bug unless OCR was asked»*, and so far **the order didn't carry that data**.
Implemented:

| `params.ocr` | Textless input, textless output | Textless entry, output **with** text |
|---|---|---|
| absent / `false` | `P5 informativo`: text is not required | `P5 informativo` + **`P9 aviso`** if the text is suspicious |
| **`true`** | **`P5 fallo`**: OCR was requested and there is no text layer | `P5 informativo` + **`P9 fallo`** if the text is suspicious |

**What implies for those who invoke the verifier:** the orchestrator has to **propagate intention**, not just the engine parameters `pedido` that only takes `{destino: "pdf"}` for repair by OCR **it's an incomplete order**, and the verifier now notices it. It is the same conclusion as the §4.4: **point 4 the contract is worth what the order is worth.**

---

## 7. C12 — the switch V2

Implemented as `verificador.v2(False)` and `--sin-v2`. **With the switch off, V2 declared NO ACCOUNT**, never approved. Complete suite on 53 gold standard outputs,
`v2.json`:

| Faithful suite (15 rules) | Total | of that, V2 | `ok` | `aviso` | `ok_parcial` | warnings |
|---|---:|---:|---:|---:|---:|---:|
| **with V2** | **70 692,6 ms** | **23 936,1 ms** | 37 | 8 | 8 | **8** |
| **without V2** | **37 947,4 ms** | 0 | 32 | 8 | **13** | **8** |
| difference | **−32 745,2 ms** = **−46,3 %** | | | | +5 | **0** |

**Three readings:**

1. **The switch saves the 46,3 % of the suite.** V1 myself V2 as the 36 % of the suite (+60,6 %); here comes the 46,3 % (equivalent to **+86,3 %** over the suite without V2). **Absolute values are NOT comparable between the two sessions** —of the V1 returned 46 332 ms and this 70 693 ms above the same 53 outputs, with two more agents working (§9)—, but **the conclusion is reinforced in the same direction**: the more the machine is loaded, the more
   punishes the rule decoded by the entire video.
2. **It doesn't change a warning: 8 are exactly the same eight of the two previous reports** (`tipico_mp3-to.flac` A4, `tipico_mp4-audio.flac` A5, `alpha_png-to.avif` I8,
   `alpha_png-to.jpg` I3+I7, `alpha_png-to.webp` I8, `trivial_png-to.webp` I8,
   `trivial_mp4-to-naive.gif` V9, `trivial_mp4-to.webm` V8). **I9 and P9 neither do they add any.**
3. **The `ok_parcial` suben of 8 to 13.** It's the 5 video outputs where V2 was the only rule that provided coverage. **Turning off a rule should not make it an approved rule**, and he doesn't.

**Recommendation, with its number:** V2 **on** in the regression suite (33 more about 53 files are irrelevant in IC) and **off** by default in a «verifies the fidelity of this conversion» requested by a user on a long video, where `-count_frames` decodes the entire file.

---

## 8. A fault of the own verifier, reproduced and corrected

**This was not on the job. He went out alone, twice, while he was messing with something else.**

`verificador-ghostscript.md` §5.9 noted that **once** `txtwrite` back 0 characters instead of 75, and that **not reproduced in 20 attempts**. Here it appeared again: an OCR layer of
`escaneado_d4f` and two PDFs manufactured came out empty in different tandas. It was measured with n large separating the two hypotheses (`txtvacio.json`, `txtvacio2.json`):

| Batch | Path | Empty | n | Rate | Different values | Median |
|---|---|---:|---:|---:|---|---:|
| `txtvacio.json` (3 PDF × 60) | **pipe** | **2** | 180 | 1,11 % | `[0, …]` | — |
| `txtvacio.json` | file | **0** | 180 | 0,00 % | — | — |
| `txtvacio2.json` | **pipe** (`-sOutputFile=-` + `capture_output`) | **4** | 250 | **1,60 %** | `[0, 107]` | 294,2 ms |
| `txtvacio2.json` | **temporary file** | **0** | 250 | 0,00 % | `[105]` | 286,7 ms |
| `txtvacio2.json` | **the probe already corrected** | **0** | 250 | 0,00 % | `[105]` | 292,9 ms |
| *(intermediate tan, **overwritten**)* | pipe | **12** | 250 | **4,80 %** | `[0, 105]` | 184,9 ms |
| *(same batch)* | file | **0** | 250 | 0,00 % | `[105]` | 184,6 ms |

**It's not Ghostscript: it's the pipe catch.** In the data that are saved,
**6 vacuums 430 by pipe (1,40 %) and 0 of 430 by file**; counting the intermediate batch that was overwritten when re-executing the script — and which only consists in the execution log—,
**18 of 680 compared with 0 of 680**. The cost is the same (184,6 compared with 184,9 ms in the same batch). Never returned partial text: or 105 characters or zero.

**And there's a second, silent, defect of the same route:** by pipe the count is **107** characters and by file **105**. The end line translation of the text mode adds two.
**P6 compared against a threshold P2 comparison `sha256`**, so that one ±2 it's not cosmetic.

**Why it matters:** of `_gs_texto` hang **P2 (severity `fallo`)**, P5, P6 and now P9. A 4,8 % converts «PDF retains the text» into a random failure. **Corrected: the probe writes to a temporary file and deletes it in `finally`.**

> The method lesson is that of always in this repository and here it comes for the third time:
> **probe is not the truth, it is another measure with its own defects** —as `magick` back
> `2.7431e+303` for "no alpha», `1e59` about a GIF, or `SSIM = 0` for identical images.
> The new thing is this time **the defect was of the verifier himself**.

---

## 9. Method and noise

**Medium, never stockings.** n=15 at the cost of the point 5, n=9 in the I9, n=250 in the probe
`txtwrite`. Heat before each batch. **The two noise witnesses** —monohile for drift within the batch, process release for load level—the threshold of the 20 % in both.

**The trial witness won his salary.** With P1 on GPU and P2 measuring on CPU:

| Observation | Value |
|---|---|
| Calibration at the rest of the project (`ffprobe -version`) | 26,5–26,8 ms |
| Calibration at the start of my tandas | 27,4 · 28,4 · 31,5 · 32,2 · **81,9 ms** |
| Maximum level reached during a batch | **×94,6** |
| **`ffprobe -version` he's just exhausted a timeout 60 s** | and he tumbed a whole batch |

There was a need to **put a stop to the witness himself** (20 s, returning the cap and marking `SUCIA`): a witness who can lay down the measurement is not a witness
`SUCIA` in the `.json` on the occasion.

**Consequences to read this report:** the figures **relative within the same batch** (compared with `magick`, with V2 compared with the V2, contract with point 5 compared with without it) are solid **absolutes are not comparable to those of V1 and those of `coste-verificacion.md`** —the suite of fidelity da 70 693 ms here and 46 332 ms there, on the same files. Where it matters, it is said.

**The GPU was not used or his lock was taken.** It's not touched `corpus/`, `repos/`,
`bench/salidas-referencia/referencia.json`, `bench/salidas-aristas/` (only reading), no shared harness, no system environment variable, no master document. The root of the repository was clean.

---

## 10. What this report leaves **PENDING**

1. **The discovered member of the family:** audio with a silenced channel towards a destination with loss. Unmeasured proposal: compare the **energy by channel** with `ffmpeg -af astats` (external probe, group C).
2. **The hard ground V8.** A whole black video comes out with **5,39 dB** and severity `aviso`.
   I7 it already has a floor 20 dB for the same reason; V8 no.
3. **Validate the agreement `spa`/`eng` outside Ghostscript** and on vocabulary documents that an English acknowlant does not share. 16 pairs, one engine.
4. **`P9` still in the code with severity `aviso`/`fallo` and marked as unreliable.** Decide whether to replace the language agreement or withdraw.
5. **I9 only covers PNG and does not cover PNG intertwined or PDF destinations.** A SVG→PDF with the same source failure is not detected today (rasterizing, which is group C on group C).
6. **The crossing point “in process / `magick`»** is measured in three sizes (0,08 / 0,32 / 1,84 Mpx). The fine curve and the exact threshold to change the path, without measuring.
7. **Point 5 does not cover subdirectories.** `censar_dir` is not recursive: an engine that creates a directory and writes inside is counted as **a** new size entry −1. No case of the corpus does, but it is declared.
8. **The gold standard has no multi-ficher output**, so the «0 false positives” of the point 5 supported in the four cases manufactured from the §3.2. Extend the gold standard with a HLS output and a sequence `%d` I'd close the gap.
9. **The discrepancy of lines §1** (3 859 published compared with ~3 530 implicit). It does not affect any conclusion, but it breaks the traceability of the count between reports.

---

## 11. For those who consolidate — what changes in the master documents

**I haven't touched any masters.** This is what you have to take with your source here.

| Document | What do you say today | What to add |
|---|---|---|
| `PLAN-ORQUESTADOR.md` §4.2 | The fifth point is **declared** | **Implemented and measured: +0,047 ms with R18 (+11,0 % of the contract, 0,036 % to convert); 0 false positives on 36 reexecuted orders; catches the two cases of escape with different severity** (§2, §3) |
| `PLAN-ORQUESTADOR.md` §4.6 R18 | Disposable work directory, declared | **R18 stops being hygiene and becomes a cost requirement: without it the point 5 costs ×8,6 the contract on a directory 1 000 files** (§2.2) |
| `PLAN-ORQUESTADOR.md` §5 (design rules) | «Verify by reading headers in process, not with `ffprobe`» | **Matizar: it is suitable for headers and for small scrapers. To read PÍXELES, `magick` wins from ~0,1 Mpx, and ×20,5 to 1,8 Mpx** (§4.3) |
| `PLAN-ORQUESTADOR.md` §5 | «Check the output always» (4 points) | **Point 5 is the first that is NOT verifiable at a later time: verification has to live within the conversion** (§3.3) |
| `HUECOS.md` §1 (documented failures) | 7 judgements 6 projects; 8th (`resvg`) pass the four points | **The 8th is trapped by I9 (0,00 % ink compared with 20,01 %). And it's not isolated: the family has at least 5 members and one still does not cover** (§4, §5) |
| `HUECOS.md` §1 | Prototype: 3 859 lines, 0 PPF 53 | **4 185 lines 0 false positives in the four configurations and 12/12 bugs trapped, no census, 49 of the 53 down to `ok_parcial`** (§3.3) |
| `verificador-ghostscript.md` §5.8 (P9) | Calibrated proposal on 5 points, not validated | **REFUTED: 8,3 % of sensitivity over 32 actual and actual OCR layers 36 % of false positives on the legitimate. Substitute measured: agreement between two languages of OCR, 16/16** (§6) |
| `verificador-ghostscript.md` §5.9 (`txtwrite` empty) | Once observed, not reproduced in 20 attempts | **REPRODUCED AND LOCALIZED: 6 vacuums 430 by pipe, 0 of 430 by file, at the same cost `_gs_texto`** (§8) |
| `verificador-ghostscript.md` §2.2 (V2) | V2 needs a switch of its own | **Implemented (`--sin-v2`). Save the 46,3 % of the suite without changing or warning; the `ok_parcial` suben of 8 to 13** (§7) |
| `aristas-nominales.md` §11.3 (C14) | The vocabulary of signatures is short | **Confirmed with a case: the probe classifies a `.html` and a `.svg` like CSV. With HTML the contract is arranged by chance, with a `[p3 D2 fallo]` has nothing to do with it** (§3.1). **CLOSED on 22/08 (`bench/firmas-contrato.md` §8.2): `xml`, `html`, `svg`, `postscript` and `rtf` already have signature and category of their own.** |
| Methodology (all) | Two noise witnesses | **The process witness needs his own tope: `ffprobe -version` he came to exhaust 60 s and to lay down a batch: ×94,6** (§9) |

---

## 12. Raw data index

Everything in `bench/salidas-quinto-punto/`, with its `MANIFIESTO.md` (355 KB, all text; the two big PNGs are erased with their `sha256` and its reproduction order).

| File | Contents | Section |
|---|---|---|
| `medir_p5.py` | The bank. Copy adapted from `medir_gs.py`, 11 subcommissions, the two witnesses | — |
| `txtvacio2.py` | The probe dedicated to the `txtwrite` empty: 250 × 3 paths | §8 |
| `coste_p5.json` | Point cyst 5 in 15 + 7 configurations, n=15 | §2 |
| `ordenes39.json` | The 39 orders of the gold standard with census | §3.3 |
| `fuga.json` | The two cases of E1, with verdict 4 and of 5 points | §3.1 |
| `multi.json` | Four legitimately multi-ficher outputs | §3.2 |
| `contrato53.json` | The 53 outputs, 2 engines × 2 census modes | §3.3 |
| `fallos5.json` | The 5 documented failures, 2 engines. 12/12 | §3.3 |
| `i9.json` | Discrimination I9 (6 cases) and cost per size, with `magick` next | §4 |
| `familia.json` | The 10 family members and controls | §5 |
| `p9.json` + `texto/*.txt` | 32 actual OCR layers, 19 legitimate, the agreement `spa`/`eng` and the text of each layer | §6 |
| `v2.json` | The suite of fidelity with and without V2, with detail by output | §7 |
| `txtvacio.json`, `txtvacio2.json` | 180 + 750 executions `txtwrite` on the three routes | §8 |
