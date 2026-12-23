# MANIFIESTO — `bench/salidas-rasteriza-declaradas/`

worker14, lane `edicius2002/filex-rasteriza-declaradas`, round 13.
Full report: **`bench/rasteriza-declaradas.md`**.

Close the defect `filex/motor_contenedor.py`: `_DECLARADAS` was a pair tupper and `_aristas()` built the `Arista` without passing `rasteriza=`, so every declared edge was born with the `default=False` of `grafo.Arista` **lie or not** — and `sondeo.aplicar()` preserves `rasteriza` the edge that already exists, so measuring it didn't fix it `dict` `{(origen, destino): rasteriza}`
with the required value, and `pptx→png` and `svg→png` enter the graph with
`rasteriza=True`.

## What's the version

| file | description |
|---|---|
| `_resondeo40.py` | harness. Copy of mechanics `bench/salidas-aristas-documentales-cierre/_resondeo55.py` (worker7) to the directory itself, does not edit it (`CLAUDE.md` §1). Call `filex.nucleo.FileX.convertir()` I really do: `motor.orden()`, `invocacion.ejecutar()` against Docker, five-point contract and point census 5 |
| `_sellar.py` | reconstruct the three of us `filex/sondeo/doc_*.json` from `resondeo40.json`, with the new print and the `nota_huella` which distinguishes RESONDEO of resello |
| `resondeo40.json` | the 40 raw measures: `rc`, `ms`, bytes, `sha256`, characters, sentinel, verdict, coverage, leftovers, findings, `rasteriza_declarado` and `rasteriza_medido` |
| `contrafactual.json` | the sweep of §5.2 of the report: what loses the planner if the two new edges lie |
| `planificador_despues.json` | the pairs that choose and those that reject a route that rasterizes, after the change |
| `determinismo_epub.json` | the 4 cumshots `calibre epub→epub` and which zip entries vary (§6 of the report) |
| `resondeo40.log`, `sellar.log`, `pytest-antes.log`, `pytest-despues.log`, `pytest-gpu-repeticion.log` | the traceability of the round |

## What is NOT versioned (regenerable boundary), `CLAUDE.md` §6)

- `out/` — 40 output files plus copies-spy of disposable, ~602 KB.
- `entradas/` — `entrada.xlsx`, `entrada.pptx`, `entrada.mobi` and `entrada.azw3`, ~64 KB. **They're not a source:** manufactures the harness itself with real edges (`csv→xlsx` and `md→pptx` are the cases W01 and W17; `epub→mobi` and `epub→azw3` it's the `_MEDIDAS` C03 and C04). The real seeds —`entrada.csv`, `.svg`,
  `.tex`, `.docx`, `.epub`, `.html`, `.md`, `.odt`, `.rtf`, `.txt`— already versioned by K1 and S3 in `bench/salidas-hito5/entradas/` and
  `bench/salidas-sondeo-doc/entradas/`.

**NOTICE about playing this byte a byte: you can't, and it's measured.**
`calibre epub→epub` it's not determinist (4 cumshot, 4 `sha256`, of 17 712 to 141 175 B; the variance is on the cover of the GENERA Calibre. The reproducible is the **contract verdict** and the recovered text, not the `sha256`.

## Reproduction command

```
D:\Work
esearch\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-rasteriza-declaradas/_resondeo40.py
D:\Work
esearch\FileX\.venv-mcp-filex\Scripts\python.exe bench/salidas-rasteriza-declaradas/_sellar.py
```

Requires **Docker up** with the image `filex-c13` (`soffice`, `pandoc` and
`ebook-convert` inside) and the native Ghostscript `gswin64c` in the PATH, which is what recovers the text of a PDF. Without Docker the harness comes out with `rc=2` and the message "There are no documentary engines available».

## The 40 remedied edges

`rasteriza` measured with the sentinel `FILEXSENTINELA7743` and threshold ≥10 characters from the pitfall 4. `ciego` = format compresses the text and the probe cannot conclude.

| id | engine | pair | rc | ms | bytes | car | cent | rasteriza | contract |
|---|---|---|---:|---:|---:|---:|---|---|---|
| W01 | libreoffice | `csv→xlsx` | 0 | 3804 | 5790 | 338 | yes | no | ok_parcial |
| W02 | libreoffice | `rtf→odt` | 0 | 2834 | 14173 | 1767 | yes | no | ok_parcial |
| W03 | libreoffice | `rtf→docx` | 0 | 2938 | 5293 | 542 | yes | no | ok_parcial |
| W04 | libreoffice | `html→odt` | 0 | 3825 | 8122 | 1190 | yes | no | ok_parcial |
| W05 | libreoffice | `txt→odt` | 0 | 3148 | 12117 | 1104 | yes | no | ok_parcial |
| W06 | libreoffice | `odt→html` | 0 | 3902 | 2476 | 895 | yes | no | ok |
| W07 | libreoffice | `docx→rtf` | 0 | 3312 | 8213 | 8213 | yes | no | ok |
| W08 | libreoffice | `xlsx→pdf` | 0 | 7410 | 27403 | 119 | yes | no | ok |
| W09 | libreoffice | `xlsx→csv` | 0 | 3575 | 109 | 108 | yes | no | ok |
| W10 | libreoffice | `xlsx→html` | 0 | 3405 | 2902 | 464 | yes | no | ok |
| W11 | libreoffice | `csv→pdf` | 0 | 4496 | 20944 | 119 | yes | no | ok |
| W12 | libreoffice | `pptx→pdf` | 0 | 4560 | 24534 | 456 | yes | no | ok |
| W13 | libreoffice | `pptx→odp` | 0 | 5171 | 32669 | 2825 | yes | no | ok_parcial |
| W14 | libreoffice | `svg→pdf` | 0 | 2435 | 12500 | 44 | yes | no | ok |
| W15 | libreoffice | `pptx→png` | 0 | 3223 | 50462 | 0 | no | if | ok |
| W16 | libreoffice | `svg→png` | 0 | 5297 | 9081 | 0 | no | if | ok |
| W17 | pandoc | `md→pptx` | 0 | 4636 | 28170 | 2218 | yes | no | ok_parcial |
| W18 | pandoc | `html→epub` | 0 | 1308 | 5284 | 554 | yes | no | ok_parcial |
| W19 | pandoc | `html→odt` | 0 | 2564 | 7285 | 543 | yes | no | ok_parcial |
| W20 | pandoc | `html→rtf` | 0 | 1747 | 1756 | 1754 | yes | no | ok |
| W21 | pandoc | `docx→odt` | 0 | 1121 | 7202 | 515 | yes | no | ok_parcial |
| W22 | pandoc | `epub→docx` | 0 | 821 | 10993 | 635 | yes | no | ok_parcial |
| W23 | pandoc | `epub→txt` | 0 | 1163 | 566 | 514 | yes | no | ok |
| W24 | pandoc | `rtf→md` | 0 | 1852 | 471 | 466 | yes | no | ok |
| W25 | pandoc | `rtf→html` | 0 | 1805 | 4324 | 3133 | yes | no | ok |
| W26 | pandoc | `md→rtf` | 0 | 835 | 1700 | 1698 | yes | no | ok |
| W27 | pandoc | `md→tex` | 0 | 1602 | 2748 | 2699 | yes | no | ok |
| W28 | pandoc | `docx→tex` | 0 | 865 | 2698 | 2649 | yes | no | ok |
| W29 | pandoc | `tex→docx` | 0 | 1931 | 10772 | 394 | yes | no | ok_parcial |
| W30 | pandoc | `tex→html` | 0 | 895 | 4651 | 2939 | yes | no | ok |
| W31 | pandoc | `tex→pdf` | 0 | 5613 | 9758 | 268 | yes | no | warning |
| W32 | pandoc | `pptx→md` | 0 | 1232 | 549 | 499 | yes | no | ok |
| W33 | calibre | `mobi→epub` | 0 | 7078 | 30875 | 610 | yes | no | ok_parcial |
| W34 | calibre | `azw3→epub` | 0 | 4111 | 20029 | 564 | yes | no | ok_parcial |
| W35 | calibre | `mobi→pdf` | 0 | 9203 | 31178 | 488 | yes | no | ok |
| W36 | calibre | `azw3→pdf` | 0 | 6524 | 27387 | 456 | yes | no | ok |
| W37 | calibre | `txt→epub` | 0 | 6840 | 10022 | 484 | yes | no | ok_parcial |
| W38 | calibre | `md→epub` | 0 | 3980 | 11844 | 558 | yes | no | ok_parcial |
| W39 | calibre | `epub→epub` | 0 | 4064 | 19596 | 564 | yes | no | ok_parcial |
| W40 | calibre | `mobi→azw3` | 0 | 3133 | 12614 | 12603 | no | blind | ok_parcial |

**40 of 40 with `rc=0`. 40 of 40 reproduce the contract verdict that was sealed: 0 moved.** 0 new orphan containers, counted with
`docker ps -a` and not with `docker ps` (pitfall 37).

## Verification summaries

| file | bytes | `sha256` (16) |
|---|---:|---|
| `_resondeo40.py` | 19402 | `35428031f9cce4ea` |
| `_sellar.py` | 7666 | `856233740971ac85` |
| `contrafactual.json` | 2108 | `9d9cd08888a0f09a` |
| `determinismo_epub.json` | 1211 | `41c63d839ce20294` |
| `planificador_despues.json` | 1087 | `2a9271817245098c` |
| `pytest-antes.log` | 1122 | `94f5133caea075d4` |
| `pytest-despues.log` | 50 | `dd89800342a2adde` |
| `pytest-gpu-repeticion.log` | 1066 | `799512728ecfd36b` |
| `resondeo40.json` | 43919 | `14c022b0e73080cb` |
| `resondeo40.log` | 6934 | `58809d0a5d8c97de` |
| `sellar.log` | 242 | `6b0ca085e82597eb` |
