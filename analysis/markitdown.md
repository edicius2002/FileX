# MarkItDown — `microsoft/markitdown`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/markitdown.md)

174.7k stars · **MIT** · Python · 12.8k lines · 875 issues open

**Verdict: Adopt as a dependency for the fast route document to Markdown. It is not a universal converter, despite the stars.**

The most misunderstood and the most misunderstopen of the ecosystem: **just convert Markdown**, in one sense. It does not produce PDF, DOCX or images. 12.8k lines: it is a thin layer on other bookstores, not an engine.

**Without GPU** (0 files with CUDA): extracts text already in the file. For a scanned PDF it is not useful; there is a need for Surya, PaddleOCR or Tesseract.

Includes `packages/markitdown-mcp/`, **microsoft’s official MCP**, with one tool `convert_to_markdown(uri)` which returns the entire document as a string to the context of the model: the antipatron described in `00-mcp-patrones.md`.

**Paper on FileX:** quick and cheap route for embedded text documents (DOCX, PPTX, XLSX, HTML, PDF with text layer). Being MIT and lightweight, it integrates directly. For the rest, climb to Docling or Marker.

**Health:** 875 open issues is a lot. Microsoft maintains it, but the support debt is visible.
