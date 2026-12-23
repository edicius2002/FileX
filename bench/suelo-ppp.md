# OCR resolution sweep from 100 to 150 dpi

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/suelo-ppp.md)

## State and conditions of action

**MEASURED:** 336 clean cells: seven non-Tesseract configurations × four documents × (native and 100–150 dpi) × median n=9. Each JSON row declares `metrica: acentos`, vector `rc`, device, input, pixels, and pHYs. The reference comes from
`d4_texto.BLOQUES`: 610 characters of origin and 596 after accentuated normalization.

The image adapters received `ndarray` Three-channel BGR; Docling received explicit-scale PDF. GPU `cuda:0`, order d5a→d5c→d5→d5b and lock+mutex file by configuration. Regenerable PNGs and their SHA-256 they are in `salidas-suelo-ppp/MANIFIESTO.md`.

## B21 — the floor 100 dpi is engine, not global

**MEASURED, seven configurations.** It compares CER to 100 dpi minus CER to native dpi;
positive. ±0,16 points is the quantization of the reference, so it is marked equal when there is no signal above it.

| Configuration | Worse / better / equal | Differences by document d5a, d5c, d5, d5b (pp) |
|---|---:|---|
| RapidOCR v5 defect | 4 / 0 / 0 | +0,7; +9,1; +4,4; +9,6 |
| RapidOCR v6 defect | 4 / 0 / 0 | +0,7; +0,2; +0,2; +9,1 |
| RapidOCR v6 +R6 | 3 / 0 / 1 | +0,7; +17,8; −0,1; +8,9 |
| Docling + RapidOCR torch defect | 2 / 1 / 1 | 0,0; +0,4; −2,2; +7,2 |
| PaddleOCR v6 medium | 1 / 1 / 2 | 0,0; +0,5; −0,3; +0,1 |
| EasyOCR CRAFT + latin_g2 | 0 / 3 / 1 | −2,3; +0,1; −1,1; −4,6 |
| Docling + RapidOCR torch +R6 | 0 / 4 / 0 | −9,0; −17,9; −9,4; −7,0 |

**Repentance:** my initial conclusion, “the floor is not sustained,” generalized from RapidOCR. It is false as a global rule 11 worse and 0 better; EasyOCR and Docling +R6 contribute 7 better and better 0 worse (14 worse / 9 best / 5 equal) is a misleading tie: the media destroys motor×document interaction. The clearest example is d5c: 100 dpi costs +17,8 points in RapidOCR v6 +R6 and win −17,9 in Docling +R6.

## B22 — the curve is not soft

**MEASURED, seven configurations, n=9.** There is no global optimal near to 125 dpi. In RapidOCR v6 +R6, d5c passes from 0,7 % to 80 dpi a 18,5 % to 100, 9,7 % to 120, 0,8 % to 125, 0,3 % to 130 and 5,0 % to 135. The outputs are deterministic: they are isolated beaks of detection, not noise. Choosing a dpi without knowing those beaks is a lottery.

**MEASURED rebuttal of my actual-size hypothesis:** the detector does use the minimum 736 and round to multiples of 32, but it does not explain the peaks. d5a and d5c a 100 dpi landing both on 736×1024 and give respectively 1,0 % and 18,5 %. The beak belongs to the pair document×dpi, not to the effective size. The next useful probe are the detected boxes.

**MEASURED:** d5b is not a peak curve: in RapidOCR v6 +R6 stays between 3,5 and 24,3 %.
It is a persistently bad regimen and should not enter a tale of peaks with fixed threshold.

**PENDING:** Tesseract psm 3 and psm 11 they're not part of these 336 cells; B22 for those two controls has not yet been measured.

## Operation and integration

**MEASURED:** detach a task saves the task, not the sequence. With the loop between configurations within a turn, the sweep stopped 40 A single driver, untapped, with Python restarted and lock taken/free by configuration, closed the remaining without holding GPU unnecessaryly.

**MEASURED:** four configurations released from WSL failed by environment. Paddle noisyly failed with `WinError 1` in `filelock` and EasyOCR with `UnicodeEncodeError` of `█`;
both rc=1. Docling quietly failed: process rc 0, but the 48 cells of each configuration had rc=1, empty text and CER 100 %, by `FileNotFoundError` towards
`\\wsl.localhost`. `expanduser('~')` in Windows takes `USERPROFILE`, that was inherited from UNC `USERPROFILE`/`HOME` Windows and local `PYTHONUTF8=1`, the four relaunched closed correctly.

**Proposed rule, PENDING of implementing:** a configuration with 100 % from cells to CER 100 % the failed run until the inspection of his rc by cell and his texts; it is not published as a result. The rc of the process does not distinguish “no read anything” from “no execution”».
