# MANIFIESTO — `bench/salidas-huella/`

C41. All content is text (`.py`/`.json`) and it is versiona entero (regla §6). Most orders were already written in `bench/huella-y-tablas.md` §12 ("Play"; this manifest adds `sha256`/size verified against the current tree and document the three scripts that §12 I wasn't ready.

**MEASURED** (`sha256sum`/`stat`, 01/09/2026). Last commit that touched the directory: `6e90a34` ("Pitfall 49 I was exaggerating 3 of 5, and the twin hole was in the engine").

## Pares script → output (order quoted in `bench/huella-y-tablas.md` §12)

| Script | Size (B)) | SHA-256 | Output | Size (B)) | SHA-256 | Command |
|---|---:|---|---|---:|---|---|
| `censo_alcance.py` | 7 991 | `bede347f5bbecf0bf61ff14c8ebcafc1cce60755f20d49a5cdb201954ae35d0d` | `censo_alcance.json` | 2 926 | `346da9e216c642da1d8d52f44703b82accce81c28774e1ef053d632085420581` | `python bench/salidas-huella/censo_alcance.py` — the mechanism (§2) |
| `censo_motor.py` | 1 442 | `eb025946222747a9ed7e53468782c85fa4fe223bb37dcb18f36a4f9286667dc2` | *(without own JSON — prints stdout, quoted in §3)* | — | — | `python bench/salidas-huella/censo_motor.py` |
| `alcance_por_clase.py` | 1 137 | `21b7e2fc10374c250bf96b1e68f6c0842d3ae68959cab00195d706b3d9a18e32` | *(without own JSON — print stdout, §3.2)* | — | — | `python bench/salidas-huella/alcance_por_clase.py` |
| `control_motor.py` | 2 803 | `41cb52baea8f40b7bffb963344d587f56f2839c26f10da60ca21986600f538ea` | `control_motor.json` | 539 | `f150129a33cc2d2b92384032248171d3471303982fc5dd298ac68900047f6a68` | `python bench/salidas-huella/control_motor.py` — positive control (§3) |
| `historia.py` | 4 509 | `0c8cd97a3723bc76fb13be86fb1d2836543a226085de7217aec8e5e6db7597ba` | `historia.json` | 4 216 | `95d209c6244c7572acd8bb72e587a7e1adb481e1eb03a9fcc1d7aa55cc6a7afe` | `python bench/salidas-huella/historia.py` — historical validation, component `contrato` (§5.1) |
| `historia_motor.py` | 4 857 | `fecb0bc38a8ae6dc5d6620abc9824b07606921df9139854dd5abb18ebda59388` | `historia_motor.json` | 3 826 | `e5aaf2bdf2428bef00c0f403fa13153deb19a08e587c315df11e3f0c38fed046` | `python bench/salidas-huella/historia_motor.py` — self-refutation, component `motor` (§5.2) |
| `granularidad.py` | 3 141 | `56fd7185eb3bb7024cab86e48e007d854ebc660775042364e3b2f38ad536f86c` | `granularidad.json` | 1 346 | `a52287751e20f729b39713752788b960806c6eae79d2d331d2f4886bb678d319` | `python bench/salidas-huella/granularidad.py` — table of granularity options (§4.1) |
| `coste.py` | 4 280 | `0ce96cb8b639f8f6d879c19bbad8481d71d4b0914bd875f6e4c5ed26d524aa68` | `coste.json` | 490 | `4498e60f5d756c7a578dc32c7b7689c7d17720ed802baed6e48f9c80a4efba43` | `python bench/salidas-huella/coste.py` (n=9) — first cost measurement, §6, **overtaken by the next pairing** |
| `coste_pareado.py` | 4 759 | `d409e15d02e857f675cc3317ebb1394a11e5eb0f35074dd822b820f8ad910806` | `coste_pareado.json` | 487 | `5350b5079edc451f1abbb5d09c840775877f80da6e8fcf5ac56ad678e887b007` | `python bench/salidas-huella/coste_pareado.py` (n=9) — the actual cost, paired (§6) |
| `resellar.py` | 5 666 | `30ea307aa2fbf7199a977a52e13e71c7af23dff4b38b7e04f9b8b0123d71c79c` | `resellado.json` | 2 904 | `342b59cd5977d854be855786cfba0eb8ddefda781203c94df48e41a61c917bfb` | `python bench/salidas-huella/resellar.py --comprobar` (does not write) or `--escribir` (§7); check BEFORE you check that the prints already stored in `filex/sondeo/*.json` match the existing algorithm on the current tree |
| `grafo.py` | 896 | `5468a79e194e87950ae6f58fcbb9343cfdb7bd19eab2144777086a84f0728acb` | `grafo.json` | 152 | `6fb3f7cbde1c58708a74e658179afc777b571cdb84f82b16417b0ac43ccbaeb3` | `python bench/salidas-huella/grafo.py` — 210 edges `real`, 5 `nominal` |
| `sin_arreglo.py` | 2 229 | `9bd126a20d5661f1137173a0cf98ac3c1bc02bb9887439f182beb81451013d5b` | *(without own JSON — run the suite and report to stdout, §8)* | — | — | `python bench/salidas-huella/sin_arreglo.py` — reproduces the 6 tests that fail without the arrangement |

## Useless utility within the directory

| File | Size (B)) | SHA-256 | What it does | Command |
|---|---:|---|---|---|
| `estado.py` | 1 171 | `378e2038813cdd32d710c2f7c2a51fcd7c71a22afd0b48ab8fd4ec5698773a95` | Print `sondeo.diagnostico()` a stdout, before and after the arrangement (§7). It does not write file. | `python bench/salidas-huella/estado.py` |
| `nota.py` | 1 848 | `a817655e86ac1c6b9b002fb8133a036f8022692a2ee62b7d6958ae4a4b367fe1` | **It doesn't generate anything in this directory**: adds to the CINCO files `filex/sondeo/*.json` (outside `bench/`) the field `nota_resellado` explaining the pitfall 44 (a note that remained true but stopped explaining the value). It is a single-use patch on product data, not a generator of this folder. | `python bench/salidas-huella/nota.py` |

## It does not generate its own file (documented in §12 but without JSON's output)

`python -m pytest pruebas/test_sondeo.py -q` — 38 passed (§8), is not part of this directory.

## MEASURED — consistency check

`censo_alcance.py`, `historia*.py`, `granularidad.py`, `control_motor.py` and
`resellar.py` load `HEAD:filex/huella.py` in a temporary file
`_huella_head.py` which is regenerable and correctly **no** is versioned (not listed in `git ls-files`, confirmed).

## Exception of reproducibility, declared

These scripts measure the state of `filex/huella.py`, `filex/verificador.py`,
`filex/motores.py` and `filex/motor_contenedor.py` **at the time they run**. As the pitfall warns 32/61 of `CLAUDE.md`, re-execute them today on a tree that has already advanced round does not necessarily reproduce the same values — the manifest document the order that generated the committeado file, not a guarantee of future identity.
