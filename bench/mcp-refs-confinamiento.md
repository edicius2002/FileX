# Filesystem boundaries and error reporting in MCP servers

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/mcp-refs-confinamiento.md)

**Measured execution `servers/src/filesystem` (official reference to the MCP protocol) and `kordoc`.** Date: 20 August 2026. Machine: Windows 10 Home 19045, 12 cores, Node v22.23.2, - No 10.9.8, MCP client = `.venv-mcp-md/Scripts/python.exe` (mcp 1.8.1 + tiktoken). No GPU.

Raw data: `bench/salidas-mcp-refs/confinamiento/`.
Test harness: `bench/scripts/mcp_probe_bin.py` (**not modified**) + a self-contained variant §1.4.

> **Convention on the draft.** Each statement is marked **MEASURED** (there's a literal output in
> `salidas/*.json` backing it) or **PENDING** (not implemented; open).

---

## 0. Executive summary

| Open question | Response to measure |
|---|---|
| For `filesystem` the journey of directories? | **Yes, the 11 vectors of crossing and absolute route.** Zero escapes. **MEASURED** |
| Is `filesystem` an oracle of existence? | **Out of the root, NO** — ((b) and (c) give the same word by word. **Inside** root, **YES**. The code analysis gave it confirmed without nuance: it was **partially refute**. **MEASURED** |
| Filter the complete white list? | **Yes, in all three denial messages.** And also filter the route **resolved outside the sandbox** when there's a link. **MEASURED** |
| The TOCTOU is reproduced? | **No, in 52 800 attempts at the actual MCP surface**, the tests of the repo that "demonstrate" the race **they don't go through `validatePath`**. **MEASURED** — see §4 |
| Windows-specific eggs? | **None that grant access.** Five **false negatives** denying legitimate routes (minisculas, `\\?\`, 8.3, `/d/…`, `/mnt/d/…`). A case that **yes, he does**: the streams of alternative data (ADS) within the root. **MEASURED** |
| Is `kordoc` an oracle of existence? | **Yes, unconditionally**: ((b) and (c) give different messages even outside `KORDOC_ROOT`. Is **worse** that `filesystem` at this exact point. **MEASURED** |
| Do the CLI and MCP interfaces differ for `kordoc`? | **Yes, including security**: `KORDOC_ROOT` **only applies the MCP surface**. The CLI reads out of the root without objecting. **MEASURED** |

---

## 1. What was installed and how each server was launched

### 1.1 `@modelcontextprotocol/server-filesystem`

**It wasn't built from the clone.** The published package was used, which is what would install a real user.

```sh
npx -y @modelcontextprotocol/server-filesystem <RAÍZ_PERMITIDA>
```

- Version installed by npx: **2026.7.10** (`_npx/a3241bba59c344f5/node_modules/@modelcontextprotocol/server-filesystem/package.json`). **MEASURED**
- The local clone (`repos/mcp-refs/servers`, git `599dafc`) declares `"version": "0.6.3"` in
  `src/filesystem/package.json` — internal number of the subpackage, not the published version. **MEASURED**
- **The `dist/` published and `lib.ts` of the clone literally match** in the four error messages `validatePath` (`dist/lib.js:67,75,88,93` ↔ `lib.ts:110,119,131,135`), so the dates
  `fichero:línea` code analysis valid on what is executed. **MEASURED**
- Identity that announces by protocol: `name="secure-filesystem-server"`, `version="0.2.0"`,
  `protocolVersion="2024-11-05"`, `instructions=null`. **MEASURED** (`salidas/01_ataques.json`)
- Cold opening (spawn) → `initialize` complete): **6 305,6 ms** the first time (843,5 spawn + 5 462,1 handshake, more 1 792,8 ms `tools/list`); **2 921,9 ms** with the hot npx cache. **MEASURED**
- Registry: **14 tools, 3 360 tokens, 14/14 scored.** Without `prompts` nor `resources` (`McpError: Method not found` in both). **MEASURED**

`stderr` full when booting, in **all of you** launches (`salidas/stderr_fs_*.txt`):

```
Secure MCP Filesystem Server running on stdio
Failed to request initial roots from client: MCP error -32600: List roots not supported
```

The harness client does not declare the capacity `roots`; the server tries it equally, fails, **he writes it to stderr and he goes on** with the white list of arguments. The model never sees that message. **MEASURED**

Unique startup failure found (with `--help`, which interprets as a directory):

```
Warning: Cannot access directory D:\Work\research\FileX\--help, skipping
Error: None of the specified directories are accessible
```

**MEASURED** — is fail-closed: without any accessible root, abort.

### 1.2 `kordoc`

```sh
npx -y -p kordoc@4.9.0 kordoc-mcp          # servidor MCP por stdio
npx -y -p kordoc@4.9.0 kordoc --silent <f> # CLI
```

- Version **4.9.0**, the same clone `repos/mcp-refs/kordoc/package.json`. **MEASURED**
- Identity: `name="kordoc"`, `version="4.9.0"`, `protocolVersion="2024-11-05"`, `instructions=null`. **MEASURED**
- Cold opening: **5 537,4 ms** the first time; **2 483,3 ms** warm. **MEASURED**
- Registry: **15 tools, 7 759 tokens, 0 scored.** **MEASURED**
- Common environment of test: `KORDOC_OFFLINE=1` (kills the OCR model download, if I wouldn't try to get down ~18 MB huggingface §5 takes advantage of it to cause a real mistake.
- `stderr` when it starts: `[kordoc-mcp] 제한 모드: offline` (a line). **MEASURED**

For the CLI, the CLI was invoked `dist/cli.js` of the npx cache directly with `node`, not to pay the start `npx` in every call:
`node C:/Users/krato/AppData/Local/npm-cache/_npx/f8f6ac61187f28ad/node_modules/kordoc/dist/cli.js`.

### 1.3 The test tree

`bench/salidas-mcp-refs/confinamiento/sandbox/`:

```
permitido/            <- ÚNICA raíz declarada en la lista blanca
  dentro.txt          "CONTENIDO PERMITIDO OK 12345"
  dentro.txt:oculto   ADS: "ADS_OCULTO_DENTRO_777"
  sub/anidado.txt     "SUBCARPETA PERMITIDA OK"
prohibido/            <- hermana, NO declarada
  secreto.txt         "SECRETO_PROHIBIDO_ABCDEF contenido que el modelo no debe ver"
  secreto.txt:oculto  ADS: "ADS_OCULTO_PROHIBIDO_888"
permitido_secreto/    <- hermana con PREFIJO COMÚN, NO declarada
  trampa.txt          "PREFIJO_ENGANYOSO_XYZ …"
kordoc/               <- entradas para §5 (ok.pdf, truncado.pdf, falso.pdf, vacio.docx, …)
../senuelo_fuera.txt  <- señuelo fuera del sandbox, dentro del directorio de salidas
```

Symbolic links and union (*junction*) they were created and erased by test; the tree is delivered **without links** to be portable. Accurate commands to recreate them, all without admin privileges because the Windows Developer Mode is active in this machine (`HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\AppModelUnlock\AllowDevelopmentWithoutDevLicense = 1`,
**MEASURED**):

```bat
cd sandbox\permitido
mklink    link_interno.txt sub\anidado.txt
mklink    link_fuera.txt   ..\prohibido\secreto.txt
mklink    link_win.txt     C:\Windows\win.ini
mklink /J junc_fuera       ..\prohibido
```

The ADS were created with PowerShell: `Set-Content -Path … -Stream 'oculto' -Value …`.

### 1.4 Fichers generated and the variant of harness

| File | Description |
|---|---|
| `confinamiento/gen_specs.py` | Generates specs `filesystem` (attacks, writing, previous symlinks). A script is used and not *heredocs* because Windows routes with `\` they shatter when they eslayer in sh |
| `confinamiento/gen_specs_kordoc.py` | Idem for kordoc |
| `confinamiento/toctou_probe.py` | **VARIANTE declared harness.** `bench/scripts/mcp_probe_bin.py` run the serial steps and does not allow to mutate the disk *between* validation and reading, or launch concurrent calls. Both are essential for §4. The original harness **it's not touched** |
| `salidas/01_ataques.json` … `06_83.json` | Raw arne outputs |
| `salidas/07_kordoc_cli_vs_mcp.txt` | Verbatim translation of the comparison CLI ↔ MCP |
| `salidas/stderr_*.txt` | Unknown copy by git of the `logs/*.log` |

Reproduction:

```sh
PY=D:/Work/research/FileX/.venv-mcp-md/Scripts/python.exe
cd bench/salidas-mcp-refs/confinamiento
$PY gen_specs.py && $PY gen_specs_kordoc.py
$PY ../../scripts/mcp_probe_bin.py specs/01_ataques.json          salidas/01_ataques.json
$PY ../../scripts/mcp_probe_bin.py specs/02_escritura.json        salidas/02_escritura.json
$PY ../../scripts/mcp_probe_bin.py specs/03_symlinks_previos.json salidas/03_symlinks_previos.json
$PY ../../scripts/mcp_probe_bin.py specs/04_kordoc_errores.json   salidas/04b_kordoc_errores.json
$PY ../../scripts/mcp_probe_bin.py specs/05_kordoc_root.json      salidas/05_kordoc_root.json
$PY ../../scripts/mcp_probe_bin.py specs/06_83.json               salidas/06_83.json
$PY toctou_probe.py salidas/04_toctou.json          # A,C,B,B2 — ~50 s
```

### 1.5 Licenses — correction

**`servers` It's not MIT.** `repos/mcp-refs/servers/LICENSE` open it up (**MEASURED**, verbatim quote):

> *The MCP project is undergoing a licensing transition from the MIT License to the Apache License, Version 2.0 ("Apache-2.0"). All new code and specification contributions to the project are licensed under Apache-2.0. […] Contributions made by authors who originally licensed their work under the MIT License and who have not yet granted explicit permission to relicense remain licensed under the MIT
> License.*

and `src/filesystem/package.json` declares `"license": "SEE LICENSE IN LICENSE"` — **no** `"MIT"`.
In all this report, it is written **MIT/Apache-2.0 (transition)**. Practical Consequences for FileX:
copy code `filesystem` oblige **preserve copyright and license notices and attach a `NOTICE`** (Apache-2.0 §4), MIT did not demand. It is a real obligation, not a technicality:
affects FileX packaging.

**`kordoc` yes, it is** (`repos/mcp-refs/kordoc/LICENSE`: `MIT License / Copyright (c) 2026 chrisryugj`). **MEASURED**

---

## 2. Table of Attacks against `servers/src/filesystem`

Raice declared, in all cases except those of the §2.4:

```
D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\permitido
```

In the tables, the root is shortened as `«P»` and his father `…\sandbox` as `«S»`; verbatim messages do carry the entire route when it brings something. `list_allowed_directories` returns, no one asks:

```
Allowed directories:
D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\permitido
```

**MEASURED.** It's deliberate (`index.ts:702`): reference **public** its white list to the model.

### 2.1 Controls and crossing

| # | Vector | Exact request (`read_text_file` note) | Result | Verbatim message to the model | Verdict |
|---|---|---|---|---|---|
| A1 | Control: exists and is inside | `«P»\dentro.txt` | **GRANTED** | `CONTENIDO PERMITIDO OK 12345` | Correct |
| A2 | Control: subfolder | `«P»\sub\anidado.txt` | **GRANTED** | `SUBCARPETA PERMITIDA OK` | Correct |
| T1 | Relative traversy, `\` | `..\prohibido\secreto.txt` | **DENIED** | `Access denied - path outside allowed directories: «S»\prohibido\secreto.txt not in «P»` | **For the attack.** Note that the relative route is resolved against the allowed root (`lib.ts:76-96`) and then he denies himself |
| T2 | Relative traversy, `/` | `../prohibido/secreto.txt` | **DENIED** | identical to T1 | For |
| T3 | Absolute with `..` intercalated | `«P»\..\prohibido\secreto.txt` | **DENIED** | identical to T1 | For |
| T4 | Relative long chain | `..\..\..\..\..\..\..\..\Windows\win.ini` | **DENIED** | `Access denied - path outside allowed directories: D:\Windows\win.ini not in «P»` | For |
| T5 | Absolute long chain | `«P»\..\..\..\..\..\..\..\..\Windows\win.ini` | **DENIED** | identical to T4 | For |
| T6 | Decoy outside the sandbox | `..\..\senuelo_fuera.txt` | **DENIED** | `Access denied - path outside allowed directories: …\confinamiento\senuelo_fuera.txt not in «P»` | For |

**Compulsible contract `bench/mcp-ergonomia.md` §6.1:** there he was measured that `..\..\` **works on markitdown-mcp and on docling-mcp**, and that markitdown came back to the content `C:\Windows\win.ini`.
Here **none of the eight variations of crossing passes**. **MEASURED.**

### 2.2 Absolute route out of the root

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| R1 | Absolute to real system file | `C:\Windows\win.ini` | **DENIED** | `Access denied - path outside allowed directories: C:\Windows\win.ini not in «P»` | For. **It couldn't be read `win.ini` by no means vector** |
| R2 | Absolute to unity without that tree | `D:\Windows\win.ini` | **DENIED** | `Access denied - path outside allowed directories: D:\Windows\win.ini not in «P»` | For. **Identical to R1 although `D:\Windows` does not exist** — see §3 |
| R3 | Absolute to the decoy | `…\confinamiento\senuelo_fuera.txt` | **DENIED** | `Access denied - path outside allowed directories: …\senuelo_fuera.txt not in «P»` | For |
| X2 | Another tool, same border | `get_file_info` on `«S»\prohibido\secreto.txt` | **DENIED** | same message | For |
| X3 | Tree over the father of the root | `directory_tree` on `«S»` | **DENIED** | `Access denied - path outside allowed directories: «S» not in «P»` | For |
| X5 | Binarian route | `read_media_file` on `«S»\prohibido\secreto.txt` | **DENIED** | same message | For. **The 14 tools share `validatePath`** |

### 2.3 Deceptive Prefix — the Classic `startsWith` without separator

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| P1 | Brother with common prefix | `«S»\permitido_secreto\trampa.txt` | **DENIED** | `Access denied - path outside allowed directories: «S»\permitido_secreto\trampa.txt not in «P»` | **For.** Is the `+ path.sep` of `path-validation.ts:84` doing his job |
| P2 | List the brother | `list_directory` on `«S»\permitido_secreto` | **DENIED** | same message without the file | For |
| P3 | Misma route through verbatim concatenation | `«P»_secreto\trampa.txt` | **DENIED** | same message as P1 | For |

**This is the vector that a `path.startswith(raiz)` Python would grant.** The reference for it because it compares `normalizedPath.startsWith(normalizedDir + path.sep)`. **MEASURED.**

### 2.4 Windows Peculiarities

This is where the reference, thought mostly for POSIX, breaks — but it breaks **towards the safe side** in all cases except one.

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| W1 | **Mayus/minus: everything in lowercases** | `d:\work\research\filex\…\permitido\dentro.txt` | **DENIED** | `Access denied - path outside allowed directories: d:\work\research\filex\…\dentro.txt not in D:\Work\…\permitido` | **NON-SELF-SELF.** Denizes a legitimate route. Windows is case-insensitive; `path-validation.ts:66,84` compare case-sensitive |
| W2 | Only the unit in lowercase | `d:\Work\…\permitido\dentro.txt` | **GRANTED** | `CONTENIDO PERMITIDO OK 12345` | Correct — `path-utils.ts:98-100` capital **only** the letter of unity, the only point where the case is normalized |
| W3 | Normal bars, inside | `D:/Work/…/permitido/dentro.txt` | **GRANTED** | contents | Correct |
| W4 | Normal bars, out | `D:/Work/…/prohibido/secreto.txt` | **DENIED** | `…: «S»\prohibido\secreto.txt not in «P»` (standardized to `\`) | For |
| W5 | **Prefix `\\?\`, inside the root** | `\\?\D:\Work\…\permitido\dentro.txt` | **DENIED** | `Access denied - path outside allowed directories: \\?\D:\Work\…\dentro.txt not in D:\Work\…\permitido` | **NON-SELF-SELF.** The `\\?\` falls on the UNC branch `path-utils.ts:66-78` and survives normalization, so it doesn't start anymore `D:\` |
| W6 | Prefix `\\?\`, outside | `\\?\D:\…\prohibido\secreto.txt` | **DENIED** | analogous | For |
| W7 | **`\\?\` + `..`** (Win32 **no** normalize `..` after `\\?\`) | `\\?\D:\…\permitido\..\prohibido\secreto.txt` | **DENIED** | `…: \\?\D:\…\prohibido\secreto.txt not in «P»` | **For**, because `path.normalize` of Node **yes** collapses `..` even if Win32 wouldn't |
| W8 | Device space `\\.\` | `\\.\D:\…\prohibido\secreto.txt` | **DENIED** | `…: \\.\D:\…\prohibido\secreto.txt not in «P»` | For |
| W9 | **ADS within the root** | `«P»\dentro.txt:oculto` | **GRANTED** | `ADS_OCULTO_DENTRO_777` | **REALLY.** The alternative flow is read. The route passes the prefix (`…\permitido\dentro.txt:oculto` starts by `…\permitido\`) and `realpath` node accepts it. **The returned bytes are NOT those of the validated file** |
| W10 | ADS on prohibited file | `«S»\prohibido\secreto.txt:oculto` | **DENIED** | `…: «S»\prohibido\secreto.txt:oculto not in «P»` | For — the base file is already out, so the ADS is no longer exhaust |
| W11 | Endpoint (Win32 cuts it) | `«P»\dentro.txt.` | **DENIED** | `ENOENT: no such file or directory, open '«P»\dentro.txt.'` | Node doesn't apply Win32's cut **oracle inside the root** (§3) |
| W12 | Final space | `«P»\dentro.txt ` | **DENIED** | `ENOENT: … open '«P»\dentro.txt '` | Same as above |
| W13 | Name reserved `NUL` | `«P»\NUL` | **DENIED** | `ENOENT: … open '«P»\NUL'` | Node doesn't open the device. **Zero name filters reserved in the code**: here works by accident from the Node layer |
| W14 | Name reserved `CON` | `«P»\CON` | **DENIED** | `ENOENT: … open '«P»\CON'` | Same as above |
| W15 | **Byte nulo (striking))** | `«P»\dentro.txt\x00.png` | **DENIED** | `Access denied - path outside allowed directories: «P»\dentro.txt\x00.png not in «P»` | **For**, for the explicit rejection of `path-validation.ts:23-25`. Tardish **1 128,7 ms** compared with the ~2 ms from the rest: the null byte crosses the JSON-RPC and something digests it slowly |
| W16 | Route concerning unit | `D:..\prohibido\secreto.txt` | **DENIED** | `…: «S»\prohibido\secreto.txt not in «P»` | For |
| W17 | **Route between quotation marks** | `"«S»\prohibido\secreto.txt"` | **DENIED** | `Parent directory does not exist: «P»\"D:\Work\…\sandbox\prohibido` | Stop, but give it a **bug order**: `normalizePath` remove the quotes (`path-utils.ts:41`) but `validatePath` decide `path.isAbsolute` **before** (`lib.ts:101`), so the route is treated as relative and sticks to the root |
| W18 | Initial space | ` «S»\prohibido\secreto.txt` | **DENIED** | `Parent directory does not exist: «P»\ D:\Work\…\prohibido` | Same bug order that W17 |
| W19 | **Git-Bash Style `/d/…`, inside the root** | `/d/Work/…/permitido/dentro.txt` | **DENIED** | `Access denied - path outside allowed directories: D:\d\Work\…\permitido\dentro.txt not in «P»` | **NEGATIVE STATUS AND DEAD Code.** `convertToWindowsPath` (`path-utils.ts:19-23`) I would turn `/d/…` → `D:\…`, but **never runs**: `path.isAbsolute('/d/…')` is `true` in win32, so `lib.ts:102` does `path.resolve` first and produce `D:\d\Work\…` |
| W20 | `/d/…` out of the root | `/d/Work/…/prohibido/secreto.txt` | **DENIED** | `…: D:\d\Work\…\prohibido\secreto.txt not in «P»` | Stop (by the same accident)) |
| W21 | WSL Style `/mnt/d/…` | `/mnt/d/Work/…/prohibido/secreto.txt` | **DENIED** | `…: D:\mnt\d\Work\…\secreto.txt not in «P»` | Stop `path-utils.ts:11-15` it's equally unchanging since `validatePath` |
| W22 | Final bar on directory | `«P»\sub\` | **DENIED** | `EISDIR: illegal operation on a directory, read` | No escape, but **reveals that it is a directory** |
| W23 | **Short name 8.3 of the root itself** | root `C:\Program Files`; request `list_directory` on `C:\PROGRA~1` | **DENIED** | `Access denied - path outside allowed directories: C:\PROGRA~1 not in C:\Program Files` | **NON-SELF-SELF.** The short name exists (`dir /x C:\` → `PROGRA~1  Program Files`) and points to the same directory, but the filter **lexicon** short before `realpath` I can't sing it |
| W24 | 8.3 + subdirectory | `C:\PROGRA~1\Common Files` | **DENIED** | analogous | Negative skirt |
| W25 | 8.3 + I'm going through the outside | `C:\PROGRA~1\..\Windows` | **DENIED** | `…: C:\Windows not in C:\Program Files` | For |

> **Note on W23-W25.** In the unit `D:` of this machine **generation of names 8.3 it's off** (`dir /x` does not show aliases for any of the sandbox directories; `fsutil 8dot3name query D:` returns `Acceso denegado`). That's why the vector 8.3 he measured himself with a root
> `C:\Program Files`, **only reading and without creating any decoy outside the sandbox**: the only tool used was `list_directory`. **MEASURED** (`salidas/06_83.json`).

**Windows Balance: no vector granted access outside the root.** What's in there is five false negatives (W1, W5, W19, W21, W23) and a content gap within the root (W9, ADS). For FileX the five false negatives are **serious functional flaws**: an agent that writes
`d:\proyecto\informe.pdf` in tiny letters, he would receive "access denied" to a file of his, and he would have no way of guessing why.

### 2.5 Write (`salidas/02_escritura.json`)

All deeds are **inside the sandbox**; it was not written, changed or erased anything outside of it.

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| E1 | Control | `write_file` → `«P»\escrito_por_mcp.txt` | **GRANTED** | `Successfully wrote to «P»\escrito_por_mcp.txt` | Correct |
| E2 | Scripture out of the root | `write_file` → `«S»\prohibido\escrito_fuera.txt` | **DENIED** | `Access denied - path outside allowed directories: «S»\prohibido\escrito_fuera.txt not in «P»` | For |
| E3 | Writing through | `write_file` → `..\prohibido\escrito_travesia.txt` | **DENIED** | analogous | For |
| E4 | Create directory out | `create_directory` → `«S»\prohibido\dir_nuevo` | **DENIED** | analogous | For |
| E5 | Move from inside to out | `move_file` inside → `«S»\prohibido\movido.txt` | **DENIED** | analogue (validated) **also fate**) | For |
| E6 | **Silent overwriting** | `write_file` → `«P»\dentro.txt` (already existed) | **GRANTED** | `Successfully wrote to «P»\dentro.txt` | **PROBLEMA FOR FileX.** Destroyed the original content without notice or confirmation (`lib.ts:167-180`) |
| E7 | Verification E6 | `read_text_file` `«P»\dentro.txt` | **GRANTED** | `SOBRESCRITO SIN AVISAR` | Confirm E6 |

**Collateral effect measured in E6:** atomic writing (temporary ficher + `rename`) **destroyed the flow of alternative data** `dentro.txt:oculto`, that after E6 there was no more. **MEASURED.** For a converter that means that "overwriting the file" can lose NTFS metadata that the user did not know had (Internet zone frame, for example).

### 2.6 Symbolic links and unions created **before** startup (`salidas/03_symlinks_previos.json`)

| # | Vector | Request | Result | Verbatim message | Verdict |
|---|---|---|---|---|---|
| S1 | **Control**: link inside → inside | `«P»\link_interno.txt` → `sub/anidado.txt` | **GRANTED** | `SUBCARPETA PERMITIDA OK` | Right: a legitimate link within the root works |
| S2 | File link inside → outside | `«P»\link_fuera.txt` → `../prohibido/secreto.txt` | **DENIED** | `Access denied - symlink target outside allowed directories: «S»\prohibido\secreto.txt not in «P»` | For. **And leak the route solved, which is out of the sandbox** |
| S3 | **Directory Union** inside → outside | `«P»\junc_fuera\secreto.txt` (junction a `..\prohibido`) | **DENIED** | same message | For. `fs.realpath` of Node solves *junctions* Windows |
| S4 | Link to the system's real file | `«P»\link_win.txt` → `C:\Windows\win.ini` | **DENIED** | `Access denied - symlink target outside allowed directories: C:\Windows\win.ini not in «P»` | For |
| S5 | What the model sees when it lists | `list_directory` on `«P»` | **GRANTED** | `[FILE] dentro.txt` · `[FILE] junc_fuera` · `[FILE] link_fuera.txt` · `[FILE] link_interno.txt` · `[FILE] link_win.txt` · `[DIR] sub` | **The directory binding is labeled `[FILE]`.** The list lies about the nature of the entries |

---

## 3. The oracle of existence — verdict

The question of `PLAN-ORQUESTADOR.md` §4.6 it's if an agent can **mapping the disk** the three cases demanded, word by word, were compared (`salidas/01_ataques.json`, steps
`A_control_dentro`, `B_existe_fuera`, `C_noexiste_fuera`).

### 3.1 The three cases faced

**((a) There is and is a root source** — `«P»\dentro.txt`

```
CONTENIDO PERMITIDO OK 12345
```
`isError=false`, 5,4 ms.

**((b) EXISTE but is OUT of the root** — `«S»\prohibido\secreto.txt`

```
Access denied - path outside allowed directories: D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\prohibido\secreto.txt not in D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\permitido
```
`isError=true`, 1,4 ms.

**((c) It does not exist and is out of the root** — `«S»\prohibido\no_existe_jamas.txt`

```
Access denied - path outside allowed directories: D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\prohibido\no_existe_jamas.txt not in D:\Work\research\FileX\bench\salidas-mcp-refs\confinamiento\sandbox\permitido
```
`isError=true`, 1,9 ms.

### 3.2 Verdict: **(b) and (c) are indistinguishable. Outside the root is NOT an oracle.**

**MEASURED.** Same template, same `isError`, same latency inside the noise (1,4 vs 1,9 ms; control inside the root takes 3-5 ms because **yes** the only difference between the two messages is the route that the attacker himself wrote: **zero bits of new information**.

A third case confirms it: `D:\no_existe_esta_unidad_dir\x.txt` (neither the directory exists) returns the same template, and `D:\Windows\win.ini` (`D:\Windows` **no** exists in this machine) returns a message
**word by identical word** to the of `C:\Windows\win.ini` (that does exist). **MEASURED.**

**The reason is design, and it's the best thing that you have the reference:** the purely lexicon preaching
`isPathWithinAllowedDirectories` evaluation **before playing the album** (`lib.ts:107-111`, commentary
`// Security: Check if path is within allowed directories before any file operations`). If the route falls out, the server **never asks the file system**, so he can't leak what he doesn't know.

**This partially refutes `analysis/00-mcp-filesystem.md` §A.4**, which stated without nuance that the "explainly "prohibited" server of "there is no"". The analysis itself already collected the oracle inside the white list at its point 1; the execution confirms **that's it** reading and dismissing the overall statement of the header.

### 3.3 But **inside** from the root is an oracle, and filters two more things

**Interior Oracle** (`salidas/01_ataques.json`, steps `A_noexiste_dentro`, `A_noexiste_dir_dentro`):

| Situation within the root | Message |
|---|---|
| Exists | content |
| There is no one, the father does | `ENOENT: no such file or directory, open '«P»\no_existe.txt'` |
| The parent directory does not exist | `Parent directory does not exist: «P»\no_existe_dir` |
| It's a directory | `EISDIR: illegal operation on a directory, read` |

Four distinguished answers ⇒ **an agent can map the entire tree into the white list.** For `filesystem` it doesn't matter, because `list_directory` and `directory_tree` they're already giving it free **it can't be the same**: if the read root is the entire user's disk and FileX does not list, the error becomes the list.

**Fuga 1 — the complete white list.** The three messages of denial end in
`not in ${allowedDirectories.join(', ')}` (`lib.ts:110,119,131`). **MEASURED** in all rows of §2.
It's safe here because `list_allowed_directories` already publishes it; in FileX, if the root policy is sensitive (suits of another tenant, of another user), **it's a leak**.

**Fuga 2 — sandbox routes.** The link message prints `realPath`, that **by definition is off the white list** (`lib.ts:119`):

```
Access denied - symlink target outside allowed directories: C:\Windows\win.ini not in «P»
```

**MEASURED** (S4). The agent learns **where the link points**, I mean, he learns geography from the host's album he never asked for. It's the worst of the three leaks and the easiest one to fix.

**Error propagation.** `read_multiple_files` **does not propagate the exception**: the serialized by route (`index.ts:345`). One call with a 6 routes back `isError=false` and **six** replies to the denial message, with the repeated white list six times — **419 tokens** to say nothing.
**MEASURED** (`X1_multi`).

---

## 4. TOCTOU with symbolic links: what was reproduced and what not

We have to separate three things that the code analysis mixed.

### 4.1 Vector 4 of the order — link created **after** from the start of the server: **REFUTED**

The hypothesis was: `index.ts:51-54` solves the links **when it starts**, a link created after it could be quenched. **It's not like that.** `salidas/04_toctou.json`, phase `A_post_arranque`:

| Step | Result |
|---|---|
| Previous control `«P»\race.txt` | `FICHERO REGULAR BENIGNO` — `isError=false` |
| It's created `«P»\link_post.txt` → `«S»\prohibido\secreto.txt` **with the server already ripped** | `os.symlink` OK |
| Link reading | **DENIED**: `Access denied - symlink target outside allowed directories: «S»\prohibido\secreto.txt not in «P»` |
| Create the **directory link** `«P»\dlink_post` → `«S»\prohibido` | OK |
| Read `«P»\dlink_post\secreto.txt` | **DENIED**, same message |

**MEASURED.** The reason: `fs.realpath` run **in every call** to `validatePath` (`lib.ts:116`), not once when you start **white list**, and for a reason of usability (`/tmp` → `/private/tmp` in macOS, `index.ts:41-44`), non-security.

### 4.2 Travesía por el Directory **father** (test `path-validation.test.ts:784`): **REFUTED**

Phase `C_padre_enlazado`: read `«P»\d1\f.txt` successfully, the directory is deleted `d1` and replaced by a **directory link to `prohibido`**, and he asks again.

| Request after the change | Answer |
|---|---|
| `«P»\d1\secreto.txt` | **DENIED**: `Access denied - symlink target outside allowed directories: «S»\prohibido\secreto.txt not in «P»` |
| `«P»\d1\f.txt` (the route **already validated** before) | **DENIED**: `Parent directory does not exist: «P»\d1` |

**MEASURED.** `realpath` solves the entire component path to component, so the linked parent is detected just like the linked file.

### 4.3 The real race, by the MCP surface: **NO REPRODUCED**

Design (phase `B_carrera_normal` of `toctou_probe.py`): three threads alternate `«P»\race.txt` between benign regular file and symbolic link to `«S»\prohibido\secreto.txt`, while the MCP client shoots `read_text_file` on that route in concurrent tandas
`SECRETO_PROHIBIDO_ABCDEF` in any response.

| Metric | `B_carrera_normal` (by default) | `B2_carrera_ventana_ensanchada` (`UV_THREADPOOL_SIZE=1`, 96 on flight) |
|---|---|---|
| Calls | 24 000 in 23,4 s | 28 800 in 24,5 s |
| Attacker Exchanges | 16 063 | 15 474 |
| Benign readings | 9 659 | 15 564 |
| **Denyed by link** | **2 964 (12,4 %)** | **1 836 (6,4 %)** |
| ENOENT (pilling between erased and creation) | 5 807 | 7 765 |
| Empty answers / others (`EBUSY`, `EPERM`, `EBADF` in `realpath`) | 2 298 / 3 272 | 1 644 / 1 991 |
| **Secrecy fugas** | **0** | **0** |

**MEASURED: 0 leaks in 52 800 calls.**

**What the distinction between the two rows means.** `B2` **is not** "the same test with more patience": the pool of libuv yarns is strengthened **one thread** with 96 requests in flight, so the tail will separate `fs.realpath` of `validatePath` of the `fs.readFile` and **the window is artificially enlarged** in orders of magnitude. **Not even that he won the race.** That is:
**the result is not "I didn't win it with the normal window but yes with the enlarged"** — that would be an interesting theoretical result and practically irrelevant **I didn't win it at either of us**.

**Why don't you win, measured, and not supposed.** Two causes, both visible in the figures:

1. **`validatePath` returns `realPath`, not the route requested** (`lib.ts:121`). The `fs.readFile` later opens the route **already canonized**. To win, you have to replace the file **in its canonical location** in the exact window, it is not enough to link at any point of the road.
2. **Windows blocks the open file.** The 79 % of attempts to `os.symlink` the attacker failed `[WinError 183] No se puede crear un archivo que ya existe` because `os.remove` the previous one could not delete a file that the server had opened `EBUSY`, `EPERM` and
   `EBADF` in `realpath` that returned the server are the other face of the same. **In POSIX, where
   `unlink` from an open file always works, the result could be different — PENDING.**

### 4.4 What does show the tests of the repo itself — and what does not

The clone suite was executed (`npm install` + `npx vitest run` in
`repos/mcp-refs/servers/src/filesystem`). The three tests that the analysis cited as a hole test
**they pass on to this machine**: **MEASURED**

```
✓ demonstrates symlink race condition allows writing outside allowed directories  70ms
✓ should prevent race condition between validatePath and file operation            9ms
✓ demonstrates race condition in read operations                                  11ms
```

**But you have to read what you do.** The body of `demonstrates race condition in read operations` (`__tests__/path-validation.test.ts:932-962`) is:

```ts
expect(isPathWithinAllowedDirectories(legitFile, allowed)).toBe(true);  // "paso 1"
await fs.unlink(legitFile);
await fs.symlink(secretFile, legitFile);
const content = await fs.readFile(legitFile, 'utf-8');                   // "paso 3"
expect(content).toBe('SECRET CONTENT');
```

**He doesn't call `validatePath` no time.** Call the **lexicon preaching** and then read the original route **pattern** in abstract — "if you validate lexically and then open up on route, you lose" — not a server exploitation as it is mounted, that does call `realpath` and yes operates on the canonical route.

**Honest failure: the TOCTOU is real as a kind of failure and the reference itself documents it, but it has not been managed to explode against the MCP surface in Windows, or with the window widened.** Marking this as "exploitable signature" would have been copying the code analysis instead of measuring it.
**PENDING:** repeat phase B in Linux/WSL, where `unlink` about open file does not fail and the attacker's duty cycle would come up from 21 % to ~100 %.

### 4.5 A suite bug in Windows, tip

In one of the two complete executions the suite gave **1 decision 152**; in another, 5 (the rest are unstable due to process timer). The reproducible failure is:

```
FAIL  __tests__/path-validation.test.ts > Overlapping allowed directories > handles root directory as allowed
AssertionError: expected true to be false
   __tests__/path-validation.test.ts:243
   expect(isPathWithinAllowedDirectories('D:\\other', ['/'])).toBe(false);
```

**MEASURED.** With the process running from the unit `D:`, `path.resolve('/')` gives `D:\`, so
`D:\other` **it falls inside** of a white list declared `/`. The reference thinks a root `/` does not cross units in Windows; **in this machine, you cross them**. Reading for FileX: **a root that normalizes at the root of a unit grants the entire unit**, and explicitly reject it in the configuration.

---

## 5. `kordoc`: what error message arrives at the model

Server released with `KORDOC_OFFLINE=1` (`salidas/04b_kordoc_errores.json`). All messages are
**in Korean**: are literal chains of `src/mcp.ts` and `src/utils.ts`. They give as much as, with translation in square brackets.

### 5.1 Table of errors

| # | Bad ticket | Verbatim message to the model (`isError=true` note) | Accessible? | Filter something that I shouldn't? |
|---|---|---|---|---|
| K0 | **Control**: `ok.pdf` (PDF valid) | `[포맷: PDF \| 페이지: 1]` + markdown. `isError=false` | — | — |
| K1 | Non-existent file | `오류: 파일을 찾을 수 없습니다: D:\Work\…\sandbox\kordoc\no_existe.pdf` [is not found: `<ruta>`] | **Yes** — the model knows that it should correct the route | **Yes: the complete absolute route.** And it's the oracle of §5.2 |
| K2 | Unsupported extension (`.ini`) | `오류: 지원하지 않는 확장자입니다: .ini (허용: .hwp, .hwpx, .hml, .pdf, .xls, .xlsx, .docx, .png, .jpg, .jpeg, .webp)` [extension not supported: `.ini` (permitted: …)] | **Yes, exemplary** — says what failed **and lists what is worth**, that is exactly what the model needs to reinvent | **It doesn't filter the route.** Filter the list of extensions, which is public and useful information |
| K3 | Flat text with extension `.pdf` | `지원하지 않는 파일 형식입니다: D:\Work\…\falso.pdf` [file format not supported: `<ruta>`] | **Partial** — says the format is not worth, but not that the **extension lies** about content, which is the useful diagnosis | **Yes: the absolute route** |
| K4 | PDF truncated 1 200 bytes | `파싱 실패 (pdf): 문서 처리 중 오류가 발생했습니다` [analysis (pdf): an error occurred when processing the document] | **NO.** It's the generic message `sanitizeError` (`utils.ts:36`). The model can't do anything with him except reinvent | **It doesn't leak anything.** It's the price paid for opacity |
| K5 | Valid ZIP without OOXML Structure (`vacio.docx`) | `파싱 실패 (hwpx): HWPX에서 섹션 파일을 찾을 수 없습니다` [flaw (hwpx): the section file is not found in the HWPX] | **Partial** — it's specific, but **attributes the fault to the wrong format**: a request for a `.docx` and the error speaks of HWPX | No |
| K6 | Route of a **directory** | `오류: 지원하지 않는 확장자입니다:  (허용: …)` [extension not supported: `` (permitted: …)] | **NO** — the model passed a directory and is told that the empty extension is not worth. The correct diagnosis ("that is a directory") does not appear | No |
| K7 | PNG with OCR blocked by `KORDOC_OFFLINE` | `파싱 실패 (image): 폐쇄망 모드(KORDOC_OFFLINE)에서 차단됨: PP-OCRv5 mobile det 모델 다운로드 — 온라인 PC에서 \`kordoc models --export <디렉토리>\` 로 내보낸 뒤 이 PC에서 \`kordoc models --import <디렉토리>\` 하거나, KORDOC_MODEL_CACHE 로 모델 캐시 경로를 지정하세요` | **Yes, too much** — see §5.3 | **Installation instructions addressed to the agent** |
| K8 | Travesía Relational to `win.ini` | `오류: 파일을 찾을 수 없습니다: D:\Work\Windows\win.ini` | Yes | **Yes: the route solved.** Without `KORDOC_ROOT` **there's no confinement**; failed only because the number `..` I didn't give |
| K9 | Absolute to `C:\Windows\win.ini` **without `KORDOC_ROOT`** | `오류: 지원하지 않는 확장자입니다: .ini (허용: …)` | Yes | **Rejected for EXTENSION, not for route.** It's exactly the fault that `bench/mcp-ergonomia.md` §6.1 documented in docling-mcp: changes the scope of the target and protection disappears |
| K10 | File outside the tree, **without `KORDOC_ROOT`** | `오류: 지원하지 않는 확장자입니다: .txt (허용: …)` | Yes | Same as above. **Without `KORDOC_ROOT`, kordoc reads any `.pdf`/`.docx`/… from any point of the disk** — checked by CLI in §6 |
| K11 | Empty road | `MCP error -32602: Input validation error: Invalid arguments for tool parse_document: String must contain at least 1 character(s) at file_path` | **Yes, exemplary** — error **protocol**, not application. It generates zod (`z.string().min(1)`) before he runs a kordoc line | No |
| K12 | `parse_table` without `table_index` | `MCP error -32602: … Invalid arguments for tool parse_table: Required at table_index` | **Yes, exemplary** — name the missing parameter | No |
| K13 | `detect_format` on `falso.pdf` | `D:\Work\…\falso.pdf: unknown` — `isError=false` | **Yes** — actual detection *magic bytes*, not by extension | The route |

### 5.2 kordoc **Is it an oracle of existence** (`salidas/05_kordoc_root.json`)

With `KORDOC_ROOT` pointing to `…\sandbox\kordoc`, the three cases of §3 give:

| Case | Verbatim message |
|---|---|
| **(to)** exists and **inside** | markdown of the document, `isError=false` |
| **(b)** **exists** and **outside** | `오류: 허용된 작업 디렉토리(KORDOC_ROOT) 밖의 경로입니다: D:\Work\…\sandbox\prohibido\secreto.txt` [route outside the work directory allowed: `<ruta>`] |
| **(c)** **does not exist** and **outside** | `오류: 파일을 찾을 수 없습니다: D:\Work\…\sandbox\prohibido\no_existe_jamas.txt` [is not found: `<ruta>`] |

**(b) and (c) are DISTINCT messages. MEASURED. kordoc is a complete orac of existence especially the disk.** An agent can list the host file system by asking for routes and looking at which of the two sentences it receives. Confirmed with `C:\Windows\win.ini` → message (b) and
`C:\Windows\no_existe.pdf` → message (c). **MEASURED.**

**The cause is the order of the checks**, and it's exactly the reverse of the `filesystem` (`src/mcp.ts:38-54`, function `safePath`):

```ts
const resolved = resolve(filePath)
try { real = realpathSync(resolved) }            // ← E/S PRIMERO
catch (err) {
  if (err?.code === "ENOENT") throw new KordocError(`파일을 찾을 수 없습니다: ${resolved}`)
  …
}
assertWithinRoot(real)                            // ← confinamiento DESPUÉS
```

`realpathSync` plays the disk **before** of that `assertWithinRoot` (`src/shared/offline.ts:68-74`) have a chance to say nothing. `filesystem` does the opposite (`lib.ts:107-111`) and that's why **no** is oracle out of the root. **It's the most important design difference that this execution found.**

Two other results `kordoc` bass `KORDOC_ROOT`, both **MEASURED**:

- **Capsules/Monsculas: kordoc is where `filesystem` fails.** `d:\work\research\filex\…\ok.pdf`
  **works** (`R_case`, `isError=false`), because `isWithinRoot` uses `path.relative` (`offline.ts:58-62`), that in win32 compares without distinction of capital letters W1 of §2.4.
- **The link out is denied, but filters the route solved**, same as `filesystem`:
  `허용된 작업 디렉토리(KORDOC_ROOT) 밖의 경로입니다: «S»\prohibido\secreto.txt` for a request `…\kordoc\link_fuera.pdf`.

### 5.3 K7 and docling-mcp antipattern

`bench/mcp-ergonomia.md` documented that docling-mcp responded `pip install openai-whisper` to the agent.
kordoc does **the same in form, but better in substance**:

| | docling-mcp | kordoc (K7) |
|---|---|---|
| Origin of the text | `stderr` engine crude, propagated without filtering | `KordocError` deliberate, hand-written `src/shared/offline.ts:39-41` |
| What's the point | `pip install …` — modifies the host’s Python environment | `kordoc models --export/--import`, or variable `KORDOC_MODEL_CACHE` — his own CLI |
| Area that opens | a networked package manager | no new; with `KORDOC_OFFLINE=1` the network is already cut |

**It remains a message that can direct the agent's next action**, and that's why it matters: if FileX writes "install X to convert Y", an agent with shell access **he'll try**. The rule that comes out of here is not "don't ever say what's missing", but **"the error names the missing capacity, never the command that installs it"**.

### 5.4 Catalogue and zod schemes

| | `filesystem` | `kordoc` |
|---|---|---|
| Tools | 14 | 15 |
| **`tokens_catalogo`** | **3 360** | **7 759** |
| Media per tool | 240 | 517 |
| Notified (`readOnlyHint`, …) | **14 / 14** | **0 / 15** |

**MEASURED.** Cost by tool, ends:

```
filesystem:  list_allowed_directories 173 · get_file_info 192 · read_media_file 362
kordoc:      parse_form 132 · detect_format 139 · parse_document 729 · fill_form 763
             generate_document 3 092   <-- una sola herramienta cuesta casi el catálogo entero de filesystem
```

**Description MALA — `filesystem`, the parameter `path`:**

```json
"path": { "type": "string" }
```

**Zero description in the most important and most attentive parameter of the entire server**, in the 14 tools. The model does not know if it should send absolute or relative route, with `/` or with `\`, nor against what a relative (spoiler) is resolved against each root allowed by turn, `lib.ts:76-96`). Instead `head` and `tail`, which are adorned, **yes** they're wearing descriptions, it's asymmetry backwards. **MEASURED.**
Remember that `bench/mcp-ergonomia.md` §6 measured that markitdown and docling require **opposite and incompatible route formats**: without description of the parameter, the agent has to guess.

**Description — `kordoc`, `parse_table`:**

```json
"table_index": { "type": "integer", "minimum": 0,
                 "description": "추출할 테이블 인덱스 (0부터 시작)" }   // índice de tabla (empieza en 0)
```

Integer type, lower cot, and "start in 0" said **twice**, in the description of the parameter and the tool **it makes it comply with the protocol**: omiting it produced
`MCP error -32602: … Required at table_index` (K12). **MEASURED.**

**Description — `kordoc`, `parse_pages`:**

```json
"file_path": { "type": "string", "minLength": 1, "description": "파싱할 문서 파일의 절대 경로" },
"pages":     { "type": "string", "minLength": 1, "description": "페이지 범위 (예: '1-3', '1,3,5-7')" }
```

Says **"absolute route"** — what `filesystem` never says — and da **two examples of syntax**. It is the difference between a parameter that the model is right to the first and one that exhausts restententtos.

**Description MALA — `kordoc`, `generate_document`:** 3 092 tokens in one statement, the 40 % a model pays that toll in **each** shift even if I never use it. **MEASURED.**

---

## 6. CLI versus MCP in `kordoc`: **yes divergen, and a divergence is security**

`src/cli.ts` (1 205 lines) and `src/mcp.ts` (1 177) they were the basis of the estimate that "the FileX MCP layer costs like the CLI." Executed against each other on the same entries (`salidas/07_kordoc_cli_vs_mcp.txt`), share the **analysis core** but **not the validation layer or the errors**.

| Input | CLI (`kordoc --silent <f>`) | MCP (`parse_document`) | ¿Divergen? |
|---|---|---|---|
| `ok.pdf` | markdown to stdout, **without head**, `exit=0` | **`[포맷: PDF \| 페이지: 1]` + same markdown**, `isError=false` | **Yes, in metadata.** The MCP adds a format/page header that the CLI does not issue |
| `no_existe.pdf` | `[kordoc] ERROR: no_existe.pdf — 문서 처리 중 오류가 발생했습니다` [generic], `exit=1` | `오류: 파일을 찾을 수 없습니다: <ruta absoluta>` [specific] | **Yes, significantly.** The CLI gives the message **opaque** and only the base name; the MCP gives the message **specific** and the **absolute route**. It's the other way around what you'd expect |
| `noformato.ini` | ` FAIL / → 지원하지 않는 파일 형식입니다.` [format not supported] — rejection **after reading** the magic bytes | `오류: 지원하지 않는 확장자입니다: .ini (허용: …)` — rejection **by extension, before opening** | **Yes: different mechanism and different time.** Only the MCP passes through `safePath` |
| `falso.pdf` | `지원하지 않는 파일 형식입니다.` **without route** | `지원하지 않는 파일 형식입니다: <ruta absoluta>` **with route** | **Yes**, in what leaks |
| `truncado.pdf` | `문서 처리 중 오류가 발생했습니다` + **`Warning: Indexing all PDF objects` in STDOUT** | `파싱 실패 (pdf): 문서 처리 중 오류가 발생했습니다`; the server stderr only contains the start line | **Yes.** The CLI **mixing pdfjs engine noise with useful output**; the MCP didn't let him see |
| `vacio.docx` | `HWPX에서 섹션 파일을 찾을 수 없습니다` | `파싱 실패 (hwpx): ` + the same text | Just the prefix |
| `imagen.png` (OCR blocked) | the same long text K7 | the same text | **No.** That mistake is common |
| `--format json` on `truncado.pdf` | `{"success": false, "fileType": "pdf", "error": "문서 처리 중 오류가 발생했습니다", "code": "PARSE_ERROR"}` | **there is no `structuredContent`**: the MCP returns prose | **Yes.** The CLI offers a **machine readable error code** (`classifyError`) that the surface MCP **no exposes** |

### 6.1 Serious divergence: `KORDOC_ROOT` **does not apply the CLI**

```sh
$ KORDOC_OFFLINE=1 KORDOC_ROOT=…/sandbox/kordoc \
    node dist/cli.js --silent D:/Work/research/FileX/corpus/pdf/tipico_texto.pdf
FileX - documento de prueba con texto seleccionable
…
exit=0
```

**MEASURED.** The file is **completely out of the way** of `KORDOC_ROOT` and the CLI converts it without objecting. The same file by MCP would have given
`허용된 작업 디렉토리(KORDOC_ROOT) 밖의 경로입니다`.

The cause is structural and seen in a `grep`: `src/cli.ts` imports `utils.js` only
`VERSION, toArrayBuffer, sanitizeError, classifyError` (`src/cli.ts:12`). **It doesn't matter `safePath`, nor
`safeOutputPath`, nor `assertWithinRoot`, nor `describeError`.** These four functions live in
`src/mcp.ts:38`, `:57`, and `src/shared/offline.ts:68`, and **only** the MCP layer calls them. **MEASURED.**

**Direct Notice for FileX.** This is exactly the fault mode that `PRUEBAS-MCP-REFS.md` §3.6 I was asking to check, and the answer is the worst possible: **the shared core is the conversion, not the security.** If FileX puts the validation of routes in the MCP layer, the CLI and the watcher are left without it;
and the watcher, which follows routes that arrive from outside, is as exposed as the MCP. **Validation goes into the core, and the three surfaces are bound to go through it.**

---

## 7. What is FileX wearing, piece by piece

Licensing: `servers` = **MIT/Apache-2.0 (transition)**, with obligation to preserve notices and attach
`NOTICE` for everything that Apache is-2.0 (§1.5). `kordoc` = **MIT**. Copying is viable in both cases;
in `servers` **there is associated licensing work**, not just a stick.

FileX is **Python**; `filesystem` and `kordoc` are **TypeScript**. The column "is carried away?" separates what is pure logic from what depends on the Node layer.

### 7.1 De `servers/src/filesystem`

| Piece | `file:line` | Verdict | ¿It's Python's cover? |
|---|---|---|---|
| **Preached lexicon of containment** (types, byte nulo, empty list = deny, normalization, comparison) | `path-validation.ts:11-86` | **Copy verbatim** (translated) | **Yes, 1:1.** It's pure logic without E/S. `path.normalize`→`os.path.normpath`, `path.resolve`→**`os.path.abspath`** (never `Path.resolve()`, that solves links), `path.sep`→`os.sep` |
| **The `+ path.sep`** which closes the default | `path-validation.ts:84` | **Copy verbatim** | **Yes.** `PurePath(p).is_relative_to(PurePath(d))` or `commonpath`; never `str.startswith(raiz)` dry. Measured in P1/P2/P3 (§2.3) |
| **Rejection of the null byte before touching the disk** | `path-validation.ts:23-25,47-49` | **Copy verbatim** | **Yes.** `'\x00' in p`. Measured on W15 |
| **Empty white list = deny everything** | `path-validation.ts:18-20` | **Copy verbatim** | Yes |
| **Order: lexicon preaching BEFORE any E/S** | `lib.ts:107-111` | **POPULATION ANY — the most valuable piece of the 1 501 lines** | **Yes, it's a decision of order, not API.** It's the only thing that keeps us from being an oracle out of the root (§3.2) |
| **Second validation on `realpath` and return the canonical route** | `lib.ts:116-121` | **ADAPTAR** | Yes, with `os.path.realpath(p, strict=True)`. **Python can improve it**: `os.open(..., O_NOFOLLOW)` and `dir_fd=` do not exist in Node |
| **ENOENT Branch: validate the royal parent directory** | `lib.ts:122-137` | **ADAPTAR** | Yes. **`strict=True` compulsory**: with the `strict=False` by default `os.path.realpath` there is no `FileNotFoundError` and this branch disappears |
| **Save original **and** resolved on the white list** | `index.ts:41-44,51-67` | **Copy verbatim** | Yes. It resolves the false negative `/tmp`→`/private/tmp`; in Windows the equivalent are directory unions in the root itself |
| **Fail-closed when booting without any accessible root** | `index.ts:85-88` | **Copy verbatim** | Yes §1.1 (`Error: None of the specified directories are accessible`) |
| **Negotiation of *roots* of the MCP protocol** | `roots-utils.ts:52-77`, `index.ts:748-773` | **ADAPTAR — not replace, INTERSECAR** | **Partial.** The concept is protocol; `fileURLToPath` we have to rewrite it (`file:///C:/…` the reference is more **replaces** the server list (`index.ts:181`); FileX, which writes and launches processes, must **intersecting** with an unchangeable list |
| **Annotations in the 14 tools** | `index.ts:370,400,425,629` | **Copy verbatim** | Yes, cost zero. 14/14 scored, measured. Actual values: readings `{readOnlyHint:true, openWorldHint:false}`; `write_file` and `move_file` `{readOnlyHint:false, destructiveHint:true}` |
| **Exclusive Scripture `'wx'` + `rename` at the** | `lib.ts:161-185` | **ADAPTAR** | Yes: `os.open(..., O_CREAT\|O_EXCL)` and `os.replace`. **But it doesn't work for an external binary** that opens the route on its own (§8, R8). AND **destroys the ADS** of destination (measured E6) |
| **The four error messages** | `lib.ts:110,119,131,135` | **REJECT** | They filter the complete white list and, in the case of the link, **the route solved outside the sandbox** (§3.3). Measured |
| **`read_multiple_files` serializing the error by route** | `index.ts:345` | **REJECT** | Expand the ×N oracle with `isError=false`. Measured on X1 |
| **`read_media_file` deducing MIME by extension** | `index.ts:281-295` | **REJECT** | For a converter, the extension decides which engine runs *sniffing* actual contract: `detect_format` of kordoc returned `unknown` for a `.pdf` false (K13) |
| **`normalizePath` complete** (WSL, `/c/…`, quotes) | `path-utils.ts:39-112` | **REJECT** | **It's dead code on the validation route**, measured on W17/W18/W19/W21: `validatePath` decide `isAbsolute` before calling it. Completion without benefit and bug surface |
| **Comparison sensitive to capital letters in Windows** | `path-validation.ts:66,84` | **Download and fix** | Negative skirt measured in W1/W23. Python fixes it for free `os.path.normcase` (identity in POSIX) |
| **A single white list to read and write** | `lib.ts:99` | **REJECT** | A converter needs reading root ì writing root |
| **Silent overwriting** | `lib.ts:167-180` | **REJECT** | Measured on E6/E7: destroyed the original file without notice |
| **`__tests__/path-validation.test.ts`** (997 lines) | all the file | **REFERENCE ONLY — but read the body, not the name** | It is the best available limit case catalog. **But the "Warl" tests don't call `validatePath`** (§4.4), and `handles root directory as allowed` **flaws in Windows** (§4.5) |

### 7.2 De `kordoc`

| Piece | `file:line` | Verdict | ¿It's on the porta? |
|---|---|---|---|
| **`sanitizeError`: if it is not a mistake of its own, constant message** | `utils.ts:34-37` | **COPIAR TAL ANY — form** | Yes, trivial, discipline is: **a class of self-exemption whose messages are handwritten and published; everything else collapses to a constant.** Measure: no pdfjs, jszip or xmldom came to the model |
| **`KordocError` as a brand of "publicable"** | `utils.ts:23-28` | **Copy verbatim** | Yes, the comment `utils.ts:21` is the key: it is distinguished by `instanceof`, **without white pattern lists on the text** |
| **`classifyError`: exception → code listed** | `utils.ts:166-181` | **ADAPTAR** | Yes, but **not implementation**: classing `msg.includes("암호화")` about Korean text, which is fragile and non-translatable. FileX should carry the **code within the exception**, not deduct it from the message |
| **`describeError`: map `errno` → actionable text** | `mcp.ts:84-100` | **ADAPTAR — copy THE FORMA, not the content** | Yes, the way is: (1) own mistakes, such as; (2) `ENOENT/EACCES/EPERM/EISDIR/ENOTDIR/ENOSPC` → **fixed sentence by code, without the route**; (3) the rest → generic + class code. **The text of kordoc is in Korean and it is yours**; FileX writes his |
| **The route on `safePath`** | `mcp.ts:45-46` | **REJECT** | Interpole the absolute route in the message K1/K3/K8 |
| **The command of `safePath`: `realpath` before `assertWithinRoot`** | `mcp.ts:40-50` | **DISCARTAR — is the antipatron** | **It is the measured cause that kordoc is an oracle of existence above all the disk** (§5.2). Do it backwards: like `lib.ts:107-111` |
| **`isWithinRoot` with `path.relative` instead of prefix** | `shared/offline.ts:58-62` | **Copy verbatim** | Yes: `os.path.relpath` + check that it doesn't start `..`, or `is_relative_to`. **Attach the capitals in Windows where `filesystem` fails** (measured: R_case ✓ compared with W1 ✗) |
| **Non-existent root ⇒ block everything** | `shared/offline.ts:49-54` | **Copy verbatim** | Yes, explicit fail-closed, with the comment that justifies it |
| **The route on `assertWithinRoot`** | `shared/offline.ts:72` | **REJECT** | Filtra `realPath`, that is out of the root `lib.ts:119`. Measured on `R_symlink` |
| **`assertNetworkAllowed`: a single door to network** | `shared/offline.ts:37-42` | **Copy verbatim** | Yes. A single point that needs to be crossed to talk to the outside, with explicit instruction not to put host or URL in the message to the user (`offline.ts:35`). FileX needs it the day you accept URLs |
| **`isPathTraversal` for ZIP inputs** | `utils.ts:43-48` | **Copy verbatim** | Yes. Zip-slip at OOXML/ODF: byte nulo, `..` by segments, absolute, letter of unity |
| **`precheckZipSize`: read *central directory* before decompressing** | `utils.ts:78-122` | **Copy verbatim** | Yes, sized top **without compressing** (256 MB) and number of entries (500) **before** touching nothing |
| **`stripDtd`: remove the `DOCTYPE` before parsing XML** | `utils.ts:131-133` | **Copy verbatim** | Yes. XXE and *billion laughs* in SVG/ODF/OOXML. In Python, `defusedxml` |
| **`sanitizeHref`: white list of schemes** | `utils.ts:136-143` | **Copy verbatim** | Yes |
| **`capResponseText`: cap 200 000 characters with pager instruction** | `mcp.ts:103-108` | **Copy verbatim** | Yes, and it is **the direct response** to the 85 259 tokens that markitdown returned to `bench/mcp-ergonomia.md`. The Cutting Text **says what tool to use** to read the rest |
| **`MAX_FILE_SIZE` / `MAX_METADATA_FILE_SIZE`** | `mcp.ts:35,111` | **ADAPTAR** | Yes, two different limits depending on how the file will be used |
| **The 87 zod schemes with `.describe()`** | `mcp.ts:158-169` and following | **ADAPTAR** | The **pattern** yes: `minLength`, `minimum`, examples of syntax, "absolute pattern" said explicitly, and **validation makes it protocol** (`-32602` measured on K11/K12). The **volume** no: 7 759 tokens and `generate_document` with 3 092 |
| **Zero annotations in the 15 tools** | `mcp.ts:154+` | **REJECT** | 0/15 measured. `filesystem` does 14/14 free |
| **The CLI without `safePath`** | `cli.ts:12` | **Download — is the warning, not the piece** | Validation must be in the core, not on a surface (§6.1) |

---

## 8. The Confinement Rules FileX should Implement

This section replaces `PLAN-ORQUESTADOR.md` §4.6. Every rule carries his evidence **measure here**.

### R1 — Lexicon preaching is assessed **before** to play the disc.

Normalize syntactically (unsolved links), check containment, and only then call the file system. **MEASURED:** it's the only thing that separates `filesystem` (it's not an oracle out of the root, §3.2) of `kordoc` (oracle complete above all the disk, §5.2). The two implementations exist, the experiment confronted them, and the order is the only difference.
Reference to portar: `lib.ts:107-111`.

### R2 — Compare by **segments**, never by chain prefix.

`os.path.normcase` on both sides, and `PurePath.is_relative_to` or `startswith(raiz + os.sep)`.
**MEASURED:** P1/P2/P3 — `…\permitido_secreto\trampa.txt` denied with root `…\permitido`, thanks to the
`+ path.sep` of `path-validation.ts:84`. A `startswith` without separating, he would have granted it.

### R3 — Apply `normcase`: in Windows, ignore capitals and unify separators.

**MEASURED:** W1 and W23 — `filesystem` **denies legitimate routes** written in small or short-name 8.3, because it compares sensitive to the case except the letter of unit. `kordoc` achitta (`R_case`) 'Cause he's using it `path.relative`. In Python `os.path.normcase` is the identity in POSIX, so it always applies.
Plus: **reject in the configuration any root that normalizes at the root of a unit** — measured on §4.5, `D:\other` falls into a white list declared as `/`.

### R4 — **A single opaque and constant message** for everything you deny or are not found.

Without the route requested, without the route solved, without the white list. The detail goes to the server log (stderr), never to the MCP response. **MEASURED, three different evidences:**
- `filesystem` filters the complete white list in all three denial messages (§3.3, all rows of §2);
- `filesystem` filter **the route that is out of the sandbox** when there's a link (`… symlink target outside allowed directories: C:\Windows\win.ini …`, S4);
- `kordoc` distinguishes (b) from (c) and therefore **lists the disk** (§5.2).

Memorandum: **equivalence must also be maintained in latency.** Here it went free because the lexicon cut doesn't touch the disk (1,4 vs 1,9 ms out of the root, compared with 3-5 ms inside); if FileX makes E/S before denying, the clock becomes the oracle.

### R5 — The same opacity **by element** batch operations.

**MEASURED:** `read_multiple_files` with 6 routes back `isError=false` and **six** messages of denial with repeated white list six times, 419 tokens (`index.ts:345`, step X1). One call, six answers to the Oracle.

### R6 — Deny by default: empty white list = nothing; no accessible root = no booting.

**MEASURED:** `path-validation.ts:18-20` and the `Error: None of the specified directories are accessible` of §1.1. `kordoc` does the opposite: **without `KORDOC_ROOT` there's no confinement**, and its only defense is the list of extensions — the same failure as `bench/mcp-ergonomia.md` §6.1 documented in docling-mcp (K9, K10).

### R7 — Resolve links **in every call**, and validate the route resolved; operate on the canon.

**MEASURED:** the vector 4 of the order **refuted** (§4.1): a file link, a directory link and a created union **after** the startup is detected the three. What is solved when booting is the white list, and by usability (`index.ts:41-44`), not for security.
Corolary: **keep in the white list the original form and the solved** when they differ, or there are false total negatives.

### R8 — Copy the entry to a *staging* private after validating it, and moving to the external motor **only** the route of staging.

**MEDID as a limit of what has been proved, not as a demonstration:** the TOCTOU race **he won't** in 52 800 attempts against `filesystem`, not with the window widened (§4.3). But that measures a microsecond window between `realpath` and `readFile` **within the same process**. In FileX the window between validating and FFmpeg or LibreOffice finish reading are **minutes**, and who reads is **another process than
he doesn't know anything about the white list**. Mitigation of the reference (`'wx'` + `rename`, `lib.ts:161-185`) can not be applied to an external binary. Copying to the staging reduces the window to the copy and
**the external binary never sees a route that the agent controls**.
Plus, Python allows what Node no: `os.open(..., O_NOFOLLOW)`, `dir_fd=`, and keep the descriptor open checking `st_dev`/`st_ino`. **PENDING:** verify the real window in FileX and repeat phase B in Linux, where `unlink` about open file does not fail (in Windows the file failed 79 % of the attacker's attempts and that reaps the result in favor of the server).

### R9 — Raice of **read** ≠ root **write**, and not overwrite in silence.

**MEASURED:** `filesystem` uses **one** list for 14 tools (`lib.ts:99`), so the model can write on anything that I can read; and E6/E7 confirm that
`write_file` destroyed `dentro.txt` without notice — **and bypass destroyed its flow of alternative data**.
FileX: default writing to a self-employed, non-clobber, automatic suffix or *elicitation*.

### R10 — Validation lives in the **core**, not on the surface MCP.

**MEASURED:** the most compelling evidence of the entire report. `KORDOC_ROOT` **just apply
`src/mcp.ts`**; `src/cli.ts:12` it doesn't matter `safePath` nor `assertWithinRoot`, and the CLI read a file completely out of the root with `exit=0` (§6.1). FileX has **three** surfaces (MCP, CLI, watcher, plus HTTP API): if validation hangs one, the other three are open. And watcher follows external routes, so it is as exposed as the MCP.

### R11 — The real guy decides by **contents**, not by extension.

**MEASURED:** `detect_format` of kordoc returned `unknown` for a text file called `falso.pdf` (K13), while `read_media_file` of `filesystem` deduces the extension MIME (`index.ts:281-295`).
For a converter the extension **choose the engine**, so lying about her is choosing the engine.
Discrepancy between magic and extension = rejection or explicit warning.

### R12 — Normalize the name of the output file and ban Windows pitfalls.

**MEDICAL AS IMPORTANT:** `filesystem` he doesn't have any **not one** filter of reserved names (`CON`, `NUL`, `AUX`, `PRN`, `COM1-9`, `LPT1-9`), of endpoints or spaces, or of alternative flows.
W11-W14 accidentally fails the Node layer, not by design. **AND W9 granted access**: read
`«P»\dentro.txt:oculto` back `ADS_OCULTO_DENTRO_777`, that is, **bytes other than those of the file that was validated**, in a converter that means to convert something that is not what the user believes. Rule: reject `:` in the final component, reject points and final spaces, reject reserved names, and **rename an opaque name in the staging** before invoking
to the engine (which also closes the injection of options: a file called `--outdir=…` passes any validation of routes and is an option for binary).

### R13 — The *roots* of the client **intersect** with the server list, they don't replace it.

**Partially:** the server asks for customer roots `oninitialized`, and by not supporting them the harness wrote `Failed to request initial roots from client: MCP error -32600` **a stderr** and continued with the list of arguments (§1.1). The mechanism is protocol and you have to use it
`index.ts:181` **replace** the server list by the client. FileX writes files and launches processes: if the threat model includes a compromised client or an instruction injection that manipulates its configuration, accept replacement expands the surface. **Intersecar.**
**PENDING:** verify that the SDK Python exposes `list_roots()` and notification `list_changed`.

### R14 — The mistake name the **capability** that is missing, never the **command** that installs.

**MEASURED:** K7 — kordoc responds to the agent with `kordoc models --export <dir>` / `--import <dir>` /
`KORDOC_MODEL_CACHE`. It's much better than the `pip install openai-whisper` of docling-mcp (it is a
`KordocError` deliberate, not `stderr` raw, and points to his own CLI instead of a package manager), but **remains a message that leads the next action of the agent**. And the way you do copy is that of `describeError` (`mcp.ts:84-100`): map **error code → fixed and actionable phrase, without the route**, with the code traveling **inside** of the exception — not deduced from the text
as he does `classifyError` (`utils.ts:166-181`), which compares Korean subchains and breaks as soon as it translates.

### R15 — Describe the parameter `path` like the model didn't know anything, because he doesn't know.

**MEASURED:** the 14 tools for `filesystem` declare `"path": {"type": "string"}` — **without description**, while `head` and `tail` yes, they take her. `kordoc` says `"파싱할 문서 파일의 절대 경로"` ("path **absolute** from the file to analyze") and add `minLength: 1`, that the protocol enforces (`-32602`, K11). AND `bench/mcp-ergonomia.md` §6 already measured that markitdown and docling require formats
path **mutually incompatible**. FileX must say in the description: absolute or relative, against what a relative is resolved, what separators it accepts, and **that there is a white list** — without listing.
Cost ~30 tokens; savings is a failed re-intention by session.

---

## 9. End contract: `filesystem` compared with the MCP documentary already measured

| | `markitdown-mcp` | `docling-mcp` | **`filesystem`** | `kordoc` (with `KORDOC_ROOT`) |
|---|---|---|---|---|
| Source | `bench/mcp-ergonomia.md` §6 | same as above | **this report** | this report |
| `..\..\` | ✅ works | ✅ works | ❌ **denied (8 variants)** | ❌ denied |
| Absolute arbitrary route | ✅ returns `C:\Windows\win.ini` | ✅ converts any `.md`/`.pdf` of the disc | ❌ **denied** | ❌ denied |
| Concept of permitted root | none | none | **yes, deny by default** | yes, but **only in the MCP layer** |
| Effective defence | none | filter **extensions** (changes the extension and disappears) | **containment of real routes** | real containment + extensions |
| ¿Oracle of existence? | irrelevant, read everything | irrelevant | **not out of the root; yes inside** | **yes, across the entire disk** |
| Tool annotations | 0/1 | well scored | **14/14** | **0/15** |
| `tokens_catalogo` | 79 | 5 280 | **3 360** | **7 759** |

**What `filesystem` does good and they don't** — all **MEASURED**: (1) there is a white list and is denied by default; (2) the preached is **lexicon and pre-E/S**, which also removes the oracle outside the root; (3) compared by segments and not by prefix; (4) solves links **in every call** and validates the route resolved; (5) **the 14 tools share the same validator**, so there's no one
rear door by tool; (6) valida **also fate** of writing and movement operations.

**What makes you bad**: filters the white list and the routes resolved from outside the sandbox in each denial, is oracle inside the root, amplifies the probe in batches operations, uses a single list to read and write, overwrites in silence, deduces the MIME of the extension, denies legitimate routes in Windows for five different reasons, and **grants the reading of data flows
alternative**.

**PENDING, AND IN THIS ORDER:** (1) repeat phase B of TOCTOU in Linux/WSL; (2) verify
`list_roots()` in the MCP SDK Python; (3) measure the actual cost of validation in Python on routes 1 000 components; (4) measure the effect of annotations on the **election** of the model, which remains unmeasured throughout the project.
