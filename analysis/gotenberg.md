# Gotenberg — `gotenberg/gotenberg`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/gotenberg.md)

12.9k stars · **MIT** · Go · 38.4k lines

**Veredicto: is not a base, it is a candidate unit. Its modular architecture does deserve to be copied.**

HTTP API that converts PDF orchestrating binary into a container. `pkg/modules/` is a list of independent modules:
`api`, `chromium`, `exiftool`, `libreoffice`, `pdfcpu`, `pdfengines`, `pdftk`, `prometheus`, `qpdf`, `webhook`.

**Good:** each motor is an isolated module with its own life cycle; it includes `prometheus` (metrics) and `webhook` (asynchrony) as first class modules, not as added. It maintains **LibreOffice resident** instead of booting it on request — just the strategy that recommends cold-startup measurements `bench/results.md`.

**Recommended use in FileX:** instead of fighting with the LibreOffice installation on Windows, lifting Gotenberg on Docker and using it as an office engine to PDF. It’s MIT, so it doesn’t impose anything.

**Clone note:** failed with `--depth 1` by the limit of Windows routes (a test file in Swedish with a very long name) `git -c core.longpaths=true clone`.
