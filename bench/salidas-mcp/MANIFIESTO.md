# MANIFIESTO — `bench/salidas-mcp/`

Report that consumes these outputs: **`bench/mcp-ergonomia.md`** (confirmed with
`grep -rl "salidas-mcp/" bench/*.md` — also appears quoted, in passing, in
`bench/mcp-refs-multimedia.md`, but the generator is `mcp-ergonomia.md`).

**Total on disk: 31 files, 1 188 193 B (~1,13 MB)** (`_pagina_densa.pdf` +
`grande_60p.pdf` + the harness + specs/outputs/flying `markitdown-mcp` and `docling-mcp`).

---

## 0. PENDING / NOT REPRODUCT FROM THIS ENTORY (WSL) — read before re-executing anything

Everything that follows demands **Windows Python with two specific venvs, active and with the installed MCP servers**:

- `D:\Work\research\FileX\.venv-ai\Scripts\docling-mcp-server.exe` (docling-mcp, inside the IA venv, installed with `--no-deps` to not touch `torch`/CUDA — see `CLAUDE.md` §2 and
  `bench/mcp-ergonomia.md` §1.2).
- `D:\Work\research\FileX\.venv-mcp-md\Scripts\markitdown-mcp.exe` (markitdown-mcp, comev own because `mcp~=1.8.0` and `mcp>=2.0.0` do not coexist — pitfall 14 of `CLAUDE.md`).
- `gswin64c` (Windows Ghostscript) to regenerate `grande_60p.pdf`.

None of the three exist as Linux binary in this *worktree* of WSL: the
`mcpServers` configured in `.mcp.json` (`docling`, `filex`, `markitdown`) **they don't connect here** — this same environment reports it as `ENOENT` on such routes `D:\…\Scripts\...exe`.
`mcp_probe.py` (the harness) yes is pure Python and would run in Linux, but **the measured subject are Windows servers**, so running it here would not reproduce anything — it would measure, if anything, the absence of the binary. **Declared, not invented**: there is no way to reproduce
`res_*.json` / `stderr_*.log` / `dl_*.md` / `md_*.md` without native Windows and the two venvs
`CLAUDE.md` §2. The exact order of each file is documented below for when executed on the Windows machine of the project.

---

## 1. Arnés (local copy, it is NOT yours to modify the original)

`CLAUDE.md` §1 marks `bench/salidas-mcp/mcp_probe.py` as **shared harness**: if you need a variant, you copy to another output directory instead of editing this. This directory **it's his canonical place** (not a copy), and also use other reports that raise MCP servers by stdio with specs JSON.

| File | sha256 | Bytes |
|---|---|---:|
| `mcp_probe.py` | `0ed18ddb3e51358a4341fd88f1faed8e00d9b32f6546732d698c66a52f9fe9c3` | 8 724 |

Signature of invocation (confirmed in `bench/mcp-ergonomia.md` §"Reproduce"):

```
<venv>/Scripts/python.exe bench/salidas-mcp/mcp_probe.py <spec.json> <res.json>
```

Launch the declared server `spec.json` (`command`/`args`/`env`/`cwd`), does
`initialize` + `tools/list`, executes each step `"pasos"` and writes the crude result (times, tokens, literal answer) in `res.json`; the `stderr` the server is redirected to the file that indicates `"stderr_log"` inside the spec itself.

---

## 2. Entries generated for the measurement

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `_pagina_densa.pdf` | `41122eb92ef4d7c6184f3f6d5879bfafbbd27c221eab7be91b0408ca00710b1` | 2 588 | **PENDING**: it's a PDF 1 page generated with **ReportLab** (`Producer: ReportLab PDF Library`, head of the file itself) the 19/08/2026. The report does not retain the generator script or describe its exact content beyond "dense page of text"; there is no exact order to reproduce it byte to byte. |
| `grande_60p.pdf` | `864854f133daee54bb107d16de8f37b85da4f380783a827490cc2e452b72f77` | 58 686 | `gswin64c -q -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -sOutputFile=grande_60p.pdf _pagina_densa.pdf _pagina_densa.pdf ...` (60 repetitions `_pagina_densa.pdf` as Ghostscript's positional arguments; `bench/mcp-ergonomia.md` §"Reproduce"). **Requires native Ghostscript Windows (`gswin64c`)**, not installed on this WSL. |

---

## 3. Specs (entry of harness, determinists)

| File | sha256 | Bytes |
|---|---|---:|
| `spec_docling.json` | `e6bc109192f6628180d2b914e1e78d0c63c75f8d946ec8a60d9a7053794604d` | 5 464 |
| `spec_docling_conv.json` | `680b5213c845206e80a1542d75d8210f15d955462720d6a1796953dfa57f3e2` | 657 |
| `spec_docling_frio.json` | `3ffdd7c5365fca3421424d45e2d8f43816695d4503827323fa79cda14e7ffb0` | 1 053 |
| `spec_docling_frio_ligero.json` | `5169d074756bd98c8bceab24a4e4213909dad55d91a8b99b34ca3831af1c39c` | 619 |
| `spec_markitdown.json` | `8ef8e6c99ebe5ff1a0368cd1d50100ac719c406e4682a448f4da5e5c744b8c2` | 3 868 |
| `spec_markitdown_frio.json` | `b7fe799dad4c4de3abc057bdc5093c7e621ecfacd0f64872798ae4affe105ea` | 806 |

## 4. Crude results, `stderr` and content dumping

`(*)` = requires the GPU lock (`gpu_acquire "mcp"` / `gpu_release`, `bench/lib/harness.sh`) because `docling-mcp` loads models on the RTX 3060.

| File | sha256 | Bytes | Reproduction command |
|---|---|---:|---|
| `res_docling.json` | `5c1147947de6bc5edc3f6b176f6c0c95571c587976c82bc6290e9053edd0eca` | 33 206 | `(*)` `.venv-ai/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_docling.json bench/salidas-mcp/res_docling.json` |
| `stderr_docling.log` | `4c456438e5381badab003c6b48184399f57ca0c3055abb1d3c0458866f18f0b` | 105 539 | idem (write it the docling-mcp server itself during that execution) |
| `dl_peq.md` | `ef720109c2d8d20a15b8055e485b636800b40bf1abc70e58df139e128f8a0ff` | 233 | idem — step `export_peq` of `spec_docling.json` (`document_key` of `peq_1_frio`) |
| `dl_grande.md` | `96875ff37957445c1e0b6af5dfe39f75ec117d2600beb35f927047887d8de50` | 410 290 | idem — export step of PDF 60 pages |
| `dl_grande_anclas.txt` | `06b16f3d7456572dbe001441144e62196759dad70735b32ad0ea3f6ca078412` | 7 769 | idem — step of cuts/ anchors on the same large document |
| `res_docling_conv.json` | `de1c6e7c8f87fb81099e3b0b76ba6b1ac5ff097f6b2119f47697be59382729d` | 3 346 | `.venv-ai/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_docling_conv.json bench/salidas-mcp/res_docling_conv.json` (trivial call `is_document_in_local_cache`, without GPU — so writes the spec itself) |
| `stderr_docling_conv.log` | `eb228f0563311cf5b5c0a4f62f65c0c3a5a59c65d0e0e214b57ad42045b1cc0` | 223 | idem |
| `res_dl_frio_1.json` | `b821d8b493f709a336d842b0843354527e6d6b08052c71bd76ec1278389988f` | 14 714 | `(*)` `.venv-ai/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_docling_frio.json bench/salidas-mcp/res_dl_frio_1.json` — **1.a 2 complete relaunch** process (mide cold start, §5 of `mcp-ergonomia.md`) |
| `res_dl_frio_2.json` | `98e2b5418554036efc733390ab550fd9f0d7f2a517412b34e2993c1cf0aca58` | 14 714 | `(*)` idem, **2.ª** repetition, same spec, different output file |
| `stderr_docling_frio.log` | `10ba9f9bdedb13019d42037a5e376359fead096ed9e3d3359d0abd57038b3bd` | 43 928 | the `stderr` remains the last of the two relaunches (the spec always fixes the same log route; it overwrites) |
| `res_dl_frioligero_1.json` | `276dffe86f718567604b57ef6c93d30dac4487095b95e22ebf61644415e67d5` | 13 302 | `.venv-ai/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_docling_frio_ligero.json bench/salidas-mcp/res_dl_frioligero_1.json` — variant "without conversion" (only `is_document_in_local_cache`), **1.a 3** repetitions to attach the cold start without paying the cost of converting |
| `res_dl_frioligero_2.json` | `abc10a78c6bcd71d4d8f71178d6d5fdc579f9c6163ae530c01a3a4b214a3b2c` | 13 302 | idem, **2.ª** |
| `res_dl_frioligero_3.json` | `f9bab1886757e8d31f21a8289dff790b59f8b41a67250ae486cd6904124a531` | 13 302 | idem, **3.ª** |
| `stderr_docling_frio_ligero.log` | `0efa376ad9a9294e2e17d12aa1dfda22d00a9b763d1a077e565690dd218ed45` | 375 | `stderr` of the last of the three (fixed road, overwritten) |
| `res_markitdown.json` | `de251ec671960daecc3d85bcef3cf675ed34a48f45537b13e7bcf4479a05821` | 12 369 | `.venv-mcp-md/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_markitdown.json bench/salidas-mcp/res_markitdown.json` |
| `stderr_markitdown.log` | `3b2cdf58bee28bac9ea3cb1fa8dd0d2c6bb748dbc0108994e8e0219eb57041c` | 1 242 | idem |
| `md_peq.md` | `7349ddc01325e64aca866b69216a1fde3f61c345da81ccc8ba89668106711e1` | 175 | idem — step `peq_1_frio` of `spec_markitdown.json` |
| `md_grande.md` | `3d19c63e57d9eead91e5f7a6f941fd55599267a0c290161ee2abdc801d608f9` | 409 859 | idem — step `grande_1` (PDF of 60 pages) |
| `res_md_frio_1.json` | `e3d08a10716e912694deeddf8f9feb8ea9bc66414c563ceb963a8a3eaec225e` | 2 386 | `.venv-mcp-md/Scripts/python.exe bench/salidas-mcp/mcp_probe.py bench/salidas-mcp/spec_markitdown_frio.json bench/salidas-mcp/res_md_frio_1.json` — **1.a 3** complete relaunch of the process |
| `res_md_frio_2.json` | `578fd7af428b5e44dfc62e41c2493a51f8ce1a9b9ed84617ce7929b92f78915` | 2 385 | idem, **2.ª** |
| `res_md_frio_3.json` | `67525c5fae9686d8cda8210d6aaf2b87ec2c0edb9c3e51261e9c289eb4c6ea5` | 2 386 | idem, **3.ª** |
| `stderr_md_frio.log` | `bd9be20326f42eba0861ebc8fcf41fdf0dd9a55674692458ebf92b2ff48f562` | 683 | `stderr` of the last of the three |

**About the repetitions (2 for docling-cold, 3 for docling-cold-light and for markitdown-cold):** `bench/mcp-ergonomia.md` §5.2 publishes pairs/trioos of figures per cell ("7 213 / 6 998 ms", "91 / 74 / 87 ms"), that is, **each table number comes out of relaunch the entire process from zero**, not repeating a call within the same process — cold startup can only be measured once for the life of the process. Hence the suffix `_N` in
the file names.

---

## 2b. Size verification

1 test harness + 2 inputs + 6 specs + 22 outputs/logs/volcated = **31 files**, which matches `find bench/salidas-mcp -maxdepth 1 -type f | wc -l` (excluding this one's own
`MANIFIESTO.md`). Two sample files from the table §4, not to repeat the mistake of the pitfall 48: `res_docling.json` (33 206 (b) and `md_grande.md` (409 859 B).
