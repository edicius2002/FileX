# Version-controlled Git hooks

Run this once in each trusted clone.

```sh
git config core.hooksPath .githooks
git config core.hooksPath
```

The second command should print `.githooks`. The scripts travel with the repository.
Git stores the hooks path in the local configuration, so each clone requires setup.

| Hook | Action |
| --- | --- |
| `pre-push` | Runs Git LFS and then `ci/integridad.py`. |
| `post-checkout`, `post-commit`, `post-merge` | Delegate to Git LFS. |

## Why the hooks delegate to Git LFS

Setting `core.hooksPath` replaces Git's default hooks directory. The hooks installed
by `git lfs install` there stop running. The tracked scripts explicitly invoke
Git LFS to preserve object transfer and checkout behavior.

## Why integrity runs before a push

The repository-wide check covers inventory totals, commit references, manifests,
and binary evidence. It took about 15 seconds in the original measurement.
Running it once per push keeps local commits fast and detects errors before a CI
runner starts. On 2 September 2026 the check caught an incorrect inventory count
and a `bench/salidas-*` directory without a manifest.

## Troubleshooting

- If `git-lfs` is missing from `PATH`, the hooks exit with code 2 and print a message.
- If Python is missing, `pre-push` reports the condition and exits with code 0.
  GitHub Actions still runs the integrity check.
- An intentional `git push --no-verify` skips the local hook, including its LFS step.
