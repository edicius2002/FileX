# Probing 62 ImageMagick conversions

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/sondeo-imagemagick.md)

**Agent S1 · 22/08/2026 · build `imagemagick 7.1.2-21` (Q16-HDRI)** Date delivered: `filex/sondeo/imagemagick.json` · Outputs: `bench/salidas-sondeo-im/`

---

## 0. Summary

The execution of the **62 edges** that `filex/motores.py` declared `sin_sondear` for ImageMagick, **two seeds each**, with `FileX.convertir()` — i.e. the five-point contract, the disposable directory and the point census 5 inside the conversion, not after.

| | |
|---|---|
| Soundtracks | **62** (124 cells: 62 × 2 seeds) |
| **`real`** | **62** |
| **`nominal`** | **0** |
| Scriptures out of the declared (point 5) | **0 of 124** |
| Outputs with the wrong format | **0 of 117** |
| ImageMagick after applying the probe | **67 actual, 0 `sin_sondear`** (they were 5 actual / 62 without sounding) |
| Full Graph | 119 actual · 93 `sin_sondear` · 3 nominal |
| Tests | **82 past + 6 jumped**, like before |

**Zero `nominal` is the least interesting result possible, and we have to say this: in the raster field→single-engine raster catalogs do not lie.** The 41,0 % of ghost edges of `bench/aristas-nominales.md` it doesn't show up here, and it makes sense, those were edges *between different motors and families*; these are eight image formats within the same codec-hub. **The lesson is from
method, not number: if the probe had stopped `rc==0` I would have given 62 of 62 anyway, and he would have lost everything §1 to §4.** What follows is what appears when you look at what the `rc=0` lid.

---

## 1. The main finding: `*→ico` returns `rc=0` and declares a width that has no

**MEASURED.** The `ICONDIRENTRY` of an ICO file saves width and height in **one byte each** (0 means 256). ImageMagick 7.1.2-21 writes there `ancho & 0xFF` without checking anything, and **the error only appears above 512 px**.

Three regimens, with the threshold attached to a pixel:

| Side | `rc` | What do you write | What an external reader sees |
|---|---|---|---|
| 1–256 px | 0 | correct | correct |
| **257–512 px** | **0** | ICO valid for signature, **`ICONDIRENTRY` with `lado & 0xFF`** | **the wrong geometry** |
| ≥513 px | 1 | file for **0 bytes** | — |

Bytes 6–7 file (width, top of the icon directory):

```
t255.ico  ... 0100 ff8f ...  -> 255 x 143      correcto
t256.ico  ... 0100 0090 ...  -> 0(=256) x 144  correcto
t257.ico  ... 0100 0191 ...  ->   1 x 145      la imagen es 257x145
t320.ico  ... 0100 40b4 ...  ->  64 x 180      la imagen es 320x180
s512.ico  ... 0100 0000 ...  -> 0(=256) x 256  la imagen es 512x512
```

**Confirmed by an independent reader** (Pillow 10.4.0, `.venv-ai`, pillow reads the directory, not the BMP embedded, and warns:

```
t257.ico  PIL ve (257,145)  sizes=[(1, 145)]     UserWarning: Image was not the expected size
t320.ico  PIL ve (320,180)  sizes=[(64, 180)]    UserWarning: Image was not the expected size
s512.ico  PIL ve (512,512)  sizes=[(256, 256)]   UserWarning: Image was not the expected size
```

**`magick identify` he's fine** —says 320×180— because it reads the head of the embedded BMP, which does keep the width in 32 bits. **The engine that writes it wrong is the only one who reads it right.** It's exactly the pattern `magick x.png y.group4`:
`rc=0`, right signature, content that is not the one that declares itself, and here is worse, because there is no notice in `stderr`.

**FileX's contract doesn't catch him**, and for a specific reason that is measured in §4:
the probe of the verifier recognizes the **firm** `ico` but he can't read his
**head**, so the points 3 and 4 they're out of cover and the verdict stays in `ok_parcial`. Not even the point 4 (order against obtained) nor the rule G6 can say nothing.

The threshold is by dimension, not by area: `1920×100` and `100×1920` both of you fail.
The upper limit is bound between **512 (write) and 513 (`rc=1`)**, measured point to point 513, 520, 528, 544, 560, 568 and 576.

**And the `rc=1` leave it alone:** the disposable directory census returns
`{'salida.ico': 0}`. Without R18, a file 0 bytes with the name requested would stay in the destination. **R18 contains it; without it; R18 this is a silent seven-star fault.**

### Practical implications

The seven edges `*→ico` (`png`, `jpg`, `webp`, `avif`, `gif`, `bmp`, `tif`) flaws with `rc=1` on seed A (1920×1080) and work on the B (200×200).
They declare **`real` with the precondition written in the `motivo`**, because the capacity exists: what there is a limit of FORMATO, not a motor that does not know.
What FileX should do with that is in §6.

---

## 2. `bmp→pdf` delivery of a page **2,54× smaller**, with `veredicto: ok`

**MEASURED.** The same 1920×1080 pixels, the same order, the same `-density 150`:

| Source | `/MediaBox` of the PDF | implied dpi |
|---|---|---|
| `avif`, `gif`, `jpg`, `tif`, `webp` | `0 0 921.6 518.4` | 150 |
| **`bmp`** | **`0 0 362.835 204.094`** | **381** |
| `ico` (256×144) | `0 0 122.88 69.12` | 150 |

`921,6 / 362,835 = **2,540**`. And with seed B (200×200): 96×96 st in all,
**37,7953** in `bmp` — `96 / 37,7953 = **2,540**` it's the centimeter factor→inch, exact in the two seeds.

**The cause: `-density N` not fix dpi, fix a NUMBER on the units that declare the image.** The BMP that ImageMagick writes declares `Units: PixelsPerCentimeter`, so `-density 150` are 150 px/cm = 381 dpi, and the page comes out 12,8×7,2 instead of 32,5×18,3 cm.

**Auto-Correct:** my first hypothesis was the COMMAND of the arguments —
`motores.py` put it on `-density` **after** of the input file, and in ImageMagick that normally changes the meaning. **Refuted, with the A/B of four cells:**

```
magick A.bmp -density 150 out.pdf                       -> 362.835 x 204.094
magick -density 150 A.bmp out.pdf                       -> 362.835 x 204.094   (el orden NO importa)
magick A.bmp -units PixelsPerInch -density 150 out.pdf  -> 921.6 x 518.4
magick A.bmp -density 150 -units PixelsPerInch out.pdf  -> 921.6 x 518.4
```

Correction is **`-units PixelsPerInch`**, in either of the positions.

And there's an aggravating statement: the edge `imagen→pdf` recorded in
`filex/motores.py` with `parametrizacion="densidad_ajustada_a_pagina"` and the module docstring says *«density `imagen→pdf` be shredded to the page, not fixed — with `-density 150` produces a A3 and a half»*. **The code puts
`-density 150` fixed** (`motores.py:189`). The declared parameterization is not the one that runs, and **parameterization is one of the five dimensions of the edge**: an edge whose name of parameterization lies is an edge who lies.

**Pixels are fine.** Rasterization every PDF to 400 dpi and re-sampling the geometry of origin, MRI **0,0020–0,0035** what's wrong is the box on the page — and **the contract declares `ok` (6/6)** 'Cause the point 3 don't look at him `/MediaBox`.

---

## 3. The sweep

### 3.1 Method

- **`FileX.convertir()`, never `magick` hair.** Contract, disposable and census enter alone, which is design.
- **Edge graph by measurement.** Without this the planner does not execute the wizard who wants to smile: `tif→pdf` without sounding it costs 3,2 and
  `tif→png→pdf` (2 real edges) costs 2,2, so he wins the two-leap road and the probe motif never runs. It's a pitfall of the own cost design and you have to tell it.
- **Two seeds, for the third bias rule** (`CLAUDE.md` §3): A =
  `tipico.png` 1920×1080 with **alpha trivial** (`min(α)=1`, pitfall 1); B =
  `alpha.png` 200×200 with **alpha Real** (`min(α)=0`). Served, and numbered:
  **8 of 62 edges change from `fallo` to no-`fallo` according to the seed, and 14 of 62 change of verdict.** With one seed, seven edges would be `nominal` (§1) or one would be `nominal` (§4.2) according to which one would have chosen.
- `ms` = **median of 3** in the seed A. n=1 in the B, which is a seed witness, not time.
- Heat heating 3 boots `magick` before chronomerar (pitfall 7).
- Explicit timeout **120 s** in every invocation. No exhaustion.

### 3.2 Noise witnesses — batch `SUCIA`

| Witness | Before | After | Read |
|---|---|---|---|
| Deriva (bow monohilo) | 26,6 ms | 26,5 ms | ratio **0,997**, without drift |
| Level (launch) `magick -version`, limit 20 s) | 20,9 ms | 17,2 ms | without any hit |

The two witnesses clean, and yet **the batch is labeled `SUCIA`**: active remote session and **two more officers working** (S2 in FFmpeg, S3 in container).
**The `ms` of this report serve to unpack within the batch, not to compare with another report.**

And seven `*→ico` do not have time comparable to others: their seed is
**D, of 256×144**, because 1920×1080 the edge doesn't exist
`"semilla": "D-256px"` in the JSON.

### 3.3 Cost per destination (median of the 7 origins, seed A, 1920×1080)

| Target | ms | | Target | ms |
|---|---:|---|---|---:|
| `bmp` | 87,6 | | `webp` | 271,3 |
| `tif` | 123,7 | | `png` | 336,4 |
| `pdf` | 220,3 | | `avif` | 640,0 |
| `jpg` | 229,3 | | **`gif`** | **815,3** |

Global median 233,4 ms. Extré: `ico→tif` **30,4 ms**, `avif→gif`
**1 922,7 ms** — a factor **63×** between the cheapest edge and the most expensive of the same engine. It is just what the field `ms` of the probe exists to unpack.

### 3.4 Table complete

`RMSE A` against the origin **without correcting for loss of format**: it serves to detect destruction, not to judge quality (see §5).

| edge | status | ms (A) | verdict A | verdict B | RMSE A | saving |
|---|---|---|---|---|---|---|
| `avif→bmp` | actual | 179.7 | ok_parcial | ok_parcial | 0.0010 |  |
| `avif→gif` | actual | 1922.7 | ok_parcial | ok_parcial | 0.0051 |  |
| `avif→ico` | actual | 38.3 | **failure** | ok_parcial | — | ≤256 px |
| `avif→jpg` | actual | 270.2 | ok_parcial | ok_parcial | 0.0029 |  |
| `avif→pdf` | actual | 340.5 | ok_parcial | ok_parcial | 0.2592 |  |
| `avif→png` | actual | 485.8 | ok_parcial | ok_parcial | 0.0000 |  |
| `avif→tif` | actual | 270.9 | ok_parcial | ok_parcial | 0.0001 |  |
| `avif→webp` | actual | 310.0 | ok_parcial | ok_parcial | 0.0037 |  |
| `bmp→avif` | actual | 700.8 | ok | ok | 0.0046 |  |
| `bmp→gif` | actual | 815.3 | ok | ok | 0.0085 |  |
| `bmp→ico` | actual | 26.1 | **failure** | ok_parcial | — | ≤256 px |
| `bmp→jpg` | actual | 229.3 | ok | ok | 0.0033 |  |
| `bmp→pdf` | actual | 355.2 | ok | ok | 0.4060 | **page 2,54× minor (§2)** |
| `bmp→png` | actual | 389.4 | ok | ok | 0.0000 |  |
| `bmp→tif` | actual | 123.7 | ok | ok | 0.0000 |  |
| `bmp→webp` | actual | 278.8 | ok | ok | 0.0033 |  |
| `gif→avif` | actual | 1075.3 | ok_parcial | ok_parcial | 0.0099 |  |
| `gif→bmp` | actual | 77.9 | ok_parcial | ok_parcial | 0.0000 |  |
| `gif→ico` | actual | 27.3 | **failure** | ok_parcial | — | ≤256 px |
| `gif→jpg` | actual | 233.4 | ok_parcial | ok_parcial | 0.0095 |  |
| `gif→pdf` | actual | 275.5 | ok_parcial | ok_parcial | 0.2945 |  |
| `gif→png` | actual | 538.6 | ok_parcial | **failure** | 0.0000 | **false positive I4 (§4.2)** |
| `gif→tif` | actual | 175.0 | ok_parcial | ok_parcial | 0.0000 |  |
| `gif→webp` | actual | 271.3 | ok_parcial | ok_parcial | 0.0091 |  |
| `ico→avif` | actual | 77.6 | ok | ok | 0.0065 |  |
| `ico→bmp` | actual | 32.1 | ok_parcial | ok_parcial | 0.0000 |  |
| `ico→gif` | actual | 81.4 | ok | ok | 0.0081 |  |
| `ico→jpg` | actual | 39.9 | ok | ok | 0.0049 |  |
| `ico→pdf` | actual | 38.3 | ok | ok | 0.2575 |  |
| `ico→png` | actual | 33.6 | ok | ok | 0.0000 |  |
| `ico→tif` | actual | 30.4 | ok | ok | 0.0000 |  |
| `ico→webp` | actual | 31.4 | ok | ok | 0.0054 |  |
| `jpg→avif` | actual | 516.2 | ok | ok | 0.0053 |  |
| `jpg→bmp` | actual | 86.1 | ok_parcial | ok_parcial | 0.0000 |  |
| `jpg→gif` | actual | 741.9 | ok | ok | 0.0065 |  |
| `jpg→ico` | actual | 28.8 | **failure** | ok_parcial | — | ≤256 px |
| `jpg→pdf` | actual | 215.0 | ok | ok | 0.3005 |  |
| `jpg→png` | actual | 336.4 | ok | ok | 0.0000 |  |
| `jpg→tif` | actual | 83.4 | ok | ok | 0.0000 |  |
| `jpg→webp` | actual | 208.1 | ok | ok | 0.0041 |  |
| `png→bmp` | actual | 194.8 | ok_parcial | ok_parcial | 0.0010 |  |
| `png→gif` | actual | 888.4 | ok_parcial | ok_parcial | 0.0089 |  |
| `png→ico` | actual | 30.7 | **failure** | ok_parcial | — | ≤256 px |
| `png→tif` | actual | 193.5 | ok_parcial | ok_parcial | 0.0000 |  |
| `svg→jpg` | actual | 82.9 | ok | ok | 0.0219 | rasteriza |
| `svg→png` | actual | 92.2 | ok | ok | 0.0000 | rasteriza |
| `svg→webp` | actual | 87.7 | ok | ok | 0.0209 | rasteriza |
| `tif→avif` | actual | 939.2 | ok_parcial | ok_parcial | 0.0040 |  |
| `tif→bmp` | actual | 292.2 | ok_parcial | ok_parcial | 0.0010 |  |
| `tif→gif` | actual | 877.8 | ok_parcial | ok_parcial | 0.0089 |  |
| `tif→ico` | actual | 30.9 | **failure** | ok_parcial | — | ≤256 px |
| `tif→jpg` | actual | 236.6 | ok_parcial | ok_parcial | 0.0032 |  |
| `tif→pdf` | actual | 209.6 | ok_parcial | ok_parcial | 0.2609 |  |
| `tif→webp` | actual | 306.8 | ok_parcial | ok_parcial | 0.0032 |  |
| `webp→avif` | actual | 579.1 | ok | ok_parcial | 0.0056 |  |
| `webp→bmp` | actual | 87.6 | ok_parcial | ok_parcial | 0.0000 |  |
| `webp→gif` | actual | 771.3 | ok | ok_parcial | 0.0062 |  |
| `webp→ico` | actual | 31.3 | **failure** | ok_parcial | — | ≤256 px |
| `webp→jpg` | actual | 177.8 | ok | ok_parcial | 0.0038 |  |
| `webp→pdf` | actual | 220.3 | ok | ok_parcial | 0.3011 |  |
| `webp→png` | actual | 331.4 | ok | ok_parcial | 0.0000 |  |
| `webp→tif` | actual | 100.7 | ok | ok_parcial | 0.0000 |  |

---

## 4. What the contract could not judge

**29 of 62 edges come out `ok` and 33 appear `ok_parcial`.** `ok_parcial` is not a defect of conversion: it is the contract saying *«I couldn't check it out»*, and know exactly what he couldn't check is worth more than the verdict.

### 4.1 The probe can't read the headers of BMP or ICO — 21 of 116 cells

```
sondear(png2bmp_A.bmp)  -> firma='bmp', categoria='desconocida', ancho=None, alto=None, profundidad=None
sondear(avif2ico_B.ico) -> firma='ico', categoria='desconocida', ancho=None, alto=None, profundidad=None
punto1_estado(...)      -> 'evaluado'   (la FIRMA sí está en el vocabulario)
```

Point 1 pass — the signature is — but the points **3 (properties declared)** and
**4 (order compared with the obtained)** declared **not covered** in the 14 cells
`*→bmp` and the 7 cells `*→ico`. Consequence: **all destinations `bmp` or `ico` has a roof `ok_parcial`, and the finding of §1 passes compared with the contract without anyone seeing it.**

It's the same family as the point of `CLAUDE.md` §5 about the four coverage states, but **a different step**: here the signature is in the vocabulary and what is missing is the **header reader**. A format may be `evaluado` at the point 1 and be opaque in 3 and the 4.

### 4.2 `gif→png` with 2 colors: the contract says `fallo` and conversion is EXACT

With seed B (`alpha.png` → GIF **2 colors**), `magick B.gif salida.png` returns `rc=0` and the contract tore him:

```
I4 · fallo · DEGRADACION DE PROFUNDIDAD no pedida ni inevitable
```

The entrance declares `Depth: 8-bit`; the output, `Depth: 2/8-bit`. But in a PNG
**palletized** that's it 2 it's the bits of the **pallet index**, not those of the channel: the components of the palette remain 8 bits.

```
magick compare -metric RMSE B.gif salida.png null:   ->   0 (0)
```

**RMSE 0,000000 — pixel to pixel identical.** The rule I4 deepth of index with depth of channel, and **erases a perfect conversion**: as the verdict is `fallo`, `nucleo._un_salto` return before `t.recoger()` and the output goes with the disposable directory. **The Arista is branded `real` for the reason written in the JSON**; mark it `nominal` I would have taken out of the graph
edge exact by a false positive, which is worse than the disease.

### 4.3 Point `4_alfa` never covered the entry declares alpha — 57 of 116 cells

`filex/contrato.py:verificar()` call `verificador.verificar(...)` **without
`alfa=True`**, so `min(α)` it is not calculated and the point remains uncovered as soon as the entry declares alpha channel **pitfall 1 confirmed number**: of seeds A, `A.png`, `A.gif` and `A.tif` declare alpha and the three give **`min(α) = 1,0` — trivial**. The contract cannot distinguish it, so it cannot require conservation or forgiveness.

What it would cost to close it, **MEASURED** (median of 5):

| File | `verificador.alfa_minimo` (in process) | `magick -format "%[fx:minima.a]"` |
|---|---:|---:|
| `A.png` 1920×1080 (2,07 Mpx) | **115,95 ms** | 667,77 ms |
| `A.tif` 1920×1080 | **104,59 ms** | 679,00 ms |
| `B.png` 200×200 (0,04 Mpx) | **0,43 ms** | 78,69 ms |

**And this MATIZA the rule of `CLAUDE.md` §5** *(«starting at ~0,1 Mpx, the outer probe»)*: for `min(α)` **the reader in process wins 5,8× to 2,07 Mpx**. It doesn't contradict `bench/contrato-quinto-punto.md` §4.3, I was **ink** (to travel and average all raster) and not `min(α)` (a reduction that works on a single channel). **The crossing of the 0,1 Mpx is FOR MEASURED, not a constant of
regime.** Honestly saving: `A.png` are 42 855 B for 2,07 Mpx — is a synthetic image that breaks down very cheap — and the launch of process `magick` weighing ~30–40 ms of the total.

In conversion numbers: close `4_alfa` I'd like to cost **+54 %** on `png→tif` in seed A (115,95 on 193,5 (ms) and **+1,3 %** in the B (0,43 on 33,9 ms).
**It's not free and not expensive always: it's a decision by size.**

### 4.4 Point 5 it's clean, and it's a result

**0 leftovers in 124 cells.** The rule N9 reports 117 cells that arrived at the contract *«the declared file carries the 100,0 % of written bytes»*.
None of these eight destinations generates auxiliary files — unlike
`magick … out.html`, that leaves a `_map.shtml`. **A point 5 that comes clean 124 times in a row does not show that about: it shows that the set of destinations that activate it is small and you need to know which is.**

---

## 5. Fidelity: the pitfall 24, with numbers

`*→jpg` with seed B gives a MRI **against origin** which seems catastrophic, and is not: the origin has alpha and the engine flatters it on white (`-background white -flatten`, that's right).

| edge | RMSE vs origin (`B.png`, with alpha) | RMSE vs. **ideal reference degraded** |
|---|---:|---:|
| `avif→jpg` | 0,8017 | **0,0185** |
| `bmp→jpg` | 0,8017 | **0,0168** |
| `gif→jpg` | 0,7994 | **0,0432** |
| `ico→jpg` | 0,7994 | **0,0432** |
| `tif→jpg` | 0,8017 | **0,0168** |
| `webp→jpg` | 0,8017 | **0,0168** |

Ideal reference = `magick B.png -background white -flatten ref.png`.
**Without that column, six correct conversions would be counted as destroyed** — that is literally the pitfall 24, now also measured in the alpha axis and not only in the gray.

**Alpha conservation: 7 of 7 destinations that admit it preserve.** With seed B (`min(α)=0`), the outputs `png`, `tif`, `webp`, `bmp`, `ico`, `avif` and
`gif` all return `min(α)=0`. `jpg` and `pdf` they don't admit it and they go out without alpha channel, which is what is expected.

**`svg→png` I'm just rasterization the text** — it's not the fault `resvg`. Measuring the text band (and 165–232) of `svg2png_A.png`: ink **8,38 %**, `min = 0,067` (there are black glyphs). Reminder: loss of `svg→raster` is that the text is no longer selectable, not disappearing; the graph already penalizes it with
`rasteriza=True`.

---

## 6. Changes I ask

**I haven't touched any `.py` of `filex/`.** Here's the three of us, with the exact diff.

### 6.1 GRAVE — THE `pedido` that reads the engine and the one that reads the contract is not the same

**MEASURED, three cells that close it on both sides.** `filex/motores.py` reads
`pedido["ancho"]` (line 168); `filex/verificador.py` reads
`pedido["params"]["ancho"]` (lines 3359, 4380, 4516, 4669). Nobody translates.

| `pedido` | The engine is re-dimensive? | Verdict | Output |
|---|---|---|---|
| `{"ancho": 800}` | **yes**, 800×450 | **`fallo` I1/V7** | **is lost** |
| `{"ancho": 800, "params": {"ancho": 800}}` | yes, 800×450 | `ok_parcial` | 800×450 |
| `{"params": {"ancho": 800}}` | **no**, 1920×1080 | `fallo` I1 | is lost |

The first row is what the CLI delivers: `filex/cli.py:86` does
`pedido = json.loads(args.params)` **plain**. I mean, today
`filex convertir a.png b.tif --params '{"ancho":800}'` produces a correct output and the pull `gif`, `webp` and `tif` does; about `bmp` and `ico`
**no**, 'Cause that's where the probe is blind (§4.1) — the same order passes or fails depending on whether the destination has a header reader.

The Verifier **already accepts flat form in two places** (`par.get("solo_audio") or pedido.get("solo_audio")`, line 3254;
`pedido.get("params",{}).get("ocr") or pedido.get("ocr")`, line 4798), so this is an internal inconsistency, not a deliberate contract **a line in the core**, that does not force to touch the verifier or to change what the CLI delivers:

```diff
--- a/filex/nucleo.py
+++ b/filex/nucleo.py
@@ _un_salto
-        res = contrato.verificar(dentro, entrada, dict(pedido, destino=arista.destino),
-                                 censo)
+        # El motor lee el pedido PLANO y el verificador lo lee bajo "params".
+        # Sin este espejo, `--params '{"ancho":800}'` sale `fallo I1/V7`: el
+        # motor obedece y el contrato, que no ve la peticion, llama al
+        # redimensionado "no pedido". MEDIDO en bench/sondeo-imagemagick.md §6.1.
+        espejo = {k: v for k, v in pedido.items() if k != "params"}
+        res = contrato.verificar(
+            dentro, entrada,
+            dict(pedido, params={**espejo, **(pedido.get("params") or {})},
+                 destino=arista.destino),
+            censo)
```

**Verified in memory** (patching `contrato.verificar` in a test session, without touching the file): with the patch, `{"ancho": 800}` gives `ok_parcial` and
**800×450**.

### 6.2 GRAVE — THE `pedido` only comes to the ÚLTIMO step, and the contract of the last leap compares against the intermediate

`nucleo._un_salto` receives `pedido if ultimo else {}`. Measured **before** to apply this probe when `png→tif` it was solved as `png→pdf→tif`:

```
filex convertir A.png cli.tif --params '{"ancho":800}'
  png→pdf [imagemagick]  rc=0  379 ms  contrato 5/6 → ok_parcial
  pdf→tif [ghostscript]  rc=0  717 ms  contrato 6/6 → ok
  salida: 1920x1080          <-- el ancho pedido se ignoró, y el veredicto es ok_parcial
```

**The width order was lost without any point of contract noting**, because the first step did not receive the order and the second compared it against the intermediate PDF, not against `A.png`.

**This probe accidentally fixes that pair** —`png→tif` happens to be direct, cost 1,0019 compared with 2,2 of the road of two leaps— **but the mechanism is still alive, and about `svg→pdf` it's worse**, measured with the tree as it remains after this probe:

```
filex convertir svg_A.svg out.pdf --params '{"dpi":400}'
  svg→jpg [imagemagick]  rc=0  126 ms  contrato 6/6 → ok      <-- NO recibe dpi: rasteriza a 480x240
  jpg→pdf [imagemagick]  rc=0  157 ms  contrato 6/6 → ok      <-- recibe dpi=400
  veredicto: ok        /MediaBox 0 0 86.4 43.2     (3,0 x 1,5 cm)
```

**Asking MORE resolution produced a small page with exactly the same 480×240 pixels, and the two steps pass the contract 6 of 6.** The `dpi` is a parameter of **first** step — the one who rashes the vector— and comes to the last, where it doesn't mean the same.

**I don't propose the diff because it's not a line: you have to decide which part of the order is from the CAMINO (geometry, dpi, the `dpi` of rasterized) and what part of the DESTINO (quality, codec), and that decision is of architecture.** I leave it as a slope named, with the reproducible case above.

### 6.3 The testifier probe does not read BMP or ICO headers

It's the cause of §4.1 and that §1 unnoticed pass. **BMP and ICO are trivial headers** —`BITMAPINFOHEADER` gives width, high and bits per pixel in 12 bytes;
the `ICONDIRENTRY` gives width and height in two—and reading the ICO is also the only thing that would allow the `ancho & 0xFF` of §1: it would be enough to compare the directory byte with the width of the embedded BMP and to notify when they differed. **It's a two-comparison rule that catches a `rc=0` with garbage.**

I don't put diff because `filex/verificador.py` it's from another agent and the probe has a format structure that I don't have to decide.

---

## 7. Pending

1. **Resolution `imagen→pdf`.** §2 leaves open if the correction is
   `-units PixelsPerInch` or **calculate density to adjust to the page**, that's what the docstring of `motores.py` claims that it is already done and is not done.
   Measuring both against one A4 exactly.
2. **The window 257–512 px of the ICO.** Sprouted in three points (257, 320, 512) and tied up above 512 and 513. **It's not measured if corruption is always `lado & 0xFF`** or if there is any intermediate size that behaves differently.
3. **The 93 edges `sin_sondear` that remain in the graph** are Ghostscript, container and FFmpeg engine (S2 and S3 they are doing it). ImageMagick is left to **67 actual, 0 without sounding**.
4. **`avif→gif` costs 1 922,7 ms**, 63× the cheapest edge of the same engine. It has not been investigated if it is the AVIF decoder or the `palettegen` internal.
   PENDING.
