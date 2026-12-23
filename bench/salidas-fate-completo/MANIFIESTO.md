# MANIFIESTO — `bench/salidas-fate-completo/`

Exit of worker11 (rounded) 1, CPU/Docker lane): `C28` (the 12 remaining formats of ceiling 15/56) and `C16` (enlargement of the sample with aliases). See
`bench/fate-completo.md`.

**The corpus FATE (`D:\Work\research\fate-suite`, 1,3 GB) is not copied or versioned** — scripts refer it by absolute route and write nothing inside it.

## Files

| File | Size | sha256 | Command |
|---|---:|---|---|
| `c28_12_restantes_fate.py` | 11 764 B | `0d0e111b79d661713cf919966a89a19f619d892b4993a5a1ad7f567d18bc3792` | `python bench/salidas-fate-completo/c28_12_restantes_fate.py` |
| `c28_12_restantes_fate_resultado.json` | 9 305 B | `ad92103adde92e25f0091b2758fb298eda6e8492d2220af99ef4d2c604a37315` | output of the previous command |
| `_faltan.json` | 4 185 B | `3458aa72737cb56cfc770eac57ae663fce851096872385ebdf92a8ac8ca556b3` | list of 376 formats "no_materializables" without matching by name of exact directory — generated inline when exploring (see `bench/fate-completo.md` §2.1) |
| `_sondeo_alias.py` | 2 388 B | `c51247ef7b7db88bd7c7c4434a972ed7ef768b787c58d54eb03392ad13282633` | (non-official)): `python bench/salidas-fate-completo/_sondeo_alias.py` — confirms `ffprobe` natural that each candidate alias is genuine before spending the full batch |
| `c16_alias_fate.py` | 7 902 B | `8fa78045fe2969ed14a9f20850d09563f5fd88be6d793aa64332f45bf6c5b015` | `python bench/salidas-fate-completo/c16_alias_fate.py` |
| `c16_alias_fate_resultado.json` | 13 648 B | `43f0a3ef7babd536c534497e7a5bc6cc557f095e4e7ae02ab1e7012ae17302cf` | output of the previous command |
| `c16_alias_fate_imagemagick.py` | 5 686 B | `e4b95b6168a951cf12f2c5eee5605ebbd796225a91784d2c49c8c75ff4b18cdb` | `python bench/salidas-fate-completo/c16_alias_fate_imagemagick.py` |
| `c16_alias_fate_imagemagick_resultado.json` | 1 531 B | `fb15428e7166a635fce9d46264faae812387f14ecd52b46f53b4be0c54a4981f` | output of the previous command |
| `c16_alias_nivel2.py` | 4 475 B | `d55b1634b38669109707c5e641fdd3e8f237b015a33addc7209e79dec8583a07` | `python bench/salidas-fate-completo/c16_alias_nivel2.py` (read the two previous results) |
| `c16_alias_nivel2_resultado.json` | 21 899 B | `37e846802fed58a84e80cdb630f7f93497a1332f484f9626fa006694c83cce81` | output of the previous command |

## Notes

- No binary: the temporary directories of each script (`tmp_c28_12/`, `tmp16b/`,
  `tmp16c/`, `tmp16im/`) are created and deleted after each cumshot is finished.
- `c28_12_restantes_fate.py` look for them 12 ceiling formats `firmas-cierre.md` §4.4 first by FATE directory with the same name and, if not, by extension in the entire corpus, sounding with `ffprobe` each candidate before accepting it (avoid collision of `.bit` with HEVC/VVC/MP3 in accordance with).
- `c16_alias_fate.py` test 24 aliases de FFmpeg (23 with natural self-detection + `asf_o` forced `-f`) verified one by one in `_sondeo_alias.py` before running the official batch.
- `c16_alias_fate_imagemagick.py` test `heic` and `3gp` (found by extension, not by directory) and declare `raw` as an extension collision without counting it as a success.
- `c16_alias_nivel2.py` repeat the level 2 of `c16_muestra_aristas_fate.py` (6 destinations by origin) on 24 live origins of the two alias scripts.
