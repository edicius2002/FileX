# `bench/salidas-firmas/` — raw data F1 (the vocabulary of contract signatures)

**All that's left here is TEXT** (scripts, `.json` of results and logs): **1,9 MB**.
There is no single versioned binary output. Files that the censuses write —the 423 output formats, output formats 598 edges with refurbished and seeds— **are generated and deleted within a disposable directory** (`%TEMP%/…/scratchpad/f1`, fixed with the environment variable `F1_TMP`) and **never touch the root of the repository or `bench/`**.

**Nothing has been changed `bench/salidas-aristas/`**: read `muestra.json`,
`semi_entrada.json`, `semi_salida*.json` and it matters `verificador_congelado.py`.
It's not touched either `bench/salidas-referencia/referencia.json`, nor `corpus/`, nor
`repos/`, nor any master document. **The GPU has not been used or its lock has been ordered.**

---

## Instruments

| File | What it does | Order exact |
|---|---|---|
| `_analiza_muestra.py` | Lee (no touching)) `bench/salidas-aristas/muestra.json` and recalculate the starting point of E1: how many destinations had the point 1 and evaluation **why** they didn't have it | `python bench/salidas-firmas/_analiza_muestra.py` |
| `_formatos.py` | Extrae from the 20 convertX adapters input and output formats and builds the three demand proxies (golden pattern, SnapOtter, not adapters)) | `python bench/salidas-firmas/_formatos.py` |
| `_censo_firmas.py` | **Empirical census in Windows**: writes each FFmpeg output format / ImageMagick / Ghostscript 2-3 times with different contents and measure which positions of the 64 first bytes match | `set F1_TMP=<dir desechable>` · `python bench/salidas-firmas/_censo_firmas.py local` |
| `_cont_firmas.py` | Same thing inside `filex-convertx` for graphicsmagick, Pandoc, caliber, LibreOffice, vips, inkscape, potrace, assimp, dasel, libjxl, libheif, vtracer, resvg and dvisvgm | `docker cp bench/salidas-firmas/_cont_firmas.py filex-convertx:/tmp/f1/` · `docker cp bench/salidas-firmas/formatos.json filex-convertx:/tmp/f1/` · `docker exec filex-convertx python3 /tmp/f1/_cont_firmas.py` · `docker cp filex-convertx:/tmp/f1/cont_firmas.json bench/salidas-firmas/firmas_censo_contenedor.json` |
| `_cont_pandoc3.py` | **Seed bias control**: repeat them 64 Pandoc destinations with a third seed that begins by prose instead of by a title | `docker cp bench/salidas-firmas/_cont_pandoc3.py filex-convertx:/tmp/f1/` · `docker exec filex-convertx python3 /tmp/f1/_cont_pandoc3.py` · `docker cp filex-convertx:/tmp/f1/pandoc3.json bench/salidas-firmas/pandoc3.json` |
| `_clasifica.py` | Together the two censuses and groupings 502 destinations by common prefix | `python bench/salidas-firmas/_clasifica.py` |
| `_categorias.py` | **The three categories**, with the healing (and its motive) of the four biases of the method | `python bench/salidas-firmas/_categorias.py` |
| `_vocabulario.py` | Inventory of old vocabulary compared with the new | `python bench/salidas-firmas/_vocabulario.py` |
| `_valida_tabla.py` | **The Test of Fake-Black Positives**: writes the 385 local destinations and pass the point 1 on each legitimate output | `python bench/salidas-firmas/_valida_tabla.py` |
| `_regresion53.py` | **The slack**: the 53 gold standard outputs with the two engines, plus the faults manufactured | `python bench/salidas-firmas/_regresion53.py` |
| `_remuestra.py` | Reejecuta **the same sample E1** (498 + 100) and measure the point 1 with the old vocabulary and with the new | `python bench/salidas-firmas/_remuestra.py` |
| `_analiza_remuestra.py` | The report figure and the distribution of the 88 % | `python bench/salidas-firmas/_analiza_remuestra.py` |
| `_g6.py` | Apply the rule **G6** at 598 rows already measures rematerializing only the 188 input seeds, without re-examine | `python bench/salidas-firmas/_g6.py` |
| `_categoria3.py` | The design question: the 22 destinations where `magick` delivers a PNG, and the blind spot of the headless crude | `python bench/salidas-firmas/_categoria3.py` |
| `_coste.py` | Extended vocabulary end, with the two noise witnesses | `python bench/salidas-firmas/_coste.py` |
| `_inventario_cont.sh` | `command -v` of the 24 binaries inside the container | `docker cp … filex-convertx:/tmp/inv.sh` · `docker exec filex-convertx sh /tmp/inv.sh` |

## Results

| File | Contents | Report section |
|---|---|---|
| `formatos.json` | The 895 input and input formats 502 for the output, by adapter, with the three proxies of demand | §1 |
| `firmas_censo_local.json` | Empirical census of FFmpeg (202), ImageMagick (183) and Ghostscript (18): hexadecimal headers of each sample | §2 |
| `firmas_censo_contenedor.json` | Idem for the 14 engines of container | §2 |
| `pandoc3.json` | Control of three seeds over the 64 destinations of Pandoc | §2.3 |
| `clasificacion.json` | The 502 destinations with their common prefix, length and two-sample headers | §2 |
| `categorias.json` | **The 502 destinations in the three categories**, with old and new vocabulary, and the motive of each verdict | §3 |
| `vocabulario.json` | The 24 old names, the 147 new and new 338 extensions | §4 |
| `valida_tabla.json` | 385 local destinations written and passed by the point 1 | §6.2 |
| `regresion53.json` | The 53 gold standard outputs × 2 engines, more 9 manufactured failures | §6.1 |
| `remuestra.json` | The 598 edges of E1 with old signature, new signature and verdict of the point 1 | §5 |
| `resumen_remuestra.json` | The figure, the distribution of the 88 % and the list of suspects | §5 |
| `g6.json` | The 19 edges of the sample in which G6 it shoots, with the signature of the entrance of each of the 188 formats | §5.4 |
| `categoria3.json` | The 22 destinations that return a PNG and the experiment of crude | §7 |
| `coste.json` | Cost of `firma_real` old/new and contract on 53 | §6.3 |
| `muestra_inventario.json` | The 257 destinations and 188 origins other than the sample of E1 | §5 |
| `log-*.txt` | The screen output of each round, including the noise witnesses | — |

## Full reproduction

```
set F1_TMP=%TEMP%\f1
python bench/salidas-firmas/_formatos.py
python bench/salidas-firmas/_censo_firmas.py local
docker cp bench/salidas-firmas/_cont_firmas.py filex-convertx:/tmp/f1/_cont_firmas.py
docker cp bench/salidas-firmas/formatos.json  filex-convertx:/tmp/f1/formatos.json
docker exec filex-convertx python3 /tmp/f1/_cont_firmas.py
docker cp filex-convertx:/tmp/f1/cont_firmas.json bench/salidas-firmas/firmas_censo_contenedor.json
docker cp bench/salidas-firmas/_cont_pandoc3.py filex-convertx:/tmp/f1/_cont_pandoc3.py
docker exec filex-convertx python3 /tmp/f1/_cont_pandoc3.py
docker cp filex-convertx:/tmp/f1/pandoc3.json bench/salidas-firmas/pandoc3.json
python bench/salidas-firmas/_clasifica.py
python bench/salidas-firmas/_categorias.py
python bench/salidas-firmas/_vocabulario.py
python bench/salidas-firmas/_valida_tabla.py
python bench/salidas-firmas/_regresion53.py
python bench/salidas-firmas/_remuestra.py
python bench/salidas-firmas/_analiza_remuestra.py
python bench/salidas-firmas/_g6.py
python bench/salidas-firmas/_categoria3.py
python bench/salidas-firmas/_coste.py
```

**None of this needs GPU.** Local census takes ~4 min, the container ~13 min (LibreOffice and Calibre are the 90 %), the refurbishment of the sample ~12 min.

**Seeds.** The census uses three images of noise with different seeds and geometries (64×48, 100×70, 37×23), three videos with different pattern, duration **and audio track**, three audios (synthesis 440 Hz, white noise, breast 110 Hz), two subtitles and two PDFs. The reasons for them being different to that point are in §2.2 of the report: with two breasts of the same phase, raw PCM formats came out with a "marker" of the 64 bytes that was
the signal.
