# ConvertX — `C4illin/ConvertX`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/ConvertX.md)

18.5k ¢ · AGPL-3.0 · TypeScript/Bun+Elysia · 8 commits en 30 days · analyzed on clone 2026-08-19

**Veredicto: copy the engine map, rule out the dispatch architecture.**

## 1. What does it solve and what does it not
Self-hosted web server that converts by uploading files by browser. Announce "1000+ formats", figure that comes out of adding the tables `from`/`to` of 20 adapters. It does not make OCR, does not transcrib, does not use GPU, does not have CLI or MCP.

## 2. Architecture
`src/converters/main.ts` (350 lines) is a `Record` with 20 inputs, each `{properties, converter}`, imported statically. Each adapter declares its format matrix and exposes `convert(filePath, fileType, convertTo, targetPath, options)`.

The author himself left written in `main.ts:28`:
> *"This should probably be reconstructed so that the functions are not imported instead the functions hook into this to make the converters more modular"*

**One-leap break.** No chaining: if no motor does `A→B` direct, return `"File type not supported"`. Searches of `chain|graph|bfs|intermediate` in everything `src/`: zero real results `.docx → .png` only works if a single engine covers both ends.

### ⚠️ Confirmed selection defect (`main.ts:213-229`)
```js
for (converterName in properties) {          // 213 — bucle EXTERNO
  for (const key in converterObj.properties.from) {
    if (from.includes(fileType) && to.includes(convertTo)) {
      converterFunc = converterObj.converter;
      break;                                  // 226 — rompe SOLO el interno
    }
  }
}                                             // el externo nunca se corta
```
The `break` it doesn't come out of the external loop, so **wins the last converter that matches, not the first**. Verified consequences:

- The order of `Record` priority *declared* (inkscape #1 … markitDown #20) but it acts like **reverse priority**. The code's "Prioritize Inkscape for EMF files" comment is inoperable.
- For `png→jpg` match vips(#4), imagemagick(#13), graphicsmagick(#14) and **ffmpeg(#16), that's the one who wins** — the worst of the four for fixed image.
- `converterName` is the variable of `for...in`, so when it's over, it's worth **the last key of the Record**, not the one with the chosen engine `"...using ${converterName}"` report almost always `markitDown`. The execution record is unreliable.

**Lesson for FileX:** the record must be a **graph directed at cost per edge** and search for minimum road (make multi-high *and* priority right), not a list with linear lookup.

## 3. Border of process
`execFile` of `node:child_process` in all adapters — **without shell**, arguments like array. Immune to shell injection and **without GPL contamination**: FFmpeg, LibreOffice, Calibre and ImageMagick are invoked as external processes. It is the correct pattern and FileX should keep it.

## 4. GPU
**None.** `grep` of `nvenc`/`cuda`: 0 matches. With FFmpeg already integrated, add `h264_nvenc` this is the competitive gap.

## 5. Extensive
Add a motor = create `src/converters/x.ts` + 2 import lines + 1 entrance at the `Record` of `main.ts`. Barato, but **requires recompilation**: there is no dynamic load or third party plugins.

## 6. Security
In favor: `execFile` without shell; `MAX_CONVERT_PROCESS` limits concurrence. Against: the troceado (`chunks()`, `main.ts:142-163`) is by lot, not a real pool — a slow file blocks all of its lot; without timeout by conversion or memory/disco limits by work.

## 7. License
**AGPL-3.0.** Using your code requires you to publish FileX as AGPL, even offering it only on a network *engine list* (which binary covers which format) is not code and yes is reusable.

## 8. Health
8 commits/30d — alive but slow. A main maintainer: bus factor 1.

## 9. What to extract for FileX
1. **The engine board**: inkscape, libjxl, resvg, vips, libheif, xelatex, calibre, dasel, LibreOffice, Pandoc, msgconvert, dvisvgm, ImageMagick, graphicsmagick, assimp, FFmpeg, potrace, vtracer, vcf, markitdown. It is the consensus of the sector on what binary to use for each family.
2. **The matrices `from`/`to`** of each adapter: years of accumulated knowledge on real extensions.
3. **The pattern `execFile` without shell** as a process border.
4. **What do you do**: the linear dispatch of a step, and its priority bug.
