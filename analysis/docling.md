# Docling — `docling-project/docling` (more `-mcp` and `-serve`)

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/docling.md)

65.2k stars · **MIT** · Python · 121k lines · IBM · 37 files with CUDA

**Veredicto: the recommended IA documentary engine for FileX. The best quality/licence/ergonomía balance of the whole.**

Convert documents to Markdown and JSON with machetation analysis models, not with heuristics. Detect tables, reading order and structure.

**GPU well-resolved.** `docling/datamodel/accelerator_options.py` exposes an enum `AcceleratorDevice` with `AUTO`, `CPU`, `CUDA`, `cuda:N`, `MPS` and `XPU`, more `cuda_use_flash_attention2` and control `num_threads`. It is the cleaner device abstraction of all the engines analyzed: **copy this model to FileX**.

**Complete Ecosystem Under MIT**, strange thing:
- `docling-serve` (1.7k stars): the engine as HTTP service, the exact pattern of the persistent sidecar.
- `docling-mcp` (709 stars): **the best MCP reference in the sector** (see `00-mcp-patrones.md`). Returns cache keys instead of content, writes tools with `readOnlyHint` and `destructiveHint`, and frees memory with `cleanup_memory()`.
- Plus `docling-core`, `docling-parse`, `docling-eval` and `docling.rs` (port to Rust, 39 stars: immature, but sign of where the project goes).

**For the 3060:** leftover head in 12 GB, and `cuda_use_flash_attention2` is profitable in Ampere.
