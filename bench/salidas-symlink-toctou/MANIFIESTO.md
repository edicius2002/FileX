# MANIFIESTO — bench/salidas-symlink-toctou

Outputs of `bench/symlink-toctou.md` (worker12, round 21, lane `cpu/symlink-toctou`).
It's all text (scripts + JSON results), so it's versioned integer (`CLAUDE.md` §6).

| File | sha256 (16) | Size | Description |
|---|---|---|---|
| `c5_toctou.py` | `53bb666f09eb64ec` | 12 231 B | Arnés: symlink-TOCTOU race against the reference server `servers/filesystem` + controls |
| `c5_filex.py` | `7215296fc3813146` | 7 524 B | Arnés: the same race against the real primitive of FileX (`Confinamiento.resolver`) |
| `c5_toctou.json` | `5620f69e2343775d` | 2 338 B | Results of the batch 12 s of the reference server |
| `c5_filex.json` | `63a801eceed83035` | 1 826 B | Results of the batch 12 s of FileX primitive |

## How it reproduces (INSIDE WSL2 — pitfall 77: call by route, not `bash`)

Requirement: the built reference server (he was already, `Aug 20`):
`repos/mcp-refs/servers/src/filesystem/dist/index.js` (`node v24`, `node_modules` present).
If you miss: `cd repos/mcp-refs/servers/src/filesystem && npm install && npm run build`.

```sh
# from Windows, entering WSL explicitly:
wsl.exe -e sh -c 'cd /tmp && C5_DUR=12 timeout -k 5 300 python3 \
  /mnt/d/Work/research/FileX/.claude/worktrees/<worktree>/bench/salidas-symlink-toctou/c5_toctou.py'
wsl.exe -e sh -c 'cd /tmp && C5_DUR=12 timeout -k 5 300 python3 \
  /mnt/d/Work/research/FileX/.claude/worktrees/<worktree>/bench/salidas-symlink-toctou/c5_filex.py'
```

## Warning about the sha256 of the `.json`

**The exact number of wins depends on timing and is NOT reproducible to byte** (`CLAUDE.md` §3: absolute figures of different tandas are not comparable; relative INSIDE of a batch, yes). The sha256 of the two `.json` is the one of the commiteada batch, not a guarantee of reproducibility. What is reproduced is the **sign**: the vulnerable pattern wins (>0 %) and the pattern sure wins 0 %, in each batch. I measure twice each harness (2 s and 12 s).

## File system

`/tmp` in this WSL2 is **tmpfs** (no ext4), declared in each JSON (`fs_tmp`). For this vector it is enough that `rename`/`unlink` about directories and symlinks do not have mandatory blockage, which tmpfs fulfills just like ext4 (pitfall 41: performance is not extrapolated, but the semantics of "no mandatory blocking" is the same class). `/mnt/d` is `v9fs`.
