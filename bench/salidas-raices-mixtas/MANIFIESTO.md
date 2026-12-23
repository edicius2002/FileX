# MANIFIESTO — `bench/salidas-raices-mixtas/`

Outputs of **N35** (`bench/raices-mixtas.md`), worker5, round 16, 04/09/2026.
Branch `nucleo/raices-mixtas`.

**All of here is text** —test harnesses `.py` and results `.json`—, so it turns whole according to §6 of `CLAUDE.md`: *«what does be changed: the `.md`, scripts, scripts `.json` and logs»*. **There's no single binary or any big output that can be.**

## How it reproduces everything

Interpreter: `.venv-mcp-filex\Scripts\python.exe` (**win32, 3.11.9**), who lives in the **root of the repository**, not in the *worktree*.

`sonda_superficies.py` **imports `sonda_candidatos.py`**, so the commands are thrown **from this directory**:

```sh
cd bench/salidas-raices-mixtas
PY=../../../.venv-mcp-filex/Scripts/python.exe      # ajusta la profundidad si no es un worktree

PYTHONIOENCODING=utf-8 $PY sonda_vocabulario.py     # -> vocabulario.json
PYTHONIOENCODING=utf-8 $PY sonda_mecanismo.py       # -> mecanismo.json
PYTHONIOENCODING=utf-8 $PY sonda_candidatos.py      # -> candidatos.json
PYTHONIOENCODING=utf-8 $PY sonda_unc.py             # -> unc.json
PYTHONIOENCODING=utf-8 $PY sonda_superficies.py     # -> superficies.json  (construye un FileX: tarda)
PYTHONIOENCODING=utf-8 $PY sonda_escritura.py       # -> escritura.json
PYTHONIOENCODING=utf-8 $PY sonda_coste.py           # -> coste.json        (renombrar a coste_tandaN.json)
```

`PYTHONIOENCODING=utf-8` is not decoration: the console of this machine is
**cp1252** and the boards carry `→`, `·` without him, `UnicodeEncodeError`.

### The pair before/after (§5 of the report)

The two runners have to share the **same base of routes** or cells are not comparable; therefore `--base` is a parameter and not a `mkdtemp`:

```sh
cd bench/salidas-raices-mixtas
BASE="C:/Users/<usuario>/AppData/Local/Temp/filex-n35-fijo"

PYTHONIOENCODING=utf-8 $PY sonda_regresion.py --salida regresion_despues.json --base "$BASE"
cd ../.. && git checkout a4dc3f3 -- filex/confinamiento.py    # el commit ANTERIOR al arreglo
cd bench/salidas-raices-mixtas
PYTHONIOENCODING=utf-8 $PY sonda_regresion.py --salida regresion_antes.json  --base "$BASE"
cd ../.. && git checkout HEAD -- filex/confinamiento.py       # restaurar
cd bench/salidas-raices-mixtas
PYTHONIOENCODING=utf-8 $PY comparar.py                        # -> comparacion.json ; rc=0 si no hay fuga
```

> **`git stash push filex/confinamiento.py` It's not good here and it's not good** (proposed pitfall 119): about a file already committed, nothing stashea, returns 0, and the probe measures the new code by believing that it measures the old. **It's reversing with
> `git checkout <commit> --`, and checked `inspect.getsource` that the code loaded is the one that is believed.**

### Test and discrimination (§7 of the report)

```sh
# under the: 12 passed
PYTHONIOENCODING=utf-8 $PY -m unittest pruebas.test_hito1.RaicesMixtasN35 \
                                       pruebas.test_hito4.RaicesMixtasPorMCP

# ¿discrimination? - unemployment discrimination_{antes,after}.json
PYTHONIOENCODING=utf-8 $PY sonda_discriminacion.py --salida discriminacion_despues.json
# ... revert filex/confinamiento.py to commit a4dc3f3 and launch it back:
PYTHONIOENCODING=utf-8 $PY sonda_discriminacion.py --salida discriminacion_antes.json
# ... and restore it. Each JSON records that I code myde (`codigo_medido`),
# so the two runners can't be confused even if you forget to reverse.
#   after that: 12 greens before: 8 red / 4 green

# and that the 8 of N34 remain discriminated against: 4 of 8 fallen
git checkout 82cf1f3 -- filex/mcp.py
PYTHONIOENCODING=utf-8 $PY -m unittest pruebas.test_hito4.RaicesEnConcurrencia \
                                       pruebas.test_hito4.RootsCacheYFallo
git checkout HEAD -- filex/mcp.py
```

### The suite

```sh
PYTHONIOENCODING=utf-8 $PY -m pytest pruebas -q -rs   # -> suite.txt
# 500 passed · 3 skipped · 0 failed · 179 subtests · 252,62 s
```

## Inventory

`sha256` and size **of the published cumshot**. The `.json` they bring absolute routes of temporary directories and the median time, so **a Reejecution DOES NOT reproduce the `sha256`**: reproduces the **verdicts**, it's what the report holds.

<!-- INVENTARIO:INICIO -->

| file | bytes | sha256 | description |
|---|---|---|---|
| `sonda_vocabulario.py` | 3 508 | `cb2412ccb592925c3d2293af24bac3eee5437f4c8d27a8ada5107dc0aa271f67` | harness: what counts as root that does not confine |
| `vocabulario.json` | 4 811 | `6aa59c5954629cf6f09ccebad55b6a5467067f5e37f41a8b870ca263c234754c` | 17 candidates; unit root **and** UNC appeal |
| `sonda_mecanismo.py` | 4 438 | `27bc76f766217d73b8a5bed6b9fa886ba3fe712b51654e1946b0d7c212d30023` | harness: why `C:\` it doesn't open anything |
| `mecanismo.json` | 1 526 | `cd58382eb21feb97bc2e94be24260867ca31eb5fabc4ab918bef332d0190ee62` | double bar, with positive and negative control |
| `sonda_candidatos.py` | 10 330 | `63f62c10611abc8f4367c287d30460a74ee8000da164ebbae6cd614931612aa0` | test harness: 8 rows × 4 candidates (reading)) |
| `candidatos.json` | 27 565 | `3b1154c2df67f2c84d7bde303ad653879d66cd1c8ba2a1c50a016b8e5653017c` | the reading table: the plateau |
| `sonda_superficies.py` | 10 381 | `e5176935f1b4186a0a150930bba674e21b8b4c1c90d9bad4feeda992db9da2d9` | harness: core and MCP |
| `superficies.json` | 19 108 | `f09b724d30dbcbaa26058d3ecbf1264c7b6700c51c8e0af3b76510fa1d61d7cc` | 32 cells: the axis that decides |
| `sonda_unc.py` | 2 919 | `da8a1e7fd03ce14fca8ca79ae6f4d2d23f7f899c513e443d844bc69761e9e0b9` | harness: the journey of a route through the MCP cable |
| `unc.json` | 2 371 | `72363cf6b1209f1bd5718ec82342022b33a900e7645f43d38aed7a9332f3c145` | the defect of my double + the `_uri_a_ruta` |
| `sonda_cli.py` | 4 189 | `698558a71ed1850d46897f313e6fe03768f46ed4e529d08fb645ce3164ff5212` | harness: the actual CLI, from end to end, as process |
| `cli.json` | 3 083 | `cdbe8fd7db56c43aefcb17e28807da6a1138753927c2625adaedd0b07455a916` | 3 rc different: convert / deny / do not start |
| `sonda_escritura.py` | 5 894 | `d00fccbf148be5c31a29c09c189d1eecd3a0f065481934d20c5d0e041d897ec8` | test harness: B1 against B2, with control of today |
| `escritura.json` | 6 451 | `a97562bc18b47c209d05f4076a8e8da855447f1963ac01045f4650d0050228b0` | 6 rows × 3 candidates + control |
| `sonda_bordes.py` | 3 569 | `555948beca06ef13b3755ebb0741e6cc9f61bb96526a1444428a6782e6c9a267` | test harness: 9 rare root forms; rc=1 if any of you grant |
| `bordes.json` | 3 624 | `174e410c7a4ac681930225c63729c3b41618be0051b9b72d3b8859ba3524fa62` | 0 inappropriate access to 9 forms |
| `sonda_regresion.py` | 5 158 | `32d4f451e96a87c437f9ecc1d6af3c6b0e2807e1a620ceef8a070a3ecf1b721f` | arne of the pair before/after, REAL class |
| `regresion_antes.json` | 6 917 | `f5b07b46252aae0da0648aaca817de4d95dc5c134b164a07d758173a0397a176` | 11 rows about the code before |
| `regresion_despues.json` | 7 517 | `43f39fe474bd12ced5381e70945758aab3230d0a823d1e4ca3a40b7262c3c5d8` | 11 rows about the code after |
| `comparar.py` | 3 772 | `384028dd7e57f569be092fa32164db51d41bf22afd9742c6c9d537f60914417a` | the diff cell to cell; `rc=0` if there's no escape |
| `comparacion.json` | 3 661 | `21a3e906f4f8147c003b315bc9bfecebc538108dfec449da2faf9f5da2f24d2a` | **7 SIN_CAMBIO · 4 RECUPERA · 0 leakage** |
| `sonda_coste.py` | 8 990 | `cbcea6a4168eb9c48b590472223f0f574e3084cdc591d954c6dad3beea2a9c84` | cost harness: the two intercalated versions |
| `coste_tanda1.json` | 3 362 | `2a30bd6d3143d16f406e2aefb70a27650f3fdb6d14f18366e33bcdccd66c111a` | batch 1, n=9 × 2000 |
| `coste_tanda2.json` | 3 362 | `83a08614a93b35a1d80adc44c2ad89b0d01d8b7cb3effe2f464411ec47da9366` | batch 2, n=9 × 2000 |
| `coste_tanda3.json` | 3 361 | `c5fe557b1009a8f51b5393103c0278a7fe401d370de6cae15bc3194d8d1d891d` | batch 3, n=9 × 2000 |
| `sonda_discriminacion.py` | 4 160 | `02849ce0a787bec7d8106acf8cfa485b849bfe05b7843ad0bbb672ff96537072` | arne: Are the test discriminated against? by NOMBRE of test |
| `discriminacion_antes.json` | 2 346 | `f5145917bafb3d904d3de8e6e0150311ea3c2fe16e41eb7759080c7b8e2b006a` | 8 red / 4 against the code before |
| `discriminacion_despues.json` | 2 311 | `3ea1db5696cdc272f314c0aff7d874a6ac6f5d84f44e4a9ea1ec8ef079f6524c` | 12 greens under the arrangement |
| `suite.txt` | 1 601 | `511df4c1fb12dbe02ef4ff4c2e6a84668eaba308ae0dff68354aca529e23db57` | the complete suite |
| `hacer_inventario.py` | 3 591 | `831aab412fd629d923e05573625d82910a210e1068c488cc0f0b71062663995a` | this generator (it is included to not lie by default) |

<!-- INVENTARIO:FIN -->

> **The table generates it `hacer_inventario.py`, I don't write it by hand.** The first version of this manifest was filled with filling hashes, and an invented hash is worse than any: it seems verifiable and is not. It regenerates with `python hacer_inventario.py`, and the script **refuses to invent** the row of a file you do not find: the list and.
>
> The `sha256` are from the files **on disk**. The normalization of line end when registering them makes the blob's do not match the one in the work tree on Windows; the one that is worth checking is the one in the file as it remains after extracting it on this platform.


## What's NOT here, and why

- **No binary.** The four “objectives” that the probe read are files of a few bytes created in a temporary directory in each run, plus two that already exist in the machine (`corpus/imagen/tipico.png` and
  `C:\Windows\win.ini`). None of them are copied here.
- **Temporary directories `filex-n35-*`** they're in `%TEMP%` on purpose to be able to inspect them, and they are of a few KBs. They are not orphans of R18:
  creates them the harness, not a conversion.
