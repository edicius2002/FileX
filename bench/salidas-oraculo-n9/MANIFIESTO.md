# MANIFIESTO — `bench/salidas-oraculo-n9/`

Outputs of `N9` (round 10, worker2): measures the temporary oracle of R4 (pitfall 28) on this machine and check the floor `ecualizar_temporal` of `Confinamiento.resolver()`. See
`bench/oraculo-y-gotenberg.md` §1.

## Files

| File | Size | sha256 | Command |
|---|---:|---|---|
| `medir_oraculo.py` | 5 381 B | `dbb4ff1039c549a2873272b78745bee5285facdc334c2374640aae8d76178bd7` | `python bench/salidas-oraculo-n9/medir_oraculo.py` |
| `resultado.json` | 1 123 B | `66d914fb4e5cbfb4835ee4d34c4f1ff568dd11cf5dd50b1c2340676a2cce077b` | output of the previous command |
| `medir_convertir.py` | 3 886 B | `babee895f35a5d4000835d4d7c3d57af0f9639e42393658fc4bda80e9c2b63a6` | `python bench/salidas-oraculo-n9/medir_convertir.py` |
| `resultado_convertir.json` | 567 B | `ab57003bbc571b6529f5ca2d5e16c6880176476b50b01bcd4ae7413cbf7b10fd` | output of the previous command |

## Notes

- `medir_oraculo.py` measures `Confinamiento.resolver()` in isolation (n=2000 by cell, in-process): reproduces the asymmetry of pitfall 28 in this machine (ratio 12,75× to 17,53× according to the batch; not comparable to the ×20,6 of `D:`) and confirms that the equated floor converges the three paths to the same median (ratio)→1,00).
- `medir_convertir.py` measures to the level of `FileX.convertir()`, who calls
  `Confinamiento.resolver()` TOS times (entry + output directory) Documents the residue of ~2,1× between "prohibited" (one single call, cut before) and "valid" (two calls) that the floor does not close—and that it does close the EXISTENCE oracle ("there is no" vs "exist" converge to 0,985×, practically 1).
- No binary: the temporary directories of each batch are created and deleted within the script itself.
