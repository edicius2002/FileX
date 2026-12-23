# VERT — `VERT-sh/VERT`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/VERT.md)

15.4k stars · AGPL-3.0 · Svelte · 10.6k lines · **1 commit/30d (moribundo)**

**Verdict: discarding as a basis. Valid only as a demonstration of the limits of the WASM approach.**

Convier **in the browser**, without server: `@ffmpeg/ffmpeg` (ffmpeg.wasm), `@imagemagick/magick-wasm` and `vert-wasm`. Perfect privacy — the file never leaves the computer — and installation zero.

**The limits are structural, not implementation:**
- **Not a GPU apex is possible.** WASM doesn't access NVENC or CUDA 3060, VERT is several times slower than a native FFmpeg for the same job.
- Without LibreOffice or Calibre: The Ofimatics and ebooks are out of the reach of WASM.
- Browser Memory Limit: the TIFF 72 MB of the corpus is problematic.

With 15.4k stars and 1 commit/month, the project is effectively stopped. **Lesson for FileX:** local-first does not require the browser; a native binary gives the same privacy without giving up the GPU.
