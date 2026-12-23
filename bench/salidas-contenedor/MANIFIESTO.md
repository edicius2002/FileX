# `bench/salidas-contenedor/` — agent Q, a4

All of this here is **text** and it is versiona (`CLAUDE.md` §6). No regenerable binary outputs: the containers that produce these measures are killed inside the batch itself and `docker ps -a` it's just the same before and after.

| File | Description | How it reproduces |
|---|---|---|
| `sonda_id.py` | Docker Semantic Probe: `--cidfile` compared with `--name` (S1–S5) and the state `Created` (S6). Image `alpine:latest` | `python bench/salidas-contenedor/sonda_id.py` |
| `sonda_id.json` | The a4 design decision comes out of here | — |
| `arnes_contenedor.py` | Measures harness M1–M7. Image `ghcr.io/c4illin/convertx:latest` | `python bench/salidas-contenedor/arnes_contenedor.py` |
| `a4_medidas.json` | **Tanda published**, M1–M7, n=9, with noise witnesses | same as above |
| `a4_medidas_barrido_incondicional.json` | Previous tank, with `_barrer_contenedor_de` shooting at himself instead of just when the `kill` flaw. It is preserved because it is the A/B that justifies the condition | *(the code no longer does this; to reproduce it you must remove the `if not muertos:` of `invocacion.cancelar_hilo`)* |
| `a4_m7_estado_created.json` | Only M7. It is preserved because it is the batch in which the state **`Created`** appears in the cancellation window (1 of 9 in `sin_nada`). It is intermittent: the published batch da 0 of 9 | `python bench/salidas-contenedor/arnes_contenedor.py --saltar=m1,m2,m3,m4,m5,m6` |

Selection of harness blocks:

    python bench/salidas-contenedor/arnes_contenedor.py --saltar=m1,m3,m6

Blocks: `m1` control, `m2` remedy, `m3` cost of identifying, `m4` startup race, `m5` neighbor, `m6` normal cost, `m7` wait compared with sweep.

**Container census.** Before and after each batch, `docker ps -a` give it to me
**themselves 6** permanent containers of the project (`filex-convertx`,
`filex-snapotter`, `filex-snapotter-pg`, `filex-snapotter-redis`,
`filex-gotenberg8`, `filex-gotenberg`). Orphans with the way FileX is (`filex-<pid>-<uuid4>`): **0**. The harness checks it out alone and leaves it in
`huerfanos_de_filex`.

**Without GPU.** None of the two files touch the card or take the lock.
