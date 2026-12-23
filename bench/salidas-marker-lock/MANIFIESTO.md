# Outputs of `bench/marker-con-lock.md` — B3 with the GPU lock taken

Lane `gpu/`, round 14, worker1. Rama `gpu/marker-con-lock`.

**All of this directory is text** (scripts, JSON and logs), which is what `CLAUDE.md` §6 send it up. **There's no binary**: I try 1 he didn't produce `.md` output — that’s their result— and disposable ones are deleted alone after each round is finished.

---

## How each file is reproduced

### Common requirements

- Interpreter: **`D:\Work\research\FileX\.venv-marker\Scripts\python.exe`** (Windows, 3.11.9).
  The venv is **protected** (`CLAUDE.md` §1): these scripts only EXECUTAN already installed and install nothing. `filex` it matters for `sys.path`, it doesn't install on the venv.
- Input: `corpus/pdf/tipico_texto.pdf`, **3 219 B** after `git lfs checkout` (pitfall 34; the harness checks the **size**, not existence — pitfall 107).
- `PYTHONIOENCODING=utf-8` if the console is cp1252.
- **Each batch takes the GPU lock** with `filex.gpu.Lock.tomar()`/`soltar()`.

| File | `sha256` | Bytes | Correct order that reproduces it |
|---|---|---|---|
| `medir_marker_lock.py` | `93adb1dc90e48f5a4e052fd1e5f2f774c9a02a76416e016981b21ad9d1a3abde` | 21018 | source (self-copying of `bench/salidas-suelo-n32/medir_marker.py`, `CLAUDE.md` §1) |
| `sonda_vllm.py` | `19c6b75a693ee0fdb19fd029ccacd452ece2b07d4715766aab8ca0eedff1d33a` | 7833 | source |
| `medir_lock.py` | `367d18f4dd7bfd68216f97c9601f352dfcc46af015d325b4d44fa730794f1edf` | 2635 | source |
| `hacer_manifiesto.py` | `e429332e5e397eb35122ba8dd50979f2f3dc7802df5e532e7ad6c98b9911f322` | 994 | source (generates the column `sha256` of this table) |
| `resultado_i1.json` | `a89a9dcd88f39ce26ae7b28b644293e48430acf5527b5d980f4ab0a39d07988a` | 12995 | `python bench/salidas-marker-lock/medir_marker_lock.py --etiqueta i1 --tope 1500 --espera-lock 300` |
| `log_i1.txt` | `115ed62d37156f75433b74357185296791167f45ab2b8e0b196f2e8ee7d97a5e` | 1344 | (he writes it the same order above) |
| `resultado_sonda_vllm.json` | `9dc1ff02657865248bc338c2fdf208c4c0905638b8595f7c3871e74a2147c6b2` | 6129 | `python bench/salidas-marker-lock/sonda_vllm.py` |
| `log_contenedor_sonda.txt` | `31e379a71d1e7c2a4cc29abbbec7e34898bc3f54debfe21275d1e9d8a312095c` | 20282 | (it writes the same order: it is `docker logs -f` continuous engraving) |
| `resultado_lock.json` | `910ea5bdda2c54d318a7cb4c397c30eb2893a981325600dd8f89d35e891e1af5` | 417 | `GPU_LOCK=%TEMP%/filex-gpu-CONTROL-w1.lock python bench/salidas-marker-lock/medir_lock.py` |

---

## Reproduction warnings

1. **The `sha256` of the `.json` and the `.txt` They are NOT stable between executions.** They've been wearing time marks, PID, container names `epoch`, VRAM ports and series. The hashes identify **here** outputs, not a expected result
   **verdict**: `rc=1`, without `.md`, `ExitCode=1` of the container and the `RuntimeError` of the driver.

2. **`resultado_i1.json` it's late 643,87 in production**, and most of it is
   `SURYA_INFERENCE_STARTUP_TIMEOUT=600` waiting for the `/health` of a container **that he already died**. It's not a harness hangup.

3. **`log_contenedor_sonda.txt` only exists because the probe throws the container `--rm`.** With the original order of surya (`--rm`) the container is erased when they die and their logs are lost — it happens to the own `surya` (`spawn.py:141-151` returns `No such container`) and it happened to me before I wrote the probe.

4. **The probe leaves the container without `--rm`, so he's got a good time.** It does it on her
   `finally` with `docker rm -f` (never `docker kill`: on a container `Created` fault — pitfall 37), and check later `docker ps -a` if the probe died in half execution, a container would remain `filex-b3-sonda-<epoch>` that you have to erase with
   `docker rm -f`.

5. **`medir_lock.py` uses `GPU_LOCK` to sign up for a CONTROL file.** Without that variable I would take and release the real lock 18 sometimes in a row, disturbing who is measuring.

6. **None of these orders reproduce the `.md` of `marker`**, because there was no one. If someone gets it — updating the driver, or with an image `cu12x` in `VLLM_DOCKER_IMAGE`—, the quality comparison gives the list `ESPERADO` and the CER evaluator that are already inside
   `medir_marker_lock.py`, inherited without touching `bench/salidas-suelo-n32/medir_marker.py`.
