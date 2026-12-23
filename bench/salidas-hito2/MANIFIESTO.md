# `bench/salidas-hito2/` — manifesto

Agent **H2**, 28/08/2026. Milestone 2 (NVENC with probing and degradation), B6 (the lot on a real folder) and N7 (GPU lock inside `filex/`).

**The binary outputs are NOT versioned.** They were erased at the end of the day; what remains are the `.py`, the `.json` results and logs, which are cheap text and are traceability. Here is what is needed to reproduce each one.

## How it reproduces everything

Requires `ffmpeg` in the PATH, `nvidia-smi`, and the corpus with LFS solved (`git lfs checkout`; `corpus/imagen/tipico.png` # And yet # **42 855 B**, no 130).
All the scripts take the GPU lock `bench/lib/harness.sh` and let him go.

| Order (from the root of the repository) | What it produces | It takes |
|---|---|---|
| `bash bench/salidas-hito2/sonda_nvenc.sh` | `desechable/*.mkv`, `desechable/salida_*.log` | ~5 s |
| `python bench/salidas-hito2/sonda_rc.py` | `sonda_rc.json` (20 cells: 5 codecs × 4 targets) | ~30 s |
| `python bench/salidas-hito2/sonda_frames.py` | `sonda_frames.json` (24 cells: 3 × 8 duration) | ~40 s |
| `python bench/salidas-hito2/sonda_geometria.py` | `sonda_geometria.json` (36 cells: 3 × 12 sizes) | ~60 s |
| `python bench/salidas-hito2/sonda_frontera.py` | `sonda_frontera.json` (minimized by axis) | ~90 s |
| `python bench/salidas-hito2/matriz_tasa.py` | `matriz_tasa.json` (14 cells: 7 codecs × 2 mode) | ~2 min |
| `python bench/salidas-hito2/medir_hito2.py suelta bitrate lote` | `medicion_hito2.json`, `log_campana.txt` | ~13 min |
| `python bench/salidas-hito2/medir_n7.py` | `medicion_n7.json` | ~7 min |
| `python bench/salidas-hito2/medir_b6_batch.py` | `medicion_b6_batch.json` | ~5 min |
| `python bench/salidas-hito2/medir_huella.py` | `huella_impacto.json` | ~3 s |

Both `dbg_*.py` are the probe that they uncovered **`bash` dry from Python is the `bash.exe` of WSL2 and not the Git Bash** (`hito2-nvenc.md` §6.2). They are preserved because without them that finding is not reproducible:
`python bench/salidas-hito2/dbg_quebash.py` gives the two rows of `uname -a`.

## BARRATES, WITH YOUR `sha256`

The four are of `sonda_nvenc.sh` on a `testsrc` synthetic 320×240 to 25 fps, 25 frames — **non-art. of the corpus**, so there's nothing to recover.
They are determinists except for the time mark of the Matroska container, so the `sha256` **no** reproduces bit to bit; size and `rc` yes.

| File | Bytes | `sha256` | Order exact |
|---|---:|---|---|
| `desechable/sal_av1_nvenc.mkv` | **0** | `e3b0c442…7852b855` (the empty file) | `ffmpeg -hide_banner -nostdin -y -f lavfi -i testsrc=size=320x240:rate=25 -frames:v 25 -c:v av1_nvenc -f matroska sal_av1_nvenc.mkv` → `rc=-542398533` |
| `desechable/sal_hevc_nvenc.mkv` | 48 270 | `dc5ac1a6…c3b38b58` | with `-c:v hevc_nvenc` → `rc=0` |
| `desechable/sal_h264_nvenc.mkv` | 98 538 | `04f4b81d…8e353b5b` | with `-c:v h264_nvenc` → `rc=0` |
| `desechable/sal_libsvtav1.mkv` | 7 530 | `f1582743…cd79cfeb` | with `-c:v libsvtav1` → `rc=0` |

**The one 0 bytes is the data, not a residue.** `av1_nvenc` leaves the created and empty file, which is exactly the case of the pitfall 25: without registering `rc` is not distinguished from a legitimate silence or from a process that did not break out.

Video outputs of measurement campaigns (`medir_hito2.py`,
`medir_n7.py`, `medir_b6_batch.py`) never came to this directory: live in a `tempfile.mkdtemp()` that the scripts themselves erase with `shutil.rmtree` when it's over, the `.json` keep each size, actual bitrate, contract verdict and the `comment` that FileX wrote to you inside.
