# Sequential PNG to WebP batches

Each invocation of `filex lote` reuses one FileX instance for every input.
The CLI uses the same sequential batch worker as the service, including
mandatory output verification. Each engine invocation can still launch a
separate child process.

```sh
mkdir results results-list
python -X utf8 -m filex --raiz . lote webp results a.png b.png --json
# For large batches, use one path per line in a UTF-8 file.
python -X utf8 -m filex --raiz . lote webp results-list - --json < paths.txt
```

Use a separate, existing output directory for each batch. FileX rejects
duplicate target names and existing destinations at startup. This check
cannot prevent another writer from creating a file during conversion.
A mixed-format batch probes the full engine registry. A single input
format allows targeted discovery. The JSON summary reports verdict
counts, up to five sample output paths and every failure by one-based
input index. Exit status 1 can leave completed outputs in place.
`--reintentos` allows up to two retries per transient failure.

## Results

All 3,300 conversions returned `ok` and matched the expected SHA-256
for [I1](filex.json). Each batch contained separate copies of the same
200 × 200 transparent PNG with distinct names. The test measures
throughput for this one input and route. It gives no estimate for
different image sizes, other engines, disk-backed storage or Windows.

| Inputs | Median total (s) | Total range (s) | Median ms/file | Throughput at median (files/s) | Highest observed CLI RSS (KiB) |
|---:|---:|---:|---:|---:|---:|
| 100 | 1.790 | 1.779–1.869 | 17.9 | 55.9 | 44668 |
| 1000 | 15.962 | 15.341–16.123 | 15.962 | 62.6 | 44712 |

Across three rounds per size, the difference between the slowest and
fastest runs was 5.0% of the median for 100 images and 4.9% for 1,000.
Three rounds offer a repeatability check for this workload. They do
not establish a latency guarantee.

[Raw measurements](lotes_estres.csv) appear in execution order. The
second round reversed the order of the two batch sizes. The first round
ran in a separate container. Each batch starts a new Python process with an
empty FileX cache. Elapsed time includes startup, standard input,
conversion, verification and process exit. It excludes copying fixtures
and independently checking every output name and hash. The worker time
starts when the service creates the batch job.

The harness samples the CLI process's Linux resident set size every
50 ms from `/proc`. Peak, midpoint and last samples exclude child
processes, the harness and files in memory. These samples may miss
short-lived peaks. The CLI keeps the list of inputs and target names in
memory, plus an entry for each failure. Tests beyond 1,000 inputs per
batch would be needed to characterize that growth.

## Final Windows wheel

The [three Windows runs](lotes_windows.csv) used the extracted rc3 wheel,
CPython 3.11.18, ImageMagick 7.1.2-38 and local temporary directories.
All 300 images matched the reference hash. Totals fell from 16.050 s
to 15.003 s and 14.510 s across consecutive runs, including the first
run. The median was 150.027 ms per file, or 6.67 images/s. The spread
was 10.3% of the median. Three runs cannot distinguish warm-up from
ordinary host variation. The harness leaves RSS columns blank on Windows.
Storage, engine builds and platforms differ from the Linux experiment.

To repeat from the repository root, extract the wheel into a fresh directory
and ensure the child interpreter imports that copy.

```powershell
python -B -m zipfile -e dist/filex-0.3.0rc3-py3-none-any.whl .venv-rc3/expanded
$env:PYTHONPATH = "$PWD\.venv-rc3\expanded"
$env:PYTHONSAFEPATH = "1"
$env:MAGICK_OCL_DEVICE = "OFF"
$env:CUDA_VISIBLE_DEVICES = "-1"
python -B -X utf8 bench/comparativa-2026/lotes_estres.py 100 100 100
```

## Linux reproduction

The local Linux lab used Docker image `filex-c13:latest`
(`3def4d4b4071`), CPUs 20–22, a 2 GiB container limit and a 256 MiB
tmpfs. Network access was disabled. The CLI ran on CPU without OCR or
GPU access. From the repository root, run the following in a POSIX
shell using the same local image and available CPU set.

```sh
for sizes in "100 1000" "1000 100 100 1000"; do
  docker run --rm --pull never --init --network none --user 1000:1000 \
    --security-opt no-new-privileges --cap-drop ALL --cpus 3 --cpuset-cpus 20-22 \
    --memory 2g --read-only --tmpfs /tmp:rw,exec,nosuid,size=256m \
    -e HOME=/tmp -e MAGICK_OCL_DEVICE=OFF -e CUDA_VISIBLE_DEVICES=-1 \
    -e PYTHONHASHSEED=0 -e PYTHONPYCACHEPREFIX=/tmp/no-pyc \
    -v "$PWD/filex:/mounted/filex:ro" \
    -v "$PWD/corpus/imagen/alpha.png:/mounted/alpha.png:ro" \
    -v "$PWD/bench/comparativa-2026/lotes_estres.py:/mounted/lotes_estres.py:ro" \
    -w /tmp --entrypoint timeout filex-c13:latest -k 5 380 sh -ec '
      mkdir -p corpus/imagen
      cp -r /mounted/filex .
      cp /mounted/alpha.png corpus/imagen/
      cp /mounted/lotes_estres.py .
      python3 -B -X utf8 lotes_estres.py "$@"
    ' sh $sizes
done
```
