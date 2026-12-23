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
