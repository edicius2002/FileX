# transmute — `transmute-app/transmute`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/transmute.md)

1.3k ⭐ · **MIT** · Python (FastAPI) + frontend + k8s · 22.2k Python lines on 132 files · 15 commits/30d

**Verdict: the best reusable base of the set. It is the only candidate with permissive license and healthy architecture.**

## 1. What does it solve
Self-hosted converter and compressor: images, video, audio, JSON, Excel "and more." Less ambitious than SnapOtter, much better structured than ConvertX.

## 2. Architecture — registration by self-discovery
`backend/` separate `converters/`, `compressors/`, `downloaders/`, `registry/`, `background/` (queues), `api/routes/`, `db/`, `tests/`.

`registry/registry.py` **discovers the convertors for reflection**, not for hard-coded imports:
```python
for _name, obj in inspect.getmembers(converters, inspect.isclass):
    if issubclass(obj, ConverterInterface) and obj is not ConverterInterface:
        if skip_unregisterable and not obj.can_register():
            continue          # ← el binario no está instalado: no se registra
        self.register_converter(obj)
```
Two hits ConvertX doesn't have:
- **`can_register()`**: a converter whose missing binary is self-excludes. Elegant degradation instead of execution time failure.
- **`_get_preferred_converter()`** (`registry.py:209`): resolution *explicit* preferably when several engines cover the same pair. ConvertX solves this by accident, and bad.

`ConverterInterface` declares `supported_input_formats` / `supported_output_formats` as class attributes and exposes `can_convert()`, `get_quality_options()`, `convert(overwrite, quality)`. Clean and copyable interface such as.

## 3. Coverage — 24 converters, several unique
`archive`, `calibre`, `cbz`, `drawio`, `email`, `ezdxf` (DXF/CAD), `ffmpeg`, `fonttools` (**sources**), `inkscape`, `libreoffice`, `mesh_render`, `ocrmypdf`, `pandas` (**tabulars**), `pdf2docx`, `pillow`, `pkcs7`, `pymupdf`, `pypandoc`, `pysubs2` (**subtitles**), `rename`, `tgs`, `trimesh`.

Covers niches that ConvertX does not touch: fonts, subtitles, email, tabular data via pandas and draw.io diagrams.

## 4. Limitations
- **Without GPU.** Zero coincidences of `cuda`/`nvenc`/`torch`.
- **Without MCP, without CLI, without watcher.** It's a web API with frontend.
- **One step**, just like everyone: `get_converter_for_conversion(input, output)` returns a converter or nothing.
- Small community (1.3k ⭐, 15 commits/30d): less validation in production than ConvertX or SnapOtter.

## 5. License — the decisive advantage
**MIT.** Copyright 2026 Chase Roohms. You can copy, modify, close and sell without obligation to publish anything **the only orchestrator of the set that allows all business scenarios**; the others are AGPL-3.0.

## 6. What to extract for FileX
1. **The record for reflection with `can_register()`** — the correct pattern, already written and tested, and under MIT.
2. **`ConverterInterface`** as a base contract.
3. **Niche adapters** (`fonttools`, `pysubs2`, `pandas`, `email`, `ezdxf`): work done and legally reusable.
4. **The converter/compressor/downloader separation**: compressing is not converting, and mixing them into dirty.
