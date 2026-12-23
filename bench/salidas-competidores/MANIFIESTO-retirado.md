# Manifesto — material withdrawn from `salidas-competidores`

**Generation:** 2026-08-20
**Retired files:** 36  ·  **Free weight:** 110.5 MB

This folder is **irreproducible forensic evidence**: convertX and SnapOtter containers change version, so their faults don't regenerate. That's why it's preserved, and that's why the pod has been conservative: **no test has been withdrawn**, only redundant material.

## What he retired and why

**Identical repetitions.** Files `__r1`/`__r2`/`__r3` with the same `sha256` its information content is "conversion is deterministic", and that is demonstrated by the hash of this table equal to four copies of the same file.

**The PNGs 16 bits.** The measured fault is that SnapOtter *degraded 16 → 8 unbutted bits*
*notify or offer parameter*. That data lives in the **IHDR header**, not in the pixels.
They are preserved in `evidencia-16bit/`:

- `*.cabecera.bin` — the first 8 KB: full PNG + IHDR signature
- `*.identify.txt` — characterization of `magick identify -verbose`

| File | Bytes | Wicho×Alto | **Declared depth** | sha256 |
|---|---:|---|---:|---|
| `img-16bit2png__convertx.png` | 69945559 | 4000×3000 | **16 bits** | `d8293d19d0dba948…` |
| `img-16bit2png__snapotter.png` | 31720555 | 4000×3000 | **8 bits** | `be747a50e3d26b74…` |

## Complete inventory of the withdrawal

| File | Bytes | sha256 | Reason |
|---|---:|---|---|
| `convertx/aud-flac2mp3__convertx__r1.mp3` | 64592 | `0f719e97f224e628…` | repetition of identical to aud-flac2mp3__convertx.mp3 |
| `convertx/aud-flac2mp3__convertx__r2.mp3` | 64592 | `0f719e97f224e628…` | repetition of identical to aud-flac2mp3__convertx.mp3 |
| `convertx/aud-flac2mp3__convertx__r3.mp3` | 64592 | `0f719e97f224e628…` | repetition of identical to aud-flac2mp3__convertx.mp3 |
| `convertx/img-16bit2png__convertx.png` | 69945559 | `d8293d19d0dba948…` | replaced by header + identify in evidence-16bit/ |
| `convertx/img-jpg2png__convertx__r3.png` | 32622 | `2e2124b335874449…` | repetition of identical to img-jpg2png__convertx__r2.png |
| `convertx/img-png2webp__convertx__r1.webp` | 13194 | `6d5d6625fc22917d…` | repetition of identity to img-png2webp__convertx.webp |
| `convertx/img-png2webp__convertx__r2.webp` | 13194 | `6d5d6625fc22917d…` | repetition of identity to img-png2webp__convertx.webp |
| `convertx/img-png2webp__convertx__r3.webp` | 13194 | `6d5d6625fc22917d…` | repetition of identity to img-png2webp__convertx.webp |
| `convertx/img2pdf__convertx__r2.pdf` | 17125 | `cddd89ad03d34ff9…` | repetition of identical to img2pdf__convertx__r1.pdf |
| `convertx/pdf2png__convertx__r1.png` | 16169 | `d996d5dae8ace9ec…` | repetition of identical to pdf2png__convertx.png |
| `convertx/pdf2png__convertx__r2.png` | 16169 | `d996d5dae8ace9ec…` | repetition of identical to pdf2png__convertx.png |
| `convertx/pdf2png__convertx__r3.png` | 16169 | `d996d5dae8ace9ec…` | repetition of identical to pdf2png__convertx.png |
| `convertx/vid-audio__convertx__r1.mp3` | 160826 | `ec06e0304a3f21f7…` | repetition of identical to vid-audio__convertx.mp3 |
| `convertx/vid-audio__convertx__r2.mp3` | 160826 | `ec06e0304a3f21f7…` | repetition of identical to vid-audio__convertx.mp3 |
| `convertx/vid-audio__convertx__r3.mp3` | 160826 | `ec06e0304a3f21f7…` | repetition of identical to vid-audio__convertx.mp3 |
| `convertx/vid2gif__convertx__r1.gif` | 2290244 | `03f07fa28389cb57…` | repetition of identical to vid2gif__convertx.gif |
| `convertx/vid2gif__convertx__r2.gif` | 2290244 | `03f07fa28389cb57…` | repetition of identical to vid2gif__convertx.gif |
| `convertx/vid2gif__convertx__r3.gif` | 2290244 | `03f07fa28389cb57…` | repetition of identical to vid2gif__convertx.gif |
| `snapotter/aud-flac2mp3__snapotter__r1.mp3` | 193768 | `f689fb90700e88fb…` | repetition of identical to aud-flac2mp3__snapotter.mp3 |
| `snapotter/aud-flac2mp3__snapotter__r2.mp3` | 193768 | `f689fb90700e88fb…` | repetition of identical to aud-flac2mp3__snapotter.mp3 |
| `snapotter/aud-flac2mp3__snapotter__r3.mp3` | 193768 | `f689fb90700e88fb…` | repetition of identical to aud-flac2mp3__snapotter.mp3 |
| `snapotter/img-16bit2png__snapotter.png` | 31720555 | `be747a50e3d26b74…` | replaced by header + identify in evidence-16bit/ |
| `snapotter/img-jpg2png__snapotter__r1.png` | 52774 | `c6853cab2bad0b30…` | repetition of identical to img-jpg2png__snapotter.png |
| `snapotter/img-jpg2png__snapotter__r2.png` | 52774 | `c6853cab2bad0b30…` | repetition of identical to img-jpg2png__snapotter.png |
| `snapotter/img-jpg2png__snapotter__r3.png` | 52774 | `c6853cab2bad0b30…` | repetition of identical to img-jpg2png__snapotter.png |
| `snapotter/img-png2webp__snapotter__r1.webp` | 14166 | `5b1a48a56f1e0815…` | repetition of identity to img-png2webp__snapotter.webp |
| `snapotter/img-png2webp__snapotter__r2.webp` | 14166 | `5b1a48a56f1e0815…` | repetition of identity to img-png2webp__snapotter.webp |
| `snapotter/img-png2webp__snapotter__r3.webp` | 14166 | `5b1a48a56f1e0815…` | repetition of identity to img-png2webp__snapotter.webp |
| `snapotter/pdf2png__snapotter__r2.zip` | 27713 | `6af6fd46a4811d24…` | repetition of identical to pdf2png__snapotter__r1.zip |
| `snapotter/pdf2png__snapotter__r3.zip` | 27713 | `6af6fd46a4811d24…` | repetition of identical to pdf2png__snapotter__r1.zip |
| `snapotter/vid-audio__snapotter__r1.mp3` | 482263 | `a5612c552f53a28e…` | repetition of identical to vid-audio__snapotter.mp3 |
| `snapotter/vid-audio__snapotter__r2.mp3` | 482263 | `a5612c552f53a28e…` | repetition of identical to vid-audio__snapotter.mp3 |
| `snapotter/vid-audio__snapotter__r3.mp3` | 482263 | `a5612c552f53a28e…` | repetition of identical to vid-audio__snapotter.mp3 |
| `snapotter/vid2gif__snapotter__r2.gif` | 1420106 | `517c7a8ae5b7ad36…` | repetition of identical to vid2gif__snapotter.gif |
| `snapotter/vid2gif__snapotter__r3.gif` | 1420106 | `517c7a8ae5b7ad36…` | repetition of identical to vid2gif__snapotter.gif |
| `snapotter/vid2gif__snapotter__r4.gif` | 1420106 | `517c7a8ae5b7ad36…` | repetition of identical to vid2gif__snapotter.gif |
