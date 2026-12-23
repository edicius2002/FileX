# MCP for binary outputs: four read precedents, and what happens to FileX rules

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/00-mcp-multimedia.md)

FileX MCP rules (`analysis/00-mcp-patrones.md`, measures `bench/mcp-ergonomia.md`) appear **all of the documentary servers, where the output is text**: markitdown-mcp return 85 259 tokens for a PDF 60 pages, docling-mcp returns a handle 36. Factor 2 368×.

This document checks out those rules against **binary case**, where the problem changes of nature: a MP4 converted **it doesn't fit in the context or wanting**. `tests/sample.mp4` video-audio-mcp weight 10 498 677 bytes;
in base64 are ~14 M of characters, of the order **millions of tokens** — two orders of magnitude above any window. The handle is no longer an optimization and becomes the only physical option.

**Method.** Code reading, without running anything. Each statement carries `fichero:línea`. Wherever I am, I say.
The tokens catalog accounts of this document are **character estimates** (name + signature + docstring ÷ 4), non-measures `tiktoken`, and are lower quotes: the actual MCP catalog adds the JSON Schema wrapper. The markitdown-mcp/docling-mcp figures cited as contrast are measured in the
`bench/mcp-ergonomia.md`.

Repos read (all MIT, cloned in `repos/mcp-refs/`):

| Repo | Last commit of clone | Language | Core size |
|---|---|---|---|
| `video-audio-mcp` | `905549b` 2025-05-24 | Python | `server.py` 1 649 lines |
| `ffmpeg-mcp-lite` | `622af39` 2026-05-08 | Python | 9 files, 470 lines |
| `image-worker-mcp` | `029db7d` 2025-07-24 | TypeScript | `src/` 10 files |
| `markitdown_mcp_server` | `5cf1f29` 2025-12-21 | Python | 162 lines |
| `kordoc` | `657d300` 2026-08-17 | TypeScript | only `src/utils.ts` + call sites |

---

## A) `video-audio-mcp` — 27 flat tools, zero annotations, and error travels as success

A single file, `server.py`, 1 649 lines. `main.py` is a `print("Hello from video-edit-mcp!")` of 6 lines (`main.py:1-6`) and has nothing to do with the server: the actual entrypoint is `server.py:1649-1650` (`if __name__ == "__main__": mcp.run()`).

### A.1 The 27 tools

Confirmed: `grep -c "@mcp.tool" server.py` → **27**. No other decoration.

| # | Tool | Line | What it does |
|---:|---|---:|---|
| 1 | `health_check` | `server.py:14` | Returns `"Server is healthy!"`. Literally a constant. |
| 2 | `extract_audio_from_video` | `server.py:19` | Extract the audio track to `output_audio_path` with `acodec` given (by default `mp3`). |
| 3 | `trim_video` | `server.py:43` | Cut between `start_time` and `end_time`; try `c='copy'` and falls to re-qualification. |
| 4 | `convert_audio_properties` | `server.py:77` | Format + bitrate + sample rate + channels in one call. |
| 5 | `convert_video_properties` | `server.py:114` | Format + resolution + codecs + bitrates + fps + 4 audio parameters (11 arguments). |
| 6 | `change_aspect_ratio` | `server.py:158` | Change the aspect relationship with `pad` or `crop`; detects if it already matches. |
| 7 | `convert_audio_format` | `server.py:247` | Only the audio container/formt. |
| 8 | `set_audio_bitrate` | `server.py:268` | Just bitrate of an audio file. |
| 9 | `set_audio_sample_rate` | `server.py:289` | Just sample rate. |
| 10 | `set_audio_channels` | `server.py:310` | Only number of channels. |
| 11 | `convert_video_format` | `server.py:351` | Video container; first `vcodec/acodec='copy'`, fallback recodify. |
| 12 | `set_video_resolution` | `server.py:365` | `scale=WxH` or `scale=-2:H`, copying audio. |
| 13 | `set_video_codec` | `server.py:386` | Just the video codec. |
| 14 | `set_video_bitrate` | `server.py:400` | Just the video bitrate. |
| 15 | `set_video_frame_rate` | `server.py:414` | Just fps. |
| 16 | `set_video_audio_track_codec` | `server.py:428` | Audio track codec inside a video. |
| 17 | `set_video_audio_track_bitrate` | `server.py:442` | Bitrate that track. |
| 18 | `set_video_audio_track_sample_rate` | `server.py:456` | Sample rate of that track. |
| 19 | `set_video_audio_track_channels` | `server.py:470` | Channels on that track. |
| 20 | `add_subtitles` | `server.py:486` | Burn an optional ASS-style SRT (`font_style: dict`). |
| 21 | `add_text_overlay` | `server.py:569` | Text labels with timer (`text_elements: list[dict]`). |
| 22 | `add_image_overlay` | `server.py:666` | Watermark / logo with position and opacity. |
| 23 | `concatenate_videos` | `server.py:776` | Concatena N videos; with exactly 2, transition `xfade` of 37 types. |
| 24 | `change_video_speed` | `server.py:1036` | `setpts` + chain `atempo` for factors outside 0,5–2,0. |
| 25 | `remove_silence` | `server.py:1103` | `silencedetect` + re-cut of the segments with sound. |
| 26 | `add_b_roll` | `server.py:1349` | Superposes B-roll clips on the main video. |
| 27 | `add_basic_transitions` | `server.py:1574` | `fade_in` / `fade_out` of the given duration. |

Tools 11–19 share a single helper, `_run_ffmpeg_with_fallback` (`server.py:332-348`), that is not decorated: **nine different MCP tools are nine dictionary lines on the same function**. Complete example, `server.py:386-397`:

```python
primary_kwargs = {'vcodec': video_codec, 'acodec': 'copy'}
fallback_kwargs = {'vcodec': video_codec}
return _run_ffmpeg_with_fallback(input_video_path, output_video_path, primary_kwargs, fallback_kwargs)
```

That's exactly the rule 5 of `bench/mcp-ergonomia.md` («four or five tools, with short names and different domains”) violated to the maximum: five names start with `set_video_audio_track_…` and compete with each other in the model's decision space, when they could be a parameter `convert_video_properties`, already exists (`server.py:114`) and now it's all covered.

**Estimated catalog casserole:** names + signatures + docstrings add **14 443 characters ≈ 3 610 tokens**, before the JSON Schema wrapper. With the wrapper, it is reasonable to expect order figures **5 280 tokens measured** of docling-mcp with his 19 tools, or above. The most expensive tool with difference is
`concatenate_videos` (**1 935 characters ≈ 480 tokens de docstring**, `server.py:778-812`), because he lists the 37 effects `xfade` one by one in the text of the description — and **he lists them again** in the `set` validation (`server.py:825-836`) and a third time in the error message (`server.py:838`).

### A.2 THE CENTRAL QUESTION: What Returns to the Model After Converting a Video

**Returns a prose phrase containing the output route. Never the content, never base64, never structured metadata.** All tools are listed `-> str` and all the return paths are chains.

Verbatim cases:

```python
# server.py:33
return f"Audio extracted successfully to {output_audio_path}"

# server.py:59 and 67 — the phrase changes according to the internal path taken
return f"Video trimmed successfully (codec copy) to {output_video_path}"
return f"Video trimmed successfully (re-encoded) to {output_video_path}"

# server.py:336 and 340 — the shared helper does not even name the input file
return f"Operation successful (primary method) and saved to {output_path}"
return f"Operation successful (fallback method) and saved to {output_path}"

# server.py:1213
return f"Silent segments removed. Output saved to {output_media_path}"
```

**This is the handle pattern, and they came to it by necessity, not by design.** It is the strongest confirmation of the binary case: the most ambitious multimedia conversion MCP of the ecosystem (27 tools) **never proposed to return the video**, because it's not possible 1 of FileX (“the default response of `convert` is an asa”) does not need to defend itself here: it is the only thing that can be done.

But the handle is **badly built**, and in three specific ways:

1. **It's prose, not an object.** The agent has to extract the route from an English phrase that also **changes in wording according to the internal path** («codec copy» / «re-encoded» / «primary method» / «fallback method»»).
   The repo tests themselves demonstrate fragility: `tests/test_video_functions.py:143` asserta
   `"Video trimmed successfully" in result` — matching of substring on prose. And in FFmpeg-mcp-lite the same antipatron forces `Path(result.split(": ")[1])` (`tests/test_convert.py:22`): *parsing the route starting the message by two points*. If a test has to do that, an agent too.
2. **There's no metadata.** No bytes, no duration, no result resolution, no effective codec, no time spent, or if copied or machine-readable. The agent who wants to know if the result is valid has to call another tool... that there is no such thing as a machine: **there is no `probe`/`info` in the 27**.
   Direct counter with direct `ffmpeg-mcp-lite`, that he does have `ffmpeg_get_info` (§B).
3. **There is no progress.** `Context` fastMCP imports `server.py:2` and **is not used in any line of the file** (grep: only appearance). There is no timeout: each `.run(capture_stdout=True, capture_stderr=True)` is blocking and without limit.265 one hour block the entire MCP call, without any signal, until the client surrenders.

### A.3 Group: flat, and the grouping that exists is documentation, not protocol

The 27 are registered in the global namespace of a `FastMCP("VideoAudioServer")` (`server.py:10`).
In the source there are comments section — `# --- Granular Audio Property Tools ---` (`server.py:245`),
`# --- Granular Video Property Tools ---` (`:330`), `# --- Phase 3: Overlays and Basic Enhancements ---` (`:483`),
`# --- Phase 4 ---` (`:773`), `# --- Phase 6: B-Roll and Basic Transitions ---` (`:1221`) — and the README group them into four categories for humans (`README.md:25`, `:36`, `:47`, `:54`).

**None of that gets to the protocol.** There are no loadable groups like positional argument `conversion` of docling-mcp (which in `bench/mcp-ergonomia.md` §3.2 he cut the catalog 83 %). The client receives the 27 or none (`set_video_*`, `set_audio_*`, `add_*`) are the only grouping the model sees, and they group by *verb*, not by domain.

### A.4 Annotations: **zero**

`grep -n "annotations\|readOnlyHint\|destructiveHint\|openWorldHint\|ToolAnnotations\|title=" server.py` no
returns **no line**. The 27 decorators are `@mcp.tool()` naked.

Consequential: `health_check` (`server.py:14`), which is purely read-only and does not touch the disk, is indistinguishable for the customer of `add_b_roll` (`server.py:1349`), that creates temporary directories, executes FFmpeg and **overwrite the output route that the model chose**. A customer who self-approves of tools marked as read alone cannot classify any of the 27. It's the rule 6 without failing to comply at all.

### A.5 Routes: the model chooses, without confinement and without normalization

**Input.** Valid existence with `os.path.exists()` in 8 sites (`server.py:514`, `:516`, `:592`, `:689`,
`:691`, `:842`, `:1050`, `:1117`, `:1353`, `:1383`, `:1586`) and **other 19 tools and that**: the direct chain to `ffmpeg.input()` and he's trapped `FileNotFoundError` there's no `realpath`, no allowed root, no extensions allowlist, no project notion. Any absolute route of the disk is worth.

**Output.** Worse: **the model chooses freely where to write**. `output_video_path` / `output_audio_path` /
`output_media_path` are mandatory parameters in 25 of the 27 tools and tools **never validated**: it is not verified that the directory exists, it is not verified to be unreporting something, it is not solved.
It is arbitrary writing in the file system governed by a parameter that the agent writes.

**Additional bug, code inferred (not executed):** the calls via `ffmpeg-python` `.run()` **they don't
`overwrite_output=True`**, and the scourge `-y` it only appears in the seven `subprocess` raw
`concatenate_videos`/`add_b_roll` (`server.py:898`, `:915`, `:956`, `:1001`, `:1022`, `:1434`, `:1547`). With
`stdin` non-interactive, FFmpeg responds “Not overwriting - successing” to an existing file: **repeating the same conversion to the same route should fail**, and the failure will reach the model with the form described in A.6.

**Temporary.** `tempfile.mkdtemp()` in `server.py:859`, `:977`, `:1367`, with `shutil.rmtree` in `:970`, `:1033`,
`:1561`. The cleaning is in `finally` in all three cases, correct.

### A.6 Errors: **yes, return the `stderr` FFmpeg raw — and with `isError: false`**

This is the most serious finding of the repo, and it is worse than anything measured to `bench/mcp-ergonomia.md` §4.

**First: the raw stderr is forwarded.** The pattern repeats itself in the 27 tools:

```python
# server.py:35-36
except ffmpeg.Error as e:
    error_message = e.stderr.decode('utf8') if e.stderr else str(e)
    return f"Error extracting audio: {error_message}"
```

`e.stderr` FFmpeg is the full flip: version banner, list of `configuration:` with ~50 flogging, versions of all libav*, and then the real mistake 1,5–3 KB, of the order of 500–1 000 tokens by mistake `_run_ffmpeg_with_fallback` (`server.py:344`) returns **the two concatenated dumps in one string**:

```python
return f"Error. Primary method failed: {err_primary_msg}. Fallback method also failed: {err_fallback_msg}"
```

Nine of the 27 tools go through there, a failure `set_video_codec` injecting **two full FFmpeg banners** in the context of the agent. The same double-flood pattern is in `trim_video` (`server.py:70`),
`change_aspect_ratio` (`:233`), `add_subtitles` (`:558`), `add_text_overlay` (`:655`), `add_image_overlay` (`:763`) and `add_basic_transitions` (`:1635`).

**Second, and worse: no mistake is a mistake.** All the tools catch `Exception` and **return a chain**. No exception ever eslayers, `isError` it is marked when the exception spreads; here it never propagates. **The MCP result of a failed conversion is `isError: false` and a chain that starts with
`"Error: "`.** It's the rule 9 of `bench/mcp-ergonomia.md` («a failure is a failure: prohibiting empty success”) systematically violated and 27 tools — not a pathological case like the PDF scanned markitdown, but the default behavior for any server failure.

For an agent this means that the only way to distinguish success from failure is **read prose in English and search for the word "Error»**. It's exactly what your own tests do (`tests/test_video_functions.py:134`, `:143`, `:156`…). And there's a pitfall: the message of success
`remove_silence` when *no* find silences is *`"No significant silences detected (or file is entirely silent/loud). Original media copied to …"`* (`server.py:1150`) — a success that is actually “I did nothing”, impossible to distinguish programmatically from real success.

**The only good thing.** A message does have the right way, `server.py:838`:

```python
return f"Error: Invalid transition_effect '{transition_effect}'. Valid options: {', '.join(sorted(valid_transitions))}"
```

Name the cause and **lists valid alternatives**, that is the pattern that `bench/mcp-ergonomia.md` §4.1 pointed as a modellic 37 names are ~150 tokens, already present in the docstring. It is the right idea with the wrong vocabulary (it should be a `Literal[...]` in the firm, not a validation in time of execution).

### A.7 If you have tests, and the statement of this task said no

`tests/test_video_functions.py`, **763 lines, 29 functions `test_*`**. Imports functions directly from the module (`tests/test_video_functions.py:12-41`), not through the MCP protocol: **test the core, not the MCP contract**. Generates your own files with `ffmpeg -f lavfi` in `setup_broll_test_environment()` (`:69-86`).

Most asserts are the pair “substring in the prose + `os.path.exists()`» (`:134-135`, `:143-144`, `:156-157`…), that only checks that it was created *a* file. **But the tests of complex tools do verify the result**: `test_trim_video_with_duration_check` (`:471-495`) uses
`ffmpeg.probe` and asserta `abs(duration1 - 5.0) < 0.1`; `test_add_b_roll` (`:530`, `:553`, `:582`) and
`test_add_basic_transitions` (`:628`, `:639`) they check that the duration of the result matches the expected;
`test_concatenate_videos` (`:680-700`) valida `dur1 + dur2 - transition_duration`. **That's the right way to verify a binary conversion** and it is deeper than what makes FFmpeg-mcp-lite (§B.2).

Lastre: the reference file `SAMPLE_VIDEO_2 = "sample2.mp4"` (`:45`) that **does not exist in the repo** (`tests/` only contains `sample.mp4`, `sample.png`, `sample_files/`), and `teardown_module` (`:114-118`) he's got the
`shutil.rmtree` commented: the suite leaves trash.

---

## B) `ffmpeg-mcp-lite` — the correct structure, the wrong contract

470 lines `src/`, 8 tools, 9 files, that's what `video-audio-mcp` it should have been.

### B.1 How the domain stumbles, and why is FileX need

A file by low tool `tools/`, and a `server.py` of 29 lines that only matter and register (`src/ffmpeg_mcp_lite/server.py:5-24`):

```python
from .tools.info import ffmpeg_get_info
from .tools.convert import ffmpeg_convert
...
mcp = FastMCP("ffmpeg-mcp")
mcp.tool()(ffmpeg_get_info)
mcp.tool()(ffmpeg_convert)
...
```

Detail that matters: **the functions do not have decorators**. They are defined as `async def` normal in your module and are recorded by explicit application `server.py:17-24`. That's the core/surface separation
`analysis/00-mcp-patrones.md` attributes to kordoc, obtained with two lines of discipline instead of with an architecture: the modules of `tools/` **they don't matter `mcp`**, only `..config`. They can be used from a CLI, from a test or from another surface without touching anything, and in fact the tests do exactly that (`tests/test_convert.py:7`, `tests/test_info.py:8`).

The 8 tools: `ffmpeg_get_info` (`tools/info.py:11`), `ffmpeg_convert` (`tools/convert.py:10`),
`ffmpeg_compress` (`tools/compress.py:10`), `ffmpeg_trim` (`tools/trim.py:10`), `ffmpeg_extract_audio` (`tools/audio.py:10`), `ffmpeg_merge` (`tools/merge.py:11`), `ffmpeg_extract_frames` (`tools/frames.py:10`),
`ffmpeg_add_subtitles` (`tools/subtitles.py:40`).

**Direct contrast with the 27 A flats.** Estimated catalogue: **3 245 characters ≈ 811 tokens** compared with ≈ 3 610 video-audio-mcp **4,5× cheaper** covering the 80 % of the same domain, because it groupes by
*intention of the user* (convert, compress, crop, extract, join) instead of *parameter of FFmpeg* (bitrate, sample rate, channels, fps `set_*_bitrate`/`set_*_sample_rate`/`set_*_channels` A disappears within optional arguments of `ffmpeg_convert` (`tools/convert.py:10-16`) and `ffmpeg_compress`.

Plus, he uses `Literal` to attach the space of values in the firm itself —
`quality: Literal["low","medium","high"]` and the 9 x264 presets (`tools/compress.py:12-14`),
`audio_format: Literal["mp3","aac","wav","flac","ogg","opus"]` (`tools/audio.py:12`),
`format: Literal["jpg","png","bmp","webp"]` (`tools/frames.py:14`). That becomes a `enum` JSON Schema:
the model can't be mistaken and **you don't need a message of error that lists alternatives**, because the catalogue has already listed them. It is the structural solution to the problem that A solves with `server.py:838`.

**What looks more like what FileX needs: this one, without discussion.** The form `tools/<dominio>.py` +
`server.py` registration + `config.py` is exactly the stumbling block that FileX's target (`convert`, `inspect`,
`list_targets`, `batch`, ≈ 1 000 catalog tokens) requires, and 811 estimated tokens for 8 tools show that the budget is realistic.

The repo documentes where the structure came from: `RESEARCH.md:150-334` is a comparison study of five FFmpeg MCP before writing a line, with prefixed name convention `ffmpeg_*` justified in
`RESEARCH.md` §5.2 and priority P0/P1 by tool in §5.3. `TODO.md:36-44` has the table tool → input → output. It is the only one of the four reposses that decided its surface before writing it.

### B.2 `tests/`: what exactly do they verify

A file per tool, 8 files, **~31 tests** (the `SKILL.md:178` says 31, `TODO.md` says 26).

**What is very well done — the `conftest.py`, and it's the copying.** `tests/conftest.py:17-40` generates the test material **with FFmpeg, in a `TemporaryDirectory`, in test time**:

```python
cmd = ["ffmpeg", "-f","lavfi", "-i","testsrc=duration=2:size=320x240:rate=30",
       "-f","lavfi", "-i","sine=frequency=440:duration=2",
       "-c:v","libx264", "-c:a","aac", "-y", str(output_path)]
result = subprocess.run(cmd, capture_output=True)
if result.returncode != 0:
    pytest.skip("FFmpeg not available or failed to create test video")
```

Three right decisions at once: **zero binary versioned** in the repo (video-audio-mcp versiona
`sample.mp4` of 10 MB), **known properties** (320×240, 2 s, 440 Hz) against which you can assert yourself, and **`pytest.skip` instead of failure** if there is no FFmpeg, so the suite is honest in IC without dependencies.

**What they really verify — nuanced answer:**

| Type of assert | Where | Deep |
|---|---|---|
| Substring of the success prose | `test_convert.py:20`, `test_compress.py:19`, `test_trim.py`, `test_audio.py`, `test_merge.py:20`, `test_subtitles.py:35` | Surface: only confirms that there was no exception |
| Convention on the name of output | `test_convert.py:21` (`"_converted.mkv" in result`), `test_compress.py:20`, `test_merge.py:21`, `test_subtitles.py:36` | Fix the contract of appointment |
| **Real existence of the file** | `test_convert.py:22-23`, `test_merge.py:35`, `test_subtitles.py:68`, `test_frames.py:31`, `:41`, `:51`, `:61` | Yes, check the output |
| **Content/properties of the result** | **only `test_info.py:15-29`**: parsea the JSON and asserta `width == 320`, `height == 240`, `duration is not None`, `codec_type` | He's the only one looking at *inside* |
| Expected errors (`pytest.raises`) | `test_convert.py:41`, `test_info.py:46`, `:54`, `test_frames.py:67`, `:74`, `test_merge.py:41`, `:48`, `test_compress.py:39`, `test_subtitles.py:74`, `:81` | **10 of ~31 tests**, almost a third |
| Output format per extension | `test_frames.py:45-61` (jpg/png/webp, via `glob`) | Checks that the codec order was applied, indirectly |

**Honest answer to the question:** for conversions **they do not check the output, only it exists and that there was no exception**. No call to `ffprobe` about the result to verify that the MKV is a MKV, that the scale
`160:120` implemented (`test_convert.py:33-35` just look at the prose, or the compression reduced something
`video-audio-mcp` (§A.7) is **deeper**: your b-roll and transition tests do check durations with
`ffprobe`.

**But there's a test worth for several**, and it's the detail that reveals a suite written by someone who ate the bug — `tests/test_frames.py:10-20`:

```python
@pytest.fixture
def patched_output_dir(temp_dir, monkeypatch):
    """Patches the live config instance held by frames.py rather than reassigning
    config.config — the module imported the instance at load time, so reassignment
    would not affect it."""
    from ffmpeg_mcp_lite.tools import frames as frames_mod
    monkeypatch.setattr(frames_mod.config, "output_dir", temp_dir)
```

The rest of the tests do `monkeypatch.setenv(...)` + `config.config = config.Config()` (`test_convert.py:13-16`), that **it doesn't work** for `frames.py` because that module did
`from ..config import config` and captured the instance. It’s the type of global setup that FileX will have identical the day that it has a hot engine singleton (reglance) 14).

**As a template for FileX, the verdict:** copy `conftest.py` such as (generation of synthetic fixtures with the motor itself + `skip` if missing), copy the discipline of a test file by tool, and **add what is missing**: an assert of properties of the output artefact via `ffprobe`/`identify` in all conversions, not only in
`info`. Without that, the suite does not distinguish “converted” from “write a file of 0 bytes».

### B.3 `config.py`: 23 lines, correct in their reach and with a big hole

```python
# src/ffmpeg_mcp_lite/config.py:10-21
self.ffmpeg_path  = os.environ.get("FFMPEG_PATH",  "ffmpeg")
self.ffprobe_path = os.environ.get("FFPROBE_PATH", "ffprobe")
self.output_dir   = Path(os.environ.get("FFMPEG_OUTPUT_DIR", "~/Downloads")).expanduser()

def ensure_output_dir(self) -> Path:
    self.output_dir.mkdir(parents=True, exist_ok=True)
    return self.output_dir

config = Config()      # config.py:23 — singleton de módulo
```

**Binaries routes:** parameterized and used always through the config (`config.ffmpeg_path` in
`convert.py:39`, `compress.py:45`, `trim.py:42`, `audio.py:45`, `merge.py:54`, `frames.py:46`,
`subtitles.py:86`; `config.ffprobe_path` in `info.py:28` and `frames.py:57`). Never call `"ffmpeg"` literal from a tool. Documented in `README.md:409-411`.

**Output Directory: the best idea of the repo.** There is a configured output directory, and **the model can not choose where to write** in 5 of the 8 tools: the name is derived from the input.

```python
# convert.py:35-36
output_dir  = config.ensure_output_dir()
output_path = output_dir / f"{path.stem}_converted.{output_format}"
```

Same in `compress.py:41-42` (`_compressed.mp4`), `trim.py:38-39` (`_trimmed{suffix}`), `audio.py:31-32`,
`frames.py:39-40` (`{stem}_frames/`). This is it **half the rule 12** implemented in a cheap way: the writing is confined to a root declared by configuration, and the name is deterministic and predictable.

**But the confinement has two leaks and is unidirectional:**

- **`ffmpeg_merge` and `ffmpeg_add_subtitles` accept `output_path` arbitrary** model (`merge.py:38-39`, `subtitles.py:72-73`): `Path(output_path).expanduser().resolve()` and write. Two of eight tools eslayer the confinement completely.
- **The entrance is not confined at all.** The pattern `Path(file_path).expanduser().resolve()` +
  `exists()` + `is_file()` repeats in the 8 (`convert.py:29-33`, `info.py:21-25`, `compress.py:27-31`,
  `trim.py:32-36`, `audio.py:25-29`, `merge.py:30-35`, `frames.py:32-36`, `subtitles.py:59-69`). `resolve()`
  **normalize** (is the equivalent of `realpath`) but **not compared to any root**. Any record of the record is worth, exactly as the two documentary servers measured in `bench/mcp-ergonomia.md` §6.1.

**Limits and timeouts: there are no.** `grep -rn "timeout\|wait_for\|max_\|limit\|MAX" src/` → **zero results**.
There is no `asyncio.wait_for` around any of the 9 subprocesses, no maximum input size, no maximum duration. `ffmpeg_compress` with `preset="veryslow"` about a file 4 GB runs indefinitely.
The `asyncio.create_subprocess_exec` (`convert.py:56-61` and equivalents) at least **does not block the event loop** — the server continues to attend other requests — which is correct and is more than it does
`video-audio-mcp`, but the individual call has no way out.

**Annotations: zero.** `mcp.tool()(fn)` naked `server.py:17-24`. `ffmpeg_get_info` it's just pure reading (`info.py:27-34` just call `ffprobe`) and **it's not marked `readOnlyHint`**, that is fair the annotation that would give the most value in this catalog.

### B.4 What returns the model

Same as A —**prose with the route**— but better in two cases and worse in one.

```python
# convert.py:66
return f"Converted successfully: {output_path}"
# trim.py:67
return f"Trimmed successfully: {output_path}"
# audio.py:67
return f"Audio extracted successfully: {output_path}"
# subtitles.py:107
return f"Subtitles added successfully: {out_path}"
# merge.py:73
return f"Merged {len(paths)} files successfully: {out_path}"
```

**The two hits:**

1. **`ffmpeg_compress` returns metrics** (`compress.py:71-81`), and are the correct metrics:

```python
original_size   = path.stat().st_size
compressed_size = output_path.stat().st_size
reduction = (1 - compressed_size / original_size) * 100
return (f"Compressed successfully: {output_path}\n"
        f"Original: {original_size/1024/1024:.2f} MB\n"
        f"Compressed: {compressed_size/1024/1024:.2f} MB\n"
        f"Reduction: {reduction:.1f}%")
```

   It's the only tool of the four repos that tells the model **if the operation got its target**.
   Cost: ~40 tokens. It's still multiline prose that you have to pars, but the *contents* is exactly the enriched handle that the ruler 1 FileX Ask (`{ruta_salida, bytes, ...}`).

2. **`ffmpeg_get_info` back JSON**, and **filtered** (`info.py:46-88`): take the output `ffprobe -show_format -show_streams` and **stays with you 4 format and field 3–7 by stream** instead of re-sending it whole MP4 typical are several thousand tokens ( dozens of streaming fields, `disposition`,
   `tags`, `side_data_list`); this cut leaves her in a few hundred. **It's the rule 3 applied to the binary case**:
   read as a default instead of dumping. The author’s comment says it (`info.py:48`: `# Extract key information for a cleaner response`).

**The mistake:** `ffmpeg_extract_frames` returns `f"Extracted {frame_count} frames to: {output_dir}"` (`frames.py:92`). A directory with N files and **no list, no name pattern, no example route**. The model knows there's 60 frames and where the folder is, but you don't know what they're called
`frame_0001.jpg` — that's in it `frames.py:42` and never leaves the server. To use them you have to guess or list the directory with another tool.

### B.5 Errors: `raise` with the `stderr` raw inside

Here FFmpeg-mcp-lite does **one thing good and one evil**, and are the same line.

```python
# convert.py:63-64
if proc.returncode != 0:
    raise RuntimeError(f"ffmpeg convert failed: {stderr.decode()}")
```

Identic in `compress.py:68-69`, `trim.py:64-65`, `audio.py:64-65`, `merge.py:70-71`, `frames.py:86-87` and `:69-70`,
`subtitles.py:104-105`, `info.py:43-44`.

**Good:** `raise`, no `return`. The exception spreads to FastMCP, which produces **`isError: true`**. A mistake is a failure 27 video-audio-mcp tools that return `isError: false` with the word "Error" in a sentence, this is correct and that is what FileX should do (regulatory) 9).

**Bad:** in the `stderr.decode()` **whole**. Same problem as A.6 — banner of FFmpeg, `configuration:` with 50 flags, libav versions — only now well labeled as error. And previous validation does have clean and short messages:

```python
raise FileNotFoundError(f"File not found: {file_path}")            # convert.py:31
raise ValueError("Cannot specify both end_time and duration. Use one or the other.")  # trim.py:28
raise ValueError("Must specify either interval or count.")          # frames.py:30
raise ValueError("Need at least 2 files to merge")                  # merge.py:25
```

All below 20 tokens, they name the cause, and those of mutual exclusion **they say what to do**. The problem is that the mistake *interesting* —why FFmpeg couldn't—it's just the one who comes in raw.

Contrast note: `.claude/skills/mcp-builder/SKILL.md:175` checks as the check box is completed «**Actionable error messages**». The code says something else. It’s a useful reminder that a quality MCP checklist is not good if no one sees what text the model sees.

---

## C) `image-worker-mcp` — the case where the handle was NOT mandatory, and still do it wrong

### C.1 `services/` compared with `tools/`: separation exists but **it's not the one that looked like**

**`services/` does not contain logic of conversion. They are backends from up to cloud.** `BaseUploadService` is an abstract with a single method `upload(buffer, filename, args)` (`src/services/types.ts:49-57`), implemented by
`S3UploadService` (`src/services/s3.ts:20-142`), `CloudflareUploadService` (`src/services/cloudflare.ts:18-138`) and `GCloudUploadService` (`src/services/gcloud.ts:15-110`), selected by a Factory with zod validation of environment variables (`src/services/factory.ts:8-43` and `:46-71`).

The seam is **asymmetrical**:

- **`upload_image` yes, he has injection of real dependency:** `new UploadTool(args, this.uploadService).exec()` (`src/server.ts:33`); the service is built once in the builder (`src/server.ts:18`) and the tool only receives it (`src/tools/upload.ts:60-67`) and invokes (`:129`). Weaponable with a double.
- **`resize_image` it's got no seam.** All conversion lives in `class ImageProcessor` (`src/tools/sharp.ts:60-315`), in the **same file** that the zod scheme (`:11-56`) and adapter (`:317-320`), and returns directly `CallToolResult` SDK MCP (`:264`, imported into `:4`).

**Verdict: Not well done for what FileX wants.** There is no layer `core/` image. `ImageProcessor` mix I/O (`fs.readFileSync` in `sharp.ts:78`, `fs.writeFileSync` in `:254`, `fetch` via `utils.ts:94-127`), decoding, transformation and **serialization of the MCP response** (`:278-297`). It's well organized
*internally* by private methods —`getInputBuffer` (`:68-94`), `validateAndInitializeSharp` (`:101-152`),
`applyResize` (`:154-180`), `applyTransformations` (`:182-218`), `formatOutput` (`:220-248`), `saveToFile` (`:250-262`), orchestrated in `exec()` (`:264-314`)— but the core **is not removable without dragging MCP SDK**.

The lesson for FileX is the other way around what is expected: **the clean separation of this repo is that of the cloud (Strategy + Factory), not that of the conversion**. And the separation that does work for FileX is that of
`ffmpeg-mcp-lite` (§B.1), achieved without architecture: pure functions in `tools/` that they don't matter `mcp`.

Tools: **only 2**, registered in `src/server.ts:27-35` with zod schemes like *raw shape* (`resizeImageSchema` in `tools/sharp.ts:11-56`, `uploadImageSchema` in `tools/upload.ts:14-56`).
**Annotations: zero** — use the legacy overload `server.tool(name, description, schema, cb)` of the SDK 1.11.4 (`package.json:43`), no `registerTool()`, that is the API that supports `annotations`. `resize_image` writes in arbitrary disk and `upload_image` outgoing network: `destructiveHint` and `openWorldHint` they should be worth it `true` and do not exist.

Contract Bug detected by reading: `uploadImageSchema` **no exposes `service`** despite the fact that `UploadImageArgs` he declares it (`src/services/types.ts:39`) and the `Readme.md:82` documents an example by passing it. The model sends it and the scheme discards it in silence.

### C.2 `libheif-js.d.ts` and HEIC

**Why do you need to:** `sharp` 0.34.1 (`package.json:48`) in their builds prebuilt does not bring libheif by HEVC license, so HEIC must decode it separately. It is used `libheif-js@^1.18.2` (`package.json:46`) imported from the WASM subpath: `import libheif from 'libheif-js/wasm-bundle'` (`src/tools/sharp.ts:5`). The WASM bundle carries the embedded binary and avoids native dependencies — consistent with the promise “No system depended»
(`Readme.md:185`).

**What is it `.d.ts`:** the unpublished package for that subpath, so `src/libheif-js.d.ts:1-11` is an environment module shim with **only what the code uses** — `HeifDecoder.decode()` and `HeifImage` with
`get_width/get_height/display`. The file itself admits that it is partial (`libheif-js.d.ts:7`:
`// Add other exports from libheif-js if needed`) and `display` does not declare type of return (`:5`).

**The HEIC way in `tools/sharp.ts` and what to copy:**

```ts
// sharp.ts:96-99 — detection by magic bytes, NO by extension
private isHeif(buffer: Buffer): boolean {
  const signature = buffer.toString('ascii', 4, 12);
  return ['ftypheic','ftypheix','ftyphevc','ftyphevx','ftypmif1','ftypmsf1'].some(s => signature.includes(s));
}
```

Sniffing of the box `ftyp` ISO-BMFF offset 4..12: robust compared with lying extensions, which is exactly the problem of a server where the file name is written by an agent. **This is copyable as.**

The bridge to `sharp` is via crude pixels (`sharp.ts:102-141`): `decoder.decode()` (`:105`), `display()` wrapped in promise on a `Uint8ClampedArray(w*h*4)` (`:113-121`), and then
`sharp(pixelBuffer, { raw: { width, height, channels: 4 } })` (`:129-135`), with the `channels: 4` **hardcoded and the comment admitting the assumption** (`:133`: `// Assuming RGBA, common for HEIF decoders`).

**Two defects FileX should avoid:** only processes `decodedImages[0]` (`sharp.ts:110`), ignoring bursts and Live Photos — which is precisely what an iPhone HEIC usually contains. And by hand fixing `this.inputFormat = 'heic'` (`:127`), if the model doesn't happen `format` explicit `outputFormat` falls `'heic'` (`:221`), that doesn't match any `case` switch (`:226-243`) and throw `Unsupported output format: heic` (`:244-245`):
**convert a HEIC without specifying output format always fails**. The two integration tests with a
`.heic` actual (`tests/tools/sharp.test.ts:280-390` and `:392-470`) they dodge it because they both pass `format` explicit (`:336`, `:430`). Same latent bug with `gif` and `tiff`, that are in `SUPPORTED_INPUT_FORMATS` (`constants.ts:1`) but not in `SUPPORTED_OUTPUT_FORMATS` (`:2`).

### C.3 The special case: **A YES image could be returned to the model.**

This was the interesting question of the lane, because the models see images: here the handle **no** would be mandatory. Short answer: **the repo returns base64 inside a text JSON, never a block
`ImageContent` of MCP, and without any size limit.**

```ts
// src/tools/sharp.ts:278-297
return {
  content: [
    { type: 'text',
      text: JSON.stringify({
        ...(this.args.outputImage ? { image: outputBase64 } : {}),
        format: outputFormat,
        width: finalMetadata.width,
        height: finalMetadata.height,
        size: outputBuffer.length,
        savedTo: this.args.outputPath || null,
        source: this.args.imagePath ? 'file' : this.args.imageUrl ? 'url' : 'base64',
      }, null, 2) },
  ],
};
```

**It is at the same time the best and worst result of the four reposses.**

Best: **is the only one that returns a structured and non-prosa object.** `format`, `width`, `height`, `size`,
`savedTo` — that's literally the handle that the ruler is 1 FileX specific (`{ruta_salida, formato, bytes, …}`), and it costs 40 no other one in four comes there.

The worst, and it's three things:

1. **Is not `ImageContent`.** `grep type: 'image'` on `src/` → zero results. `bufferToBase64` (`src/utils.ts:63-65`) before `data:${mimeType};base64,`, prefix that makes the chain **invalid** for the field `data` of a `ImageContent` MCP (which requires pure base64): signal that emitting an image block was never contemplated `mimeType` correct and the buffer are available in `sharp.ts:272`; build
   `{type:'image', data, mimeType}` would have been trivial. **The model receives a base64 strip as a flat text:
   pays the cost in tokens of the image and does not get the multimodal capacity.** It's the worst of the two worlds.
   The contract is set by the tests: `tests/tools/sharp.test.ts:364` asserta
   `resultContent.image.startsWith('data:image/jpeg;base64,')`.
2. **No size limit, no one, nowhere.** Verified in negative: there is no `maxSize`, no threshold in bytes, no comparison against `outputBuffer.length` (its only use is informative, `sharp.ts:288`), nor truncated, nor failureback «if it weighs more than X, returns only the route». `constants.ts` are 11 lines and contains no caps (§C.5). The only brake is the boolean `outputImage`, with default `false` (`sharp.ts:50`): a
   all-or-nothing switch **decide the model**. If he puts it on `true` about a PNG 5 MB, the serialization is 100 % of the base64 —**also indented with `null, 2`** (`sharp.ts:293`)— and he's sent for stdio.
3. The only thing that keeps the way out small is an accident: the defaults `DEFAULT_WIDTH = 800` /
   `DEFAULT_HEIGHT = 600` (`constants.ts:5-6`) applied in `sharp.ts:164-165`. And that's not reliable: if the model goes by itself `width`, `height` remains `undefined` (`sharp.ts:159-162`) and the default does not apply.

**Conclusion for FileX: the case of "returning the image to the model" remains unresolved.** This repo is not the reference that was sought; it is the counterexample. The rule that comes out of here is proper and you have to write it:
*return `ImageContent` really, only under an explicit byte cap, and above the cap return the handle with the dimensions* — because a thumbnail of 800×600 in JPEG q80 are ~60 KB ≈ 80 KB base64, order 20–30 K tokens, which is already expensive; and an unreviewed iPhone photo are millions.

### C.4 Routes: without confinement, and `upload_image` is a primitive exfiltration

**No root, no allowlist, no sandbox, no root, no `realpath`, nor `path.resolve`.** The module `path` of Node **I don't even care** in `src/`; the only appearance of `path.join` is `error.path.join('.')` of zod (`factory.ts:62`).

```ts
// sharp.ts:75-78 — arbitrary reading
const normalizedPath = normalizeFilePath(this.args.imagePath);
inputBuffer = fs.readFileSync(normalizedPath);

// sharp.ts:250-254 — arbitrary writing chosen by the model, without overwriting
const normalizedOutputPath = normalizeFilePath(this.args.outputPath);
fs.writeFileSync(normalizedOutputPath, outputBuffer);
```

`normalizeFilePath` (`src/utils.ts:72-89`) **it's not a security function**: only des-scapa shell characters (`\ ` → space `:74`, and `\'`, `\"`, `` \` ``, paréntesis y llaves en `:77-86`), a patch for when the model hits a copied route from a terminal. In Windows you can corrupt legitimate routes with backslash.

And the serious case: `upload_image` read the route to the model (`upload.ts:77-87`, `:80`) and **he climbs a bucket of cloud** (`:129`) **without validating at any time that is an image** — `UploadTool.getInputBuffer` (`upload.ts:69-99`) he doesn't call sharp or watch magic bytes `imagePath: '~/.aws/credentials'` reads and goes up.
(The URL route does validate `content-type: image/*` in `utils.ts:107-113`; the file route doesn't validate anything.)

Architectural irony that is worth as a design lesson: **cloud services do have overwriting guard** (`s3.ts:56-74`, `cloudflare.ts:50-67`, `gcloud.ts:51-59`, all with `File ... already exists. Set overwrite=true`), and **the local disk of the user has none**. `resize_image` overwrite in silence.

Temporals: None is used. Everything in memory with Buffers; the only disc artifact is the `outputPath` order.

### C.5 Errors and `constants.ts`

**There is no healing or classification function.** `src/utils.ts` complete (128 lines) contains only validators and helpers: `isValidInputFormat`, `isValidOutputFormat`, `isValidDimensions`, `isValidQuality`,
`getFileExtension`, `base64ToBuffer`, `bufferToBase64`, `normalizeFilePath`, `fetchImageFromUrl`. Nothing
`sanitizeError`/`classifyError`.

```ts
// sharp.ts:305-312 — two channels mixed
if (error instanceof McpError) { throw error; }           // → error de protocolo JSON-RPC
return { content: [{ type: 'text',
         text: `Error processing image: ${error instanceof Error ? error.message : String(error)}` }],
         isError: true };                                  // → mensaje de sharp/libvips VERBATIM
```

The message of libvips comes raw (`"VipsJpeg: Premature end of JPEG file"`, `"Input buffer contains unsupported image format"`). It's not a banner 3 KB like FFmpeg — libvips is terse — but the message is neither translated nor bounded. Handwritten messages expose the absolute path. `Failed to read image from path:
${this.args.imagePath}. ${error.message}` (`sharp.ts:80-84`), `Failed to save image to ${this.args.outputPath}:
…` (`:256-260`), y los de libheif verbatim (`:136-141`). Los servicios de nube pueden filtrar ARNs, nombres de bucket y request IDs del SDK de AWS (`s3.ts:111-114`, `cloudflare.ts:102-105`, `gcloud.ts:85-88`).

Misleading message bug: any `ZodError` configuration — Cloudflare or GCS — is reported as
**`"S3 configuration validation failed: …"`** with the `"S3"` hardcoded (`factory.ts:60-67`, `:65`).

`constants.ts` complete **11 lines**:

| Constant | Value | Line |
|---|---|---|
| `SUPPORTED_INPUT_FORMATS` | `['jpeg','jpg','png','webp','avif','tiff','gif','heic','heif']` | `constants.ts:1` |
| `SUPPORTED_OUTPUT_FORMATS` | `['jpeg','png','webp','avif']` | `constants.ts:2` |
| `DEFAULT_QUALITY` | `80` | `constants.ts:4` |
| `DEFAULT_WIDTH` | `800` | `constants.ts:5` |
| `DEFAULT_HEIGHT` | `600` | `constants.ts:6` |
| `SUPPORTED_UPLOAD_SERVICES` | `['s3','cloudflare','gcloud']` | `constants.ts:9` |
| `DEFAULT_UPLOAD_SERVICE` | `'s3'` | `constants.ts:10` |

**What is not parameterized and should:** no caps size; no timeout —`fetchImageFromUrl` (`utils.ts:94-127`) call `fetch(url)` **without `AbortController`**, without limit of unloaded bytes (`:116-117` does `arrayBuffer()` of whatever) and **without SSRF protection** (`localhost`, `169.254.169.254` are not blocked: it is the same markitdown-mcp hole measured in `bench/mcp-ergonomia.md` §6). The dimensional limit
`10000` is hand-doubted `utils.ts:24`, `:27` and `sharp.ts:28-29`; and `isValidDimensions`,
`isValidQuality` and `isValidOutputFormat` (`utils.ts:16-41`) are **dead code in production**, they just call them the tests (`tests/utils.test.ts:29-73`). `DEFAULT_UPLOAD_SERVICE` it's never used either: `factory.ts:9` hardcodea
`'s3'`.

Relevant operating detail: `UploadServiceFactory.create()` it's called in **builder** (`server.ts:18`), so **if cloud credentials are missing, the server dies when booting even if the user only wants
`resize_image`**, and `bin/image-worker-mcp.mjs:12` swallows the mistake `.catch(() => process.exit(1))` without printing anything. A conversion server should not die for a capacity that no one asked for.

---

## D) `markitdown_mcp_server` — 162 lines, 86 ⭐, and **zero tools**

The finding is structural and not anticipated by the statement.

**This server does not expose any MCP tool. It displays two *prompts*.**

```python
# src/markitdown_mcp_server/server.py:8-31
PROMPTS = {
    "md": types.Prompt(name="md",
        description="Convert document to markdown format using MarkItDown",
        arguments=[types.PromptArgument(name="file_path",
                   description="A URI to any document or file", required=True)]),
    "ls": types.Prompt(name="ls",
        description="list files in a directory",
        arguments=[types.PromptArgument(name="directory",
                   description="directory to list files", required=True)]),
}
```

There are only two registered handlers: `@app.list_prompts()` (`server.py:48`) and `@app.get_prompt()` (`server.py:53`).
**There is no `@app.list_tools()` nor `@app.call_tool()` in the 153 lines `server.py`.** Use the low-level API
`Server("document-conversion-server")` (`server.py:45`), not FastMCP, so the abilities announced
`initialize` (`server.py:148-151`) will not include tools.

### D.1 What's different from the `markitdown-mcp` microsoft Officer

`repos/ai-engines/markitdown/packages/markitdown-mcp/src/markitdown_mcp/__main__.py`, 140 lines:

| | Officer (Microsoft)) | This one (KorigamiK) |
|---|---|---|
| MCP surface | **1 tool** `convert_to_markdown(uri)` (`__main__.py:20-23`) | **0 tools, 2 prompts** (`server.py:8-31`) |
| SDK API | FastMCP (`__main__.py:5`, `:17`) | `mcp.server.Server` low level (`server.py:6`, `:45`) |
| API de markitdown | `.convert_uri(uri)` — schemes `http:`/`https:`/`file:`/`data:` (`__main__.py:23`) | `.convert(file_path)` — **system route**, Ancient API (`server.py:37`) |
| Transport | stdio + Streamable HTTP + SSE, with `Starlette`/`uvicorn` (`__main__.py:34-78`, `:115-134`) | only stdio (`server.py:141`) |
| Security notice | Yes: when bindear outside localhost prints that **no authentication and the server reads files with the privileges of the user** (`__main__.py:117-128`) | None |
| Plugins | `MARKITDOWN_ENABLE_PLUGINS` with explicit parseum (`__main__.py:26-31`) | Does not exist |
| Extras | — | `ls` list **any directory of the disk** (`server.py:87-136`), and `main()` run `os.system("notify-send …")` when it starts (`__init__.py:8`) |

Note on routes: the third-party uses `md.convert(file_path)`, so **accepts system routes** —just what the officer rejects with `Unsupported URI scheme: D` (`bench/mcp-ergonomia.md` §6)— and probably that's why its users "work them" where the officer fails. It's the rule 11 backwards: two servers of the same engine with route conventions **incompatible**.

### D.2 Why a prompt server is not for an agent — and what it says on the market

The protocol difference is the one that matters: **a tool chooses the model; a prompt invokes it by the person.** The MCP prompts are displayed in customers as bar commands that the user writes. An autonomous agent that receives "convert this PDF" and consults `tools/list` **he won't see anything**. This server is not automated: it is a macro for a human.

And the result of the prompt `md` injecting **the entire document** in a `PromptMessage` role `user` (`server.py:72-82`):

```python
text=f"Here is the converted document in markdown format:\n{markdown_title or ''}\n{markdown_content}"
```

The same 85 259 tokens measured for a PDF of 60 pages, with two aggravations: they enter as **user message**, not as a tool result—the model treats them as instruction, not as a returned data—and without the possibility of accompaniment `ls` (`server.py:87-136`) makes something even more expensive for what it brings: **list the directory three times** in the same chain (grouped by extension in `:111-115`, without extension in `:116-117`, and
complete listing numbered in `:120-122`).

Mistake management: `convert_to_markdown` (`server.py:34-41`) catch `Exception` and **returns the exception as if it were the document**:

```python
except Exception as e:
    return None, f"Error converting document: {str(e)}"
```

The return value has the same type in success and in failure, and downstream (`server.py:70-78`) that string is injected as «Here is the converted document in markdown format: Error converting document: …». **The model receives a message that tells you that's the document.** It's the rule 9 in its purest form.

**What does it say about the market, what is the real question.** That the most widespread conversion MCP in the world are 162 lines, zero tools, two prompts, no tests, no fixed unit license, with `os.system` on the start, `description = "Add your description here"` without filling in `pyproject.toml:5` and `server_name = "example"` in the `initialize` (`server.py:146`) — and even more stars than Microsoft — it means that
**the dissemination determines the registration (Smithery: badge en `README.md:3`, `smithery.yaml` in the root) and ease of installation, not the quality of the contract**. For FileX is a double warning: distribution matters as much as design, and **there is no real competition to overcome in quality**. The sector bar is on the ground;
what is not resolved by anyone is exactly what this document has not been able to find in any repo:
a structured, annotated, binding and confined binary output contract.

---

## E) `kordoc` — classification of errors: `sanitizeError`, `classifyError`, `KordocError`

Single component, in `src/utils.ts` (181 lines) and their call sites. It is the problem that docling-mcp solves badly (responded `pip install openai-whisper` before a `.mkv`).

### E.1 `KordocError`: a marker of type, not a structure

```ts
// src/utils.ts:23-28
export class KordocError extends Error {
  constructor(message: string) { super(message); this.name = "KordocError" }
}
```

**Without `code`, without `hint`, without `cause`, without `path`.** All information — including the actionable track and sometimes the absolute route — goes as free text within `message`. The comment `utils.ts:19-22` explains the purpose: to allow `sanitizeError` distinguishes **by `instanceof`**, without matching patterns on an allowlist. Unique subclass: `ZipBombError` (`src/hwpx/parser-shared.ts:20`).

The code enum exists but **lives uncoupled from the exception**: `ErrorCode` in `src/types.ts:289-302`, 12 values — `EMPTY_INPUT`, `UNSUPPORTED_FORMAT`, `ENCRYPTED`, `DRM_PROTECTED`, `CORRUPTED`, `DECOMPRESSION_BOMB`,
`ZIP_BOMB`, `IMAGE_BASED_PDF`, `NO_SECTIONS`, `PARSE_ERROR`, `MISSING_DEPENDENCY`, `OUTPUT_TOO_LARGE`. The code is hosted in `ParseFailure.code?` (`types.ts:395-401`), and exception and code only meet on the edge of the parser (`src/index.ts:129`, `:140`, `:152`, `:185`, `:207`, `:217`, `:227`, `:237`, `:247`), always like
`{ success:false, fileType, error: sanitizeError(err), code: classifyError(err) }`.

### E.2 `classifyError`: matching substrings, not types

```ts
// src/utils.ts:166-181
export function classifyError(err: unknown): ErrorCode {
  if (!(err instanceof Error)) return "PARSE_ERROR"
  const msg = err.message
  if (msg.includes("DRM")) return "DRM_PROTECTED"
  if (msg.includes("암호화") || msg.includes("암호로 보호")) return "ENCRYPTED"
  if (msg.includes("optional dependency")) return "MISSING_DEPENDENCY"
  if (msg.includes("Invalid string length") || msg.includes("Cannot create a string longer")) return "OUTPUT_TOO_LARGE"
  if (msg.includes("ZIP bomb") || msg.includes("ZIP 비압축 크기 초과") || msg.includes("ZIP 엔트리 수 초과")) return "ZIP_BOMB"
  if (msg.includes("bomb") || msg.includes("크기 초과") || msg.includes("압축 해제")) return "DECOMPRESSION_BOMB"
  if (msg.includes("이미지 기반")) return "IMAGE_BASED_PDF"
  if (msg.includes("섹션") && (msg.includes("찾을 수 없") || msg.includes("없음"))) return "NO_SECTIONS"
  if (msg.includes("시그니처") || msg.includes("복구할 수 없")) return "CORRUPTED"
  return "PARSE_ERROR"
}
```

Nine more failed branches, all over `err.message`. Precise points:

- **Don't look `err.code` of Node.** `ENOENT`/`EACCES`/`EISDIR` **they don't have a branch** and fall `PARSE_ERROR` (`:180`);
  fs error management lives apart, in `mcp.ts:86-97`.
- The order is deliberate and is commented: DRM before encrypted (`utils.ts:169`), `ZIP_BOMB` before
  `DECOMPRESSION_BOMB` because the second rule is more lax.
- **The patterns are in Korean.** The classification works because the messages wrote them kordoc. An exception of bookstore in English almost always falls to `PARSE_ERROR`. It is fragile by construction: a change in writing breaks the classification in silence. `tests/error-codes.test.ts:8-52` set ten cases, which is the only brake.
- **`classifyError` NO APPOSE.** Returns a string enum. The driveable tracks exist but are hardcoded in the `message` on the site of `throw` — p.ej. `src/hwp5/parser.ts:139` starts
  *«password protected HWP document. Specify the opening password in the option `password`»*, that **name the exact parameter of the MCP tool**.

### E.3 `sanitizeError`: a binary allowlist, not a scrubber

```ts
// src/utils.ts:34-37
export function sanitizeError(err: unknown): string {
  if (err instanceof KordocError) return err.message
  return "문서 처리 중 오류가 발생했습니다"       // "ocurrió un error procesando el documento"
}
```

Two behaviors and nothing in the middle: **`KordocError` → verbatim, without cutting anything; anything else → it discards whole and replaces with a constant.**

- **Battery strokes: never emit.** It's just touching `.message`, never `.stack`. In everything `src/`.
- **Absolute routes: they are eliminated only if they came from a `Error` no-Kordoc.** If the `KordocError` takes them inside, they pass intact — and it carries them, by design: `mcp.ts:45`, `:46`, `:71`, `:120`, `:129`, `shared/offline.ts:72`.
- **`stderr` engines: filters when someone re-enrolls it `KordocError`.** Four confirmed points:
  `hwp3/parser.ts:123-125` (raw message `zlib.inflateRawSync`), `hwpx/parser-shared.ts:118` (xmldom raw), `hwpx/profile-io.ts:80` (raw `JSON.parse`), `ocr/image-ocr.ts:88` (raw from the `import("sharp")` failed).
- **Secrets: no writing.** The module `src/redact.ts` not applicable to errors.
- Contract fixed `tests/security.test.ts:107-131`: a `ENOENT: … 'C:\Users\admin\secret.hwp'`, a route
  `node_modules/pdfjs-dist/build/pdf.js:1234` and a `EACCES … '/home/user/.ssh/id_rsa'` **they're crushing** but that test covers the case `Error` native; **it doesn't cover `KordocError` with route inside**.

### E.4 The really valuable piece: `describeError`, which is **only of the MCP**

CLI matters `sanitizeError`/`classifyError` raw (`src/cli.ts:12`) and it has no slopes layer. The MCP has its own wrapper, and that's what you have to copy:

```ts
// src/mcp.ts:84-100
export function describeError(err: unknown): string {
  if (err instanceof KordocError) return err.message
  const code = (err as NodeJS.ErrnoException)?.code
  if (typeof code === "string" && /^E[A-Z]+$/.test(code)) {
    const hints: Record<string, string> = {
      ENOENT: "파일 또는 디렉토리를 찾을 수 없습니다",   // no se encuentra el fichero o directorio
      EACCES: "접근 권한이 없습니다",                   // sin permiso de acceso
      EPERM:  "작업 권한이 없습니다",
      EISDIR: "파일이 아니라 디렉토리입니다",            // es un directorio, no un fichero
      ENOTDIR:"경로 중간이 디렉토리가 아닙니다",
      ENOSPC: "디스크 공간이 부족합니다",               // no queda espacio en disco
    }
    return `파일 시스템 오류 [${code}]: ${hints[code] ?? "경로와 권한을 확인하세요"}`
  }
  const cls = classifyError(err)
  return cls === "PARSE_ERROR" ? sanitizeError(err) : `문서 처리 중 오류가 발생했습니다 (${cls})`
}
```

**This is the only code board→track of the repo, and is exclusive to the MCP surface.** Translate the `errno` to natural language **without the route** (`:96`), and for the rest annexes the `ErrorCode` in brackets instead of crushing everything into the generic phrase; the reason is declared in `mcp.ts:81-82`. It's the explicit recognition that **the model needs another text than the person**, and is the practical confirmation of the cost of the MCP layer that
`analysis/00-mcp-patrones.md` estimated.

**The MCP answer is always `{content:[{type:"text", text}], isError: true}` — plain text, never an object, never a field `code`.** Two families, ~35 sites: `` `¢: ${describeError(errr)}` `` (`mcp.ts:244-245`, `:280-281`,
`:355-356`, `:406-407`, `:466-467`, `:508-509`, `:542-543`, `:718-719`, `:777-778`, `:842-843`, `:1021-1024`,
`:1143-1146`) and `` `rabbi tract ¢Ü (${result.fileType}): ${result.error}` `` (`:207`, `:389`, `:438`, `:531`, `:660`,
`:932`, `:988`).

> **Important finding:** in the second family the MCP uses `result.fileType` and `result.error` but **discards
> `result.code`**. The `ErrorCode` formal structure (`ENCRYPTED`, `CORRUPTED`, `ZIP_BOMB`…) **never gets to the model on the failed parseo route**. I'd just get on the road `describeError:99`, that almost never gets to because the line 85 intercepts the `KordocError`. In practice **the model sees prose, not codes** — while the CLI does issue them structured in `--format json` (`cli.ts:176-183`). **The machine surface exposes less
> structure that the human surface.** It's exactly the reverse of how it should be.

### E.5 The messages that the model sees, and the verdict

Rebuilt from the code (longitudes by counting of characters, not measures in execution):

| Case | Message | ~chars | Judgment |
|---|---|---:|---|
| Non-existent file (`mcp.ts:43-45` → `:244`) | `오류: 파일을 찾을 수 없습니다: C:\…\보고서.hwp` | 50-70 | Short and clear, **but returns the absolute route solved** |
| **Unencumbered claim** (`mcp.ts:52`) | `오류: 지원하지 않는 확장자입니다: .txt (허용: .hwp, .hwpx, .hml, .pdf, .xls, .xlsx, .docx, .png, .jpg, .jpeg, .webp)` | ~115 | **The best of the system**: name the cause and **lists valid alternatives** |
| Format not supported by magic bytes (`mcp.ts:183`) | `지원하지 않는 파일 형식입니다: C:\…\archivo.pdf` | ~40 | **No** lists alternatives and repeats the route. Worse than the previous |
| Corrupt file (`hwp5/parser.ts:131` → `mcp.ts:207`) | `파싱 실패 (hwp): HWP 시그니처 불일치` | ~25 | Name the cause, **loses `CORRUPTED`**, he doesn't suggest anything |
| **Encrypted document** (`hwp5/parser.ts:139`) | `파싱 실패 (hwp): 암호로 보호된 HWP 문서입니다. password 옵션에 열기 암호를 지정하세요.` | ~60 | **The best end-to-end**: cause + **the exact parameter of the tool** to reinvent |
| Exception of bookshop without wrapping (`index.ts:207` → `mcp.ts:389`) | `파싱 실패 (pdf): 문서 처리 중 오류가 발생했습니다` | ~30 | **Zero information.** Over-saneado: the model cannot be corrected |

**Form verdict: all below 120 characters, none is a dump, none of them has a stack trace.** The problem is not verbity—which is the sin of A, B and docling-mcp—but the **inconsistency**: some list alternatives, others are opaque, and the structured code is thrown before reaching the model.

### E.6 ¿Eat the sin of `pip install openai-whisper`? **Yes, confirmed three times**

| Site | Text that arrives at the model |
|---|---|
| `src/index.ts:196-200` | `PDF 파싱에 pdfjs-dist가 필요합니다. 설치: npm install pdfjs-dist` → it's on the way `mcp.ts:207/389/438` |
| `src/ocr/image-ocr.ts:86-89` | `…optional dependency 'sharp' 가 필요합니다. \`npm install sharp\` 후 다시 실행하세요. 원인: ${e.message}` → `index.ts:129` he preserves it because he's `KordocError`, and **drags the raw message of the failed import** |
| `src/render/rasterize.ts:34-36` | `PNG 래스터에는 sharp가 필요합니다 (npm install sharp). …format: "svg" + output_path…` → `describeError:85` verbatim → `mcp.ts:899` |

The comment `src/ocr/image-ocr.ts:85` it's explicit: **design deliberately seeks that the `npm install` through sanitation**. It's the same kind of failure as docling-mcp.

But it's **less serious in form, and one of three points to the solution**: `rasterize.ts:34-36` accompany the installation instruction with **an unbanded alternative that the model can execute right now** (`format: "svg"` + `output_path`). That's what docling-mcp doesn't do and what FileX should always do: if a capacity is missing, **the message lists the destinations that are available**, and installation instruction — if
it is issued—it goes behind, not in front.

Real inconsistency detected: `src/ocr/engine.ts:333-336`, `src/ocr/pdf-ocr.ts:184-187` and
`src/pdf/formula/pipeline.ts:310-313` they build the same text but they throw **`new Error`, no `KordocError`**, so `sanitizeError:36` he crushes them. **Four `tryImport` almost identical, three lose track and one keeps it.** The regime of healing depends on what kind it was instituted, not what information is safe.

### E.7 Extra found that solves the rule 9 better than anyone: the channel of warnings

There is a second mechanism, and it is the best answer I have seen to the markitdown "empty success" (PDF scanned → empty chain `isError:false`). `ParseWarning` with **17 structured codes** (`src/types.ts:249-277`):
`SKIPPED_IMAGE`, `SKIPPED_OLE`, `TRUNCATED_TABLE`, `OCR_FALLBACK`, `UNSUPPORTED_ELEMENT`, `BROKEN_ZIP_RECOVERY`,
`HIDDEN_TEXT_FILTERED`, `MALFORMED_XML`, `PARTIAL_PARSE`, `LENIENT_CFB_RECOVERY`, `NEEDS_OCR`, `OCR_FAILED`,
`OCR_APPLIED`, `OCR_LOW_CONF`, `COM_EMPTY`, `DRM_COM_FALLBACK`, `PAGE_BOUNDARY_APPROXIMATE`.

```ts
// src/pdf/parser.ts:257-263
if (isImageBased && ocrDone.size === 0) {
  // OCR oriented wings of class/rates, ¢ ¢ ¢Ü ¢Ü 。 ¢Ü ̄ ¢Ü ̧ ¢Ü и ¢Ü ε ¢Ü γ ¢Ü ^ ¢Ü π ¢Ü μ ¢Ü ра ¢Ü ги ¢Ü.0)
  warnings.push({
    message: `이미지 기반 PDF (${pageCount}페이지, 텍스트 ${totalChars}자) — 텍스트 레이어가 없어 OCR이 필요합니다`,
    code: "NEEDS_OCR",
  })
}
```

The comment literally says *«do not issue empty output without notice»*. And the notice closes in the description of the MCP tool parameter (`src/mcp.ts:160`): *«if the result of the parseum has a warning `NEEDS_OCR`, reintroduce with this option»*. **It is a complete auto-correction loop: the output emits a coded signal and the catalog tells the model what to do with it.** There is even granularity per page with five reasons
distinguished (`pdf/parser.ts:269-281`: `low_text`, `high_pua`, `high_control`, `high_replacement`,
`garbled_hangul`) and an explicit threshold `DOC_NEEDS_OCR_PAGE_RATIO = 0.3` (`src/pdf/quality.ts:156`, applied
`:214`).

This is more valuable for FileX than all the error classification, because it covers the case that neither A nor B nor C have: **partial success**. A video conversion that lost the subtitle track, a PDF without a text layer, a HEIC that only read the first burst image — all are hits with loss, and without a channel of encoded notices the model does not find out.

---

## Cross-sectional comparative table

| | `video-audio-mcp` | `ffmpeg-mcp-lite` | `image-worker-mcp` | `markitdown_mcp_server` | `kordoc` (context) | *docling-mcp* (measured) |
|---|---|---|---|---|---|---|
| **What returns after conversion** | **Prosa** with the route, variable wording according to internal path (`server.py:33`, `:59`, `:67`, `:336`) | **Prosa** with the route (`convert.py:66`); **+ metrics** in compress (`compress.py:76-81`); **JSON leaked** in info (`info.py:88`) | **JSON Structured** `{format,width,height,size,savedTo}` (`sharp.ts:278-297`); **+ base64 complete if `outputImage:true`, without cap** | **The entire document** as `PromptMessage` role *user* (`server.py:72-82`) | Markdown on `content` text | Asa (`document_key`), **36 tok** |
| **No tools** | **27** (`server.py`, grep) — ≈3 610 tok catalog *estimated* | **8** (`server.py:17-24`) — ≈811 tok *estimated* | **2** (`server.ts:28-34`) | **0 tools / 2 prompts** (`server.py:8-31`) | 15 (`mcp.ts`) | 19 → 3 (5 280 → 880 tok, measured) |
| **Group** | **Plana.** Section comments (`:245`,`:330`,`:483`) and categories of README: documentation, non-registration | **A file per tool**, explicit record `server.py`; group by user intention | Plana (2) | N/A | Plana | **Charging groups** by argument CLI |
| **Annotations** | **Zero** (grep without results) | **Zero** (`mcp.tool()(fn)` naked) | **Zero** (API legacy `server.tool`, no `registerTool`) | N/A (no tools) | **Zero** (grep in `mcp.ts`) | **6/19 `readOnlyHint`, 2 `destructiveHint`** |
| **Confidence of routes** | **None.** Input: `os.path.exists` in 11 sites, nothing in the rest. **Departure: choose the model, without validation** (25 tools) | **Input:** `resolve()` without root. **Departure: confined** to `FFMPEG_OUTPUT_DIR` in 5/8 (`convert.py:35-36`), **escape `merge`/`subtitles`** (`merge.py:38-39`) | **None.** `path` I don't care. `readFileSync`/`writeFileSync` with the model chain (`sharp.ts:78`, `:254`). `upload_image` **uploads arbitrary files without validating image** | **None.** `ls` list any directory (`server.py:87-136`) | `safePath` with allowlist extensions (`mcp.ts:43-52`) | None (filter of formats ì defensa) |
| **Mistake management** | **`stderr` FFmpeg raw**, up to **two gears in the concatenated** (`server.py:344`); **`isError:false` SIEMPRE** (everything gets caught and it returns as a chain) | **`raise` → `isError:true`** ✅, but with `stderr.decode()` in the whole (`convert.py:64`). Pre-validation: short and actionable messages (`trim.py:28`) | `isError:true` with `error.message` de libvips verbatim (`sharp.ts:310`); `McpError` re-launch as protocol error (`:306`) | The exception **is returned where the document would go** (`server.py:40-41`) and injected as “here you have the document» | **`describeError`** with a wrong board→track (`mcp.ts:84-100`); messages <120 chars, no traces; **throw it away `ErrorCode`** (`mcp.ts:207`); **3 escapes `npm install`** | Reenvia `pip install openai-whisper`; lists live cache keys |
| **He's got tests** | **Yes**: 763 lines, 29 tests; **verifies durations with `ffprobe`** in b-roll/transitions/concat (`:488`, `:530`, `:680`). Fixture `sample2.mp4` **absent** | **Yes**: 8 files, ~31 tests; **`conftest.py` generates material with `ffmpeg -f lavfi`** (`:17-40`); **10 error tests**; only `test_info` look inside the result | Yes: `tests/` with 6 files, incl. **2 real HEIC integration** (`sharp.test.ts:280`, `:392`) | **No** | Yes (`tests/error-codes.test.ts`, `tests/security.test.ts`) | Not verified in this lane |
| **Timeout / limits** | **None.** `.run()` blocker; `Context` imported and unused (`server.py:2`) | **None** (grep `timeout|max_|limit` in `src/` → 0). At least `create_subprocess_exec` don't block the loop | **None.** `fetch()` without `AbortController`, without limit of bytes, **without SSRF protection** (`utils.ts:94-127`) | None | `OUTPUT_TOO_LARGE`, `ZIP_BOMB`, `DECOMPRESSION_BOMB` in the enum | — |
| **Progress** | No (`Context` without using) | No | No | No | No | No |

---

## Component → repo → verdict

| Component | Repo and appointment | Verdict |
|---|---|---|
| **Troceado `tools/<dominio>.py` + `server.py` only registration + `config.py`** | `ffmpeg-mcp-lite/src/ffmpeg_mcp_lite/server.py:5-24` | **Copy verbatim.** It's the way FileX needs: core without decorator, explicit record, 811 estimated tok for 8 tools |
| **Tool functions without decorator, registered separately** | `ffmpeg-mcp-lite/server.py:17-24` + `tools/*.py` (they don't matter `mcp`) | **Copy verbatim.** Gives the core/Kordoc surface separation with two discipline lines |
| **`conftest.py` which generates fixtures with the motor itself + `pytest.skip`** | `ffmpeg-mcp-lite/tests/conftest.py:17-60` | **Copy verbatim.** Versioned binary steel, known properties, honest without dependencies |
| **`Literal[...]` on the firm instead of validating in runtime** | `ffmpeg-mcp-lite/tools/compress.py:12-14`, `audio.py:12`, `frames.py:14` | **Copy verbatim.** It turns «error that lists alternatives» into «catalogue that already listed them» |
| **Confined output to a configured + named determinist directory** | `ffmpeg-mcp-lite/config.py:13-21` and `convert.py:35-36` | **Adapt.** The idea is correct; you have to **close the leak** of `merge.py:38-39` / `subtitles.py:72-73` and **add the infining** (`resolve()` + comparison against declared roots) |
| **Recipe of the `ffprobe` to the fields that matter** | `ffmpeg-mcp-lite/tools/info.py:46-88` | **Copy verbatim.** It's the rule 3 (read acquitted) applied to the binary case: from thousands of tokens to hundreds |
| **Metrics of result in response (original/compressed/reduction)** | `ffmpeg-mcp-lite/tools/compress.py:71-81` | **Adapt.** The content is the correct handle; it must be issued **as an object, not as multiline prose** |
| **HEIC detection by magic bytes `ftyp`** | `image-worker-mcp/src/tools/sharp.ts:96-99` | **Copy verbatim.** The file name is written by an agent: you can not trust the extension |
| **Shim `.d.ts` minimum for the WASM subpath of libheif** | `image-worker-mcp/src/libheif-js.d.ts:1-11` | **Adapt** (if FileX uses TS). Copy the technique; **complete** `display()` and not process alone `decodedImages[0]` (`sharp.ts:110`) |
| **Response as a structured object, not prose** | `image-worker-mcp/src/tools/sharp.ts:278-297` (fields `format/width/height/size/savedTo`) | **Adapt.** The fields are the right ones; we must **remove the JSON's base64 text** and add `duration`, `engine`, `path_taken`, `warnings[]` |
| **Return the image to the model as content** | `image-worker-mcp` — **does not exist**: `type:'image'` he doesn't appear in `src/`, and base64 goes as text with prefix `data:` invalid `ImageContent` (`utils.ts:63-65`) | **Dismissing as a precedent.** FileX must write this rule from scratch: `ImageContent` royal, explicit byte cap, and above the cap → asa |
| **Size threshold to decide content vs. asa** | None of the four reposses have it | **There is no precedent.** Confirmed bone |
| **Factory + Strategy pattern for interchangeable backends** | `image-worker-mcp/src/services/types.ts:49-57` + `factory.ts:8-71` | **Just as a reference.** Applicable to FileX engines, but **do not copy the initialization in the builder** (`server.ts:18`): kill the server if there's a backend missing that nobody asked |
| **`describeError`: table `errno` → phrase, MCP-only, without the route** | `kordoc/src/mcp.ts:84-100` | **Copy verbatim.** It's the best piece read in the lane. 6 inputs, ~40 code tokens, and acknowledges that the model needs another text than the person |
| **`ParseWarning` + enum `WarningCode` (17 codes) + `NEEDS_OCR`** | `kordoc/src/types.ts:249-277`, `pdf/parser.ts:257-263`, threshold `pdf/quality.ts:156` | **Copy verbatim.** Solve partial success and "empty success" (reglance) 9) better than nothing measured |
| **Close the loop: the parameter description says what to do with the warning code** | `kordoc/src/mcp.ts:160` («if there's any notice `NEEDS_OCR`, reintroduce with this option») | **Copy verbatim.** Auto-correction in an attempt, zero cost in execution time |
| **`KordocError` as a type marker for the heal** | `kordoc/src/utils.ts:23-28` | **Adapt.** The idea (allowlist by type, not by pattern) is good; **add the fields** `code`, `hint`, `path` instead of putting everything in `message` |
| **`classifyError` by substrings of the message** | `kordoc/src/utils.ts:166-181` | **Download.** Trail by construction: patterns in a language, breaks when rewriting a message, and does not look `err.code` FileX must carry the code **in the exception** |
| **`sanitizeError` binary (verbatim / constant)** | `kordoc/src/utils.ts:34-37` | **Download.** The two ends are bad: filter absolute routes when it is `KordocError` (`mcp.ts:45`) and destroys all information when it is not (`파싱 실패 (pdf): 문서 처리 중 오류…`, without anything actionable) |
| **List valid alternatives in the error message** | `kordoc/src/mcp.ts:52` (permitted extensions) and `video-audio-mcp/server.py:838` (37 effects `xfade`) | **Adapt.** The pattern is the correct one (reglance) 8), but **prefer the enum in the scheme**: if the alternatives fit in `Literal`, the error left |
| **Return the `stderr` engine crude** | `video-audio-mcp/server.py:36`, `:344` (two dumps); `ffmpeg-mcp-lite/convert.py:64`; `image-worker-mcp/sharp.ts:310` | **The four reposses do.** It is unanimous and is unanimously wrong (regulatory) 8) |
| **Error returned as a string `isError:false`** | `video-audio-mcp` — the 27 tools; `markitdown_mcp_server/server.py:40-41` | **Download.** Rule 9. `raise` always, as he does `ffmpeg-mcp-lite` |
| **27 flat tools, one per parameter of FFmpeg** | `video-audio-mcp/server.py` (9 of them 3 lines `_run_ffmpeg_with_fallback:332`) | **Download.** Rule 5. All fit in optional arguments of 3 tools |
| **Tests that verify the duration of the artifact with `ffprobe`** | `video-audio-mcp/tests/test_video_functions.py:488`, `:530`, `:680-700` | **Adapt.** It's the depth of asserting that's missing `ffmpeg-mcp-lite`; combine with your `conftest.py` |
| **Single-mo prompt server, no tools** | `markitdown_mcp_server/server.py:48-53` | **Download.** Not Automable: An Agent Query `tools/list` he sees nothing |
| **Safety notice when bindear outside localhost** | `markitdown` officer, `__main__.py:117-128` | **Copy verbatim** if FileX offers HTTP transport, it's the only thing the officer does and nobody else |
| **`os.system("notify-send …")` when it starts** | `markitdown_mcp_server/__init__.py:8` | **Download.** A stdio server does not run desktop commands when booting |

---

## What changes in the binary case

Against the 16 rules `bench/mcp-ergonomia.md` and the 5 of `analysis/00-mcp-patrones.md`.

### They are confirmed, and more forcefully than in the documentary case

**Rule 1 — the default response is a handle.** In text it was an optimization 2 368×; **in binary is the only physical option**. And the evidence is that the three multimedia reposs came there **without having asked**:
video-audio-mcp returns the route 27 tools, FFmpeg-mcp-lite on 8, image-worker-mcp on your JSON. No one tried to return a MP4 'Cause you can't: `tests/sample.mp4` are 10,5 MB → ~14 M characters base64 → millions of tokens. **In the binary case the rule 1 we don't have to defend her, we have to execute her well** — and none of the three executes it well, because the handle is prose (§A.2) instead of object.

**Rule 2 — asa is a path on disk, not a key in memory.** Confirmed unanimously and without exceptions:
none of the four repos has a cache of handles in memory. In binary the route is also **for another reason**: the artifact already *exists* in disk as a product of the conversion. In docling text you had to choose between cache and file; here there is no choice. Asa is free.

**Rule 5 — few tools.** Confirmed with the cleaner comparison of the lane: 27 tools (≈3 610 estimated tok) versus 8 (≈811 tok) **covering the same domain**, because one groupes by parameter of FFmpeg and the other by intention of the user. And the evidence that the fine stumbling is unnecessary is in the repo itself: nine of the 27 are three lines on the same helper (`server.py:332-348`).

**Rule 6 — score the tools.** Confirmed by total absence: **the four repos have zero annotations**, included kordoc. In binary the argument is *more* strong than in text, because **a binary conversion writes on disk and overwrites without asking**: `resize_image` overwrite in silence (`sharp.ts:254`, without guard, while their own cloud backends do have it) and `ffmpeg -y` it's in the 7
FFmpeg-mcp-lite subprocesses. `destructiveHint` in a tool that returns text is informative; in one that overwrites a user file is the difference between self-approving and not.

**Rule 8 — translate engine errors.** Confirmed unanimously and worse than expected: **the four relay the raw stderr**, and video-audio-mcp arrives at concatenar **two full FFmpeg dumps** in a chain (`server.py:344`) in nine tools. And the lack of actuability has precedent in kordoc, which forwards `npm install` three times (`index.ts:198`, `image-ocr.ts:88`, `rasterize.ts:35`) — the same sin as
docling-mcp. The only good view output in the entire lane is `rasterize.ts:34-36`: **the installation instruction is accompanied by an alternative that the model can now execute**.

**Rule 9 — a failure is a failure.** Confirmed, and rape is more systematic than in text. With markitdown was a pathological case (PDF scanned → empty string). In video-audio-mcp **all the faults, always, come as `isError:false`** with the word "Error" within a sentence; in markitdown_mcp_server the exception injected **where the document would go**, preceded by «Here is the converted document in markdown format»
(`server.py:40-41` + `:78`). The only one who does it right is FFmpeg-mcp-lite, with `raise` (`convert.py:64`).

**Rule 12 — confide the file system.** Three out of four have no confinement of any kind, and `image-worker-mcp` adds a twist that in text did not exist: `upload_image` **read an arbitrary record of the disc and upload it to a bucket** without checking it to be an image (`upload.ts:69-99`, `:129`). Arbitrary reading in text is a leak to context; here is a leak out of the machine.

**Rule 13 — deactivated network by default.** Confirmed: `fetchImageFromUrl` (`utils.ts:94-127`) does `fetch(url)` with the URL that writes the model, **without `AbortController`, without bytes limit and without blocking `localhost` /
`169.254.169.254`**. It is the same SSRF markitdown-mcp, in a tool also without `openWorldHint`.

### We have to kill them

**Rule 3 — next to `convert`, accompanied readings.** In text, "accused reading" meant pieces of the document (structure 2 347 tok, search 556, an item 20). **In binary the document cannot be read by pieces: it must be replaced by projections.** The precedents show which:

- **`ffprobe` filtered** — `info.py:46-88`, the equivalent of thousands of tokens to hundreds
  `get_overview_of_document_anchors`.
- **Photogram removal** — `frames.py:10-92`. A video of 10 minutes read as 10 images. It is the closest a model can be to view the content.
- **Metrics of the operation** — `compress.py:71-81` (original / result / % reduction). It does not exist in text:
  there is no “should it work?” there is “what does it say??».

The rule is reformulated: *next to `convert`, tools for **projection** —`probe` formal structure, `thumbnail`,
`frames`, `waveform`— and the binary never, under any circumstances, is returned as content.* And the
`max_bytes` of the rule 3 change of meaning: in text adds what is returned; **in binary binaries binds what is accepted as input and how long the engine can run.**

**Rule 4 — not duplicate `content` and `structuredContent`.** In text it was a multiplier ×2 at risk 170 942 tokens. **In binary the risk disappears from the side of the output** (no one will duplicate 36 asa tokens), but **reappears aggravated at the entrance**: `image-worker-mcp` accepts `base64Image` as a parameter (`sharp.ts:22-26`, `upload.ts:14-56`), that is **the model can *send* the binary**, and that's the same thing
the rule is reformulated: *the binary does not cross the MCP channel in any direction; neither output nor entry.* Just routes.

**Rule 7 — idempotent cache for hash content.** The principle is maintained, but **calculation changes sign**. In text, the hash of content was cheap compared with conversion. In binary, make a MP4 of 4 GB costs seconds of I/O, and docling keys include the digest of the file. And conversion is no longer deterministic in the same way: FFmpeg with `-preset veryslow` and the same input can produce different bytes
between versions. The rule is nuanced: *key by `(stat: tamaño + mtime + inode) + parámetros + versión del motor`, with the content hash as a file option below a threshold.* The honest precedent is that **none of the four repos has any cache of any kind**: we have to design it from zero.

**Rule 14 — hot engine in a singleton, with inactivity download.** The precedent of docling was a pipeline of models that cost 2 s rebuild. **FFmpeg isn't that**: is an external process by call (`asyncio.create_subprocess_exec` in `convert.py:56`), without condition to keep warm and without VRAM to free.
The rule does not apply to the binary half of the FileX catalog. **Yes, particularly for operations FFmpeg does not support**: OCR, ASR (Whisper), super resolution — there are models on GPU and there you need to keep the singleton.
The mating: *the hot engine regimen is by motor, not by server.*

**Rule 11 — a route format.** It is confirmed but changed shape. In text the incompatibility was of
**sche outline** (`file://` in binary the four reposses accept undisputed system routes and incompatibility moves to **who names the output**: video-audio-mcp e image-worker-mcp require the model to invent it; FFmpeg-mcp-lite the derivation of the input and the confine; and two of its eight tools support both things. **One agent who learns a server is still failing with the other**, just that
now in the output parameter. Added rule for FileX: *the `output_path` is optional; if missing, it is derived deterministically within the output root, and the answer always says which was used.*

### They do not apply, or are new

**Not applicable: the tension «small document → the asa loses».** In text I was measured and honest: 32 tokens of asa compared with 56 content, and the handle has fixed cost. **In binary that tension does not exist**, because there is no small enough video size to return it compense: the base floor64 of any MP4 usable is already three orders of magnitude above the handle. **The only grey area of the binary lane is the
image**, and there is a real border to calculate — and **nobody's calculated it**: `image-worker-mcp` has no size limit in the entire repo (§C.3).

**Not applicable: the inflated catalog rule as a main problem.** In text, the 5 280 docling catalog tokens competed with a conversion of 36. In binary the catalog still imports (3 610 estimates versus
811) **but it stops being the dominant cost**, because the dominant cost becomes **time**: none of the four repos has timeout, none of them has progress, and `Context` it matters without using (`server.py:2`). An agent doesn't get out of context by converting video: **it stays hung**. It's a way of failing that the documentary lane had no and that none of the 16 rules cover.

**New rules that only exist in the binary case:**

**B1. All conversion must declare a timeout and report progress.** *Evidence:* zero timeouts in the four
reposses (`grep timeout|wait_for|max_|limit` on `ffmpeg-mcp-lite/src/` → 0 results); `Context` of FastMCP
imported and never used in `video-audio-mcp/server.py:2`; `fetch()` without `AbortController` in
`image-worker-mcp/src/utils.ts:94-127`. A recodification H.265 can last hours and **the agent has no way of knowing if the server is working or dead**. At a minimum: timeout configurable with actionable error (“exceed N s; restate with `preset=veryfast` or `scale` minor”) and `ctx.report_progress()` on the `-progress` of FFmpeg.

**B2. The binary handle must carry the verifiable properties of the artifact.** *Evidence:* in text, “converted” and “converted well” were almost the same. In binary not: a MP4 of 0 bytes, a MP4 without audio track and a MP4 correct are the three "exitos" indistinguishable with the contract of A and B. Only `compress.py:71-81` look at the result. FileX's handle should carry, measured **of the produced file**, no of the parameters ordered:
`{ruta, bytes, formato_real, duración, resolución, códecs, warnings[]}`. It's the only way the agent can chain the next step without calling `probe`.

**B3. A channel of notices coded for partial success.** *Evidence:* the `WarningCode` of kordoc (`types.ts:249-277`, 17 codes) solves in documentary what is in binary **more frequent**: a conversion that lost the subtitle track, a container that does not support the codec and forced silent recodification (`_run_ffmpeg_with_fallback` **does exactly that** and communicates it only by changing the word "primary"
«fallback» in a sentence, `server.py:336`/`:340`), a HEIC that only read the first image of the burst (`sharp.ts:110`). Without warning codes, the model does not distinguish a clean conversion from a degraded.

**B4. The image is the only case where the content can come back — and you have to put an explicit roof on it.**
*Evidence:* there is no precedent. `image-worker-mcp` is the only candidate and **no emit `ImageContent`** (`grep type:'image'` → 0 in `src/`), returns base64 as plain text with a prefix `data:` that makes him invalid to the field `data` of MCP (`utils.ts:63-65`), and **has no size limit in the entire repo**.
FileX must: issue `ImageContent` really, with a cap in bytes in `constants` (not in the model criterion, like the boolean `outputImage` of `sharp.ts:50`), and above the cap return the handle with dimensions and offer a `thumbnail` explicit 800×600 JPEG q80 rounds 60 KB → ~80 KB base64 → tens of thousands of tokens: **even the “good” case is expensive**, so the roof must be low and the default must be the
asa.
