# Chinese OCR V2 · Local measurements and limits

The [usage guide](../GUIA-DE-USO.md#chinese-ocr-v2-for-scans-and-books)
covers the CLI and MCP options. The measurements below come from the
experimental image reader on Windows with a GeForce RTX 5060 Laptop GPU,
RapidOCR 3.9.2 and ONNX Runtime 1.29.0. They predate the PDF, CLI and MCP
integration. The private 30-page holdout remained closed. No training took
place.

## Two different error measures

- **Historical books.** Each source page in
  [AncientDoc](https://huggingface.co/datasets/ByteDance/AncientDoc/tree/149c447ebff66792cee28e02000682820858f17b)
  has a transcript. We summed page edit distances and divided by the total
  reference length. This character error rate (CER) includes reading order
  and differences in editorial conventions.
- **Vertical lines.** The
  [vertical annotations](https://huggingface.co/datasets/AlroWilde/vertical_annotations/tree/ebcaee0a967f64d7d3a0cfba67e66613e18abb09)
  come from a modern typesetting of a single work. We matched as many
  reference and predicted polygons as possible, one to one, at intersection
  over union of at least 0.5. The penalized error adds the edit distances of
  matched lines and every character of unmatched references and predictions,
  divided by the total reference length. This measure ignores reading order
  between columns.

Both comparisons normalize Unicode to NFC and remove whitespace. They
retain punctuation and character variants. Compare readers within the
same panel and metric. A matched line can still contain recognition errors.

## Orientation and selective rereading

The first comparison used 24 public historical pages with 6,070 reference
characters and ten vertical pages with 465 annotated lines and 15,287
characters. The initial Small reader found all 465 regions. It returned
90 empty readings and rejected another 50 for low confidence. RapidOCR
already rotates tall crops. Preserving that orientation on long columns
avoided a second half-turn and recovered 139 of those 140 missing lines.

| Reader | Historical CER | Vertical lines matched | Penalized vertical error |
| --- | ---: | ---: | ---: |
| Original Small | 31.93% | 325/465 | 56.94% |
| Small with orientation correction | 30.66% | 464/465 | 15.79% |
| Correction, column ordering and selective Medium | 30.68% | 464/465 | 14.63% |

Changing which pages shared a recognition batch changed the text on
three pages. The reader now reuses loaded models and batches crops within
each page. Reversing 40 pages, processing a five-page subset and reading a
single page produced 46 matching comparisons across 40 distinct pages.
These checks covered text, boxes, scores, proposed readings and decisions.

## Historical book view

The additional book TXT can read ruled prose by columns or start with a
new section on a spread. The primary transcription remains available.
The initial panel comprised 24 new titles across 12 categories. Inspection
of errors there informed the final rule for ruled pages. The subsequent
check used 14 more titles, separated by recognizable title family, image
hash and normalized transcript.

| Panel | Reference characters | Primary edits and CER | Book edits and CER | Pages changed |
| --- | ---: | ---: | ---: | ---: |
| Exploratory, 24 titles | 6,465 | 2,086 (32.27%) | 1,451 (22.44%) | 2 |
| Additional check, 14 titles | 4,073 | 1,601 (39.31%) | 722 (17.73%) | 3 |

Only three pages explain the improvement in the additional check.
Review both orders against the original. A ruled page can contain a
table, and a reference transcription may move a new section ahead of
earlier text on the same spread.

## Safeguards and remaining errors

On ten further vertical pages with 15,742 reference characters, all
three readers matched 464 of 467 lines.

| Reader | Exact lines | Penalized errors | Rate |
| --- | ---: | ---: | ---: |
| Small | 11 | 2,877 | 18.28% |
| Earlier Medium pass | 30 | 2,615 | 16.61% |
| Page-local Medium with safeguards | 27 | 2,677 | 17.01% |

The safeguarded reader kept the first reading on three of the ten
vertical pages and eight of the 24 new historical pages. Two protected
vertical pages accounted for 60 of the 62 extra edits compared with the
earlier Medium pass. Three missing references and nine unmatched
predictions contributed to the final error.

All five synthetic register controls kept their primary readings. The
checks found 37 of 40 names, 32 of 32 amounts written in Chinese and
16 of 16 decimal amounts. They checked individual values. Association
between a person and the amount in the same row still requires review.
Validation on independent real registers, other vertical works and
handwriting remains open.

## Rotation and resources

Automatic rotation selected the correct direction for 16 views of four
source pages at 0°, 90°, 180° and 270°. The 12 rotated views reproduced
the upright text and box geometry after inverse projection. Four manual
90° corrections also matched. Correct orientation can still yield the
wrong reading order. Trying all four directions took 120.33 seconds for
the 16 views.

One local run with selective Medium took 95.54 seconds for 49 images,
including model startup and writing readings. It excluded interpreter
startup, GPU waiting and initial checks. Peak process memory was 1,721
MiB. Free GPU memory fell by up to 2,712 MiB across the device, sampled
every 250 ms. Other applications can affect these figures. The default
GPU admission threshold is 4,096 MiB free. Operation on a physical 4 GB
card remains unverified.
