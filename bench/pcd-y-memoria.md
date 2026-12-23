# Round 6 · Memory use and PCD, TGA and CUR files

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/pcd-y-memoria.md)

**Batch:** worker2, CPU/Docker lane. **Branch:** `edicius2002/filex-cpu`, a day with `main` (`eaaf4de`) before we start. **Environment:** Windows 10, without GPU; venvs en
`D:\Work\research\FileX\` (the *worktree* Docker Desktop / WSL2 up.

**Notice of N30:** he didn't come red in any of the cumshots of this round (§4). If I had gone out, I didn't have to take it, and it wasn't my turn.

---

## 0. Before you touch anything: pitfall 58, applied to the three ranks

The commission insists on playing before believing a report 11 days ago (`bench/hito3-mudanza.md`, 22/08). It was done, and it changed the plan: **`.pcd` YA is NOT a living defect** — he closed it `C37`/F2 the 28/08 and has his own test (`pruebas/test_firmas_cierre.py::MarcadoresMasAllaDel512`) that they already passed before I touched anything. Reproduced again with a real file (`magick tipico.png real.pcd`, `rc=0`,
788 480 B): `veredicto: ok_parcial`, zero `fallo`. **The other two flaws of `C31` YES, THEY'RE ALWAYS LIVE**, and they fixed both of them:

| Defect | State at the beginning | State at the end of the |
|---|---|---|
| ((a) RAM `_datos` | **×21,3 measured, unresolved** | **Fixed. ×6,2** |
| (b) `.pcd` false positive | **FIXED on 28/08 (C37), inventory row had not been updated** | No touching, reverified |
| ((c) TGA/CUR false negative | **Confirmed in execution, unfixed** | **Fixed** |

---

## 1. `C31(a)` — the RAM `_datos`: of ×21,3 to ×6,2, MEASURED

### 1.1 Diagnosis of `hito3-mudanza.md` was correct; its proposed remedy, partial

The culprit wasn't `fh.read()`: was `d["csv_filas"] = filas`, materialized with
`list(csv.reader(...))` and held inside the probe, but **taking the assignment alone is not enough** — with `tracemalloc`, the "pic" already includes the moment `list(...)` finished building, held later or not. The actual reduction requires the arrangement recommended by the report itself and did not apply: **a single tour `csv.reader` without materializing the complete list**, calculating the four aggregates online than the rules D1/D2 consume
(`csv_n_filas`, `csv_n_campos_por_fila`, `csv_cabecera`, `filas_datos`).

**Verified before touching anything that reads nothing more `csv_filas`** (`grep` especially the repository: the only living appearance was the same assignment) — the report itself warned of rules that read it and was not true about the code today.

### 1.2 The settlement — `filex/verificador.py`, `_datos()`

```python
cabecera = None
n_filas = 0
campos_por_fila = []
try:
    for fila in csv.reader(io.StringIO(texto, newline="")):
        if not fila:
            continue
        if cabecera is None:
            cabecera = fila
        campos_por_fila.append(len(fila))
        n_filas += 1
except csv.Error as e:
    ...  # misma degradación que antes: 0 filas, sin `filas`
```

The branch of the `csv.Error` (the "TXT" of ImageMagick) **it doesn't change**: never materialized
`filas`, and the arrangement does not touch it — it is the control that the improvement comes from where it is said, not from a side effect elsewhere.

### 1.3 MEASURED — `bench/salidas-pcd-y-memoria/_datos_ram_r6.py` (copy of the harness K2, without editing)

| Nominal MB | Case | Pyco BEFORE (×file)) | Pico de la Frontera (×file)) |
|---:|---|---:|---:|
| 1 | normal csv | ×21,36 | **×6,21** |
| 8 | normal csv | ×21,33 | **×6,17** |
| 32 | normal csv | ×21,34 | **×6,18** |
| 1/8/32 | long field (degraded)) | ×7,50/7,06/7,02 | **equal** (7,50/7,06/7,02) |

Raw data and exact order `bench/salidas-pcd-y-memoria/MANIFIESTO.md`. **Volume note**:
this table was measured from `C:` (this is it *worktree*); the ×21,3 historically measured from `D:`. It is another volume, not just another batch — it is declared, it is not compared to the hundredth.

About the TXT 156 520 548 B of ImageMagick that motivated the original measure: **≈1,1 GB of peak passes to ≈970 MB** in the degraded branch (without change, because that branch did not materialize anything) — the case that actually fixes is any actual CSV of comparable size that YES enters by the normal branch, not the TXT itself.

### 1.4 Tests — `pruebas/test_datos_csv.py` (new)

- **Correct**: the four aggregates match, field to field, with a DELIBERATE reimplementation of the old algorithm (the oracle, not the code to test) on six cases — normal, blank lines, single header, no final step, unequal fields, void.
- **`csv_filas` no longer writes** — explicit test, for a future regression not to reintroduce it in silence.
- **The degraded branch remains the same.**
- **Integration**: D2 (`csv_n_campos_por_fila`) still shooting at a real CSV.
- **RAM, MEASURED with `tracemalloc`** inside the suite itself (not only in the harness apart):
  threshold ×10 —with generous margin over ×6,2 measured and far below ×21,3 historical—for a regression to `csv_filas` I shoot him without being a fragile test.

---

## 2. `C31(c)` — TGA/CUR: the false negative confirmed, closed

### 2.1 First reproduced, with the exact extension of the report

```
$ magick tipico.png real.tga   # 00 00 02 00 00 00 ... (tipo=2, sin mapa de color)
$ cp real.tga tga_como.cur
```

`firma_real('tga_como.cur') == 'cur'`; `verificar(..., {"destino":"cur"})` → `ok_parcial`,
**zero findings**. Confirmed byte a byte what the report described.

### 2.2 The arrangement — the SAME form that already existed two lines above

`filex/verificador.py` I already solved JBIG/ICO like this: *«a valid ICO cannot carry 0 pictures, so `00 00 01 00 00 00` he's never an ICO»* — a longer and more specific pattern, tested BEFORE the short, in the same table `FIRMAS` (the first match wins). A valid CUR can also not carry 0 images (bytes 4-5), and `00 00 02 00 00 00` is exactly what you write
`magick` for the TGA without ID or color map:

```python
(0, b"\x00\x00\x02\x00\x00\x00", "desconocido"),   # NUEVO, antes de "cur"
(0, b"\x00\x00\x02\x00", "cur"),
```

`"desconocido"` is not an invented format: it is the same sentinel that `firma_real()` he's back in the end if nothing's home, and he's already in the house `FIRMAS_INDEFINIDAS` (no, no G6 by coincidence with the entrance, `punto1_firma` comparison `"desconocido"` against
`{"cur", "ico"}`, it doesn't match, and shoot `G3 fallo` — the mechanism already existed, it was only necessary that the signature stop lying.

### 2.3 MEASURED — before and after, and the two controls that matter

| Case | firma_real | verdict |
|---|---|---|
| TGA as `.cur` (the false negative) | `cur` → **`desconocido`** | `ok_parcial` → **`fallo` (G3)** |
| TGA with its extension `.tga` (control: should not change) | `cur` → `desconocido` | `ok_parcial` (unchanged: `.tga` has no signature, `no_aplica`) |
| Synthetic CUR with Account=1 (control: a real CUR cannot become suspicious) | `cur` (unchanged) | `ok_parcial` (unchanged) |
| Real ICO (control: the new pattern is "cur", does not touch "ico"") | `ico` (unchanged) | — |

Five new tests on `pruebas/test_firmas_cierre.py::TGAEntregadoComoCUR`, with the four cases of the table plus the finding `G3` exactly.

### 2.4 Table audit in the DOS addresses (pitfall 73), as requested by the commission

Repeated independently (not only the already existing tests that cover a subset with name):

- **Extensions that await an unreachable signature: 0.** Clean.
- **Signs that no extension accepts: 7** — `alp`, `desconocido`, `iff`, `ilegible`, `rar`,
  `riff`, `vacio`. Four are deliberate sentries (`desconocido`, `ilegible`, `riff`,
  `vacio` — they're already in `FIRMAS_INDEFINIDAS`, orphanage expected). **Three reals remain:
  `alp`, `iff`, `rar`** — `firma_real()` he knows how to recognize them, but no extension declares them acceptable, so a motor that he writes someday `.alp`/`.iff`/`.rar` I'd fall in
  `sin_vocabulario` instead of `evaluado`. **PENDING, not arranged here**: decide which extensions should accept them is a new measurement (what engine actually writes them?, pitfall 58), not a quick reading of the table — and it was not part of the three defects with measurement already in hand that I asked `C31`.

---

## 3. `C32` — the correction, finally written in `bench/firmas-contrato.md` §10

The items 3 (`.pcd`), 4 (TGA/CUR) and 8 (RAM) of the §10 they're left **stooped, not erased**, with the corrected date and signed next to the side — the pattern that already uses the rest of the repository. Also corrected the item 2 (the door "only when the extension asks for it"), that **pitfall 44** forced to mark: leave it uncorrected next to the correction of the items 3/4/8, being the MYSEM debt `pict`/`pcd`, it would have been *fix half*. The four corrections cite their source
exactly (`hito3-mudanza.md`, `firmas-cierre.md`, and this round) and do not rewrite the text F1.

---

## 4. `C40` — the 3 binary, decided one to one (not in block)

**Lesson of the pitfall 106, implemented:** decide each file separately, not to forgive them with the same sentence. The three shared the label *"third party outputs with declared byte and without order that reproduces them"* in inventory — **measured again, that sentence was true for two and false for one.**

### 4.1 `trivial_converted.gif` — It was reproducible.

Read the source of `ffmpeg-mcp-lite` (`repos/mcp-refs/ffmpeg-mcp-lite/src/ffmpeg_mcp_lite/tools/convert.py`, still on disk even if the venv running it is deleted): the command that weapon is literal,
**without a single flag of its own** when no codec/scale is requested —
`[ffmpeg, -i, <entrada>, -y, <salida>]`. With the `ffmpeg` native to this project:

```
$ ffmpeg -i corpus/video/trivial.mp4 -y trivial_converted.gif
$ sha256sum trivial_converted.gif
03f07fa28389cb574bb995ba91a3747409888dca9378da4eff07de2cb99927e7
```

**Identic byte a byte** to the file that was versioned (mism `sha256`, themselves 2 290 244 B),
**without needing the venv `.venv-mcp-lite`** that `CLAUDE.md` §2 already ready as deleted. Independent control: two consecutive native GIFs from the same file gave the same `sha256` among themselves — the GIF encoder of this `ffmpeg` is determinist in this machine. **Bored with
`git rm`**, with the order and the `sha256` left in `bench/salidas-mcp-refs/MANIFIESTO.md` §9.

### 4.2 `vam_trivial.mkv` and `trivial_converted.webm` — They are not reproducible, and now with measured mechanism

Control that refutes the easy hypothesis ("is the venv, or is the version of the tool"): reproduced with the **same** `ffmpeg` native project, **twice in a row**, same command exactly as
`video-audio-mcp` used (`-c copy`, without reencoding — your own note in the spec says *"copy works - unemployment NO enters failedback"*):

```
$ ffmpeg -i corpus/video/trivial.mp4 -c copy -f matroska t1.mkv
$ ffmpeg -i corpus/video/trivial.mp4 -c copy -f matroska t2.mkv
$ cmp t1.mkv t2.mkv
t1.mkv t2.mkv differ: byte 221
```

Same size (552 079 B — **the same as `vam_trivial.mkv`**), `sha256` different. The bytes that differ are the EBML field `0x73C5` (a track/securment ICU) — **libavformat generates it randomly in each mux**, even copying the flow without recodifying. Repeated with WebM (`libvpx`/`libvorbis`): same pattern, same field EBML, offset different but the same mechanism. **It is not a venv problem or tool version: the format itself is not
guarantees reproducibility byte a byte.** Confirm with mechanism measured what the manifest already suspected with a generic phrase ("timetamp metadata").

**Declared in `ci/evidencia-irreproducible.txt`**, with the measure quoted. `ci/heredado.json` with `"binarios": []`.

### 4.3 Final State

| File | Before | After |
|---|---|---|
| `trivial_converted.gif` | loose binary inherited | **deleted**, reproducible (§4.1) |
| `vam_trivial.mkv` | loose binary inherited | **declared evidencia-irreproducible.txt** (§4.2) |
| `trivial_converted.webm` | loose binary inherited | **declared evidencia-irreproducible.txt** (§4.2) |

`ci/integridad.py` → `binarios`: **0 inherited · 0 new · 0 arranged · 3 routes declared evidence** (was 1 before this round — 2 new lines, `vam_trivial.mkv` and
`trivial_converted.webm`).

---

## 5. Expected side effect, and why it does not fix in this round: `test_sondeo` caduca

Fix `.pcd`... wait, no: fix TGA/CUR and RAM `_datos` **plays code inside the call closure `verificar()`** (`FIRMAS`, `_datos`). That moves the component `contrato` of the footprint `filex/huella.py` — is exactly the mechanism that `C43` (round 5) closed: **the system is designed to make this happen**, and here he does.

**MEASURED, with the project's own harness** (`bench/salidas-huella/resellar.py --comprobar`, without writing: the five footprints kept in `filex/sondeo/*.json` **They don't match** with which calculates the HOY algorithm over the tree now (`coincide_con_algoritmo_viejo: False` in the five). It is the exact check required by the pitfall 61 before deciding between re-selling and re-sounding, and gives the answer: **this is NOT a
algorithm change — it's real code that changed. We have to RESONDEAR, not remark.**

Consequences in the suite: `pruebas/test_sondeo.py::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`
**fails**, with the five engines (`imagemagick`, `ffmpeg`, `doc_calibre`, `doc_libreoffice`,
`doc_pandoc`) reporting `['contrato']` expired. **I don't fix it by hand editing the print** —that would be exactly the blind sealed that `C43` came to avoid—and **I don't re-sound the five engines in this round**: are real measures on ImageMagick/FFmpeg/LibreOffice/Pandoc/Calibre, a work of the scale of the original probes (`bench/sondeo-imagemagick.md`,
`bench/sondeo-ffmpeg.md`, etc.), not something that fits at the end of the `C31`/`C32`/`C40`.

**It gets red, by the way, and it's declared here with all his letters**: is the fingerprint system working exactly as it was designed, not a bug of mine to fix. **New PENDIENT:
resonate the five engines after `C31`** — anyone who does it can leave
`bench/salidas-huella/resellar.py --comprobar` to confirm in each file if it really needs to resonate or if the tree has changed more since then.

---

## 6. Verification of this PR

- **MEASURED — Integral suite**, `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe -m pytest pruebas/ -q`:
  **451 passed, 3 skipped, 127 subtests passed, 2 failed** in 207,62 s.
  - **1 expected and explained** (§5): `test_sondeo::SelladoDelDisco::test_ningun_motor_disponible_tiene_el_sondeo_caducado`.
    It is neither noise nor regression — it is determinist, mechanistic, and confirmed by the harness itself `resellar.py` of the project.
  - **1 machine failure**, code no: `test_cancelacion_procesos::DuenoMuerto::test_un_working_sin_dueno_vivo_se_detecta_y_se_cierra` (the same test that flaky already came out on the base line of the round 5, same mechanism — pitfall 101). **It's isolated** (1 passed en 2,08 s). Do not touch any modules of this branch.
- **Interpreter:** `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe` = **3.11.9** (the same as seals `filex/sondeo/*.json`, although this round doesn't sound anything).
- **Environment:** Windows 10, *worktree* in `C:\`. Docker Desktop / WSL2 **UP** throughout the batch (verified with `docker info` before the suite; also used for the reproducibility cut `.mkv`/`.webm`/`.gif` of §4, with the `ffmpeg` **native** of the project, no container).
- **What was left out and why:** resonate the five engines after `C31` (§5, declared, out of reach; the three orphaned firms `alp`/`iff`/`rar` of the bidirectional audit (§2.4, need to measure which engine writes them before deciding the extension); `git_ls-files` confirms that everything is touched `git add`, including line `evidencia-irreproducible.txt` and the
  `git rm` GIF.
- **Machine state:** shared throughout the batch — the only timing failure (up) is consistent with containment, not with a defect of this branch.
- **`ci/integridad.py`:** **MEASURED**, 9/9 in green (`Todo en orden.`), with `PYTHONIOENCODING=utf-8` (Windows console uses `cp1252` by default and the script emoji — invocation nuance, not a script defect, already observed in the previous round).

## 7. Risks and pending

- **Resondear the five engines** (§5) is the most expensive and most urgent slope left by this round: as long as it is not done, those five files of `filex/sondeo/*.json` apply in mode
  `sin_sondear` for the component `contrato` — degraded, not false, but degraded.
- **`alp`/`iff`/`rar` orphans** (§2.4): three table lines, PENDING to decide with measure, not with reading.
- **New pitfall singers `CLAUDE.md`**, I do not write (only consolidation plays teachers): (a) the Matroska/WebM randomized EBML UID as a MEASURED cause of binary irreproducibility, more general than "timetamp metadata"; (b) fixing a real defect of the contract almost always caduca `contrato` in the entire probe — the cost of a correction
  `verificador.py` it's not just the correction, it's the resonance that follows.

## Delivery

Commit en `edicius2002/filex-cpu`. No PR is pushed or open — the teacher does.
