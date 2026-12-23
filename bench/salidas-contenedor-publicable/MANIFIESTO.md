# MANIFIESTO — outputs from `bench/contenedor-publicable.md`

Round 20, worker11, 2026-09-04. Report: [`bench/contenedor-publicable.md`](../contenedor-publicable.md).

All of this here is **text**, so it turns whole (regla §6: they version the `.md`, scripts, scripts `.json` and logs). **No binary was erased**, because none was generated: the only binary output of this work was a Docker image, which lives in the demon and not in the repository, and retired upon completion (see below)).

## Remaining work

| File | Bytes | sha256 | Reproduction command |
|---|---:|---|---|
| `sonda_digest.json` | 4 778 | `0f0e492173c75a82…` | written by hand from the commands that he quotes within; each field carries his `orden` |
| `aristas_por_imagen.txt` | 693 | `bdc8546458471522…` | `python -m filex motores` and `FILEX_IMAGEN_DOC=filex-c13-w11 python -m filex motores`, in the same batch |
| `build-filex-c13-w11.log` | 6 934 | `5a9fec4bdbc9b618…` | `docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13-w11 docker/` |

## The image that was built, and that is no longer

To verify the digest **building** (and not just consulting it) was built **once** image `filex-c13-w11`, with own label to not step `filex-c13`, that is the one that uses the engine and the one that sealed the `filex/sondeo/doc_*.json`.

| | value |
|---|---|
| Tag | `filex-c13-w11` |
| Id | `sha256:0210178ee7b33fe6e477edaabd8e6ca9633f6d880ab6dc8efb90a8b7dac98349` |
| Size | 5,78 GB |
| Command | `docker build --platform linux/amd64 -f docker/Dockerfile.c13 -t filex-c13-w11 docker/` |
| Cost | `rc=0` in **29 s** (comparable historical: 28,1 s) |
| Withdrawal | `docker rmi filex-c13-w11` when it's over — 5,78 GB don't get dumped |

**It didn't touch `filex-c13`.** If someone reproduces this, they also use a label of their own:
build on `filex-c13` I'd change his id and **I'd like to see the 40 sealed edges** of the project, which is fair the effect of this report.

## What is NOT reproduced only

`aristas_por_imagen.txt` only reproduces if they exist **both** images: sealed (`filex-c13@6d359bad483e`, that can't be rebuilt because your layer `apt-get` is a date that Debian sid no longer serves) and a rebuilt today. **Row A is irreproducible by construction** — is the very phenomenon that the report documents—and therefore log and output are kept here instead of being erased. It is not declared in
`ci/evidencia-irreproducible.txt` because **it's not a binary**: are 693 text bytes, and that list exists for binary.
