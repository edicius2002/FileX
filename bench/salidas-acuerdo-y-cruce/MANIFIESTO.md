# MANIFIESTO — `bench/salidas-acuerdo-y-cruce/`

Round 7, worker2. Raw data `bench/acuerdo-y-cruce.md`: `C20` (§1), `C23` (§2) and the resonating of the five engines after `C31` (§3). Rule §6: name, size, sha256, exact order.
PNG (large, regenerable) rays have been erased; their order remains. The binary outputs of the documentary/ImageMagick/FFmpeg engines of the resonating **don't turn around** — live, just like before this round, erased, with order in `bench/salidas-sondeo-{im,ff,doc}/`.

## 1. `C20` — the agreement `spa`/`eng` outside Ghostscript

`_c20_acuerdo.py` rasterizes each document to **native dpi** (`magick -density N -units PixelsPerInch`) and run Tesseract 5.5.0 **twice** inside `filex-c13` (`--psm 3`, `-l spa` and `-l eng`), via `docker run --rm --init --entrypoint timeout --workdir /work ...` — the `--init` prevents `timeout` PID's left 1 (CLAUDE.md, finding of 28/08); the `--workdir` + relative routes avoids a failure of `tesseract` with absolute routes that were not investigated beyond two
attempts.

Command: `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-acuerdo-y-cruce/_c20_acuerdo.py` (Docker up, image `filex-c13`).

| File | Bytes | SHA-256 |
|---|---:|---|
| `_c20_acuerdo.py` | 6621 | `2dc802ad…00ba` |
| `acuerdo_c20.json` | aggregated result | `c93c0ca9…3296` |
| `escaneado_d1_150ppp_spa.txt` / `_eng.txt` | 84 / 84 | `f5593ee4…913a` (the two identical) |
| `patologico_escaneado_200ppp_spa.txt` / `_eng.txt` | 83 / 83 | `b7c05f48…6cf9` (identical) |
| `escaneado_d2_100ppp_spa.txt` | 89 | `515748f3…ad560` |
| `escaneado_d2_100ppp_eng.txt` | 88 | `7b042398…06a25` |
| `escaneado_d3_100ppp_spa.txt` / `_eng.txt` | **0 / 0** | `e3b0c442…852855` (sha of the void — the pitfall of silence, §1.2 of the report) |
| `escaneado_d4a_200ppp_spa.txt` | 615 | `26503416…d91` |
| `escaneado_d4a_200ppp_eng.txt` | 621 | `95f5ff17…ec6` |
| `escaneado_d4c_200ppp_spa.txt` | 611 | `92de9e84…0a2` |
| `escaneado_d4c_200ppp_eng.txt` | 615 | `b083d56c…91` |
| `escaneado_d4_200ppp_spa.txt` | 358 | `605778d4…18b` |
| `escaneado_d4_200ppp_eng.txt` | 347 | `e7fb155d…5c5` |
| `escaneado_d4e_200ppp_spa.txt` / `_eng.txt` | **0 / 0** | `e3b0c442…852855` (empty again, same pitfall) |
| `psm6_d3_spa.txt` | 151 | `dd9215e6…58a` — control: `--psm 6` on `d3` It's not silent, it's hallucinating |
| `psm11_d3_spa.txt` | 249 | `1f996e0b…ffd` — control: `--psm 11`, equal |

Rasters (both broken, reproduced as): `magick -density <ppp nativos de cada documento, tabla en el informe §1> corpus/pdf/<doc>.pdf[0] -units PixelsPerInch -flatten <doc>_<ppp>ppp.png`.

## 2. `C23` — the eleven point curve of the cross in process/`magick`

`_c23_cruce.py` synthetic PNG manufactures (`magick -size WxH -seed 20260903 plasma:fractal +noise Gaussian -depth 8`, TrueColor, without intertwining) in eleven sizes (proportion 2:1, 0,0098 to 5,12 Mpx) and measure, median n=9 with warming: `filex.verificador.png_tinta_cajas()` against `magick -crop ... -format "%[fx:standard_deviation]" info:` by subprocess, on a PROPOSIONAL (30–70 % width, 46–54 % of the high).

Command: `D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-acuerdo-y-cruce/_c23_cruce.py`

| File | Bytes | SHA-256 |
|---|---:|---|
| `_c23_cruce.py` | 4621 | `2f46aae7…a2` |
| `cruce_c23.json` | aggregated result, 11 rows | `5d1949fb…3d3` |

The 11 synthetic PNGs (`sint_<ancho>x<alto>.png`, deleted) are reproduced with the order quoted above, with the `-seed` declared fixed — determinist (pitfall 22 of `CLAUDE.md`: without `-seed`, the gaussian noise would not be reproducible).

## 3. The resonating of the five engines after `C31` (round 6)

**Why:** `C31` (round 6) changed `FIRMAS` (discrimination against TGA/CUR) and `_datos()` (RAM) within the closure of calls `verificar()`, so the component `contrato` of the five
`filex/sondeo/*.json` expired — confirmed `bench/salidas-huella/resellar.py --comprobar` (the five fingerprints are on `coincide_con_algoritmo_viejo=False`: is not a change of algorithm, it was necessary to RESONDEAR `bench/acuerdo-y-cruce.md` §3 for the result (**0 REAL/NOMINAL verdict differences in the 172 edges**) and interaction with `C43` (granularity of the field
`interprete`, §3.3 of the report).

### 3.1 ImageMagick — 62 edges (`bench/salidas-sondeo-im/`, harness not touched, only copied)

Seeds reproduced byte (`sha256` verified against `bench/salidas-sondeo-im/MANIFIESTO.md`, safe `D.png`: same size, `sha256` different — PNG metadata with time mark, no content, pitfall 22). Order, with `$S`/`$O` disposable outside the repository:

```
python bench/salidas-acuerdo-y-cruce/_sonda_im_r7.py   $S $O bench/salidas-acuerdo-y-cruce/barrido_im.json
python bench/salidas-acuerdo-y-cruce/_ico256_r7.py     $S $O bench/salidas-acuerdo-y-cruce/ico256.json
python bench/salidas-acuerdo-y-cruce/_hacer_json_im_r7.py \
       bench/salidas-acuerdo-y-cruce/barrido_im.json bench/salidas-acuerdo-y-cruce/ico256.json \
       bench/salidas-acuerdo-y-cruce/imagemagick_nuevo.json
python bench/salidas-acuerdo-y-cruce/_sellar_r7.py imagemagick \
       bench/salidas-acuerdo-y-cruce/imagemagick_nuevo.json bench/acuerdo-y-cruce.md
```

`_sonda_im_r7.py`/`_hacer_json_im_r7.py` are **verbatim copies** of
`bench/salidas-sondeo-im/{sonda_im.py,hacer_json.py}` with only `RAIZ` edited to this *worktree* ("A file output by agent" rule — the other harness is not touched). `_ico256_r7.py` is new: reproduces the remeasure block `bench/sondeo-imagemagick.md` §3.2, that had not been saved as a script.

| File | Bytes | SHA-256 |
|---|---:|---|
| `_sonda_im_r7.py` | 8508 (with RAIZ edited) | `b66dc65a…225d` |
| `_hacer_json_im_r7.py` | 3879 (with RAIZ edited) | `aadd4de5…9b81` |
| `_ico256_r7.py` | 1876 | `d752b92e…0047` |
| `barrido_im.json` | 124 rows | `0d43904f…4cb` |
| `ico256.json` | 7 rows | `41b56732…3b7` |
| `imagemagick_nuevo.json` | 62 edges, 62 actual / 0 nominal | `ec4723cd…0b1` |

### 3.2 ffmpeg — 70 edges (`bench/salidas-sondeo-ff/`, harness not touched, only copied)

```
python bench/salidas-acuerdo-y-cruce/_preparar_fuentes_r7.py $FD/fuentes
python bench/salidas-acuerdo-y-cruce/_sondear_ff_r7.py       $FD 3
python bench/salidas-acuerdo-y-cruce/_escribir_json_ff_r7.py $FD
python bench/salidas-acuerdo-y-cruce/_sellar_r7.py ffmpeg filex/sondeo/ffmpeg.json bench/acuerdo-y-cruce.md
```

`_escribir_json_ff_r7.py` write **directly** in `filex/sondeo/ffmpeg.json` (so he does his original, `DESTINO` self-default `RAIZ`): is the destiny itself, not an intermediate. 68 actual, 2 nominal (`mkv>m4a`, `mov>m4a` — the same reason that the file already declared: tolerance of contract duration, without change).

| File | Bytes | SHA-256 |
|---|---:|---|
| `_preparar_fuentes_r7.py` | verbatim copy | `58819ce4…6b0` |
| `_sondear_ff_r7.py` | verbatim copy | `207e476d…215` |
| `_escribir_json_ff_r7.py` | verbatim copy | `a6647885…298` |

`resultados.json` (97 649 B, the crude of the sweep) was generated in `$FD` (disposable outside the repository) and did not cop up here — it is summed up in its own `bench/acuerdo-y-cruce.md` §3 and reproducible with the order above.

### 3.3 The three container engines — 40 edges (`bench/salidas-sondeo-doc/`, SITE)

**Nothing was copied here**: `bench/salidas-sondeo-doc/_*.py` self-defying their `RAIZ` from its own location (3 levels above), so running them in their original directory already points to this *worktree* — is the canonical location that your own `MANIFIESTO.md` documents as reproducible, and `C31`/`C43` they don't touch any logic of that directory `bench/salidas-sondeo-doc/MANIFIESTO.md` (Docker up, image `filex-c13`):

```
python bench/salidas-sondeo-doc/_sonda23.py
python bench/salidas-sondeo-doc/_sonda_p5.py
python bench/salidas-sondeo-doc/_d2.py
python bench/salidas-sondeo-doc/_repro.py
python bench/salidas-sondeo-doc/_tabla_sondeo.py
python bench/salidas-acuerdo-y-cruce/_sellar_r7.py doc_calibre     filex/sondeo/doc_calibre.json     bench/acuerdo-y-cruce.md
python bench/salidas-acuerdo-y-cruce/_sellar_r7.py doc_libreoffice filex/sondeo/doc_libreoffice.json bench/acuerdo-y-cruce.md
python bench/salidas-acuerdo-y-cruce/_sellar_r7.py doc_pandoc      filex/sondeo/doc_pandoc.json      bench/acuerdo-y-cruce.md
```

The binary outputs (`out/`, `out-p5/`, `out-d2/`, `out-repro/`, 313+277+144+300 KB) and the four seeds manufactured (`entradas/entrada.{mobi,azw3,pptx,xlsx}`) **they're erased when they're finished** — same criterion that already applied the directory before this round. `d2.json`,
`sonda-p5.json`, `sonda23.json` and `repro.json` remained **updated on site** (same rule as applied to `filex/sondeo/doc_*.json`: is shared infrastructure designed to re-execute, not a new device by agent).

`doc_{calibre,libreoffice,pandoc}_crudo.json` they're the one **copy prior to sealing** of
`filex/sondeo/doc_*.json` (before `_sellar_r7.py` add `huella`/`interprete`) — they're kept here because `_tabla_sondeo.py` writes directly about the destination and without this copy there would be no trace of the crude.

| File | Bytes | SHA-256 |
|---|---:|---|
| `doc_calibre_crudo.json` | 8 edges, 8 actual | `e6fee421…4ac` |
| `doc_libreoffice_crudo.json` | 16 edges, 16 actual | `e4fb9067…094` |
| `doc_pandoc_crudo.json` | 16 edges, 16 actual | `d8539c59…8e5` |

### 3.4 The sealed — `_sellar_r7.py`

Add `huella` (`filex.huella.de_motor_por_nombre`, calculated NOW) e `interprete` (`filex.huella.interprete_actual()`, the greater granularity `C43` in this round) to each raw JSON, with `nota_huella` explicitly stating **RESONO, not reprinted by algorithm** (pitfall 44: the note is part of the contract and you have to tell the truth).

| File | Bytes | SHA-256 |
|---|---:|---|
| `_sellar_r7.py` | 1912 | `affb8e48…00c` |
