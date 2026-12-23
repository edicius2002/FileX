# AVI routes and content comparison

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/rutas-avi.md)

**MEASURED on 22/12/2026** in Windows x64 with Python 3.11.18, FFmpeg 8.1.2, ImageMagick 7.1.2-38 and the documentary engines of the [certification](../README.md#measured-coverage).

```sh
python -X utf8 -m unittest pruebas.test_rutas_contenido pruebas.test_avi
python -m filex certificar --motor ffmpeg --repetir
```

The WAV route 16 bits could silence a faint signal of FLAC 24 bits before encoding M4A. PNG step → PDF → TIFF could lose alpha channel and reduce 16 to 8 bits. Controls contrast these routes with direct conversion and also check MP3 → M4A and MP3 → Opus. In five containers with two tracks, the ten pieces of the first track to WAV and FLAC coincided
byte with the decoding reference.

By renewing the times, the CSV route → XLSX → HTML → TXT with an intermediate step between HTML and TXT changed from Markdown to EPUB. The original test required Markdown.
The check separates the chosen route at cost from the isolated routes. In each output it requires keeping the two rows with the amount associated with each product.

In AVI, four origins (MP4, MOV, MKV and WebM) dann 2,0907 2 seconds container for two seconds of video. AAC packets were detected.
With `-avoid_negative_ts disabled` in the encoding to AVI, the four results lasted 2,0267 seconds and kept the 48 frames and tones of 440 and 880 Hz in his order 50 ms.

**PENDING** · The probe reads headers, blocks and index of simple AVI RIFF.
OpenDML is out. The decoding of frames and tones was performed as an independent test. Four bit depth warnings remain in FLAC and the repetition in a second physical machines.
