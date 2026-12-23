# MANIFIESTO — `bench/salidas-cancelacion/`

Agent N-a's outputs (C34 and N6). All is text: there are no binaries to delete.
The report that reads them is `bench/cancelacion-y-servicio.md`.

| File | Bytes | `sha256` (32 first) |
|---|---:|---|
| `arnes_cancelacion.py` | 16 147 | `d68321e20e5715be9384d6cdc2e9dea9` |
| `c34_carrera_arranque.json` | 4 654 | `8a87b76c58d9bf305c90e25761827255` |
| `c34_medidas.json` | 4 299 | `db4043adc02c680947b2bcb6dd3e1818` |

## Exact orders that reproduce them

From the root of the repository (or *worktree*), **without GPU** and with Docker standing:

```
python bench/salidas-cancelacion/arnes_cancelacion.py --n 9
```

Write down `c34_medidas.json` with the five measures (M1 invocation, M2 service, M3 container, M4 cost of registration, M5 container end to end).

For a sub-measure alone:

```
python bench/salidas-cancelacion/arnes_cancelacion.py --n 9 --saltar m1,m2,m3,m4
```

`c34_carrera_arranque.json` it's a batch **prior to the last settlement** and is not regenerated: it is preserved because it contains the finding that motivated it (`m5.contenedores_vivos_despues = [1,0,0,0,0,0,0,0,0]`). Play it requires removing `ESPERA_CONTENEDOR` of `filex/invocacion.py`, that is to say reopen the race; the file is to not have to.

## Measuring balances

- Tanda tagged **`SUCIA`**: the remote desktop session is active on purpose. It is structural (`CLAUDE.md` §3).
- Testimonials of the published batch: deriva **0,798** (without drift) and level
  **34,92 → 26,97 ms** with `ffprobe -version`, both within the normal of this machine.
- The figures **relative** inside a batch are comparable; the absolutes between tandas, no. The three tandas that ran give ×27,7–33,5 in M1 and ×77,8–91,3 in M2: the order of magnitude is stable, the hundredth of milliseconds not.
- No measurements use the GPU and no lock is taken: you don't need.
