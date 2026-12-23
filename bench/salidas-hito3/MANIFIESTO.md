# MANIFIESTO — `bench/salidas-hito3/`

C41. All content is text (`.py`/`.json`) and that's why it becomes whole (regulatory) §6). This manifesto documents, by file, size, `sha256` and the exact order that reproduces it — most **was already written** in
`bench/hito3-mudanza.md` §8 ("Manifesto `bench/salidas-hito3/`"); here it is verified against the current tree and is completed with hash and size.

**MEASURED** (`sha256sum`/`stat` on the tree in `ccb/worker2`, 01/09/2026).

## Sources (written by hand, non-regenerable) are the program)

| File | Size (B)) | SHA-256 |
|---|---:|---|
| `_colisiones.py` | 4 542 | `867901972d54a4abfc93ff544326215cafe9379f895a716307fe5c43b804dc04` |
| `_compara.py` | 1 928 | `c92b9bee0d00f71e7e1a6a8f46d5c5414bdfef719326efbc15b295d65f2838a5` |
| `_datos_ram.py` | 3 322 | `644e5696c9438e2e1bf863f913a2b49408f382b7b302da3a0cd8e6c3ceb0e5d7` |
| `_reg53_hito3.py` | 11 579 | `ee8aac81683e801997c146a271dc909fe9be72b692682b68aada9ec940b7291f` |

Last commit that touched them: `c2f6a59` ("Hints 3 and 4, and W9 closed inside the FileX core itself"). `_reg53_hito3.py` derivative
`bench/salidas-firmas/_regresion53.py` (F1) without touching it or importing it, as it commands CLAUDE.md.

## Generated outputs — exact order (`bench/hito3-mudanza.md` §8)

| File | Size (B)) | SHA-256 | Command |
|---|---:|---|---|
| `reg53_antes.json` | 58 573 | `0d86c2f9dce9764f740e0d2c878592271a1e3e03db75d7255d6d77b1db43da19` | `python bench/salidas-hito3/_reg53_hito3.py --fuente bench --con-fidelidad` *(with the verifier still in `bench/scripts/verificador.py`, that still exists today)* |
| `reg53_antes_testigos.json` | 253 | `352627b69a74acafb96c96f343b985c5753a1ce5f8af7c8b7dc8f9d289cea27c` | he writes it the same harness that `reg53_antes.json`, apart, not to contaminate the diff |
| `reg53_despues.json` | 58 570 | `9856637c9bf1f741d5b535ed9d426bba16a1d2e280ec7b7725fcdf602406f35f` | `python bench/salidas-hito3/_reg53_hito3.py --fuente filex --con-fidelidad` |
| `reg53_despues_testigos.json` | 255 | `fa6882d0950f91b893c5ead72e5b2a7f5d5453a77128d28baa0d22d07221f990` | he writes it the same harness that `reg53_despues.json` |
| `reg53_envoltorio.json` | 58 570 | `56477b9594391e452d93bdadf30e7fb8369517e6d527678f4fea104184fe3773` | `python bench/salidas-hito3/_reg53_hito3.py --fuente bench --con-fidelidad --salida-json reg53_envoltorio.json` *(with the wrapping 66 lines already put in `bench/scripts/verificador.py`)* |
| `reg53_envoltorio_testigos.json` | 255 | `259db4d70a8dbd87aa4a1b5427005217c3cf3d2f8cac841118507439c9680cb7` | he writes it the same harness that `reg53_envoltorio.json` |
| `datos_ram.json` | 1 077 | `ded6c59fe59162bd1456020621ec3bc07974236cef2d439ea2e9a82f8d650036` | `python bench/salidas-hito3/_datos_ram.py --mb 1 8 32` |
| `colisiones.json` | 2 596 | `ffae676da533325257ffc60ed856acb406ff0bef5fc636d828bdf9c33f379157` | `python bench/salidas-hito3/_colisiones.py` |

## It does not generate files (it is the comparison, prints to `stdout`)

`_compara.py`: `python bench/salidas-hito3/_compara.py reg53_antes.json reg53_despues.json reg53_envoltorio.json` — compares the three dumps by ignoring only the keys `fuente`, `modulo`, `fichero` (that have to differ by construction) and go out `1` if there's any other difference, the result ("1 844 comparative leaves, 0 differences") is quoted in `bench/hito3-mudanza.md` §568 and §319 and it doesn't re-version apart.

## Exception of reproducibility, declared

`reg53_antes.json` and `reg53_envoltorio.json` depends on what's in today's
`bench/scripts/verificador.py` (that still exists, `git log -1` without commits after `c2f6a59` on that file) and `reg53_despues.json` depends on `filex/verificador.py`, that YES has changed since then (CPU track of later rounds). **PENDING:** re-execute today the three do not necessarily reproduce the same byte a byte as the committeado — the manifest document the order that generated them 22/08, not a guarantee of
future identity. This is consistent with the pitfall 32/49 of `CLAUDE.md`: the code print, not the `sha256` of the dump, it is what certifies that "nothing changed" between `antes`/`después`/`envoltorio`.
