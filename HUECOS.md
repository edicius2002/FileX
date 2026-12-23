# File conversion gaps and evidence

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/HUECOS.md)

> ### Scope
>
> [FileX](README.md) verifies the files it creates. This report evaluates where that capability and other features could improve on existing conversion tools. Each proposed advantage is a hypothesis to check against measured results.

> **Convention, which governs everything below:** each statement is marked **MEASURED** (there's a data in `bench/` backing it) or **PENDING** (is believed or deduced, and is not based on a decision).
>
> **Reading notice:** the next block is a **chronological check-up** —five passes between the 19 and the 21 August 2026—, not a summary. If you are looking for the conclusion and not the road, go directly to the numbered sections. And if you are looking for only the current figures, they are gathered in [`BENCHMARKS.md`](BENCHMARKS.md).
>
> **This document has not been updated with post-review measurements 21/08/2026**, and the repository continued to measure until September: where a number of here and one of `bench/` don't match, **send the one `bench/`**.

**Date:** 19 August 2026 · **revised 21 August 2026 (00:32, 03:30, 10:00 and 14:00)**
**Status:** critical review after the implementation phase

> This document replaces the original list of four gaps **GitHub metadata and code reading**; the execution phase partially demintds it. Two gaps were weakened, one had to reformulate it, and **the strongest diver wasn't on the list**.
>
> **Second revision (21/08/2026, 00:32), with three new measurements.** The Differder No 1 returns **confirmed and with its measured cost**, but with the changed implementation and a fourth contract point (§1). He's not 2 from «reformed» to **refuted in its multi-step part** (§2). And he's not 5 **re-open**, because the figures that closed it were a harness artifact (§5).
>
> **Third revision (21/08/2026, 03:30), with four more reports** — `bench/verificador-fidelidad.md`, `bench/mcp-cabos-sueltos.md`, `bench/saturacion-herramientas.md` and `bench/ocr-ppp-nativos.md`. **Four outstandings are closed from this document** and **one is resolved against the hypothesis**: the §1 loses his two pixels (`min(alfa)` costs 66,0 in the worst case, and fidelity is ×1.100 the contract, so it goes out of the hot road); the §3 closes the saturation of the catalog with 540 executions and **27 tools chose better than 8**; and the §5 introduces **canonical table of OCR** and **nuances the notice `gpu-fase2.md` in two measured senses**. Details in `bench/consolidacion-21ago.md`.
>
> **Fourth revision (21/08/2026, 10:00), with three more reports** — `bench/verificador-ghostscript.md`, `bench/aristas-nominales.md` and `bench/corpus-d4.md`. **Three things change status, and the first touches the central argument of the document:**
> - **The §1 wins its eighth verification fault, and it's the first that the four-point contract NO catches** (`resvg` returns a perfect PNG without a single letter. Also appears a **fifth contract point**: there are engines that write **outside** of destination.
> - **The §2 closes its last PENDING with a figure:** the **50,5 %** of the declared verifiable edges does not exist, IC 95 % [48,2–53,0] — **but the rate is not uniform (factor 18)** and the stratum that the multi-step really uses, the one that plays PDF, comes to the **3,0 %**. The two facts go together.
> - **The §5 close three open items of blow:** exists `escaneado_d4`, the asymmetry of PaddleOCR **had cause and it was none of the three candidates** (was a defect of RapidOCR normalization, and Ghostscript's OCR on CPU is exercised `bench/consolidacion-2-21ago.md`.
>
> **Fifth revision (21/08/2026, 14:00), with three more reports** — `bench/ppp-y-normalizacion.md` (P1), `bench/invocacion-aristas.md` (P2) and `bench/contrato-quinto-punto.md` (P3). **This past CORRIGE to the previous one in three places, and you have to read it like this, not as an extension:**
> - **The dpi rule of the §5 was wrong in his TWO versions.** No relative ceiling ×1,4 no ceiling 200: **there's no global dpi rule, there's one by motor**, and therefore the choice **belongs to the engine adapter, not the orchestrator**. The dpi **they're not the unit**: the same bit map in three different pages gives 19,13 / 19,63 / 36,24 % **to the same dpi** and it matches **to the hundredth** to the same pixels.
> - **The §1 wins the rule that catches `resvg` —I9, 6/6— and find out that `resvg` it was not an isolated case but a family of at least five members**, one of which **still uncovered**. AND **the fifth point of the contract is implemented and measured**: +11,0 % of the contract, 0 false positives, **but only with R18**.
> - **The §2 stops being “the 50,5 % does not exist”: 18,8 % of that 50,5 % is INVOCATION, not capacity.** With the same engines and the same build the rate down to **41,0 %**, and **3 226 edges (the 10,2 %) are automatic gain for FileX**.
>
> **And two more self-refutations, of which this repository presumes:** `P9` —the signal against the hallucination of OCR that was written in the previous revision— **is validated and pulled** (8,3 % with measured substitute; and **«check in process always wins” is false for pixels**. Details in `bench/consolidacion-3-21ago.md`.
>
> Each statement is marked as **MEASURED** (there's a data in `bench/`) or **PENDING** (not checked).

---

## Summary of reordering

| New # | Previous # | Difference | Verdict |
|---:|---:|---|---|
| **1** | — | **Mandatory verification of output** | **New. The strongest of all — now with its cost.** And with her **border** measure: the contract of four points **I didn't catch the eighth mistake**; **the rule I9 yes, he catches it (6/6), but the family has five members and one still uncovers** (§1) |
| **2** | 1 | Graph with cost per glass | **The multi-high, data-reflected.** Survive the selection at an explicit cost — **reinforced:** the **50,5 %** of the declared edges does not exist, but the PDF stratum used by the multi-step comes to the **3,0 %**. **And tied up above: the 18,8 % of that 50,5 % is invocation, not capacity → the actual rate is 41,0 %, and 3 226 edges are automatic gain** |
| **3** | 3 | Multi-modal MCP on one server | Real, much narrower than said |
| **4** | 2 | NVENC in video | Real, but it only matters in lot |
| **5** | 4 | OCR on GPU | Degraded: it is no longer a pit, it is hygiene. **Reopen: d2/d3 marks were an artifact of the harness** |

**The three criteria** that each one is judged: does not one do it? is it cheap? Does the user notice it? **Just not 1 meets the three of us.**

---

## 1 · Mandatory verification of output — **the real hollow**

I wasn't on the original list because **only appears when running**. Reading code doesn't look.

### Evidence — All MEDIA

| Observed failure | Who | How it was verified |
|---|---|---|
| `.avif` that is actually a **PNG**, delivered with state "Done" | ConvertX | Magic Bytes `89 50 4E 47`; 42 855 B versus the 3 137 B of the Royal AVIF |
| **Lose an audio track**, in silence | **ConvertX and SnapOtter** | `ffprobe`: 2 origin tracks → 1 output, reported success |
| Degraded 16 → 8 bits **without warning or offering parameter** | SnapOtter | Comparison against native reference, which does retain 16 bits |
| PDF→image **72 fixed dpi**; audio to **64 kbps** asking 192 | ConvertX | Inspection of outputs |
| `dasel` broken: conversions **declared and unreachable** | ConvertX | V1 syntax against binary v2 |
| Empty chain **`isError: false`** before a scanned PDF | markitdown-mcp | The agent concludes that the document is empty |
| He claims to use the GPU **while running on CPU** | onnxruntime-gpu 1.29.0 | `get_device()` returns `'GPU'`; sessions are CPU |
| **PNG valid, exact geometry and SIN A LETRA SOLA** by rasterization a texted SVG | **resvg 0.46.0** (image of ConvertX) | Ink in the text band: **0,00 %** compared with the 14,02 % of Inkscape and 15,07 % of `magick`. `rc=0` (`bench/aristas-nominales.md` §8.2) |

**It's systemic, not anecdotal.** **Eight** independent judgements, in **seven** projects, all of the same: **software declares success on an incorrect result**.

> ### And the first one on the list stops being anecdote of a competitor: **reproduced 22 times with `magick`** — MEASURED on 22/08 (`bench/firmas-contrato.md` §7.1)
>
> `magick corpus/imagen/tipico.png -auto-orient salida.group4` returns **rc=0** and delivery **a PNG of 313 bytes with signature PNG**. Same with others 21 destinations that ImageMagick and GraphicsMagick declare to be able to write (`b c g k m o r y p7 preview clipboard data flif group4 histogram inline msl mvg null pocketmod sparse vid`). **It's not the fault 1 of this table, produced by a frontline motor, 22 times at the same session.**
>
> | | Contract 5 points, vocabulary **old** | Vocabulary **new, just for signature** | With the rule **G6** |
> |---|---:|---:|---:|
> | Detected 22 | **0** (the 22 appear `ok_parcial`) | **0** (the 22 appear `ok_parcial`) | **22** (the 22 appear `aviso`) |
>
> **The middle column is the important one, because it refutes the obvious hypothesis: expanding the signature vocabulary DO NOT catch this case.** To catch `.group4` by signature you should know what signature to expect `.group4`, and `.group4` are raw CCITT data: **has no**. The others 21 are not even file formats: they are ImageMagick pseudoforms.
>
> **What does catch him doesn't need to know anything about fate — G6: the output has the SAME signature that the entrance and it was not that which was requested.** It is triggered when (a) the target extension is not in the table, (b) the output signature is a recognized format and (c) matches the input, with another extension. **Costs 0: the two signatures are already calculated.** Severity `aviso`, no `fallo`: proves he's suspicious, not that he's wrong 53 of the gold standard **don't shoot at all**; on 345 legitimate outputs are fired **exactly on the 12 where ImageMagick delivers a PNG**.
>
> **And the consequence of the catalogue, which is where it really fixes: those 22 edges are nominal and we must BORRARLAS of the declared coverage, not verify them better.**

> ### The eighth is qualitatively different: **is the first that the four-point contract does NOT catch** — MEASURED (`bench/aristas-nominales.md` §8.2)
>
> The previous seven fall with the contract. **`resvg 0.46.0` rasteriza `e1.svg` —two text blocks, one *sans* and one *serif*, more figures—and deliver:**
>
> | | resvg 0.46.0 | Inkscape | `magick` (Windows) |
> |---|---:|---:|---:|
> | Exit code | **0** | 0 | 0 |
> | Royal firm | PNG | PNG | PNG |
> | Geometry | **400×200, the requested** | 400×200 | 400×200 |
> | **Ink in the text band** (`y = 155…205`) | **0,00 %** | **14,02 %** | **15,07 %** |
> | Total ink | 8,78 % | 13,38 % | 13,39 % |
>
> **Sign correct · correct flows · declared properties coherent · order = obtained. The four points approve it.** The only thing that can tell the fault is in `stderr` —`No match for '"DejaVu Sans", sans-serif' font-family`— and **the container has 153 installed sources** (`fc-list | wc -l`): it's not a source problem, it's that build doesn't solve families.
>
> **Why this is not a footnote.** The four-point contract is the argument no 1 of this document and the differentiation 1 here is the project **accurately matched**: the contract *«you gave me what I asked?»* reading **the statement** output, and there's a kind of failure —**the content that disappears without leaving any trace on any property declared**— that only looks **comparing the output to the entrance**, I mean, in the **group C of fidelity**, not in the contract.
>
> **The rule that would catch him, with his estimated cost:** *if the SVG origin contains elements `<text>`, the rastered output must have ink where they were*. It's a band-ink comparison, **of the order of 26 ms** that `bench/verificador-fidelidad.md` measures for group C. ~~**Implementation pending.**~~ **IMPLEMENTATION AND MEASURED 21/08 at 14:00 — and the estimate 26 ms was short ×94. See the block «The rule I9» down.**
>
> **And the general lesson, which is the valuable:** *the contract accepts the declarative failure; the semantic failure requires fidelity.* **Refuting a self-conclusive is the most valuable result that can be brought**, and this refutation — partly and with its measured border — the phrase “the four points catch the sector’s faults”. They attract the seven that the sector commits **for declaring more**; they don't catch the one who eats **for delivering less in silence**.

> ### The rule I9 exists, discriminates 6/6, and `resvg` turns out to be the tip of a FAMILY — MEASURED (`bench/contrato-quinto-punto.md` §4, §5)
>
> **I9:** *if the GS of origin contains elements `<text>` with content, the rasterized output must have ink where they were.* Two halves, both in process and without units: `xml.etree` get each other out `<text>` with its `x`, `y`, `font-size` and `text-anchor` and estimates a box **deliberately narrow** —of `y − 0,75 em` to `y + 0,20 em`, and of `x` to `x + 0,50 em × n`, with `n ≤ 24`—; a PNG reader in process tells what pixel fraction of each box is removed from **real back of the box** (the most frequent luminance) in more than 64 of 255. *(The box is narrow on purpose: a generous would **false negatives**, with foreign ink covering the absence of letters.)* Umbrales: **`fallo` below 0,5 % ink**, `aviso` below 2 %.
>
> | Case | `<text>` | Ink in the worst box | Verdict |
> |---|---:|---:|---|
> | **Inkscape 1.x** | 2 | **20,01 %** | `ok` |
> | **`resvg` 0.46.0** | 2 | **0,00 %** | **`fallo`: TEXT PERSON** |
> | **`magick` 7.1.2** | 2 | **23,61 %** | `ok` |
> | control: SVG **without** `<text>` | 0 | — | `ok_parcial`, «the rule does not apply» |
> | control: text **2 characters** | 1 | 21,49 % | `ok` |
> | control: `text-anchor="middle"` | 1 | 18,26 % | `ok` |
>
> **The margin is not narrow: it is binary, 0,00 % compared with 18–24 %.** On the 53 gold standard outputs **I9 not evaluated once** (no SVG has entry) and **not add a warning**.
>
> **Your cost, which is where the estimate failed: 32–59 ms to 400×200 and 2 454 ms to 1920×960.** «Of the order of 26 ms” was worth for the case of toy and it stays short **×94** in a raster 1,8 Mpx. **The 99,6 % the cost is to read pixels; to analyze the SVG costs 0,14–0,21 ms** — fourth measure followed by the same constant (53 % → 61 % → 70 % → **99,6 %**: *the rule logic is never the cost*).
>
> **It doesn't cover:** PNG intertwined (back `evaluable: false` for its motive) or destinations other than PNG. **A `svg → pdf` with the same source failure is not detected today.**
>
> #### AND `resvg` it wasn't an isolated case: **the family has at least five members in five modalities**
>
> | # | Member | Contract (5 points) | Fidelity | Who catches him? |
> |---|---|---|---|---|
> | 1 | **SVG with `<text>` → PNG without sources** (`resvg`, actual) | `ok_parcial` | **`fallo`** | **I9** |
> | 2 | **Video with correct duration, geometry and codec and ALL BLACK** | `ok_parcial` | `aviso` | **V8**, and only as a warning: **5,39 dB** PSNR |
> | 3 | **PDF with text → PDF raster** (of the gold standard itself) | `ok_parcial` | **`fallo`** | **P2** (105 → 0 characters) |
> | 4 | **CSV → JSON loses a column** | **`fallo`** | `ok_parcial` | **CONTRACT** (D4) |
> | 5 | **Stereo audio with a SILENCE duct, destination with loss** | `ok_parcial` | `ok` | **NADIE** |
> | 5b | the **same** failure to FLAC (without loss) | `ok_parcial` | **`fallo`** | **A4** (PCM does not match) |
>
> **The binding that the previous consolidation wrote—"the contract judges the declaration; the content that disappears needs fidelity"—is CORRECTO, and now has precise formulation:** *the contract catches the member whose lost content **declared in metadata** —rows, head of a CSV, tracks, pages—because the probe reads them for points 2, 3 and 4; needs fidelity when the content **only exists as pixels or as samples**.* **The question was raised as a possible excuse and the measurement confirmed it as architecture**, with two tests: the price is **three orders of magnitude** (0,43 ms the contract against 32–2 454 ms I9), and **the member whose content is declared — the CSV — is caught by the contract and not fidelity**. The border falls exactly where the criterion says.
>
> **The member that remains uncovered, after adding I9: PENDING.** A silenced audio channel to a destination **with loss**. The contract sees 2 channels, frequency and correct duration; A4/A5 do not apply because there are no PCMs to compare. **Coverage depends on destination, not failure.** Unmeasured proposal: compare the **energy by channel** with `ffmpeg -af astats` (external probe, group C).
>
> **And there's a sixth candidate, found by another agent and another way** (`bench/invocacion-aristas.md` §4.1): this ImageMagick is **Q16-HDRI and write the crudes to 16 bits per channel**; rereading a `.rgb` with `-depth 8` **no fault**, consumes half of the file, deliveries **the exact geometry requested** and **pixels rubbish**. **Pass the four points.** **Two independent tracks reaching the same pattern** is what makes this anecdote class of failure.
>
> **A note of severity that goes with the table:** the whole black video comes out like **warning** and not as a failure, because V8 is calibrated for “recoding with loss». **5,39 dB is not an aggressive re-re-ification: it is another image.** **PENDING:** PSNR Hard Floor for V8, like the one 20 dB that I7 you got it.
>
> **And a discarded hypothesis, which is also the result:** it was expected that `gs pdfwrite` lose the annotations `/Annots` of a PDF. **He doesn't lose them.**

### The contract has four points, not three — MEASURED correction

`PLAN-ORQUESTADOR.md` §4.2 I checked real signature, flows, and **properties declared against measures**. **A fourth point is missing: PEDIDAS properties versus obtained.**

What made him do it: `image-worker-mcp` delivered one **Valid WebP**, with consistent properties with themselves, which was the image **no one asked for it** — 1920×1080 → 800×450 with black bars 75 px, and a PNG 64×64 **expanded ×9,75**. **That case passes the original three points.** «I didn't ask you to re-dimensionate" is a different condition of "the file is consistent with itself"».

> **And the rule that goes with it: no unsolicited transformation is applied by default.** The cause in the code is literally an omission value (`sharp.ts:157-170`: without `width` nor `height` the redimension is not omitted, they apply `DEFAULT_WIDTH=800`, `DEFAULT_HEIGHT=600` and `fit='contain'`).

**Measured on `bench/coste-verificacion.md`:** point 4 is **187 of the 333 lines** of contract logic — the biggest block, more than the points 2 and 3 together—and it is **the only thing** that catches that bug. It is not an incremental improvement: it is half the contract.

### And a fifth: **there are engines that write out of fate** — MEASURED (`bench/aristas-nominales.md` §5.2)

Reproduced in a controlled way, with the exact invocation of ConvertX:

| Command | Write in fate | Write down **also** |
|---|---|---|
| `ffmpeg -i trivial.mp4 DEST/t.mpd` | `t.mpd` (**1 234 B**) | **`init-stream0.m4s` (814 (b) and `chunk-stream0-00001.m4s` (528 447 B) at the WORKING DIRECTORY** |
| `magick trivial.png -auto-orient DEST/u.html` | `u.html` (506 B) **and `u.png` (329 B)** | **`u_map.shtml` (98 B) at the WORKING DIRECTORY** |
| `magick trivial.png -auto-orient DEST/u.map` | `u.map` (4 102 B) | — |

Three consequences, in order of gravity:

1. **The Arista `vídeo → mpd` delivery `.mpd` of 1,2 KB useless**: the 528 KB video stayed in another directory. **Passes the four points of the contract** —correct signature, valid DASH manifest—and does not carry the content: **DESTROYED**. *(The harness itself of `aristas-nominales.md` he counted it as INTACT, because he only looked at the destination route: it is a self-criticism of that measurement and another reason why his 50,5 % is lower.)*
2. **An output can be several files.** `magick … out.html` produces **two** return only the declared delivery of a broken document, and the probe that judges **a** file can't see.
3. **It's a confinement escape, not an aesthetic rarity.** A motor that writes in the `cwd` writes where the orchestrator is, not where the work is.

> **Fifth point of contract: “Did the engine write anything out of the statement?»** It is implemented by listing the work directory before and after — **trivial**, and today no one has it `PLAN-ORQUESTADOR.md` §4.6: **the confinement has to be a self-employment directory and disposable by conversion, not just a validated output route.**

#### The fifth point, IMPLEMENTATION AND MEASURED — `bench/contrato-quinto-punto.md` §2, §3 (21/08/2026, 14:00)

**Costs 0,047 ms — the +11,0 % of the contract — and YES enters the hot road, but only with R18. MEASURED** (median=15):

| Configuration | Median | Compared with the contract 4 points |
|---|---:|---:|
| **Contracts SIN Point 5** (reference) | **0,4254 ms** | ×1 |
| **+ point 5 complete R18** (disposable directory: only after) | **0,4722 ms** | **×1,11** |
| + point 5 **without R18**, directory 2 files | 0,5138 ms | ×1,21 |
| + point 5 **without R18**, directory **1 000 files** | **3,6614 ms** | **×8,6** |

> **The contract goes from the 0,032 % to the 0,036 % and that number depends on R18: without disposable work directory, about a real directory 1 000 files, point 5 costs 3,24 ms —×7,6 the four-point contract—and it gets out of the hot road.**
>
> **R18 stops being hygiene and becomes a cost requirement.** It's what he's redoubling his priority `PLAN-ORQUESTADOR.md` §4.6.

**The logic of the point 5 it's free (0,031–0,037 ms); the cost is the census.** Fourth time you measure yourself: *manufacturing access to the data is the cost.*

**What you check, and the two decisions that came out of the data and not the specification:**

| Rule | What a look | Severity |
|---|---|---|
| **N5** | new files **outside** of the destination whose bytes **superan** to those of the surrender → *content went to another site* | **failure** |
| **N6** | new files out of the destination with **less** bytes → dirt, no loss | warning |
| **N7** | new files **in** the destination besides the declared. **Informative** if fate is multi-ficher by nature (`mpd`, `m3u8`, `html`…), if the order is `multifichero: true`, or if the name is a pattern `printf`; notice if not | information / notice |
| **N8** | files that already existed and the engine **changed** | warning |
| **N9** | which fraction of the written bytes carries the file delivered | information |

1. **The trigger is the LOCATION, not the size.** N9 looked like the obvious detector of the DASH case (1 234 B `.mpd` compared with 528 KB = 0,2 %), but **a legitimate HLS manifest also carries 0,0 % of the bytes** (114 B versus 248 KB N9 outside the trigger, **all streaming output would be a failure.** The casting of bytes only decides the **severity** of a leak already detected by location.
2. **Declaring `multifichero: true` It does not authorize to write in `cwd`.** The DASH order with that field on the order **keep going N5 failure**, because their segments are not next to the manifesto. It is the difference between “this output are several files” and “this engine writes where it wants to».

**Discrimination, MDA on cases manufactured on purpose** (the gold standard has no multi-ficher output): **0 notices and 0 failures** in the three legitimate —HLS, `ffmpeg … f%03d.png` with 20 files, `gs -sOutputFile=p%d.png`— and **failure maintained at the DASH**.

**Positive False that adds on the gold standard: CERO.** Re-executing **the 39 orders** (36 motor; 3 are Python) in disposable directory with census: **0 severity findings `fallo` or `aviso`**, and **none of the 36 produces more than one file**.

> ### And its honest cost is a change of nature, not price: **without census, 49 of the 53 outputs come down from `ok` to `ok_parcial`**
>
> It is not a false positive: it is the verifier saying *«I can't tell if the engine wrote somewhere else, because no one looked when it was playing»*. **Point 5 is the first contract that is NOT verifiable after**, and that is itself an architectural argument: **verification has to live within conversion, not be a step that can be done later.**
>
> **The 5 documented failures remain trapped: 12 of 12** with the two engines, and the only one `fallo` on the gold standard remains `2pistas_mkv-to-DEFAULT.mp4`, **whose expected verdict is `fallo`**.

**Cross-checking from another lane — MEASURED (`bench/invocacion-aristas.md` §7.4): 0 of 118 edges wrote outside the declared destination.** **It does not contradict the original finding: it confirms that it was specific.** The two cases of escape have destinations —`mpd`, `html`— that **do not appear among the 118 nominal edges of the sample**, because those two edges didn't fail: they delivered an incomplete file. **Fugue and failure are disjoined populations**, and that is just why the fifth point is needed: neither the four points nor the judge of nominal edges see them.

### Why is he the strongest

- **No one does.** None of the six orchestrators verify their output.
- **It's cheap** — confirmed, but **the justification given here was the face implementation**. See below.
- **The user notes it.** Today you get corrupt files that your tool tells you are fine. The other four gaps are performance or scope improvements; this is correction.

### Counterintuitive Choral — MEASURED

**An alternative resource without verification is worse than not having it.** ImageMagick inside ConvertX issues a *warning* with output code 0 and returns the source format: converts an honest failure into a silent one `vips`, the same case **fails cleanly**.

### The two open items, — `bench/coste-verificacion.md`

This document read: *«It's cheap, `ffprobe` and comparison of declared properties against measures.»* **The statement is confirmed; the justification accompanying it is refute.**

**1 · Harvest in time — MEASURED.** It depends entirely on *how* is implemented:

| Implementation | Cost by file | Ratio verify ÷ |
|---|---:|---|
| **Reading headers in process** | **0,372 ms** | **0,14 %-0,36 %** by category; **0,032 %** on the 39 orders of the gold standard |
| With `ffprobe` / `magick identify` | 54,06 ms | 8,9 %-153 %; **9,6 %** on the 39 |

**145× more expensive.** And worse: **in 15 of the 39 orders (38 %) check with subprocesses costs more than converting**, to the **397 %** in `flac→wav`. The pattern is sharp: the cheaper the conversion — a remux, a change in container — the worse the ratio, and those are the most frequent conversions. Parallelism does not save it (temage) ×1,79 with 24 yarns), because **neck is process creation, not the disk or the CPU**: # To sound the 53 gold standard outputs (204,9 MB) lee **334,6 KB, the 0,163 %**, and a PNG 61 MB costs **133 bytes**.

> The fear of this document —*«a `ffprobe` by way out is not free on lot»*— was **right and now it's quantified**: 53 outputs cost **26,1 ms in process** compared with **6.740 ms** what to change is not ambition, it is the phrase «(`ffprobe`)» of `PLAN-ORQUESTADOR.md` §4.2.

**2 · Implementation Cost — MEASURED, and it's the fact that no one had paid.** The prototype is **1.503 lines without units**, of the **333 are the contract** (the 26 %) and **671 they're reading headers** (the 53 %). Atrapa **the 5 documented failures** and da **0 false positives on 53 correct outputs**.

**But the 0 % was not free: the first version, written literally from the specification, gave 9-10 false positives (17-19 %).** They've done it **~85 exception lines justified by data** —codetic-sized tolerance, depth-based ceiling by target format, pixel/cm pixels `magick identify`, bitrate as request and not as contract— **and none is deductible from the written contract**. They all came out of running against the gold standard. It is the part that is not seen reading the specification, and is inseparable part of the contract.

**Conclusion: a week of work, not a quarter.** The Differder No 1 is healthy and is defendable with numbers.

### The two pixel open items, CLOSED — `bench/verificador-fidelidad.md` (21/08/2026, 02:44)

This document read: *«the alpha channel minimum ... the calculation in process is without writing»* and *«rules that demand to compare pixels cost what conversion»*. **The two are measured, and the result separates the cheap from the expensive to a sharp border.**

**1 · `min(alfa)` in process —** (`verificador-fidelidad.md` §0.1, §0.2, §1.3):

| Case | In process | `magick` | Factor |
|---|---:|---:|---:|
| **Worse case** — PNG 1920×1080 RGBA16 **entirely opaque** (`tipico.png`), which forces to go through it whole | **66,0 ms** | 376,3 ms (remeted today) | ×5,8 |
| Better case — `alpha.png`, real transparency in the front row | **0,23 ms** | 47,5 ms | ×226 |
| PNG 4000×3000 RGB16 **without alpha** (59,0 MB) — the header decides | **0,09 ms** | 1.194,1 ms | **×13.569** |

- **In 7 of the 12 measured cases not read a single pixel** (0,05–0,17 ms): the header is enough. **MEASURED.**
- **The 734,6 ms that quoted this document are not reproduced today as**: the same order `magick` gives **376 ms** in the session of the new measurement, and the family of equivalent orders goes from 369 ms to 1.309 ms (`verificador-fidelidad.md` §1.3, note). The report calculates its factors against the remeasure, which is the conservative. **The old figure is kept here as what was believed; the current is 376,3 ms.**
- **Where he lives: once for *input*, you're a hawk, never by way.** Calculate it for the 53 outputs costs 320,9 ms; calculate it by entry, **66,3 ms** — **÷4,8** (§1.4).
- **What's left out of it:** AVIF/HEIF, TIFF compressed, GIF, PNG intertwined (Adam7), PNG with `tRNS` colored key and animated WebP return **«not evaluated" for its reason**, not a `1.0` comfortable (§1.2). Covering WebP cost **a complete VP8L decoder: 437 lines**, the 28 % of the added.

**2 · The rules of fidelity — MEASURED, and the suspicion of this document was correct.** They've been implemented **11** (I3, I6, I7, I8, V6, V8, V9, A4, A5, P2, P6). On the 53 gold standard outputs: **28.858 ms of fidelity compared with 26,1 ms of contract — ×1.106**, and **the 38,5 % of the cost of converting** compared with the 0,032 % of the contract (§2.2, §3.1).

> **The design consequence is the separation in three groups, not in two** (`verificador-fidelidad.md` §3):
>
> | Group | When is it running | Cost | Facing to convert |
> |---|---|---:|---:|
> | **A — Contract** | always, in series, in the thread of conversion | **0,37 ms** | **0,032 %** |
> | **B — Input characterization** (`min(alfa)`) | once per entry, you'veh-shot | 0,05–66,0 ms | 0,089 % |
> | **C — Fidelity** | on demand or in the regression suite; **never in a lot** | 207 m/output | **38,5 %** |
>
> **Faithfulness goes out of the hot road.** Meter it in the same function as the contract is what would make the differentiation 1 in FileX's biggest performance problem.

**3 · Two closed blind spots, and one free — MEASURE** (§5.4):

- `alpha_png-to.jpg` **flat on black**: the alpha reader returns the coordinate of the first pixel 100 % transparent and **one** invocation of `magick` read that pixel at the output — **25,9 ms**. Discriminate the bad conversion of the good of the gold standard itself.
- `trivial_mp4-to-naive.gif` with **generic palette**: detected **in process, in 0,18 ms**, because a generic palette is a regular grid (8×8×4) and a calculated clip is not. *(Honest Limitation: Only detects regular grids.)*

**4 · The threshold `txtwrite` (≥10 characters), confirmed with your case — MEASURED** (§4). On 9 PDF: `alpha_png-to.pdf` returns `'FX'` —2 characters—with no real text letter. With threshold `>0` to be declared “conserve text» **1 of 9 (11 %)**; with `≥10`, zero mistakes 172,2–297,4 ms (mediana 179,3), **485× the full contract**: that's why P6 lives in group C and the contract uses `b"/Font" in datos` as a cheap indication.

**5 · The prototype, revalidation — MEASURE** (§5.1, §5.2, §6). **3.035 lines** (1.542 additions on 1.503 original), standard library and nothing more. **5/5 documented faults trapped** with the two engines, and **0 false positives on 53 outputs in six configurations** (2 engines × 3 modes `min(alfa)`). Without `min(alfa)`, **11 of the 53 they go on to `ok_parcial`** instead of passing: the verifier says when he doesn't know.

> **Update of the 21/08 at 09:40 — MEASURED (`bench/verificador-ghostscript.md` §2, §3, §6).** The prototype goes to the **3.859 lines** (+824 (net), remains without a single unit, and **continues with 0 false positives in the six configurations and 12 of 12 bugs trapped** (the 5 documented × 2 engines + 2 controls). Three things to be taken:
>
> - **`min(alfa)` now cover compressed TIFF (LZW/Deflate/PackBits, Predictive, Planar, 8 and 16 bits), GIF and PNG intertwined Adam7**, and it matches `magick` in **36 of 36** comparable files. **AVIF/HEIF continues to say "non-evaluable" on purpose.**
> - **The shortcut of "scratch line" is not an optimization: it is the condition for coverage to be worth the.** Without him, the TIFF 1920×1080 RGBA16 opaque coast **479 ms** compared with the 329 of `magick`, and the equivalent PNG Adam7 **1 208 ms** compared with 452. With him: **80,7 ms** and **66,3 ms** — ×4,1 and ×6,8 **in favor**. *«In process he always wins” he would have stopped being true in three cases.*
> - **A pre-existing failure was uncovered and not cosmetic:** in PNG of palette 1/2/4 bits, the coordinate of the first transparent pixel returned the index **byte**, not the one **pixel** — with 2 bits per pixel, `(12,8)` published as `(3,8)`. That coordinate is the one that **the rule I3** becomes `magick` to check on what color the output was flattened: **I3 I read another pixel and his verdict was a coincidence.** Nobody saw it because `alpha.png`, the only entry with the alpha of the corpus, is 8 bits. **Fixed.**
>
> **And the cost of new rules changes the C group budget:** **V2 (`-count_frames`) climb the suite of fidelity a +60,6 %** —of 28 858 to **46 332 ms** on the 53 out of which **16 592 ms are just V2**—, because `-count_frames` **decodes the entire video** (3 482 ms above a MP4 of 16 MB, ×10 240 the contract). The C group goes from costing the 38,5 % to convert **61,9 %**. **V2 needs your own switch within the C group**: in a night suite yes; in a "verify this conversion" on a two-hour video, no. And the cheap alternative — to believe `nb_frames`— is just the rule prohibiting. **V5** (language and Title tags) costs 1 289 ms and **the corpus has no need to exercise it**: says “the entrance does not bring labels” **12 of the 22 times** assessed.

> **The constant repeating: between 5 and the 7 % of the code are exceptions justified by data.** 85 lines (6,7 %) in the original contract, **74 lines (4,8 %)** in fidelity. None deduces `referencia.json`: all came out of running against the gold standard.

> **Update of the 21/08 at 14:00 — MEASURED (`bench/contrato-quinto-punto.md` §1, §3.3, §7).** The prototype goes to the **4 185 lines**, without a single external unit. **They're still in 0 false positives in the four configurations and 12/12 bugs trapped.** New Blocks: Point 5 (**176 lines**), I9 (**346**, of the 265 are to manufacture access to the data), P9 (**49**), `_gs_texto` by temporary file (**36**) and the switch V2 more CLI (~60).
>
> *(Note of traceability to be preserved, and already goes by double departure: **(to)** `verificador-ghostscript.md` §6 published **3 859 lines** as a final state; new blocks add ~640 and the total he measured P3 is 4 185, which implies a starting point of **~3 530**. **Number of 3 859 it has not been possible to reproduce** and his own report makes him announ. **(b)** By consolidating the 14:10, `bench/scripts/verificador.py` has **4 567 lines**, no 4 185: **there is another agent editing it in parallel** —there is a `bench/salidas-firmas/` writing and without report, and expanding the vocabulary of signatures (C14) it's over there—. **The 4 185 are the measure of P3 about the file he left, and so quoted; the file's living count is not comparable until that agent closes.** None of the two discrepancies affect a conclusion: **both break the traceability of the count between reports, and that's why they write.**)*
>
> **Signature changes, for whom the verifier invokes:** `verificar(...)` accepts **`censo=`** and execute 5 points (without `censo`, `cobertura["5_escritura"] = False`); `cobertura` changes from 5 to **6 keys**; `pedido["params"]["ocr"]` **exists and changes the verdict** (P5 invests the demand, P9 rises from `aviso` to `fallo`); `verificar_fidelidad(...)` changes from 13 to **15 rules**; and the CLI wins `--censo`, `--censar` and `--sin-v2`.
>
> **The switch V2 (C12), implemented and measured: saves 46,3 % of the suite** (70 693 → **37 947 ms** on the 53 outputs) **without changing a notice** —the 8 remain exactly the same eight of the two previous reports, and I9 and P9 neither do they add any— **and go up `ok_parcial` of 8 to 13**, that's right: **turning off a rule reduces coverage, does not approve**. Recommendation with your number: **V2 on the regression suite** (33 more about 53 files are irrelevant in IC) and **switched off by default** in a "verify this conversion" on a long video, where `-count_frames` decodes the entire file.
>
> *(**Mandatory saving when reading these milliseconds:** V1 measured the same suite on the same files in **46 332 ms** and this batch da **70 693 ms**, with two more agents working. **The absolute figures of the two sessions are not comparable; the relative ones within each, yes.** V1 myself V2 as the 36 % from the suite and here comes the 46,3 %: **the conclusion is reinforced in the same direction** —the more loaded the machine is, the more it punishes the rule that decodes the entire video—but the absolute number cannot be quoted only.)*

> ### A fault of the own verifier, reproduced and corrected — MEASURED (`bench/contrato-quinto-punto.md` §8)
>
> **It's the observation that `verificador-ghostscript.md` §5.9 he didn't get to play 20 attempts**, and was not in any order: he went out alone, twice, while he was messing with something else.
>
> | Probe route `_gs_texto` | Empty | n | Rate | Different values | Median |
> |---|---:|---:|---:|---|---:|
> | **pipe** (`-sOutputFile=-` + `capture_output`) | **6** | 430 | **1,40 %** | `[0, 105/107]` | 294,2 ms |
> | **temporary file** | **0** | 430 | **0,00 %** | `[105]` | 286,7 ms |
>
> **It wasn't Ghostscript. It was the pipe catch.** Counting an intermediate batch that was overwritten when re-executing the script, **18 vacuums 680 compared with 0 of 680**, with a rate that reached the **4,80 %**. Never returned partial text: **or the 105 characters or zero**. **And there's a second silent defect of the same route:** by pipe the count is **107** characters and by file **105** — end-of-line translation of text mode adds two.
>
> **Why it matters: `_gs_texto` hang P2 (severity `fallo`), P5, P6 and P9.** A 4,8 % converts «PDF retains the text» into a random failure, and **P2 comparison `sha256`**, so that one ±2 it's not cosmetic. **Corrected: the probe writes to temporary file and deletes it in `finally`, at the same cost.**
>
> **The method lesson comes for the third time, with a novelty:** *probe is not the truth, it is another measure with its own defects* —as `magick` back `2.7431e+303` for "without alpha" or `SSIM = 0` for identical images—. **This time the defect was of the own verifier.**

### What's next

Of the seven of the `verificador-fidelidad.md` §7, those who touch this gap. **Four closed 21/08 at 09:40** (`bench/verificador-ghostscript.md` §7):

- ~~**`min(alfa)` of compressed TIFF and GIF** (estimate: 120-180 lines) and **PNG interwoven** (~40).~~ **CERRADOS.** Real stuff: **438 lines** for TIFF+GIF+LZW and **144** for Adam7 — **×2,9 and ×3,6 on the estimate**, and the whole difference is what you don't see from the outside (the predictor, the planar, the 16 bits, the correct sweep of GIF blocks and shortcuts without which coverage did not compensate). **AVIF/HEIF remains out of discussion by decision, not because of lack of work.**
- ~~**The rules V2 and V5**, that report calls cheap.~~ **IMPLEMENTED, AND V2 it wasn't cheap:** cost **36 % of the fidelity suite** (see above **5 of 5** in manufactured failures, including the exception of “required to change the fps».
- **The VP8L decoder scale badly**: a WebP without loss 1920×1080 *with* alfa would cost the order 2,3 today the shortcut of `alpha_is_used` and the early court makes it theoretical.
- ~~**OCR with Ghostscript's Embeded Tesseract.**~~ **EJERCITADO — see §5.**
- **The 7 cases `no_evaluable` of `referencia.json`**: **5 of 7 CERRADOS** the 21/08 inside the container `filex-convertx`, that brings 6 of the 7 missing engines in Windows (`bench/aristas-nominales.md` §8). **Two remain open, and they are the same two binary that is not in any image raised: `qpdf` (Linearized PDF/Credit, `rc=127`) and `tesseract`** (the OCR is covered by the Ghostscript pathway, §5). **The actual integration cost is two engines, not seven.**
- **A new gap, and it's not pixels:** an entrance **poisoned in place** during conversion produces an internally coherent and `returncode 0`, and **the four points of the contract give it for good** (`bench/mcp-cabos-sueltos.md` §5.6). The defense is not a fifth point: it is **make the hash of the entrance in the staging and never look again at the original**.

**And what opens the reports of 21/08 at 09:40 — four of them 14:00:**

- ~~**Implement the fifth point** and the **rasterized text fidelity rule**.~~ **TWO** (`bench/contrato-quinto-punto.md`): point 5 costs **+11,0 % contract with R18** and **0 false positives**; I9 discrimination **6/6** and its real cost is **32–59 ms to 400×200 and 2 454 ms to 1920×960**, no 26 ms. **Both of you, up.**
- ~~**V2 needs your own switch.**~~ **CLOSED:** `--sin-v2`, **−46,3 % of the suite, 0 notices changed**, `ok_parcial` of 8 to 13.
- ~~**Validate `P9`.**~~ **CLOSED, AND REFUTED — see the block §5.** Memorandum substitute: **the agreement between two OCR passes with different languages, 16/16 without error**.
- ~~**Add `ocr: true` to the `pedido`.**~~ **IMPLEMENTADO.** With `ocr: true`, **P5 invests the demand** (output MUST bring layer of text: if not, `P5 fallo`) and **P9 rises from `aviso` to `fallo`**. The consequence goes beyond the verifier: **the orchestrator has to propagate INTENTION, not only the parameters of the engine.** A `pedido` that only takes `{destino: "pdf"}` for repair by OCR **it's an incomplete order**, and now it's noted. *Point 4 the contract is worth what the order is worth.*
- ~~**A `txtwrite` that returned 0 characters once**, not reproduced in 20 attempts.~~ **REPRODUCED, LOCALIZED AND CORREGED — see above.** It was the pipe, not Ghostscript.
- **Extend the Verifier Signature Vocabulary.** Today they are **24 names**, and that makes the point 1 of the contract is evaluated **alone in the 12 % of destinations** of a sample of 498 edges (`bench/aristas-nominales.md` §11.3). **Confirmed with two new cases:** the probe classifies a `.html` and a `.svg` **as CSV**, and with HTML **the contract is by chance** with a `[p3 D2 fallo] numero de campos no constante` has nothing to do with it (`contrato-quinto-punto.md` §3.1). And from the outside: **when the vocabulary does not cover the destination, "living edge" is not a measurement, it is a supposition** — control with `magick identify` and `ffprobe` as third parties **removed 4 of 32 recovery** (`invocacion-aristas.md` §7.3). If FileX declares 500 output formats, you have to be able to verify 500 signatures — **or declare less**.
- **`D3/D6/D7`** (accurate content of data fields) remain unimplemented.
- **Rasterized parameters and the formula of similarity I1** in `bench/fidelidad-caminos.md`, without which 99,0 % you can't close (§2). **Still not refuted, not refuted.**

**And what opens up is past (21/08, 14:00) — `bench/contrato-quinto-punto.md` §10:**

- **The discovered member of the family:** audio with a silenced channel to a destination **with loss**. Non-measure proposal: channel energy `ffmpeg -af astats`.
- **PSNR Hard Floor for V8.** A whole black video comes out with **5,39 dB** and severity `aviso`. I7 it already has a floor 20 dB for the same reason.
- **Validate the substitute `P9`** —the inter-language agreement— **outside Ghostscript** and about vocabulary that an English recognizer does not share **16 pairs and one single motor**, and two languages of the same engine could agree on their own error.
- **Decide if `P9` withdrawn or replaced.** Today it's still in the code, marked **unreliable**.
- **I9 only covers PNG**, and does not cover intertised PNG or PDF destinations.
- **The crossing point “in process / `magick`»** is measured in three sizes (0,08 / 0,32 / 1,84 Mpx). **The fine curve and the exact threshold, without measuring.**
- **Point 5 does not cover subdirectories:** `censar_dir` is not recursive, so an engine that creates a directory and writes inside counts as **a** new entry. No case of the corpus does; **declared**.
- **The gold standard has no multi-ficher output**, so the «0 false positives” of the point 5 supported in the four cases manufactured. **Wide it with a HLS output and a sequence `%d`** I'd close the gap.
- **The discrepancy of line counting** (3 859 published compared with ~3 530 implied).

### Available base — MEASURED

`bench/salidas-referencia/referencia.json`: **46 rules of regression**, 53 characterized outputs, 39 reproducible orders and **17 losses catalogued** that distinguish *unavoidable loss* of *engine failure*. It's the gold standard against which to verify.

---

## 2 · Graph with cost per glass — **the multi-step, REFUTED**; survive the selection at cost

### Measured results

- **0 of 7 orchestrators implement road search.** Barrido de `dijkstra|shortest.?path|conversion.?graph|multi.?hop|find.?path` about the seven trees: zero real coincidences.
- **152 584 → 447 398 pairs** up to 3 steps: **2,93×** with the same engines. Calculated on the actual tables of the 20 adapters. **The number is correct and reproducible** (recalculate: 152 478 → 446 006, deviation −0,3 %), **but it is declared achievability, not installed capacity or fidelity** — see below.
- ~~`epub→png`, `docx→webp` and `tex→docx` are **impossible today** and they come out in 2 steps.~~ **REFUTED when executed:** of the three, alone `docx→webp` is achievable in this machine.
- The only indication that the need exists is resolved **hand in hand in a adapter**: `transmute/backend/converters/libreoffice_convert.py:333` — *"Image output via PDF intermediary"*.
- **ConvertX chooses the engine wrong**: in `png→jpg` wins FFmpeg having vips, ImageMagick and GraphicsMagick available, by a `break` that only breaks the inner loop (`main.ts:213-229`).

### What was PENDING, now MEASURED — and detracts the number

This document read: *«what fraction of the 447 398 paths produces an acceptable output. Never measured»*, and suspected, without data, that **the number is over**. **The suspicion was correct and now it is measured.** `bench/fidelidad-caminos.md` executed **69 real roads** (47 multi-salto, 22 of a step as control) and classified each output against the rules of regression and the 17 gold standard losses:

| Category | Multi-salt (n=47) | 1 jumping (n=22) |
|---|---:|---:|
| Complete | 10,6 % | 50,0 % |
| Unavoidable loss | 21,3 % | 4,5 % |
| DEGRADED | 38,3 % | 22,7 % |
| **DESTROYED** | **17,0 %** | 9,1 % |
| FAILURE | 12,8 % | 13,6 % |

> **Acceptable (full + inevitable loss): 31,9 % in multi-high jumping 54,5 % of a leap.** Almost one in three multi-high paths destroys the content or produces nothing.
>
> *(The sample is deliberately biased towards family crossings and rasterizations — describes the fault, does not estimate a population average. The bias is declared in `bench/fidelidad-caminos.md` §2.)*

**And the 2,93× undo in four steps, all of the media:**

1. **With the really installed engines here it falls to 1,93×** (138 501 → 266 927 pairs). A third of the multiplier evaporates before converting anything: interesting intermediate steps gave them Pandoc, caliber, native LibreOffice, vips and inkscape, which are not.
2. **Of the 128 426 new pairs, only 610 (0,48 %) are plausible** — that is, with both ends in the catalog of formats that a real product declares to order and with a couple of families that means something. **The honest gain is +32,7 %, no +193 %.** The 59 % of the “ordered” pairs that the graph wins are things like `docx→mp3` and `imagen→srt`.
3. **820 of the 1 599 pairs «ordered» (51 %) have PDF as the only possible intermediate.** The multi-step of this machine is, almost whole, *«pass it for PDF»* — the case `transmute/backend/converters/libreoffice_convert.py:333` solved by hand years ago.
4. **`epub→png`, `epub→docx` and `tex→docx` cannot be executed.** Gotenberg declares `.epub` but **LibreOffice doesn't matter** (HTTP 500 with three different EPUBs), and `tex→docx` it is unreachable without Pandoc or XeLaTeX. They were the star examples of thesis.
   > **FIXED on 21/08 — MEASURED (`bench/aristas-nominales.md` §8.1).** **`epub→pdf` It is NOT a nominal edge of the graph: it is a nominal edge *of a motor*.** The fault is **LibreOffice**, no from Gotenberg: it reproduces with another build, in another operating system, invoking `soffice --headless --convert-to pdf` directly (**`rc=1`, no output**). LibreOffice **export** EPUB and not **it matters**. **And Calibre makes it good**: `ebook-convert entrada.epub c_epub.pdf` → **`rc=0`, PDF of 26 817 B, 565 recovered characters, sentinel `FILEXSENTINELA7743` and the table `AX-1` present**, 7 045 ms. ConvertX **has** Calibre Adapter (`calibre.ts`, 26 inputs / 20 outputs).
   >
   > **What fails is not the graph: it is the engine selection** — the known bug `ConvertX/src/converters/main.ts:213-229`. **Strengthen the reformulation of this §2** («what is held is the correct selection with explicit cost») and **compels the acceptance criterion of the milestone to be reviewed 1** of `PLAN-ORQUESTADOR.md` §7, that was rewritten giving these two examples for the dead. The other two follow as they were: `tex→docx` still without Pandoc or XeLaTeX on Windows.

**The most uncomfortable detail:** the stratum that best scores — document→image, 7 of 8 acceptable— **approves only because fate is an image and losing the text is "inevitable" by definition**. `xlsx → pdf → png` is a formal approval and a spreadsheet that can no longer be added. **The multi-step works best right where the least serves.**

### Honest reformulation, now reinforced

Our own evidence strikes the original thesis from the other side: **ConvertX now "alcance" conversions that deliver false**. If the sector fails to produce what it already declares, expanding the scope strikes the wrong problem.

**What is held from the graph is the correct selection with explicit cost** — that fixes by construction the dispatch bug of ConvertX, and that it is charged **in the first step**. The 17 catalogued losses of `referencia.json`, with its distinction *inevitable / motor failure*, **are literally the weight board** of the cost function (`bench/fidelidad-caminos.md` §5).

> **The multi-step was “the tip”. Now we know that the tip is small (610 pairs) and risky (31,9 % of success).** It deserves to exist in the engine — it costs little, and with it come the **repair edges by OCR**, that recover the 99,0 % of the text of a PDF already rastered—but **not as a holder**. It is a consequence of having well modeled the cost, not thesis.

### The nominal edge rate, CLOSED with its number — `bench/aristas-nominales.md` (21/08/2026)

This document read: *«to sound all the measurements that would close the gap at all»*. **It didn't take to sound all of them, and that's the methodological result:** the edges are quadratic (`entradas × salidas`) and the **semi-edge** they're linear (`entradas + salidas`). The census of the **1 104 semi-edge** fits **9 min 35 s** and decide on its own 45 % the rest is estimated with a stratified random sample of the population **498 executed and verified edges** (more 100 of the PDF stratum).

> ### **The 50,5 % of the declared edges that have been able to verify.**
> **IC 95 % [48,2 % – 53,0 %]**, on the **62 487 edges (45,1 % of the population)** with execution verdict. **MEASURED.**

| | Edges | % of the 138 501 | How you know |
|---|---:|---:|---|
| **Refuted by execution of a semi-edge** | **22 235** | **16,05 %** | **Census**, no show: 1 104 probes |
| With the two living semi-edges → sampled | 40 252 | 29,06 % | n=498; **23,1 %** nominal [19,6–27,0] |
| Indetermined (the source could not be manufactured) | 75 874 | 54,78 % | **Without verdict; it is declared, it is not filled** |
| Ghostscript / Gotenberg (treated separately) | 140 | 0,10 % | |

About the population **whole**, with the supposed written on each stage: **lower 22,8 %** (the undetermined are all real) · **central 48,6 %** (behave like the verified ones of their own motor) · top 77,5 %.

**The 50,5 % is explicitly an INFERIOR COTA**, by three biases that their own report states: the input semiarists were tested with files **who wrote the engine itself** (the best possible case); the criterion “signature is not that of the requested format» **was only evaluated 62 of 498 edges (12 %)**; and the emptied criterion **don't detect** the outputs that write out outside of destination (§1, fifth point).

> ### And partial rebuttal, which is what prevents the figure from misleading: **rate is NOT uniform, factor 18**
>
> | Group | N (marco) | n | **Nominal** | IC 95 % |
> |---|---:|---:|---:|---|
> | `ffmpeg` · **different** family | 7 414 | 91 | **76,9 %** | [67,3 – 84,4] |
> | `ffmpeg` · same family | 8 985 | 111 | 28,8 % | [21,2 – 37,9] |
> | `imagemagick` · different family | 4 760 | 59 | 5,1 % | [1,7 – 13,9] |
> | `imagemagick` · **same** family | 19 093 | 237 | **4,2 %** | [2,3 – 7,6] |
>
> **It's not that FFmpeg is worse: it's that your Cartesian product crosses modalities and that of ImageMagick is not.** Declaring `473 × 202` is to declare that one can convert `.aptx` in a `.gif`.
>
> ### **And the priority stratum —PDF as an intermediate — goes to the 3,0 %** [1,0 – 8,5], on 100 edges
>
> `bench/fidelidad-caminos.md` §1.3 measured that **820 of the 1 599 pairs «ordered» (51 %) have PDF as the only possible intermediate**: if an edge to PDF were nominal, half the thesis would fall. **They're not.** Categories of stratum: ÍNTEGRO 85 · DEGRADED 12 · DESTROYED 1 · FAILURE 2.
>
> **The edges that the multi-step really uses exist. That’s it `fidelidad-caminos.md`, he doesn't contradict:** the «pasalo por PDF» that the report called *«a special case solved by hand years ago»* it's also **the only piece of the graph whose edges are held when they are executed**. **The two facts — the 50,5 % global and 3,0 % useful stratum—you have to quote them together or the number lies.**

**The 12 DEGRADED PDF stratum are 11 times the same rule:** `P7 · 1 px → 1 pt: página absurda (1920 × 1080 pt = 677 × 381 mm)`, in `png→pdf`, `jpeg→pdf`, `gif87→pdf`, `group4→pdf`… **`imagen → pdf` of ImageMagick exists and works; what is wrong is that no one declares density.** It's not a weird case **the default behavior of all that family of edges.**

**And there's a finding that changes the graph unit, with four independent measures:**

| Measured | The same edge is… |
|---|---|
| `epub→pdf` | **real with Calibre** (26 817 B, sentinel and board intact) and **nominal with LibreOffice** (`rc=1`) |
| `png→ico` | **real by FFmpeg** (has special case in `ffmpeg.ts:702`) and **rated by ImageMagick** (`width or height exceeds limit`, ceiling 256 px, no special case in `imagemagick.ts`) |
| `svg→png` | **real in the ImageMagick of Windows** and **nominal in the Debian** of the container (`rc=1`) |
| The 20 raw without header (`rgb`, `yuv`, `cmyk`…) | **irrecoverable with the invocation of ConvertX** (that's not happening `-size`) and **trivials with her** |

> **The minimum viable edge is not the pair of formats: it is `(origen, destino, motor, parametrización, build)`.** Any table of edges that don't carry the *build* as a dimension **he's lying on some machine**.

### How much of the 50,5 % is invocation and not capacity — CLOSED · `bench/invocacion-aristas.md` (21/08/2026, 14:00)

This document noted as *«the question you decide if FileX can promise more edges than ConvertX with the same engines»*. **He measured himself reinventing, one by one, the 34 + 37 dead semi-edges and 118 edges of the sample — a census of the failures, not a new sample — with a policy of invocation (`P2-INV`) declared BEFORE I measure, and with the same judge.**

> ### **The 18,8 % of the 50,5 % is invocation, not capacity.** IC 95 % [16,8 – 21,3]. **MEASURED.** With the **same engines, the same build and the same corpus**, the lower nominal rate **50,5 % to 41,0 %**: **5 930 edges of the 31 533** that they declared nonexistent do exist, and what failed was the order.

| Category | What does it mean | Edges | % of the 50,5 % |
|---|---|---:|---:|
| **1 · Recoverable with flag** | the Arista exists and ConvertX calls it wrong. **Automatic win** | **3 226** | **10,2 %** |
| **2 · Recoverable with a user parameter** | exists, but the data **it's not in the file**. It's not automatic | **2 704** | 8,6 % |
| **3 · Irrecoverable** | no compatible track, or the encoder is not compiled | **25 603** | **81,2 %** |

> **The product statement that comes out of here, with its glued binding:** **FileX can offer a 10,2 % more than ConvertX with exactly the same engines installed and without asking the user anything** (+3 226), and **a 18,8 % if there is a channel for metadata** (+5 930). **What you can't promise is the other 81,2 %.** Thesis of the §2 survives almost intact; what changes is that **now it has a ton, and the tot is from the product, not from the sector**.

**And what prevents inflation is as much as the figure — MEASURED:**

- **69 of the 118 nominal edges (58,5 %) are “the muxer does not admit any track that the entrance has»**: `hevc → opus`, `gif → caf`, `tta → gif`, `flac → fits`. **They're meaningless statements, not miswritten orders.** No invocation fixes to convert `.aptx` in a `.gif`, 'Cause there's nothing to convert.
- **19 of the 33 dead FFmpeg output semiarists are non-compiled encoders** (`ac4`, `dts`, `gsm`, `speex`, `vc1`…). **That's build, not invocation** — and confirms that the viable minimum edge needs the `build` as a dimension.
- The negative rule that makes the measure honest: **if the muxer only admits a type of track that the entrance does not have, the edge is irrecoverable and NO is manufactured the missing track.**

**Where it recovers, and the gradient invests — MEASURED:**

| | Dead | **Revival** | |
|---|---:|---:|---:|
| Semiarists of **input** | 34 | **22** | **64,7 %** |
| Semiarists of **output** | 37 | **8** | 21,6 % |
| Edges that returns to the framework | | **4 627** | census, without sample error |

**Read bad is a problem of invocation; writing what the binary does not know how to encode is a build problem.** And in the residue of 118, **where ConvertX failed little invocation failure** (ImageMagick same family: 80,0 % recoverable) **and where I failed a lot of capacity failure** (FFmpeg crossing families: 17,1 %). **It's exactly the order opposite the nominal rate.**

**What yields most, in order:**

1. **`-frames:v 1 -update 1` is the flag with the best cost/benefit ratio of the project: recovers 13 of the 27 edges of residue.** The «`Error opening output files: Invalid argument`» that appeared 69 I've had a few times **two distinct causes** that the previous instrumentation did not separate: it is almost always incompatibility of modality (irrecoverable), but in **13 cases** is that **destination is a unique image and the input has several frames**. Two flags fix it.
2. **17 of the 20 raw formats without header revive** — but it's necessary **four** external data, not one: geometry, **depth**, channels and intertwined. *(See the pitfall 23 of `CLAUDE.md`: releer with `-depth 8` delivery correct geometry and rubbish pixels.)* `ftxt` does not revive (RMSE 0,652 against the original), `map` requires a separate palette file and `bgro` **with a coat `0xC0000005`** because the writer emits 6 bytes per pixel for a format of 4 channels. **`bayer`/`bayera` are counted as recovered but their recovery is SUPPPORT, not demonstrated** (≈366 edges, 0,2 points).
3. **`imagen → pdf` with `-density`: the 6 of 6 degradations P7 they disappear.** *(Accounting Notice: This **no** enters the 18,8 %, because a degradation is not a nominal edge — they already counted as real. Here it is measured **quality, not quantity**.)* ConvertX delivers a page **677,3 × 381,0 mm**; with `-density 150` returns 325,1 × 182,9 (even a A3 and a half); **the variant to be implemented is the one that calculates the density so that the image fits on the target page: 210,0 × 118,1 mm, A4 exact, 7 of 7 Complete.**
4. **The roof of the 256 px of ICO format:** `-resize 256x256> -define icon:auto-resize=…` recovers 7 edges. **ConvertX already has the special case in `ffmpeg.ts:702` and he doesn't have it in `imagemagick.ts`.**

**Three self-criticisms of the report itself that change a recommendation each:**

- **The self-consistency of a probe requires the writer and the reader to be the same engine.** `ffmpeg -i x m.rgb` use the muxer `rawvideo`, that **ignores the extension and blows the `pix_fmt` of the entrance**: the file called `m.rgb` does not contain RGB. **If FileX scans the map of capabilities when booting, it has to pair them.**
- **To force the codec by default of the muxer is PEOR that does not force anything** with `image2` (writes a JPEG inside a `.ppm`). *«Sondear in execution, not deducing» is still correct, but **a value that the engine declares “by default” is not a capacity: it is a default value**, and the engine can have better logic than he.*
- **Positive antifalse control eliminated 4 of 32 recovery** (`ogg → im24` and `wtv → im1` wrote **Sun Raster**; `tta → h265.mp4` I was delivering a MP4 **without a single video track**). **Without that control the figure would have gone 19,8 % instead of 18,8 %.**

### The Ghostscript and Gotenberg census — CLOSED, and coincides with the PDF stratum on an independent path

**MEASURED** (`bench/invocacion-aristas.md` §8). They're the **0,10 %** of the population and **all** the documentary surface of the graph:

| Engine | Edges | Assessed | **Nominal** | Rate |
|---|---:|---:|---:|---:|
| **Ghostscript** | 9 | **9 (complete census)** | **0** | **0,0 %** |
| **gotenberg-chromium** | 25 | **25 (complete census)** | **0** | **0,0 %** |
| gotenberg-lo | 102 | 30 | **2** | 6,7 % |
| **Total** | **136** | 64 | **2** | **3,1 %** [0,9 – 10,7] |

> **The documentary surface is the most solid one that has been measured in this project: 3,1 % face to face 23,1 % of the general framework and 50,5 % and it matches the 3,0 % of the PDF stratum on a completely different path, with other engines and other protocol.** Two independent measures that give the same. **If FileX has to choose where to promise, it's here.**

The two nominal ones are `epub → pdf` and `dbf → pdf`, both with **HTTP 500 of LibreOffice**. **`epub → pdf` reproduces for the third time and for a third path** —flaws with LibreOffice inside ConvertX (`rc=1`), fault via Gotenberg (HTTP) 500) and **works with Calibre**—: it's not a nominal edge of the graph, **is a nominal edge of an engine**. **And the bias must be said in whole: 72 of the 102 LibreOffice extensions could not materialize** —are the inherited proprietary formats that LibreOffice reads and does not write—so **that's it 3,1 % is also a lower height.**

### `qpdf` and `tesseract` stop being a slope — MEASURED (`bench/invocacion-aristas.md` §9)

**Eight Dockerfile lines, 28,1 s of construction and +50 MB (+0,9 %) on the image of ConvertX.** `qpdf 12.4.0` resolves **7 of 7 operations** (`--linearize`, `--encrypt`, `--decrypt`, `--check`, `--json`, `--split-pages`, fusion), all `rc=0` in 117–1 068 ms. `Tesseract 5.5.0` + Leptonica 1.86.0, **with `spa` included** via `tesseract-ocr-spa`: **that solves the note `CLAUDE.md` §2 on distribution 2–4 MB `tessdata` by language by hand**, at least for the container track.

> **The cost of real integration of 7 cases `no_evaluable` of `referencia.json` is measured: two engines, 50 MB, 28 seconds. It is not an argument against adding them: it is an argument in favor.**

**And a contrast that deserves to be written, because it is material for the heuristic degradation (B7):**

| Document | native dpi | Tesseract 5.5.0 **external** | gs `-sDEVICE=ocr` (Tesseract **embezzled**) |
|---|---:|---:|---:|
| `patologico_escaneado` | 200 | **0,00 %** | **0,0 %** |
| `escaneado_d1` | 150 | **0,00 %** | **0,0 %** |
| `escaneado_d2` | 100 | **32,10 %** *(0,00 % to 150 dpi)* | **0,0 %** |
| `escaneado_d3` | 100 | **100,00 % — returns 0 bytes** | **165,8 % — hallucinating** |
| `escaneado_d4` | 200 | 51,15 % *(82,89 % to 150 dpi)* | — |

> **The external Tesseract fails `d3` returning a file 0 bytes; the intoxicated Ghostscript fails in the same document ALUCINAND 165,8 %. Same nominal motor, two opposite modes of failure according to the wrapper** — the difference has to be in the preprocessing that each one applies. **A motor that returns 0 bytes and another that returns more text than the reference are the same signal of failure seen from two sides** to isolate the cause.
>
> **AND `escaneado_d2` refutes the dpi rule for Tesseract, with n=1: 0,00 % to 150 dpi versus 32,10 % to its 100 natives.** This motor **overshowing is not tolerable: it is mandatory**. It's convergent evidence, from outside the four neuronal engines, that **the dpi rule is by motor** (§5). *(In `d4`, instead, the native will be in his best interest: 51,15 % compared with 82,89 %. **Not even inside a motor there is a single factor**, but the engine cast is much greater than within one.)* **51,15 % leave Tesseract the worst of the five engines on `d4`**, with a decisive advantage: **VRAM 0 and it goes in the same container as the rest.**

### What's next

- **If those conversions are really asked.** The SnapOtter catalog is a proxy demand, not demand measured. *(A nominal edge in a format that nobody asks for is nothing; one in `png→ico`, yes.)*
- **The 54,78 % indeterminate.** Demands a corpus de los des 445 formats **no local motor writes** — by definition, they cannot be manufactured here. The realistic way is the FATE corpus of FFmpeg (~1 GB) or sample banks of each format. **It's the only thing that makes the central stage (48,6 %) in a measured number.** **And it's gotten a little worse: reviving semi-edges of entry, 2 868 edges pass from "dead" to "no verdict"»** — are counted as nominal in the conservative and **could be additional recoveries**.
- ~~**How much of that 50,5 % recovers with a better invocation.**~~ **CLOSE: the 18,8 %** [16,8–21,3], of the **10,2 % it's automatic gain**. See above.
- ~~**The 140 Ghostscript and Gotenberg** without sampling.~~ **CERRADAS: 3,1 % nominal** [0,9–10,7], with full Ghostscript census (9/9 and Gotenberg/Chromium (25/25 see above.
- **The depth of third-party crudes.** All measured are files that ImageMagick himself wrote to **16 bits**. A `.rgb` of 8 bits of other origin **I'd give garbage with the same flag**, and you don't know how many people have it 8 bits. **That makes the category 2 more expensive than it looks: FileX does not need a "data", it needs four, and it is those of the real file.**
- **The 4 semi-edges of output who resisted the sweep** (`amv`, `gxf`, `mlp`, `thd`) and the **11 edges of residue with `received no packets`**. Two attempts spent on each.
- **`bayer` and `bayera`** have no ideal reference for a CFA mosaic: its recovery is **as at**.
- **If these edges are asked.** The usual thing is still open: 27 recovered from the residue, **family members `ico` are the only ones that a real product serves every day**.
- **Cost in time of `P2-INV` compared with the invocation of ConvertX.** Sound the muxer and the encoder adds **two process releases by edge**, but, you know, I'm a good one **non-quantified**.

### And a note on the 99,0 % of the repair edges — **NO REPRODUCED**, not refuted

This document quotes below that the repair edges by OCR **«they recover the 99,0 % of the text of a PDF already rasterized»** (`bench/fidelidad-caminos.md`, road I1). Reexecuted 21/08 (`bench/verificador-ghostscript.md` §5.7): **94,7 %** with standardized spaces **97,1 %** ignoring them, with `eng`; 94,7 % and 96,2 % with `spa`. **He doesn't get to the 99,0 % with none of the three readings.**

**It is not declared refuted, it is declared NOT REPRODUCED**, and for a specific reason: that report **does not publish the ppps of its rasterized, nor the language of OCR, nor its similarity formula**. What does remain **MEASURED** is that the correct order of magnitude is **94-97 %**, and that **most of the loss are spaces, not letters** (`Col A` → `ColA`, `FileX` → `Filex`) — which, if confirmed, makes the number *best* to recover content and *worse* to play machetation.

---

## 3 · Multi-modal MCP on one server — real, much narrower

### It was degraded twice during the investigation

**First:** I said no large converter exposes MCP. **False.** Stirling-PDF (89,9k ¢) has a full MCP server on `app/proprietary/`, with autodiscovered catalog, executor, API key authentication and security configuration. **It's behind a payment subscription** — MEASURED Reading `LICENSE` and his tree.

**Second:** asa pattern is not a FileX find. **docling-mcp already implements it well**, with annotations `readOnlyHint`/`destructiveHint` right and memory release.

### What I do survive — MEASURED

**The servers do not coexist.** `markitdown-mcp` requests `mcp~=1.8.0` and `docling-mcp` requests `mcp>=2.0.0`; negotiate versions other than the protocol (2024-11-05 compared with 2025-11-25). **We had to give each one a virtual environment.**

> **Meantime (`bench/sdk-mcp-capacidades.md` §5.1):** there are **three** you were protocol, not two — `mcp 2.0.0` negotiations **2026-07-28**. And incompatibility **it's asymmetrical**: a server on 2.0.0 talk to customers 1.8.1 and 1.29.0 no problem; **a server 1.8.x dies before a client 2.0.0** (process drop, no protocol error). Venv isolation remains necessary for third party servers; **for FileX server the restriction is `mcp>=2.0.0`.**

Whoever wants to cover documents, video, audio and images ends with **four incompatible servers**, and the three multimedia have 84, 26 and 18 stars.

**The gap is not "falta un MCP". It is "faltaría uno que cover all the modalities at once".**

### Support figures — MEAs

- **85 259 tokens compared with 36** for the same PDF 60 pages: **~2 400×**. The dump's on the 42,6 % from a window 200 K.
- **19 tools = 5 280 fixed-ground tokens**; limiting the group `conversion`, 880 tokens and 3 tools (−83 %).
- Small document **the asa loses** (32 compared with 56 tokens): has fixed cost.

### The PENDING — and is not a minor

**All measurements come from MCP documentaries, where the output is text. The binary case has not been tested.**

- ~~**What returns a MCP after converting a video.**~~ **RESOLVED (20/08/2026).** The three precedents were executed **32-72 tokens regardless of size** (15,5 MB → 32 tokens). But `image-worker-mcp` **yes returns the entire image**, as base64 inside a `TextContent` — a pattern that the FileX rule did not cover. See `RESULTADOS-MCP.md` §3.
- ~~**If 27 tools saturate the choice of model.** **Still pending.**~~ **RESOLVED on 21/08/2026 with 540 executions — and AGAINST the hypothesis.** See the next block.
- ~~**If an image can be returned as a content.**~~ **RESULT: There is no threshold worthwhile.** A **0,93 tokens by byte**, the profitability point is in 1-2 KB. A miniature of 10 KB costs 132× your route. FileX tool signature doesn't change.
  - **PREcision (`bench/mcp-cabos-sueltos.md` §1.3):** the 0,93 tok/B are the cost of **base64 inside text**. A `ImageContent` **native** through the real customer costs **by pixel, not by byte**: **2.814 tokens measured** for `tipico.png` (42.855 B, 1920×1080), compared with the ~39.855 the base64 undercover and the **32-72 of the asa**. **The conclusion does not change, it reinforces:** the `ImageContent` native ×14 cheaper than the antipatron and still **×39 to ×88 more expensive than returning the route**.

### Saturation of the catalogue, MEASURED — `bench/saturacion-herramientas.md` (21/08/2026, 02:49)

**540 independent executions** (Haiku 4.5 ×10 reps and Sonnet 4.5 ×5 res, about 12 tasks and 3 catalogues), with `claude -p` in the new process, `--tools ""` and a probe MCP server serving the actual catalogs without running FFmpeg.

| | **A · 27 tools.** (7.886 tok) | **C · 14 tools.** (4.749 tok) | **B · 8 tools.** (2.306 tok) |
|---|---:|---:|---:|
| Haiku — permissive success | **100 %** | 100 % | **85 %** |
| Haiku — pitfall choice | **0 %** | 0 % | **15 %** |
| Sonnet — permissive success | **98 %** | 93 % | **77 %** |
| Sonnet — choice pitfall | **2 %** | 7 % | **17 %** |

> **MEASURED: the catalogue of 27 he didn't choose worse than the one he chose 8. He chose better**, with p < 0,001 in the two models (exact bilateral firmher). The control stratum was successful **100 %** in the three catalogues and the two models.
>
> **And redundancy also not degraded.** The clean contrast A (27) vs **C (14 = Unless 13 subsumed, same author and same style)** does not show any difference once the only task whose correction key was a disputed judgment of the author himself is removed: **100 % vs 100 %** in the two models.
>
> **And the strongest structural prediction of the project failed.** The pair `set_audio_bitrate` / `set_video_audio_track_bitrate`, that `bench/mcp-refs-multimedia.md` §5.2 declared “the worst” of the catalogue, **30 of 30**.

**What changes for FileX — three things:**

1. **The goal of four tools is supported, but SOLO for cost.** The second independent argument that was sought — "a big catalog makes a choice worse»— **does not exist**. **MEASURED.**
2. **The cost is worse than it was believed: the catalogue is paid in each turn, ×2,0–2,6.** A catalogue of 7.886 tokens costs ≈23.600 tokens of entry on simple request; one of 2.306, ≈8.800. **The budget ≤1.200 tokens of the four FileX tools are actually ≈2.400–3.100 tokens on request.** That one, and not 1.200, is the number to be compared to the rest of the window (§3.6 of the report).
3. **A new risk appears, and goes in the opposite direction of intuition: a too skeleton catalog produces SILENCE FALLS.** When the catalogue does not cover what is requested, the model **do not abstain: call the most similar tool and declare success with a false data** — **15–17 % of the requests** with the catalogue 8. Verbatim example measured: «*has been created with re-codified audio in AAC, reducing bitrate from 320 original kbps*», when 96 kbps orders **not implemented** and there was no mistake.

> **That makes the reported coverage of `convert` in a security requirement, not comfort.** `list_targets` ceases to be a comfort and becomes the mechanism that allows to respond “Can I make X?” without inventing; `convert` must **explicitly fail** a combination not supported; and its description must **declare its limits**, not only their capabilities — none of the three reference servers describe what *no* it does, and that's exactly where silent failures occur.

**The collateral finding to be applied yes or yes:** **0 of 193 parameters** of the three reference catalogues `description` in his JSON Schema (§5.4). FastMCP derives the outline of the type annotations and leaves all the semantics in the prose of the docstring. For FileX, whose `convert` will have `enum` generated from the registry, **each parameter should carry your `description` in the scheme**.

**What this experiment does NOT prove, said by itself (§6.3):** nothing about it 60 or 200 tools, or on several MCP servers at the same time, or on models of other families or small premises; and with n=120 per cell **does not detect falls 2-3 points**. The temperature **it's not fixed** from the CLI: it is the most serious limitation of the instrument. **PENDING.**

See `RESULTADOS-MCP.md`.

---

## 4 · NVENC in video — real, but it only matters in lot

### The media (medians of n=9)

- **0 of 7 orchestrators use it**, not even those that already make up FFmpeg.
- **HEVC: 8,39×** (16 598 → 1 978 ms). H.264: **2,74–2,98×**. 4K: 2,67×.
- `hevc_nvenc` it costs the same thing `h264_nvenc`, while `libx265` is 3× slower than `libx264`: **that's why HEVC is where the GPU pays**.
- `av1_nvenc` **flaws with `No capable devices found`** despite appearing in `ffmpeg -encoders`: Ampere doesn't have a coder AV1.

### What He Takes — Also MEASURED

- **NVENC passes a 8–11 % of the requested bitrate** (2 214 kbps when asked 2 000), compared with the +1,3 % of x264.
- **The complete GPU pipe does not provide anything**: −13 % to +3 %, and **−34 % with climbing**.
- For a loose conversion, 16 compared with 2 s **no one's behavior changes**.

### PENDING

- **Lot performance on a real folder** — that's the only case where this decides something.

**It's real and very cheap, but it's not why someone would choose FileX.**

---

## 5 · OCR on GPU — degraded: no longer a pit · **reopened by a measuring device**

### Why he weakened

It was formulated when it seemed to require Surya, management of VRAM and dedicated steelcar. **It was solved with a parameter of a MIT library that was already installed**: Docling + RapidOCR with `backend="torch"`, reusing the existing torch. **GPU infrastructure cost: zero.**

If a configuration setting closes the gap, **it's not a defending advantage**: anyone replicates it in an afternoon.

### The MEASURED — the canonical table

**Replaces the one `bench/gpu-fase2.md` §5.** Source: **`bench/ocr-ppp-nativos.md` §3** (21/08/2026, 03:07) — CER % **a dpi native**, against a reference 79 characters, with the editing distance in characters between parentheses. 296 cells measures, **the 296 determinists** (9 repetitions, identical text 9 times).

| Motor (Real backbone)) | `patologico` (200 dpi) | `d1` (150) | `d2` (100) | `d3` (100) |
|---|---:|---:|---:|---:|
| **PaddleOCR** (PP-OCRv6 **medium**, `es`) | 0,0 % (0) | 0,0 % (0) | 0,0 % (0) | **2,5 % (2)** |
| **Docling + RapidOCR `backend="torch"`** (PP-OCRv6 **small**) | 0,0 % (0) | 0,0 % (0) | 0,0 % (0) | 75,9 % (60) |
| **RapidOCR** isolated (PP-OCRv5 **mobile**, ONNX) | 1,3 % (1) | 0,0 % (0) | 0,0 % (0) | 77,2 % (61) |
| **EasyOCR** (CRAFT + `latin_g2`) | 0,0 % (0) | 0,0 % (0) | **43,0 % (34)** | 54,4 % (43) |

**Rasterize native dpi and extract the embedded image without rasterization give the same CER in the 16 cells — MEASURED.** Extraing does not buy precision: it is chosen because it is cheaper (221 ms compared with 465 ms in the pathological) and because **it's not up to the head of the head of the house to declare the truth**.

Acceleration and phase VRAM 2 they're still worth it, **but the VRAM budget is not**: see the notice at the end of this section.

| Engine | GPU acceleration (phase 2) | VRAM (phase 2, to 200 dpi) |
|---|---:|---:|
| RapidOCR `backend=torch` | 3,5–4,2× | +1 344 MiB |
| PaddleOCR | 8,9–11,7× | +1 486 MiB |
| EasyOCR | 12,4–17,0× | +2 079 MiB |

Two nuances that shrink him more:

- **The real gain is 3,9×** comparing the best CPU (RapidOCR), 763 (ms) against the best GPU, not the 17× a slow motor that accelerates a lot is still slow.
- ~~**In difficulty 3 the three of us fail.**~~ **FALSE — corrected 21/08/2026.**

### The correction that reopens the gap 5 — MEASURED, and not where it was expected

**What was it:** that d3 broke the three engines (57-76 % CER) and accelerated OCR *«makes the case easier, doesn't solve the difficult»*.

**What was measured** (`bench/ocrmypdf.md` §3.4, confirmed three times independently): `corpus/pdf/escaneado_d2.pdf` and `escaneado_d3.pdf` they carry a image embedded in **647×850 px on a page 465,84×612 pt = 100 native dpi**, and **the harness of the phase 2 I was rasterization 200 dpi**. For `patologico_escaneado.pdf` (200 dpi natives) that was correct; for d2 and d3 is **interpolar ×2**, which converts the JPEG q25 grain into smudging of the size of a stroke. **The published brands do not measure the engines: measure a ×2 interpolation.**

**A native dpi, PaddleOCR solves d3 with 2,5 % of CER** — two mistakes of a character on 79. The document "no one solved" was resolved.

**Why he changed:** the corpus was generated 100 dpi *intentionally*, as part of degradation (§1 of `gpu-fase2.md`), and the harness fixed 200 dpi as a constant for all documents. No one crossed both things `ctrlppp200` reproduces old marks **exactly, 4 of 4**: the measuring chain was faithful, the bias was in the choice of dpi.

#### The notice `gpu-fase2.md` we must kill it in two ways, the two MEASURED

`bench/ocr-ppp-nativos.md` §4 measures the motor artifact by motor (**artifact = CER to 200 dpi − CER to native dpi**; positive = the old figure overreacted the mistake):

| Engine | d2 (native 100) | **d3 (native 100)** | d1 (150) | pathological (200) |
|---|---:|---:|---:|---:|
| **PaddleOCR** | **0,0 pp** | **+73,4 pp** | 0,0 pp | 0,0 pp |
| **RapidOCR** | +1,3 pp | **−11,4 pp** | 0,0 pp | 0,0 pp |
| **EasyOCR** | **0,0 pp** | +5,1 pp | 0,0 pp | 0,0 pp |
| **Docling+RapidOCR torch** | 0,0 pp | **−17,7 pp** | 0,0 pp | 0,0 pp |

1. **The notice is too wide in d2.** He says that "the four columns of CER of d2 and d3 are not valid». **Measure: in d2 the device is CERO for PaddleOCR and for EasyOCR, and 1,3 points—a character—for RapidOCR. The published d2 figures were correct.** In particular, **the 43,0 % EasyOCR in d2 is a real engine failure**: it was not caused by the harness and it is still there to native dpi and with the image extracted.
2. **The notice is short when saying “the engines”: in d3 the device is from A SOLO motor.** **The 73,4 points are all from PaddleOCR.** For **RapidOCR** and stop **Docling+RapidOCR torch**, the old figure 200 dpi was **your BEST result, not the worst**: correct ppps **gets worse** 11,4 and 17,7 points. And for EasyOCR the artifact are 5,1 points on a failure 54 %, I mean, irrelevant.

> **The correct sentence is:** *d3 brands do not measure the engines' ability to a degraded document because one of them — PaddleOCR — is dominated by a ×2 the other three were a mistake that was real and still is.*
>
> And so **«a dpi natives is always better» is FALSE as a general rule — MEASURED** (`ocr-ppp-nativos.md` §0.3). Applies to PaddleOCR (+73,4 pp). For isolated RapidOCR is backwards, and **Docling+RapidOCR torch has the reverse curve**: monotonously improves over-sampling, 75,9 % to **39,2 % at its best point (175 dpi)** and 48,1 % to 300. It never solves the document. The counterpart exists, is tied up, and moves those engines **between illegible and unreadable**.

**An asymmetry between engines that are real and survive:** **RapidOCR does not resolve d3 to any resolution.** The sense is confirmed and **number corrected — MEASURED**: your best case is **65,8 % to 200 dpi**, no 53,2 %. The 53,2 % of `bench/ocrmypdf.md` including `magick -deskew 40%`, that `ocr-ppp-nativos.md` does not apply in any cell of your sweep 12 resolutions plus the two extraction pathways.

**And the explanation “is model limit, PP-OCRv5 *mobile* compared with the *medium* of Paddle” remains REFUTED PARENT — MEASURED** (`ocr-ppp-nativos.md` §6). The discrepancy between reports is **determined by inspection of the installed packages and the code that chooses the checkpoint**: `bench/ocrmypdf.md` §3.4 and correct `bench/gpu-fase2.md` §5 you're wrong — **PaddleOCR runs PP-OCRv6 medium**, no v5. But that does not save the explanation:

- **Docling + RapidOCR `backend="torch"` PP-OCRv6 *small*** —the same generation backbone as PaddleOCR— **and it doesn't solve d3 either** (75,9 % a dpi natives). There is a v6 **on the missing side**.
- *(Step by step, `ocrmypdf.md` §3.4 contains an imprecision of its own that should not spread: it says that `backend="torch"` docling falls to PP-OCRv4. Measured, no: docling 2.120.3 resolves **first by language and only after by backend**, and PP-OCRv4 only appears with `torch` **and** a language outside the PP-OCRv6, as `latin`.)*

**The limit exists and is large —2,5 % compared with 39–77 %— but it is not "v5 vs v6».** ~~The three remaining candidates, all **PENDING** of isolating: the **size** of the model, the **language of the acknowledgment** and the **language detector**.~~

### PaddleOCR asymmetry, RESUELTA — and it wasn't one of three · `bench/corpus-d4.md` §7 (21/08/2026)

**The three hypotheses are refuted one by one, MEASURED:**

| Hypothesis | Verdict | Evidence |
|---|---|---|
| **(1) The size of the model** | **REFUTED** | The **same** nominal checkpoint (PP-OCRv6 **small**) gives **3,80 %** in PaddleOCR and **75,95 %** in RapidOCR on d3: **72,2 points with the same weights.** And it's not monotonous: in RapidOCR, `tiny` (43,04) is **best** that `small` (75,95) |
| **(2) The language of the recognizer** | **PP-OCRv6** | `_get_ocr_model_names` (`paddleocr 3.7.0`, `_pipelines/ocr.py:318`) returns **the same pair of checkpoints** for any language of the v6 set. **`lang="es"` and `lang="en"` give identical output character to character** in the three documents. *The label «PP-OCRv6 medium, `es`» of the canonical table is correct but misleading: `es` he's not doing anything* |
| **(3) The language of the detector** | **VACY in v5/v6** | In PP-OCRv6 the detector is **`multi`, one**. In PP-OCRv5 the RapidOCR catalogue only brings `ch_PP-OCRv5_det_*`. The variable **only exists in v4**, and that changes a lot **without direction** (`multi` is the best in d3 and the worst in d4) |

> ### The real cause: **RapidOCR normalizes PP-OCRv6 with `mean=std=0,5` when the `inference.yml` that Baidu distributes with the model declares the statistics of ImageNet.** **MEASURED.**
>
> | | PaddleX (`~/.paddlex/…/PP-OCRv6_small_det/inference.yml`) | RapidOCR (`rapidocr/config.yaml`) |
> |---|---|---|
> | `mean` | **`[0,485, 0,456, 0,406]`** (ImageNet) | **`[0,5, 0,5, 0,5]`** |
> | `std` | **`[0,229, 0,224, 0,225]`** (ImageNet) | **`[0,5, 0,5, 0,5]`** |
> | `thresh` / `box_thresh` / `unclip_ratio` / `max_candidates` | 0,2 / 0,45 / 1,4 / 3000 | 0,3 / 0,5 / 1,6 / 1000 |
>
> **The A/B causal, same checkpoint (PP-OCRv6 small) in the five rows:**
>
> | configuration | d3 | d4c | d4 |
> |---|---:|---:|---:|
> | defect of RapidOCR | **75,95** | 29,36 | 36,91 |
> | **only** post-process of PaddleX | 75,95 | 32,21 | 36,58 |
> | **only** `mean`/`std` of ImageNet (RGB)) | **11,39** | 1,01 | 20,13 |
> | **only** `mean`/`std` of ImageNet (BGR)) | **8,86** | 1,01 | 18,79 |
> | **standardization + post-process** | **3,80** | **1,17** | **18,62** |
> | *(reference: PaddleOCR with the same v6 small)* | *3,80* | *1,01* | *19,80* |
>
> **Normalization alone is worth 64,6 CER points (75,95 → 11,39). Post-process is only worth 0,0. The two together reproduce the exact number of PaddleOCR: 3,80 %.**
>
> **And the cash count makes the argument to measure:** the RapidOCR detector with the defect finds **1 line of 3** in d3 and **8 of 12** in d4; with the standardization of PaddleX, **3 of 3 and 12 of 12**. **It's not like he reads bad: he doesn't see.**

**Four consequences, and the third one is the one that changes the plan:**

1. **The explanation of this document (“model limit, v5 *mobile* compared with the *medium*») and its partial correction `ocr-ppp-nativos.md` §6 («is not generation; perhaps size”) are left the two SUPERADAS.** It's neither generation, nor size, nor language: **is a configuration defect of RapidOCR 3.9.2 with the PP-OCRv6 family.**
2. **Docling inherits the defect.** `Docling + RapidOCR backend="torch"` —the path that the FileX plan gives for good—builds RapidOCR with the default parameters: that's why it gives 75,9 % d3. **It is correctable from the outside, without patching the package.**
3. **It is the cheapest correction measured in the project: six numbers per 72,2 CER points.** With her, **RapidOCR ONNX covers the entire corpus** — `0,00 / 0,00 / 0,00 / 3,80 / 18,62 %` on pathological, d1, d2, d3 and d4 —, **wins PaddleOCR in four of the five rows**, start **3,7 s** instead of 18,4 and **works on CPU**. *(The exception is d3, where PaddleOCR wins for **1,27 points** — a character on 79. It's not a basis for a switching rule.)*
4. **Leave a general rule, not a patch:** *when the engine and model come from different projects, it is necessary to check that the preprocessing that the engine applies is the one that declares the model configuration file.* It's the same kind of failure that `onnxruntime-gpu` falling to CPU in silence: **nothing makes mistake, it only gets worse.**

**A collateral finding that does affect what FileX uses today:** `bench/scripts/ocr_motor.py` fixed **`LangRec.CH`** — the base line of the project **spanish Reader with a Chinese Recognition**. With the fixed detector and PP-OCRv5, the Chinese recognizer costs **19,0 points in d3 and 23,7 d4** compared with the Latino (25,32 / 40,94 against 6,33 / 17,28). **MEASURED.** *(But it doesn't explain the asymmetry: inside RapidOCR, move from `ch` to `latin` move 1,3 points in d3 and the failure follows 76 %.)*

~~**PENDING:** validate the correction **outside of this corpus**.~~ **ASSESSMENT 21/08 at 14:00, and with a bad side that has to be stuck — see the next block.**

> ### Normalization, VALITA — but **just about `PP-OCRv6 small`** · `bench/ppp-y-normalizacion.md` §3 (21/08/2026, 14:00)
>
> **The mechanism, with file and line, ready to report upstream:** `rapidocr/config.yaml:143-149` fixed `Det.mean` and `Det.std` to **`0,5/0,5/0,5`** (and `thresh` 0,3 · `box_thresh` 0,5 · `max_candidates` 1 000 · `unclip_ratio` 1,6) **in one block, without conditioning `ocr_version`**; reads in `ch_ppocr_det/main.py:33-34` and `:79`, and applied to `ch_ppocr_det/utils.py:71` (`(img * scale - mean) / std`). With `scale = 1/255` the entrance is in `[-1, 1]` when the network trained waiting `[-2,1, +2,6]` with different deviations per channel. **No notice, no proof, no error.**
>
> **And the flaw is ALL family, not PP-OCRv6: the OCHO `inference.yml` that Baidu distributes — `PP-OCRv3_mobile_det` to `PP-OCRv6_medium_det`— declare ImageNet, and RapidOCR applies 0,5 what is v6 is not the fault: it is the DAY that makes.**
>
> **Validation, MEASURED 15 documents, n=9, GPU, including four gold standard rasterizations** (`bench/salidas-referencia/pdf/`, read and not touched):
>
> | effect of correction on `PP-OCRv6 small` | cells | higher magnitude |
> |---|---:|---|
> | **improvement** | **6** | `d3` **−72,15** (75,95 → 3,80) |
> | exact tie | **9** | — |
> | **gets worse** | **0** | — |
>
> **And what the order asked to look for—where EMPEORA—was sought and found:**
>
> | Case | Delta | Context |
> |---|---:|---|
> | **`PP-OCRv4 mobile` on `tipico_texto` of the gold standard** | **+42,50** (0,83 → **43,33 %**) | a document **clean**, rasterized to 150 dpi from a PDF with a text layer |
> | `PP-OCRv6 tiny` on `d3` | **+16,45** (43,04 → 59,49) | and **+13,60** in `d4c` |
> | `PP-OCRv5 mobile` | 4 of 15 worse cells (n=9), up to **+8,89** | the good number `d3` (77,22 → 54,43) it's true and **it wasn't all the story** |
>
> **Complete screening 7 detectors × 4 variants: 18 improvements, 12 and draws 12 Emerging about 42 cells.** Only `PP-OCRv6 small` comes out **3 best / 0 worse**.
>
> **Three readings, and none was expected:**
>
> 1. **Disadjustment is universal; harm is not.** The eight models declare ImageNet and receive 0,5, but **only `PP-OCRv6 small` he's sinking about it**. The obvious hypothesis —«a model trained with ImageNet breaks if you give it 0,5»— **it's fake 7 of the 8**: the robustness to normalization varies by checkpoint and **cannot be predicted from the configuration file**.
> 2. **«Correcting the unjustness is not the same as "improve the engine"».** In `PP-OCRv4 mobile` configuration *correct according to the manufacturer* gives **worse** result that the incorrect in 4 of 6 documents. **Give back to the model what your `inference.yml` states it does not guarantee anything: you have to measure it checkpoint by checkpoint.**
> 3. **The two halves are not separable or monotonous.** On `v6 medium` the **post-process only** gives `d4c` = **0,84 %**, better than complete correction (9,56) and that the flaw (14,09); on `v6 small` the post-process only **it's worth nothing** and normalization alone is worth 64,56 points. **The six-number recipe is the right one for `small` and it's not for `medium`.**
>
> **The way you should enter FileX is a POR CHECKPOINT table, not a global engine fit:** `("PP-OCRv6","small")` → the six parameters; **all the others → `None`, leave the defect**, with the reason I have been recorded in each line.
>
> **Docling: 7 of 7, four big improvements, zero regressions, time cost NULO.** The correction is passed by **`RapidOcrOptions.rapidocr_params`** —the public extension point, applied in `models/stages/ocr/rapid_ocr_model.py:445-448`— **without patching the package**: `d3` **75,95 → 5,06** (−70,89), `d4` 36,91 → 19,63, `d4c` 22,99 → 8,39, `d4f` 22,15 → 0,67, and three exact draws in 0,00 %. The median time moves between −3,2 % and +5,8 %, **inside the noise**.
>
> **A check that the patch should carry, and it's the one that needed here to know that the correction was coming:** read of the already built object (`lector.text_det.mean` / `.std`) and compare it with the order. **Without that, “I have put ImageNet” is an intention, not a fact** — the same pattern as `session.get_providers()` compared with `get_device()`.
>
> **And an honest note about harness:** the probe of the first version returned `"?"` in four sodas because I was looking for `mean`/`std` in `preprocess_op`, that **is `None` until the first call**; values live in one's own `TextDetector`. Corrected and verified.

> ### B11 changes content: it is not “add R6» — is **change checkpoints and add R6**
>
> `bench/scripts/ocr_motor.py` is shared harness and **it's not touched**: the patch remains **PROPOSED, NOT APPLICATE**. But its content is no longer the one that was written: **on the `PP-OCRv5 mobile` that the base line uses today, the standardization correction is NOT recommended** (4 of 15 worse cells). **The patch has to be: `PP-OCRv6 small` —the only checkpoint with 0 regressions—and apply R6 there.**
>
> **Measured balance of the full patch (v5 mobile by default → v6 small + R6), and we must declare it whole: 7 best, 2 equal, 2 PEOR.**
>
> | document | today | with the patch | delta |
> |---|---:|---:|---:|
> | `escaneado_d3` | 77,22 | **3,80** | **−73,42** |
> | `escaneado_d4` | 41,78 | **18,62** | **−23,16** |
> | `escaneado_d4c` | 15,60 | **1,17** | **−14,43** |
> | `tipico_texto` (gold, JPEG) | 3,33 | 0,83 | −2,50 |
> | `escaneado_d4a` | 1,51 | **7,38** | **+5,87** |
> | `escaneado_d4f` | 6,04 | 7,05 | +1,01 |
>
> **The two regressions are from the CHECKPOINT CAMBIO, not from R6**, and to be declared when applying it: **is not a free improvement in all rows.**
>
> *(And the number of `Rec.lang_type = latin` that justified the other half of the patch **not reverified** in this harness: it is quoted from `corpus-d4.md` §7.2. **In PP-OCRv6 the variable does not exist**, so it only matters if you decide to stay in PP-OCRv5.)*

**And the conclusion is not that this document anticipated.** Here it was written: *«if the preprocess rescues the difficulty 3, the conclusion will not be "add OCRmyPDF" but "add a preprocessed stage before any OCR"»*. **It's not that, and it's better:**

> **FileX should read the actual ppps of the embedded image and by default NOT oversample, or remove it without rasterizing.**

**The recommendation is supported, with a measured nuance: it is not “how much less, better”. There is optimal with plateau, and the rule needs floor besides ceiling** (`ocr-ppp-nativos.md` §9, R1):

```
ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)
ppp_ocr     = clamp(ppp_nativos, 100, ppp_nativos * 1,4)
```

- **I'm done ×1,4, and it is a cliff, not a slope — MEASURED.** PaddleOCR maintains ≤5,1 % of CER in d3 **from 75 up to 140 dpi** and **160 dpi drops at a glance 75,9 %**, your fault floor. **Between ×1,4 and ×1,6 they lose 72 CER points.** ×1,4 is the last point measured within the plateau.
- **Floor 100 dpi — MEDIO.** A 75 dpi **RapidOCR breaks in d2** (0,0 % → 44,3 %) and **EasyOCR is degraded in d1** (0,0 % → 12,7 %). Subsamping hurts **before** that overshows it.

> ### **The ceiling ×1,4 is not transferred outside the document where it was measured — REFUTED PARCIALMENTE** (`bench/corpus-d4.md` §8, 21/08/2026)
>
> The ceiling was justified with a measured plateau **on d3, a document 100 native dpi**. With `escaneado_d4` (**200 native dpi**) can be tested for the first time from another starting point — **MEASURED**:
>
> | engine | `d4` to 200 dpi (native) | `d4` to **280 dpi (= ×1,4)** | ceiling effect |
> |---|---:|---:|---|
> | PaddleOCR PP-OCRv6 medium | **19,30 %** | **36,24 %** | **+16,9 points, PEOR** |
> | RapidOCR PP-OCRv6 small **fixed** | **18,62 %** | 28,86 % | **+10,2 points, worse** |
> | RapidOCR PP-OCRv5 mobile (defecto) | 41,78 % | 41,95 % | +0,2, indifferent |
>
> **Apply the ceiling ×1,4 about an original 200 dpi gets worse at the best engine in 16,9 CER points.** The plateau was a property of the pair (document, motor), not a constant: **what you decide is not the factor on the native but the size in pixels that comes to the detector** — `d3` to ×1,4 are 907 px wide, `d4` to ×1,4 are **1 812**. They are different regimens and there is no reason for them to share multiplier. The relative ceiling was, in part,, **an artifact that the whole old corpus was 100–200 dpi**.
>
> **Proposal, and you have to read it as it is — PENDING to validate:**
>
> ```
> ppp_ocr = clamp(ppp_nativos, 100, 200)      # techo ABSOLUTO, no relativo
> ```
>
> **An absolute roof 200 does not violate any existing and relative measures ×1,4 yes:** d2 and d3 (100 natives) tolerate up to 140; `d4` (200 natives) is already degraded to 280; and the pathological, which is 200 native, it was always the best case. **The floor 100 remains unchanged: it remains the measure.**
>
> **Explicit:** **the dpi curve over `d4`** as it was done on `d3`. The points are missing between 200 and 280 and above 280. Until it's barred, `clamp(nativos, 100, 200)` is **the best supported proposal, not a measured rule**.
>
> **And there's confirmation of R1 from a completely different fifth motor** (`bench/verificador-ghostscript.md` §5.3, 60 cells): with the Ghostscript OCR, **in d3 overshow is monotonously catastrophic** —of **105,1 %** to 75 dpi up to **834,2 %** to 300, with `spa`—; **there's no cliff, there's a ramp**. In d1 and d2, instead, **the curve is flat on 0,0 % of 100 to 300 dpi**. **The cliff ×1,4/×1,6 is from PaddleOCR, not from the resolution; the floor of 75 dpi is of all.**

> ### And now the TECHO ABSOLUTE IS REFUTY. **The two versions of this rule were wrong** — `bench/ppp-y-normalizacion.md` §2 (21/08/2026, 14:00)
>
> They swept **17 dpi points** on `escaneado_d4` with seven engine configurations, plus `d3`, `d4c`, `d4f` and `patologico_escaneado`, with median n=9, GPU and device fixed. **The three candidate units fall one to one:**
>
> | candidate | what would predict | what is measured | verdict |
> |---|---|---|---|
> | **absolute dpi** (ceiling 200) | they all break up as they pass 200 dpi | `d3` it breaks **160**; `d4c`, `d4f` and `patológico` **they don't break up 400** | **REFUTED** |
> | **factor on native** (×1,4) | all break the same factor | PaddleOCR breaks in `d4` to ×1,4, in `d3` to ×1,6 and **never** in `d4c` (×1,6) nor `d4f` (×1,67) | **REFUTED** |
> | **width in pixels** | all break in the same width | `d3` it breaks **1 035 px**; `d4c` **no** it breaks **2 070 px** | **REFUTED** |
>
> #### The experiment that decides: same pixels, different page — 24 cells
>
> The JPEG embedded in the `escaneado_d4.pdf` (100 545 B, 1 294×1 716) and replaced **3 PDF of 100, 200 and 400 native dpi** with the same order of the generator of the corpus: **the same bit map, three densities declared.**
>
> | | PaddleOCR | RapidOCR v6 small + R6 |
> |---|---|---|
> | **To the same 200 dpi**, according to the page | **19,13 / 19,63 / 36,24 %** | **30,70 / 18,62 / 30,70 %** |
> | **To the same pixels** (647 / 1 294 / 1 812 / 2 588 px) | **match the hundredth, 12 exact couples** | **same as above** |
>
> **17,1 points of difference to the same number of dpi, with the same document inside.** And the input files **no** are binaryly identical between geometries —Ghostscript rasterizes each density separately, the `sha256` they differ—what the coincidence does **more** strong, not least.
>
> > **The ppps are not a document property that the OCR can use: they are a division between the pixels that are there and the size that the PDF says has the page. A rule written in dpi is written in the wrong drive.**
>
> #### The defect of the absolute ceiling, which is what fills it
>
> **((a) His roof only acts BAJANDO, and to go downhill.** With `nativos ≤ 200` the expression returns the natives and the ceiling does nothing; it only intervenes with originals of more than 200 dpi, to which **reduces**. Reduced `d4` of 200 to 100 dpi increases RapidOCR+R6 of **18,62 % to 30,70 %: +12,08 points**. **`clamp(nativos, 100, 200)` is, in practice, a rule to degrade the original good.**
>
> **((b) The evidence that motivated him is a case that the previous rule never produces.** It was measured `d4` to 280 dpi and it was concluded that the ceiling ×1,4 worsening 16,9 points `clamp(200, 100, 200×1,4) = clamp(200, 100, 280) = **200**`: **the relative rule never asks 280 dpi for that document.** Number of 36,24 % it's correct and reproduced here, **but it is not evidence against the relative ceiling. The absolute ceiling was written to fix a problem that the previous rule could not cause.**
>
> #### The answer is the fourth candidate: **the rule is by ENGINE, and there is no global rule**
>
> Same document (`escaneado_d4`), same 17 rasterizations, same evaluator, same device — **where the minimum of each engine falls:**
>
> | motor / configuration | CER to native dpi | **better CER** | **to what factor** |
> |---|---:|---:|---:|
> | Docling + RapidOCR torch **+R6** | 19,63 | **18,12** | **×0,88** |
> | RapidOCR v6 small **+R6** (ONNX) | **18,62** | **18,62** | **×1,00** |
> | PaddleOCR v6 medium | 19,30 | **13,09** | **×1,25** |
> | RapidOCR v6 small (defect)) | 36,91 | 32,72 | ×1,25 |
> | RapidOCR v5 mobile (defecto) | 41,78 | 40,44 | ×0,50 *(flat curve)* |
> | Docling + RapidOCR torch (defect)) | 36,91 | **32,89** | **×1,60** |
> | EasyOCR | 61,41 | 58,39 | **×1,80** |
>
> **Seven configurations on the same document, with optimal ×0,50 and ×1,80.** And it's not just where the best is, **is where the precipice is**: on `escaneado_d3`, to **×1,4**, PaddleOCR is still fine (**3,80 %**) and **RapidOCR+R6 she falls (2,53 → 46,84 %)**. **An orchestrator who chooses the dpi without knowing what engine they're going to consume is throwing a coin 43 points.**
>
> **The mechanism is prone in execution and explains why it had to be like this:** each engine carries its internal wiring with its own constants. **`Global.max_side_len: 2000` (`rapidocr/config.yaml:10`, applied `main.py:286` via `utils/process_img.py:113-114`) it makes it about `d4`, of 233 dpi onwards, the array entering the network is LITERALLY THE SAME** (1 504×1 984 px): its "tolerance to high ppps" is not tolerance, **it's just that he doesn't see them**, and rasterization over there is paid work in exchange for nothing. **PaddleOCR does not cut** (`limit_side_len=64, limit_type='min'`) and see them 2 588 px. **The function of “dpi rasterization” to “pixels that see the network” is different in each motor**, so asking for a single constant to serve for everyone is asking you to compensate for three re-scalates at once.
>
> > **And the way it was discovered is the rule of the house confirmed again:** reading the code of PaddleX deducts **the opposite** —`_TEXT_DET_MAX_LIMIT_MODELS` list the eight detectors with `limit_type='max'`, 960 px—and **is fake for the route you use `paddleocr` 3.7.0**. The probe dislikes it. **His own report leaves him written as a mistake made**, 'Cause it's exactly what the rule is *«to sound capacities in execution, not to deduce them»* exists to avoid.
>
> #### The current rule, and where he lives
>
> ```
> # La eleccion de ppp es DEL ADAPTADOR DEL MOTOR, no del orquestador.
> ppp_nativos = ancho_imagen_px / (ancho_pagina_pt / 72)     # lo calcula el orquestador
> ppp_ocr     = min(max(ppp_nativos, 100), ppp_nativos * 1.25) * k_motor
> #
> #   k MEDIDO sobre escaneado_d4:
> #     PaddleOCR v6 medium ......... 1,25      RapidOCR v6 small + R6 ...... 1,00
> #     Docling+RapidOCR + R6 ....... 1,00      EasyOCR ..................... 1,00
> #     Tesseract ................... 1,50      [P2, n=1, PENDIENTE de barrer]
> #   Suelo: subir hacia 100 ppp, NUNCA mas de x1,25 sobre el nativo.
> #   Techo de CALIDAD: no existe uno global. El de cada motor esta en su k.
> #   Techo de COSTE: el tope interno del motor (RapidOCR 2 000 px), no 200 ppp.
> ```
>
> **The lower maximum rise ×1,4 to ×1,25**, and is measured: **×1,25 it's safe in 6 of the 8 couples (document, motor) and ×1,4 alone 4.** *(An original 80 dpi taken to 100 is ×1,25: right inside 72 is ×1,39: just outside.)*
>
> **With `k = 1,00` by default the rule remains safe:** in the seven measurement configurations **native is never the worst point of sweeping**, and in five of seven it's less than 1,7 optimal points. **What the `k` purchase is the rest**: the 6,2 PaddleOCR points and the **32 points of Tesseract about `escaneado_d2`**.
>
> #### The consequence of architecture, which is what to take
>
> > **If the rule is by motor, the choice of dpi belongs to the ENGINE DAC ADAPTER, not the orchestrator.** Today `clamp(...)` it's written as **global rule** in `CLAUDE.md` and in `PLAN-ORQUESTADOR.md` §4.5: **is on the wrong design site.** It is not a constant of the domain, it is a parameter of the engine, of the same range as `Det.mean` or `OcrOptions.scale`. **If you stay in the orchestrator, each new engine inherits in silence the ppps that convinced another** — that is literally what happens to Tesseract today.
>
> #### What IS remains as a global rule, and is budget, not precision — MEASURE
>
> | engine | base MiB | **miB** (sweeping to the 400 dpi, **a page**) | cost | ¿revented? |
> |---|---:|---:|---:|---|
> | **EasyOCR** | 2 007 | **12 037 of 12 288** | +10 030 | no, **by 251 MiB** |
> | **PaddleOCR v6 medium** | 1 946 | **11 942 of 12 288** | +9 996 | no, **by 346 MiB** |
> | RapidOCR v6 small + R6 (ONNX) | 991 | 4 439 | +3 448 | no |
>
> **The two expensive engines ended up less than 350 MiB to exhaust the card without making any mistakes.** **We must put ALGÚN limit: the limit exists by VRAM budget even if it does not exist by precision.** AND **the mental image of "EasyOCR is the expensive" is correct to native and false dpi as soon as it is oversampled**: PaddleOCR arrives at the same place. **RapidOCR corrected costs one third and its curve is flat above 233 dpi per construction**: is the only one with a VRAM roof attached by the engine itself. **The cost of not applying the rule is 10 GB.**
>
> #### And three minor corrections that go with this
>
> - **The “acantilate” is not of the resolution: it is of the left margin to the engine.** On `patologico_escaneado`, PaddleOCR and RapidOCR+R6 give **0,00 % in the seven points 100 to 400 dpi** (×0,5 to ×2,0): **14 cells to zero.** **The dpi roof only exists in documents that are already near to fail.**
> - **On `d4` there's a band, not a cliff.** Six new points between 250 and 280 dpi (15,10 / 23,66 / 16,44 / 13,09 / 21,31) **oscillate inside the same band as 100-250**; the fall to 36,24 occurs in 275 → 280 **and 300 undoing partly** (25,17 with 11 boxes). **The whole effect lives in the block 7 pt**: of the 11 st lt stays between 0,64 and 2,24 % in the seventeen points. **A small-letter document has no dpi roof to measure.**
> - **Measure the dpi roof with a poorly configured engine da «no roof».** RapidOCR v5 mobile and v6 small **without** correcting are planes in the 17 points, always with 8 boxes: **it's not robust, it's that your detector never finds the small block**, so there's nothing the resolution can spoil.
> - **`OcrOptions.scale` it is still mandatory to fix it, but “fixing it to native ppps” was the wrong part of the recommendation.** Your default 3,0 (216 dpi) is **indifferent to four of the five scans and BEST in `d3`: 58,23 % compared with the 75,95 % to rasterize natives, −17,72 points.** It's the same phenomenon: for that engine, `k > 1`.
- **Not to use the `dpi` declared the image object without checking.** Here it coincided with the calculator in the four documents, but the calculation from the geometry of the page does not depend on the PDF producer to write the header well.
- **PENDING:** pages with several images, images that do not occupy the entire page, PDF with vector text mixed with scan, and PDF without any embedded image (where there is no native dpi) and another criterion is needed).

Is **a decision, not a stage**: does not add binary, nor dependence, nor image passage **less** CPU and **less** VRAM that what was done, and its effect is of another order than that of the preprocessed: 75,9 % → **2,5 %** CER, compared with the 20,3 % of the best real preprocessed (`magick -deskew 40%`), that enters as **security net** for when the declared dpi lie, not as a source of profit.

**OCRmyPDF is ruled out as a preprocessor — MEASURED.** Of the four flags that motivated the test: `--remove-background` starts `NotImplementedError`, `--deskew` is inert (returns `0.0000°` **even on a page turned 5° exact**), `--clean-final` destroys the text if you give it your actual filters, and `--rotate-pages` costs ×3 to decide “no change”: **your output is bit to bit identical to not using it**. Worse: **through his cycle of degradation** — RapidOCR in d2 pass from 1,3 % to **44,3 %** of CER only for the trip rasterize→JPEG q95→Ghostscript→PDF/A. It remains interesting as **PDF/A packager with text layer**, that is another thing and does not touch this gap.

**Collateral data for sidecar (son 6):** **PaddleOCR picted 12 025 of 12 288 MiB** with images to 600 dpi, a 263 MiB to exhaust the card. Oversampling not only makes precision worse: **the VRAM consumes that the steel budget does not have**.

> **And the warning is extended — MEASURE** (`ocr-ppp-nativos.md` §7.2): **EasyOCR arrives 11 877 of 12 288 MiB —a 411 MiB to exhaust the card—with images only 300 dpi**, half resolution, and document **one page**.
>
> | Engine | beak with the image extracted / to dpi native | **peak 300 dpi** | growth by oversampling |
> |---|---:|---:|---:|
> | RapidOCR | 3 424 MiB | 3 424 MiB | **+0 MiB** |
> | PaddleOCR | 3 762 MiB | 7 442 MiB | +3 680 MiB |
> | EasyOCR | 5 026 MiB | **11 877 MiB** | **+6 851 MiB** |
>
> **The VRAM budget of the sidecar cannot be fixed by motor: it must be fixed by motor and by entry resolution.** The EasyOCR = +2 079 MiB” of the phase 2 (measured to 200 dpi) **underestimates the worst case almost 5×**. AND **RapidOCR is the only insensitive dpi in VRAM** (+0 MiB between the image extracted and 300 dpi): its ONNX route hits the page and does not grow with it. It is its real advantage and does not appear in any previous table.

### Remaining work

A gap in the **product**, non-technical: SnapOtter actively blocks it (`ocr-runtime-dispatcher.ts:1033` throw exception if `device !== "cpu"`) and OCRmyPDF depends on Tesseract. **No one offers it, but anyone could.**

**And there is an OCR way on CPU that FileX gets almost free — MEASURED:** **Ghostscript 10.07 wears Tesseract and Leptonica compiled inside `gsdll64.dll`** (122 appearances `tesseract`, 9 of `leptonica`), which enables `-sDEVICE=ocr`, `hocr` and `pdfocr8/24/32` **without invoking any external binary**. **But it doesn't bring the language data**: distribution `eng.traineddata` (and `spa`) and fix `TESSDATA_PREFIX` from the orchestrator. See `PLAN-ORQUESTADOR.md` §2. **OCRmyPDF can't take advantage of it: it needs binary `tesseract` I really do.**

#### That way is EJERCITADA — `bench/verificador-ghostscript.md` §5 (21/08/2026)

**CER to native dpi, with the same `bench/scripts/ocr_eval.py` that the other engines, to the figure enters the canonical table — MEASURED:**

| Engine | pathological (200) | d1 (150) | d2 (100) | d3 (100) |
|---|---:|---:|---:|---:|
| **gs `-sDEVICE=ocr`, `spa` · CPU** | **0,0 %** | **0,0 %** | **0,0 %** | **165,8 %** |
| gs `-sDEVICE=ocr`, `eng` · CPU | 0,0 % | 0,0 % | 1,3 % | 245,6 % |
| gs `-sDEVICE=ocr`, `spa+eng` · CPU | 0,0 % | 0,0 % | 0,0 % | 216,5 % |

1. **In the three documents that the GPU route resolves, the CPU OCR solves them the same: 0,0 %.** No card, no venv, no downloading a model. **VRAM: 0 MiB** — is an entire column of the steel budget that disappears.
2. **`spa` bat to `eng` where the document is marginal** (d2 `eng` confuse «only» with «golo»»); `spa+eng` inexpensive with `spa`: **combine not contribute**.
3. **In d3 it does not fail:.** The CER is coming from 100 % 'Cause the output is **longer than the reference and it's noise**: `'a O | o — | o a a . a | oO a ENS CANEADO EE ES'`. **It's a qualitatively different mode of failure** to the of the three GPU engines that also fail in d3, which return **little** text (<30 characters). **An orchestrator who only looks at "there is text?" would classify this failure as success.**
4. **Cold load is not compared: there is no.** GPU engines cost **3,4–17,3 s**; Ghostscript, **122 ms** (load `gsdll64.dll`, 27,7 MB). For a CLI that converts a file and ends, **the cold charge is the cost**: the difference is **28× to 142×** in favor of the CPU. Gross is in the same order of magnitude as the GPU (×1,6–2,5 slower than the best); **decontinguishing the startup floor, in d1 and d2 is faster than anyone** (~37 ms from real OCR in d2).
5. **Time is, by itself, a sign of degradation:** d3 costs **4,5× what d2** to the same resolution (1 031 ms compared with 226 ms) because hallucination is expensive — the recognizer emits many more boxes. **PENDING** calibration.

**The repair edge works, and it is from DOS steps, not from one — MEASURED:**

| Document | 1 step: `docxwrite` direct | 2 steps: `pdfocr8` → `docxwrite` | CER | total time |
|---|---:|---:|---:|---:|
| `patologico_escaneado` | **2 chars — DESTRUCTED** | **99 chars** | **0,0 %** | 1 255 ms |
| `escaneado_d1` | **2 chars — DESTRUCTED** | 102 chars | **0,0 %** | 549 ms |
| `escaneado_d2` | **2 chars — DESTRUCTED** | 102 chars | **0,0 %** | 438 ms |
| `escaneado_d3` | **2 chars — DESTRUCTED** | 173 chars | **119,0 %** | 1 225 ms |

**Yes, in 3 of the 4 documents, with 0,0 % of CER and below 1,3 s.** The road of a step delivers a `.docx` **without a single line of the document** —2 characters, below the threshold P6, that is exactly the case for which it was warmed—. **The criterion of acceptance of the milestone 1 is fulfilled if and only if the graph knows how to NSERT the OCR pass.**

> ### And the uncomfortable finding: **the verifier declares `OK` hallucinated repair** — MEASURED (§5.8)
>
> Passing the repaired PDF `escaneado_d3` by the verifier itself: **`CONTRATO OK` · `FIDELIDAD OK`**, with `[P6 informativo] texto extraído: 75 caracteres imprimibles (umbral 10)` and `[P5 informativo] la entrada no tiene capa de texto: no se exige texto en la salida`. **The 75 characters are pure noise.** The chain is **correct rule to rule and wrong as a set**:
>
> - **P5** says *«it's not a bug unless OCR was asked»* — **and the `pedido` he's not wearing that data.**
> - **P6** requires ≥10 printable characters, calibrated threshold against garbage 1-3 characters `txtwrite`. **75 noise characters over it seven times.**
>
> **The threshold P6 protects against the garbage `txtwrite`, not against the hallucination of an OCR. It is two different flaws and the project was only measured.**
>
> **There's a cheap signal that separates them, and it's in process:**
>
> | Text frame | tokens | **average length** | **% of tokens 1 letter** | ¿passes P6? |
> |---|---:|---:|---:|---|
> | `patologico` (0,0 % CER) | 12 | 5,67 | **0,0 %** | yes |
> | `escaneado_d1` (0,0 %) | 12 | 5,67 | **0,0 %** | yes |
> | `escaneado_d2` (1,3 %) | 11 | 6,18 | **0,0 %** | yes |
> | **`escaneado_d3` (93,7 %)** | 34 | **2,03** | **61,8 %** | **yes** |
> | *control:* `tipico_texto.pdf`, layer **actual** | 24 | 4,04 | 33,3 % | yes |
>
> **Proposal `P9`, marked as what it is:** *«if OCR was requested, the resulting layer must have average token length ≥ 3,0 and less than 50 % of single-letter tokens»*. Separate the five cases, **it costs microseconds and does not launch any process**. **It's calibrated over 5 points: it is a proposal, NOT a validated rule** — control is deliberately the difficult case (a PDF with board arrives at the 33,3 %), so **the margin between 33,3 % and 61,8 % is all there is, and it is not huge.**
>
> **And the correction that does not need to calibrate: the `pedido` has to take `ocr: true`.** Without that data P5 he can't work 4 of the contract: **order compared with the obtained.**

> ### `P9` it was validated and left REFUTED — `bench/contrato-quinto-punto.md` §6 (21/08/2026, 14:00)
>
> It was validated against **32 actual OCR layers** —8 documents × 2 languages (`spa`, `eng`) × 2 resolutions (native and double), produced with `gs -sDEVICE=pdfocr8`; overshow ×2 is **the cheap way to make real hallucinations**— and against **19 legitimate text layers** (8 of the repository and 10 short-finished: a table, a formula, initials, a bill, a holder).
>
> | Reference truth: CER with tilds > 50 % = noise | Ruin | Good |
> |---|---:|---:|
> | P9 says "alucination"» | **1** | 0 |
> | P9 says, "ok"» | **11** | 20 |
>
> **Sensitivity: 1 of 12 = 8,3 %. And the only case you detect is exactly the one you warmed up on** (`escaneado_d3`, `spa`, 100 dpi). **False positives: 5 of the 14 legitimate layers where pronounced = 36 %** — among them `Col A Col B Col C / 1 2 3`, `f(x) = a x^2 + b x + c` and `J. R. R. T. y C. S. L.`
>
> **Why it fails, and it is a lesson on the signal, not on the threshold:** P9 I mean, hallucination produces **short noise**. High resolutions Ghostscript hallucinates **long and plausible words** —average length 4,4 to 5,6, **above that of the legitimate text of the own corpus**— and sometimes so many: `escaneado_d4e` to 400 dpi with `eng` returns **7 130 characters of invention** and **P9 he says nothing**. **Tokens of a letter are A way of hallucination, not hallucination.**
>
> *(And the margin was even narrower than it seemed: with the probe of `_gs_texto` corrected, control `tipico_texto.pdf` gives **3,62 average length and 41,4 % of tokens of a letter**, no 4,04 and 33,3 %. The real margin was **41,4 % → 61,8 %**.)*
>
> **It is implemented and MARKED in the way it is not fixed**, with severity `aviso` when OCR was not requested and `fallo` when he does, because his **specificity** on layers OCR is of 100 % (0 false positives on 20 good layers): **serves as a warning, never as a criterion.**
>
> #### The replacement, MEASURED and with perfect separation: **agreement between two OCR passes with different languages**
>
> *If the engine **recognizes**, two passes with different recognizers deliver almost the same; if **in the**, every one invents a different thing.* Similarity with `difflib.SequenceMatcher` (standard library) between output `spa` and the `eng` of the same document and resolution:
>
> | | agreement `spa`/`eng` | truth |
> |---|---:|---|
> | `patologico`, `d1` | **1,000** | good |
> | `d2` | 0,975–0,981 | good |
> | `d4c`, `d4f` | **0,887**–0,904 | good |
> | `d4` | 0,577–**0,700** | **noise** |
> | `d3`, `d4e` | 0,064–0,197 | **noise** |
>
> **16 of 16 the worst case is 0,887 and the best bad case 0,700: threshold 0,80 the empty band is from 0,19 points — four times the margin I had P9.**
>
> **Its price, with all the letters: it costs a second pass of OCR** (240–1 100 more about these documents). That puts it clearly in the **C**, and only for the repair edge. **He's the only one who separates a good repair from a hallucinated one:** validate **outside Ghostscript** —two languages of the same engine could agree on their own error—and on vocabulary that `eng` not share.

**Two integration costs to be written with your number:**

- **`-sOCRLanguage=osd` does not return an error: rewind Ghostscript with `rc=3221225477` (`0xC0000005`, violation of access)** and the message `Error: LSTM requested, but not present!!`. `osd.traineddata` exists, is loaded, and is not a model of recognition. **Direct rule: the OCR language can never come from the user's entry without passing through a white list.** It's the same family of failure that `av1_nvenc`, list and non-functional — **probe in execution, not deduct from the catalogue**, and this time the deduct price is a dead process without output code.
- **`spa.traineddata` was by chance**: is in `C:\Program Files\PDFgear\tessdata\` (2 294 433 B). **It put it PDFgear, not this project.** **Ghostscript brings the engine but not the data**: FileX would have to **distribution 2–4 MB per language** (apache license-2.0 in `tessdata`/`tessdata_fast`) and fix `TESSDATA_PREFIX` **in the environment of the child process**, not on the machine.

#### The lagoon of the Spanish, measured — and the occult evaluator 6,3 points

About a accented PDF manufactured for this (`INFORME TÉCNICO` / `La conversión se añadió en el último año.` / `Ñandú, camión, acción, pequeñez y ambigüedad.`), with the **two** evaluators — **MEASURED**:

| Language | CER with `ocr_eval.py` (**blind to tildes**) | **Real CER (with tildes))** | Points that hide | Exact phrases |
|---|---:|---:|---:|---:|
| **`spa`** | 2,0 % | **1,9 %** | −0,1 | **2 of 3** |
| **`eng`** | **9,2 %** | **15,5 %** | **+6,3** | **0 of 3** |

**`eng` transcribe `añadió` → `afiadio`, `año` → `afio`, `Ñandú` → `Nandu`: systematically destroys the eñe and all the tilds, and `ocr_eval.py` gives 9,2 % because it normalizes exactly the mistake you want to measure — a 41 % relative underestimation.** **Choosing the language badly costs 13,6 real CER points and does not cost a millisecond** (`eng` and `spa` they're late 236,5 and 225,8 ms in d2). **The language of the recognizer is a mandatory parameter, not a preference.** *(Honest limit: they are 3 phrases and phrases 105 characters, one case, not a corpus.)*

### The corpus `escaneado_d4` exists and fulfills — `bench/corpus-d4.md` (21/08/2026)

**The success criterion was declared BEFORE measuring:** *at least one engine between 15 % and 60 % of CER, and at least two separate engines by more than 10 points.* **MEASURED, median n=9, 28 deterministic cells, «CER with accents / CER ascii»:**

| document | PaddleOCR (v6 medium) | Docling+RapidOCR torch (v6 small) | RapidOCR (v5 mobile) | EasyOCR |
|---|---:|---:|---:|---:|
| `d4_limpio` (**control**) | **0,00** / 0,00 | 0,00 / 0,00 | 1,17 / 0,50 | 0,50 / 0,50 |
| `escaneado_d4a` | 0,00 / 0,00 | 7,05 / 6,71 | 1,51 / 0,67 | 0,34 / 0,34 |
| `escaneado_d4b` | 0,17 / 0,00 | 18,46 / 18,12 | 2,18 / 0,34 | 27,68 / 27,18 |
| `escaneado_d4c` | 0,67 / 0,00 | 22,99 / 22,48 | 15,60 / 11,91 | 15,10 / 13,76 |
| **`escaneado_d4`** | **19,30** / 18,46 | **36,91** / 36,24 | **41,78** / 38,59 | **61,41** / 59,56 |
| `escaneado_d4e` | 70,97 / 70,47 | 88,59 / 88,42 | 92,45 / 92,11 | 73,32 / 72,32 |
| `escaneado_d4f` (240 dpi) | 0,67 / 0,00 | 22,15 / 21,98 | 6,04 / 2,18 | 17,95 / 16,11 |

**Comply with the four criteria and the success:** three engines in the band 15–60 % and **17,6 points** between the first and the second (22,5 between Paddle and Rapid; 24,5 between Docling and Easy). **Control matters:** `d4_limpio` comes to 0,00–1,17 %, so **the typography and the chosen text are not the problem** — all that is measured comes from degradation.

> ### Two decisions for the design of the corpus that deserve to be written because they are reusable
>
> 1. **Four font sizes on the same page** — 24 pt (title), 13 pt (subtitle), 11 pt (body, 6 lines) and **7 pt (small letra, 4 lines)**, that 200 dpi measures **19,3 px of body**. That causes failure **graduate** instead of switch.
> 2. **A reference of 610 characters, which quantifies the CER to 0,16 points by character instead of 1,27 of the 79 d1–d3 characters.** **With 79 characters may not have gradient even if the document has**: is a limit of the old corpus that **no choice of degradation fixes**, and partly explains why d3 seemed “a switch».
>
> **And the criterion (b) —attack the recognizer, not the detector — is MEASURED, not argued.** The page has **12 linens**; breakdown by block over `escaneado_d4`:
>
> | engine | title | subtitle | body (11 pt) | **small letter (7 pt)** |
> |---|---:|---:|---:|---:|
> | PaddleOCR v6 medium | 0,00 | 0,00 | 1,60 | **58,69** |
> | Docling+RapidOCR torch | 0,00 | 0,00 | 6,09 | **75,12** |
> | RapidOCR v5 mobile | 4,00 | 11,63 | 14,42 | **74,65** |
> | EasyOCR | 0,00 | 53,49 | 59,94 | **75,12** |
>
> **With box count: PaddleOCR detects 12 of 12 and yet come 19,30 % all that mistake is from the RECOGNIZER** — the four lines of 7 pt are **detected and transcribed as garbage**. It's exactly the opposite of d3, where the engines that failed recovered the headline and **they didn't emit anything** of the body.

**What `d4` It does not solve, said by its own report:** EasyOCR is still a wall (61,41 % d4, 73,32 % in d4e, without useful intermediate states); **`d4e` it's a new d3** —the four above 70 %— and is preserved on purpose as a superior boot; and **it's a synthetic document**: measures to rotate, blur, decrease contrast, noise and JPEG. **Shadow of binding, curvature and transparency of paper are not.**

**A screening finding that only appears running:** **remove noise Emerging the result.** With gaussian noise 0,35 instead of 0,65, PaddleOCR passes from **19,30 % to 36,24 %**, and the file weighs half (42 847 compared with 103 369 B). **The noise acts as a shatter and forces the JPEG to q=24 to keep in detail that if it does not collapse in flat blocks.** *(The dominant edge is the blur: down from it 1,6 to 1,2 divides the CER from PaddleOCR by 7.)*

**How much the blind metric hides from the tilds, with number:** **155 hidden error characters 28 cells, half 5,54, maximum 23.** **RapidOCR does not recover one of the 35 accented characters `d4`** and `ocr_eval.py` gives it to him 38,59 % instead of 41,78 %. Worst cases **are not the most difficult documents: they are the intermediates**, where the engine closes the letters and fails the accents. **The 296 cells of `ocr-ppp-nativos.md` remain valid for what they measure** —his reference doesn't have a tilde, so `cer_ascii == cer_acentos` by construction—, **but can't be extrapolated to Spanish: any quality OCR encryption in Spanish that FileX publishes has to leave the metric with accents.**

### CPU compared with GPU: two refutations that go together — `bench/corpus-d4.md` §9

**((a) The hypothesis “CPU to native dpi ≈ GPU a 200 dpi» is met in mid-terms — MEASURED:**

| document | native dpi | CPU to natives | GPU to 200 dpi | quotient | ¿is fulfilled? |
|---|---:|---:|---:|---:|---|
| `escaneado_d3` | 100 | 219,9 ms | 208,8 ms | **×1,05** | **yes** |
| `escaneado_d2` | 100 | 262,6 ms | 192,3 ms | ×1,37 | almost |
| `escaneado_d1` | 150 | 460,6 ms | 203,8 ms | **×2,26** | **no** |

**It is fulfilled exactly where the pixel savings are maximum and falls as soon as it is not.** For documents already in 200 native dpi comparison **does not exist**: there is no interpolation to avoid.

**What does decide, to the same resolution:** **RapidOCR is just ×2,3–3,8 slower on CPU (0,22–1,19 s/page; PaddleOCR is ×9,8–13,8 (up to 5,42 (s) and EasyOCR ×6,5–12,0.** Along with the standardization correction, the operational conclusion is **stronger than the original hypothesis**: **FileX can make PaddleOCR quality OCR without GPU**, with RapidOCR ONNX + PP-OCRv6 small + correct standardization. *(On CPU, `onnxruntime` bat to `torch` in the five rows of docling, 1,2 % and 20,0 %, with identical CER: the choice of backend is purely cost.)*

**((b) “CPU and GPU give identical character out” is REFUTED — MEASURED.**

`bench/gpu-fase2.md` §2 measured it on three RapidOCR and two EasyOCR configurations and concluded that the GPU *«not buy precision, only speed»*. With the new and new corpus **21 comparable cells, 5 differ**:

| engine | cells | **different** | increased discrepancy |
|---|---:|---:|---|
| RapidOCR | 9 | **1** | `d3` to 200 dpi: **65,82 % (GPU) vs 70,89 % (CPU)** |
| PaddleOCR | 9 | **1** | `d4`: 19,30 % (GPU) vs 19,63 % (CPU) |
| EasyOCR | 3 | **3** | `d3` to 200 dpi: 59,49 % (GPU) vs **56,96 % (CPU)** |

**The CPU is better in two cells and worse in three.** The nuanced conclusion: *the output matches while the document is easy; in the degradation area where the engine doubts, the device changes the result, and can change it in any direction.* **For FileX: you can't validate on CPU and deploy on GPU by actually giving the same result, and an OCR regression test has to fix the device.** *(This refutation illuminates the discrepancy `57,0 % / 59,5 %` of EasyOCR in d3 that `bench/consolidacion-21ago.md` §4 it was noted: they were CPU and GPU in the same box, and now it is known that is not a rarity of a cell.)*

**And there's a method warning that goes with this and you can't separate from it:** the CPU medians above were taken **with two other agents measuring in parallel CPU**, and **the load probe of her harness returned `-1` in the 11 tandas** (`FileNotFoundError: [WinError 2]`, `powershell` without absolute route under Git Bash). **Your own report declares them COTA SUPERIOR of the cost of CPU and did not repeat them.** In a leisurely machine they would be equal or better. See `CLAUDE.md` §3: is exactly the blind spot that `bench/verificador-ghostscript.md` §4 describes, happening the same day.

### PENDING

- ~~**OCRmyPDF as a preprocessor.**~~ **RESUELTO (20/08/2026): discarded.** See upstairs and `bench/ocrmypdf.md`.
- ~~**Repeat the phase 2 rasterization native ppps.**~~ **RESUELTO (21/08/2026): `bench/ocr-ppp-nativos.md`**, with the four engines, 296 cells and the canonical table above.
- ~~**Build a `escaneado_d4`.**~~ **RESUELTO (21/08/2026): `bench/corpus-d4.md`.** Exists `corpus/pdf/escaneado_d4.pdf` (canonical, 200 native dpi) + `d4a/b/c/e/f`, with `corpus/pdf/MANIFIESTO-d4.md`. **Complies with the four criteria and the declared success before measuring.**
- ~~**Isolate the cause of PaddleOCR asymmetry.**~~ **RESUELTO, and it was none of the three candidates: it was the normalization of the RapidOCR detector.** See above.
- ~~**No measurement of OCR of this project carries tildes or real Castilian.**~~ **RESULT by two independent tracks**: `corpus-d4.md` §1/§6 (2 metrics, 155 hidden characters 28 cells) and `verificador-ghostscript.md` §5.5 (6,3 hidden points on `eng`). **The original `bench/scripts/ocr_eval.py` remains intact and remains blind**: the two reports copied the harness instead of modifying it. **It is PENDING to decide whether the accented metric becomes the canon of the project.**
- ~~**OCR quality embedded in Ghostscript in Spanish with tildes.**~~ **RESUELTA: 1,9 % of CER real with `spa`.**
- ~~**Validate the correction of RapidOCR standardization outside this corpus**, against the gold standard.~~ **CLOSED: 15 documents, n=9, 0 regressions over `PP-OCRv6 small` — and 12 of 42 worse cells if applied to the entire family.** See above.
- ~~**Sweep the dpi curve over `d4`** to close the absolute ceiling 200.~~ **CLOSED, and the absolute ceiling is REFUTED along with the relative: the rule is by motor.** See above.
- **Characterize the `k` of each engine on more than one document.** The seven optimals come out of all `escaneado_d4`: **that *there's no* a `k` by motor is supported by three documents, but the VALUE of each `k` is an estimate of a point.** Before you wield it in the adapter you have to sweep at least `d3`, `d4c` and `patologico` with the seven configurations. **It's the most valuable slope that opens this past.**
- **Tesseract's dpi curve, without sweeping.** The evidence is n=1 and **in two opposite directions** (`d2` requests ×1,5, `d4` requests ×1,0).
- **The floor 100 dpi has not been measured with an original that needs it.** The whole corpus is between 100 and 240 native dpi; **the ×1,25 proposed comes out of the upload in documents that do not need it `escaneado_d5` of 60-80 native dpi.**
- **The entire dpi curve is measured on a single page geometry.** That the effect is pixels and not dpi is closed; **that the pixel threshold depends on the font size IN PÍXELES is the hypothesis that suggests the breakdown by block and is not isolated** — the same page would be required with a single letter body per document.
- **`escaneado_d3` it doesn't have a refinement between ×1,25 and ×1,4**, which is right where the cliff of RapidOCR is+R6 (2,53 → 46,84). **It's the same defect that this past came to correct `d4`, other document.**
- **Pixel probe only covers RapidOCR and PaddleOCR.** EasyOCR and docling are not instrumented.
- **B11 continues PROPOSED, NOT APPLIED**, and with its content changed: change to `PP-OCRv6 small` **and** add R6, with declared balance **7 best, 2 equal, 2 worse**.
- **`magick -deskew 40%` × the ceiling.** Its interaction with the dpi rule remains unmeasured, now with broken documents −4° to +4° (the family d4).
- **The heuristic of severe degradation.** With `d4` there's already a gradient case against which to calibrate it, and with the box count there is **a candidate sign: boxes detected compared with text area**. And another, independent: **time** (d3 costs 4,5× what d2 to the same resolution in Ghostscript).
- **Realistic degradation** in the corpus: shadow of binding, page curvature, transparency of paper. `d4` it's synthetic.
- **EasyOCR remains unused**: 61,41 % in `d4`, 73,32 % in `d4e`, without scale.
- **Surya reinvent** by `SURYA_INFERENCE_BACKEND=llamacpp` or `VLLM_GPU_MEMORY_UTILIZATION=0.5`. It was only tested by default.
- **MinerU with the extra `[vlm]`**, compatible with the installed torch.

See `ESTADO-Y-REPARTO.md` §3. **The architectural finding that was sought exists, but is cheaper than expected: choosing the dpi well, not adding a stage** — and now there's a second, the same guy and even cheaper: **choose the standardization of the detector.**

---

## What does it mean for the construction plan

**Doesn't change the order of milestones.** `PLAN-ORQUESTADOR.md` §7 already places the verification contract at the milestone 3, **before MCP**, precisely because without him all the above can lie. That order turns out to be the right one for a stronger reason than it was believed.

**What changes is FileX's argument.** Is not *"makes things faster"* — that's a questionable part and a replicable part:

> **It's the only one that guarantees that what you give is what you asked for.**

The other four differentiators are supportive of that argument, not the argument.

---

## Evidence Index

| Claim | Where's the data |
|---|---|
| The 7 verification failures | `bench/competidores.md`, `bench/mcp-ergonomia.md`, `bench/gpu-fase2.md` |
| **The cost of verifying and the 4th point of contract** | **`bench/coste-verificacion.md`**, `bench/salidas-verificacion/` |
| Gold standard and 46 rules of regression | `bench/referencia-nativa.md`, `bench/salidas-referencia/referencia.json` |
| 0 of 7 with road search · the 2,93× | `analysis/00-hueco-multisalto.md`, `analysis/00-matriz-formatos.md` |
| **Real fideity of the multi-salt: 69 roads executed** | **`bench/fidelidad-caminos.md`**, `bench/salidas-fidelidad/clasificado.json` |
| **The dpi artifact and the discard of OCRmyPDF** | **`bench/ocrmypdf.md`**, `bench/salidas-ocrmypdf/` |
| **The canonical table of OCR, the dpi rule and the VRAM by resolution** | **`bench/ocr-ppp-nativos.md`**, `bench/salidas-ocr-ppp/` |
| **`min(alfa)` in process, 11 fidelity rules and the three groups** | **`bench/verificador-fidelidad.md`**, `bench/salidas-verificacion-fidelidad/` |
| **The saturation of the catalogue: 540 executions, two models** | **`bench/saturacion-herramientas.md`**, `bench/salidas-saturacion/` |
| **The five MCP Capes: annotations, roots, deadlock and TOCTOU** | **`bench/mcp-cabos-sueltos.md`**, `bench/salidas-mcp-cabos/` |
| **The 50,5 % of nominal edges, the PDF stratum to 3,0 %, `resvg` without letters and the engines that write out of the destination** | **`bench/aristas-nominales.md`**, `bench/salidas-aristas/` |
| **The corpus `d4`, the real cause of PaddleOCR asymmetry and the two CPU/GPU refutations** | **`bench/corpus-d4.md`**, `bench/salidas-corpus-d4/`, `corpus/pdf/MANIFIESTO-d4.md` |
| **Ghostscript's GPUless OCR, `min(alfa)` of TIFF/GIF/Adam7, V2/V5 and the second noise witness** | **`bench/verificador-ghostscript.md`**, `bench/salidas-verificador-gs/` |
| **The dpi curve (17 points), the refutation of the three candidate units, the `k` by motor and validation of the normalization by checkpoint** | **`bench/ppp-y-normalizacion.md`**, `bench/salidas-ppp-norm/` |
| **The 18,8 % invocation, the crudes with their four data, the Gs+Gotenberg census to 3,1 % and the cost of `qpdf`+`tesseract`** | **`bench/invocacion-aristas.md`**, `bench/salidas-invocacion/` |
| **The fifth point implemented, the rule I9, the family of five members, `P9` refuted with its replacement, the switch V2 and the `_gs_texto`** | **`bench/contrato-quinto-punto.md`**, `bench/salidas-quinto-punto/` |
| The Mailing Bug of ConvertX | `analysis/ConvertX.md` |
| Stirling-PDF payment MCP | `analysis/Stirling-PDF.md` |
| 85 259 compared with 36 tokens | `bench/mcp-ergonomia.md` |
| NVENC, bitrate and GPU pipe | `bench/gpu-fase1.md` |
| The three OCR engines | `bench/gpu-fase2.md` |
| The OCR pending | `AGENTES-PRUEBAS-PENDIENTES.md` |
| The results of MCP | `RESULTADOS-MCP.md` |
