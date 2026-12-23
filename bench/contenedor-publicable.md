# Reproducible container dependencies

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/contenedor-publicable.md)

**Round 20 · worker11 · 2026-09-04 · branch `orden/contenedor-publicable`**

FileX calls for three engines within a container —LibreOffice, Pandoc and Calibre (`filex/motor_contenedor.py`)—, and those three hold **40 of the 172 sealed edges**.
The repository becomes public, so a third-party clone has to be able to reproduce that: **fixed the base by digest**, **removes the recipe from within the outputs of an experiment**, and **declares with number what loses anyone who does not have Docker**.

**Owner, and it's a self-correction:** the risk of the commission — that the `:latest` A stranger would have moved— **is real as a mechanism and HOY had not materialized**; I came to say the opposite in half work and was comparing two different magnitudes (§1.3). What was true, and it's more expensive, is that **fixing the digest is not enough**: the reconstructed recipe today gives another image and makes it expire **exactly 40** edges (§4).

---

## 0. Preflight

| | |
|---|---|
| `git lfs checkout` | 39 objects, 266 MB, local warehouse |
| `corpus/imagen/tipico.png` | **42 855 B**, head `\x89PNG…IHDR` actual — **no** a pointer 130 B (pitfalls) 34 and 107) |
| `python ci/integridad.py` | **9 of 9 OK** before you touch anything |
| Another agent on the machine | worker10, measuring FFmpeg edges. It does not share files. **I used Docker and network; I didn't touch the GPU or its lock** |

`ci/integridad.py` abort with `UnicodeEncodeError` under the cp1252 console of this machine;
with `PYTHONIOENCODING=utf-8` it is from the terminal, not the verifier — scored in §6 as a smaller slope.

---

## 1. The real risk: `FROM …convertx:latest`

### 1.1 Why is the risk of the project itself, not a theoretical one

The repository has **measured** that a `:latest` A stranger destroys reproducibility, and measured it **biting others**: `bench/salidas-competidores/MANIFIESTO-retirado.md` retains forensic evidence declared *«irreproducible: ConvertX and SnapOtter containers change version, so their bugs don't regenerate»*. That phrase is why he can't handle it 20/08 was conservative and by which it exists `ci/evidencia-irreproducible.txt`
(pitfall 106).

AND `bench/salidas-invocacion/Dockerfile.c13` I started by `FROM ghcr.io/c4illin/convertx:latest`.

### 1.2 The digestion — MEASURE

`ghcr.io/c4illin/convertx:latest` is a **OCI multi-platform index**, not a loose image:

| identifier layer | digest |
|---|---|
| **index** (which solves `FROM`) | `sha256:b515b04bfd25298a5cdc775b2fcd48b9399bab658ce13e2598b65df1b16098c8` |
| manifesto `linux/amd64` | `sha256:081d1638e8c6dfb6b5e69f47ff90e6f6037cdee29a2f25ddd44ddc6d2e52451d` |
| manifesto `linux/arm64` | `sha256:c65ab84cab4c3e3ede28853f9dfcbaf5ddf1e52fd27e2c9ee5d02c77218eed60` |
| config of the amd64 manifest | `sha256:a5b16e0b7d225f154757672dee1ccde32a0772f666115492e8ff1df2d54efe38` |

Fixed **index**: it's what it is `FROM` solves and preserves the portability to arm64. All the measures of the project are **amd64**, there the `--platform linux/amd64` in the order.

**Independent positive control:** that's it `b515b04bfd25` it's exactly the id that
`bench/docker.md` line 49 recorded the **22/08/2026**. The `:latest` registration **he didn't move** in thirteen days. The image was created `2026-06-21`.

### 1.3 Self-correction, and how I almost publish the opposite

Half work I wrote *«serious Finding: The `:latest` it's already moved»*, 'Cause I shared the
**config** of the amd64 manifesto (`a5b16e0b…`, taken from the registry) against the **`.Id`** local (`b515b04…`). They are magnitudes of **different levels** —config against index—so they differed by construction. Comparison meant nothing.

What uncovered it was `docker buildx imagetools inspect`, that prints the index digest in its header: `b515b04…` **is** the index, and it coincided with the local.

Two instrument notices from the same site, the two of the family of the **pitfall 66**:

- **`docker images --digests` it's not good for this.** In Docker 29 with containerized warehouse, its column `Digest` **matching `.ID`** in the two images — including a built in a local, which should not have any digest repo. A probe that returns the same value for two things that I know different is broken.
- **AND `docker manifest inspect <ref>@<digest>` seemed to ignore the digest**: I asked the place back `rc=0` and today's index. **Compulsory negative control** (pitfall 111): with an invented digest returns `rc=1` and `manifest unknown`. The probe **yes** discrimination; what happened is that the digest that gave him was the good.

Is the **pitfall 36** —a plausible explanation is not a mechanism—and the **58** —the fact does not imply the cause. The “fact” (two different chains) was true; the cause I attributed to him, false.

### 1.4 Verified CONSTRUYENDO, not only consulting — MEASURED

The order asks to declare which of the two things I did. **I built**, one time:

```
docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13-w11 docker/
```

| | |
|---|---|
| Result | **`rc=0`, 29 s** (comparable historical: 28,1 s) |
| Tag | `filex-c13-w11` — **own**, to stop stepping `filex-c13` |
| Engines inside | `soffice`, `libreoffice`, `pandoc`, `ebook-convert` present; `qpdf 12.4.1`, `tesseract 5.5.0` with `eng osd spa` |
| Size | 5,78 GB (base 5,73 → **+50 MB**) |
| After | `docker rmi filex-c13-w11` |

The engine check was made with the top **inside** of the container `--init`, as the boss §3: `docker run --rm --init --entrypoint timeout … -k 5 120 sh -c …`.

---

## 2. The site: what it took to move it

### 2.1 What was there

The recipe of the image that **use the product** lived in
`bench/salidas-invocacion/Dockerfile.c13`, I mean, inside the outputs of a August experiment, while `docker/` is of first level and only had a compose of competitors.

### 2.2 The Census of Appointments, Before Move — `git grep`, no `glob` (pitfall 104)

**10 route quotations, on 8 files:**

| File | Quotes | I can touch it? | What did I do |
|---|---:|---|---|
| `bench/salidas-invocacion/MANIFIESTO.md` | 2 | yes | **fixed** |
| `bench/salidas-invocacion/_p2_manifiesto.py` | 2 | yes | **fixed** (it's the generator) |
| `CLAUDE.md` §2 | 1 | **fence** | proposed text §7 |
| `filex/motor_contenedor.py` line 105 | 1 | **fence** (lane) | proposed text §7 |
| `bench/hito5-documental.md` | 1 | historical | **not touched**, intentionally |
| `bench/invocacion-aristas.md` | 1 | historical | **not touched** |
| `bench/consolidacion-3-21ago.md` | 1 | historical | **not touched** |
| `bench/salidas-hito5/_sonda.py` | 1 | historical | **not touched** |

### 2.3 The decision, and why it was not “copiar»

Copy the recipe to `docker/` and leave the old woman would have created **two files with the same name and different content** —one with one `:latest`, another one with a digest—which is a pitfall 92 waiting: a third party would build the wrong one **`git mv`**, so there's only one source of truth and the record records the *rename*.

**The cost, paid and declared:** four historical reports cite a route that no longer exists. **They don't rewrite**: are dated documents, and the project retains the evidence instead of adapting it to the verifier (pitfall 115). The appointment is resoluble by two paths: the
`MANIFIESTO.md` of the experiment, which now says where the file went and what `sha256` he came out of there (367 B, `268e4f2c2f95676a…`, verified against the manifest before moving), and the git's own record.

**And the arrangement was put in the GENERADOR, not just in the `.md`.** `_p2_manifiesto.py` builds the table by scanning the directory, so a written note only on the `MANIFIESTO.md`
**would disappear in the next regeneration** (pitfall 92: the source of truth is the module that is executed, not the text). The transfer note now lives in the two, with the same content **compiles** after the change, checked with `ast.parse` (pitfall 60).

**I won't re-open the `MANIFIESTO.md` running the script**, on purpose: I would rewrite with data from today the record of a closed experiment in August. Both were edited by hand and in a coherent way. *(Smaller PENDING: That is not machine verified, only by reading.)*

### 2.4 An argument of the commission that is weakened — finding

The order said the file was *«easy to sweep in a pod»*. **Medido, it was less than it seems:** `bench/salidas-invocacion/MANIFIESTO.md` I was ready with her `sha256`, and
`ci/integridad.py` checks manifests, so he was protected by the same mechanism as the pitfall 106 he stood up. **The argument that does hold in whole is the other**: a third party who clones does not seek the recipe of the image of the product within the outputs of an experiment. I say it because of the two reasons of the order, one is held and the other is not, and the transfer is justified by the one that is held.

---

## 3. What exactly loses who doesn't have Docker — MEASURED

Derived from `filex/sondeo/*.json` counting edges one to one, **non-estimated**.

### 3.1 Sealed edges

| Engine | Sound file | Edges | Container? |
|---|---|---:|---|
| ffmpeg | `ffmpeg.json` | 70 | no |
| ImageMagick | `imagemagick.json` | 62 | no |
| LibreOffice | `doc_libreoffice.json` | **16** | **yes** |
| Pandoc | `doc_pandoc.json` | **16** | **yes** |
| Calibre | `doc_calibre.json` | **8** | **yes** |
| | **Total** | **172** | **40 container = 23,26 %** |

`ghostscript` it's native motor and **has no probing file**: 0 sealed edges.

### 3.2 Graph edges (not only sealed it)

The sealed is one thing; what the oysymmatic stratum brings to the graph is another, because the code also brings `_MEDIDAS` and `_MUERTAS`:

| Engine | Declared | Measures | Dead | **Grafo** |
|---|---:|---:|---:|---:|
| LibreOffice | 16 | 10 | 2 | **28** |
| Pandoc | 16 | 15 | 0 | **31** |
| Calibre | 8 | 8 | 1 | **17** |
| | | | | **76** |

So there's **two honest figures and are not interchangeable**: **40** it's what you lose from *sealed*; **76** it's what's gone from *graph*. *(The module docstring says «36 edges»: a figure prior to growth `_DECLARADAS`, PENDING to correct by its lane.)*

### 3.3 What goes away in practice

The entire documentary stratum: no `docx→*`, `epub→*`, `xlsx→*`, `tex→*`, `md→pptx`,
`mobi/azw3→*`. **Intactas the 132 native** (image, video, audio, PDF).

### 3.4 The failure is honest, and that's part of the answer

`entorno()` distinguishing distinguishes **four** reasons for absence, not one: there is no `docker` in the `PATH`;
there is but the devil does not answer; the devil responds but **there's none of the images** (`filex-c13`, `ghcr.io/c4illin/convertx:latest`); or the image is but it does not bring any documentary engine. More a fifth at submotor level: *«image X doesn't bring
`soffice`»*. In all cases the engine **self-excludes reporting**, and their edges don't enter the graph.

### 3.5 Tests

**12 methods step without Docker**, in 2 files and 2 classes: `test_hito5.py::Integracion` (8) and `test_cancelacion.py::ContenedorReal` (4). Match exactly what the pitfall declares 94. **Matiz that avoids a pessimistic reading:** `test_hito5.py` has 25 test 4 classes, and **17** of the other three **yes, they run without Docker**, because they read the tables as data. What is lost is not the module, they are those 12.

---

## 4. What the digest does NOT buy — MEASURED, and is the expensive finding

Fixing the base is **necessary and not sufficient**, and this was not written anywhere.

The `build` that they sealed the three JSONs is `doc_libreoffice 29.4.3 · filex-c13@6d359bad483e`:
**carries inside the id of the image**. And that id changes when rebuilding, because the layer
`apt-get` is not fixed and Debian forky/sid moves:

| | image id | qpdf |
|---|---|---|
| sealed in `filex/sondeo/doc_*.json` | `6d359bad483e` | 12.4.0 |
| reconstructed the 04/09/2026, same recipe, same fixed base | `0210178ee7b3` | **12.4.1** |

**Effect measured in execution** (probe, not deduced), paired into the same batch and repeated in two tandas with identical result:

| | doc_libreoffice | doc_pandoc | doc_calibre | **measures** |
|---|---|---|---|---:|
| with the image **sealed** | 28 edges (**26**) | 31 (**31**) | 17 (**16**) | **73** |
| with the **reconstructed** | 28 edges (**10**) | 31 (**15**) | 17 (**8**) | **33** |

**The difference is exactly 40**: the 40 sealed edges. Who reconstructs the image
**do not inherit the seals** — he sees them expire, and he stays with them 33 measures that live in the code.

**That's not a failure: it's the fingerprint system working** (pitfalls 32 and 105). But we have to say it, because the fault mode is the worst of those described in the 105: the system does not say “not comparable”, he says **«expired»**, that invites to bland.

**And it doesn't fix by fixing the versions of `apt`:** Debian sid **withdrew** old versions of their indexes, so a `qpdf=12.4.0-1` I would have the recipe stopped building in weeks **a recipe that always builds and a seal that expires in sight** about a recipe that breaks. It is written inside the Dockerfile itself.

*(By the way, and it's a expired figure `CLAUDE.md` §2: says `qpdf 12.4.0`. Today they are **12.4.1** —pitfall 44—. Proposal §7.)*

---

## 5. What I didn't do, and why

- **I didn't touch `filex/` nor `pruebas/`.** The only point of `filex/` affected is a **commentary** in `motor_contenedor.py:105` that quotes the old route; does not change behavior.
- **I didn't rewrite the four historical reports** (§2.3).
- **I didn't erase the old Dockerfile leaving only his `sha256`.** He would have been defended by §6, but it's the kind of gesture that the pitfall 106 punishes: before deleting, you search where the repository declared its exception. Move it preserves everything and does not destroy anything.
- **I didn't build more than once** (the commission explicitly requested).
- **I didn't leave the test image** occupying 5,78 GB.

---

## 6. Pending

1. **PENDING — `ci/integridad.py` it'll fail `informes-registrados`** until this report is registered `ESTADO-Y-REPARTO.md`, I have a lock, a line proposed in §7.
   **This is expected and declared, not a surprise.**
2. **PENDING — `informes_registrados()` uses `glob()` about the album, no `git ls-files`.** It's literally the pitfall 104, that the project corrected `_md()` and left here: one `.md` I don't fix it because `ci/` it's not my order, but it's pointed out.
3. **PENDING — the digest is not monitored.** Nobody knows if the `:latest` the order you check is written inside the Dockerfile (`docker buildx imagetools inspect`), but **there's no automatic check**. Could be a check `ci/integridad.py`, with the saving that I would need **network**, that today none of the nine needs — it is a decision of architecture, not a desists.
4. **PENDING — `README.md` says "bench/Measurements: 100 reports»** and
   `ci/integridad.py` count **104** (105 I don't touch it: it's a counter that other agents of this round are moving, and stepping it would be worse.
5. **PENDING — I didn't verify `_p2_manifiesto.py` regenere a `MANIFIESTO.md` identical to the one I edited by hand** (§2.3). Executing it would have rewrite with data from today a August record.
6. **PENDING — `ci/integridad.py` with a coat `UnicodeEncodeError`** under the cp1252 console of this machine; it works with `PYTHONIOENCODING=utf-8`. It's from the terminal, not the verifier, but a third party in Windows will find it.
7. **PENDING — the detail of `informes-registrados` it's a fake note next to an honest field** (pitfall 44). When failing print:

   ```
   MAL  informes-registrados   105 informes, todos citados
         contenedor-publicable.md
   ```

   **«all quoted” is exactly the opposite of what has just detected.** The count (105) is true and the phrase attached to it is false; only the list below tells the truth. The chain is built equally on the path of success and in the path of failure. It is cheap to fix and I don't touch it because `ci/` it's not my order.

---

## 6bis. Status of the suite after the change

I didn't touch `filex/` nor `pruebas/`, so the entire suite did not correspond; yes the two modules of the affected area. **The four statements required by the project** (pitfalls 94 and 101):

| | |
|---|---|
| **Interpreter** | `.venv-mcp-filex/Scripts/python.exe` — **win32**, 3.11.9 |
| **Environment** | Docker 29.4.3 **up**, image `filex-c13` present, corpus de LFS materialized |
| **What was left out of it** | The others 17 modules (I didn't touch your code). **0 jumped** in the two executed: the 8 of `Integracion` **yes, they ran** |
| **Machine state** | worker10 measuring FFmpeg in parallel; without dispute for the GPU |

`pytest pruebas/test_hito5.py pruebas/test_sondeo.py -q` → **73 passed · 14 subtests · 0 failed · 0 skipped**, 46,76 s `test_sondeo` especially, it is the module that compares prints and `build`, I mean the one that would have sung if moving the file had touched something real.

---

## 7. Proposed text for closed files

### 7.1 `CLAUDE.md` §2 — **because the route changed**

In the paragraph beginning *«**What's NOT in Windows is in `filex-convertx`**…»*, replace the end — from *«**Aussentants: `qpdf` and `tesseract`**»*— by:

> **Aussentants: `qpdf` and `tesseract`** — are the two only engines that would have to be added to an image, **and it's already measured what it costs: 8 lines, 28,1 s, +50 MB** (image
> `filex-c13`, **`docker/Dockerfile.c13`** — transferred 04/09/2026 from
> `bench/salidas-invocacion/`, where he lived inside the outputs of an experiment, and
> **fixed by digest** to the OIC index
> `sha256:b515b04bfd25298a5cdc775b2fcd48b9399bab658ce13e2598b65df1b16098c8`, 'Cause
> `:latest` a foreigner is just what this repository has measured as a reproducibility destroyer; `bench/contenedor-publicable.md`). **And setting the base is NOT enough — 04/09:** the layer `apt-get` it's not fixed, rebuilding it (`6d359bad483e` → `0210178ee7b3`, `qpdf` **12.4.1**, no 12.4.0) and that **exactly the 40 sealed edges of container** (73 measures → 33). A recipe is preferred
> always builds one that breaks: Debian sid removes old versions.

### 7.2 `filex/motor_contenedor.py` line 105 — lane other than

Comment, without effect on behavior:

```python
#: (`docker/Dockerfile.c13`, fijado por digest; antes en
#: `bench/salidas-invocacion/Dockerfile.c13`). Se prueban en orden y se usa la
```

### 7.3 `ESTADO-Y-REPARTO.md` §1 — report line

| Report | Round | What's the matter |
|---|---|---|
| `bench/contenedor-publicable.md` | 20 (worker11) | Container dependency is publicable: `Dockerfile.c13` **transferred `docker/`** and **fixed by digest** (OIC index `b515b04bfd25…`), verified **building** (`rc=0`, 29 s). **The digest is not enough:** rebuilds another id and caduca **exactly 40** sealed edges (73 → 33 measures). Degradation without Docker declared with number: **40 of 172 sealed (23,3 %)**, **76** of the graph, **12** auto-correction: the alarm that the `:latest` was moved **false** (comparé config contra index) |

---

## 8. Machine consumption

| Resource | Usage |
|---|---|
| **GPU** | **none.** I didn't take the lock or I needed it |
| **Docker** | 1 construction (29 s), 1 `docker run` verification (~10 (s), several `inspect`/`manifest inspect` seconds. **The image was removed** |
| **Network** | 4 consultations on the registration `ghcr.io` (manifests, bytes) + a `apt-get update/install` inside the build (~50 MB) |
| **Disk** | +5,78 GB transient, returned with `docker rmi`. In the repository: 4 new text files, ~12 KB |
| **CPU** | Two executions `python -m filex motores` (seconds). **I didn't run the entire suite**: I didn't touch `filex/` nor `pruebas/` |
| **Another agent** | worker10 (FFmpeg). No shared and undisputed files by the GPU |
