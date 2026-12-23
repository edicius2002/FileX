# `bench/salidas-bitrate/` — (a) N4)

Outputs of `bench/bitrate-y-lock.md`: N24 (video bitrate rule), N25 (GPU lock around the encoded) and N22 (`.pdb`).

**There's no single binary here.** The 88 video files of the campaign (≈400 MB) lived in a disposable directory of `%TEMP%` and they were wiped out when they finished (`CLAUDE.md` §6). The three samples of `.pdb` live **in base64 inside `muestras_pdb.py`**, to rebuild and self-check.

**The GPU was not used.** No order here encodes on the card and no one takes the machine lock: `medir_lock.py` aim `GPU_LOCK` to a file of its own, and `calibrar_bitrate.py` NVENC veta preloading `gpu._CACHE`.

---

## How it reproduces everything

With the restored LFS corpus (`git lfs checkout`; `corpus/imagen/tipico.png` # And yet # 42 855 B) and from the root of the repository. `$W` is a disposable directory **empty**, outside the repository.

```sh
W=$TEMP/n4-trabajo && mkdir -p "$W"

# 1. The mechanism: Does the probe publish the bitrate of a video track?  (§2.1)
python bench/salidas-bitrate/dbg_sonda.py "$W"

# 2. The 84 calibration cells.  ~35 min, solo CPU.                  (§2.2)
python bench/salidas-bitrate/calibrar_bitrate.py "$W"
python bench/salidas-bitrate/calibrar_bitrate.py "$W" --solo=2pistas

# 3. Tables of plateau and solepe.                                  (§2.4-2.5)
python bench/salidas-bitrate/analizar_bitrate.py

# 4. The entire contract on the 84, before and after.                  (§2.6)
python bench/salidas-bitrate/verificar_v10.py --antes "$W"
python bench/salidas-bitrate/verificar_v10.py "$W"

# 5. The 53 of the gold standard, before and after.                            (§2.7)
python bench/salidas-bitrate/regresion_53_n4.py --antes
python bench/salidas-bitrate/regresion_53_n4.py
python bench/salidas-bitrate/regresion_53_n4.py --diff

# 6. The cost of the lock and the guard.      (§3.1)
python bench/salidas-bitrate/medir_lock.py "$W"

# 7. The three samples of .pdb, reconstructed and tested.            (§4.2)
python bench/salidas-bitrate/muestras_pdb.py "$W"

rm -rf "$W"
```

### Samples of `.pdb`, produced from zero

He needs the container `filex-c13` (ConvertX + `qpdf` + `tesseract`), that brings
`magick`, `gm` and `ebook-convert`. `--init` is compulsory: without it, `timeout` remains of PID 1 and `docker run` returns `rc=125` and zero bytes (pitfall 71).

```sh
docker run --rm --init --name n4-pdb --entrypoint timeout filex-c13 -k 5 900 sh -c '
  cd /tmp && mkdir -p w && cd w &&
  magick -size 64x48 gradient:red-blue s.png &&
  magick s.png im.pdb &&
  gm convert s.png gm.pdb &&
  printf "Titulo\n\nParrafo de prueba.\n" > s.txt &&
  ebook-convert s.txt cal_doc.pdb >/dev/null 2>&1 &&
  ebook-convert s.txt cal_ereader.pdb -f ereader >/dev/null 2>&1;
  for f in im.pdb gm.pdb cal_doc.pdb cal_ereader.pdb; do
    echo "@@$f"; base64 -w0 $f; echo; done' > b64.txt

# and the fixture dictionary is OVER, it doesn't type (§4.4)
python bench/salidas-bitrate/gen_muestras_pdb.py b64.txt
```

---

## Versioned results (all text)

| file | contents | of which section |
|---|---|---|
| `calibracion.json` | 84 cells: `trivial`+`tipico` legitimate, `2pistas` in white (unelected, registered) and 12 pathological | §2.2 |
| `calibracion_2pistas.json` | the 24 legitimate `2pistas` against `.mp4` and its 4 pathological | §2.2 |
| `v10_antes.json` / `v10_despues.json` | the entire contract on the 84, with `HEAD` and with the tree | §2.6 |
| `regresion_antes.json` / `regresion_despues.json` | the 53 of the gold standard, contract and fidelity | §2.7 |
| `medicion_lock_tanda1.json` | the batch **contaminated** for my own campaign, it's published to make the difference | §3.1 |
| `medicion_lock.json` | the clean batch (defying) ×1,018). **It's the one that compares to H2** | §3.1 |

## Scripts

`dbg_sonda.py` · `calibrar_bitrate.py` · `analizar_bitrate.py` ·
`verificar_v10.py` · `regresion_53_n4.py` · `medir_lock.py` ·
`muestras_pdb.py` · `gen_muestras_pdb.py`

`regresion_53_n4.py` is **copy** of `bench/salidas-contrato-v/regresion_53.py` (agent V) with two changes declared in your header: type in this directory and remove the changes 53 outputs to your absolute route, because **in a worktree there are no** (§1.1). The original is read and not touched.
