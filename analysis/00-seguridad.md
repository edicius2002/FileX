# Security practices in conversion orchestrators

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-seguridad.md)

Defensive audit, reading only, about the six cloned orchestrators
`repos/orchestrators/`. The aim is not to target other projects but to **decide which defenses to build FileX**, that will do exactly the same thing they are: to feed a dozen pairs in C with unreliable files.

All routes are relative to `repos/orchestrators/`. Each statement goes with `fichero:línea`.
When a defence does not exist, it is explicitly stated and indicated that the absence was verified by thorough search, not by inference.

**FileX threat model, which conditions all reading:** FileX will be displayed as MCP server. The one who asks for conversion can be an IA agent, not a person. That changes three things regarding all audited projects:

1. **The entry route is arbitrary.** None of these six receives a file system path: they all receive an HTTP upload and write them the file. FileX will receive
   `/home/user/loquesea` it's a kind of risk that **none of the six have to solve**, and therefore there is nothing to copy.
2. **The caller is persuasible.** An agent can be induced by the content of a document that has just read to ask for a specific conversion. The request comes "autheticated" and is malicious.
3. **Volume is nonhuman.** An agent loop can issue a thousand requests in a minute without any hostile intentions.

---

## Comparative table

| Repo | 1. Process invocation | 2. Names and routes | 3. Resource limits | 4. Isolation | 5. Engine confidence | 6. Network area |
|---|---|---|---|---|---|---|
| **ConvertX** | Yes | Yes | **No** | **No** | **No** | Partial |
| **transmute** | Yes | Yes | Partial | **No** | **No** | Yes |
| **SnapOtter** | Yes | Yes | Partial | Partial | Partial | Partial |
| **gotenberg** | Yes | Yes | Partial | Partial | Partial | **No** |
| **morphos** | **No** | Partial | **No** | Partial | **No** | **No** |
| **Stirling-PDF** | Yes | Yes | Partial | **No** | Partial | **No** |

Quick reading of the table:

- **The dimension 1 is resolved in the ecosystem.** Five out of six use shellless argument array. Classic command injection is a problem understood. The exception, morphos, is also the abandoned project.
- **The dimension 5 it's the collective hole.** **None of the six distributes one `policy.xml` own of ImageMagick** (verified: `find -iname policy.xml` about the six trees does not return anything. Two of them also *weaken* the distribution.
- **The dimension 3 no one approves it.** The repeated pattern is not "there are no limits" but rather worse to detect: **the limits exist, are well written and come deactivated from factory**.
- **The dimension 4 approved by no one.** Only morphos and dripenberg declare `USER` in your final Dockerfile; ConvertX, transmute and Stirling-PDF run as root.

---

## Gravity-deniable

### CRITIC

#### C1 — morphos: command injection by the name of the uploaded file

`morphos/pkg/files/documents/docx.go:126-130`

```go
cmdStr := "libreoffice --headless --convert-to pdf:writer_pdf_Export --outdir %s %q"
cmd := exec.Command(
    "bash",
    "-c",
    fmt.Sprintf(cmdStr, "/tmp", docxFilename),
)
```

The complete chain is passed to `bash -c`. `docxFilename` it's coming from `filepath.Join("/tmp", d.filename)` (`docx.go:84`), and `d.filename` is the name that the user put in the multipart: it flows from
`fileHeader.Filename` (`morphos/main.go:429`) → `files.BuildFactory(fileType, fileHeader.Filename)` → `NewDocumentFactory` → `documents.NewDocx(d.filename)` (`morphos/pkg/files/document_factory.go:29`).

The verb `%q` **it's not a defense enough here**. `%q` of Go produces a string verbatim of Go:
eslayer `"` and `\`, but leave intact `$` and the inverted quotes, which are precisely the characters that bash continues to expand *inside* double quotes. The substitution of commands survives the eslayer.

The same pattern, with the same origin, in `morphos/pkg/files/documents/pdf.go:324-328`:

```go
cmdStr := "libreoffice --headless --infilter='writer_pdf_import' --convert-to %s --outdir %s %q"
cmd := exec.Command(
    "bash",
    "-c",
    fmt.Sprintf(cmdStr, `docx:"MS Word 2007 XML"`, "/tmp", pdfFile.Name()),
)
```

Here `pdfFile.Name()` from `os.CreateTemp("", p.filename)` (`pdf.go:297`), that uses the user name as a pattern and only adds a random suffix.

Precision matrix: the **through directories** it is blocked, but not by morphos code but by the standard library of Go, whose `multipart.Part.FileName()` applicable `filepath.Base`. The shell metacharacters nobody touches them. It is an accidental defense, and only covers one of the two kinds of attack.

Enlargement of deployment: `morphos/docker-compose.yml` mount the `/tmp` of the **host** inside the container (`volumes: - /tmp:/tmp`), and `uploadPath` is `/tmp` by default (`morphos/main.go:48-51`).

**No correction. morphos is unmaintenanced** — reason for more so that FileX doesn't reuse anything of it, and to treat this finding as a design lesson and not as a pending foreign bug.

#### C2 — Stirling-PDF: CORS with credentials and CSRF deactivated, by default

`Stirling-PDF/app/proprietary/src/main/java/stirling/software/proprietary/security/configuration/SecurityConfiguration.java:188`

```java
// Default to allowing all origins when nothing is configured
cfg.setAllowedOriginPatterns(List.of("*"));
```

and in the same class, `:218` → `cfg.setAllowCredentials(true);`

The second layer, independent, in
`Stirling-PDF/app/core/src/main/java/stirling/software/SPDF/config/WebMvcConfig.java:241` with
`.allowedOriginPatterns("*")` and `:260` `.allowCredentials(true)`.

`allowedOriginPatterns("*")` no emit `Access-Control-Allow-Origin: *`: **reflects `Origin` of the request**, which makes the combination with `allowCredentials(true)` the default value of the browser `system.corsAllowedOrigins` it's empty, so this is the factory setting.

And there is no counterweight, because CSRF is deactivated globally (`SecurityConfiguration.java:269`):

```java
http.csrf(CsrfConfigurer::disable);
```

Any web that visits an authenticated user can invoke the entire conversion API in its name **and read the answers**.

#### C3 — drip: zero default authentication on a surface that executes arbitrary JavaScript

`gotenberg/pkg/modules/api/api.go:204-205`

```go
fs.Bool("api-enable-basic-auth", false, ...)
fs.Bool("api-enable-oidc-auth", false, ...)
```

Both `false`; `api-bind-ip` empty (`api.go:196`) listens to all the interfaces, and the caller can make Chromium evaluate an arbitrary expression:
`gotenberg/pkg/modules/chromium/tasks.go:716` (`chromedp.Evaluate(expression, ...)`), because
`--chromium-disable-javascript` it's also `false` by default (`chromium.go:481`).

Added the SSRF output by webhook, with empty default lists (`gotenberg/pkg/modules/webhook/webhook.go:45-47`) and arbitrary headers controlled by the caller (`gotenberg/pkg/modules/webhook/client.go:80`).

**Honest context:** the declared threat model of drienberg is "inner service behind a gateway of trust", and the distance to a hard deployment are ~6 flags. It is not a carelessness, it is a default. But for FileX the lesson is reversed: **an unsafe default on a local MCP server is worse**, because there is no gateway and the "user" does not read documentation.

---

### ALTO

#### A1 — ConvertX: no timeout, no converter

Search `timeout|kill|SIGKILL|AbortSignal|maxBuffer` on `ConvertX/src/converters/*.ts`:
**zero results**. The 22 converters call `execFile` with a callback and nothing else, `ConvertX/src/converters/imagemagick.ts:476`:

```js
execFile(
  "magick",
  [...inputArgs, filePath, ...outputArgs, targetPath],
  (error, stdout, stderr) => { ... },
);
```

A single pathological file (a PDF with recursion, a SVG with `billion laughs`, a video with a corrupt stream) leaves a process alive indefinitely. There is nothing to pick it up.

#### A2 — ConvertX: Concurrence is unlimited by default, and the stumbling is not a pool

`ConvertX/src/helpers/env.ts:19-22` define `MAX_CONVERT_PROCESS` with **default value `0`**, and
`ConvertX/README.md:103` documents it as *"Set to 0 for unlimited"*. With that value,
`ConvertX/src/converters/main.ts:142-145`:

```js
function chunks<T>(arr: T[], size: number): T[][] {
  if (size <= 0) {
    return [arr];
  }
```

returns a single lot with everything, and `main.ts:163` starts **all** conversions at once.

And even if set up, the mechanism remains unlike a pool: `main.ts:163` stumbles into batches and waits for the entire lot to be finished before starting the next. A slow file blocks your batch mates while the kernels are idle. The actual use is the order of the
`1/n` in the worst case.

#### A3 — ConvertX: no limit of request size

`ConvertX/src/index.tsx:30`

```js
maxRequestBodySize: Number.MAX_SAFE_INTEGER,
```

No upload cap, no file number cap, and combined with A1 and A2. It is not an omission: it is an explicitly placed value to deactivate the limit.

#### A4 — ConvertX: the caller chooses the engine, and it is not checked that it supports the input format

`ConvertX/src/converters/main.ts:210`

```js
converterFunc = properties[converterName]?.converter;
```

`converterName` comes from the form (`ConvertX/src/pages/convert.tsx:59`,
`body.convert_to.split(",")[1]`). When supplied, it is used **directly**: the branch that verifies that the converter declares to endure the same origin→destination is the `else` (`main.ts:212-229`), that only runs when *no* was indicated converter.

The result is that the caller can force any engine over any file — for example direct arbitrary content to `latexmk` (`ConvertX/src/converters/xelatex.ts:26`), that will interpret it as TeX.

#### A5 — ConvertX: container as root, and Chromium sandbox deactivated for Calibre

`ConvertX/Dockerfile` does not contain any directives `USER` (verified by search: the file also fixed `ENV PATH="/root/.local/bin:${PATH}"`, confirming your 0). And in `Dockerfile:111`:

```dockerfile
ENV QTWEBENGINE_CHROMIUM_FLAGS="--no-sandbox"
```

Calibre renderiza HTML/EPUB unreliable with QtWebEngine, with the renderer sandbox deactivated, as root. There is no `seccomp`, `apparmor`, `cap_drop` and limits `ConvertX/compose.yaml`.

Without `policy.xml` own of ImageMagick (verified) despite installing `imagemagick-7.q16` and
`ghostscript` (`Dockerfile:49-76`), and without `-no-shell-escape` in the invocation of `latexmk`.

#### A6 — Stirling-PDF: the entire setup of limits `settings.yml` it's ineffective

`Stirling-PDF/app/common/src/main/java/stirling/software/common/util/ProcessExecutor.java:32`

```java
private static ApplicationProperties applicationProperties = new ApplicationProperties();
```

Initialized static field with an instance **empty**. There is no setter or Spring injection that replaces it: the search for `setApplicationProperties` on `Stirling-PDF/app/` not return **none** result.

Consequences: all `processExecutor.sessionLimit.*` and `processExecutor.timeoutMinutes.*` that the configure operator is ignored, and the compiled default values are always used. An administrator that lowers the Ghostscript session limit to contain a DoS **does not get any effect, and does not receive any notice**.

This is the most instructive finding of the entire audit: a security control that exists, is documented, configured, and does nothing.

#### A7 — Stirling-PDF: `-dSAFER` absent in most Ghostscripts

Only two occurrences in the entire repository, both in the same file:
`Stirling-PDF/app/core/src/main/java/stirling/software/SPDF/controller/api/converters/PdfVectorExportController.java:201` and `:244`.

They don't happen, among others:
`.../controller/api/misc/CompressController.java:1211-1216`,
`.../common/util/GeneralUtils.java:1149-1157`,
`.../common/util/misc/ColorSpaceConversionStrategy.java:47-58`,
`.../controller/api/CropController.java:300-306`,
`.../controller/api/misc/OCRController.java:317-324`,
`.../service/PdfJsonConversionService.java:2037-2052`.

Royal mitigant: Ghostscript ≥ 9.50 activates SAFER by default, and the Dockerfile compiles 10.06.0. But deep defense does not exist, and in non-Docker (written, Windows) deployments `gs` system is not under control of the project.

#### A8 — Stirling-PDF and SnapOtter deliberately weaken the `policy.xml` of ImageMagick

`Stirling-PDF/docker/base/Dockerfile:324-326`

```dockerfile
sed -i 's/rights="none" pattern="PDF"/rights="read|write" pattern="PDF"/' /usr/local/etc/ImageMagick-7/policy.xml && \
sed -i 's/rights="none" pattern="PS"/rights="read|write" pattern="PS"/' ... && \
sed -i 's/rights="none" pattern="EPS"/rights="read|write" pattern="EPS"/' ...
```

`SnapOtter/docker/Dockerfile:445-451` does the same thing, something more conservative (EPS a `read|write`;
PS, PDF and XPS a `read`).

These coders are disabled from factory in distributions **precisely because they delegate in Ghostscript** — is the standard mitigation inherited from ImageTragick and bypass chain
`-dSAFER`. Both projects reopen them for unreliable content.

And neither of us makes up: **no adds `domain="resource"`** (memory, map, area, disk, time), **none `domain="delegate"`**, **none `domain="path" pattern="@*"`**. The policy is more open than that of distribution and without any resource ceilings.

#### A9 — SnapOtter: The resource caps are all to `0` (unlimited) factory

`SnapOtter/apps/api/src/lib/env.ts:72-76`

```js
SUBPROCESS_MEMORY_LIMIT_MB: z.coerce.number().default(0),
MAX_PDF_PAGES: z.coerce.number().default(0),
MAX_VIDEO_DURATION_S: z.coerce.number().default(0),
MAX_AUDIO_DURATION_S: z.coerce.number().default(0),
MAX_VIDEO_BITRATE_KBPS: z.coerce.number().default(0),
```

More `MAX_MEGAPIXELS: 0` (`env.ts:35`). The logic that applies them is well written and consistently saved with `if (x > 0 && ...)`, which means that **factory no application**.

The most delicate case, `SnapOtter/apps/api/src/lib/format-decoders.ts:55`:

```js
limitInputPixels: options.maxPixels ?? false,
```

In sharp, `false` means **without limit**, not "by default." `maxPixels` is `undefined` — that is the case in all tools except OCR — this is *worse* that omit the key, because it discards the integrated roof 268 megapixels of libvips. It is the decompression of image served in tray. `SnapOtter/apps/api/src/modality/image-input.ts:177` yes, it does
(omit the option instead of passing it `false`), which confirms that it is a slip and not a decision.

#### A10 — drip: The private IP block is disabled in the four modules

`gotenberg/pkg/modules/chromium/chromium.go:476`

```go
fs.Bool("chromium-deny-private-ips", false, "Reject URLs whose host resolves to a non-public IP address ...")
```

Identic in `gotenberg/pkg/modules/api/api.go:211` (`api-download-from-deny-private-ips`),
`gotenberg/pkg/modules/webhook/webhook.go:47` and
`gotenberg/pkg/modules/libreoffice/api/api.go:358`.

The blockade logic is excellent (see P6 lower) but is off: in a standard installation,
`POST /forms/chromium/convert/url` with `url=http://169.254.169.254/latest/meta-data/` returns the endpoint of cloud metadata rendered as PDF.

#### A11 — transmute: solo 5 of 25 converters apply timeout

Search `timeout=` on `transmute/backend/converters/*.py` and `compressors/*.py`: 8 occurrences distributed in **5 files for 25**. Those who do, do it well — the adaptive timeout by input size `transmute/backend/converters/ffmpeg_convert.py:152-157` is the best standard of the entire audit in its category:

```python
def get_size_based_timeout_seconds(self) -> int:
    input_size_bytes = Path(self.input_file).stat().st_size
    input_size_mb = max(1, math.ceil(input_size_bytes / (1024 * 1024)))
    timeout_seconds = self.min_timeout_seconds + (input_size_mb * self.timeout_seconds_per_mb)
    return min(timeout_seconds, self.max_timeout_seconds)
```

The problem is that **is a decision by converter and not a property of the invocation layer**.
The others 20 are left without protection, and each new converter is unprotected by omission.

There is also no limit on the size of the climb or pixels: `transmute/backend/core/settings.py` it contains no `max_file_size`, `MAX_CONTENT_LENGTH` nor `MAX_IMAGE_PIXELS` (verified by search on the entire file).

#### A12 — transmute: WeasyPrint without `url_fetcher` restricted

`transmute/backend/converters/email_convert.py:590`

```python
HTML(string=html_content).write_pdf(output_file)
```

`html_content` it comes from the mail that is becoming `url_fetcher` custom, WeasyPrint will solve the external references of HTML on your own, including `file://` and internal URLs. Searching `url_fetcher` on `transmute/backend/` not return **none** result.

#### A13 — Containers as root in four of six

Verified by direct inspection of the Dockerfile final of each project:

| Repo | `USER` in Dockerfile |
|---|---|
| morphos | `USER morphos` (`morphos/Dockerfile:40`) |
| gotenberg | `USER gotenberg` |
| SnapOtter | **none** — low privileges in runtime with `gosu` (`docker/entrypoint.sh:260`) |
| ConvertX | **none** |
| transmute | **none** (`transmute/docker/Dockerfile`, `ENTRYPOINT ["/bin/bash", "/app/entrypoint.sh"]`) |
| Stirling-PDF | **none** in `docker/backend/Dockerfile` nor `docker/embedded/Dockerfile`; only in the sidecar `docker/unoserver/Dockerfile:92` |

In Stirling-PDF, also the fallback executes Java **as root** with a simple notice if `setpriv` not available (`Stirling-PDF/scripts/init-without-ocr.sh:972-974`).

None of the six `docker-compose` applicable `seccomp` or `apparmor`. Verified by search: zero occurrences in the six trees.

---

### MEDIO

#### M1 — ConvertX builds a regular expression with the user extension

`ConvertX/src/converters/main.ts:174-177`

```js
newFileName = fileName.replace(
  new RegExp(`${fileTypeOrig}(?!.*${fileTypeOrig})`),
  newFileExt,
);
```

`fileTypeOrig` is what is behind the last point of the name up. It goes without escaping a builder `RegExp`, duplicate. `sanitize-filename` does not eliminate regular expression metacharacters (`(`,
`+`, `*`, `[`), so an adverse extension produces either an exception, or a catastrophic back-up pattern, or an incorrect rename. It is ReDoS, not executing.

#### M2 — Stirling-PDF: username as nude argument to `pdftohtml`

`Stirling-PDF/app/common/src/main/java/stirling/software/common/util/PDFToFile.java:198-201`

```java
new ArrayList<>(Arrays.asList(
        "pdftohtml", "-c", tempInputFile.toString(), pdfBaseName));
```

`pdfBaseName` derived from the name uploaded. `Filenames.toSimpleFileName` removes route components but **not an initial script**. And centralized validation `ProcessExecutor.validateCommand` (`ProcessExecutor.java:491-537`) does not cover it: it runs **all of you** arguments, but only to reject `\0`, `\n` and `\r` (`:496-504`); checks `..` and of existence applied
**only to the executable** (`:506-536`). Nothing rejects an argument that begins with `-`, and the separator `--` is not used at any point of the repository. A file called `-foo.pdf` produces an argument that `pdftohtml` interpret as an option.

It's the only real crack in the dimension 1 in Stirling-PDF, and it is exactly the kind of bug that survives "we use an array of arguments, we are safe".

#### M3 — drip: injection of options in motor mini-languages

`gotenberg/pkg/modules/pdfcpu/pdfcpu.go:687`

```go
for k, v := range stamp.Options {
    descParts = append(descParts, fmt.Sprintf("%s:%s", k, v))
}
description := strings.Join(descParts, ", ")
```

`stamp.Options` is JSON arbitrario of the user, without a white list of keys or values. pdfcpu re-parse that string as its description language; a value that contains `, ` injects additional directives.

Same pattern without validation `splitSpan` / `rotatePages`, that arrive at the pdftk mini-languages (`pdftk.go:134`), qpdf (`qpdf.go:144`) and pdfcpu (`pdfcpu.go:179`, also **without ending `--`**), and in LibreOffice (`libreoffice.go:326`, `fmt.Sprintf("PageRange=%s", options.PageRanges)`).

**It is not shell injection — no shell anywhere in drienberg — it is engine choice injection.** It's the kind of bug that's left when you've solved the dimension well 1, and it is that FileX will inherit if you copy only "arguments as array".

#### M4 — SnapOtter: No climbing to `SIGKILL` on the Python Bridge, and annullable timeouts

`SnapOtter/packages/ai/src/bridge.ts:582` kill `SIGTERM` and does not put any grace timer to climb to `SIGKILL`. A Python process blocked in a native call (CUDA) never forces to die `bridge.ts:24` (`if (seconds === 0) return undefined;`) makes
`PROCESSING_TIMEOUT_S=0` deactivate the timer completely.

Contrast with the native motors of the same repository, **yes** scale to `SIGKILL` (`packages/doc-engine/src/ghostscript.ts:19`, `qpdf.ts:18`, `pandoc.ts:80`, `libreoffice.ts:70`,
`packages/media-engine/src/ffmpeg.ts:75`).

#### M5 — Stirling-PDF: Office document healer does not remove macros

`Stirling-PDF/app/common/src/main/java/stirling/software/common/util/OfficeDocumentSanitizer.java:119-127` only rewrites `*.rels` and ODF XMLs to remove external URLs. There is no **none** reference to
`vbaProject`, `macro`, `Basic/` nor `Scripts/` in the file, even though `.docm/.xlsm/.pptm` are explicitly on the white list (`:47-49`).

No six project explicitly sets the level of security of LibreOffice macros (`MacroSecurityLevel`). SnapOtter and dripenberg are safe **accident**: creating a
`-env:UserInstallation` vacuum by conversion, LibreOffice falls on its level 2 by default, it is an implied and unsuccessful guarantee.

#### M6 — No one limits the output size or the number of pages

Searching page limits on the six trees: only Stirling-PDF has point pixel caps and tool (`AutoSplitPdfController.java:71`, `MAX_IMAGE_PIXELS = 100_000_000`;
`ScannerEffectController.java:69`, `16_777_216`), and none is global.

None of the six limits the **output size**. A ticket 1 MB that produces 40 GB (a PDF from one page to 10000 DPI, a broken TIFF) fills the disk in all of them.

#### M7 — Only a six-project has a limit on the rate

Search `rate.limit|RateLimit|bucket4j|slowapi|Limiter` on the six: only **SnapOtter** the
implementa really (`apps/api/src/plugins/per-user-rate-limit.ts`,
`apps/api/src/lib/login-throttle.ts`). And yet it's annullable (`apps/api/src/routes/tool-factory.ts:242-246`, `RATE_LIMIT_PER_MIN === 0 → false`) and **uniform**:
a trivial endpoint and a video transcoding cost the same.

Stirling-PDF has the mechanism but deactivated by default (`AppConfig.java:115-120`, `Boolean.parseBoolean(null)` = `false`) and with the IP filter explicitly disabled (`SecurityConfiguration.java:297-298`).

drip, ConvertX, transmute and morphos: no.

#### M8 — morphos: decompression image pump, and without any limit

`morphos/pkg/files/images/png.go:96` (and `jpeg.go:96`, `webp.go:98`)

```go
rgba := image.NewRGBA(img.Bounds())
```

Asigna 4 bytes per pixel for the decoding image complete, without any sized roof. A PNG of few kilobytes declare 50000×50000 causes an allocation 10 GB.

And there's nothing to hold him: `morphos/main.go` no, he doesn't call `ParseMultipartForm` with limit or use
`http.MaxBytesReader` (verified), read the entire climb in memory with `io.ReadAll` (`main.go:409`), and the `http.Server` (`main.go:322-325`) it is built without `ReadTimeout`,
`WriteTimeout` nor `MaxHeaderBytes`.

No authentication of any kind: `morphos/main.go:293-303` records all routes, including
`POST /upload` and `Mount("/api/v1", ...)`, with the only middleware `middleware.Logger`. AND
`main.go:276` serves the entire upload directory per `/files/*` without access control.

#### M9 — Orphans: No one picks them up after a `SIGKILL`

Shared pattern: cleaning is done in `finally` / `defer` / cancel func, that an OOM-killer or
`docker kill` it steps in the whole.

- gotenberg: `GarbageCollect` (`pkg/gotenberg/gc.go:15`) only is wired for Chromium and LibreOffice artifacts; **UUID request directories do not marry any pattern**. And they are created with permissions `0755` (`pkg/gotenberg/fs.go:79`).
- SnapOtter: There is no startup sweep or newspaper on the root scratch (`apps/api/src/lib/route-scratch.ts:9`).
- ConvertX: Yes, it has a newspaper sweep (`src/index.tsx:76-99`), each
  `AUTO_DELETE_EVERY_N_HOURS` (24 h by default) — of the six, is the only one that wipes TTL from startup.
- Stirling-PDF: the most complete, with `TempFileManager`, `TempFileShutdownHook` and
  `TempFileCleanupService` (programmed cleaning **and startup**).

#### M10 — Passwords in `argv` and logs

`gotenberg/pkg/gotenberg/cmd.go:78` registers the full command line at debug level, which exposes `--password` of LibreOffice, `--encrypt` of qpdf, `user_pw`/`owner_pw` of pdftk and
`--upw`/`--opw` all visible in addition to `/proc/<pid>/cmdline` for any container process.

#### M11 — Stirling-PDF: stack traces in error responses

`Stirling-PDF/app/core/src/main/resources/application.properties:40-42`

```properties
spring.web.error.include-stacktrace=always
spring.web.error.include-exception=true
spring.web.error.include-message=always
```

AND `ProcessExecutor.java:330-334` includes `errorMessage` complete external process in the exception, which ends in the HTTP response: filters absolute timelines, binary versions and raw output of the engines.

---

### BAJO

- **ConvertX does not validate content against extension.** Search for detection by magic bytes about `ConvertX/src`: no result. It is entirely trusted in the extension of the name. morphos (`mimetype.Detect`, `main.go:180`), transmute, SnapOtter and Stirling-PDF yes sniffan.
- **ConvertX uses `exec()` (with shell) in `src/helpers/printVersions.ts`** (18 calls,
  `:18`-`:188`). All with constant chains, not injectable — but it is the habit that worries, because a future interpolation in that file would not find any barriers.
- **Search by prototype on flat objects.** `ConvertX/src/converters/main.ts:210` (`properties[converterName]`) and `SnapOtter/apps/api/src/routes/features.ts:936` (`FEATURE_BUNDLES[bundleId]`) index literal objects with user chains. `"constructor"` in both cases the impact remains in a failure, not in execution, but the correct correction is `Object.hasOwn()` or a `Map`.
- **SnapOtter: SVG healer is by regular expressions** and not for an XML parser (`apps/api/src/lib/svg-sanitize.ts:35`). The code itself recognizes it in `:120` (`// Durable follow-up: replace this regex sanitizer with an XML`).
- **gotenberg: `/health` without middleware security** (`pkg/modules/api/api.go:623-636`), run all the health checks of modules and their telemetry is discarded by default: cheap and invisible amplification in log.
- **Stirling-PDF: `CbzUtils.java:50`** is the only reading of ZIP that doesn't go through
  `ZipSecurity.createHardenedInputStream` (without protection anti-slip-bomb).

---

### What these projects do well (patterns to copy)

It deserves a separate section, because it is from where the design of FileX should come.

**P1 — `execFile`/`spawn`/`ProcessBuilder` with array, never shell.** Five out of six
`shell=True` / `shell: true` on the production code of the six: **zero results** (the only occurrences are in Stirling-PDF development scripts —
`scripts/translations/auto_translate.py:26`, `frontend/scripts/update-minor.js:20` — outside the server’s execution path).

**P2 — drip: kill the process group, not the process.** `pkg/gotenberg/cmd.go:35` and `:55`

```go
cmd.SysProcAttr = &syscall.SysProcAttr{Setpgid: true}
```

with `syscall.Kill(-cmd.process.Process.Pid, syscall.SIGKILL)` in `cmd.go:254`. It's the difference between killing `soffice` and kill `soffice` **and all his seed**. Without this, a timeout leaves orphans with `tini` as PID 1 to collect zombies.

**P3 — drip: the user's name never arrives `argv`.**
`pkg/modules/api/context.go:698` (both) `/` **and** `\` — deliberately doesn't use
`filepath.Base`, that ignores `\` on Linux — removes C0/DEL, normalizes NFCs and act followed
`context.go:465` renames UUID:

```go
safeName := uuid.New().String() + filepath.Ext(filename)
```

The original name is kept only in memory, for the answer. **It's the right defense**, and solves a blow the injection of arguments, the crossing, collisions and rare characters.

**P4 — drip: real pool with traffic light, glue and reboot.**
`pkg/gotenberg/supervisor.go:143-168` builds a sequence of concurrence (`maxConcurrency`), a tail cap (`maxQueueSize`, with `ErrMaximumQueueSizeExceeded` in `:303-305`), engine reboot after N requests (`maxReqLimit`) and off by inactivity. It's exactly what ConvertX doesn't have.

**P5 — drip: deep defense `file://` in Chromium, in three independent layers.** Default denial list (`chromium.go:475`, `^file:(?!//\/tmp/).*`), rejection of schema at road level (`routes.go:451`), and default refusal of sub-resources on request (`events.go:149` with `events.go:351`, `if len(allowedFilePrefixes) == 0 { return false }`), where
each petition only authorizes **his own** directory (`routes.go:606`). Outcome: Cross-reading between requests is blocked even if the directories are `0755`.

**P6 — drip: output validation with closed failure and IP pinning.**
`pkg/gotenberg/outbound.go:345` failure closed when the host does not solve (which also denies
`http://2130706433/`), the denial list applies **always**, even to URLs from the list of allowed (`outbound.go:304-319`), and the pinning proxy (`pkg/modules/chromium/pinning_proxy.go`) prevents Chromium from making its own DNS resolution, closing the window *DNS rebinding*.

With a dangerous edge that should not be copied: a hit on the list of allowed active
`Bypass: true` (`outbound.go:321`) and **off** IP class check and pinning. An operator that adds a list of allowed by believing harden, weakens.

**P7 — drip: construction of `argv` of exiftool.** `pkg/modules/exiftool/exiftool.go:33`

```go
var safeKeyPattern = regexp.MustCompile(`^[a-zA-Z0-9_.:][a-zA-Z0-9\-_.:]*$`)
```

The first character excludes `-` on purpose (the key cannot become a scourge) and `=` is excluded integer (cannot queue a second assignment). More pseudo-tag denial list with effects on file system (`:75-81`: `FileName`, `Directory`, `HardLink`, `SymLink`).

**P8 — SnapOtter: `-dSAFER` in the 11 Ghostscript invocation points.**
`packages/doc-engine/src/ghostscript.ts:48`, `:82`, `:113`, `:128`;
`apps/api/src/modality/preview.ts:46`; `packages/ai/src/tesseract-pdf.ts:374`, `:450`, `:549`.
Total consistency, and with a test that asserts it (`tests/unit/ai/tesseract-pdf.test.ts:227`).

**P9 — SnapOtter: memory limit by subprocess, construction insurance.**
`packages/shared/src/subprocess-limit.ts:24-25`

```js
const script = 'ulimit -v "$1" 2>/dev/null || true; shift; exec "$@"';
return ["/bin/sh", ["-c", script, "sh", String(mb * 1024), bin, ...args]];
```

Uses `/bin/sh -c` but the script is a constant and the arguments arrive as positional parameters: `exec "$@"` **not re-parking them by the shell**. It's the right way to apply a
`ulimit` without opening an injection.

**P10 — SnapOtter: Pandoc with `--sandbox`** (`packages/doc-engine/src/pandoc.ts:54`) and **water brand text never enters the FFmpeg filter graph** (`apps/api/src/routes/tools/watermark-video.ts:56-61`): is written to a file and referenced with
`textfile=`, more `expansion=none` to block `%{...}`. It is the correct mitigation of a problem that almost everyone solves badly by escaping.

**P11 — transmute: canonical route validation against allowed directories.**
`transmute/backend/core/helper_functions.py:354`, with `Path(...).resolve(strict=False)` (that solves `..` and symbolic links), proof of belonging to `upload_dir`/`tmp_dir`/`output_dir` and, moreover,, **demand that the file name be hexadecimal with UUID format** (`:406-412`). It is the closest pattern to what FileX needs for its MCP surface.

**P12 — transmute: actual work queue and mature authentication.**
`backend/core/settings.py:56` (`conversion_worker_concurrency: int = 5`) with recovery of obsolete jobs when booting (`:58-59`). And he's the only one of the six with serious authentication and
**safe by default**: JWT + API keys + OIDC, with `allow_unauthenticated: bool = False` (`backend/core/settings.py:93`) and the closed guest session behind that flag (`backend/api/routes/guest.py:37`).

**P13 — Stirling-PDF: closed zip slip on all five decompression routes.**
`app/common/src/main/java/stirling/software/common/util/FileToPdf.java:85-96` blend
`ZipSecurity.createHardenedInputStream` with `normalize()` + `startsWith()`, more
`sanitizeZipFilename` (`:141-168`) which removes unit letters, initial bars and `../` in a recursive way `MAX_UNZIP_DEPTH` for nesting files (`ZipExtractionUtils.java:93-99`).

**P14 — Stirling-PDF: XXE consistently closed.** `SvgSanitizer.java:88-96`,
`OfficeDocumentSanitizer.java:279-287`, `CertificateValidationService.java:615-622`: all with
`FEATURE_SECURE_PROCESSING`, `disallow-doctype-decl`, external entities deactivated,
`setXIncludeAware(false)` and `setExpandEntityReferences(false)`.

**P15 — Stirling-PDF: the only MCP of the group, and with the correct authorization model.** It's the only one in the six with MCP surface (`app/proprietary/.../mcp/`, under payment license
`McpServerController.java:203-206` **closed**:

```java
// Fail closed: no/unauthenticated principal yields an empty context so scoped ops are refused.
if (auth == null || !auth.isAuthenticated() || auth.getName() == null) {
    return new McpCallContext(null, Set.of(), scopesEnabled);
}
```

with areas per tool (`SCOPE_` in `:210-213`) and a layer of dedicated filters:
`McpApiKeyAuthFilter`, `McpAudienceValidator`, `McpUserBindingFilter` and **`McpRequestSizeFilter`**, that binds the body *before* the JSON. The only project that has already faced FileX’s threat model solved it with API key, OAuth, scopes and size limit.

**P16 — ConvertX: `sanitize-filename` consistently applied** on the four routes that touch names (`src/pages/upload.tsx:28,32`, `download.tsx:25`, `deleteFile.tsx:27`,
`convert.tsx:62`), with proof of ownership of the work before serving or erasing (`download.tsx:17-22`) and erased by TTL from startup (`src/index.tsx:76-99`). Your dimension 2 is solid; it is the others that fail.

---

## Defenses that FileX must incorporate from the day 1

Priority, the first five are undeniable because they are the ones that turn out **faces or impossible to add later**: define the process border and the form of APIs.

### Priority 1 — The ones to be built before the first conversion

**1. A single layer of invocation, and that is the only one that can launch processes.**

Not one `subprocess.run` loose in a converter module `run_engine(binario, args, ...)` that's the one who's the one **one** code point that calls to `subprocess`, with a test that fails if another one appears A11 and M2: in transmute the timeout is excellent but it's a decision by converter, so 20 of 25 they do not have it; in Stirling-PDF the central validation exists and
it runs all the arguments, but it only seeks out null bytes and line steps — not the kind of abuse that really matters in `argv`, the argument that begins by script.

That layer must, without exception and without possibility of a convertor elud:

- Pass `args` as a list `shell=True`. (P1)
- **Insert `--` before the operations** as long as the binary supports it, and rejects any argument that starts by `-` and don't proceed from a white list M2, and it's the failure that survives "we're ready".
- Apply a **timeout required and adaptive to the size of the entry**, with absolute ceiling (P11/A11). No default parameter that means "without limit".
- **Kill the process group**, not the process: `start_new_session=True` on Python and
  `os.killpg(os.getpgid(p.pid), SIGKILL)`. (P2) Without this, kill `soffice` leaves children alive.
- **Scalar `SIGTERM` → wait for grace → `SIGKILL`.** It's exactly the fault M4 snapOtter.
- Apply a memory limit by child, via `resource.setrlimit(RLIMIT_AS, ...)` in a
  `preexec_fn` (cleaner on Python than the trick `ulimit` of P9, that exists because Node has no equivalent).
- Collect the reading `stdout`/`stderr` and **never return the raw output of the engine to the caller** (M11): filters routes and versions.

**2. No route or any name of the caller ever arrives `argv`.**

This is the point where FileX's threat model is removed from the six audited, and where more to resist copying.

- Copy/Link to a work directory on request and **rename UUID + standard extension** before calling anything. (P3) It is the defense that makes the injection of arguments, the crossing, collisions and the `-foo.pdf` of M2.
- The original name is preserved only as metadata, for the answer.
- **The output route is chosen by FileX, not by the caller.** If the API allows to indicate destination, it must be validated with the pattern P11 —`Path.resolve()` canonical and belonging to a allowed root—and never by comparison of routes on the unsolved route.

**3. A white list of roots, mandatory, applied when entering.**

Direct consequence that the caller is an agent: **FileX receives paths from the file system, which no audited project does.** None of the six have this defense because none need it. We have to design it, not copy it.

- Explicit configuration of readable and writeable directories. No default value that is "all disk" or "the current directory".
- `Path.resolve()` before comparing, to solve symbolic and `..`. Afterwards, checking of belonging by route components, not by `startswith` on chains (which you accept
  `/data/uploads-evil` like he's inside `/data/uploads`).
- **Deny by default**, and return an identical error for "out of the white list" and "not existing": if not, the tool becomes a file-stocking oracle for the agent.
- Reject symbolic links that point out, and check again **after** to open (`TOCTOU`).

**4. A pool of truth processes, not stumbled into batches.**

Semaphore with a tail, according to P4, not the `chunks()` convertX (A2). Specifically:
maximum concurrence configurable with **value by default finite** (never `0 = ilimitado`, that is fair the fault A2), tail with top that rejects with a clear error when it is filled, and restart the engine after N conversions for those who accumulate state (LibreOffice).

This is a defense of availability compared with a nonhuman caller: an agent loop will issue a thousand petitions without malice, and the difference between shrinking and dying decides this piece.

**5. Annotated MCP Tools, with Areas and Closed Failure.**

Continuing P15, which is the only real precedent of the group:

- `readOnlyHint` / `destructiveHint` in each tool. Convert creates files; overwriting destroys. The customer must be able to distinguish it.
- **Separate tools for privilege**: converting to a directory managed by FileX is an operation; writing into an arbitrary route indicated by the caller is another different, and it must be able to deactivate completely.
- **Never overwrite by default.** If fate exists, fail and require an explicit parameter.
  An agent that reinstates must not destroy the original.
- Closed failure compared with a non-autentiated or ambiguous context (P15).
- A sized tope **before** to parsing the request (`McpRequestSizeFilter`).

### Priority 2 — Before exposing it to unreliable content

**6. `policy.xml` own ImageMagick, distributed with FileX and verified when booting.**

It's the unanimous hole: **none of the six do**, and two make it worse (A8). FileX must send yours, aim `MAGICK_CONFIGURE_PATH` to him, and **check when you start that is active** (with
`magick -list policy`), I'm not making a mistake:

- `domain="resource"` for `memory`, `map`, `area`, `disk`, `time`, `width`, `height`.
- `domain="delegate" rights="none"` — in particular for `gs`, `https`, `show`, `ephemeral`.
- `domain="path" rights="none" pattern="@*"` (block the reading of files by indirect).
- `coder` in `none` for `PS`, `EPS`, `PDF`, `XPS`, `MSL`, `MVG`, and to direct the PDF to Ghostscript or PyMuPDF explicitly and controlled, never by implicit delegate.

**7. `-dSAFER` explicit in every Ghostscript invocation, more `--permit-file-read/write`.**

Do not rely on the default value of the installed version (A7): is cheap depth defense, and FileX is local-first, so the version of `gs` system **it's not under control** — which is exactly the stage in which the Stirling-PDF mitigant stops applying. Also, add reading and writing to the work directory, as it does `ConvertPDFToPDFA.java:371-376`.

**8. LibreOffice: profile isolated by conversion and explicitly deactivated macros.**

`-env:UserInstallation=file:///<uuid>` by invocation (P4/P8 this is not just security: without it, **two simultaneous conversions are the profile and the second fault or hangs**, that is a bug of correction that ConvertX has today (its
`src/converters/libreoffice.ts:176` fails `-env:UserInstallation`).

And fix `MacroSecurityLevel` explicitly instead of relying on the default value implicitly (M5), more `--norestore --nolockcheck --nodefault --nofirststartwizard`.

**9. Resource tops with finite default values.**

The pattern to **no** copy is the A9 and M1 snapOtter: well written limits, all to `0`. In FileX:

- Maximum input size, **and output** (M6, that does not cover anyone): kill the conversion if the output file exceeds a ceiling. It is the only real defense against the decompression pump.
- Maximum Megapixels, and care for the `?? false` of A9: in Pillow is `Image.MAX_IMAGE_PIXELS` (that already brings a default value — not to put it to `None`); in libvips/pyvips, do not deactivate the integrated roof.
- Maximum PDF pages, maximum audio and video duration.
- Maximum work directory space.

All with a default value **and unreasonable and unreasonably**, and that the operator can go up, not "activate"".

**10. Isolation: non-root always, and hardened container when it has.**

Four out of six run as root (A13). For the local process, FileX must refuse to run the engines as root (or at least notice prominently). For the deployment of container:
`USER` no-root in the Dockerfile — not only in the entrypoint—, `cap_drop: ALL`,
`no-new-privileges:true`, profile `seccomp` and read-only file system except the work directory. None of the six have seccomp or apparmor: verified.

**11. Collection of temporary survivors `SIGKILL`.**

`finally` it's not enough (M9). Sweeped by TTL **when it starts** and newspaper on the work directory, in the style of `TempFileCleanupService` stirling-PDF and ConvertX sweep (`src/index.tsx:76-99`), that in this are the best of the group `0700`, no
`0755` (M9, gotenberg).

### Priority 3 — Where there is a network surface

**12. Without authentication you will not listen to in network.** If FileX exposes HTTP, do not repeat C3: if there is no set credential, only link to `localhost` or refuse to tear.
AND `allow_unauthenticated` with default value `False`, as transmute (P12) — the only one who does it right.

**13. Cost weighted rate limitation.** Only one of six has it, and uniform (M7). For a caller who is an agent, the limit must be by **estimated cost of conversion** (megapixels, duration, pages), not by number of requests: thousand formats listings and thousand video transcodings cannot be worth the same.

**14. No CORS Comfort with credentials, no CSRF deactivated** (C2). And if there is network output (resource download, webhooks), validation C3/A10/P6: closed failure, blocking of private IPs and cloud metadata **activated by default**, revalidation in each IP redirect and pinning. No copying the edge A2 where a hit on the list of allowed deactivates the rest of the
checks.

---

### A final observation about the nonhuman caller

Three of these findings change in severity when the one you call is an agent, and it is convenient to say explicitly because it is easy to ignore them:

- **A4 (the caller chooses the engine).** In a web interface it is a rarity; with an agent on the other side it is a direct vector. If FileX lets you choose engine, it must validate that engine declares to support the pair of origin→actual file destination — validated by content, not by extension.
- **Overwrite and erased.** None of the six treats it as a delicate thing because they all work on files they themselves have created. FileX will work on the user files. An agent that reinstates a failed operation is the normal case, not the exceptional.
- **Error messages are model input.** M11 (stack traces in the answer) ceases to be just a leak of information: the error text of an external engine enters the context of the agent and can influence its next action. Errors that FileX returns by MCP must be structured and closed vocabulary, never the raw output of the agent `stderr`.
