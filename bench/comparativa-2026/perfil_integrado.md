# Startup after selecting the conversion commands

The CLI now builds just the conversion options for `convertir`, its two-file shorthand and `exportar-paginas`. This skips imports needed only by other commands. Global help, malformed root options and other commands still use the full parser. Engine discovery, profiles and verification are unchanged.

On the 200 × 200 I1 PNG, the source CLI's median startup-to-exit time fell by **16.54 ms (8.5%)**. The instrumented parser took 0.52 ms in the updated CLI. With Python bytecode already present the median difference was only 0.325 ms.

| Measurement in ms | Before median | Before p95 | After median | After p95 |
|---|---:|---:|---:|---:|
| Source CLI | 193.665 | 212.87 | 177.125 | 181.59 |
| Instrumented CLI | 193.475 | 224.58 | 175.885 | 181.03 |
| Argument parser within instrumented CLI | 22.410 | 28.38 | 0.520 | 0.55 |
| Verification within instrumented CLI | 3.725 | 4.08 | 3.725 | 4.09 |
| Precompiled CLI | 111.620 | 120.08 | 111.295 | 113.86 |

All 138 conversions returned `ok` on the direct ImageMagick route, passed the six coverage checks, preserved the 40,000 alpha samples and matched the original 2,496-byte WebP byte for byte.

## Method

The [raw data](perfil_integrado.csv) come from two consecutive [I1 profiling runs](perfil_i1.md) in isolated containers on a shared host. Each phase rotated the same three arms for 23 iterations. The table excludes each arm's three initial runs and uses the 19th ordered value of the remaining 20 as p95. Host load may differ between phases. The precompiled result gives little evidence of an improvement for installations already using bytecode.

Both snapshots included the current page export command. All package Python and JSON files were identical across snapshots except `filex/cli.py`. Its SHA-256 was `1ee011e9e6470c559771af52a611a7f1b3e792cf4c4fab71e36382595ed2f050` in `previa` and `37a1ffb19aa5a49f3feb068312a6b65760b4e92717caff4a1ab5e8549ef77a54` in `mejora`.

To repeat the comparison, run the [same command](perfil_i1.md#reproduce) on the updated source and a separate copy forcing `p = construir_parser()` in `main` for the full-parser control. Keep the CSV files separate. This recreates the two parser behaviors with the current package version.
