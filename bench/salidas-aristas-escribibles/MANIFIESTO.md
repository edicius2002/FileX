# `bench/salidas-aristas-escribibles/` — C50 + residue of C28 (worker10, round 20)

Report: [`bench/aristas-escribibles.md`](../aristas-escribibles.md).

**All of this directory is regenerated in less than two minutes, without network and without GPU.** There is no single versioned binary output: the 53 written samples (31 679 355 B) were pruned according to the rule §6, and its `sha256` they're down and down
`muestras_manifiesto.json`.

## What's the version

| File | Description |
|---|---|
| `escribe_ff.py` | last time 1: writes the 73 `ff_declarado_muxer` (nominal and `-f muxer`, 4 seeds) |
| `remedios_ff.py` | last time 2: remedies led by the `rc` of the past 1 |
| `remedios2_ff.py` | last time 3: the same remedies **with the `-f` that was the last one 2 lost** |
| `contenedor.py` / `contenedor2.py` | Linux devices, the other build of FFmpeg, `oeb`, `msgconvert`. The 2 corrects two defects of the 1, and the two are preserved because the difference is the data |
| `cierres.py` / `cierres2.py` | `chk`, `clip`, `mask`, `gsm` remediated, `eml` |
| `lectura.py` | the second half: read the 53 samples (318 cells) |
| `recuento50.py` | the number of the stratum, with its two reproduction controls |
| `rehace_aristas_copia.py` | copy of worker9 harness (`CLAUDE.md` §1 prescribes copy, not edit the original) that reconstructs `aristas_A.json` |
| `_manifiesto50.py` | generates the table below before rotting |
| `*.json`, `log-*.txt` | measures and their trace: `rc` per cell, `argv`, bytes, `stderr` complete |

## Don't turn around, and what's it about

| Active | Size | Reproduction command |
|---|---:|---|
| `muestras/` (53 files) | 31 679 355 B | `python escribe_ff.py && python remedios_ff.py && python remedios2_ff.py` |
| `semillas/` (CIF 352×288, wav 48 kHz, srt) | ~90 KB | believe them `escribe_ff.semillas()` in the first startup |
| `trabajo/` | 0 B | disposable by cell; the harness erases it when each one finishes |
| `aristas_A.json` | ~6 MB | `python rehace_aristas_copia.py` — no motor running |
| `crudo/` | ~120 KB | `cp -r ../salidas-aristas-reclasificacion/crudo .` |

## Complete order, zero

```sh
cd bench/salidas-aristas-escribibles
cp -r ../salidas-aristas-reclasificacion/crudo .
python rehace_aristas_copia.py
python escribe_ff.py && python remedios_ff.py && python remedios2_ff.py
python contenedor2.py && python cierres.py && python cierres2.py
python lectura.py && python recuento50.py
```

`contenedor2.py` needs the container `filex-convertx` up; the rest, not.

## The 53 samples

Each row carries the past that he wrote it `argv` complete of each is in
`muestras_manifiesto.json`, field `orden`. «nominal reading» is if FFmpeg reads it again with the invocation of the census; “state” is what the A graph decides.

| file | bytes | sha256 (12) | last time | nominal reading | status |
|---|---:|---|:--:|:--:|---|
| `m.3g2` | 18698 | `af8a497a4c6b` | 2 | yes | live |
| `m.3gp` | 18698 | `1cc0e14e249f` | 2 | yes | live |
| `m.alaw` | 48000 | `8aad261181bc` | 1 | no | dead |
| `m.alp` | 11041 | `c586b956cded` | 3 | yes | live |
| `m.amr` | 1638 | `f7da76ab4dde` | 2 | yes | live |
| `m.argo_asf` | 25544 | `225170ea7f3a` | 1 | yes | live |
| `m.dash` | 1881 | `68c8860ac1eb` | 1 | no | dead |
| `m.daud` | 1728192 | `31ff95a246d2` | 3 | yes | live |
| `m.dirac` | 3131607 | `e50822fdf456` | 1 | yes | live |
| `m.dnxhd` | 4710400 | `7c92ec665263` | 2 | yes | live |
| `m.dts` | 177096 | `4cd69ff5b279` | 2 | yes | live |
| `m.dv` | 3480000 | `5087b1f5a924` | 2 | yes | live |
| `m.f32be` | 192000 | `ced3dc72bb2d` | 1 | no | dead |
| `m.f32le` | 192000 | `ceb02d176ea8` | 1 | no | dead |
| `m.f64be` | 384000 | `c550beca59bc` | 1 | yes | live |
| `m.f64le` | 384000 | `ac71569b7349` | 1 | yes | live |
| `m.ffmetadata` | 104 | `051abb6c1c65` | 1 | no | dead |
| `m.film_cpk` | 219873 | `c2df07cc595f` | 1 | yes | live |
| `m.filmstrip` | 10137636 | `7053364d3477` | 3 | no | dead |
| `m.g723_1` | 816 | `9e2d31c7919f` | 3 | yes | live |
| `m.g726` | 2000 | `8636f8de6b69` | 3 | no | dead |
| `m.g726le` | 2000 | `14a9b95f6a83` | 3 | no | dead |
| `m.gxf` | 262052 | `d7731ba5ab9f` | 2 | yes | live |
| `m.h264` | 7674 | `4421ddd9dd22` | 1 | yes | live |
| `m.hls` | 112 | `26a9701f80d4` | 1 | no | dead |
| `m.image2` | 60382 | `dd6d8bcf06d1` | 1 | yes | live |
| `m.kvag` | 24014 | `d16143e3e62b` | 1 | yes | live |
| `m.mlp` | 35060 | `da31dddf15ca` | 2 | yes | live |
| `m.mmf` | 22619 | `762bd4bba491` | 2 | yes | live |
| `m.mpjpeg` | 163537 | `1f4635e73639` | 1 | yes | live |
| `m.mulaw` | 48000 | `281582f023e3` | 1 | no | dead |
| `m.rawvideo` | 3801600 | `712e3796eaf3` | 1 | no | dead |
| `m.roq` | 100517 | `07c9af47d1cf` | 2 | yes | live |
| `m.rtp` | 96172 | `3089d95871ed` | 1 | no | dead |
| `m.s16be` | 96000 | `724f5e489caa` | 1 | no | dead |
| `m.s16le` | 96000 | `b211f5b9fb00` | 1 | no | dead |
| `m.s24be` | 144000 | `03289bff3f31` | 1 | no | dead |
| `m.s24le` | 144000 | `24ec2344f20a` | 1 | no | dead |
| `m.s32be` | 192000 | `4a57d4b39305` | 1 | no | dead |
| `m.s32le` | 192000 | `784535318ae4` | 1 | no | dead |
| `m.s8` | 48000 | `aed744fc9f37` | 1 | no | dead |
| `m.smjpeg` | 259025 | `38564109850d` | 1 | yes | live |
| `m.truehd` | 35060 | `0d698520ced1` | 3 | yes | live |
| `m.u16be` | 96000 | `c22d346710f4` | 1 | no | dead |
| `m.u16le` | 96000 | `ec76a0218810` | 1 | no | dead |
| `m.u24be` | 144000 | `9ea4475a7c16` | 1 | no | dead |
| `m.u24le` | 144000 | `5be8ffc565ce` | 1 | no | dead |
| `m.u32be` | 192000 | `aed3001b42b7` | 1 | no | dead |
| `m.u32le` | 192000 | `977e5578709b` | 1 | no | dead |
| `m.u8` | 48000 | `cf4267b112ae` | 1 | no | dead |
| `m.vidc` | 48000 | `a1681abad839` | 1 | no | dead |
| `m.webvtt` | 103 | `a623a28b659d` | 1 | yes | live |
| `m.wsaud` | 24204 | `150a23da31b5` | 1 | yes | live |

**53 samples, 31 679 355 B.** 26 living and 27 dead with the nominal invocation.

> Two samples that the table marks `muerta` they are **by a stated limit of harness, not format**: `m.hls` and `m.dash` are the playlist without their segments, because the harness copy the nominal file and not the directory. It is written in
> `aristas-escribibles.md` §2 and §10.
