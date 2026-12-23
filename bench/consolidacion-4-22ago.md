# 22 August · Fourth review and outstanding reports

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/consolidacion-4-22ago.md)

**Date:** 22 August 2026
**Input:** `bench/mcp-cabos-2.md` (M1) and `bench/firmas-contrato.md` (F1)
**Scope:** solo consolidation documentary. **Nothing new has been measured.**

---

## 0. Why this document exists

D3 consolidated **ten** reports 21 as he did, **M1 and F1 they were still measuring** —detected it in the tree and excluded them from their commit, correctly: they had no report explaining them—.
They closed up after that. **Your two reports entered the commit `dcd4057` with his evidence, but without consolidating.** This closes it.

**And there's a reason not to leave it on hold: one of the two breaks the cost premise of the milestone 4.**

---

## 1. Design changes

### 1.1 The cost of the MCP catalog: the ×2,0–2,6 per turn **not the real deployment**

`saturacion-herramientas.md` §3.6 measured, with 540 executions, that a catalogue is paid **×2,0–2,6 in each shift**, and on that rested the budget **≤1.200 tokens** of `RESULTADOS-MCP.md` §4.

**He measured himself with `--tools ""`. That is eager execution. FileX uses a different approach.**

| Status | Internal tools | Registry | **Total inbound (tok)** |
|---|---|---|---:|
| `pmin_pesado_deftools` | **yes** (real session) | heavy | **26.941** |
| `pmin_ligero_deftools` | **yes** (real session) | light | **26.941** |
| `pmin_pesado_notools` | no (`--tools ""`) | heavy | 11.188 |
| `pmin_ligero_notools` | no (`--tools ""`) | light | 7.890 |

Mismos 6 names, same schemes, ~3.300 tokens of difference in descriptions. **26.941 = 26.941.** The body of the catalog does not reach the context, and the model literally says it: *«I only see the names of the deferred tools, not their descriptions»*.

> **What we do not have to conclude**, and that's why it's written together: **(1)** the **names** injected in each shift — the ≤1.200 tokens survive **like names hygiene**, not as multiplier;
> **(2)** is behavioral **a version** (2.1.238) and the **total** of the session tools:
> with `--tools ""` and few return the anxious regime, with 40 the catalogue **truncated**;
> **(3)** a catalog too much skeleton keeps producing **15–17 % of silent failures**. The difference abarates the large catalog; **no** rehabilitates cut the coverage `convert`.

**Taken to:** `RESULTADOS-MCP.md` §4 (re-acquisition box), `PLAN-ORQUESTADOR.md` §4.4 (the vineyard ×2,0–2,6 tachada and replaced), `CLAUDE.md` §5, `bench/saturacion-herramientas.md` §3.6 (notice at the beginning of the section, so that no one can quote it out of its condition).

### 1.2 Point 1 of the contract does not apply to the 23,6 % of the formats — **and there they don't apply either 2 nor the 3**

The vocabulary of signatures passes from **24 names and 26 extensions to 147 and 338**, plus a third table
**112 declared extensions without marking**. Point 1 up from the **12,4 % to the 54,2 %** of destinations, with **0 false positives** on the 53 of the gold standard.

> **But the conclusion is the opposite to which it was sought: it cannot be verified 500 signatures because they don't EXIST 500 FIRMAS.** De 381 formats with veredicto, **90 (23,6 %) they don't have a marker**. And where there's no header there's no point 2 and 3, **because the three feed on the same**. For that third category, **point 4, point 5 and G6**.

Hence the coverage passes from booleano to **four states**: `evaluado` / `familia` / `no_aplica` /
`sin_vocabulario`. **Before `1_firma` I was worth it `True` in the 100 % of files while evaluating the 12,4 %** — a contract that approves what you haven't looked at is worse than one that doesn't look.

**Taken to:** `PLAN-ORQUESTADOR.md` §4.2 (new subsection) and §5 (two rules), `CLAUDE.md` §5,
`bench/aristas-nominales.md` §11.3 (the phrase of the «500 signatures”, nuanced on their site).

### 1.3 G6: the emblematic failure of the project is caught by a rule that knows nothing about destiny

`magick corpus/imagen/tipico.png -auto-orient salida.group4` → **rc=0 and a PNG 313 bytes**. It's not the fault 1 of `HUECOS.md` —a PNG delivered with another extension and state "Done"— produced by a frontline engine, **22 times at the same session**.

| | Vocabulary **old** | Vocabulary **new, by signature** | With **G6** |
|---|---:|---:|---:|
| Detected 22 | **0** | **0** | **22** |

**The middle column is the one that teaches something: expanding vocabulary does NOT catch this case.** To catch `.group4` by signature we should know what signature to expect, and `.group4` are raw CCITT data:
**has no**. The others 21 they're not even file formats.

> **G6 — the output has the SAME signature that the entrance and it was not that which was requested.** Costs **0** (the two signatures are already calculated **`aviso`**: is calibrated over **one single motor**.

**And the consequence of the catalogue, which is where it really fixes: those 22 edges are nominal and must be erased from the stated coverage, not verify them better.**

**Taken to:** `HUECOS.md` §1 (box after the fault table), `PLAN-ORQUESTADOR.md` §4.2 and §5,
`CLAUDE.md` §5, `ESTADO-Y-REPARTO.md` (C14 closed, **C27** open to get her up `fallo`).

### 1.4 `inspect` is exempt from R8 **and** of R18, number

- **R8** protects an external motor that will **read** content. `inspect` lee headers **in process**: he doesn't turn the route to anyone.
- **R18** abarata the fifth point for operations **write**. `inspect` **he doesn't write**: there is no census to be made.

| | Cost |
|---|---:|
| `inspect` in process | ~~0,04–0,06 ms~~ → **0,21–0,59 ms** (corrected, see below) |
| Staging that R8 I'd put him in | **1,7 ms (1 MB) — 166 ms (256 MB)** |

~~De 30× more than 3.000× the operation~~ → **of 2,0× to 284×, in exchange for zero security.**

> **Correction of the same day (`bench/hito4-mcp.md` §6.4).** The «0,04–0,06 "that I consolidated here they were **open + read 64 KiB header**, not a `inspect` — which also classifies the format and runs through the boxes of an ISOBMFF `inspect` real cost **0,21–0,59 ms**: the number was **×4–10 optimistic**. **The exemption is maintained equally; its number is not.** And the lesson is consolidation, not measurement: I accepted a number without asking what exactly the harness had measured.

And the cross-referencing == `ffprobe` it's not a machine constant but a tan:

> **`cruce_MB ≈ ffprobe_ms × copia_MBps / 1000`.** With `ffprobe` ≈ 57 ms: **~70 MB** with the disk (1,2 GB/s) and **~95 MB** ample (1,6 GB/s). El **1,32×** that he measured `cabo5` was the quick end of that same formula, not another measure.

**Taken to:** `RESULTADOS-MCP.md` §10 (rows R8 and R18), `PLAN-ORQUESTADOR.md` §4.4, `CLAUDE.md` §5.

---

## 2. What is CLOSED without changing the design

| What | Previous State | Now |
|---|---|---|
| **The deadlock `video-audio-mcp`** | «reproduced in 6, the 20 other PENDING» | **26/26 zero exceptions.** 18 direct; 3 which responded they did so in <105 ms **with the untouched trash** —early failures by harness entries—and corrected the cause also hang |
| **`resources` and `prompts`** | «zero readings, not requested» | **The customer YES lists them; the model does not see them.** Declaring them is cost without return |
| **`notifications/roots/list_changed`** | PENDING | **Capacity MEASURED:** `roots.listChanged: true`. Can be cachear per session. *Actual*, PENDING acotado |
| **The `.html` classified as CSV** | «material for C14» | **CLOSED:** `xml`, `html`, `svg`, `postscript` and `rtf` have their own signature and category |

And a nuance that should not lose: **`_run_ffmpeg_with_fallback` convert the deadlock into error only when FFmpeg fails BEFORE you get to the muxer.** As soon as the format is valid and the graph writes, the deadlock reappears. It does not change the conclusion; it delimits where the wrapper masks.

---

## 3. A new measurement bias, and **it's not noise**

The project methodology carries two witnesses: one of the drifters and one of the level. **None of us would have seen this.**

> With two markdown seeds that started by a **title**, **42 Pandoc formats seemed to have a marker**. With a third one starting with **prosa**, **none of them have.**

The marker was not of the format: it was of the seed. **When you measure a property of FORMATO, the entrance varies; if not, you are measuring your entrance.**

**Taken to:** `CLAUDE.md` §3, together with the two witnesses.

---

## 4. Exceptions that are declared instead of being resolved

1. **`analysis/00-matriz-formatos.md` says 896/503; re-extraction with the same parser da 895/502.** The difference of one in each column **it's not located**. No conclusion changes — the percentages match the tenth — but it is left written.
2. **The ~15.700 tokens difference between `deftools` and `notools`** are the internal tools of Claude Code, not the probe catalog. The valid comparison is **inside** each row.
3. **The race of symlinks in Linux (C5a) it's still blocked.** The harness is ready; the VM of WSL2 falls with `0x8007274c` low containment. **It is not a negative result: it is an unmade measurement.**

---

## 5. What this job leaves you OPEN

Five new entries in `ESTADO-Y-REPARTO.md` §3.C, all of them F1:

| # | What |
|---|---|
| **C27** | Up **G6** of `aviso` to `fallo`. Today calibrated on 22 cases **one single motor**; you have to check that no mark `png` → `apng` nor `mkv` → `mka` |
| **C28** | The **86 undetermined destinations** of the Census of Signatures. Mismo corpus FATE **C16** |
| **C29** | Take the level of **`familia`** to the verdict (today `G5` it's informative) |
| **C30** | Repeat the wide test of false positives **inside the container** (covers 385 local destinations, not the 162 of the container) |
| **C31** | `_datos` read the file **whole** in memory (156 MB to count commas), and two collisions declared untrue positive today: `.pcd` → `mpegaudio` and **TGA/CUR** share `00 00 02 00` |

And of M1, one: **observe a real emission of `list_changed`**, that in headless can not.

---

## 6. How to verify this document

```bash
git show dcd4057 --stat | tail -3          # el commit que trajo los dos informes
git diff dcd4057 -- CLAUDE.md HUECOS.md PLAN-ORQUESTADOR.md RESULTADOS-MCP.md
grep -n "RE-ACOTADO" RESULTADOS-MCP.md bench/saturacion-herramientas.md
grep -n "G6" PLAN-ORQUESTADOR.md CLAUDE.md HUECOS.md
```

**Nothing here is a self-measure.** Every number comes out of `bench/mcp-cabos-2.md` or of
`bench/firmas-contrato.md`, and the two mandatory sentences of each report remain on their site, without rewriting.
