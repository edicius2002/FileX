# Tesseract page segmentation modes 3 and 11 at low resolution

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/psm-suelo-ppp.md)

Close the slope `bench/suelo-ppp.md` left written: *«Tesseract `psm 3` and `psm 11` they're not part of these 336 cells»*. With this, the **9 settings** that
`CLAUDE.md` (pitfall 8) appointment for the `k` by motor — the same 7 of `suelo-ppp.md` plus these two—there are measures on the ground.

## State and conditions of action

**MEASURED: 96 clean cells** (2 configurations Tesseract × 4 documents × 12 dpi:
native + fine grid 100–150 each 5), median=9. The 96 with `rc=0` in the nine repetitions, the 96 determinists (`determinista: true`), 0 cells with CER 100 % — does not apply the “fallen run” mark of the pitfall 99. Each row declares `metrica: acentos` (the canonical from the 28/08), the `psm`, device and rabster.

The same four documents and the same dpi sweep as `bench/suelo-ppp.md` (`escaneado_d5a` native 90, `d5c` 80, `d5` 72, `d5b` 60; fine grille 100,105,…,150), for rows to be comparable cell to cell. Reference: `d4_texto.BLOQUES` (610 characters of origin, 596 after accentuated normalization; **no** she's blinked
`REFERENCIA-d5.txt`, pitfall 92). Quantization of the reference: **±0,16 points** by character; a difference below is not counted as a signal.

**Rasterizer: `magick -density N …[0] -units PixelsPerInch -density N -colorspace sRGB -alpha remove -background white -flatten`** — the same criterion as
`suelo-ppp.md`, and here it is more important than there: Tesseract **yes** consultation `pHYs` (pitfall 29) and an invocation without `-units PixelsPerInch` makes him invent the resolution.
The declared pHYs is the true one in the 96 cells; the exact detail is in
`salidas-psm-suelo/MANIFIESTO.md`.

**Tesseract is CPU: do not take `filex.gpu.Lock`.** Same criterion as
`bench/salidas-suelo-ppp/b21b22.py`, that already distinguished `config.startswith("tess")` to not take the lock of a card that the engine does not use. `GPU_GUARD` it did not apply to this batch for the same reason, and it did not dodge: there was simply nothing to keep.

**Reproduces**, from Git Bash of Windows, with `USERPROFILE`/`HOME` **local** of Windows (never inherited from WSL — see §4):

```
"/d/Work/research/FileX/.venv-ai/Scripts/python.exe" \
  bench/salidas-psm-suelo/b21b22_tess.py tess3 \
  --ppp 100,105,110,115,120,125,130,135,140,145,150 --reps 9
"/d/Work/research/FileX/.venv-ai/Scripts/python.exe" \
  bench/salidas-psm-suelo/b21b22_tess.py tess11 \
  --ppp 100,105,110,115,120,125,130,135,140,145,150 --reps 9
```

**Two noise witnesses, hit 20 each:**

| Config | Dermative monohilo | Process Witness (level) | Tag | Duration |
|---|---:|---:|---|---:|
| `tess3` | 1,24× | 1,36× on rest | **idle** | 359,1 s |
| `tess11` | 0,80× | 1,48× on rest | **idle** | 376,0 s |

## B21 — the floor 100 dpi is of the engine, and in Tesseract the sign is INVIERT

**MEASURED**, two configurations. Delta = CER to 100 dpi − CER to native; positive
it's marked the same when |delta| < 0,16.

| Configuration | Worse / better / equal | Differences by document d5a, d5c, d5, d5b (pp) |
|---|---:|---|
| Tesseract `psm 3` | 1 / 3 / 0 | +1,5; −1,2; −7,9; −20,0 |
| Tesseract `psm 11` | 1 / 3 / 0 | +0,3; −0,7; −8,4; −16,7 |

With exact figures in the two documents where the floor really decides (native) < 100 dpi):

| Document | Native | CER to native (`psm 3`) | CER to 100 dpi (`psm 3`) | CER to native (`psm 11`) | CER to 100 dpi (`psm 11`) |
|---|---:|---:|---:|---:|---:|
| `escaneado_d5` | 72 | 10,1 % | **2,2 %** | 10,2 % | **1,8 %** |
| `escaneado_d5b` | 60 | 28,7 % | **8,7 %** | 25,3 % | **8,6 %** |

**This invests the sign that `suelo-ppp.md` measured for RapidOCR (11 worse / 0 better) and match it with EasyOCR and Docling+R6 (7 best / 0 worse).** With Tesseract the overall balance of the 9 configurations remain a tie — now **16 worse / 15 best / 5 equal**— and remains misleading because averaging removes the engine–document interaction captured by `max(min(nativos×1,25, techo),100)` is it null.

**The only document where the floor gets worse in Tesseract is `escaneado_d5a` (native 90, the highest of the four and the lowest CER of departure)**, in the two configurations (+1,5 in `psm 3`, +0,3 in `psm 11` — the latter just above the quantization threshold, but real). It is consistent with the mechanism: `d5a` already has leftover pixels for the maquetation analysis of Tesseract; up to 100 only
enters interpolation. In the other three documents (72, 80 and 60 native dpi) floor gives Tesseract the resolution that his machetation analysis needs, and that's why he earns a lot — up to 20 points `d5b`.

**Conclusion, with the 9 configurations already measurements: the floor 100 dpi has no global sign even within the same pair (document, native regimen low);
the engine, document by document.** There is no rule correction that generalizes: the interaction is the finding.

## B22 — the curve is not soft, and in Tesseract the optimal YES group near 125–150 dpi

**MEASURED**, two configurations, n=9. The thin grid is not monotonous in any document — there are local peaks 1 to 2 points between adjacent values of 5 dpi—but the breadth is much lower than that of RapidOCR:

| Document | Wide thin grille, `psm 3` | Wide thin grille, `psm 11` | RapidOCR v6+R6 (`suelo-ppp.md`) |
|---|---:|---:|---:|
| `escaneado_d5a` | 2,4 pp | 1,2 pp | — |
| `escaneado_d5c` | 0,8 pp | 0,8 pp | **~18 pp** (0,7→18,5→9,7→0,8→0,3→5,0) |
| `escaneado_d5` | 2,1 pp | 1,0 pp | — |
| `escaneado_d5b` | 3,0 pp | 4,2 pp | — |

Maximum of the 96 cells of Tesseract is **4,2 points** (`d5b`, `psm 11`); the RapidOCR peak on `d5c` alone, alone, is **more than four times greater**. Example of non-monotony in Tesseract, so that the exact form of the peak and not only the range: `escaneado_d5` with `psm 3` gives 1,7 % to 130 dpi, **3,4 % to 135** and 2,0 % to 140 — a single step beak (5 (dpi) **does not appear in the same document `psm 11`**
(2,3 / 1,8 / 2,0 on the same stage — **FIXED on 01/09 after reverification against JSON**: the first version of this report said 1,8 / 1,8 / 2,0, a transcription error; neither of the two trioes shows the peak of 3,4 that he does have `psm 3`, so the conclusion doesn't change, but the number was wrong. The bill is triple (document, dpi, `--psm`), not only the pair (document, dpi) that already proposed `suelo-ppp.md`.

**And, unlike the seven configurations of `suelo-ppp.md`, in Tesseract the minimum YES group near 125–150 dpi in the four documents and in the two configurations:**

| Document | `psm 3` (optimal dpi, CER) | `psm 11` (optimal dpi, CER) | CER to 100 dpi (reference) |
|---|---:|---:|---:|
| `escaneado_d5a` | 130 dpi, 0,3 % | 130 dpi, 0,3 % | 2,7 % / 1,5 % |
| `escaneado_d5c` | 145 dpi, 0,7 % | 145 dpi, 0,7 % | 1,3 % / 1,3 % |
| `escaneado_d5` | 145 dpi, 1,3 % | 145 dpi, 1,5 % | 2,2 % / 1,8 % |
| `escaneado_d5b` | 125 dpi, 6,9 % | 150 dpi, 6,2 % | 8,7 % / 8,6 % |

**This is a partial confirmation and only Tesseract** of the hypothesis ~125 dpi that `suelo-ppp.md` left open (B22) on the other hand and that the seven non-Tesseract configurations refuted as a global optimal (idiosyncratic, ungrouping).
**Not generalized**: RapidOCR v6+R6 on `d5c` has its optimal 130 (0,3 %) but with a regimen of violent peaks around (18,5 % only 30 dpi distance), while in Tesseract the environment of the optimal is flat. The gain of going 100 dpi to the optimal Tesseract is real but modest compared with the native step→100 (maximum 2,4 points `d5a`, compared with them 20 points B21) — is a second improvement, much more
little one than the first.

**It's still unmeasured, and it's not covered by this commission:** sound the boxes detected to explain the mechanism of the RapidOCR peaks, which `suelo-ppp.md` left the “the next useful probe”. That half B22 remains PENDING.

## `psm 3` compared with `psm 11`: the gap here is from DÉCIMAS, and the holder 42,78 points is not comparable without more

**MEASURED**, 48 cell pairs (same document, same dpi, the two configurations).

| Document | Most frequent winner in the grid | Cast (psm3 / psm11 / tie) | Greater gap in a cell |
|---|---|---:|---:|
| `escaneado_d5a` | tie | 1 / 1 / 10 | 1,2 pp (dpi 100) |
| `escaneado_d5c` | tie | 4 / 4 / 4 | 0,5 pp |
| `escaneado_d5` | `psm 3` | 6 / 4 / 2 | 1,6 pp (dpi 135) |
| `escaneado_d5b` | `psm 11` | 3 / 9 / 0 | 3,4 pp (dpi native 60) |

**Half-eye over the 48 cells: 0,435 points, 3,4 (and only the native dpi, out of the thin grid).** The winner changes cell to cell —confirming that the `--psm` it's not separable `k`, like I said `CLAUDE.md`— but here the magnitude is tens, not points.

**This cannot be read as a direct contradiction of the 42,78 points published in `bench/psm-y-rasterizador.md`, and we have to say why instead of comparing them blind.** That report brings your own warning, added the 23/08: the 84,56 % (`psm 3`) against 41,78 % (`psm 11`) of `escaneado_d4` that give 42,78 points **they were measured with a `pHYs` SIN DECLARATE** (`magick -density N` without `-units
PixelsPerInch`), precisely the invocation deliberately excluded here. The report states that these results cannot be compared with measurements using the original pHYs.

Taking the same report (§4.5) the line that YES declares the true pHYs —`d4` to 200 actual dpi, bold column—: `psm 3` gives **51,34 %** and `psm 11` **40,60 %**, a gap in **10,74 points**. That is already the correct comparison with pHYs declared on both sides, and it remains **~25 times greater** that the middle gap I measure here (0,435 points) on `escaneado_d5*` in the grid 100–150 dpi. **The metric matched the
two reports (center); what does not match is the document (`d4` compared with the family
`d5`) nor the dpi regime (200 fixed versus 100–150), so this difference is still without mechanical explanation** — may be from the document, from the dpi regime, or from both, and **cannot be attributed to one without measuring the missing cell** (`d4` in the grid 100–150, or `d5*` to 200 dpi **PENDING**, and declares itself thus instead of forcing a reading.

## Implementation and integration

**MEASURED:** `USERPROFILE`/`HOME` inherited from WSL are resolved to
`\\wsl.localhost\Ubuntu\...`, the same symptom as `suelo-ppp.md` he documented for Docling `C:\Users\krato` before invoking the `python.exe` Windows;
without that fix, any cache that reads `HOME` I would fail the same way as UNC. Here it did not come to manifest because `ocr_eval` nor `filex.gpu` leen `HOME`, but he set himself up for discipline anyway, not because it was necessary to prove it this time.

**Risk that was NOT materialized, and you have to leave it written as what it is — not as a success.** The order requested a unique and untapped driver between configurations (pitfall 100: to remove the task, not the sequence. Here `tess3` it was launched in the background within the turn itself and, **once confirmed, it ended well**,
`tess11` it was also launched in the shift `tess3` would have failed in the middle of session — or if the session had been cut between the two tandas — no one would have thrown `tess11`, and there would have been no rebooted and untapped process that would retake the sequence 2 configurations and ~6 minutes each risk was small, but it's exactly the same mechanism that cost 40 minutes in the previous round with
7 heavier configurations: the correct discipline is the untapped driver even if the batch is cut.

**Verification of the 96 cells, executed on JSON himself, not read out of a summary:** `rc=0` in the 96×9 repetitions, 0 cells with CER 100 %, 96/96 determinists — the "fallen" mark of the pitfall is not needed 99.

## Manifesto

The 48 PNG Rasters (5,9 MB, shared by `tess3` and `tess11`) it's erased;
`bench/salidas-psm-suelo/MANIFIESTO.md` bring name, size, `sha256` and the exact order that reproduces them 96 cells and logs are version (they are cheap text, and they are traceability).
