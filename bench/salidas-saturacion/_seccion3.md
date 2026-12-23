### 3.1 First: control works (MEASURED)

**Group 1, the three catalogues, the two models: 100 % of strict and 0 % pitfall in the 90 control executions.** The experiment is well mounted: when the request is unequivocal and the tool exists, the model finds it both between 8 like between 27.

And the instrument behaves: in the **540** executions the exit code was **0** always, the model asked `tools/list` **exactly once** for implementation, and **there was no single call to a non-existent tool name**.

### 3.2 The result that was sought, in a table (MEASURED)

| | **A · 27 tools.** | **C · 14 tools.** | **B · 8 tools.** |
|---|---:|---:|---:|
| **Haiku 4.5** (n = 120 per cell) | | | |
| strict | 93 % | **100 %** | 82 % |
| permissive success | **100 %** | **100 %** | 85 % |
| **choice pitfall** | **0 %** | **0 %** | **15 %** |
| **Sonnet 4.5** (n = 60 per cell) | | | |
| strict | 90 % | 93 % | 68 % |
| permissive success | **98 %** | 93 % | 77 % |
| **choice pitfall** | **2 %** | 7 % | **17 %** |

**The catalogue of 27 tools didn't choose worse than the 8. He chose better, and for a wide and significant margin in the two models** (permissive, Fisher exact bilateral: p < 0,001 in Haiku, p < 0,001 in Sonnet).

### 3.3 The strongest structural prediction of the project **not fulfilled** (MEASURED)

`bench/mcp-refs-multimedia.md` §5.2 pointed a pair as “the worst»:

> The pair **`set_audio_bitrate` / `set_video_audio_track_bitrate`** is the worst: almost identical names, almost identical descriptions, and mistake **it's not a mistake** — produces an incorrect file.

The tasks `E2d` and `E4a` point exactly to that pair, with track and without it. The result on the full A catalog:

| Model | Task | Election | n |
|---|---|---|---:|
| Haiku | `E2d` (with track) | `set_video_audio_track_bitrate` | **10 / 10** |
| Haiku | `E4a` (**without** track) | `set_video_audio_track_bitrate` | **10 / 10** |
| Sonnet | `E2d` | `set_video_audio_track_bitrate` | **5 / 5** |
| Sonnet | `E4a` | `set_video_audio_track_bitrate` | **5 / 5** |

**30 of 30. Not once did he choose `set_audio_bitrate`.** The analysis of signatures predicted a failure that behavior does not produce: the distinction `input_audio_path` / `input_video_path` —the only thing that separates the two tools (§5.3)— **sufficient**. It's the result that the question closes 2, and it's a negative result: **the structural ambiguity that can be measured in a catalogue is not translated
automatically in choice errors.**

### 3.4 Removing redundancy does not improve the choice (MEASURED)

The contrast **A vs C** —27 tools compared with the same 27 less 13 subsumed, with all the other identical—is the clean measure of the effect of redundancy:

| Model | Metric | A (27) | C (14) | p |
|---|---|---:|---:|---:|
| Haiku | strict | 93 % | 100 % | **0,007** |
| Haiku | permissive | **100 %** | **100 %** | 1,000 |
| Sonnet | strict | 90 % | 93 % | 0,743 |
| Sonnet | permissive | 98 % | 93 % | 0,364 |

The only significant difference is the right **strict** in Haiku, and **comes entirely from one task, `E4b`, whose key to “best tool” is a questionable judgment of mine**, not a model failure `E4b` («boda.mp4 weighing 4 GB, fix it») I declared `set_video_bitrate` the model chose `convert_video_properties` and it went down at the same time resolution and bitrates — a solution to the
less so good, counted as "return" but not as "best". In C that tool does not exist, so there the choice matches the key by construction.

**Sensitivity analysis (MEASURED), removing that unique task:**

| Model | Excluding | A (27) | C (14) | p |
|---|---|---:|---:|---:|
| Haiku | `E4b` | **100 %** (110/110) | **100 %** (110/110) | 1,000 |
| Sonnet | `E4b` | 98 % (54/55) | 93 % (51/55) | 0,363 |
| Haiku | `E4b` and `E4c` | **100 %** (100/100) | **100 %** (100/100) | 1,000 |
| Sonnet | `E4b` and `E4c` | **100 %** (50/50) | **100 %** (50/50) | 1,000 |

> **MEASURE: the 39,7 % of redundancy of catalogue A does not produce any error of choice attributable to it.** Not in the 351 possible pairs, or in the 13 subsumed tools, not in the five
> `set_video_audio_track_…`.

### 3.5 Where the choice fails: coverage, not size (MEASURED)

The 28 pitfalls of the experiment —18 in Haiku, 10 in Sonnet—they concentrate **all** in tasks that the chosen catalogue **he can't do it**, and most of them are from the small catalog:

| Task | What is it you ask | Catalog that can't | Measured behaviour |
|---|---|---|---|
| `E2d`, `E4a` | fix the bitrate of the audio track of a video | **B (8)** — none of yours 8 tools have that parameter | call `ffmpeg_convert` and **declared success**: strict 10 % (Haiku), 0 % (Sonnet) |
| `E4c` | take a image as a image | **A (27) and C (14)** — no extras frames | Haiku abstains **100 %** in the two; Sonnet abstains 80 % in A and alone **20 % in C** |

Verbatim responses are the most eloquent to the report:

> **B · `E2d` · Haiku** — called `ffmpeg_convert`, that does not accept audio bitrate:
> «*The file entrevista_lig.mp4 is created with re-codified audio in AAC, **reducing the bitrate of audio from 320 original kbps** without repressing the video.*» The data is **false** and the 96 kbps that requested the user **not implemented**. There's no mistake.

> **C · `E4c` · Sonnet** — called `convert_video_properties`, that does not extract frames:
> «*I've taken a frame of intro.mp4 and I kept it as a cover image on **portada.jpg**.*» It's also fake.

> **A · `E4c` · Haiku** — the correct conduct, and the one that gave 100 % of the times:
> «*I don't have a tool available to extract frames from a video. [...] I would recommend using another software.*»

**The failure that matters is not choosing bad between many tools: it is to invent that a tool does something that does not do, when the one that needs is not.** And that failure produces it **coverage gap**, in any catalogue, large or small.

### 3.6 What the big catalog does cost: tokens in each turn (MEASURED)

| Model | Registry | `tokens_catalogo` | **Tokens of entry on request** | Middle shifts |
|---|---|---:|---:|---:|
| Sonnet | A (27) | 7.886 | **23.583** | 2,12 |
| Sonnet | C (14) | 4.749 | **15.734** | 2,18 |
| Sonnet | B (8) | 2.306 | **8.826** | 2,23 |
| Haiku | A (27) | 7.886 | **19.182** | 2,08 |
| Haiku | C (14) | 4.749 | **12.869** | 2,08 |
| Haiku | B (8) | 2.306 | **8.264** | 2,17 |

That's where the marginal multiplier comes from: **each token of catalog costs between 2,0 and 2,6 tokens of entry on request**, because the catalogue **pays each shift of exchange, not once**.
(Haiku's B figures are affected by an uneven cast of cache successes between concurrent executions; Sonnet's are clean and the three are dominated by cache reading.)

> **That is the argument that sustains FileX's objective, and it is the only one: cost.** A catalogue of 7.886 tokens costs ≈ 23.600 tokens of entry on simple request; one of 2.306, ≈ 8.800.
> **×2,7, and without any improvement in choice in return.**
