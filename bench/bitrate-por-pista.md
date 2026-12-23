# Per-track bitrate and remaining C25 cases (N28)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/bitrate-por-pista.md)

**MEASURED:** CPU/Git Bash, route resolved `D:\utils\ffmpeg\bin\ffmpeg.EXE`, build N-121159-g0bd5a7d371-20250921. No GPU. Tanda is **DIRTY**: there were no witnesses or≥9; the stored ms are traceability, not performance measurement.

## N28

**REFUTED:** subtract `n_audio × bitrate_audio_bps` the previous measurement showed that `-b:a` it may be below the rate obtained, so that it rests overestimates video and can false-posit `V10` and also `decidido`.

Written rule: the lower side remains `fallo`, because the container is top of the video; the high side is `fallo` only without audio. With one or more audio tracks left `informativo`, even if someone delivers `bitrate_audio_bps`: order does not amount to obtained.

**MEASURED:** of the 12 original pathological, **8** are still trapped (low side) and **4** with excess and audio are declared, not trapped. A false positive was not added for this withdrawal: the 72 legitimates retain the underside shown; the 53 of the gold standard they do not bring `bitrate_video_bps`, for what V10 does not apply in any.

### You can publish what you obtained by track?

| Via | MP4 | MKV | WEBM | MOV | Result |
|---|---|---|---|---|---|
| `-show_entries stream=bit_rate` | AAC 96 890 b/s | `None` | `None` | AAC 96 890 b/s | not uniform |
| `-count_packets` + stream | 95 packages, present rate | 95, absent rate | 101, absent rate | 95, present rate | only counts; it does not create a rate |
| `-show_packets` + amount `pkt_size` by `stream_index` / duration | 97 924 | 96 906 | 123 817 Opus | 97 924 | **uniform and expensive** |

All containers were generated with `rc=0` and positive bytes. The last track runs through the complete file and returns each package as well: it is the only correct base for a rate obtained by track, but does not enter the hot probe without measuring its cost n≥9 and without deciding budget. **PENDING:** instrumentate it as explicit/poster operation, not disguise it as cheap attribute `sondear()`.

Recommendation: maintain the demonstrable half rule (`informativo` with audio) until such operation is available. `-c copy` and codec outside of table also remain informative for the same reason.

## C25

**MEASURED:** `amv` is closed as documented failure: two attempts already spent, `rc=-22 (EINVAL)`, 0 B; second profile arrives `block_size 1470` and return to EINVAL.

**AUTOCORRECTION:** the alleged previous block was false. I read the physical absence of `pool/` without reading `bench/salidas-invocacion/MANIFIESTO.md` nor its index: the pruning is deliberate and `_p2_semillas.py` reconstruct the entries. Confusing a regenerable asset with a loss was the mirror of the pitfall 89 and not a blockage measure.

## C25 (second)

**MEASURED:** executed `python bench/salidas-invocacion/_p2_semillas.py` from Git Bash. Materialized 111 inputs (264 MiB on disk); the script has `D:\Work\research\FileX` as root, so the pool stayed at that common root, which is exactly the route that the `argv` P2. The temporary directory `C:\Users\krato\AppData\Local\Temp\filex-c25-segunda-77fge3o_` it was set empty before, with `c01`…`c15` during the batch, and it was erased later `pool/` regenerated also erased after finishing. `MANIFIESTO.md` already declared both the pruning and the regeneration order; no edition required.

I've removed the 15 ranks whose `err` contains `received no packets`, with `-t 8` within each order and outer timeout 20 s. The output is kept by cell `argv` exact, `rc`, applied criteria: good only if `rc == 0` **and** `bytes > 0`.

| Class by rc | Cells | Result |
|---|---:|---|
| `-22` (`EINVAL`) | 14 | 0 B; invocation does not meet the restrictions of the format/flux. It includes those that already carried `-strict -2`: they're not cases `EXPERIMENTAL`. |
| `-40` (`Function not implemented`) | 1 (`w64 → amr`) | 0 B; `libopencore_amrnb` can't open the encoder before EOF. It's a implementation/coder failure, different from EINVAL. |

**Result: 0/15 good.** There is no seed absent or timeout explaining it. `rc` is the classification: 14 EINVAL and 1 failure `-40`; is not summarized as “not working».

## C25 (third)

**CORRECTION OF THE 111/112:** no seed missing or a seed `rc` to appoint. `_p2_semillas.py` reported literally `materializados 111, sin semilla 0: []`. `pool_indice.json` has 112 keys because the 111 format entries also carry the metadata key `__semillas__` (base routes); therefore **112 is not the number of formats**. The previous report should have said «111 formats, 0 without seed, not induce that one was missing.

**Status of entry registered:** the 15 inputs were set as `Input #0` with real flows during the second pass; none had `No such file`. Result: **absent entries 0/15**. Next refurbishment leaves this as explicit fields `entrada_existe` and `entrada_parseada` in the harness, instead of inferring it from `rc` or duration.

The second level of the classification separates five edges that do not have semantically compatible flow and declare **`no_aplica`**, of nine candidates for another filter graph invocation. The remaining one is not `no_aplica`, but it requires coding support, not another flag.

| Cell | Class | Test on stderr |
|---|---|---|
| `aptx → isma` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `msbc → ismv` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `webp → rm` | filter graph | `[vf#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `tta → h265.mp4` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `fits → flac` | `no_aplica`: image to audio muxer | `No audio stream present.` |
| `w64 → amr` | coding implementation | `Function not implemented` opening `libopencore_amrnb` |
| `loas → roq` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `bmp → 3gp` | filter graph | `[vf#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `png → aifc` | `no_aplica`: image to audio muxer | `Stream #0:0 -> #0:0 (png … -> png …)`; `No audio stream present.` |
| `avi → rco` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `bmp → afc` | `no_aplica`: image to audio muxer | `No audio stream present.` |
| `uw → roq` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `pgm → aif` | `no_aplica`: image to audio muxer | `No audio stream present.` |
| `mov → tco` | filter graph | `[af#0:0 …] Task finished with error code: -22 (Invalid argument)` |
| `ass → m3u8` | `no_aplica`: only subtitles to HLS | `Subtitle: ass (ssa)`; `No streams to mux were specified` |

**Cost:** 5/15 are irreparable by construction (`no_aplica`); 9/15 continue to be candidates for a different invocation; 1/15 requires coding support. No restarting was made: the attempts of this debt are already spent.

**CLOSED on 03/09/2026 by worker2 (`C25`, round 9) — `bench/psm-gs-y-crudos.md` §2: the 9 «filter graph» fix the filters 9/9 with UN only filter (`-af`/`-vf`), not a graph.** Down the generic node name (`af#0:0`/`vf#0:0`) to the encoder message three different causes emerge — channel layout ambiguo (`aptx`, `msbc`, `tta`), fixed frequency of the encoder (`loas`/`uw` to 22 050 Hz, `avi`/`mov` to 8 000 Hz) and invalid geometry (`webp`/`bmp`, with a
macro-block roof `rv10` that not even the multiple 16 avoid) — and no one needed
`filter_complex`. The label of this table was the SITE of the arrangement, not the nature of the cause.

## Verification

- Red and green test: V10 with audio and `bitrate_audio_bps` back to `informativo`; the engine does not publish the rate requested as obtained.
- 19 directed bitrate/degradation tests: pass.
- `py_compile` and `git diff --check`: pass.

## Outputs

| File | Size | SHA-256 | Command |
|---|---:|---|---|
| `bench/salidas-bitrate-pista/sondar.py` | 2 826 B | `c8158c35b1004385971b872f3c1e2de7ef70a30f9e266af24c527ceb12a4651a` | `python bench/salidas-bitrate-pista/sondar.py` from Git Bash |
| `bench/salidas-bitrate-pista/resultado.json` | 69 905 B | `682a76a6b3d27e7f4bd1005c095eae042f873fce64083f05aea4aabbe911d1ca` | output of the previous command |
| `bench/salidas-bitrate-pista/reintento_c25.py` | 5 038 B | `0f5dbebc4584c6d59eee0557a29e265a10c00898a738c250b14ff3a84ee82e1a` | `python bench/salidas-bitrate-pista/reintento_c25.py` from Git Bash; `--clasificar` don't pick up |
| `bench/salidas-bitrate-pista/c25-segunda-pasada.json` | 19 703 B | `f1ab471bf98688a2fbd9cc055ea79dc52778a4e12b003f1fdc3fb11e0bdcaa8e` | output of the previous command; 15 argv/rc/bytes/stderr |
| `bench/salidas-bitrate-pista/c25-clases.json` | 6 509 B | `d5625aca72dfdabe746b78f09f04f832d4f9de59c55a1fc8a63dad85d7378fd4` | subsequent classification 15 outputs; does not run FFmpeg |

Regenerable binaries were not versioned; each cell retains order, rc, bytes and stderr.
