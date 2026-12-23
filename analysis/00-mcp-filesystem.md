# 00 — Official Reference Implementation MCP: `filesystem`, `everything`, `fetch`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-mcp-filesystem.md)

Tested: `repos/mcp-refs/servers/src/` (under the clone root; modelcontextprotocol/servers, **MIT/Apache-2.0 transition** — see alert).

> ⚠️ **Correction of licence (21/08/2026).** This document and several others gave the repo for **MIT**. Your `LICENSE` start: *«The MCP project is undergoing a licensing transition from the MIT License to the Apache License, Version 2.0»*; the contributions of the author not consenting to the relict **they're still under MIT**, and its
> `package.json` says `"license": "SEE LICENSE IN LICENSE"`. **Does not invalidate any reuse verdict** —Apache-2.0 is permissive—but **yes, it changes the obligations**: preserve notices, mark modified files and attach `NOTICE`. See `analysis/00-licencias.md`.
Reading-only task. All technical statements are quoted `fichero:línea`. What I couldn't verify in the code is marked as **[not verified]**.

---

## 0. Correction of a pre-project statement

`ANALISIS-COMPLETO.md:593` claims:

> «The white root list — to defect by default, canonical resolution, and indistinguishable error between "prohibited" and "does not exist" to not be an oracle of existence—must be designed from scratch.»

and `PLAN-ORQUESTADOR.md:266-271` repeats it under the heading "Security — what needs to be invented».

**It's fake in its first half and right in the second.**

- **False**: the white list of roots with defect denial and canonical resolution **already exists, is tested and is licensed** (MIT/Apache-2.0 in transition; see header warning), in `repos/mcp-refs/servers/src/filesystem/`. Are ~200 real security logic lines (`lib.ts:99-140` + `path-validation.ts:11-86`) more ~1000 test lines that explicitly document what attacks for and which **no** (`__tests__/path-validation.test.ts`, 997 lines). We do not have to design it from scratch: we have to **to take Python and fix his three known gaps**.
- **Correct**: the oracle of existence is its own work, because **the official reference doesn't** — explicitly "prohibited" of "not exists" and also filters absolute routes and the complete white list in error messages (§A.4).

In addition, the project is losing a mechanism of the protocol itself: **MCP Roots** (§A.5), that solves the customer negotiation↔server of which directories are accessible without inventing anything.

---

## A) `servers/src/filesystem` — the confinement

Fichers and sizes (1 501 total lines):

| File | Lines | Contents |
|---|---|---|
| `index.ts` | 785 | start, resolution of the allowlist, registration 14 tools, root negotiation |
| `lib.ts` | 415 | `validatePath` and file operations |
| `path-utils.ts` | 125 | syntactic normalization and `expandHome` |
| `path-validation.ts` | 86 | **the preaching of containment**, pure logic without E/S |
| `roots-utils.ts` | 76 | conversion `Root[]` MCP → validated directories |

### A.1 Complete Confinement Algorithm

The confinement has **two layers**: a purely lexicon preacher (`isPathWithinAllowedDirectories`) and a wrapping with E/S (`validatePath`) that solves symbolic links. The key to the design is that **the lexicon preaching applies BEFORE touching the file system** (`lib.ts:107-111`, commentary `// Security: Check if path is within allowed directories before any file operations`).

#### Step 0 — construction of the allowlist (arrangement))

`index.ts:45-67`. For each directory passed by arguments:

1. `expandHome(dir)` — expand `~` (`path-utils.ts:119-124`, only `~/…` or `~` exact; **no** expand `~usuario`).
2. `path.resolve(expanded)` → absolute (`index.ts:48`).
3. `normalizePath(absolute)` → canonical form syntactic (`index.ts:49`).
4. `fs.realpath(absolute)` → symbolic link resolution (`index.ts:53`), with the comment `// Security: Resolve symlinks in allowed directories during startup`.
5. **They keep both ways if they differ** (`index.ts:57-59`): `[normalizedOriginal, normalizedResolved]`.
6. If `realpath` flaw (non-existent directory) is saved only the syntactic form (`index.ts:61-65`), «*This allows configuring allowed dirs that will be created later*».

Then it filters to those that exist and are directories (`index.ts:70-82`) and he's aborted alone if he **none** accessible (`index.ts:85-88`). The final list is injected into the global state of `lib.ts` via `setAllowedDirectories` (`index.ts:93`, `lib.ts:14-16`).

#### Step 1 — `validatePath(requestedPath)` (`lib.ts:99-140`)

Exact check order:

1. **`expandHome`** (`lib.ts:100`) — `~` → `os.homedir()`.
2. **Absolute** (`lib.ts:101-103`):
   - if it's absolute → `path.resolve`;
   - yes, it is **relative** → `resolveRelativePathAgainstAllowedDirectories` (`lib.ts:76-96`): to solve it against *each* directory allowed and returns the first candidate to fall within the allowlist (`lib.ts:83-91`); if none of them are worth, use the first directory allowed as a base (`lib.ts:95`), or `process.cwd()` if the allowlist is empty (`lib.ts:77-80`).
3. **`normalizePath`** (`lib.ts:105`) — see §A.3.
4. **Preached lexicon** `isPathWithinAllowedDirectories` (`lib.ts:108`). If it fails → `throw` immediate, **without touching the disk** (`lib.ts:109-111`).
5. **Actual resolution** `fs.realpath(absolute)` (`lib.ts:116`) and **second application of the preacher** on the real route (`lib.ts:118`). If the real route falls out → `throw` (`lib.ts:119`). If it happens, **returns `realPath`**, not the route requested (`lib.ts:121`) — the rest of the server always operates on the canon route.
6. **Way in the middle** (`lib.ts:122-137`): if the file does not exist (normal case when creating new files), it is taken `path.dirname(absolute)` (`lib.ts:126`), it's done `realpath` **of the father** (`lib.ts:128`) and the preaching of the royal father is reapplied (`lib.ts:130`). If the real father falls out → `throw` (`lib.ts:131`). If it happens, return `absolute` — **unresolved route**, no `realParentPath + basename` (`lib.ts:133`). If the father doesn't exist → `throw 'Parent directory does not exist'` (`lib.ts:135`).
7. Any other E/S error is propagated as (`lib.ts:138`).

#### Step 2 — `isPathWithinAllowedDirectories` (`path-validation.ts:11-86`)

Pure preaching, **without E/S**, "fail-closed" on all paths of error except two:

1. Types: yes `absolutePath` is not `string` or `allowedDirectories` no array → `false` (`path-validation.ts:13-15`).
2. Empty: empty route **or allowlist empty** → `false` (`path-validation.ts:18-20`). That is, **empty allowlist = deny all**.
3. **Byte nulo** on the road → `false` (`path-validation.ts:23-25`). Protects against truncation `foo.txt\x00.png`.
4. `path.resolve(path.normalize(absolutePath))` (`path-validation.ts:30`) — collapses `.` and `..` **lexically** (without touching disk).
5. If after normalizing it is not absolute → **`throw`**, no `false` (`path-validation.ts:36-38`). It's one of two exceptions to the silent fail-closed.
6. For **each** directory allowed (`path-validation.ts:41`):
   - entry no-string or empty → jumped (`path-validation.ts:42-44`);
   - byte nulo in the directory allowed → jumped (`path-validation.ts:47-49`);
   - same normalization (`path-validation.ts:54`); if after normalizing it is not absolute → **`throw`** (`path-validation.ts:60-62`);
   - **exactly** → `true` (`path-validation.ts:66-68`);
   - case root Unix `/` → just start with the separator (`path-validation.ts:72-74`);
   - root case of Windows drive `C:\` → compares **letter of unit in lowercases** and then I'll prefix (`path-validation.ts:77-82`). Is the **one** point of all code where there is case-insensitive comparison;
   - general case → **`normalizedPath.startsWith(normalizedDir + path.sep)`** (`path-validation.ts:84`).

The `+ path.sep` of the line 84 it's what closes the **vulnerability of prefixes**: `/home/user/project_backup` it doesn't fall into `/home/user/project`. It's explicitly tested on `__tests__/path-validation.test.ts:63` (`'blocks similar directory names (prefix vulnerability)'`) and on Windows on `:75-76` (`C:\Users\project2`, `C:\Users\project_backup` → `false`).

**Summary of what you reject**: relative routes not resoluble, `..` which eslayer (previous léxic abnormalization), null bytes, non-string types, allowlist empty, brothers with common prefix, symbolic links whose real destiny falls out, new files whose royal parent directory falls out, and unit crosses in Windows.

### A.2 Symbolic links: why original saver **and** resolved

`index.ts:41-44` he literally says it:

> *We store BOTH the original path AND the resolved path to handle symlinks correctly. This fixes the macOS `/tmp` -> `/private/tmp` symlink issue where users specify `/tmp` but the resolved path is `/private/tmp`.*

**The reason is NOT for security, it is usability — but it has a security consequence.** The reasoning:

- `validatePath` **always** returns the canonized route `realpath` (`lib.ts:116,121`). So everything that is compared to the allowlist in the step 5 it's already in real shape.
- If the user starts the server with `--allow /tmp` in macOS and allowlist only saves `/tmp`, then `realpath('/tmp/x.pdf') = '/private/tmp/x.pdf'` **no** I'd start with it `/tmp/` and everything would be denied: total false negative.
- If the allowlist only kept `/private/tmp`, then the lexicon preaching of the passage 4 (to be applied on the route **requested**, unresolved) would reject `/tmp/x.pdf` before we can solve it.
- Keeping both of them, both steps find a match `__tests__/path-validation.test.ts:527` (`'validates paths correctly when allowed directory is resolved from symlink'`) and `:570` (`'allows paths through both original and resolved symlink directories'`).

**What attack prevents the resolution itself** (which is different): that the agent believes, or finds, a symbolic link *inside* of the allowed root pointing *outside*, and use it as a door `lib.ts:113-114` it's explicit: *«This prevents attackers from creating symlinks that point outside allowed directories»*. Cover also **chains nest** of links, because `realpath` solves the entire chain — tested in `__tests__/path-validation.test.ts:614` (`'resolves nested symlink chains completely'`).

#### Validate the links created **after** startup?

**Yes, but with a TOCTOU gap that the reference itself documents as a test.**

- **Yes**: `fs.realpath` run **in every call** to `validatePath` (`lib.ts:116`), not once when you start. A link created to the 12:00 is detected in the call of the 12:01. Same thing for a **intermediate directory** converted into a link: `realpath` solves the complete route, component to component.
- **But**: between validation (`lib.ts:116`) and the actual operation (`fs.readFile`, `fs.writeFile`…) there's a window **tests that show the hole, not that they do it**:
  - `__tests__/path-validation.test.ts:679` — `'demonstrates symlink race condition allows writing outside allowed directories'`;
  - `__tests__/path-validation.test.ts:932` — `'demonstrates race condition in read operations'`: validated `readable.txt`, replaced by a link to `secret.txt` out of the root, and the reading returns `SECRET CONTENT` (`:958-960`);
  - `__tests__/path-validation.test.ts:784` — `'demonstrates parent directory symlink traversal'`: if `sub1/` becomes a link to the forbidden directory, it is written outside.

Mitigations that **yes** applies the reference, but only in writing:
- `writeFileContent` opens with flag `'wx'` (exclusive creation) — `lib.ts:161-165`, commentary `// Security: 'wx' flag ensures exclusive creation - fails if file/symlink exists, preventing writes through pre-existing symlinks`.
- If it already exists, write to `${filePath}.${randomBytes(16).toString('hex')}.tmp` and he does `fs.rename` **at the** (`lib.ts:167-180`), because `rename` **no links**: replaces the link with a regular file instead of writing through it. Verified in `__tests__/path-validation.test.ts:964` (`'verifies rename does not follow symlinks'`).
- Identical pattern in `applyFileEdits` (`lib.ts:265-279`).

**No equivalent mitigation for reading.** `readFileContent` is a `fs.readFile` naked (`lib.ts:157-159`).

Additional details: `searchFilesWithValidation` recurs only when `entry.isDirectory()` on a `Dirent` of `readdir({withFileTypes:true})` (`lib.ts:404-406`); by the semantics `Dirent` a link to a directory report `isSymbolicLink()===true` and `isDirectory()===false`, so the recursive search doesn't get into linked directories. **[not verified in tests of this repo]** — I didn't find any test that I fixed it; I deduct it from Node's API, not from the code.

### A.3 Limit cases contemplated (and those not)

`normalizePath` (`path-utils.ts:39-112`) in this order: removes comillas and enveloping spaces (`:41`), decide if it is Unix route to preserve (`:46-53`), collapses `//`→`/` and removes end bar (`:58`), converts style routes `/c/…` to `C:\…` only on Windows (`:63` → `convertToWindowsPath:19-23`), normalize `\\` preserving the UNC prefix (`:66-78`), adds separator to a letter of naked unit `C:` → `C:\` (`:82-84`, with the comment that if not `path.normalize` returns `C:.` «*which can break path validation*»), applicable `path.normalize` (`:87`), restores the UNC bar `normalize` eat (`:90-92`) and **capitalizes the letter of unity** (`:98-100`).

| Case | Contemplate? | Where |
|---|---|---|
| Relative routes | **Yes**, with semantics of their own: they are solved against each allowed root until they find one that lace | `lib.ts:76-96`, `lib.ts:101-103` |
| `..` | **Yes**, lexicon collapse before comparing | `path-validation.ts:30`; tests `:270`, `:286`, `:294` |
| `..` in the allowlist itself | **Yes**, it's normal | `path-validation.ts:54`; test `:413` |
| Absolute routes | **Yes**, required after normalization; if not, `throw` | `path-validation.ts:36-38`, `:60-62` |
| `~` | **Yes**, only `~` and `~/…`. **No** support `~usuario` | `path-utils.ts:119-124`; also in roots `roots-utils.ts:16-18` |
| Bytes nulos | **Yes**, explicit rejection on route and in allowlist | `path-validation.ts:23-25`, `:47-49`; tests `:311`, `:320` |
| Mixed separators `/` and `\` | **Yes** on Windows | `path-utils.ts:96`, `:107`; test `:372` |
| Final bar | **Yes** | `path-utils.ts:58`; tests `:118`, `:144` |
| UNC `\\server\share\…` | **Yes**, with preservation of `\\` initial | `path-utils.ts:66-78`, `:90-92`; test `:432-442` (blocks `\\other\share\project`) |
| Different units | **Yes**, unit letter comparison | `path-validation.ts:77-82`; test `:64` (`D:\other` against allowlist `/` → `false`) |
| WSL Routes `/mnt/c/…` | **Yes**, are deliberately preserved without conversion | `path-utils.ts:11-15`, `:44-48` |
| Unicode and spaces | **Yes** (tests) | tests `:196`, `:207` |
| `%` in names | **Yes** (tests) | tests `:329`, `:342` |
| `...`, `....` as valid names | **Yes** | test `:422-430` |
| Very long routes | **Just lexically**. Test 1000 components; no handling of `MAX_PATH`/260 nor the prefix `\\?\` | test `:399-410` |
| **Capsules/Monsculas in Windows** | **NO**, except the letter of unit | `path-validation.ts:66,84` comparn case-sensitive; `path-utils.ts:98-100` only capitalizes on the unity |
| **Windows reserved names** (`CON`, `NUL`, `AUX`, `PRN`, `COM1-9`, `LPT1-9`, and variants `CON.txt`) | **NO**. Zero appearances in the entire directory | `grep -rn "CON\b\|NUL\b\|AUX\|COM[1-9]\|LPT" *.ts` → 0 functional coincidences |
| **Alternate Data Streams** `fichero.txt:oculto` | **NO** verified or mentioned in the code | — |
| **Final points/spaces** on Windows (`foo.` → `foo`) | **NO** explicitly managed | — |
| **Short names 8.3** (`PROGRA~1`) | **Partial and implicit**: `realpath` solves them in existing files; for the non-existent final component ( ENOENT path), `lib.ts:133`) no canonize | — |
| Prefix `\\?\` / device space `\\.\` | **NO** explicitly managed; it falls into the UNC branch of `path-utils.ts:66-78` with effect **[not verified]** | — |

About the case-insensitivity: it is a **false**, not bypass. `C:\Users\Project\x.pdf` against allowlist `C:\Users\project` gives `false` and denies a legitimate route. It does not allow to eslayer, because `..` it has collapsed before. However, for FileX on Windows is a serious functional failure and you have to fix it (`os.path.normcase`).

### A.4 Error messages: **yes it is an oracle, and also filters routes**

Four different messages, all in `validatePath`:

| # | Status | Message | Line |
|---|---|---|---|
| 1 | Route outside the allowlist (lexicon)) | `Access denied - path outside allowed directories: ${absolute} not in ${allowedDirectories.join(', ')}` | `lib.ts:110` |
| 2 | Link whose real fate falls out | `Access denied - symlink target outside allowed directories: ${realPath} not in ${…}` | `lib.ts:119` |
| 3 | Real Father Out of the allowlist | `Access denied - parent directory outside allowed directories: ${realParentPath} not in ${…}` | `lib.ts:131` |
| 4 | Non-existent father | `Parent directory does not exist: ${parentDir}` | `lib.ts:135` |

Fixed as contract in `__tests__/lib.test.ts:172` and `:205`.

**Verdict: Yes distinguishes "prohibited" from "no exists" — FileX should not copy this as.** Specifically:

1. **A stall of existence.** The message 4 is distinguished from the 1-3. For a route passing the lexicon filter (i.e., *inside* the agent may sound the existence of the directory tree: "father does not exist" vs. success. It is an oracle **limited to the interior of the allowlist**, because the lexic check of the passage 4 short before touching the album for all outside (`lib.ts:107-111`). That's a right design decision that **yes, it is appropriate to copy**: first the pure preaching, then the E/S.
2. **Full allowlist fugue** in messages 1-3 (`allowedDirectories.join(', ')`). On this server it doesn't matter because the allowlist is already published to the model by means of the tool `list_allowed_directories` (`index.ts:702`, `index.ts:715`). In FileX, if the root policy is sensitive (e.g. it contains routes from other users or a tenant), **this is a leak**.
3. **Off-the-ground waterbox route fugue**: the message 2 print `realPath`, that **by definition is out of the allowlist** (`lib.ts:119`). And the 3 print `realParentPath`, same as above (`lib.ts:131`). The agent learns where the link points. This is leakage of information about the host file system, and it is the worst of the four.
4. **Error propagation**: `read_multiple_files` does not propagate the exception, the **serialized by route** in the result (`index.ts:345`, `return \`${filePath}: Error - ${errorMessage}\``). A single `tools/call` with N paths returns N responses from the oráculo. Igual en `searchFilesWithValidation`, que silencia el error y sigue (`lib.ts:407-409`).

**Recommendation for FileX**: one single constant message for the four cases, of the type `ruta no accesible`, without interpolating the route requested, without the allowlist, and of course without the route solved. The detail goes to the log of the server (stderr), not to the MCP response `read_multiple_files`-equivalents must return the same opaque message per element.

### A.5 `roots-utils.ts` and the concept of *roots* of MCP

**Description.** *Roots* is a mechanism of the MCP protocol itself in which **the client** (Claude Desktop, VS Code, ...) declares to the server what directories are their work area. It is a client capacity, not the server: it is announced in `capabilities.roots` during the `initialize`.

**How to negotiate** — the flow is in `index.ts:748-773` and described in `README.md:36-63`:

1. The server starts, optionally with directories by arguments (`index.ts:45-67`). If there's none, it starts empty and says it by stderr (`index.ts:777-779`).
2. In `server.server.oninitialized` (`index.ts:750`) query `getClientCapabilities()` (`index.ts:751`).
3. If the customer supports roots (`index.ts:752`), the **server** the customer list `listRoots()` — request **server→client**, reverse direction to the usual (`index.ts:754`).
4. `getValidRootDirectories` (`roots-utils.ts:52-77`) validate each root: accept `file://…` (via `fileURLToPath`) or plain route (`roots-utils.ts:15`), expand `~` (`:16-18`), `path.resolve` (`:19`), **`fs.realpath`** (`:20`, with the comment `Includes symlink resolution for security` in `:47`), `normalizePath` (`:21`), and discards what is not available or is not a directory (`:65-70`). The discards go to stderr, **no** customer (`:60`, `:69`, `:72`).
5. **The roots of the REEMPLAZAN customer completely allowlist**, don't add up (`index.ts:181` `allowedDirectories = [...validatedRootDirs]`; `README.md:29` *«completely replace any server-side Allowed directories»*). If the customer returns 0 valid roots, the previous (`index.ts:184-186`).
6. **Hot Update**: the server records a handler `notifications/roots/list_changed` (`index.ts:736`) that asks again the list and replaces the allowlist (`index.ts:738-742`). Without rebooting the server.
7. Yes, the client **no** supports roots and there were no arguments → the server **failure to initialize** with a message that explains the two alternatives (`index.ts:767`). Fail-closed.

**Relevance for FileX**: is exactly the problem that `PLAN-ORQUESTADOR.md:266-271` it describes how "we have to invent." We must not invent it: it is protocol. FileX should (a) declare that the allowlist can be fed by roots, (b) replace and not accumulate, (c) fail when initializing if there is no root. The Python version of the MCP SDK exposes `session.list_roots()` and equivalent notification **[unverified — I haven't inspected the SDK Python in this repo]**.

Trust matrix that FileX should evaluate: roots come **of the client**, i.e. the environment where the LLM lives. If the FileX threat model includes a compromised customer or prompt injection that manipulates the client's configuration, accepting arbitrary roots expands the surface. The reference server accepts it without restriction. A more conservative design for FileX: **intersecting** the customer's roots with an unchanging server allowlist, instead of replacing it.

### A.6 Portability to Python

#### Pure logic (bearable) 1:1, without Node units)

`path-validation.ts:11-86` **whole** is pure logic: type checks, null bytes, syntactic normalization and comparison of prefixes. No call to `fs`. It is what must be translated literally, including the discipline of fail-closed and the `+ sep` of the line 84.

Specific translation:

| Node | Python | Pitfall |
|---|---|---|
| `path.normalize(p)` | `os.path.normpath(p)` | Lexicon equivalent `normpath` **preserves** a `//` initial (POSIX permits); `path.normalize` node's practice difference too. |
| `path.resolve(p)` | `os.path.abspath(p)` | **NOT TO `Path.resolve()` nor `Path(p).absolute()`**. `Path.resolve()` solves symbolic links, and here we need the form **unsolved lex** for the first layer. `os.path.abspath` = `normpath(join(getcwd(), p))`, that's what he does `path.resolve`. |
| `path.isAbsolute(p)` | `os.path.isabs(p)` | On Windows `os.path.isabs('\\foo')` returns `True` even if it is relative to the unit. It must be reinforced: in Windows require drive letter or UNC prefix. Node has the same defect but the layer 1 it covers it because it's already done `resolve`. |
| `path.sep` | `os.sep` | — |
| `normalizedPath.startsWith(dir + sep)` | `PurePath(p).is_relative_to(PurePath(d))` (3.9+) **or** `os.path.commonpath([p, d]) == d` | `is_relative_to` it's purely lexicon → right here. `commonpath` starts `ValueError` if the routes are in different units: capture and return `False`. Ojo: `str.startswith` without the `+ sep` reintroduces prefix vulnerability. |
| capitalize on unity (`path-utils.ts:98-100`) | `os.path.normcase(p)` | **Improvement of reference**: `normcase` in Windows, everything goes to tiny and `/`→`\`, by closing the capital/minuscule gap of §A.3. In POSIX it is identity, so it can always be applied. |
| `p.includes('\x00')` | `'\x00' in p` | Python also launches `ValueError: embedded null byte` in the calls `os`, but the lexic check must go before. |

#### Node API Dependant (we need to rewrite, not translate)

| Node | Python | Note |
|---|---|---|
| `fs.realpath(p)` (`lib.ts:116`, `:128`, `index.ts:53`, `roots-utils.ts:20`) | `os.path.realpath(p, strict=True)` (3.10+) or `Path(p).resolve(strict=True)` | **Use `strict=True`**: with `strict=False` (by default `os.path.realpath`) there is no `FileNotFoundError` and the ENOENT branch is lost `lib.ts:122-137`, which is where the validation of the parent directory lives. |
| `os.homedir()` (`path-utils.ts:121`) | `Path.home()` / `os.path.expanduser('~')` | `expanduser` Python **also** expand `~usuario`, the point that the reference does not. Decide if you want; the conservative is not to allow it. |
| `fs.writeFile(…, {flag:'wx'})` (`lib.ts:165`) | `os.open(p, os.O_WRONLY \| os.O_CREAT \| os.O_EXCL)` | Exactly equivalent. |
| `fs.rename` at the (`lib.ts:174`, `:272`) | `os.replace(src, dst)` | `os.replace` is atomic and overwritten on both platforms (`os.rename` fails if it exists in Windows). |
| `fileURLToPath` (`roots-utils.ts:6,15`) | `urllib.request.url2pathname` + `urlparse`, or `Path(urlparse(u).path)` with de-scaping | Watch out `file:///C:/…` in Windows: you have to remove the initial bar. |
| `fs.stat` / `isDirectory` (`index.ts:73-74`, `roots-utils.ts:65-66`) | `os.stat` / `stat.S_ISDIR` | — |
| `path-utils.ts` complete (`convertToWindowsPath`, WSL, `/c/`) | **rule out unless it is necessary** | They're patches for it `fs` of Node works within WSL (`path-utils.ts:11-15`). FileX only needs it if it accepts paths in shape `/c/…` or `/mnt/c/…` as LLM input. Otherwise, it is complex without benefit and bug surface. |

#### Where Python can do it **best** that the reference

Node has no way to open a file without following links or operating relative to a directory descriptor; that's why the reference is left with the TOCTOU documented in §A.2. Python is:

- `os.open(p, os.O_RDONLY | os.O_NOFOLLOW)` (POSIX) — fails with `ELOOP` if the final component is a link. Close the test case `__tests__/path-validation.test.ts:932`.
- `os.open(name, flags, dir_fd=fd_del_directorio)` — resolution concerning an already validated fd, immune to the parent becoming a link later. Close the case `:784`.
- Validate and **stay with the descriptor open** during all conversion, instead of re-opening by route. It is the correct pattern for FileX because conversions are long.
- `os.stat(fd)` on the fd already open to check `st_dev`/`st_ino` against the validated.

In Windows there is no `O_NOFOLLOW`; the equivalent is to open with `FILE_FLAG_OPEN_REPARSE_POINT` via `ctypes`, or accept risk and compensate with work directory permissions. **[unverified — out of reach of this repo]**

---

## B) `servers/src/everything` — protocol capacity inventory

Demonstration server that exercises the entire protocol (`README.md:11`: *«not intended to be a useful server, but rather a test server for builders of MCP clients»*). Complete inventory in `docs/features.md`.

### B.1 Capacity declared by the server

`server/index.ts:53-74`:

```
tools:     { listChanged: true }        // server/index.ts:54-56
prompts:   { listChanged: true }        // server/index.ts:57-59
resources: { subscribe: true,
             listChanged: true }        // server/index.ts:60-63
logging:   {}                           // server/index.ts:64
tasks:     { list, cancel,
             requests: { tools.call } } // server/index.ts:65-73
```

More `instructions` (`server/index.ts:37`, `:75`) — text of instructions at server level that the client delivers to the model.

### B.2 Capabilities consumed **of the client**

- **roots** — `server/roots.ts:31-89`. It's just sync if `clientCapabilities?.roots !== undefined` (`server/roots.ts:32-33`); cachea per `sessionId` (`server/roots.ts:8-11`, `:44`) and log the handler `list_changed` (`server/roots.ts:78-81`).
- **sampling** — the server asks the **client** to execute a LLM inference: `tools/trigger-sampling-request.ts` (`docs/features.md:27`).
- **elicitation** — the server asks **data to the user** in the middle of a call: `tools/trigger-elicitation-request.ts`, form mode with strings/numbers/booleanos/enums and format validation (`docs/features.md:25`; scheme in `tools/trigger-elicitation-request.ts:56`; the result brings `action` ∈ `accept`/`decline`/`cancel`, `tools/trigger-elicitation-request.ts:184`, `:213`, `:218`).
- **elicitation in URL mode** — `mode:"url"`, to send the user to complete something in the browser; includes the MCP error `-32042` `UrlElicitationRequiredError` (`docs/features.md:26`).
- **bidirectional tasks** — the client executes as background server requests (`docs/features.md:87-98`).

### B.3 Other mechanisms exercised

- **Progress notifications**: `notifications/progress` with `progressToken` of the `_meta` of the request (`tools/trigger-long-running-operation.ts:50`, `:57-64`).
- **Resource subscriptions**: `resources/subscribe` / `unsubscribe` + `notifications/resources/updated` per meeting (`docs/features.md:46-51`).
- **Structured Logging**: 8 levels, with `logging/setLevel` controlled by the client (`docs/features.md:53-57`); shipping `server.sendLoggingMessage` (`server/roots.ts:47-54`).
- **Completions**: autocomplete of prompt arguments with helper `completable` of the SDK (`prompts/completions.ts`; `docs/features.md:36`). Note that **no** appears in the block `capabilities` of `server/index.ts:53-74` — SDK adds it alone when registering a complete prompt. **[not verified in the SDK]**
- **Resource templates**: Parameterized URIs `demo://resource/dynamic/text/{index}` (`docs/features.md:41-42`).
- **Sessional resources**: dynamic record with `demo://resource/session/<name>`, only as long as the session lasts (`resources/session.ts:17-19`, `:32-80`; re-registration securely erasing the previous, `resources/session.ts:57-62`).
- **`resource_link` as type of result content**: `{type:"resource_link", ...}` (`resources/session.ts:79`; `tools/get-resource-links.ts:43`).
- **`structuredContent` + `outputSchema`**: result typed with backward compatibility (`docs/features.md:19`).
- **Annotations tool**: `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` (`tools/gzip-file-as-resource.ts:50-55`).
- **Annotations of content**: `priority` and `audience` by block (`docs/features.md:13`).
- **Conditional Register of Tools** according to the customer's capabilities, `oninitialized` (`server/index.ts:94-97`).
- **Three transports**: stdio, SSE (precado) and Streamable HTTP (`index.ts:11-24`).

### B.4 What FileX is missing

FileX only contemplates **tools**. Sorted by real utility for a converter:

| Capability | Concrete utility in a converter | Priority |
|---|---|---|
| **`resource_link` as a way out** | Is **the correct answer** instead of returning 40 MB in base64 inside `CallToolResult` (or a route that the customer may not read), a link is returned to a resource that the customer reads whenever and as he wants `tools/gzip-file-as-resource.ts:100-121`: convert → registration of appeal → returns `resourceLink` or `resource` according to the parameter `outputType` (`tools/gzip-file-as-resource.ts:35-40`). It is literally the case of using FileX with gzip instead of a conversion. | **High** |
| **Sessional resources** | Hold the previous point: the converted output lives while the session lasts, without rinsing the user's disk or demanding that the LLM choose a writing path (which is where the half of the risk of §D comes from). `resources/session.ts:32-80`. | **High** |
| **Progress notifications** | A PDF conversion→Markdown with OCR takes minutes. Unprogressed, the customer does not distinguish "working" from "paying" and the user cancels. `tools/trigger-long-running-operation.ts:50-64`. | **High** |
| **Roots** | Feed the allowlist from the customer (§A.5). Removes the manual route configuration and is the mechanism provided for by the protocol. `server/roots.ts:31-89`, `filesystem/index.ts:748-773`. | **High** |
| **Elicitation** | Ask the **user**, not the model, when conversion is ambiguous or destructive: "the PDF is protected, does it contras?", "the destination already exists, do I overwrite?", "this will take a while, 8 min and use the GPU, do I?" is the point of human consent that a conversion with writing lacks. `tools/trigger-elicitation-request.ts`, result `accept`/`decline`/`cancel` (`:184`, `:213`, `:218`). | **High** |
| **Tasks (SEP-1686)** | Long conversions as a task with `taskId`, status polling, cancellation (`tasks.cancel`). Structured alternative to progress for minutes. `docs/features.md:59-105`, capacity `server/index.ts:65-73`. It is recent; verify support on the SDK Python before committing. **[not verified]** | Media |
| **Logging** | Send diagnosis of conversion (what motor the orchestrator chose, why it fell to a failedback) to the client with controllable level by him, instead of to stderr. `docs/features.md:53-57`. It fits with the idea of multi-motor orchestrator `PLAN-ORQUESTADOR.md`. | Media |
| **`structuredContent` + `outputSchema`** | Return `{formato_origen, formato_destino, motor, paginas, tiempo, avisos[]}` tip instead of prose the model has to parsear. `docs/features.md:19`. | Media |
| **Annotations tool** | `destructiveHint:true` in the tools they write, `readOnlyHint:true` clients use them to decide when to order confirmation. See the systematic use of `filesystem/index.ts:370`, `:400`, `:425`, `:629`. Cost: zero. | Average (low fruit) |
| **Resources + templates** | Exhibit the supported format catalog and the conversion matrix as a readable resource, instead of putting it in the tool description. `docs/features.md:41-44`. | Drops |
| **Prompts** | Guided flows ("turn this folder to Markdown for RAG"). Little value compared to the above. `docs/features.md:32-37`. | Drops |
| **Completions** | Autocomplete the target format in customers who support it. `prompts/completions.ts`. | Drops |
| **Sampling** | The server would ask the customer for an inference. For a converter, difficult to justify except for post-process (e.g. describing images). `docs/features.md:27`. | Low / avoid |
| **Resource subscriptions** | "Let me know when I change this file and revert it." Interesting but out of reach. `docs/features.md:46-51`. | Drops |

---

## C) `servers/src/fetch` — remote resources

A single relevant file: `fetch/src/mcp_server_fetch/server.py`, 288 lines, **on Python** (useful as a direct reference for FileX. It displays a tool `fetch` (`server.py:200-206`) and a prompt `fetch` (`server.py:212-220`).

### C.1 What it does

| Control | ¿It does? | Evidence |
|---|---|---|
| **`robots.txt`** | **Yes**, and it's his distinctive feature. Before each autonomous fetch calls `check_may_autonomously_fetch_url` (`server.py:234-235`), download `<esquema>://<host>/robots.txt` (`server.py:48-63`, `:77-81`), I'll give it up **Protego** (`server.py:98`) and deny if `can_fetch` it's fake (`server.py:99-108`). A 401/403 to ask robots.txt is interpreted as "prohibited" (`server.py:87-91`); a 4xx any one is interpreted as "permitted"" (`server.py:92-93`). You can disable with `--ignore-robots-txt` (`server.py:183`, `:234`). | |
| **User-Agent differentiated** | **Yes**, and is a remarkable design detail: A different AU for an autonomous fetch of the agent (`ModelContextProtocol/1.0 (Autonomous; …)`, `server.py:23`) and for fetch initiated by the user via prompt (`(User-Specified; …)`, `server.py:24`). The route of the prompt **no** check robots.txt (`server.py:265` call `fetch_url` directly), because there is a human in the loop. | |
| **Trinc of returned content** | **Yes**: `max_length` by default 5000, limit 1 000 000 (`server.py:155-163`), with `start_index` for pager (`server.py:164-171`, applied `server.py:244`). | |
| **Timeout** | **Partial**: 30 s explicit in the main fetch (`server.py:125`). The request for `robots.txt` **he's not wearing `timeout`** (`server.py:77-81`) and remains with the httpx defect. | |
| **Configurable Proxy** | Yes (`server.py:119`, `:184`). | |
| **Validation of destination / blocking of private ranges** | **NO** | |
| **Download-size limit** | **NO** | |
| **Scheme Restriction** | **NO** beyond what you accept `pydantic.AnyUrl` (`server.py:154`) | |
| **Re-validation after redirect** | **NO**: `follow_redirects=True` without checking the final destination (`server.py:123`) | |

### C.2 What **no** does: the official reference is vulnerable to SSRF and admits it

`fetch/README.md:12`:

> *This server can access local/internal IP addresses and may represent a security risk. Exercise caution when using this MCP server to ensure this does not expose any sensitive data.*

That is: **the official reference does not resolve the SSRF, declares it as a risk assumed.** In detail:

1. **No black list of private ranks**: nothing prevents anything from anything `http://127.0.0.1:8080/admin`, `http://[::1]/`, `http://169.254.169.254/latest/meta-data/` (cloud-intensive metadata), `http://10.0.0.5/`, no internal names. There is neither a previous DNS resolution nor checking the target IP in all `server.py`.
2. **No Schema Restriction**: `AnyUrl` (`server.py:154`) accepts any scheme; the effective filtering does httpx when failing. There is no explicit check `scheme in {"http","https"}` as it does exist in `everything/tools/gzip-file-as-resource.ts:139-147`.
3. **Redirects without re-validar** (`server.py:123`, and also in robots.txt `server.py:79`): even if the initial URL was validated, `302` towards `169.254.169.254` the skiing. This is the failure that makes useless any validation made only on the input URL.
4. **No limit of bytes**: `response.text` (`server.py:135`) materializes the body **complete** in memory. `max_length` (`server.py:244`) trunca **after**. A endpoint that serves 5 GB tore the process. The only barrier is the timeout 30 s.
5. **The robots.txt is itself a vector**: `check_may_autonomously_fetch_url` makes a HTTP request to `host/robots.txt` (`server.py:77-81`) **before** any other check, without explicit timeout and following redirects. The "defense" is the first shot of the SSRF.

**Conclusion for FileX**: `fetch` **no** is the reference to copy for remote resources. The only thing that is profitable is (a) the autonomous/manual UA pattern and (b) the use of Protegue for robots.txt, if FileX will download on its own.

### C.3 The good reference is in `everything`, not in `fetch`

`everything/tools/gzip-file-as-resource.ts` **yes** implements the controls that to `fetch` is missing, and is in fact the closest analog to FileX (receive a URL, process the file, returns a resource):

- **Allowlist of schemes** explicit: only `http:`, `https:`, `data:` (`gzip-file-as-resource.ts:139-147`).
- **Allowlist domains** per environment variable `GZIP_ALLOWED_DOMAINS`, with exact match or suffix `.dominio` (`gzip-file-as-resource.ts:21-24`, `:148-159`). Empty = all allowed (demo selection, not production).
- **Real-size limit, not just header** (`gzip-file-as-resource.ts:180-244`). The comment `:200-201` is the pedagogical point:
  > *we can't trust the Content-Length header: a malicious or clumsy server could return much more data than advertised. We check it here for early bail-out, but we still need to monitor current bytes read below.*
  Check `content-length` to abort soon (`:202-210`) **and also** account bytes read chunk to chunk, canceling the reader when passing (`:219-231`). 10 MB by default (`:11-13`).
- **Timeout with `AbortController`** and `clearTimeout` in `finally` (`gzip-file-as-resource.ts:184-191`, `:245-247`), 30 by default (`:16-18`).
- **All set up by environment**, not hardcoded (`:11-24`).

What **neither either** covers: private IP blockage or re-validation after redirect (`fetch(url, {signal})` in `:195` if FileX accepts URLs, that remains its own work: solving the DNS, checking the IP against private/link-local/loopback/CGNAT ranges, and **repeat the check in each redirect step** (or disable the redirects and follow them by hand).

---

## D) What FileX should do differently

`filesystem` protects the **read and write files by an agent**. FileX does three more things than the reference does not contemplate at all: **choose output routes**, **launches external processes** on those routes, and **processes unreliable content**. What's next is what's not covered.

### D.1 Outputs Scripture

- **One single allowlist to read and write.** `validatePath` does not distinguish operation: the same list serves `read_text_file` and stop `write_file` (`lib.ts:99` it's called the same from `index.ts:192` and from the writing handler). For a converter that is too permissive: the model can ask to write the result **on top of the top** from any readable file. FileX needs **root of reading root of writing**, with default writing in a server’s own staging.
- **Silent overwriting.** `writeFileContent` overwrite without warning `rename` at the (`lib.ts:167-180`). A converter that writes `informe.pdf` on a `informe.pdf` existing destroys data from the user without resource. FileX: **non-clobber by default**, automatic or `elicitation` (§B.4) to request confirmation.
- **Name of output chosen by the model.** The reference does not heal the `basename`: no Windows reserved name filter (§A.3), neither endpoints/spaces, nor ADS, nor dangerous extensions (`.lnk`, `.url`, `.desktop`, `.scf`), nor control that the resulting extension case with the actually produced format.
- **Temporary within the user space.** Both `writeFileContent` (`lib.ts:171`) as `applyFileEdits` (`lib.ts:269`) create `${filePath}.${hex}.tmp` **next to the target file**, that is to say within the allowed root. If the process dies, there is garbage in the user directory. FileX, which produces large files and uses external processes that can die, should use a self-sustained staging directory with guaranteed cleaning, and move to the destination only at the end.

### D.2 External processes — **zero coverage in reference**

`filesystem` this is all FileX's own work:

- **Option injection.** LibreOffice, FFmpeg, Ghostscript, Pandoc and qpdf interpret arguments that begin with `-`/`--`. A file called `--outdir=/etc` pass the filter `validatePath` without problem (it is a valid file name within the allowed root) and then it is an option for the binary. Mitigation: separator `--` when the binary supports it, or always absolute and never relative routes, or better: **rename an opaque name in the staging** before invoking.
- **Never `shell=True`.** `subprocess` with list of arguments, without `shell`, `env` minimum and controlled, `cwd` fixed at staging.
- **Arguments that the model controls partly** (quality, DPI, page range, FFmpeg filters): validate against lists and closed numerical ranges, never pass free routes. FFmpeg's filtergraphs and options `-sDEVICE`/`-dSAFER` of Ghostscript are full languages.
- **Child resources limits**: wall time, CPU, RSS, file size produced (`RLIMIT_FSIZE`), process number. Without this, a malicious conversion is a trivial DoS.
- **Insulation of the child**: LibreOffice and Ghostscript have had CERs. Validation of routes `filesystem` does not protect the converter itself from being the vector. Container, user without privileges, without network, or at least restricted profile. The project already has `docker/` — it's the place.
- **Potential of descriptors and environments**: the child should not inherit the stdio of the MCP transport or sensitive variables.

### D.3 Content, not routes

`filesystem` **don't look at the content at any time**. Worse: `read_media_file` decide the `mimeType` **by extension** (`index.ts:281-295`, table `:282-294` and `mimeTypes[extension] || "application/octet-stream"` in `:295`). For a reading server is acceptable; **for a converter would be a design failure**, because it determines which engine is invoked on the file. FileX needs:

- **Real-type Sniffing** (magic bytes / libmagic) and comparison to the declared extension; discrepancy = rejection or at least notice.
- **Zip bombs and decompression aniciousa**: compression ratio, accumulated decompressed size, depth. Applies to `.docx`/`.xlsx`/`.pptx`/`.odt`/`.epub`, that are ZIP.
- **Zip slip**: inputs with `../` in the name of the OOXML/ODF container. Note that validation `path-validation.ts` is reusable here — the same preached, applied to ZIP entries against the extraction directory.
- **XXE and external entities** in SVG, ODF, OOXML, XML.
- **PDF with JavaScript, launch actions, or remote resources**; **office macros**; **malicious embeby sources**.
- **Input and Output Size Limit.** The reference has none: `readFileContent` read the entire file in memory (`lib.ts:157-159`) and `searchFilesWithValidation` no depth limit or number of results (`lib.ts:374-415`).

### D.4 TOCTOU: FileX has it **worse** that the reference

In `filesystem` the window between `validatePath` and the operation is microseconds. In FileX, between validating the route and that FFmpeg finishes reading it can pass **minutes**, and the reading makes it **other process** that knows nothing about the allowlist (`'wx'` + `rename`, `lib.ts:161-185`) can not be applied to an external binary that opens the route on its own.

Recommended strategy: **copy the entry to the private staging after validating it** and pass to the external process the staging route, never the one of the user. Thus the external binary never sees a route that the agent controls, and the TOCTOU window is reduced to the copy. Additionally, keep the fd open during the copy (`O_NOFOLLOW`, §A.6) and check `st_dev`/`st_ino`.

### D.5 Model of confidence of roots

`filesystem` accepts customer roots **replacing** the server allowlist without more (`index.ts:181`, `README.md:29`). If FileX writes files and launches processes, it is better to be conservative: **intersecting** the customer's roots with an unchanging server allowlist, instead of replacing it.

### D.6 Opaque errors

See §A.4. FileX should not copy the messages `lib.ts:110,119,131,135`.

---

## E) Table of verdicts

| Component | File: line | Verdict | Note |
|---|---|---|---|
| `isPathWithinAllowedDirectories` — preached of containment | `path-validation.ts:11-86` | **adapt to Python** | Pure logic 1:1. Keep order and fail-closed `startsWith(dir+sep)` by `is_relative_to` and add `os.path.normcase`. |
| Discipline "lexic before E/S" | `lib.ts:107-111` | **copy verbatim** | Design decision, no code. Avoid the disk leak information about prohibited routes. |
| Double validation: route ordered + actual route | `lib.ts:108` and `lib.ts:118` | **copy verbatim** | The pattern, not the code. |
| Always return the canonical route by calling you | `lib.ts:121` | **copy verbatim** | No layer of the rear see the model route again. |
| ENOENT branch → validate the real father | `lib.ts:122-137` | **adapt to Python** | `os.path.realpath(p, strict=True)` + `FileNotFoundError`. Imprescindible for output files. |
| Save original **and** resolved in the allowlist | `index.ts:41-67` | **adapt to Python** | Need in macOS (`/tmp`→`/private/tmp`) and any root linked. |
| Inaccessible root filter + abort if no | `index.ts:70-88` | **adapt to Python** | Fail-closed at start. |
| `expandHome` (`~`) | `path-utils.ts:119-124` | **adapt to Python** | `Path.home()`. Decide whether to allow `~usuario` (the reference does not allow; recommended not to allow). |
| Brush of null bytes | `path-validation.ts:23-25,47-49` | **copy verbatim** | Trivial and necessary. |
| `+ path.sep` against vulnerability of prefix | `path-validation.ts:84` | **copy verbatim** | The classic bug that prevents `__tests__/path-validation.test.ts:63`. |
| Windows drive root management | `path-validation.ts:77-82` | **adapt to Python** | Only case-insensitive point. At Python, generalize with `normcase`. |
| Resolution of routes relative to each root | `lib.ts:76-96` | **only as a reference** | Discussible behavior: choose "the first root that fits", which is ambiguous with several roots. FileX: **demand absolute routes** and reject the relative. |
| `normalizePath` (WSL, `/c/`, UNC, quotes) | `path-utils.ts:39-112` | **only as a reference** | Almost everything is patches for `fs` from Node in WSL. Just carry the UNC and drive letter handle if FileX supports Windows. |
| `convertToWindowsPath` | `path-utils.ts:9-32` | **does not apply to FileX** | Except FileX accepts `/c/…` or `/mnt/c/…` of LLM. |
| Detailed error messages | `lib.ts:110,119,131,135` | **does not apply to FileX** | An oracle of existence + escape of the allowlist and out-of-the-ground routes. Replace with a unique opaque message. |
| `list_allowed_directories` | `index.ts:702-717` | **only as a reference** | Policy Decision: Publishing the roots to the model is comfortable, but it is dissemination. |
| Write `'wx'` + `rename` at the | `lib.ts:161-185` | **adapt to Python** | `os.open(O_EXCL)` + `os.replace`. Change the time to a private staging, not next to the destination. |
| `applyFileEdits` (edit by text + diff) | `lib.ts:194-282` | **does not apply to FileX** | A converter does not edit files by text match. |
| `tailFile` / `headFile` | `lib.ts:285-372` | **does not apply to FileX** | |
| `searchFilesWithValidation` | `lib.ts:374-415` | **only as a reference** | The pattern "value each entry during the tour" (`lib.ts:390`) is good; lack of depth and results limit. |
| `getFileStats` | `lib.ts:144-155` | **adapt to Python** | Trivial (`os.stat`). Useful for the pre-translated checkup. |
| `read_media_file` (MIME by extension) | `index.ts:280-295` | **does not apply to FileX** | Antipatron for a converter: the type must come from the content. |
| Tool annotations (`destructiveHint`…) | `index.ts:370,400,425,629` | **copy verbatim** | Zero Cost, immediate value for customers. |
| `roots-utils.ts` — validation of MCP roots | `roots-utils.ts:13-77` | **adapt to Python** | With a change of policy: **intersecting** with the server allowlist instead of replacing it. |
| Refurbishment Negotiation (init + `list_changed`) | `index.ts:723-773` | **adapt to Python** | It's protocol, not invention `index.ts:767`. |
| TOCTOU tests as gap documentation | `__tests__/path-validation.test.ts:679,784,932` | **copy verbatim** | Copy the **cases**, not the code: they are the catalog of what FileX should close with `O_NOFOLLOW`/`dir_fd`. |
| `everything` — pattern `resource_link` + session | `everything/tools/gzip-file-as-resource.ts:94-121`, `everything/resources/session.ts:32-80` | **adapt to Python** | The exact mold to return the converted file. |
| `everything` — `fetchSafely` (royal bytes limit + timeout) | `everything/tools/gzip-file-as-resource.ts:180-248` | **adapt to Python** | If FileX accepts URLs. Add private IP block and redirect re-validation, which is missing. |
| `everything` — `validateDataURI` (allowlist of schema and domain) | `everything/tools/gzip-file-as-resource.ts:135-168` | **adapt to Python** | Idem. |
| `everything` — progress notifications | `everything/tools/trigger-long-running-operation.ts:50-64` | **adapt to Python** | Conversions of unsighted minutes = cancellations. |
| `everything` — elicitation | `everything/tools/trigger-elicitation-request.ts` | **adapt to Python** | PDF Password, Overwriting Confirmation, GPU Cost. |
| `everything` — tasks (SEP-1686) | `everything/docs/features.md:59-105` | **only as a reference** | Verify support on the SDK Python before committing. **[not verified]** |
| `everything` — sampling | `everything/docs/features.md:27` | **does not apply to FileX** | Uncoated cyst, no case of clear use. |
| `fetch` — robots.txt with Protest + Autonomous/manual AU | `fetch/…/server.py:23-24,66-108` | **only as a reference** | Good pattern of "there is human in the loop → different policy". |
| `fetch` — everything else | `fetch/…/server.py` | **does not apply to FileX** | SSRF without mitigating, admitted to `fetch/README.md:12`. No size limit, no re-valuation of redirects, no schema filter. **Don't copy.** |

---

## F) Executive summary

1. **The realm allowlist doesn't have to invent it.** `path-validation.ts` (86 lines) + `validatePath` (`lib.ts:99-140`) they're MIT, they're tested with ~1000 test lines and solve traversal, common prefixes, null bytes, symbolic links nesting, non-existent files via parent directory and Windows drives. It is a weekend of porte to Python, not a design from zero.
2. **What the reference does leave open, and its own tests show it**: TOCTOU on reading (`__tests__/path-validation.test.ts:932`) and in linked parents (`:784`). Python can close it better than Node with `O_NOFOLLOW` and `dir_fd`.
3. **Three Windows Hollows** that the reference does not cover and FileX does need: case-insensitive comparison, reserved device names (`CON`, `NUL`, `AUX`…) and healed of `basename` output.
4. **The error messages from the reference cannot be copied**: distinguish "prohibited" from "no exists"" (`lib.ts:131` vs `lib.ts:135`), publish the full allowlist and filter resolute routes from outside the sandbox (`lib.ts:119`). `read_multiple_files` (`index.ts:345`) converts the oracle into a batch consultation.
5. **MCP Roots is protocol, not invention** (`index.ts:723-773`, `roots-utils.ts:13-77`). FileX should use it, but **intersecting** with a server allowlist instead of replacing it.
6. **FileX only contemplates tools and is lost what suits you most**: `resource_link` + session resources to return the output (`everything/tools/gzip-file-as-resource.ts:94-121`), progress notifications for long conversions, and elicitation for human consent in overwriting and passwords.
7. **`fetch` it's a security antimodel** (SSRF admitted to your own README). The correct reference for downloading with limits is `everything/tools/gzip-file-as-resource.ts:135-248`, and yet you must add blocking of private ranges and re-validation of redirects.
8. **The genuinely new FileX** (and therefore the actual work of security) is what no reference server does: **choose writing routes**, **launch external processes** and **process hostile content**. There is no where to copy — but it is a different and smaller problem than "designing the white list from scratch".
