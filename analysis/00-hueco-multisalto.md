# Industry gap under review: no one chains conversions

> **Scope correction, 27 December 2026.** The seven-project search below describes its original sample. Other projects implement automatic routing. See the [new routing tests](../bench/comparativa-2026-a.md) and [cross-project comparison](../bench/comparativa-2026.md) for measured examples. Explicit pipelines and automatic path selection are distinct capabilities.

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-hueco-multisalto.md)

Sweeping over the 7 cloned orchestrators, looking for `dijkstra|shortest.?path|conversion.?graph|multi.?hop|conversion.?chain|find.?path` in your source code (excluding tests, node_modules and false positives of file routes):

| Orchestrator | Coincidences |
|---|---|
| ConvertX | 0 |
| SnapOtter | 0 |
| transmute | 0 |
| VERT | 0 |
| morphos | 0 |
| gotenberg | 0 |
| Stirling-PDF | 0 |

**None implements road search.** Everybody makes a direct lookup `(origen, destino) → un motor`; if no engine covers the pair, conversion does not exist.

The only track that the need is real is in `transmute/backend/converters/libreoffice_convert.py:333`:
> `# Image output via PDF intermediary (all input formats, all pages)`

I mean, the intermediate step is solved **in hand, inside a concrete adapter**. No one has ever generalized it.

## Why it matters to FileX

Modeling the catalogue as **graph directed at cost per edge** and apply Dijkstra gives three things free:

1. **Combined coverage.** `.epub → .png` he doesn't make any engines alone, but `calibre: epub→pdf` + `vips: pdf→png` yes. Each new engine multiplies coverage instead of adding it.
2. **Correct priority by construction.** The cost of the edge (speed, fidelity, if you use GPU) chooses the engine. It is exactly the bug that ConvertX has to solve with a loop.
3. **Explanable degradation.** If there is no way, you can say *why* — valuable data when the questioner is an agent via MCP.

It is the cheapest differentiator to build from the three detected (the other two: GPU and MCP), because it is purely algorithmic: it does not add new dependencies or engines.
