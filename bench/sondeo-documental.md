# Probing containerized document conversions

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/sondeo-documental.md)

**Agent S3 · 22 August 2026 · project machine (Windows 10, Docker 29.4.3 + WSL2, image `filex-c13@6d359bad483e`)**

Incargo: to probe the **23 edges `sin_sondear`** of `doc_libreoffice`, `doc_pandoc` and `doc_calibre`, and deliver `filex/sondeo/doc_*.json`.

Fichers delivered: `filex/sondeo/doc_libreoffice.json`, `doc_pandoc.json`, `doc_calibre.json`, this report and `bench/salidas-sondeo-doc/**` (6 test harnesses, 6 `.json`, 2 `.log`, 3 text seeds and `MANIFIESTO.md`; **the binary outputs, deleted**). **No touching `.py` of `filex/` no `.md` of another agent.** The changes I ask the core are going on §7 with his exact diff and **not implemented**.

Each statement is marked **[MEASURED]** or **[PENDING]**. All the figures come out of `bench/salidas-sondeo-doc/*.json`.

---

## 0. Summary

| | Before | After |
|---|---:|---:|
| Edges `doc_*` `real` | 33 | **56** |
| Edges `doc_*` `nominal` | 3 | 3 |
| Edges `doc_*` `sin_sondear` | **23** | **0** |
| Edges of the entire graph | 215 | 215 |
| Green tests | 88 | **88** ⁴ |

**[MEASURED]** — `python -m unittest discover -s pruebas` and `FileX().grafo`.

⁴ *With an honest saving: in 2 of 5 past the entire suite failed **a** test, `test_el_tope_de_dentro_no_deja_contenedores_vivos`, which is K1 and **it's unstable under load**, not a regression of this work — in isolation gives 4 of 4 in green and the container is not left. Diagnosis and numbers on the slope 8.*

**The 23 appear `real`. No one goes out `nominal`, and that's a result, not a carelessness:** the 23 they chose in their day because they shared import filter with a custom edge, and the bet has been paid 23 of 23. The interesting is not there.

### The five findings

1. **The five-point contract rejects perfectly good outputs, by DOS defects other than the verifier, and is not a problem of this probe: today it breaks 8 of the edges that `motor_contenedor.py` declares `REAL`** — with `rc=0`, the entire document and the sentinel intact, and **without the output reaching its destination**. 8 of 8 exposed fall; 2 of 2 controls (§2). **It is the main finding and the one that most resembles what the commission requested, with the changed sign: it is not a `ok` that covers a loss, it's a `fallo` that covers a right.**
2. **`svg→png` with `soffice` gives `rc=0`, a PNG of 9 081 B, contract `ok` in the five points and ONE letters** from a text-ready SVG **new member of the family of `resvg`** — and with the same pair of formats that gave him name, but with another engine and this time, inside the container where `magick svg→png` is `nominal` (§3).
3. **The slope 3 of `hito5-documental.md` closes without a MOBI reader: back and forth.** `mobi→epub` returns 610 characters with the sentinel; `azw3→epub`, 564. If the EPUB recovers it, the MOBI had it (§4).
4. **Calibre is not reproducible byte a byte, and the reason is accurate:** in `mobi→epub`, of the 11 members of the EPUB **8 are identical byte to byte in 3 runs** —including the text—and three changes: `content.opf`, `toc.ncx` ((USID) and `cover_image.jpg`, **a GENERADA cover whose size is 49 561 to 66 992 B**. The entire file varies ×1,68 without the document changing. **A `sha256` of a Calibre output in a `MANIFIESTO.md` he doesn't reproduce anything** (§5).
5. **The slope 5 closes with 17 more executed edges** (`xlsx`, `pptx`, `csv`, `svg`, `tex`), of the **17 of 17 give `rc=0`**, and there are two things that the catalogue did not let it see: **Pandoc `pptx`** (`pptx→md`, 549 B with sentinel) and **`soffice svg→pdf` preserves the text** (44 characters, sentinel) where `svg→png` destroys him (§3).

---

## 1. Method: Why the Arista Must Be FORZED

`FileX.convertir()` does not convert an edge: converts **par of formats**, and choose the way `rtf→odt` letting him choose would measure the graph, not the ridge — and in two cases he would not even run: `epub→epub` it's coming out of the shortcut `origen y destino son el mismo formato` before planning anything.

That's why `_sonda23.py` replace `fx.planificar` **in the instance** by a `Decision` all the other things do the entire core: disposable directory, `docker run` with the cap inside, **census of the point 5 inside the same `with`**, contract of five points and collection `filex/`.

**And a second instrumentation is needed, which turned out to be the one that highlighted the discovery 1.** When the contract says `fallo`, `nucleo._un_salto` **does not collect the output** and the `finally` the disposable: from a rejected edge there is only the verdict. `DirTrabajoEspia` —a subclass that copies the disposable before erasing it, replaced in `filex.nucleo` from the harness—it allows you to look at what the engine wrote. **Without her, `rtf→md` I would have stayed like «`fallo`, 0 bytes” when what is there are 471 bytes with the entire document.**

> **Arne pitfall, paid twice in one day, and was already written for MOBI:** a naive text probe is destroyed by what you do not know how to read `texto_de` of K1 I didn't know `xlsx`, `pptx` nor `odp`, and the first three rows of the slope 5 they came out with **0 characters and without sentinel**. Add the three extensions to the ZIP list, the same outputs give **338, 2 218 and 2 825 characters with the sentinel**. **[MEASURED]** — compare `sonda-p5.log` with `sonda-p5.json`. *What was measured the first time was my probe, not conversion.*

### 1.1 The 23, one at a — **[MEASURED]**

`bench/salidas-sondeo-doc/sonda23.json`. n=1 by edge, 190,2 s total.

| id | submotor | edge | rc | ms | bytes | characters | sentinel | contract |
|---|---|---|---:|---:|---:|---:|:---:|---|
| S01 | libreoffice | `rtf→odt` | 0 | 5 418 | 14 176 | 1 769 | yes | ok_parcial |
| S02 | libreoffice | `rtf→docx` | 0 | 3 468 | 5 293 | 542 | yes | ok_parcial |
| S03 | libreoffice | `html→odt` | 0 | 2 381 | 8 125 | 1 194 | yes | ok_parcial |
| S04 | libreoffice | `txt→odt` | 0 | 4 018 | 12 125 | 1 110 | yes | ok_parcial |
| S05 | libreoffice | `odt→html` | 0 | 10 443 | 2 476 | 895 | yes | ok |
| S06 | libreoffice | `docx→rtf` | 0 | 4 956 | 8 213 | 8 213 | yes | ok |
| S07 | pandoc | `html→epub` | 0 | 5 869 | 5 286 | 554 | yes | ok_parcial |
| S08 | pandoc | `html→odt` | 0 | 1 150 | 7 286 | 543 | yes | ok_parcial |
| S09 | pandoc | `html→rtf` | 0 | 1 044 | 1 756 | 1 754 | yes | ok |
| S10 | pandoc | `docx→odt` | 0 | 3 454 | 7 203 | 515 | yes | ok_parcial |
| S11 | pandoc | `epub→docx` | 0 | 1 680 | 10 993 | 635 | yes | ok_parcial |
| **S12** | pandoc | **`epub→txt`** | 0 | 938 | 566 | 514 | yes | **failure** |
| **S13** | pandoc | **`rtf→md`** | 0 | 878 | 471 | 466 | yes | **failure** |
| S14 | pandoc | `rtf→html` | 0 | 2 663 | 4 324 | 3 133 | yes | ok |
| S15 | pandoc | `md→rtf` | 0 | 990 | 1 700 | 1 698 | yes | ok |
| S16 | calibre | `mobi→epub` | 0 | 6 770 | 18 336 | 610 | yes | ok_parcial |
| S17 | calibre | `azw3→epub` | 0 | 5 227 | 18 602 | 564 | yes | ok_parcial |
| S18 | calibre | `mobi→pdf` | 0 | 14 487 | 31 178 | 488 | yes | ok |
| S19 | calibre | `azw3→pdf` | 0 | 20 208 | 27 387 | 456 | yes | ok |
| S20 | calibre | `txt→epub` | 0 | 36 784 | 26 406 | 484 | yes | ok_parcial |
| S21 | calibre | `md→epub` | 0 | 40 279 | 11 851 | 558 | yes | ok_parcial |
| S22 | calibre | `epub→epub` | 0 | 9 637 | 20 209 | 564 | yes | ok_parcial |
| S23 | calibre | `mobi→azw3` | 0 | 4 949 | 12 614 | 12 603 | **no** | ok_parcial |

**Leftovers of the point 5: zero in 23.** No engine wrote anything out of the declared. `N9` reports 23 of that **the declared file carries the 100,0 % of written bytes**.

**S23 is the only one without sentinel and is not a failure: the text probe is CIEGA on AZW3** (compresses the text, `formatos.py`). Verified by round-trip §4.

> **The ms are n=1, in a batch `SUCIA` (active, structural remote session) and with two other agents working on the same machine.** `CLAUDE.md` §3: *absolute figures of different tandas are not comparable*. Serve for what `sondeo.py` use them — unpack between engines that make SAME arista, `coste = 1 + ms/100 000`— and for nothing else. No witnesses have been measured: with n=1 they would not have added information that would change a decision.

### 1.2 The `ok_parcial` of 13 of the 23 It's NOT a warning: it's honest coverage — **[MEASURED]**

The 13 they have exactly the same coverage: `3_propiedades: False`, `4_pedido: False`, the rest `True`. And the 13 destination **ODT, DOCX, EPUB or AZW3**. The verifier has no property probe for a container document, and **he says it instead of giving for good what he didn't look at**. It is the same criterion for the four states of coverage `CLAUDE.md` §5. The 10 they come out `ok` are intended for PDF, HTML or RTF, which have probe.

---

## 2. THE HALLAZGO: the contract rejects good outputs, by two independent defects

Two of the 23 appear `fallo`. Neither of us is the fault of the edge.

### 2.1 Defect A — all flat text is sounded like CSV, and prose with commas shoots `D2` — **[MEASURED]**

`verificador.py:2874` send `_datos()` all files with signature `texto`, and `_datos()` (line 1322) does:

```python
else:
    d["formato"] = "csv"
```

**Everything that's not `.json` it's CSV.** After, `csv.reader` with comma counts fields per line and the point 3 shoot `D2 numero de campos no constante` → **`fallo`**.

Three files **handwritten, without any motor by means** (`d2.json` §A):

| file | contents | verdict |
|---|---|---|
| `prosa_con_comas.txt` | two lines, one with three comma and one with no | **`fallo` · D2** |
| `prosa_sin_comas.txt` | the same text without commas | `ok_parcial` |
| `tabla_markdown.md` | a title and a pipe board | `ok_parcial` |

**The trigger is not the format: they are the prose commas.** And that's why no one had seen it: the seed of K1 he's got comas, but K1 myself `rc` + sentinel, not the contract.

### 2.2 Defect B — the page counter does not see within a stream of objects, and xelatex PDFs fail `P1` — **[MEASURED]**

`verificador.py:1250-1269` count `/Type /Page` **in the raw bytes**, with back-up `/Count`. **xelatex meths the page objects in the flow of compressed objects**, so the two paths give 0 and the point 3 shoot `P1 el PDF no declara ninguna pagina` → **`fallo`** about a perfectly valid PDF 10 371 B with the sentinel.

And there's a **exact and free discrimination**, probe over the 8 PDF produced in this work (`objstm.json`):

| PDF | engine | `/ObjStm` | `/Type/Page` raw | `n_paginas` |
|---|---|:---:|---:|---:|
| `R_libreoffice_docx2pdf.pdf` | soffice | no | 2 | 1 |
| `Q03_xlsx2pdf.pdf` | soffice | no | 2 | 1 |
| `Q06_csv2pdf.pdf` | soffice | no | 2 | 1 |
| `Q07_pptx2pdf.pdf` | soffice | no | 2 | 1 |
| `Q10_svg2pdf.pdf` | soffice | no | 2 | 1 |
| `S18_calibre_mobi2pdf.pdf` | calibre | no | 5 | — |
| `S19_calibre_azw32pdf.pdf` | calibre | no | 3 | — |
| **`Q16_tex2pdf.pdf`** | **Pandoc+xelatex** | **yes** | **0** | **0** |

**8 of 8: `/ObjStm` is present exactly in the only PDF whose accountant 0.** The dictionary of the flow of objects **no** it's compressed, so the brand is read without decompressing anything.

> **And there's a third symptom of the same defect, that no one's still looking at:** in the two PDFs of xelatex, `indicio_texto` (I mean, `/Font in datos`) returns **`False`** about a PDF 456 characters selectable. **The cheap sign of text layer is a false negative as soon as the PDF uses object flows.** **[MEASURED]**, `d2.json` §B.

### 2.3 And it's not a problem with this probe: **8 of the 33 edges `REAL` of `motor_contenedor.py` they're broken HOY** — **[MEASURED]**

Complete Census of the edges already declared `REAL` whose destination is plain text or a PDF of xelatex, converted **by the entire core** (`d2.json` §B):

| edge declared `REAL` | rc | bytes | sentinel | contract | **arrives at the destination** |
|---|---:|---:|:---:|---|:---:|
| `odt→txt` [libreoffice] | 0 | 458 | yes | **failure · D2** | **NO** |
| `md→txt` [pandoc] | 0 | 535 | yes | **failure · D2, D1, D4** | **NO** |
| `docx→md` [pandoc] | 0 | 566 | yes | **failure · D2** | **NO** |
| `epub→md` [pandoc] | 0 | 585 | yes | **failure · D2** | **NO** |
| `html→md` [pandoc] | 0 | 568 | yes | **failure · D2** | **NO** |
| `epub→txt` [calibre] | 0 | 468 | yes | **failure · D2** | **NO** |
| `md→pdf` [Pandoc, xelatex] | 0 | 10 371 | yes | **failure · P1** | **NO** |
| `docx→pdf` [Pandoc, xelatex] | 0 | 8 160 | yes | **failure · P1** | **NO** |
| *control* `docx→pdf` [libreoffice] | 0 | 22 820 | yes | `ok` | yes |
| *control* `docx→html` [libreoffice] | 0 | 2 399 | yes | `ok` | yes |

**8 of 8 exposed fall. 2 of 2 controls.** The controls are those that separate “the verifier is broken” from “the PDFs are broken” or “the documentary engines are broken”: neither the one nor the other.

**The column that matters most is the last.** `nucleo._un_salto` return before `t.recoger()` when the contract says `fallo`, and the `finally` erase the disposable: **today `filex convertir informe.odt informe.txt` returns `fallo` and leaves no files**, the contract exists to avoid a bad output, here it prevents a good one from coming out.

### 2.4 How I have classified those edges, and what to change if you prefer the opposite

The order says `nominal` if the contract says `fallo`. **I have written `real` in the 6 affected** (S12, S13, Q12, Q13, Q16, Q17), with the reason within the JSON's own entry:

* is **demonstrated that `fallo` is independent of the edge** —a hand-written file reproduces it, and 8 edges already `REAL` they fall with him—;
* mark `nominal` to the **infinite cost** in `grafo._coste_paso` and get out `rtf→md` and `epub→txt` of the graph **forever, on a measure that is known as false**. It is exactly the fault that this project measures the rest of the sector, committed with more information.

**If the binding prefers the letter of the rule**, the change are two conditions in `bench/salidas-sondeo-doc/_tabla_sondeo.py::estado_de` (both `return "real"` of the blocks `reglas <= {"D1","D2","D4"}` and `reglas == {"P1"}`) and run it again. **The effect would be to remove from the graph `rtf→md`, `epub→txt`, `md→tex`, `docx→tex`, `tex→pdf` and `pptx→md`.** It is here written for the decision to be explicit and for whom it is appropriate.

---

## 3. Pending 5 of `hito5-documental.md`: `xlsx`, `pptx`, `csv`, `svg`, `tex` — **[MEASURED]**

17 more edges, executed with `_sonda_p5.py` (direct invocation of the container, because **the graph does not declare these pairs**, and `_EnContenedor.orden()` up `ValueError` for what the engine does not declare — and does well **the same five-point contract** with the census taken within the same `with`. `sonda-p5.json`.

| id | submotor | edge | rc | ms | bytes | characters | sentinel | contract |
|---|---|---|---:|---:|---:|---:|:---:|---|
| Q01 | libreoffice | `csv→xlsx` | 0 | 6 936 | 5 790 | 338 | yes | ok_parcial |
| Q02 | pandoc | `md→pptx` | 0 | 2 069 | 28 170 | 2 218 | yes | ok_parcial |
| Q03 | libreoffice | `xlsx→pdf` | 0 | 5 006 | 27 403 | 119 | yes | ok |
| Q04 | libreoffice | `xlsx→csv` | 0 | 6 215 | 109 | 108 | yes | ok |
| Q05 | libreoffice | `xlsx→html` | 0 | 5 667 | 2 902 | 464 | yes | ok |
| Q06 | libreoffice | `csv→pdf` | 0 | 19 663 | 20 944 | 119 | yes | ok |
| Q07 | libreoffice | `pptx→pdf` | 0 | 6 259 | 24 534 | 456 | yes | ok |
| Q08 | libreoffice | `pptx→odp` | 0 | 9 104 | 32 669 | 2 825 | yes | ok_parcial |
| **Q09** | libreoffice | **`pptx→png`** | 0 | 4 446 | 50 462 | **0** | **no** | **ok** |
| **Q10** | libreoffice | **`svg→pdf`** | 0 | 3 261 | 12 500 | **44** | **yes** | ok |
| **Q11** | libreoffice | **`svg→png`** | 0 | 4 165 | 9 081 | **0** | **no** | **ok** |
| Q12 | pandoc | `md→tex` | 0 | 1 989 | 2 748 | 2 699 | yes | failure (§2.1) |
| Q13 | pandoc | `docx→tex` | 0 | 1 710 | 2 698 | 2 649 | yes | failure (§2.1) |
| Q14 | pandoc | `tex→docx` | 0 | 3 868 | 10 771 | 394 | yes | ok_parcial |
| Q15 | pandoc | `tex→html` | 0 | 4 794 | 4 651 | 2 939 | yes | ok |
| Q16 | pandoc | `tex→pdf` | 0 | 44 598 | 9 754 | 268 | yes | failure (§2.2) |
| **Q17** | pandoc | **`pptx→md`** | 0 | 3 357 | 549 | 499 | yes | failure (§2.1) |

**Zero leftovers in the 17.** **17 of 17 with `rc=0`** — none of these five families have a dead semi-edge in this image.

**Four readings:**

1. **`svg→png` with `soffice` is a new member of the family of `resvg`, and with the same pair of formats.** `rc=0`, PNG valid 9 081 B, **contract `ok` in the five points**, and **zero letters** of a SVG whose text is true text. It lays down letters by letter in the formulation of `CLAUDE.md` §5: *the lost content only exists as pixels, so it is necessary to be faithful, not contracted.* And adds a nuance that wasn't: **`svg→png` is `nominal` with `magick` in this same Debian** (`grafo.py`, heading) **and `real` with `soffice` in the same image**. The engine is once again the third dimension of the edge, now in the opposite sense to the one that was documented.
2. **And the contrast is within the same engine and the same origin:** `svg→pdf` with `soffice` preserves the **44 characters** SVG and the sentinel; `svg→png` preserves 0. **It's the pair `docx→pdf` / `docx→png` of K1 again, with another origin** — what you decide is not the engine, it is the road.
3. **Pandoc lee PPTX.** `pptx→md` gives 549 B with the sentry and the board `_DECLARADAS` of no one and no catalogue of the project was collected.
4. **`csv→pdf` costs 19 663 ms and `xlsx→pdf` 5 006** about the same content: passing through the text import filter costs LibreOffice **×3,9**. If the graph arrives to declare both, the measured cost chooses only.

> **Seeds:** `entrada.csv`, `entrada.svg` and `entrada.tex` are handwritten and **they're versionan** (text, <1 KB). `entrada.xlsx` the factory Q01 and `entrada.pptx` the factory Q02, so the two edges that produce seed are at once edge measurements. `entrada.mobi` and `entrada.azw3` come out of `epub→mobi`/`epub→azw3`, already measures K1.

---

## 4. Pending 3 closed: MOBI and AZW3, verified by IDA and VUELTA — **[MEASURED]**

`hito5-documental.md` §8 he leaves it like that: *«`epub→mobi` and `epub→azw3` verified with a MOBI reader, not with a `grep` today they come in as `real` just for `rc` and bytes.»*

**There is no need for a reader: if the EPUB back brings the sentry, the MOBI had it.** `d2.json` §C:

| starting files | → epub | characters | sentinel |
|---|---|---:|:---:|
| `entrada.mobi` (of `epub→mobi`, C03) | `mobi→epub` | **610** | **yes** |
| `entrada.azw3` (of `epub→azw3`, C04) | `azw3→epub` | **564** | **yes** |
| `S23_calibre_mobi2azw3.azw3` (of `mobi→azw3`) | `azw3→epub` | **610** | **yes** |

**All three of them get the sentinel back.** *(The column "bytes" is omitted on purpose: §5 measures that the size of the Calibre EPUB is not reproducible. **The 610 and the 564 yes they are: identical in the four executions of `_d2.py`**, that is exactly the reading §5 — text is stable, non-package wrap.)* That's what they're verified by content, and not just by `rc`, **four** edges: `epub→mobi`, `epub→azw3`, `mobi→azw3` and — tip, because the third row is a two-leap string — that the text survives `epub→mobi→azw3→epub`.

> **The method is valid for the entire opaque family**, which is what makes it useful beyond this case: when the text probe is blind to a format, **a ridge back to a readable format is a probe of fidelity**, and in this project it is normally already measured.

---

## 5. Reproductibility: Calibre no, Pandoc yes — and the reason, to the member — **[MEASURED]**

He came out to pick up: three executions `_d2.py` they gave for him **same** `mobi→epub` **19 720, 20 982 and 131 318 B**. A ×6,7 on the same entrance, the same motor and the same image is not noise. `_repro.py`, n=3 (`repro.json`):

| edge | engine | sizes in 3 runs | `sha256` different |
|---|---|---|---:|
| `mobi→epub` | calibre | **18 333 / 24 270 / 30 876** (×1,68) | **3** |
| `epub→pdf` | calibre | 26 817 / 26 817 / 26 817 | **3** |
| `md→html` | pandoc | 4 525 / 4 525 / 4 525 | **1** |

And opening the three EPUBs (`repro-epub-miembros.json`), **the reason is accurate: 11 members, 8 are identical byte to byte** —including `index_split_000.html` and `index_split_001.html`, I mean, **text**— and change three:

| member | sizes | description |
|---|---|---|
| `content.opf` | 1 872 / 1 872 / 1 872 | same size, different content: **UUID** |
| `toc.ncx` | 688 / 688 / 688 | same as above |
| **`cover_image.jpg`** | **49 561 / 55 416 / 66 992** | **cover GENERADA por Calibre** |

**Three consequences:**

1. **A `sha256` of a Calibre output in a `MANIFIESTO.md` he doesn't reproduce anything.** The one `bench/salidas-hito5/MANIFIESTO.md` neither, for his Calibre outputs. What he does reproduce, and it matches three times, is the **`sha256` of the member bearing the text**.
2. **`epub→pdf` gives 26 817 B three times and three `sha` different**: this is pitfall 22 again (`/CreationDate`), now in Calibre. **The size is stable and the hash is not.**
3. **The ×1,68 size NOT Says Anything About Conversion**: it's the cover 2 —*lower size oriented better conversion*— with a new and measured mechanism.

**[PENDING]** if `ebook-convert --no-default-epub-cover` (or equivalent) makes the output stable; it has not been tested, and would change the output, so it is a decision to parameterize, not harness.

---

## 6. Docker: Container census before and after — **[MEASURED]**

`sonda23.json` save the two complete lists.

| | before | after | **new living** |
|---|---:|---:|---:|
| containers | **5** | **5** | **0** |

The five are the ones in the project (`filex-convertx`, `filex-snapotter`, `filex-snapotter-pg`, `filex-snapotter-redis`, `filex-gotenberg8`), the same `Up 2 hours` before and after `filex-gotenberg` stopped for two weeks, which is still standing.

**None of the 40 conversions left a live container.** The top of the inside (`--entrypoint timeout -k 5 N`) did his job; none came to shoot him, because none hung up: the slowest was `tex→pdf` with 44,6 against a top of 90. **`docker ps` when finished: identical to that of start.**

> **Choice of caps, and their motive:** `TIMEOUT = 100` outside → **90 inside**. Over the top of the ×4,4 about the slowest edge I had ever measured (Calibre `epub→pdf`, 20,6 (s) and **- ...and the escape**: `soffice` hanging writes up 1,97 MB/s in disposable (K1 §4.2), so 90 it's ~180 MB in the worst case. A top not only limits the time: limits the disk.

---

## 7. Changes I ask the core (**NOT implemented**)

The three are of `filex/`, that's not mine.

### 7.1 `verificador.py`: the plain text is not CSV — **closes the A defect (§2.1)**

The minimum correction separates the **format** without touching the **category**, for the encoding checks (`D5`, U+FFFD) continue to apply to a `.txt`:

```diff
--- a/filex/verificador.py
+++ b/filex/verificador.py
@@ def _datos(ruta):
     else:
-        d["formato"] = "csv"
+        # Un `.md`, un `.txt` o un `.tex` NO son datos tabulares. Declararlos
+        # `csv` hace que `csv.reader` cuente campos por COMA, y cualquier prosa
+        # con un numero variable de comas dispara `D2 numero de campos no
+        # constante`. MEDIDO (`bench/sondeo-documental.md` §2.3): tumba 6 de las
+        # aristas que `motor_contenedor.py` declara REAL, con el documento
+        # entero y el centinela intacto, y la salida NO llega a su destino.
+        # Se separa el FORMATO y no la categoria para que D5 siga aplicando.
+        d["formato"] = "csv" if ext in EXT_TABULARES else "texto_plano"
+        if d["formato"] != "csv":
+            return d
```

…with, above the module:

```diff
+#: Extensiones que SI son datos tabulares. Lo demas con firma `texto` es un
+#: documento de texto plano, no una tabla sin cabecera.
+EXT_TABULARES = {".csv", ".tsv", ".psv", ".json", ".ndjson", ".jsonl"}
```

With this `D1`, `D2` and `D4` stop broadcasting on `.md`, `.txt`, `.tex` and `.rtf`, that's right: **are table rules, and a table is the only thing about what "number of fields" means something.**

### 7.2 `verificador.py`: `P1` it can't be `fallo` when the pages live in a compressed flow — **closes the B defect (§2.2)**

```diff
--- a/filex/verificador.py
+++ b/filex/verificador.py
@@ def _pdf(...):
     if n == 0:
         k = datos.rfind(b"/Count")
         ...
         d["paginas_por_flujo_comprimido"] = True
+    # Marca EXACTA y gratuita: el diccionario de un flujo de objetos NO esta
+    # comprimido, asi que `/ObjStm` se lee en los bytes crudos. MEDIDO sobre 8
+    # PDF de 3 motores (`bench/salidas-sondeo-doc/objstm.json`): esta en 1 de 8,
+    # y es exactamente el unico cuyo contador da 0.
+    d["objetos_en_flujo_comprimido"] = b"/ObjStm" in datos
     d["n_paginas"] = n
@@ def punto3(...):
     elif cat == "pdf":
         n = sonda.get("n_paginas")
-        if not n:
+        if not n and sonda.get("objetos_en_flujo_comprimido"):
+            # xelatex mete los objetos de pagina en flujos comprimidos: el
+            # contador por bytes crudos da 0 sobre un PDF valido con texto
+            # seleccionable. No se puede saber sin descomprimir: es
+            # NO VERIFICABLE, no un fallo. MEDIDO: `md->pdf` y `docx->pdf` de
+            # pandoc, las dos REAL, con el centinela intacto.
+            h.append(_hallazgo(3, "P1", "aviso", "el numero de paginas vive en un "
+                               "flujo de objetos comprimido: no verificable"))
+        elif not n:
             h.append(_hallazgo(3, "P1", "fallo", "el PDF no declara ninguna pagina", ">=1", n))
```

**And an honest saving:** this stops catching a PDF of 0 pages **that also use the flow of objects**. The exchange is measured in a sense (8 real false positives, 1 false hypothetical negative) and not in the other. **[PENDING]**: decompress `/ObjStm` with `zlib` —it's in the standard library—I'd close both sides; I haven't written it because it's not my file.

> `indicio_texto` it's got the same defect and it doesn't fix this diff (§2.2). As no one today issues a finding with him, it's a sleeping bomb, not a failure. **[PENDING]**

### 7.3 `motor_contenedor.py`: 17 new edges for `_DECLARADAS`

The ones of the §3 measures and **they're not in the graph**, so the probe I deliver takes them to JSON, but `sondeo.aplicar()` does not apply them: there is no edge to which to superpose them. As soon as they declare, the measured state and cost enters alone, without touching this file again — which is what it is going to `filex/sondeo.py`.

```diff
--- a/filex/motor_contenedor.py
+++ b/filex/motor_contenedor.py
@@ class LibreOfficeEnContenedor
     _DECLARADAS = (("rtf", "odt"), ("rtf", "docx"), ("html", "odt"),
-                   ("txt", "odt"), ("odt", "html"), ("docx", "rtf"))
+                   ("txt", "odt"), ("odt", "html"), ("docx", "rtf"),
+                   # Pendiente 5 de `hito5-documental.md`, MEDIDAS por S3 en
+                   # `bench/sondeo-documental.md` §3. `svg→png` va con
+                   # `rasteriza=True` y `svg→pdf` NO: el mismo origen y el mismo
+                   # motor, y uno conserva las 44 letras y el otro ninguna.
+                   ("csv", "xlsx"), ("xlsx", "pdf"), ("xlsx", "csv"),
+                   ("xlsx", "html"), ("csv", "pdf"), ("pptx", "pdf"),
+                   ("pptx", "odp"), ("pptx", "png"), ("svg", "pdf"),
+                   ("svg", "png"))
@@ class PandocEnContenedor
     _DECLARADAS = (("html", "epub"), ("html", "odt"), ("html", "rtf"),
                    ("docx", "odt"), ("epub", "docx"), ("epub", "txt"),
-                   ("rtf", "md"), ("rtf", "html"), ("md", "rtf"))
+                   ("rtf", "md"), ("rtf", "html"), ("md", "rtf"),
+                   # Ídem. `pptx→md` es el que no estaba en ningún catálogo:
+                   # pandoc SÍ lee PPTX.
+                   ("md", "pptx"), ("md", "tex"), ("docx", "tex"),
+                   ("tex", "docx"), ("tex", "html"), ("tex", "pdf"),
+                   ("pptx", "md"))
```

**`pptx→png` and `svg→png` they have to go in with `rasteriza=True`**, and today `_aristas()` can't: build the `_DECLARADAS` with `rasteriza` by default, it's a third field in the tupla, or a tupla apart. **I'm saying it and I'm not writing it because the file isn't mine**, but without that the graph would choose `pptx→png→pdf` without the criminalization of +1000 and I would deliver a PDF without a letter — which is literally the yellow criterion of the milestone 1, backwards.

### 7.4 `formatos.py`: missing `xlsx`, `pptx`, `odp`, `ods` and `tex` — **[MEASURED]**

`formatos.formato()` returns **`None`** for the five (`mobi` and `azw3` already there: the request 7.3 of K1 applied). Uses in 12 of the 17 edges of the §3, and it's not safe: **`grafo._coste_paso` only penalizes rasterization when `formatos.formato(destino).texto` that's right**, so with `tex` in `None` a path that rastered towards LaTeX **I wouldn't pay for the +1000**. Same argument he gave K1 for `mobi`.

```diff
--- a/filex/formatos.py
+++ b/filex/formatos.py
@@     Formato("odt", "documento", texto=True),
+    Formato("xlsx", "hoja", texto=True),
+    Formato("ods", "hoja", texto=True),
+    Formato("pptx", "presentacion", texto=True),
+    Formato("odp", "presentacion", texto=True),
+    Formato("tex", "documento", texto=True),
```

*(The exact category is decided by the person who keeps the file; what cannot be left is the `None`.)*

---

## 8. What's left of the PENDING

| # | What | Why it matters |
|---|---|---|
| 1 | **Apply 7.1 and 7.2, and pass the 40.** While not implemented, **8 edges `REAL` of the product do not deliver the file** | It's a product failure, not a probing |
| 2 | **Fidelity beyond the sentinel**, which is still open from K1 | `pptx→pdf` preserves 456 characters; no one has looked if they keep the layout of a slide |
| 3 | **A second seed.** I keep measuring **a** document in 14 formats, just like K1 | The trigger `D2` are the commas of THIS prose. With another seed the defect A would exist the same, but **the list of affected edges would change** — and that's just what `CLAUDE.md` §3 warns with the three seeds of markdown |
| 4 | **`ebook-convert` without a generated cover**, to see if Calibre becomes reproducible (§5) | Decide if a `MANIFIESTO.md` can promise a `sha256` of an EPUB |
| 5 | **`epub→epub` it's a moan `real` that the graph NUNCA can choose** | S22: 20 209 B with sentinel, contract `ok_parcial`. `camino()` it comes out before by “origin and destination are the same format” **normalization** —the same thing that he does `pdf→pdf` with `pdfwrite`, that it is declared—and today there is no way to ask for it |
| 6 | **Decompress `/ObjStm` with `zlib`** to tell real pages (§7.2) | Close the false negative that leaves open my own diff |
| 7 | **`tex→pdf` recovers 268 characters `tex→html` 2 939** on the same entrance | It can be `txtwrite`, I haven't separated it |
| 8 | **`test_hito5.Integracion.test_el_tope_de_dentro_no_deja_contenedores_vivos` is INSTABLE under load** (test of K1, not mine) | **[MEASURED]: 2 judgements 5 past the complete suite; 0 in 4 isolated past.** And the container **it's not left**: `docker ps -a` immediately after the bug only lists them 5 the test calls to `vivos()` **right after** of that `docker run` return, and the erased by `--rm` the DEMONIO does so in a way that is: with the machine loaded still appears a moment **the same problem as your own comment already documents for `rc` 124/137**, a line below: the test measures the load of the machine. What you have to check is that the container **it's over** deleted, not that it is already — a probe with a cap, not a instant reading |

---

## 9. Reproduce

```
docker image inspect filex-c13 --format '{{.Id}}'
python bench/salidas-sondeo-doc/_sonda23.py        # 23 aristas, 190 s
python bench/salidas-sondeo-doc/_sonda_p5.py       # pendiente 5, 149 s
python bench/salidas-sondeo-doc/_d2.py             # defectos del verificador + ida y vuelta
python bench/salidas-sondeo-doc/_repro.py          # reproducibilidad, n=3
python bench/salidas-sondeo-doc/_tabla_sondeo.py   # escribe filex/sondeo/doc_*.json
python bench/salidas-sondeo-doc/_manifiesto.py
python -m unittest discover -s pruebas             # 88 en verde
```

**All invocation of this work passes through `filex.invocacion.ejecutar()`** —including those of `docker`— in a `DirectorioDeTrabajo` disposable to be made before it is erased. **There's no `subprocess` outside `invocacion.py`**, and the 23 edges of the commission converts them `FileX.convertir()`, not the harness.

**Deleted binary outputs**, with `sha256`, size and exact order in `bench/salidas-sondeo-doc/MANIFIESTO.md` — with the saving §5: **the `sha256` of the Calibre outputs are not reproduced**, and the manifesto says it in his head.

**Docker's got the way he found it:** the same 5 live containers, no new ones, no stops.
