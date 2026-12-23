# Milestone 5 · Containerized document conversion

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/hito5-documental.md)

**Agent K1 · 22 August 2026 · project machine (Windows 10, RTX 3060, Docker 29.4.3 + WSL2)**

Incargo: build `filex/motor_contenedor.py`, to demonstrate the yellow criterion of the milestone 1, and say what has been executed and what not.

Code handed over: `filex/motor_contenedor.py`, `pruebas/test_hito5.py` (25 tests), `bench/salidas-hito5/` (6 test harnesses + 5 `.json` + `MANIFIESTO.md`). **No files from another agent have been touched.** The changes I need from the core are in §7 with his exact diff and **not implemented**.

**All figures in this report are out of `bench/salidas-hito5/*.json`.** Each statement is marked **[MEASURED]** or **[PENDING]**.

---

## 0. Summary: what changes

| | Before the milestone 5 | After |
|---|---:|---:|
| Graphists | 156 | **215** |
| Edges `real` (executed) | 24 | **57** |
| Achievable destinations from `docx` | **0** | **17** |
| Achievable destinations from `epub` | **0** | **17** |
| Achievable destinations from `md` | **0** | **17** |
| Green tests | 32 | **57** |

**[MEASURED]** — `python -m filex motores` and `filex.nucleo.FileX().grafo`.

**Six findings, and three are refutations:**

1. **`filex-convertx` It's NOT an image: it's a container.** `CLAUDE.md` §2 and `bench/aristas-nominales.md` §8 they call it "the image `filex-convertx`»; `docker image inspect filex-convertx` returns **`No such image`** (§2). **REFUTES a line of `CLAUDE.md`.**
2. **`soffice --convert-to txt:Text` about a DOCX hangs and writes 471 859 200 B `.tmp` in the `cwd`.** It's the point case 5 more expensive than the project has measured, and **none of the two files that leaves is called the output** (§4).
3. **Putting time measured as a cost of edge makes the graph choose worse.** Cost in seconds, `docx→pdf` it solves as `docx→html→pdf`: **half time and worse conversion**. **REFUTES my own first version** (§6).
4. **The mechanism that explains the rejection of rasterization works, and `TOPE_CANDIDATOS = 8` cover it up.** With only LibreOffice there is already **seven** pathways `docx→pdf` which retains the text; the one that rasterizes costs `+1000` and never enters the list (§5.3). **REFUTES «the milestone 5 enough to close the yellow criterion»**: a change of three lines is also needed `grafo.py`.
5. **The five-point contract gives `ok` to the TWO half of the pair.** The PDF rastered —14 851 B, zero characters— passes the five points. It’s a new member of the family `resvg` (§5.2).
6. **Kill the `docker run` DO NOT kill the container.** Three `soffice` hanged survived **37 minutes** to the `taskkill /F /T` of `invocacion.py` and the `--rm`; and like R18 had erased the origin of bind mount below, **`docker rm -f` he couldn't with them the first one** (§4.4). **REFUTES `invocacion.ejecutar()` be a top for a container engine.** Fixed inside `motor_contenedor.py` and verified.

---

## 1. What's been executed, and what's not

**36 candidates, one by one** in its own disposable directory, with census, 22/08 between the 08:33 and the 08:43. `bench/salidas-hito5/sonda.json` guard of each: `argv` complete, `rc`, ms, bytes, `sha256`, census of the point 5, recovered characters and if the sentinel survived `FILEXSENTINELA7743`.

| Submotor | Executed | `real` | `nominal` | `sin_sondear` (declared, **not executed**) |
|---|---:|---:|---:|---:|
| LibreOffice (`soffice`) | 12 | **10** | **2** | 6 |
| Pandoc | 15 | **15** | 0 | 9 |
| Calibre (`ebook-convert`) | 9 | **8** | **1** | 8 |
| **Total** | **36** | **33** | **3** | **23** |

**The criterion of `real` it's mechanical and it's in `_tabla.py`, not handwritten:** `rc == 0`, the output exists **and the sentinel survives**. Tables of `filex/motor_contenedor.py` are generated from the JSON with `python bench/salidas-hito5/_tabla.py`; no entry has been typed.

> **Where the criterion cannot be applied, and is said to be:** in `epub→mobi` and `epub→azw3` text probe is **blind** — MOBI and AZW3 compress the text (PalmDoc/LZ77) and the sentinel does not appear literal in the binary even if the book is whole `real` **just for `rc` and bytes**, and it is noted. **[PENDING]** check them with a MOBI reader.

**The 23 `sin_sondear` they're deliberately few.** LibreOffice declares 132 extensions and Calibre 26 by entry 20 output: Turning them to the graph would be exactly the fault that this project measures in others — the 41,0 % of nominal edges, the ones that are **import filter** already measured with another export filter (`rtf→odt` when `rtf→pdf` works), and the graph adds to them `+2,0` so that they never go forward to a measure.

---

## 2. The environment: two hours of Docker, and a refutation

### 2.1 Docker Desktop was standing and late 45 minutes to get back — **[MEASURED]**

When you start: `npipe:////./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified`. Relauncing him left the devil **hung on `starting` during 11 min 49 s**, with the CLI back `HTTP 500` and this message in `com.docker.backend.exe.log`:

```
[com.docker.backend.exe.enginedependencies] still waiting for init control API
to respond after 11m49.8626207s
```

What was proved, in order, and what he gave:

| I'm trying to try | Result |
|---|---|
| `Docker Desktop.exe` (normal) | **hung on `starting`**, 500 all over the API |
| `docker desktop restart` | **`✗ Failed to stop Docker Desktop … context deadline exceeded`** — his own CLI can't stop him |
| `wsl --terminate docker-desktop` | rc=0, **and it doesn't fix anything**: the process hung is the backend of Windows, not the VM |
| `docker desktop stop` + `start` | same as above: `Failed to stop`, and `start` responds «already running» |
| `taskkill /F /T /IM com.docker.backend.exe` + `wsl --terminate docker-desktop` + relaunch | **it worked**: `SessionID` new and the engine up |

**Lesson with number: the `Status: starting` Docker Desktop has no own tope.** It was 45 minutes saying “breaking». **Any probe waiting for Docker to be ready needs his own tope**, exactly as the noise witnesses `CLAUDE.md` §3. In `motor_contenedor.py` that's the one `TIMEOUT_SONDA = 45 s` and `TIMEOUT_SONDA_IMAGEN = 120 s`.

**And a detail that changes the code of the probe:** Docker Desktop **half to start respond `HTTP 500` with `rc=0`**. Look at the output code `docker version` it's not enough; you have to look at the output **it's not empty**. It's like that in `entorno()`.

### 2.2 REFUTED: `filex-convertx` it's not an image — **[MEASURED]**

```
$ docker image inspect filex-convertx --format '{{.Id}}'
Error response from daemon: No such image: filex-convertx:latest

$ docker ps --format '{{.Names}}\t{{.Image}}'
filex-convertx    ghcr.io/c4illin/convertx:latest
```

`filex-convertx` is **the name of the container**; the image is `ghcr.io/c4illin/convertx:latest`. And there's a third, better: **`filex-c13`** (5,78 GB), which is the same with `qpdf` and `tesseract` on top of the top (`bench/salidas-invocacion/Dockerfile.c13`). The engine test **in order** and use the first one to exist — `FILEX_IMAGEN_DOC` the overwritten.

**All the measured here is about `filex-c13`, `sha256:6d359bad483e…`**, that's the one `build` who carry the 59 edges.

### 2.3 The binary, probe within the image — **[MEASURED]**

`command -v` inside `filex-c13`: `soffice`, `pandoc`, `ebook-convert`, `qpdf`, `tesseract`, `magick`, `gs`, `inkscape`, `resvg` — **the nine present**. Confirm `CLAUDE.md` §2 and add that `filex-c13` **yes** bring the two missing.

**It does not deduce from here: it is probed in each startup and cachea by image ID** (`%TEMP%/filex-sonda-contenedor.json`). If the image changes, the ID changes and the probe repeats itself **a container startup: 864 ms** (median n=9, §3.2).

### 2.4 `--entrypoint` it's not optional — **[MEASURED]**

The image brings `ENTRYPOINT ["bun","run","dist/src/index.js"]` and `WorkingDir /app`. Without replacing it, the order is passed **as arguments to the ConvertX web application**:

```
$ docker run --rm ... -w /trabajo filex-c13 sh -c '...'
error: Module not found "dist/src/index.js"
```

It's the case of book *«to sound capacities in execution, not to deduce them»*: the `docker run image cmd` manual **does not work with this image**, and the error does not mention the entrypoint anywhere.

---

## 3. Cost

### 3.1 The 36, with n=1 — **[MEASURED]**

Extract; full table with `sha256` and the exact order is in `bench/salidas-hito5/MANIFIESTO.md`.

| id | submotor | edge | rc | ms | bytes | characters | sentinel |
|---|---|---|---:|---:|---:|---:|:---:|
| L01 | LibreOffice | `docx→pdf` | 0 | 6 339 | 22 820 | 456 | yes |
| L02 | LibreOffice | `odt→pdf` | 0 | 4 181 | 31 976 | 456 | yes |
| L04 | LibreOffice | `html→pdf` | 0 | 2 167 | 32 807 | 456 | yes |
| L09 | LibreOffice | `docx→png` | 0 | 5 746 | 38 798 | **0** | **no** |
| **L10** | LibreOffice | **`epub→pdf`** | **1** | 7 894 | 0 | 0 | no |
| **L11** | LibreOffice | **`docx→txt`** | **1** | **240 228** | 0 | 0 | no |
| L12 | LibreOffice | `odt→txt` | 0 | 10 433 | 458 | 456 | yes |
| P02 | Pandoc | `md→html` | 0 | 1 407 | 4 525 | 3 131 | yes |
| P11 | Pandoc | `md→pdf` (xelatex) | 0 | 12 414 | 10 370 | 456 | yes |
| P12 | Pandoc | `docx→pdf` (xelatex) | 0 | 7 242 | 8 163 | 456 | yes |
| **C01** | Calibre | **`epub→pdf`** | **0** | 17 652 | **26 817** | 456 | **yes** |
| **C06** | Calibre | **`epub→html`** | **1** | 2 073 | 0 | 0 | no |
| C09 | Calibre | `docx→pdf` | 0 | 10 152 | 19 896 | 456 | yes |

**Pandoc is the cheapest of the stratum: 12 of its 15 edges come down from 2,5 s.** LibreOffice is between 2,2 and 10,4 and Calibre between 4,9 and 20,6.

### 3.2 The four that decide the milestone, with n=9 — **[MEASURED]**

`bench/salidas-hito5/medianas.json`. **Tanda tagged `SUCIA`** (active remote desktop session on purpose: it is structural, `CLAUDE.md` §3).

| case | submotor | edge | median=9 |
|---|---|---|---:|
| `_vacio` | — | **startup of container in vacuum** | **864 ms** |
| P01 | Pandoc | `md→docx` | 3 288 ms |
| L09 | LibreOffice | `docx→png` | 4 602 ms |
| L01 | LibreOffice | `docx→pdf` | 6 523 ms |
| C01 | Calibre | `epub→pdf` | 20 615 ms |

**The design data is in the front row: the container border costs 864 ms, that is the 13,2 % of a `docx→pdf` and the 4,2 % of a `epub→pdf`.** The rest is the engine. **Don't you have to optimize the `docker run`: we need to optimize Calibre, or not call it.**

> **Noise witnesses, both of you** (`CLAUDE.md` §3): drift **0,97** (loop monohilo, 59,9 → 58,0 (ms) and level **66,0 → 63,9 ms** (`ffprobe -version`, with his own top 20 s, not exhausted). Tanda cleans for both, and **`SUCIA` equal** by remote session. **Absolute figures are not comparable to those of other tandas; those relative within it, yes.**

> **And an honest saving on comparison with the 21/08:** `bench/aristas-nominales.md` §8.1 myself `epub→pdf` with Calibre in **7 045 ms** by `docker exec` about a container already alive; here it comes **20 615 ms** by `docker run`. **They are not the same measure and cannot be compared like this.** What is comparable, and it matches, is **the result**: 26 817 Exactly B and the sentinel.

---

## 4. Point 5, and why the container is not a hole in the contract

### 4.1 The decision: `docker run` with bind mount, no `docker exec` + `docker cp`

`docker exec` on the container already lifted would force `docker cp` back and forth — three processes per conversion — and, above all, **I'd kill the fifth point of the contract**: `docker cp` bring what's named to him, so what the engine wrote more inside the container **I'd never see it**.

With `docker run` and `--mount type=bind,source=<desechable>,target=/trabajo`, **the disposable directory of the host ES `/trabajo` of the container**. The census `trabajo.py` see what the engine wrote, there's the engine where it is. **Point 5 survives the container's border because the border crosses with a mount and not with a copy.**

### 4.2 And it's not theoretical: 471 859 200 B — **[MEASURED]**

`soffice --headless --convert-to txt:Text` on `entrada.docx` (1 354 B):

| I'm trying to try | timeout | rc | disposable census |
|---|---:|---:|---|
| L11 (complete probation) | 240 s | 1, **timed out** | `.~lock.salida.txt#` 70 B · `lu2714hzc.tmp` **471 859 200 B** |
| X1 (confirmation) | 60 s | 1, **timed out** | `.~lock.salida.txt#` 70 B · `lu281cznl.tmp` **93 065 216 B** |
| X2 (`--convert-to txt` without filter) | 60 s | 1, **timed out** | `.~lock.salida.txt#` 70 B · `lu271e8p3.tmp` **89 882 624 B** |
| X3 (**the same filter on ODT**) | 60 s | **0**, 6 214 ms | **empty** — 458 B of output, untouched sentinel |

`bench/salidas-hito5/sonda-txt.json`.

**Four things read from that table:**

1. **It's not a big output: it's a leak, and it speeds up.** With four observations —8,0 MB to the 20 s, 89,9 and 93,1 MB to the 60, 471,9 MB to the 240— the rhythm goes **0,40 to 1,97 MB/s** and **it's not constant**. Without a hit, fill the disk.
2. **It's not the filter name.** `txt:Text` and `txt` they give the same thing.
3. **It's not fate.** `odt→txt` with the same order it takes 6,2 and it goes well. **It is the DOCX import filter that breaks to flat text.**
4. **None of the two files are called the output.** Point 4 of the contract (order = obtained) does not see them; the point 5 yes. **With `docker cp` I wouldn't have seen any.**

> **And the graph arrives just like the destination:** `docx→txt` it's marked `nominal`, and the orchestrator solves **`docx→odt→txt`** with two edges `real`. It's exactly the thesis of the milestone 1: *reach is easy, choosing well not.*

### 4.3 Confinement on the edge of the container — **[MEASURED]**

Three decisions, and all three are tested in `pruebas/test_hito5.py::Invocacion`:

* **The entry is mounted file to file and read only.** Riding your parent directory would teach the container everything that was next to you. Checked out: `echo x >> /ent/salida.md` → `Read-only file system`.
* **`--network none`.** None of the three engines need a network to convert a local document.
* **`--mount` and no `-v`**, because a Windows route carries `D:` and `-v` part by `:`. The price: `--mount` separates your choices by commas and **he doesn't eslayer**, so a comma route is rejected instead of riding something else.

> **Tool pitfall, new:** in Git Bash, `-w /trabajo` becomes `-w 'C:/Program Files/Git/trabajo'` and `docker` returns *«the working directory ... is invalid»*. It's necessary `MSYS_NO_PATHCONV=1` **to try hand**. **The code doesn't go through**, because `invocacion.ejecutar()` does not use shell — which is another argument in favor of the rule.

### 4.4 And the find that only appears when it comes to picking up: **kill `docker run` he doesn't kill the container** — **[MEASURED]**

When it finished everything and list the containers to leave the machine as it was:

```
$ docker ps --format '{{.Names}}|{{.Image}}|{{.Status}}|{{.Command}}'
stupefied_engelbart|filex-c13|Up 29 minutes|"soffice --headless …"
silly_carver       |filex-c13|Up 30 minutes|"soffice --headless …"
happy_driscoll     |filex-c13|Up 37 minutes|"soffice --headless …"
```

**Are L11, X1 and X2: all three `docx→txt` hung.** `invocacion.ejecutar()` I had exhausted his timeout and called `_matar_arbol()` —`taskkill /F /T` on the IDP— **half an hour ago**. And they were wearing `--rm`.

**`docker run` is a CLIENTE of the API. The process lives in the demon.** Killing the client leaves the container running, and `--rm` just shoot when the container **for**, something that had not happened.

**And there's a second half, worse, that's born of combining R18 with bind mount:**

```
$ docker exec e5f1b9516da6 ls -la /trabajo
ls: cannot access '/trabajo': No such file or directory

$ docker rm -f e5f1b9516da6
Error response from daemon: cannot remove container "e5f1b9516da6":
could not kill container: tried to kill container, but did not receive an exit event
```

When `nucleo._un_salto` finish, his `finally` call `t.cerrar()` and **R18 erase the disposable** — that's the one **origin of bind mount of a container that remains alive**. The assembly disappears under it and the container remains in a state of which **`docker rm -f` he doesn't get it out of the first one**. *(He did get it out: the order returned error and the removal was completed only about a minute later. **[MEASURED]**)*

**Three consequences, and the first is a rule:**

1. **The top of a container engine has to be INSIDE of the container.** `invocacion.ejecutar()` it's a top for the client, not for the engine `CLAUDE.md` §3 already warned —*«these engines leave orphans alive 13 minutes»*— **with a new aggravation: here the orphan sees it `taskkill`, because it's not on Windows.**
2. **The disassembly order matters: stop the container, and then delete.** Clear first leaves the container in a state that it costs to get it out.
3. **The probe of §1 found this because he didn't carry the cap inside.** It's like this on purpose and it's left like that: `_sonda.py` is the record of what was measured, and what was measured includes the failure. **The product does.**

**The arrangement, inside `filex/motor_contenedor.py`:** the entrypoint stops being the engine and becomes `timeout -k 5 110` of choreutils (9.10, probed inside the image). Kill the engine from the inside, the container comes with `rc=124` and `--rm` cleans it up. `TIMEOUT_DENTRO = 110` is **below** of `invocacion.TIMEOUT_POR_DEFECTO = 120` on purpose: the inside has to shoot first.

Verified with the real hanging motor (`bench/salidas-hito5/tope.json`, and `pruebas/test_hito5.py::test_el_tope_de_dentro_no_deja_contenedores_vivos`):

| | result |
|---|---|
| cap inside / top off | 20 s / 120 s |
| `rc` | **124** (GNU `timeout` fired) |
| `agotado` by `invocacion` | **no** — he didn't give her time |
| real time | **24 532 ms** for a cap 20 s |
| **new containers alive when returning** | **none** |
| census of the point 5 | `.~lock.salida.txt#` 70 B · `lu292ks5t.tmp` 8 015 872 B |

> **The 4,5 more are the `-k 5`: LibreOffice hanging ignores the SIGTERM and it takes the KILL.** A `timeout` without `-k` I wouldn't have killed anything. **[MEASURED]**

---

## 5. The yellow criterion of the milestone 1

`PLAN-ORQUESTADOR.md` §7 leave it open: *«the comparative rejection cannot be shown here: with FFmpeg, ImageMagick and Ghostscript there are no two formats where they compete a path that preserves the text and another that rasterizes it»*.

### 5.1 The pair exists, and with the same binary on both sides — **[MEASURED]**

```
soffice --headless --convert-to pdf --outdir /trabajo /ent/salida.docx
soffice --headless --convert-to png --outdir /trabajo /ent/salida.docx
```

Same engine, same version, same input, same machine. **The difference is not in the engine quality: it is on the road.**

### 5.2 The two paths, made true by the core — **[MEASURED]**

`bench/salidas-hito5/camino.json`, generated by `_camino.py`, who calls `FileX.convertir()` — not the probe:

| road | ok | ms | bytes | characters | sentinel | **contract** |
|---|:---:|---:|---:|---:|:---:|---|
| **A · `docx→pdf`** (LibreOffice) | yes | 8 812 | 22 820 | **456** | **yes** | `ok` 6/6 |
| **B · `docx→png→pdf`** (LibreOffice + ImageMagick) | yes | **8 030** | 14 851 | **0** | **no** | **`ok` 6/6** |

**Three readings, and the third is the important one:**

1. **The path that destroys the text is the most RAPID** (8 030 compared with 8 812 ms). An orchestrator who optimises time chooses the bad.
2. **Rasterized PDF is valid.** Correct firm, correct geometry, 14 851 B, opens.
3. **The five-point contract gives you `ok`.** The five **new member of the family of `resvg`** (`bench/contrato-quinto-punto.md` §4.4, «at least five members and the contract catches one”) and fits exactly in its formulation: *the lost content only exists as pixels, so it is necessary to be faithful, not contracted.* **The only thing that separates A from B is GRAFO**, who refuses to take B.

### 5.3 The mechanism works... and the top covers it — **[MEASURED]**

With the minimum graph of three edges **actual** (`docx→pdf`, `docx→png`, `png→pdf`) the graph chooses A **and explains the rejection of B**: *«rasteriza en 'docx→png [doc_libreoffice]' and 'pdf' supports text: the result would have the correct geometry and not a selectable letter»*. `pruebas/test_hito5.py::ElegirBienConAristasREALES`.

**With the entire graph, the choice remains correct and the explanation disappears.** And not for lack of engines:

```
docx → pdf              (LibreOffice)   ← elegido, coste 1,065
docx → html → pdf                       ← rechazado, "válido pero más caro"
docx → odt  → pdf                       ← rechazado, "válido pero más caro"
docx → rtf  → pdf                       ← rechazado, "válido pero más caro"
docx → odt  → txt → pdf                 ← rechazado, "válido pero más caro"
docx → odt  → html → pdf                ← rechazado, "válido pero más caro"
docx → html → odt → pdf                 ← rechazado, "válido pero más caro"
docx → html → odt → txt → pdf           ← rechazado, "válido pero más caro"
docx → png  → pdf                       ← NO APARECE
```

`Grafo.TOPE_CANDIDATOS = 8` preserves **the eight cheapest**, and a path that rasterizes costs `+1000`: is **always** the last. **With only LibreOffice there are seven paths that keep the text.** As soon as there are eight, the rejection to be explained is just the one that the cap throws.

> **This REFUTAs the premise of the commission.** «With the documentary engine the yellow criterion can be demonstrated» is **truth in half**: half *«choose well»* is demonstrated today and is tested; half *«and says why»* also needs **three lines in `grafo.py`** (§7.2). It is written as test in green —`test_con_el_grafo_entero_el_rechazo_deja_de_explicarse`— with the instruction to erase it when the core reserves the gap.

### 5.4 And the criterion that "discriminates really»: `epub→pdf` — **[MEASURED]**

```
$ python -m filex plan a.epub b.pdf
CAMINO (1 salto(s), coste 1.2):
  epub → pdf
      1. epub→pdf [doc_calibre]
```

| Via | Result |
|---|---|
| `soffice --headless --convert-to pdf entrada.epub` | **rc=1**, no output, `Error: source file could not be loaded` |
| `ebook-convert entrada.epub salida.pdf` | **rc=0**, **26 817 B** —the same number that another agent measured 21/08 with another invocation—, 456 characters, sentinel and board `AX-1` |

**Confirmed, not refuted.** LibreOffice exportes EPUB and it doesn't matter `REAL` in `CalibreEnContenedor` and `NOMINAL` in `LibreOfficeEnContenedor`, and a motif `nominal` **comes out of the graph** (`_coste_paso` the infinite sum: the orchestrator cannot choose it or by accident. It is tested at both levels —planning and conversion with sentinel — in `pruebas/test_hito5.py::Integracion`.

**And with that, `epub→png` and `epub→docx` they stop being unreachable:** `filex plan a.epub b.png` resolves `epub→docx→png` in two steps. `bench/fidelidad-caminos.md` §1.4 he killed them; what was dead was the choice of engine.

---

## 6. REFUTATION of my own first version: the cost cannot be the time

The first version of `_tabla.py` I'd say **the second measured** as a cost of edge. It seemed the most honest — a measured figure instead of a constant — and **gives a worse choice. [MEASURED]**

```
$ python -m filex plan a.docx b.pdf        # con coste = segundos
CAMINO (2 salto(s), coste 3.2):
  docx → html → pdf
      1. docx→html [doc_pandoc]        1,0 s
      2. html→pdf  [doc_libreoffice]   2,2 s

DESCARTADO  docx → pdf
  porque más corto, pero pierde más información
```

**It's half the time (3,2 compared with 6,5) and worse conversion:** pass a DOCX by HTML throws the machetation. The graph does not know because **nobody has given a price to the leap of more**.

Correction: **`coste = 1,0 + ms / 100 000`** — A step is worth 1,0 and a second measured is worth 0,01. With that the number of steps is sent back (which is the convention of the native motors, all of them between 1,0 and 1,2) and **the time decides between motors that make the SAME arista**, which is right where time is the right variable:

| `docx→pdf` | median | cost |
|---|---:|---:|
| LibreOffice | 6 523 ms | **1,065** ← elected |
| Pandoc (xelatex)) | 7 242 ms | 1,072 |
| Calibre | 10 152 ms | 1,102 |

> **And there's a second defect in there, the core:** the message `«más corto, pero pierde más información»` issued **as long as a rejected candidate has less leaps than the chosen one**, without having measured any loss. In the example above the graph **claimed a loss of information that never measured**, and it was false. It is precisely what this project criticizes the rest of the sector §7.4.

---

## 7. Changes I ask the core (**NOT implemented**)

The four are of `filex/`, they go with exact diff so the binding will apply them or reject them.

### 7.1 `Motor.motivo_ausencia` — the message of the CLI lies

Today `cli.py` print "falta the executable '{m.binario}" for any absent engine. Here what is missing can be **`docker`**, **the devil**, **image** or **a binary inside of her** — four different things, and R14 calls for **capacity**, not the command, `_marcar_binario()` replaces the name of the binary for the reason, which is a sting and is marked as such in the code.

```diff
--- a/filex/motores.py
+++ b/filex/motores.py
@@ class Motor:
     nombre: str
     binario: str
     version: str = ""
     ruta: str | None = None
     aristas: list[Arista] = field(default_factory=list)
+    #: Por qué NO está disponible, cuando no lo está. «Falta el ejecutable X»
+    #: no siempre es verdad: puede faltar el demonio, la imagen, o un binario
+    #: dentro de ella. R14: se nombra la CAPACIDAD, no el comando que la instala.
+    motivo_ausencia: str = ""
```

```diff
--- a/filex/cli.py
+++ b/filex/cli.py
@@ def _inventario(fx, args):
-        print(f"  ✗ {m.nombre:<14} no disponible — falta el ejecutable "
-              f"'{m.binario}'")
+        print(f"  ✗ {m.nombre:<14} no disponible — "
+              + (getattr(m, "motivo_ausencia", "")
+                 or f"falta el ejecutable '{m.binario}'"))
```

And then `_marcar_binario()` of `motor_contenedor.py` go away.

### 7.2 `Grafo`: reserve a gap in the path that rasterizes — **the one that closes the yellow criterion**

```diff
--- a/filex/grafo.py
+++ b/filex/grafo.py
@@ def _enumerar(self, o, d, max_saltos):
         mejores: list[tuple[float, int, Camino]] = []   # montículo-máximo por coste
+        # Un camino que rasteriza cuesta +1000: NUNCA entra en los ocho más
+        # baratos. Y es justo el rechazo que hay que EXPLICAR. MEDIDO: con solo
+        # LibreOffice ya hay siete caminos `docx→pdf` que conservan el texto, y
+        # el octavo tapa al que rasteriza (`bench/hito5-documental.md` §5.3).
+        mejor_raster: Camino | None = None
         gasto = 0
@@
             if actual == d:
                 contador += 1
                 camino.coste = coste + _penalizacion_perdida(camino)
+                if camino.rasteriza and (mejor_raster is None
+                                         or camino.coste < mejor_raster.coste):
+                    mejor_raster = camino
                 heapq.heappush(mejores, (-camino.coste, contador, camino))
@@
-        return sorted((c for _, _, c in mejores), key=lambda c: (c.coste, c.saltos))
+        salida = [c for _, _, c in mejores]
+        if mejor_raster is not None and mejor_raster not in salida:
+            salida.append(mejor_raster)      # se explica, no se elige: cuesta +1000
+        return sorted(salida, key=lambda c: (c.coste, c.saltos))
```

With this, `pruebas/test_hito5.py::test_con_el_grafo_entero_el_rechazo_deja_de_explicarse` **he must go on to fail**, and we have to erase it.

### 7.3 `formatos.py`: missing `mobi` and `azw3`

Use in 5 measures and `formatos.formato()` returns `None` it doesn't break anything — the graph tolerates it — but the orchestrator doesn't know they're carrying text or can reason about them.

```diff
--- a/filex/formatos.py
+++ b/filex/formatos.py
@@     Formato("epub", "documento", texto=True),
+    Formato("mobi", "documento", texto=True,
+            nota="MOBI comprime el texto (PalmDoc/LZ77): un centinela NO "
+                 "aparece literal en el binario aunque el libro esté entero. "
+                 "Una sonda de texto ingenua lo da por destruido."),
+    Formato("azw3", "documento", texto=True, nota="Ídem MOBI."),
```

### 7.4 `Grafo.camino`: not claiming a loss that has not been measured

```diff
--- a/filex/grafo.py
+++ b/filex/grafo.py
@@ for c in encontrados[1:]:
             elif c.saltos < elegido.saltos:
-                rechazados.append((c, "más corto, pero pierde más información"))
+                # Lo único que se ha comparado es el COSTE. Decir «pierde más
+                # información» es afirmar una medida que no se ha hecho — y
+                # MEDIDO que puede ser falsa (`hito5-documental.md` §6).
+                rechazados.append((c, "más corto, pero más caro en el coste "
+                                      "medido de sus aristas"))
```

### 7.5 What I do not ask, and why

I thought I'd ask `Motor.orden()` receive the `Arista` chosen, because a motor that envelops three binaries has to re-drive which. **No need: the right solution was a class by submotor**, and then the graph chooses and `orden()` it remains as a design note: if a motor needs to know what arista was chosen, it is that they are several engines.

### 7.6 `Motor.orden()` should receive the timeout — and `nucleo` I should stop before I delete

Both of them come out of the way §4.4 and both are `nucleo.py`/`motores.py`.

**(to)** Today `TIMEOUT_DENTRO = 110` it's a constant engine that **guess** the top of the one he calls `convertir(..., timeout=30)`, the inside never shoots and we return to the orphan. The right thing is that the engine knows how much it has:

```diff
--- a/filex/nucleo.py
+++ b/filex/nucleo.py
-            argv = motor.orden(entrada, dentro, pedido if ultimo else {})
+            # Un motor que delega en un proceso remoto (contenedor, servicio)
+            # necesita poner SU tope por dentro: el de aquí solo alcanza al
+            # cliente. MEDIDO: `bench/hito5-documental.md` §4.4.
+            argv = motor.orden(entrada, dentro, pedido if ultimo else {},
+                               timeout=timeout)
```

…with `Motor.orden(self, entrada, salida, pedido, *, timeout=None)` to not break the three natives.

**(b)** The `finally` that erases the disposable runs **before** that no one guarantees that the engine has stopped, with native engines it doesn't matter —`_matar_arbol` kills them—with a container, erase the origin of a live bind mount leaves it stuck. **PENDING** in a clean way to express it: the minimum would be that `Motor` I could declare a `parar()` that `nucleo` call before `t.cerrar()` when `r.agotado`.

---

## 8. What's left of the PENDING

| # | What | Why it matters |
|---|---|---|
| 1 | **Fidelity beyond the sentinel.** Everything measured here proves that `FILEXSENTINELA7743` and `AX-1` survive; **nothing checks the machination**. That's what it would take to justify "LibreOffice is better than Pandoc to `docx→pdf`», today **it's not measured** — chosen for time | It's half the argument against `docx→html→pdf` of §6, and today it is held only with common sense |
| 2 | **The 23 edges `sin_sondear`** of the three classes | Each is an edge that the graph can try and that no one has executed |
| 3 | **`epub→mobi` and `epub→azw3` verified with a reader** from MOBI, not with a `grep` binary | Today they come in like `real` just for `rc` and bytes |
| 4 | **A second document seed.** Everything comes out of the way `entrada.docx/epub/md/odt/…`, that they are **a** document in six formats. `CLAUDE.md` §3 avisa: *«when you measure a property of FORMATO, the entrance varies; if not, you are measuring your entrance»* — and it's cost 42 false positives once | The hang of the `docx→txt` it could be from **this is it** DOCX, not the filter |
| 5 | **`xlsx`, `pptx`, `csv`, `svg` and `tex`** inside the container | LibreOffice and Pandoc do them; they haven't executed here |
| 6 | **The cost of cold startup.** The 864 ms are with the image already in page cache; the first `docker run` after ripping Docker's jar **34 672 ms** in a conversion whose median is 6 523 | An orchestrator who promises latency must know |
| 7 | **Reuse a live container without losing the point 5** | 864 ms × each conversion is the guarantee price. If there was a way to download it while keeping the census, it would be worth the 13,2 % of `docx→pdf` |
| 8 | **Gotenberg**, that is what the original enunciation of the milestone 5 I asked (`:3200`, up and up `healthy`) | Here it has not been used: LibreOffice directly inside the image covers the same without HTTP, and **without the HTTP 500 of EPUB** that motivated all of this |

---

## 9. Reproduce

```
docker image inspect filex-c13 --format '{{.Id}}'
python bench/salidas-hito5/_sonda.py          # 36 aristas, ~400 s
python bench/salidas-hito5/_medianas.py       # n=9 + testigos, ~500 s
python bench/salidas-hito5/_tabla.py          # las tablas de motor_contenedor.py
python bench/salidas-hito5/_camino.py         # los dos caminos
python bench/salidas-hito5/_tope.py           # el tope DENTRO del contenedor
python bench/salidas-hito5/_manifiesto.py
python -m unittest pruebas.test_hito1 pruebas.test_hito5   # 57 pruebas
```

**All invocation of this work passes through `filex.invocacion.ejecutar()`** —including those of `docker`— in a `DirectorioDeTrabajo` disposable to be made before it is erased `subprocess` outside `invocacion.py`.

**Deleted binary outputs**, with `sha256`, size and exact order in `bench/salidas-hito5/MANIFIESTO.md`.

**Docker's up**, like the session left 21/08. No container closed.
