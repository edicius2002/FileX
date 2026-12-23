# Manifesto — outputs from F2 (`bench/firmas-cierre.md`)

**Generation:** 2026-08-28 · **Files:** 53 (21 `.json`, 21 `.py`, 11 logs) · **Weight:** 1336.5 KB · **all text, nothing binary**

The binary —the 53 of the regenerated gold standard (204,9 MB), the 345 local outputs and local outputs 864 container cells—live in a disposable directory **outside the repository** and they are deleted at the end of the page.

In the commands, `<TMP>`, `<ANCHA>`, `<REF53>` and `<C30>` are disposable directories; those used were
`%TEMP%\claude\...\scratchpad\F2_TMP`, `%TEMP%\claude\...\scratchpad\F2_ANCHA`, `%TEMP%\claude\...\scratchpad\REF53` and `%TEMP%\claude\...\scratchpad\F2_C30`.


## Results (`.json`)

| File | Bytes | sha256 | Description | Order exact |
|---|---:|---|---|---|
| `c28_banner.json` | 5901 | `5ac790e832665846…` | the 17 «the writer’s banner, with his prefix and writers | `python bench/salidas-firmas-cierre/_c28_banner.py` |
| `c28_censo.json` | 18958 | `4fef91c5fee204dc…` | the 86 undetermined, with their real writers | `python bench/salidas-firmas-cierre/_c28_censo.py` |
| `c28_huerfanas.json` | 438 | `c33138cfd4ad8ff1…` | signatures that the probe knows how to give and no extension accepts | `python bench/salidas-firmas-cierre/_c28_huerfanas.py` |
| `c28_los56.json` | 9515 | `e60b5f834bace2b7…` | the 56 inscribed, classified by their `rc` | `python bench/salidas-firmas-cierre/_c28_los56.py` |
| `c28_motivos.json` | 1872 | `062b134149703981…` | the actual casting of the 86: 56 / 17 / 13 | `python bench/salidas-firmas-cierre/_c28_motivos.py` |
| `c28_prueba21.json` | 2857 | `c90104817d136da9…` | 6 of them written with the correct invocation | `python bench/salidas-firmas-cierre/_c28_prueba21.py <TMP>` |
| `c30_contenedor.json` | 462274 | `bfe1763a2daee29c…` | 864 cells inside FileX-c13, first passed | `python bench/salidas-firmas-cierre/_c30_escribe.py <C30>   (primera pasada, verificador 1812df12...)` |
| `c30_contenedor_v2.json` | 398829 | `d44f88161db933c2…` | the same 864 cells with the four arrangements put in place | `python bench/salidas-firmas-cierre/_c30_escribe.py <C30>   (segunda pasada, verificador c023a9bc...)` |
| `c30_triaje.json` | 21364 | `32ba4237c124efdf…` | triage with external witness: false positive compared with capture legitimizes | `python bench/salidas-firmas-cierre/_c30_triaje.py <C30>` |
| `c37_ancha_local.json` | 145766 | `bf01d214055e990c…` | 345 local outputs legitimized, evaluated with HEAD and with the tree | `python bench/salidas-firmas-cierre/_c37_ancha_local.py <ANCHA>` |
| `c37_bucles.json` | 400 | `93bb73e26d8a657c…` | search for the defect of the pitfall 48 in 8 modules, with positive control | `python bench/salidas-firmas-cierre/_c37_bucles.py` |
| `c37_caducidad.json` | 1160 | `26ec3f8aa2392235…` | that edges cadides the change (172) and how many can move (0) | `python bench/salidas-firmas-cierre/_c37_caducidad.py` |
| `c37_coste.json` | 1303 | `7c9c0d0ae51dea34…` | cost of the long window: primitive isolated, firma_real and I shot | `python bench/salidas-firmas-cierre/_c37_coste.py <TMP>` |
| `c37_deuda12.json` | 5947 | `80f3a947bef9ab22…` | the 12 of the debt of signatures, with its common prefix and its | `python bench/salidas-firmas-cierre/_c37_deuda12.py` |
| `c37_reproduce_antes.json` | 2136 | `73c88c4a721a3cbc…` | the measure firmas-contrato.md 3.2/10.3, reproduced on HEAD | `git stash && python bench/salidas-firmas-cierre/_c37_reproduce.py <TMP>` |
| `c37_reproduce_despues.json` | 1736 | `3b4520627ca4efdc…` | the same, under the arrangement | `python bench/salidas-firmas-cierre/_c37_reproduce.py <TMP>` |
| `muestra_pict_pcd.json` | 45544 | `8f54d112ae8f882f…` | census 3 seeds: where is the PICT and PCD marker | `python bench/salidas-firmas-cierre/_muestra_pict_pcd.py <TMP>` |
| `regenera53.json` | 44778 | `0ae8698e0c263277…` | the 53 of the gold standard regenerated outside the repo, with its sha256 | `python bench/salidas-firmas-cierre/_regenera53.py <REF53>` |
| `regresion_antes.json` | 17453 | `32538ae4f226df1b…` | contract + fidelity on 53, with HEAD Verifier | `F2_REF53=<REF53> python bench/salidas-firmas-cierre/_regresion_53_f2.py --antes` |
| `regresion_despues.json` | 17453 | `6a79992229bdfffc…` | the same with the one in the work tree | `F2_REF53=<REF53> python bench/salidas-firmas-cierre/_regresion_53_f2.py` |
| `vocabulario_f2.json` | 1673 | `06c24741d94e54c1…` | vocabulary tables, with tamano and with elements | `python bench/salidas-firmas-cierre/_vocabulario_f2.py` |

## Instruments (`.py`)

| File | Bytes | sha256 |
|---|---:|---|
| `_c28_banner.py` | 4010 | `41347ba53ddbef28…` |
| `_c28_censo.py` | 3118 | `31983a619fcdced1…` |
| `_c28_huerfanas.py` | 2462 | `a52d2ada8c0e8243…` |
| `_c28_los56.py` | 5688 | `360ed21586bc127b…` |
| `_c28_motivos.py` | 2757 | `aeccd06746793b28…` |
| `_c28_prueba21.py` | 3691 | `fafe6d256be5274d…` |
| `_c30_cierra.py` | 8550 | `b3687d80f9d1d41b…` |
| `_c30_compara.py` | 4740 | `3999cc8bfc355c3b…` |
| `_c30_escribe.py` | 18961 | `7ce46d1edcbe1440…` |
| `_c30_triaje.py` | 5801 | `189c9bcaafa5b6bc…` |
| `_c37_ancha_local.py` | 6188 | `8c0f36b48a3287a3…` |
| `_c37_bucles.py` | 4809 | `39c8741856bd9ece…` |
| `_c37_caducidad.py` | 3253 | `7d2dce971362f0c7…` |
| `_c37_coste.py` | 7162 | `12a0ae9c70876d65…` |
| `_c37_deuda12.py` | 4077 | `7eb227cbee8a29aa…` |
| `_c37_reproduce.py` | 2808 | `5a52c6e9aeadc50c…` |
| `_manifiesto.py` | 7705 | `3c95d0e2b7840a84…` |
| `_muestra_pict_pcd.py` | 4039 | `3bc0f2efda954c2d…` |
| `_regenera53.py` | 23322 | `e7ba958f6939e5c5…` |
| `_regresion_53_f2.py` | 6368 | `7855ee113d2abda7…` |
| `_vocabulario_f2.py` | 2658 | `5a9680561f9a6089…` |

## Logs

| File | Bytes |
|---|---:|
| `log-c30-compara.txt` | 1633 |
| `log-c30-dentro-v2.txt` | 2416 |
| `log-c30-dentro.txt` | 2419 |
| `log-c30-humo.txt` | 1519 |
| `log-c37-ancha.txt` | 0 |
| `log-c37-coste.txt` | 0 |
| `log-desechable-antes.txt` | 0 |
| `log-muestra.txt` | 0 |
| `log-reg53-antes.txt` | 5220 |
| `log-reg53-despues.txt` | 5224 |
| `log-regenera53.txt` | 10610 |

## What's NOT here, and where it regenerates

- **The 53 gold standard outputs** (204,9 MB): `python bench/salidas-firmas-cierre/_regenera53.py <REF53>`. 35 of 53 reproduce the `sha256` of `referencia.json`; the 18 that you don't, with your mechanism, in `regenera53.json`.
- **The 345 local outputs**: he writes `_c37_ancha_local.py` in `<ANCHA>` and not erase them, to be able to evaluate them twice with the same byte a byte.
- **The 864 container cells**: he writes `_c30_escribe.py` inside `filex-c13` and picks them up in `<C30>`.
