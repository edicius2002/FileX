# MinerU — `opendatalab/MinerU`

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/analysis/MinerU.md)

78k stars · **Apache-2.0 with additional terms** · Python · 71.6k lines · 15 CUDA files

**Verdict: the license is harmless; the weight of the project is the real drawback.**

Convert PDF and complex ophthalm to Markdown and JSON for flow with agents. Excellent in difficult documents: two-stage scientific articles, formulas, analytic tables.

### License: risk discarded after reading
GitHub API reports `NOASSERTION`, that in the plan was marked as a risk to verify. `LICENSE.md` clears it **Apache-2.0 plus additional terms**:

1. **Compulsory business license only above 100 millions of active monthly or 20 millions of dollars of monthly income.** Irrelevant in practice.
2. **Mandatory allocation** if you offer an online service based on MinerU.
3. Automatic termination of the license if it is not compliant 1 or 2.

In practice it is **usable without problem**, with the only obligation to quote MinerU if FileX came to offer as an online service.

### The real drawback
71.6k lines and a stack of heavy models. Faced with Docling (MIT, modular, with `docling-serve` already ready) or Marker (Apache-2.0, 16.5k lines), MinerU provides marginal quality in exchange for a considerable deployment complexity.

**Recommendation:** do not include it in the first version. Book it as a top-quality engine, active on demand, if Docling and Marker are short in scientific documents.
