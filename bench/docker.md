# Docker environment for comparison projects

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/docker.md)

**B lane (preparation)).** Date: 2026-08-19. Status: **ready environment, the three services booted and verified**.

> **No GPU loads or performance measurements have been implemented.** The compose with CUDA (`docker/snapotter-gpu-compose.yml`) is written and documented but **without booting**.
> The only latences in this document are cold boots noted as configuration incidence, not as comparable measurement.

---

## 1. Summary

| Service | Image | Puerto host | Status | Credentials |
|---|---|---|---|---|
| SnapOtter | `snapotter/snapotter:latest` | **1349** | Arrangement, `healthy` | `admin` / `admin` (forces to change it) |
| ConvertX | `ghcr.io/c4illin/convertx:latest` | **3100** | Started, answer 200 | No login (`ALLOW_UNAUTHENTICATED=true`) |
| Gotenberg | `gotenberg/gotenberg:8` (8.36.0) | **3200** | Arrangement, `healthy` | No authentication |
| SnapOtter GPU | `snapotter/snapotter:latest` | 1350 (reserved) | **Not torn, by the way** | `admin` / `admin` |

Support services of SnapOtter stack (without port posted to host):
`postgres:17-alpine` (5432 internal) and `redis:8-alpine` (6379 internal).

Ficheros produced:

```
D:\Work\research\FileX\docker\
├── snapotter-compose.yml        # CPU  — arrancado
├── snapotter-gpu-compose.yml    # CUDA — preparado, NO arrancado
├── convertx-compose.yml         # arrancado
├── gotenberg-compose.yml        # arrancado
├── up-all.ps1                   # boots the three (only CPU)
├── down-all.ps1                 # for / purging
└── verify-out\ # PDFs of Gotenberg's Smoke Test
    ├── chromium.pdf             # 13 645 B — HTML → PDF
    └── patologico_bom.pdf       # 15 839 B — CSV with BOM → PDF
```

---

## 2. Downloaded images and real size

Measured with `docker manifest inspect` (what crosses the network, compressed) and
`docker images` (which occupies decompressed on the Docker VM disc).

| Image | Download (compressed)) | On disk | Layers | ID |
|---|---:|---:|---:|---|
| `snapotter/snapotter:latest` | 3,82 GB | **12,3 GB** | 71 | `2e11b4fa9138` |
| `ghcr.io/c4illin/convertx:latest` | 1,55 GB | **5,73 GB** | 11 | `b515b04bfd25` |
| `gotenberg/gotenberg:8` | 0,70 GB | **2,44 GB** | 18 | `87c16b9f3642` |
| `postgres:17-alpine` | (already present) | 399 MB | — | `979c4379dd69` |
| `redis:8-alpine` | 0,06 GB | 160 MB | — | `978f0e01593e` |
| **Total new** | **≈ 6,1 GB** | **≈ 20,6 GB** | | |

Notes on the budget ~15 GB:

- I do **downloaded** are ~6,1 GB, lazy within the limit.
- I do **occupied on disk** is ~20,6 GB, above that figure: 3,82 GB compressed expand to 12,3 GB (ratio 3,2×) because the unified image includes the CUDA libraries and the AI runtimes. It was decided to bring it equally because it is **the direct competitor of the project** and without it the evaluation lane is not intended. ConvertX expands in a similar way (1,55 → 5,73 GB) for its huge set
  embezzled tools (ImageMagick, GraphicsMagick, LibreOffice 26.2, ffmpeg 8.1, Inkscape, caliber, Pandoc, XeTeX, libvips, libheif…).
- Free space after operation: **C: 101 GB, D: 97 GB**. No disc pressure.
  Eye: Docker Desktop VM saves images on `/var/lib/docker` inside the virtual disk WSL2, that lives by default **C:**, not in D:.

### SnapOtter CPU/GPU Variants: There is only one image

It was explicitly found that **there is no separate GPU image**:

```bash
docker manifest inspect snapotter/snapotter:cuda         # no existe
docker manifest inspect snapotter/snapotter:latest-cuda  # no existe
docker manifest inspect snapotter/snapotter:gpu          # no existe
```

It confirms its own documentation (`repos/orchestrators/SnapOtter/apps/docs/guide/docker-tags.md`, section *Migration from previous tags*): the old tag `:cuda` merged into `:latest`.
The image `linux/amd64` carries CUDA support inside and **autodetects the GPU in runtime**; the difference CPU/GPU is only if it is passed `--gpus all` (or section
`deploy.resources.reservations.devices` in Compose). Therefore:

- "Download both variants" is met **one download**; there's no second image to bring.
- It was verified that the current start is going **on CPU**, as the task demanded:
  `[python] [gpu] torch not importable` → `[bridge] Python dispatcher ready (GPU: false)` →
  `[WARN] No GPU detected -- AI tools will use CPU (slower)`.

The manifesto also publishes `linux/arm64` (only CPU; forced `--platform linux/amd64` in all downloads to not bring the wrong architecture.

---

## 3. Ports, volumes and credentials

### Map of ports

| Puerto host | Service | Port container | Why |
|---|---|---|---|
| 1349 | SnapOtter (CPU)) | 1349 | Port documented by the project |
| 1350 | SnapOtter (GPU)) | 1349 | Reserved; avoid collision with the CPU if they rise at the same time |
| 3000 | *(busy)* | — | Reservation `filex-gotenberg`, a container **pre-existing** parado, from a local build `filex/gotenberg:snapshot` of previous work |
| 3100 | ConvertX | 3000 | Displaced from the 3000 by default |
| 3200 | Gotenberg 8 | 3000 | Displaced from the 3000 by default |

SnapOtter stack postgres and Redis **do not publish port to host**: are only accessible from the internal network `filex-snapotter_default`. It is deliberate, not to crash with local Postgres/Redis machines facilities.

### Volumes

| Volume | Contents | You can delete it |
|---|---|---|
| `filex-snapotter_SnapOtter-data` | SnapOtter Data: uploaded files, IA Venv (~425 MB), logs | Yes, it is recreated |
| `filex-snapotter_SnapOtter-workspace` | Conversion time (`/tmp/workspace`) | Yes |
| `filex-snapotter_SnapOtter-pgdata` | PostgreSQL database | Yes, accounts and history are lost |
| `filex-snapotter_SnapOtter-redisdata` | Redis queue/cache | Yes |
| `filex-convertx_convertx-data` | ConvertX SQLite + converted files | Yes |
| *(Gotenberg)* | — | You don't have: it's a service **without state** |

Plus, `docker/snapotter-compose.yml` and `docker/snapotter-gpu-compose.yml` they're in the mountains
`../corpus` in `/corpus` in **just reading**, the IU uploads files by HTTP, so that assembly is not essential; it is in mode `read_only` so that no container can alter the corpus of test.

### Credentials

- **SnapOtter**: `admin` / `admin`. Verified by API:
  `POST http://localhost:1349/api/auth/login` with `{"username":"admin","password":"admin"}` returns `200` and a token, with `"mustChangePassword": true`. The endpoint `/api/v1/auth/login`
  **no** is the right one (back 401); the good route is `/api/auth/login`.
- **ConvertX**: without credentials `ALLOW_UNAUTHENTICATED=true` +
  `HTTP_ALLOWED=true` for subsequent evaluation not to rely on the recording of an account.
  If you prefer with login, put both to `false` and register the first account in
  `http://localhost:3100/register` (the first account to register is the administrator).
  The `JWT_SECRET` is set in the compose (research chain, not a real secret).
- **Gotenberg**: without authentication. It has basic auth optional (`GOTENBERG_API_BASIC_AUTH_USERNAME`/`_PASSWORD` + `--api-enable-basic-auth`), not activated.

---

## 4. Verification that each one responds

### Gotenberg — verified with actual conversion of the corpus

```bash
curl http://localhost:3200/health
# {"status": "up", "details":{"chromium":{"status": "up,"...},"LibreOffice":{"staffus":"up",...}}}
curl http://localhost:3200/version
# 8.36.0
```

Two test conversions, both **HTTP 200 with valid PDF** (head `%PDF`):

```bash
cd D:\Work\research\FileX

# 1) LibreOffice route: ofimatic/data - PDF. Pathological file: CSV with BOM UTF-8,
#    embedded quotes, commas in field and line jumping in field.
curl -X POST http://localhost:3200/forms/libreoffice/convert \
  --form "files=@corpus/datos/patologico_bom.csv" \
  -o docker/verify-out/patologico_bom.pdf
# HTTP 200 -> 15 839 B, %PDF-1.7

# 2) Chromium Route: HTML - PDF
curl -X POST http://localhost:3200/forms/chromium/convert/html \
  --form "files=@index.html" \
  -o docker/verify-out/chromium.pdf
# HTTP 200 -> 13 645 B, %PDF-1.4
```

This confirms the starting hypothesis: **Gotenberg covers→PDF without installing LibreOffice in Windows**. Trae LibreOffice 26.2 and Chromium within the image and displays them as HTTP API.

### SnapOtter — interface and API respond

```bash
curl -o /dev/null -w "%{http_code}" http://localhost:1349/      # 200, <title>SnapOtter</title>
curl -o /dev/null -w "%{http_code}" http://localhost:1349/api/docs  # 301 (redirección, esperado)
curl http://localhost:1349/api/v1/admin/health                  # 401 {"error":"Authentication required"} — correcto sin token
docker inspect -f '{{.State.Health.Status}}' filex-snapotter    # healthy
```

Boot log: `SnapOtter v2.2.0 running on port 1349`, `Edition: Community`,
`Storage: local`, `Rate limit: 1000/min`, `Upload limit: unlimited`.

### ConvertX — responsive interface

```bash
curl -o /dev/null -w "%{http_code}" http://localhost:3100/   # 200, <title>ConvertX</title>
```

Your startup log lists the detected converters, useful as a previous inventory:
ImageMagick 7.1.2, GraphicsMagick 1.3.46, vips 8.18.3, LibreOffice 26.2.4.2, ffmpeg 8.1.1, pandoc 3.9.0.2, XeTeX (TeX Live 2026), Inkscape 1.4.3, calibre 9.9.0, libheif 1.21.2, assimp 6.0, djxl 0.11.2. Declare absent `dasel` and `msgconvert`.

---

## 5. Problems found in Windows / WSL2

### 5.1 Docker's demon wasn't torn out

`docker version` I was responding to the client but I failed the devil:

```
failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine;
check if the path is correct and if the daemon is running:
open //./pipe/dockerDesktopLinuxEngine: The system cannot find the file specified.
```

It was only alive the process `wslservice`. It was solved by throwing
`"C:\Program Files\Docker\Docker\Docker Desktop.exe"`. **It is the first step to check in any later session, including the GPU lane.**

### 5.2 Docker's VM is very limited: 2 vCPU and 1,86 GiB de RAM

```
docker info --format '{{.NCPU}} {{.MemTotal}}'   # NCPU=2, MEM=1996603392 (1,86 GiB)
```

This is the most relevant thing about the entire report for the measuring lane ~2 GB of RAM shared between the five containers, any yield figure will be strangled by the VM and **will not be comparable to a native execution in Windows**.
Recommendation before measuring anything: upload CPU and memory to Docker Desktop (*Settings → Resources*, or `%UserProfile%\.wslconfig` with `memory=` and `processors=`) and record the adjustment, because it changes all the numbers.

Current use, for reference (`docker stats`, at rest, without charge):

| Container | Memory |
|---|---|
| `filex-snapotter` | 87 MiB |
| `filex-convertx` | 104 MiB |
| `filex-gotenberg8` | 57 MiB |
| `filex-snapotter-pg` | 36 MiB |
| `filex-snapotter-redis` | 8 MiB |

### 5.3 Mid-size ConvertX download (return to second try)

```
short read: expected 1432715521 bytes but got 996147200: unexpected EOF
```

The big layer (1,43 GB) of `ghcr.io/c4illin/convertx` he cut himself `docker pull` reintented as, without change, it completed correctly taking advantage of the already lowered layers.
Transitory network failure, not configuration.

### 5.4 SnapOtter in restart loop: `database "snapotter" does not exist`

The problem that took the most time: `filex-snapotter` alternating `starting`/`unhealthy` without ever serving, with this loop error:

```
error: database "snapotter" does not exist
  severity: 'FATAL', code: '3D000', routine: 'InitPostgres'
```

**Cause.** The first `initdb` the Postgres container was interrupted at half (the start of the stack was greatly lengthened by the slowness of WSL2). It was created by the **role** `snapotter` but
**not the database** `snapotter` — checked `\l`, I was only ready `postgres`,
`template0` and `template1`, all with owner `snapotter`.

**Agravante: the healthcheck does not detect.** The healthcheck that SnapOtter's own documentation recommends is `pg_isready -U snapotter -d snapotter`, that **returns health equally** because it only checks that the server accepts connections, not that the database exists.
So `depends_on: condition: service_healthy` gave green light to an unspeakable BD.

**Applied settlement** (once, without recreating volumes):

```bash
docker exec filex-snapotter-pg psql -U snapotter -d postgres \
  -c 'CREATE DATABASE snapotter OWNER snapotter;'
docker restart filex-snapotter
```

After this SnapOtter broke out and stayed `healthy` in ~20 s. The incidence and its arrangement are noted as a commentary within `docker/snapotter-compose.yml`. Alternative cleans if it happens again: `docker compose ... down -v` and lift again without interrupting the startup.

### 5.5 Gotenberg: LibreOffice exhausts its cold start timeout WSL2

First Ophthaltic Conversion → `HTTP 503`:

```
The request exceeded the time limit. Increase it with --api-timeout, or reduce the workload.
```

In the container log:

```
convert to PDF: supervisor run task: process first start: start process:
execute LibreOffice: context done: context deadline exceeded    (latency 21,5 s)
```

The culprit is not `--api-timeout` (that was already in 120 (s) but **`--libreoffice-start-timeout`, whose default value is 20 s**. Start LibreOffice in cold inside WSL2 with 2 vCPU is passed from there. Chromium threaded the same limit: its first HTML request→PDF tardo 23,4 (it did fill, but for a little while).

**Applied settlement** in `docker/gotenberg-compose.yml`:

```yaml
- "--libreoffice-start-timeout=90s"
- "--chromium-start-timeout=90s"
- "--libreoffice-auto-start=true"        # precalienta al iniciar, no en la 1a petición
- "--libreoffice-idle-shutdown-timeout=0" # que no se apague por inactividad
- "--api-timeout=180s"
```

With this the conversion went to `HTTP 200` to the first.

> **Notice for the measuring lane.** Those 21 s and 23 it's **cold boots of the subprocesses**, no cost of conversion. `--libreoffice-auto-start=true` it takes them out of the first request, but it is also worth discarding the first measurement of each motor.

### 5.6 SnapOtter: AI heavy packets are not installed

The log shows:

```
[python] [dispatcher] Module 'rembg' not available: No module named 'rembg'
[python] [dispatcher] Module 'mediapipe' not available: No module named 'mediapipe'
[python] [gpu] torch not importable: No module named 'torch'
[python] [dispatcher] Ready. GPU: False. Modules: ['PIL', 'numpy', 'gpu']
```

The container prints `First run: bootstrapping AI venv from base image...` to the first start and leave ~425 MB `/data/ai`, but **without `torch`, `rembg` nor `mediapipe`**. It is consistent with what the project documents (the precision packs are installed on demand), but it means that **AI tools — to take a background, climbing, transcription — will not work as**.
Whoever does the GPU lane must count on the first invocation of an IA tool to shoot an additional installation, or install them before measuring `torch` there is no possible CUDA, so this is pre-requirement of the GPU lane, not a detail.

### 5.7 Pre-existing container occupying the port 3000

There was already a container in the machine `filex-gotenberg` (local image `filex/gotenberg:snapshot`, 2,43 GB), stopped for two weeks with `Exited (255)` and with the port 3000 reserved.
**It's not touched** (was not part of the commission. It is the reason why ConvertX and Gotenberg moved to 3100 and 3200. If anyone wants to get back 3000, that container and his image are candidates for cleaning, but it is appropriate to confirm it with the one who created it.

---

## 6. Accurate commands to play each startup

Pre-requisite in any session: **Docker Desktop has to be running.**

```powershell
Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"
# wait for him to answer:
docker info --format '{{.ServerVersion}}'
```

### Download images (made; only if you need to remake it)

```bash
docker pull --platform linux/amd64 snapotter/snapotter:latest
docker pull --platform linux/amd64 ghcr.io/c4illin/convertx:latest
docker pull --platform linux/amd64 gotenberg/gotenberg:8
```

### Start of the three (CPU))

```powershell
powershell -File D:\Work\research\FileX\docker\up-all.ps1
```

Or one to one, from `D:\Work\research\FileX\docker`:

```bash
docker compose -f snapotter-compose.yml -p filex-snapotter  up -d
docker compose -f convertx-compose.yml  -p filex-convertx   up -d
docker compose -f gotenberg-compose.yml -p filex-gotenberg8 up -d
```

Equivalent without Compose for SnapOtter (the one-liner of your README, mode *embedded*:
Postgres and Redis within the container itself, without stack of three pieces):

```bash
docker run -d --name SnapOtter -p 1349:1349 -v SnapOtter-data:/data snapotter/snapotter:latest
```

### Checking that everything responds

```bash
curl -o /dev/null -w "snapotter %{http_code}\n" http://localhost:1349/
curl -o /dev/null -w "convertx  %{http_code}\n" http://localhost:3100/
curl              -w "\ngotenberg\n"            http://localhost:3200/health
docker ps --filter "name=filex-" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
```

### Stop and wipe clean

```powershell
# Stop and remove containers and networks, CONSERVING data:
powershell -File D:\Work\research\FileX\docker\down-all.ps1

# Also delete the data volumes:
powershell -File D:\Work\research\FileX\docker\down-all.ps1 -Purge

# Also delete the downloaded images (free ~20,6 GB):
powershell -File D:\Work\research\FileX\docker\down-all.ps1 -Purge -Images
```

Manual equivalent:

```bash
cd D:\Work\research\FileX\docker
docker compose -f snapotter-compose.yml -p filex-snapotter  down -v --remove-orphans
docker compose -f convertx-compose.yml  -p filex-convertx   down -v --remove-orphans
docker compose -f gotenberg-compose.yml -p filex-gotenberg8 down -v --remove-orphans
docker rmi snapotter/snapotter:latest ghcr.io/c4illin/convertx:latest gotenberg/gotenberg:8
```

`down-all.ps1` also collects the project `filex-snapotter-gpu` in case someone had lifted him, and wiped the volume loose `SnapOtter-data` that creates the one-liner of README.
It doesn't touch the pre-existing container `filex-gotenberg` neither the image `filex/gotenberg:snapshot`.

---

## 7. GPU Variant: prepared, not torn

`docker/snapotter-gpu-compose.yml` is written and ready, with the NVIDIA device reserve:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

Use the port **1350** and volumes of their own (`SnapOtter-gpu-*`) to be able to live with the CPU variant without stepping on.

**Deliberately, no execution has been carried out.** Reasons: The order prohibits it, the GPU lane is exclusive to another agent, and the RTX 3060 (12 GB) already has ~3,3 GB of VRAM occupied by desktop applications.

Open items that the GPU lane should solve **before** measurement:

1. **Verify the NVIDIA Container Toolkit in the backend WSL2**, that it has not been checked here (it would have required to execute a container with GPU):
   ```bash
   docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi
   ```
2. **Install missing AI packages** (`torch`, `rembg`, `mediapipe`) — see §5.6.
   Without `torch` there's no CUDA for long `--gpus all`.
3. **Upload the resources of Docker's VM** (§5.2): with 2 vCPU and 1,86 GiB, any measure is an MV artifact, and less still a memory AI model will fit.
4. Confirm that CUDA is really active after IA's first request:
   ```bash
   curl -H "Authorization: Bearer $TOKEN" http://localhost:1350/api/v1/admin/health
   # expected: {"ai": {"gpu": true}}
   ```

Reminder: `--gpus all` with `docker run`, or section `deploy` top with Compose.
Is the **same image** in both cases.

---

## 8. Final State

```
NOMBRE                  IMAGEN                            ESTADO              PUERTOS
filex-snapotter         snapotter/snapotter:latest        Up (healthy)        0.0.0.0:1349->1349/tcp
filex-snapotter-pg      postgres:17-alpine                Up (healthy)        5432/tcp (interno)
filex-snapotter-redis   redis:8-alpine                    Up (healthy)        6379/tcp (interno)
filex-convertx          ghcr.io/c4illin/convertx:latest   Up                  0.0.0.0:3100->3000/tcp
filex-gotenberg8        gotenberg/gotenberg:8             Up (healthy)        0.0.0.0:3200->3000/tcp
filex-gotenberg         filex/gotenberg:snapshot          Exited (preexistente, no tocado)
```

Nothing remained unbooted except the GPU variant, by design. No performance measurements or any charges were executed on the GPU.
