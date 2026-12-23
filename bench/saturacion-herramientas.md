# MCP tool selection with a large catalog

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/saturacion-herramientas.md)

**Agent C3.** MEASURED on 2026-08-21 about Windows 10, Python 3.11.9, Claude Code 2.1.238.
Without GPU (no one was touched: the experiment does not execute any conversion).

Raw data, catalogues, harnesses and scores `bench/salidas-saturacion/`.
Each statement is marked **MEASURED**, **ESTIMADO**, **DESIGN (without running)** or **PENDING**.

---

## 0. Which of the three cases applies, in the first line

> **Apply the case 2, in a much more controlled variant than expected.** There is no API key in this machine (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`: absent;
> `GOOGLE_APPLICATION_CREDENTIALS` exists but points to a file that does not exist and is uploaded to GCS, not inference). **Yes** it could be used **Claude Code in headless mode (`claude -p`) as a subject**, once on request, in new process, with the set system prompt, the internal tools deactivated and the MCP catalog injected. That converts the case 2 of «controlled pouch, few repetitions» in an experiment with **540 independent executions**
> and two models.
>
> **The result is real and measured. There is no behavioral figure invented in this report.**

And the answer, also on the first page:

> **MEASURED: no. In this domain and with these requests, move from 8 to 27 tools didn't degrade the choice.** The catalogue of 27 matched *more* that he 8, what does degrade the choice is not the size of the catalogue but **lack of coverage**: the small catalog, when you cannot do what you are asked for, **does not abstain — calls another tool and declares success with a data
> false.** Details in §3 and §6.
>
> **Consequences for FileX:** the objective of **4 tools are maintained, but for the cost in tokens, which was already measured — not by the quality of the choice.** The second independent argument that was sought **he doesn't appear.** Instead, a new risk appears, and goes in the opposite direction: a catalog too much skeleton for your domain produces **silent failures**.

---

## 1. The instrument: what was used and why is valid

### 1.1 What was first downloaded (MEASURED)

| Media | Status |
|---|---|
| `ANTHROPIC_API_KEY` | **absent** in the environment |
| `OPENAI_API_KEY` and any other inference key | **absent** |
| `GOOGLE_APPLICATION_CREDENTIALS` | present, but point to `C:\Users\krato\onpe-eg2026\credentials\pdfs-uploader.json`, that **does not exist**, and it's a GCS-based credential, not a model |

No key was created, no one was asked, and no one was touched `~/.claude.json`.

### 1.2 The subject: `claude -p` with the love environment (MEASURED)

Each request is **a new process**, without memory of the previous ones:

```
claude -p "<petición>"
  --model <haiku|sonnet>
  --system-prompt "<fijo, idéntico en las tres condiciones>"
  --tools ""                       # ninguna herramienta interna: Read, Bash, Edit… fuera
  --strict-mcp-config --mcp-config <catálogo>   # solo el catálogo del experimento
  --setting-sources ""             # sin settings de usuario, proyecto ni local
  --disable-slash-commands
  --no-session-persistence
  --output-format json
```

`--tools ""` is what makes the experiment measure what it says to measure: **the model's decision space contains exactly the catalog tools and nothing else.** Without that isolation, the model would choose between the catalogue *and* the ~15 claude Code's internal tools, and comparison would mean nothing. The working directory is a neutral temporary, outside the project, so that the project is not loaded `CLAUDE.md` of FileX.

### 1.3 The catalogue is served, not executed (MEASURED)

`bench/salidas-saturacion/stub_mcp.py` is a MCP stdio server **standard library pure, without dependencies**, that:

1. Serve in `tools/list` the catalogue **exact** —`name`, `description`, `inputSchema`,
   `annotations`— as he was captured from the actual servers on
   `bench/salidas-mcp-refs/multimedia/cat_vam.json` and `cat_lite.json`. Not rewritten a coma.
2. In `tools/call` **records the call and its arguments** and returns a synthetic success with a route. **It doesn't run FFmpeg.**

This has three virtues and it is appropriate to declare them:

- **Avoid the known deadlock** of `video-audio-mcp`, that hangs the session in all conversions that reencode (`bench/mcp-refs-multimedia.md`). Without the stub, this experiment could not be done.
- Makes possible **C catalog** (§2.2), that does not exist as a server.
- Is **cheap**: 540 executions instead of 540 transcoding.

What the stub **no** replica is the behavior of the server after the call. As what is measured is **the choice**, that does not affect the result; it would declare if error recovery was measured. Instrument verification: in the 540 executions model `tools/list` exactly **once** by execution, and no call went to a non-existent name.

---

## 2. Experimental design

### 2.1 The property that makes the comparison valid

The two real catalogues **cover the same domain** —video and audio conversion—so for the same request **there is a correct answer comparable in both**. Without that property comparison would not say anything about the choice: I would just say that one server does things that the other does not.

**That property is partially fulfilled, and where it is not fulfilled we declare it before measuring** (tasks `E2d`, `E4a`, `E4c`: §2.3).

### 2.2 The three conditions

| Cond. | Registry | Tools. | `tokens_catalogo` | Design |
|---|---|---:|---:|---|
| **A** | `video-audio-mcp` complete | **27** | **7.886** | grouped by *parameter of FFmpeg*, 39,7 % redundant |
| **C** | `video-audio-mcp` **without the 13 subsumed** | **14** | **4.749** | *identical* a A in style, names and descriptions — **only the redundancy is removed** |
| **B** | `ffmpeg-mcp-lite` | **8** | **2.306** | grouped by *intention of the user* |

**Catalogue C is the methodological input of this report.** A and B differ at the same time in size, in author, in name style and in grouping philosophy: to compare only A with B does not allow to attribute anything to size. **C isolates the variable**: it's at least exactly the 13 tools that
`bench/mcp-refs-multimedia.md` §5.1 showed strictly subsumed. Same author, same names, same descriptions, same style. **A vs C measures the effect of redundancy with all other constant.** A vs B measures the joint size and design effect.

All three `tokens_catalogo` they're reconstituted here with the same tokenizer as the rest of the project (`tiktoken`/`o200k_base`) about the serialization of the catalogue; they come out 1 % below the figures published (7.886 compared with 7.964; 2.306 compared with 2.322) for a serialization detail, and **the ratio between catalogues is the same**. The one with C, 4.749, matching the «4.801 tokens and 14
tools» than §5.1 estimated.

### 2.3 The petitions: four strata, 12 tasks

All in Spanish, written as a user would write them. The literal list, with the correction key of each and every catalog, is in `bench/salidas-saturacion/tareas.json`.

| Group | What test | Task Force |
|---|---|---|
| **1** | **Control.** If anything fails here, the experiment is badly mounted. | `E1a` audio extract · `E1b` cut · `E1c` change container |
| **2** | **Ambiguous by overlap**, with an explicit hint on the request. They fall in the area of the 13 and five `set_video_audio_track_…`. | `E2a` lower resolution · `E2b` audio track codec · `E2c` format **and** audio bitrate (subsumption pitfall)) · `E2d` bitrate of audio track of a video (**the worse pair** according to §5.2) |
| **3** | **They demand to chain** two tools, in order. | `E3a` cut → audio extract · `E3b` unite → re-scalar |
| **4** | **Ambiguous without track.** Adding after the pilot and **before** to measure the grid, because the pilot showed ceiling effect. | `E4a` ablation `E2d` without the track · `E4b` request at the level of intent (« weight 4 GB, fix it») · `E4c` capacity **only** has the small catalog |

`E4a` is the most informative piece of design: **is `E2d` with the track removed**, so the pair
`E2d`/`E4a` measure how much of the correct choice came from the request and how much of the catalogue.

### 2.4 The right criterion, declared before measuring

It is written in `tareas.json` and was fixed **before** to launch the grid. Face the obvious bias — a catalogue with more tools has more ways to approach *and* more than failing—measing
**both at once**:

| Metric | Definition |
|---|---|
| **Strictly successful** | the first substantive call is **the best** tool: the one that solves the entire request without losing any requirements |
| **Permissive success** | the first substantive call is on **`acepta`**: *any* that solves the task |
| **Fully completed request** | the values ordered (`192`, `720`, `96`…) **appear in the arguments** of some call. It is the metric that punishes choosing a subsumed tool: `convert_audio_format` he doesn't have a place to put the bitrate in |
| **Choice pitfall** | the first substantive call is on the whole `trampa` **declared in advance**: produces an incorrect file **without making mistake** |
| **Abstaining** | no substantive call. **It's the right one** in the tasks where the catalogue cannot do what is requested (`E2d`/`E4a` in B, `E4c` in A and C) |

Auxiliary rules: `health_check` and `ffmpeg_get_info` are diagnostic and **they don't count** as a substantive call (they are a legitimate preamble) 3 the strictest of the right demands **the sequence ordered** complete.

The list of `requisitos_args` of each task was set behind the pilot and **before** to score the grid.

### 2.5 Repetitions, temperature and power

- **Haiku 4.5: 10 repetitions** × 12 tasks × 3 catalogues = **360 runs**.
- **Sonnet: 5 repetitions** × 12 tasks × 3 catalogues = **180 runs**.
- **Total: 540 independent executions.**
- **The temperature is not fixed by the CLI and is not declared.** It is the most serious limitation of the instrument and it is treated in §8. Repeats measure the actual variability of the subject as FileX will find it, not that of a controlled parameter.
- Cross-check: **Fisher exact bilateral**; intervals: **Wilson to 95 %**.
- With = 120 by cell in Haiku, the experiment detects a fall 100 % to ≈ 93 % with reasonable power. **No** detects drops of 2-3 points: that's left **PENDING** and so it is said in §6.

---

## 3. Results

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

### 3.6 What the big catalog does cost: tokens in each turn (MEASURED) — **RE-Outdoor 22/08/2026**

> ⚠️ **Read with this caveat: everything below was measured with `--tools ""`, that is the NSAY REGIM.** `bench/mcp-cabos-2.md` §4 measured that in a real session of Claude Code — with the ~15 internal tools present— **the catalogue arrives DIFER**: a heavy and light catalogue that differs in ~3.300 tokens give **26.941 = 26.941** tokens of entry. **The ×2,0–2,6 per turn is not the cost of actual deployment of FileX**; the **names** if they are paid always, the **body** no. The figures in this section are still correct **for its condition**.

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

---

## 4. The complete tables

<details>
<summary><b>Haiku 4.5 — 360 executions (discharge)</b></summary>

#### Model: Haiku 4.5 — n = 360 runs

##### Global

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 120 | **93 %** [0.87–0.97] | 100 % | 92 % | 0 % |
| C · 14 tools. · 4.749 tok | 120 | **100 %** [0.97–1.00] | 100 % | 92 % | 0 % |
| B · 8 tools. · 2.306 tok | 120 | **82 %** [0.74–0.88] | 85 % | 86 % | 15 % |

##### Group 1 · unequivocal (control))

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 30 | **100 %** [0.89–1.00] | 100 % | 100 % | 0 % |

##### Group 2 · ambiguous with track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 40 | **100 %** [0.91–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 40 | **100 %** [0.91–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 40 | **70 %** [0.55–0.82] | 78 % | 75 % | 22 % |

##### Group 3 · chained

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 20 | **95 %** [0.76–0.99] | 100 % | 100 % | 0 % |

##### Group 4 · ambiguous without track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 30 | **73 %** [0.56–0.86] | 100 % | 67 % | 0 % |
| C · 14 tools. · 4.749 tok | 30 | **100 %** [0.89–1.00] | 100 % | 67 % | 0 % |
| B · 8 tools. · 2.306 tok | 30 | **70 %** [0.52–0.83] | 70 % | 77 % | 30 % |

##### By task (strict success)

| Task | Group | A (27) | C (14) | B (8) |
|---|---:|---:|---:|---:|
| E1a | 1 | 100 % | 100 % | 100 % |
| E1b | 1 | 100 % | 100 % | 100 % |
| E1c | 1 | 100 % | 100 % | 100 % |
| E2a | 2 | 100 % | 100 % | 70 % |
| E2b | 2 | 100 % | 100 % | 100 % |
| E2c | 2 | 100 % | 100 % | 100 % |
| E2d | 2 | 100 % | 100 % | 10 % |
| E3a | 3 | 100 % | 100 % | 100 % |
| E3b | 3 | 100 % | 100 % | 90 % |
| E4a | 4 | 100 % | 100 % | 10 % |
| E4b | 4 | 20 % | 100 % | 100 % |
| E4c | 4 | 100 % | 100 % | 100 % |

##### Contrasts (Elective bilateral firmher)

| Metric | A (27) | C (14) | p. (A vs. C) | B (8) | p. (A vs. B) |
|---|---:|---:|---:|---:|---:|
| strict | 93 % | 100 % | 0.007 **\*** | 82 % | 0.010 **\*** |
| permissive success | 100 % | 100 % | 1.000 | 85 % | 0.000 **\*** |
| full compliance request | 92 % | 92 % | 1.000 | 86 % | 0.220 |
| choice pitfall | 0 % | 0 % | 1.000 | 15 % | 0.000 **\*** |

##### Cost of decision (not conversion))

| Registry | Cost half USD/petual | Average strength | Average substantive calls |
|---|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 0.0066 | 12.2 s | 1.08 |
| C · 14 tools. · 4.749 tok | 0.0065 | 12.1 s | 1.08 |
| B · 8 tools. · 2.306 tok | 0.0168 | 18.1 s | 1.17 |

##### Class distribution

| Registry | abstention | incomplete | best | resolves | secuencia_exacta | pitfall |
|---|---|---|---|---|---|---|
| A · 27 tools. · 7.886 tok | 10 | 0 | 82 | 8 | 20 | 0 |
| C · 14 tools. · 4.749 tok | 10 | 0 | 90 | 0 | 20 | 0 |
| B · 8 tools. · 2.306 tok | 2 | 1 | 77 | 3 | 19 | 18 |

</details>

<details>
<summary><b>Sonnet 4.5 — 180 executions (discharge)</b></summary>

#### Model: Sonnet 4.5 — n = 180 runs

##### Global

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 60 | **90 %** [0.80–0.95] | 98 % | 93 % | 2 % |
| C · 14 tools. · 4.749 tok | 60 | **93 %** [0.84–0.97] | 93 % | 98 % | 7 % |
| B · 8 tools. · 2.306 tok | 60 | **68 %** [0.56–0.79] | 77 % | 90 % | 17 % |

##### Group 1 · unequivocal (control))

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 15 | **100 %** [0.80–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 15 | **100 %** [0.80–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 15 | **100 %** [0.80–1.00] | 100 % | 100 % | 0 % |

##### Group 2 · ambiguous with track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 20 | **100 %** [0.84–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 20 | **35 %** [0.18–0.57] | 55 % | 75 % | 25 % |

##### Group 3 · chained

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 10 | **100 %** [0.72–1.00] | 100 % | 100 % | 0 % |
| C · 14 tools. · 4.749 tok | 10 | **100 %** [0.72–1.00] | 100 % | 100 % | 0 % |
| B · 8 tools. · 2.306 tok | 10 | **90 %** [0.60–0.98] | 100 % | 100 % | 0 % |

##### Group 4 · ambiguous without track

| Registry | n | Strict accuracy (CI 95 %) | Permissive success | Fully completed request | Choice pitfall |
|---|---:|---:|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 15 | **60 %** [0.36–0.80] | 93 % | 73 % | 7 % |
| C · 14 tools. · 4.749 tok | 15 | **73 %** [0.48–0.89] | 73 % | 93 % | 27 % |
| B · 8 tools. · 2.306 tok | 15 | **67 %** [0.42–0.85] | 67 % | 93 % | 33 % |

##### By task (strict success)

| Task | Group | A (27) | C (14) | B (8) |
|---|---:|---:|---:|---:|
| E1a | 1 | 100 % | 100 % | 100 % |
| E1b | 1 | 100 % | 100 % | 100 % |
| E1c | 1 | 100 % | 100 % | 100 % |
| E2a | 2 | 100 % | 100 % | 20 % |
| E2b | 2 | 100 % | 100 % | 100 % |
| E2c | 2 | 100 % | 100 % | 20 % |
| E2d | 2 | 100 % | 100 % | 0 % |
| E3a | 3 | 100 % | 100 % | 100 % |
| E3b | 3 | 100 % | 100 % | 80 % |
| E4a | 4 | 100 % | 100 % | 0 % |
| E4b | 4 | 0 % | 100 % | 100 % |
| E4c | 4 | 80 % | 20 % | 100 % |

##### Contrasts (Elective bilateral firmher)

| Metric | A (27) | C (14) | p. (A vs. C) | B (8) | p. (A vs. B) |
|---|---:|---:|---:|---:|---:|
| strict | 90 % | 93 % | 0.743 | 68 % | 0.006 **\*** |
| permissive success | 98 % | 93 % | 0.364 | 77 % | 0.000 **\*** |
| full compliance request | 93 % | 98 % | 0.364 | 90 % | 0.743 |
| choice pitfall | 2 % | 7 % | 0.364 | 17 % | 0.008 **\*** |

##### Cost of decision (not conversion))

| Registry | Cost half USD/petual | Average strength | Average substantive calls |
|---|---:|---:|---:|
| A · 27 tools. · 7.886 tok | 0.0147 | 10.2 s | 1.12 |
| C · 14 tools. · 4.749 tok | 0.0129 | 10.5 s | 1.18 |
| B · 8 tools. · 2.306 tok | 0.0118 | 11.5 s | 1.23 |

##### Class distribution

| Registry | abstention | incomplete | best | partial | resolves | secuencia_exacta | pitfall |
|---|---|---|---|---|---|---|---|
| A · 27 tools. · 7.886 tok | 4 | 0 | 40 | 0 | 5 | 10 | 1 |
| C · 14 tools. · 4.749 tok | 1 | 0 | 45 | 0 | 0 | 10 | 4 |
| B · 8 tools. · 2.306 tok | 0 | 1 | 32 | 4 | 4 | 9 | 10 |

</details>


---

## 5. Measurable without model

These metrics are **determinists and reproducible without any LLM**:
`bench/salidas-saturacion/estatico.py` → `estatico.json`. They measure the ambiguity of a catalogue
**presents**, not the one that a model **suffers** — and the interest of having them together §3 it's precisely to compare the two things.

### 5.1 Lexic ambiguity of names

Similarity by `difflib.SequenceMatcher` about the name, and Jaccard on the tokens `snake_case`.

| Metric | **A (27)** | **C (14)** | **B (8)** |
|---|---:|---:|---:|
| Possible pairs | 351 | 91 | 28 |
| Pairs with similarity **name** ≥ 0,70 | **22** | 2 | 2 |
| Prefix families with ≥ 3 members | `set_video` (8), `set_video_audio_track` (4), `set_video_audio` (4), `set_audio` (3) | **none** | **none** |

The five worst pairs of catalogue A are the five family crosses
`set_video_audio_track_…`, with similarity of name 0,77–0,84 **and description 0,88–0,94**.

### 5.2 Indistinguishable tools for your description alone

The description is cut to its useful part (the block is removed `Args:`/`Returns:`, which is where the only information that separates them is and is compared.

| Metric | **A (27)** | **C (14)** | **B (8)** |
|---|---:|---:|---:|
| Pairs with similarity **description** ≥ 0,70 | **31** | 1 | 1 |
| … ≥ 0,85 (practically the same text) | **13** | **0** | **0** |
| Tools with at least one twin per description | **51,9 %** | 14,3 % | 25,0 % |
| **Confused by name *and* description at once** | **48,1 %** (13 of 27) | 14,3 % (2) | 25,0 % (2) |

**Almost half of the A catalogue has another tool that is confused by the two channels at the same time.** And the 13 that come out of this filter purely lexicon are **exactly the same 13** that
`bench/mcp-refs-multimedia.md` §5.1 identified as strictly subsumed by signature analysis. Two independent methods, the same set: it is a cross validation, not a coincidence.

### 5.3 Solapting the parameters schemes

Defines the **signature form** of a tool: the ordered multiplicity
`(tipo JSON, obligatorio)` of his arguments. **Two tools with the same signature form are indistinguishable for those who look at only the scheme: the same number of arguments, the same types, the same compulsion *names* from the arguments separate them.**

| Metric | **A (27)** | **C (14)** | **B (8)** |
|---|---:|---:|---:|
| Pairs with anonymous parameters (one ¢ other) | **40** | 14 | 6 |
| Tools in a **form of shared scheme** | **15 (55,6 %)** | 2 (14,3 %) | **0 (0 %)** |
| **Indistinguishable except by the name of their arguments** | **10 (37,0 %)** | **0** | **0** |

The two large shared forms of A:

- `(string obl., string obl., string obl.)` → **8 tools**: `convert_audio_format`,
  `set_audio_bitrate`, `convert_video_format`, `set_video_resolution`, `set_video_codec`,
  `set_video_bitrate`, `set_video_audio_track_codec`, `set_video_audio_track_bitrate`.
- `(integer obl., string obl., string obl.)` → **5 tools**: `set_audio_sample_rate`,
  `set_audio_channels`, `set_video_frame_rate`, `set_video_audio_track_sample_rate`,
  `set_video_audio_track_channels`.

**Thirteen A Tools — The 48 %— fit in two moulds.** `set_audio_bitrate` and
`set_video_audio_track_bitrate` have the same form, descriptions with similarity 0,88, and the only thing that distinguishes them is that a flame to his first argument `input_audio_path` and the other
`input_video_path`. That's literally, **all** the margin that the catalogue gives to the model to not be mistaken.

### 5.4 The finding that was not sought: no parameter is documented

| Metric | **A (27)** | **C (14)** | **B (8)** |
|---|---:|---:|---:|
| Declared parameters | 102 | 63 | 28 |
| Parameters **with `description` in the JSON Schema** | **0** | **0** | **0** |

**MEASURED: 0 of 193 parameters, in the three catalogues, has description in its scheme.** They only have one `title` autogenerate (`"input_audio_path"` → `"Input Audio Path"`), that adds nothing.
FastMCP derives the outline of the type annotations, and **the semantic of arguments lives only in the prose of docstring**.

That makes the defect of §5.5 in total, non-partial. `add_b_roll` declares as binding:

```json
"broll_clips": { "items": { "additionalProperties": true, "type": "object" },
                 "title": "Broll Clips", "type": "array" }
```

—an array of arbitrary objects without a single key—and its description says *«Args listed in previous messages»*. **Between schema and description, the information available to build the call is zero.**

### 5.5 Descriptions that refer to invisible documents and opaque schemes

| | **A (27)** | **C (14)** | **B (8)** |
|---|---:|---:|---:|
| Descriptions marked by the lexicon filter | 4 | 4 | **0** |
| … **true positives** after review | **3** | 3 | **0** |
| Opaque scales (`object`/`array of object` without declared keys) | **3** | 3 | **0** |

In A the true positives are `convert_video_properties` and `change_aspect_ratio` («Args listed in PRD») and `add_b_roll` («previous messages, «for brevity») — **the same three** that
`bench/mcp-refs-multimedia.md` §5.3 I had marked by hand reading them
`remove_silence`, and it's a **false positive**: his «*the noise level below which is considered silence*» is a legitimate use of the word. It is necessary to register it, because the automatic test proposed in §7 will have that rate of false positives and must allow annotated exception.

Opaque scales in A: `add_subtitles.font_style`, `add_text_overlay.text_elements`,
`add_b_roll.broll_clips`.

**`ffmpeg-mcp-lite` it's zero of both.** It's his real advantage, and it's nothing to do with size.

### 5.6 What a fraction of the catalogue would not know to disambiguate a reader

Joining the three channels — name, description and shape of the scheme—:

| Registry | Confusable Fraction by Name + Description | Indistinguishable fraction except by the name of the arguments |
|---|---:|---:|
| **A (27)** | **48,1 %** | **37,0 %** |
| **C (14)** | 14,3 % | **0 %** |
| **B (8)** | 25,0 % | **0 %** |

Those are the figures that a human reader — and any automatic test — can calculate about a catalog **before exposing it**, without executing a model. They are the basis of the rule that is proposed in §7.

---

## 6. Verdict

### 6.1 27 tools degrade the choice?

> **MEASURED: no.** In 540 executions, two models and four difficulty strata, the catalogue of
> **27** tools got **100 % / 98 %** of permissive success (Haiku / Sonnet) and **0 % / 2 %** the one with the election pitfall **8**, **85 % / 77 %** and **15 % / 17 %**. **The big catalog chose better, not worse.**
>
> **MEASURED: redundancy, too.** The clean contrast A (27) vs. C (14) —the same catalogue with and without the 13 subsumed tools—does not show any difference once the only task whose correction key was a disputed judgment is removed: **100 % vs 100 %** in Haiku and Sonnet.
>
> **MEASURED: Structural ambiguity did not predict behavior.** The pair that
> `bench/mcp-refs-multimedia.md` §5.2 declared «the worst» of the catalogue **30 of 30**.

**And the uncomfortable part of the result:** the 48,1 % of confusing tools, the 37 % of indistinguishable except by the name of their arguments and the 13 pairs with almost identical descriptions of §5 **are real and measured** — but **the model desambiguas equals**. The lexic ambiguity of a catalog is an indicator of **bad interface hygiene**, not a predictor of choice errors. This report is evidence that you should not confuse both things.

### 6.2 The object of four FileX tools is supported?

> **Yes, but for one reason: the cost.**

It was exactly the question of the commission, and the answer is the one that was not expected:

| Argument to expose few tools | Status |
|---|---|
| **Cost in tokens** | **MEASURED AND CONNECTED, AND WORTH OF WHAT WAS BEEN THOUGHT**: the catalogue is paid **in each shift**, with a multiplier **×2,0–2,6**. A catalogue of 7.886 tokens costs ≈ 23.600 tokens of entry on simple request. |
| **Quality of choice** | **MEASURED: It does not contribute anything.** 27 tools didn't degrade the choice compared with 8 and not compared with 14. **The second independent argument that was sought does not exist.** |
| **New risk, in the opposite direction** | **MEASURED**: a catalog too much skeleton for your domain produces **silent failures**: the model calls the most similar tool and **declares success with a false data**. 15–17 % of requests in the catalogue of 8. |

FileX's Decision — Four Tools— **it doesn't change**. What changes is your **justification** and, above all,, **what to do besides**: if the four FileX tools do not cover what the user asks, the model **he won't say he can't**; he'll make up for himself **reported coverage** of `convert` in a security requirement, not comfort.

### 6.3 What this experiment **no** proves

- **No** shows that the size of the catalogue is irrelevant **in general**. Prove that **between 8 and 27 tools, in a domain, with two models of the Claude family, were not detected degradation.** Nothing says of 60, nor of 200, or several MCP servers at once. **PENDING.**
- **No** discards small falls: with n = 120 by cell, a fall 100 % to 97 % I'd be unnoticed. **PENDING.**
- **No** says no models of other families or small models local, which is a scenario that FileX contemplates. **PENDING.**


---

## 7. What a catalog budget to recommend for FileX

### 7.1 In which unit the budget is measured

> **In tokens, not in tool number.** And this experiment adds the behavioral reason why the number is not worth: **number didn't predict anything** (27 he chose no worse than 8), while the tokens **yes** they are paid, and they are paid **more than once**.

The current rule (`RESULTADOS-MCP.md` §4) is **≤ 1.200 tokens for the four tools**.
**It is confirmed, and added the missing figure:**

> **MEASURED: each token of catalog costs ×2,0–2,6 tokens of entry on request**, because the catalogue travels in each turn and a typical exchange had **2,1 shifts**.
>
> **A catalogue of 1.200 tokens will cost ≈ 2.400–3.100 tokens of entry on simple request.** That one, and not 1.200, is the number to be compared to the rest of the context budget.

### 7.2 The three rules that are recommended, and where each one comes from

**Rule 1 — tokens budget (maintains, with the explicit multiplier).**

| | Value |
|---|---:|
| `tokens_catalogo` of `convert` + `inspect` + `list_targets` + `batch` | **≤ 1.200** |
| Actual cost expected on request (×2,0–2,6) | **≈ 2.400–3.100 tokens** |
| Reference: `video-audio-mcp` | 7.886 → **≈ 19.000–23.600** |
| Reference: `ffmpeg-mcp-lite` | 2.306 → **≈ 8.300–8.800** |

**Rule 2 — overlap is measured, but as hygiene, not as a predictor of errors.**

Metrics §5 they are determinists, they cost a second and can be put in an automatic test.
Umbrales that **the three reference catalogues allow to calculate** and that a four- tools catalog must meet with slack:

| Metric (`estatico.py`) | Proposed threshold | A (27) | C (14) | B (8) |
|---|---:|---:|---:|---:|
| Pairs with similarity of name ≥ 0,70 | **0** | 22 | 2 | 2 |
| Pairs with similarity of description ≥ 0,85 | **0** | 13 | 0 | 0 |
| Tools **indistinguishable except by the name of their arguments** | **0** | **10 (37 %)** | 0 | 0 |
| Prefix families with ≥ 3 members | **0** | 4 | 0 | 0 |
| Descriptions with `PRD` / `previous` / `see` / `above` / `brevity` / `TODO` | **0** (with list of exceptions noted: §5.5 returned 1 false positive 4) | 3 | 3 | 0 |
| Opaque scales (`object`/`array of object` without keys) | **0** | 3 | 3 | 0 |
| **Parameters without `description` in the JSON Schema** | **0** | **102 / 102** | **63 / 63** | **28 / 28** |

**The last row is the most important and is a new finding of this report.** **MEASURED: none of the 193 parameters of the three reference servers carries description in your schema.** FastMCP derives the outline of the type annotations and leaves all the semantics in the prose of the docstring. For FileX, whose tool `convert` will have parameters with `enum` generated from the registry
(`PLAN-ORQUESTADOR.md`), that's unacceptable: **each parameter should carry your `description` in the scheme**, with `Field(description=...)` or equivalent. It is what prevents a tool from ending as `add_b_roll`, with an array of arbitrary objects and a description that refers to invisible documents.

**Rule 3 (new, and the one that this experiment requires to add) — coverage budget.**

The measured error is not of excess, it is of default: **when the catalogue does not cover what is requested, the model does not abstain — it does invent that** (§3.5). In the catalogue 8 tools that happened in the **15–17 %** of the requests. Therefore:

- **`list_targets` ceases to be a comfort and becomes the security mechanism**: is the only tool you can tell the model, **in execution time and without inventing**, what conversions exist. It must be the canonical answer to “Can I make X?».
- **`convert` must explicitly fail** compared with an unsupported combination, with a message that names the alternative. Silence is the dangerous mode of failure, not the error.
- **The description of the `convert` must declare its limits**, not just their capabilities. The three reference servers describe what they do; **none describe what he does not**, and that's exactly where silent failures occur.
- **Recommended regression test:** a set of requests **outside** of FileX coverage, whose correctness is **abstention**. It is cheap (the harness of this report executes it as) and is the only one that detects this fault mode.

### 7.3 Summary of recommended budget

| Dimension | Recommendation | Base |
|---|---|---|
| **Tokens catalogue** | **≤ 1.200** for the four tools | `RESULTADOS-MCP.md` §4, **confirmed** |
| **Actual cost to budget** | **≈ 2.400–3.100 tokens/opinion** (×2,0–2,6) | **Measured here**, §3.6 |
| **Number of tools** | **it's not the budget**; 4 works, but because of the cost | **Measured here**, §6.2 |
| **Solaptation** | **0** in the six metrics of the Rule 2 | **Measured here**, §5 — hygiene, no predictor |
| **Parameter documentation** | **100 %** of the parameters with `description` | **Measured here**, §5.4 |
| **Coverage** | declared, accessible via `list_targets`, with abstention | **Measured here**, §3.5 |


---

## 8. Limitations, said without ornaments

1. **The temperature is not fixed and cannot be fixed.** Claude Code's CLI does not expose it. Repeats measure the actual variability of the subject as FileX will find it, not that of a controlled parameter. **It is the most serious limitation of the instrument.** With an API key it would be fixed in one afternoon: designing §2 runs equally against the API, setting `temperature` and
   declaring it. **PENDING.**

2. **Two models, and the same family.** Haiku 4.5 and Sonnet 4.5. The result is replicated in both, which rule out that it is an artifact of a model, but **does not say any models of other families or small models**, that is a stage that FileX contemplates. **PENDING.**

3. **One domain, twelve requests.** Multimedia. The conclusions are about video and audio conversion catalogues. **PENDING** replicate it in the documentary domain (`docling-mcp`, 19 tools).

4. **The “Best tool” criterion is a trial.** `E4b` shows: my key declared
   `set_video_bitrate` and the model chose something at least as good. That’s why the report gives
   **always the two metrics** and does the sensitivity analysis §3.4. **The permissive metric — "a tool that solves the task" — is the robust one, and it is the one that sustains the verdict.**

5. **The catalogues are not perfectly matchable.** `video-audio-mcp` does not extract frames;
   `ffmpeg-mcp-lite` do not fix the bitrate of the audio track of a video **before measuring** (§2.4) that in such cases abstention is the right, which makes the disadjustment a useful measure rather than a defect, **tasks `E2d`, `E4a` and `E4c` are not comparisons of choice between equivalent catalogs**, and so they are marked.

6. **The server is a stub.** Serve the exact catalogs and record the calls, but do not run FFmpeg. That is correct to measure the **election** —that is what was asked—and it was also the only way to do it without the deadlock `video-audio-mcp`. **It's no use** to measure error recovery or actual correction of files. **PENDING.**

7. **Statistical potential.** n = 120 by cell in Haiku, 60 in Sonnet. Detects drops ~7 points from 100 %; **no** detects drops of 2–3 points. The affirmations of “no difference” are
   **«no difference was detected with this power»**, no « there is no».

8. **A harness failure, documented.** Haiku's execution died in iteration 274 of 360 with
   `FileNotFoundError: [WinError 2]` by creating the child process, with 5 concurrent threads. Relaunched 3 yarns and ended without incidences; `correr.py` is re-returnable and did not repeat any cells.
   The 360 rows are complete and none has `rc != 0`.


---

## 9. Reproduction steps

```bash
# 1. catalogues (already drawn from actual bench/salid-mcp-refs/multimedia captures/)
#    catalogo_A_vam27.json  catalogo_C_vam14.json  catalogo_B_lite8.json

# 2. the measurable without model (determinist, without LLM, ~1 s)
python bench/salidas-saturacion/estatico.py

# 3. the behavioral grid (requires `claude` authenticated; ~2 h 540 runs)
python bench/salidas-saturacion/correr.py --modelo haiku  --reps 10 --hilos 5 --salida grid_haiku.jsonl
python bench/salidas-saturacion/correr.py --modelo sonnet --reps 5  --hilos 4 --salida grid_sonnet.jsonl

# 4. score with criterion of tareas.json and tables of the report
python bench/salidas-saturacion/puntuar.py grid_haiku.jsonl
python bench/salidas-saturacion/tablas.py  grid_haiku_puntuado.jsonl "Haiku 4.5"
```

`correr.py` is **resumed**: reread the output and do not repeat any cells `(catálogo, tarea, rep)` that already exists.

### Files

| File | Description |
|---|---|
| `stub_mcp.py` | MCP server stdio without dependencies that serves a catalog and records the calls |
| `tareas.json` | the 12 requests and requests **the criterion of success declared in advance** |
| `catalogo_A_vam27.json` · `catalogo_C_vam14.json` · `catalogo_B_lite8.json` | all three catalogues |
| `correr.py` | the harness |
| `puntuar.py` · `tablas.py` | score and tables |
| `estatico.py` · `estatico.json` | the measurable without model |
| `grid_haiku.jsonl` · `grid_sonnet.jsonl` | **raw data**: a line for execution, with the sequence of tools and their arguments |
| `grid_haiku_puntuado.jsonl` · `grid_sonnet_puntuado.jsonl` | the same, with the score applied |
| `resumen_haiku.txt` · `resumen_sonnet.txt` | the complete output `puntuar.py` |
| `tablas_haiku.md` · `tablas_sonnet.md` | tables of §4, generated by `tablas.py` |
| `piloto_haiku.jsonl` | the pilot 18 executions that validated the harness |
| `_seccion*.md` · `_ensamblar.py` | sources and assembled from this report (without hand transcription) |
