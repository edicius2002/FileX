# MANIFIESTO — `bench/salidas-aristas-documentales-cierre/`

worker7, lane `edicius2002/filex-aristas-doc`. Close the space described in
`ENCARGO.md` (`fx.destinos('csv')` → `[]`) and RESONDEA really, with
`FileX.convertir()` real, the 55 edges `REAL` of `doc_libreoffice` (24) and
`doc_pandoc` (31) after adding 15 new tuples to `_DECLARADAS` (`filex/motor_contenedor.py`). See the full report in
`bench/aristas-documentales-cierre.md`.

## What's the version

- `_resondeo55.py` — the harness. Copy of the mechanics of force-edge
  `bench/salidas-sondeo-doc/_sonda23.py` (S3), not edit it (`CLAUDE.md` §1).
  Call `filex.nucleo.FileX.convertir()` real: motor.orden(),
  `invocacion.ejecutar()` with real Docker, `contrato.verificar()` 5 points and the point census 5.
- `_sellar.py` — build `filex/sondeo/doc_libreoffice.json` and
  `doc_pandoc.json` starting at `resondeo55.json`, with the new print (`filex.huella.de_motor`) and the RESONDEO note.
- `resondeo55.json` — the 55 raw measures (rc, ms, bytes, sha256, characters, sentinel, verdict and contract findings).
- `resondeo55.log`, `pytest.log`, `pytest2.log`, `ci-integridad.log` — the traceability of this round.

## What is NOT versioned (regenerable boundary))

`out/` (55 output files + 55 copies-spy of disposable, ~710 KB) and
`entradas/entrada.xlsx` / `entrada.pptx` (seeds manufactured by R01/R02, are not source): they are deleted at the end. The order that reproduces them:

```
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-aristas-documentales-cierre/_resondeo55.py
D:\Work\research\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-aristas-documentales-cierre/_sellar.py
```

(Requires Docker up, the container `filex-c13` available and seeds `bench/salidas-hito5/entradas/` and `bench/salidas-sondeo-doc/ entradas/` — both already versioned by K1 and S3.)

## The 55 edges measures — `rc`, bytes, sha256 (16 hex) and contract verdict

All three cells `aviso` (R29, R40, R55) are the find P1 already known and accepted of the project (`bench/sondeo-documental.md` §7.2): the number of pages of a Pandoc PDF lives in a stream `/ObjStm` compressed and cannot be counted without decompressing it `zlib` — **it's not a mistake**, it's severity
`aviso`. The 52 remaining `ok` or `ok_parcial`. **0 of 55 returned `rc≠0` nor
`contrato=fallo`.**

| id | engine | origins of the country | bytes | sha256 (16 hex) | contract |
|---|---|---|---|---|---|
| R01 | doc_libreoffice | csv cementxlsx | 5790 | `663d0e891cf20104...` | ok_parcial |
| R02 | doc_pandoc | md HCFCpptx | 28169 | `38bf3bfed0fe341b...` | ok_parcial |
| R03 | doc_libreoffice | docx angularhtml | 2399 | `b2b2b31ae926929d...` | ok |
| R04 | doc_libreoffice | docx rigidodt | 13561 | `612f06c9b669ad45...` | ok_parcial |
| R05 | doc_libreoffice | docx planpdf | 22820 | `057b1c40a98b652d...` | ok |
| R06 | doc_libreoffice | docx rigidpng | 38798 | `7e4bb0c2864c4d20...` | ok |
| R07 | doc_libreoffice | htmlpdf | 32807 | `4ad26047be1b537e...` | ok |
| R08 | doc_libreoffice | odt rigiddocx | 6063 | `984a5f2544ab5a1f...` | ok_parcial |
| R09 | doc_libreoffice | odt planpdf | 31976 | `8f98fd501edb9db0...` | ok |
| R10 | doc_libreoffice | odt rigidtxt | 458 | `80d4fe7cad8d9eb7...` | ok |
| R11 | doc_libreoffice | rtfg planningpdf | 21412 | `1a3daeee8b3b1fad...` | ok |
| R12 | doc_libreoffice | txt planpdf | 16940 | `f6f1afa6c5f4e0d0...` | ok |
| R13 | doc_libreoffice | rtfggodt | 14173 | `37e814a5347df31f...` | ok_parcial |
| R14 | doc_libreoffice | rtf regardingdocx | 5293 | `d27ec6f9cccd3254...` | ok_parcial |
| R15 | doc_libreoffice | html orgodt | 8124 | `a9e5f1e8cca8a894...` | ok_parcial |
| R16 | doc_libreoffice | txt rigidodt | 12117 | `b4ac1eb99de24b8f...` | ok_parcial |
| R17 | doc_libreoffice | odt englishhtml | 2476 | `a9e64ee428e3c21e...` | ok |
| R18 | doc_libreoffice | docx rigidrtf | 8213 | `6625c6c16010f425...` | ok |
| R19 | doc_libreoffice | xlsx planpdf | 27403 | `f64f87300b34f817...` | ok |
| R20 | doc_libreoffice | xlsx expectationsv | 109 | `c19d31f488b5f0ba...` | ok |
| R21 | doc_libreoffice | xlsx agrariahtml | 2902 | `f33778451253dfcd...` | ok |
| R22 | doc_libreoffice | csv planpdf | 20944 | `b132482fcb42737c...` | ok |
| R23 | doc_libreoffice | pptxsumptionpdf | 24534 | `1d0563debc28e3c0...` | ok |
| R24 | doc_libreoffice | pptx rigidodp | 32668 | `66b9abed8ef2ca05...` | ok_parcial |
| R26 | doc_pandoc | docx rigidepub | 5242 | `1623e11f68dd1349...` | ok_parcial |
| R27 | doc_pandoc | docx angularhtml | 4487 | `f618673cac084894...` | ok |
| R28 | doc_pandoc | docx rigidmd | 566 | `9b4bb779f5b8e7c6...` | ok |
| R29 | doc_pandoc | docx planpdf | 8159 | `26798c893e10c33e...` | warning |
| R30 | doc_pandoc | docx rigidrtf | 1634 | `9045a7b88b8598c3...` | ok |
| R31 | doc_pandoc | epub eradicationhtml | 4629 | `cf055a01032163a9...` | ok |
| R32 | doc_pandoc | epub rigidmd | 585 | `b1d024c7b12e2b80...` | ok |
| R33 | doc_libreoffice | svg planpdf | 12500 | `3215aecdc5dd9d24...` | ok |
| R34 | doc_pandoc | html | 10881 | `ce0948e13e8df149...` | ok_parcial |
| R35 | doc_pandoc | html | 568 | `54f71421a0895bbe...` | ok |
| R36 | doc_pandoc | md rigiddocx | 10862 | `43a0ea34d2277f0b...` | ok_parcial |
| R37 | doc_pandoc | md addictionepub | 5275 | `15c4c3fa9bee2f24...` | ok_parcial |
| R38 | doc_pandoc | md population | 4525 | `7d4c69233c6cce69...` | ok |
| R39 | doc_pandoc | md HCFCodt | 7303 | `3abd88432272439c...` | ok_parcial |
| R40 | doc_pandoc | md planning | 10366 | `47cb6bb27bec7559...` | warning |
| R41 | doc_pandoc | md rigidtxt | 535 | `e936439bd27a42ce...` | ok |
| R42 | doc_pandoc | html | 5284 | `90fdef118fb0e93b...` | ok_parcial |
| R43 | doc_pandoc | html orgodt | 7285 | `0802feca25bae006...` | ok_parcial |
| R44 | doc_pandoc | html | 1756 | `a89e37f5d3731e7d...` | ok |
| R45 | doc_pandoc | docx rigidodt | 7202 | `2ec4cea3dbd828c7...` | ok_parcial |
| R46 | doc_pandoc | epub rigiddocx | 10992 | `f64bd3764452cac4...` | ok_parcial |
| R47 | doc_pandoc | epub rigidtxt | 566 | `9b4bb779f5b8e7c6...` | ok |
| R48 | doc_pandoc | rtfg | 471 | `b7f1b3f7c07d3116...` | ok |
| R49 | doc_pandoc | rtfhtml | 4324 | `d190a684c87c1faf...` | ok |
| R50 | doc_pandoc | md rigidrtf | 1700 | `a70efd2528eca365...` | ok |
| R51 | doc_pandoc | md rigidtex | 2748 | `2a2b2b9a26cd3095...` | ok |
| R52 | doc_pandoc | docx rigidtex | 2698 | `3669682677bcf4a7...` | ok |
| R53 | doc_pandoc | tex rigiddocx | 10771 | `103af000b1ead37f...` | ok_parcial |
| R54 | doc_pandoc | tex-related | 4651 | `2196e8bd81dda130...` | ok |
| R55 | doc_pandoc | tex planning | 9754 | `f738858a6db44efa...` | warning |
| R56 | doc_pandoc | pptx rigidmd | 549 | `5e9b6868661ba5e3...` | ok |

The `sha256` complete and the rest of the fields (motive of jumping, findings, coverage, census of leftovers) are in `resondeo55.json`.
