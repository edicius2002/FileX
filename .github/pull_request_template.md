## Scope

<!-- Link the issue or inventory entries. State the user-visible result and any finding that changes an earlier conclusion. -->

## Verification

<!-- Record measurements separately from engine certification. Include the exact reproduction commands and sample sizes. -->

| Test context | Details |
| --- | --- |
| Interpreter, version, and platform | |
| Engines, Docker, optional packages, and corpus | |
| Skipped tests and reasons | |
| Concurrent load and GPU lock status | |

<!-- Include pass, skip, and failure counts, elapsed time, and any unverified conversions. -->

## Checklist

- [ ] `python -X utf8 ci/integridad.py` passes.
- [ ] Research claims are labeled **MEASURED** or **PENDING**.
- [ ] New reports are registered in section 1 of `ESTADO-Y-REPARTO.md`.
- [ ] Changed inventory rows agree with the expected count in section 3.
- [ ] Changes respect the resource boundaries in [CONTRIBUTING.md](https://github.com/edicius2002/FileX/blob/main/CONTRIBUTING.md).
- [ ] Large regenerable outputs are excluded. Their manifests include reproduction commands.
- [ ] New pitfalls are appended with stable numbering and updated references.

## Open questions and limitations

<!-- Identify unverified cases, known regressions, and any commit references that would break after a squash merge. -->
