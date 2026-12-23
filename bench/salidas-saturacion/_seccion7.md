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
