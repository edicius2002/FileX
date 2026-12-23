# OCR metric definition and migration costs

> This document includes machine translation. [Original in Spanish](https://github.com/edicius2002/FileX/blob/fc9f4ed/bench/metrica-ocr.md)

**Agent A7** · branch `integracion-r2` · 2026-08-28 Outputs: `bench/salidas-metrica-ocr/` · modified harness: `bench/scripts/ocr_eval.py`

---

## 0. Summary: what was decided and what cost

**The canonical metric becomes the ACENTUADA, in its variant `[a-z0-9áéíóúüñ ]` —of the `ocr_eval_d4.py`—, and blind path is accessible after a flag.** The cost, measured by recalculating the **2 917 OCR outputs that are already on disk**:

| | cells | change the number | change the conclusion |
|---|---:|---:|---:|
| Reports used by the evaluator **blind** | **628** | **4 (0,6 %)** | **0** |
| — of them, `ocr-ppp-nativos.md` (the canonical table 296 cells) | 296 | **0** | **0** |
| Reports that already used the accent `ocr_eval_d4.py` | 2 279 | — *(that's already the number)* | 0 |
| `invocacion-aristas.md`, that used the **another** accentuated | 10 | 3 | 0 |

**And the finding I didn't expect to find, which is the one that really matters:
there are not three metrics, there are three and are DOS EJES, and the project has been calling "the accented evaluator" to two things that do not measure the same.**
`ocr_eval_tildes.py` not only does the diacritics keep: **also preserves the score**, and that second factor—no one ever declared—is **the greatest of the two**. Adopting him as canonical would have cost **285 of 628 cells** in the blind reports and there would be **changed the winning engine 21 comparison families**, including the canonical table of four engines
`ocr-ppp-nativos.md`. **That would have been a retraction, and by the wrong character.** [MEASURED, §4]

**Corolary for `CLAUDE.md`: pitfall 10 prescribes a rule (`[a-z0-9áéíóúüñ ]`) and quote a number (6,3 points) that does not produce that rule, but the other** — with the rule prescribed they leave **7,14**. It goes on "NOT IMPLEMENTED"» (§8), I don't touch her.

---

## 1. The census: who uses what — MEA

### 1.1 Files: not three copies, are 13 files and **three implementations**

`md5sum` on all `ocr_eval*.py` of the repository:

| `md5` | files | what implements |
|---|---|---|
| `d5b570d3…` | `bench/scripts/ocr_eval.py` | **M1 · blind.** `NFKD` + discarding of combiners + `[^a-z0-9 ]` |
| `a75d066c…` | `salidas-corpus-d4/ocr_eval_d4.py` **and its 4 copies byte a byte** in `salidas-corpus-d5/`, `salidas-k-motor/`, `salidas-ppp-norm/`, `salidas-psm/`, `salidas-phys-multi/` | **M2 · accentuated Castellana.** `NFC` + `[^a-z0-9áéíóúüñ ]`. Report *both* reads |
| `9f5dea18…` | `salidas-verificador-gs/ocr_eval_tildes.py` and `salidas-invocacion/ocr_eval_p2.py` | **M3 · latin accent + score.** `NFC` + `[^0-9a-zÀ-ɏ .,;:!?¿¡]` |
| `2f1f5240…` | `salidas-k-motor/ocr_eval_km.py`, `salidas-ppp-norm/ocr_eval_pn.py`, `salidas-psm/ocr_eval_psm.py` | **wrapping M2.** `import ocr_eval_d4`; adds the reference `tipico` and `ref_de_nombre` |
| `985cc3a4…` | `salidas-phys-multi/ocr_eval_pm.py` | **wrapping M2.** `from ocr_eval_d4 import evaluar`; adds a map document→reference **closed** |

**Five `md5` but only three metrics**: the last two don't re-implement anything, they matter M2. The inventory of the project (“there are two accented copies») **stays short in the count and long in the conclusion**: there are more files than it says and less metric, but the two that there are **they're not the same** (§4).

### 1.2 Reports

| report | metric | how it declares |
|---|---|---|
| `ocr-ppp-nativos.md` | **M1 blind** | *«`bench/scripts/ocr_eval.py` without modifying»*, §9 |
| `ocrmypdf.md` | **M1 blind** | *«the same phase 2»*, §79 |
| `gpu-fase2.md` | **M1 blind** | arnes table, §728 |
| `verificador-ghostscript.md` | **M1 and M3, both** | M1 for the canonical table (§468); M3 for §5.5, the table of tildes |
| `corpus-d4.md` | **M2** | §80, §85 |
| `corpus-d5.md` | **M2** | §31-34, with `sha256` |
| `k-por-motor.md` | **M2** | §33-35, §156-160. It explicitly says that M3 *«not used»* |
| `ppp-y-normalizacion.md` | **M2** | §101-115 |
| `psm-y-rasterizador.md` | **M2** | §36-38 |
| `phys-multimotor.md` | **M2** | §26-34 |
| `invocacion-aristas.md` | **M3** | §399: *«`ocr_eval_p2.py`, copy `ocr_eval_tildes.py`»* |
| `consolidacion-21ago.md`, `consolidacion-3-21ago.md` | **they don't declare it** | cite figures for other reports; inherit the source |
| `contrato-quinto-punto.md` | **I'm not calling it** | §426 fixed threshold *«CER with tilds > 50 % = noise»* and **he doesn't say what an evaluator**. It is the only one who uses the word "tildes" without naming a file |

### 1.3 Arneses (who cares what, measured with `grep` on the `import`)

| it matters | test harnesses |
|---|---|
| `from ocr_eval import evaluar` (**M1**) | `salidas-ocr-ppp/20_ocr_lote.py`, `21_docling_lote.py`, `22_docling_img.py`; `salidas-ocrmypdf/30_ocr_cadena.py` and `61_cer_motor.sh` |
| `import ocr_eval as EV_CIEGO` (**M1**) + `import ocr_eval_tildes as EV_TILDE` (**M3**) | `salidas-verificador-gs/ocr_gs.py` — the only one who uses two at a time |
| `from ocr_eval_d4 import evaluar` (**M2**) | `salidas-corpus-d4/ocr_lote_d4.py`, `docling_lote_d4.py`; `salidas-corpus-d5/tess_lote_d5.py`, `sonda_densidad.py` |
| road (**M2**) | `salidas-k-motor/{ocr,docling,tess}_lote_km.py`, `sonda_tess.py`; `salidas-ppp-norm/{ocr,docling}_lote_pn.py`, `survey_norm.py`; `salidas-psm/tess_psm.py`, `sonda_phys.py`; `salidas-phys-multi/ocr_lote_pm.py`, `tess_pm.py`, `sonda_canales_pm.py` |
| none | `salidas-invocacion/ocr_eval_p2.py` — is in the `MANIFIESTO` with its `sha256` but **none `.py` nor `.sh` of the repository matters**: used by hand |

**Census Reading: The Canonical Metric of the Project Uses 5 arnes and 3 reports; the “non-official”» M2, 14 arnes and 6 reports.** The shared harness carries from the 21/08 being a minority in his own repository.

---

## 2. What was recalculated, and positive control — MEASURE

**2 917 OCR text files** in `bench/salidas-*/texto/`, `sidecar/` and
`ocr/`, mapped to your document and its reference by
`01_inventario.py`. References:

| id | characters (normalized) M1 / M2 / M3) | description |
|---|---|---|
| `legado` | 79 / 79 / **81** | the four phase scans 1-2. **Not a diacritic.** `CLAUDE.md` pitfall 9: a/ 1,27 points |
| `d4` | 596 / 596 / **608** | `escaneado_d4` and the whole family d5, which reuses its text. 35 aimed 0,16 |
| `tipico` | 120 / 120 / **122** | `corpus/pdf/tipico_texto.pdf` |
| `acentos_gs` | 98 / 98 / **103** | the fixture of three sentences `verificador-ghostscript.md` §5.5 |

**Eye to the third column: M3 change the DENOMINADOR.** It's the first track that M3 is not «M2 with tildes».

**They couldn't recalculate 7 files** (`d5_limpio__*`, `c13/out/chk.txt`) and
**4 published cells of `ocr-ppp-nativos.md`** (`docling_torch_cuda_defecto__pppdefecto__*`) whose text is not on disk. **AND `gpu-fase2.md` can't be recalculated at all: `bench/salidas-fase2/` contains UN file, the `MANIFIESTO.md`.** Their CER figures are the ones that are and there is no need to review them. That is part of the cost and it is said. [MEDIATE]

### 2.1 Positive control — **a difference is not published without showing that the base line is reproduced**

1. **`rapidfuzz` ≡ the `lev` in Pure Python** of the three evaluators: 8 test pairs, **0 discrepancies**. If it fails, `02_recalculo.py` abort.
2. **My M1 reproduces the PUBLICADA figures**: of the **564** cells that have
   `cer_pct` guarded by cell in JSON (`salidas-ocr-ppp/json/*__cer.json` and
   `salidas-ocrmypdf/texto/*__cer.json`), **560 reproduce exactly and 0 discrepan**; the 4 other ones have no text on disk.
3. **Reporters M2 they're exactly out of here M2**, of M1 nor of M3: the `84,56 %` / `41,78 %` of the `--psm` of the pitfall 8, the `51,34 %` Ghostscript, the `19,30 / 18,62 / 36,91 / 41,78 / 61,41 %` of the five engines on `d4`, the `25,50 %` / `8,72 %` of `escaneado_d5b`. And the ones
   `invocacion-aristas.md` (`82,89 / 51,15 / 32,10 / 100,00 %`) appear
   **exactly M3**.

**With that the base line is tested and differences §3-§4 they're metric, not mine.**

---

## 3. The cost of changing, table by table — MEASURED

### 3.1 Change the number?

Cells whose CER moves at least 0,01 points:

| report | metric published | n | **change with M2** | max \|Δ\| | change with M3 | max \|Δ\| |
|---|---|---:|---:|---:|---:|---:|
| `ocr-ppp-nativos.md` | M1 | 296 | **0 (0,0 %)** | **0,00** | 153 (51,7 %) | 2,73 |
| `ocrmypdf.md` | M1 | 317 | **3 (0,9 %)** | 1,27 | 125 (39,4 %) | 2,47 |
| `verificador-ghostscript.md` | M1 + M3 | 15 | **1 (6,7 %)** | 7,14 | 7 (46,7 %) | 15,66 |
| **total blind reports** | | **628** | **4 (0,6 %)** | **7,14** | **285 (45,4 %)** | **15,66** |
| `invocacion-aristas.md` | M3 | 10 | *(3 with regard to M3, max 1,72)* | | — | |
| `corpus-d4.md` … `phys-multimotor.md` | M2 | 2 279 | *(already M2: 0 expire)* | | | |

**The four cells that change, one by one:**

| cell | M1 (published) | M2 | Δ |
|---|---:|---:|---:|
| `salidas-verificador-gs/ocr/acentos_eng.txt` | 9,18 % | **16,33 %** | +7,14 |
| `salidas-ocrmypdf/sidecar/os300__escaneado_d3.txt` | 78,48 % | 79,75 % | +1,27 |
| `salidas-ocrmypdf/sidecar/clean_os300__escaneado_d3.txt` | 78,48 % | 79,75 % | +1,27 |
| `salidas-ocrmypdf/sidecar/deskew_os300__escaneado_d3.txt` | 78,48 % | 79,75 % | +1,27 |

Three of them `ocrmypdf` are **one character** on a reference 79 (1,27 exact points, pitfall 9). The one `verificador-ghostscript.md` is the fixture of tildes, **that was already published with the two readings**: what changes is not a hidden figure, is which of the two is canonical.

### 3.2 Change the conclusion?

A conclusion of this repository almost always has the form *«on the same document, A is better than B»* or *«the optimal of this axis is in X»*: does not depend on the value of the CER, depending on the **command**. `05_conclusiones.py` I love it:
decomposes the name of each file in its factors (`motor`, `k`, `ppp`,
`psm`, `pHYs`, …), shape **1 043 families** of a single factor varying with everything else fixed, and compares the order under each metric over **21 544 pairs**.

Three things are separated that are not the same:

* **strict investment** — A<B con una y A>B with the other. **This does take back.**
* **broken tie** — A=B with one and Ateria with the other. **This doesn't take anything back:** is resolution that there was no earlier (the blind metric was worse because I didn't see).
* **tie created**.

| | pairs | investment | broken draws | families **another winner** |
|---|---:|---:|---:|---:|
| **M2** compared with M1 | 21 544 | **132 (0,61 %)** | 189 | **52 of 1 043** |
| **M3** compared with M1 | 21 544 | **229 (1,06 %)** | 641 | **100 of 1 043** |

And broken down, which is where the decision is:

| report | metric published | families | investment **M2** | another winner **M2** | investment **M3** | another winner **M3** |
|---|---|---:|---:|---:|---:|---:|
| `ocr-ppp-nativos.md` | **M1** | 78 | **0** | **0** | 4 | **21** |
| `ocrmypdf.md` | **M1** | 154 | **0** | **0** | 2 | **10** |
| `corpus-d4.md` | M2 | 58 | 81 | 2 | 108 | 5 |
| `corpus-d5.md` | M2 | 161 | 6 | 7 | 10 | 17 |
| `k-por-motor.md` | M2 | 80 | 21 | 14 | 37 | 19 |
| `ppp-y-normalizacion.md` | M2 | 93 | 22 | 8 | 35 | 12 |
| `psm-y-rasterizador.md` | M2 | 185 | 2 | 4 | 28 | 15 |
| `phys-multimotor.md` | M2 | 234 | 0 | 17 | 5 | 1 |

**Read the first row twice.** The columns M2 of the two reports that used the blind metrics are **zero**: to M2 does not retract or find it M2 they say the opposite — what measures is how much it would have been lost if the project had used the blind in them, that is to say **how much reason they had to not use it**: up to **21 investments and 14 winner changes** in `k-por-motor.md`, that is fair the report of which
they're out `k` published in `CLAUDE.md` pitfall 8.

**Three conclusions that do not move with any metrics, and it is worth saying:**

* **`phys-multimotor.md` §: «the three neuron engines return one
  `md5` text in the 18 rows, CER tour 0,00».** It's an affirmation about **identical texts**: no metric can change it. Invariant by construction.
* **All five cells `rc=0xC0000142` of the pitfall 25** and the whole argument «0 bytes is not the same as silence": it is not a CER number.
* **The `pHYs` and the `--psm`**: his 33 and 42,78 points are figures M2 and they stay the way they are.

---

## 4. The three copies compared — and the problem is worse than the inventory says

### 4.1 They don't differentiate in one thing, they differentiate in DOS

| | diacritic | score `. , ; : ! ? ¿ ¡` | group |
|---|---|---|---|
| **M1** `ocr_eval.py` | **no** (NFKD + download) | **no** | `[a-z0-9 ]` |
| **M2** `ocr_eval_d4.py` | **yes** | **no** | `[a-z0-9áéíóúüñ ]` |
| **M3** `ocr_eval_tildes.py` | **yes** | **yes** | `[0-9a-zÀ-ɏ .,;:!?¿¡]` |

With those three corners, you can't give up the blame: **missing the fourth**. Built (in auxiliary meter `A=no/B=sí`, **not proposed as canon**: exists only to be able to attribute) and the 2×2 complete on 2 917 cells:

| effect | n | equal cells | median | max \|Δ\| |
|---|---:|---:|---:|---:|
| **just accents** (M1→M2) | 2 917 | 1 431 | +0,168 | **7,14** |
| **only score** (M1→assistant) | 2 917 | 657 | **+0,454** | **15,66** |
| both (M1→M3) | 2 917 | 645 | +0,822 | 15,66 |

**The score weighs MORE than the accents: moves 2 260 cells compared with 1 486, and his worst case is more than double.** And about the corpus **legacy**, whose reference has not only one diacritic:

| effect, only corpus legacy (n=1 295) | cells moving | max \|Δ\| |
|---|---:|---:|
| just accents | **14** | 2,53 |
| only score | **694** | **15,66** |

**I mean, almost everything that `ocr_eval_tildes.py` adds on the historical tables of the project are not tildes. They are points and commas.**

### 4.2 The case that proves it without discussion, and it is quoted in `CLAUDE.md`

`CLAUDE.md` §5 says: *«Tesseract, to whom R1 he assigns to him 100 dpi over
`escaneado_d2` and it costs **32,10 points**»*. That figure comes from
`invocacion-aristas.md`, measure with M3. Recalculate:

| cell | M1 | M2 | M3 (published) |
|---|---:|---:|---:|
| `salidas-invocacion/…/escaneado_d2.txt` | 30,38 % | **30,38 %** | **32,10 %** |

`escaneado_d2` is the legacy of the corpus: **his reference doesn't have a tilde**.
M1 and M2 they match the decimal. **The 1,72 points difference number that
`CLAUDE.md` date 100 % score and score 0 % accents** — in a paragraph that speaks of OCR resolution. [MEASURED]

### 4.3 And why M3 can't be canonical: change who wins

Low M3, in `ocr-ppp-nativos.md` —the four-motor canon table—the winning set changes in **21 families**. Verbatim examples of
`conclusiones_tildes.json`:

```
escaneado_d1 : ganan {doclingimg, easyocr, easyocr_t, paddleocr}
             -> ganan {doclingimg, paddleocr, paddleocr_t, rapidocr}
escaneado_d2 : ganan {docling, paddleocr, paddleocr_t}   (4 inversiones estrictas)
             -> gana  {docling}
escaneado_d3 : gana  {docling}
             -> ganan {docling, easyocr, easyocr_t}
```

**EasyOCR enters and exits the podium as the end point is counted or not.** That is not to refine a figure: it is to rewrite the conclusion of the engine table of the project, and by a character that the pitfall 10 never mentioned.

And there is a side effect that no table survives: of the **650 cells worth 0,00 % with blind metric**, they stop being zero **88 with accents** (all in reports that already use M2, so they're already) and **125 with score** — the last **include `ocr-ppp-nativos.md` and `ocrmypdf.md`**.
The «0,0 %» of a published table is a strong affirmation and M3 breaks it in places where no one wrongly wrote a tilde.

### 4.4 The mechanism, sound and not deducted

Before publishing «them 296 cells do not move" it was necessary to know why, because there are two incompatible explanations: (a) there are no accents in those outputs, or (b) there are and the coincidence is casual:

| reference | cells | cells with some accent | accents | cells with score |
|---|---:|---:|---:|---:|
| `legado` | 1 295 | **65** | 106 | 911 |
| `d4` | 1 604 | **1 496** | 28 965 | 1 545 |
| `acentos_gs` | 3 | 3 | 23 | 3 |
| `tipico` | 15 | 0 | 0 | 15 |

**Explanation (a) is FALSE:** 65 legacy Corpus Exitation Yes Bring accents.
What's going on is that they're 106 characters distributed in 1 295 files and only 3 cells move — and the three exactly 1,27 points, a character. **The immunity of the canonical table is not that there are no accents: it is that the reference does not have them and the accented hallucinations of the engine are rare.** [MEASURED]

### 4.5 The number of the pitfall 10, reproduced and corrected

`verificador-ghostscript.md` §5.5, three-phrase fixture, recalculated:

| language | M1 (published 9,2 / 2,0) | **M2** | **M3 (published 15,5 / 1,9)** |
|---|---:|---:|---:|
| `spa` | 2,04 % | **2,04 %** | 1,94 % |
| `eng` | 9,18 % | **16,33 %** | 15,53 % |
| `spa+eng` | 2,04 % | **2,04 %** | 1,94 % |

Play the table published to decimal. **And two new things come up:**

1. **The «6,3 points» of the pitfall 10 they're a number of M3. With the rule that the pitfall itself prescribes (`[a-z0-9áéíóúüñ ]`, that is M2) are 7,14.**
2. **The «−0,1» of `spa`** that the table publishes as if the blind metric
   *overestimate* the error **does not exist**: bass M2 it's exactly 0,00. That's him −0,1 is the denominator of M3 (98 → 103 characters), not a better reading.

---

## 5. The decision, and what it costs

### 5.1 Procedure

`bench/scripts/ocr_eval.py` **modified** (is a shared harness; changing it is the order). The three conditions that `CLAUDE.md` §1 impossible are covered:

* **The blind path is not erased, it is placed behind a flag.**
  `evaluar(t, "ciego")`, `python ocr_eval.py --ciego f.txt`, and `norm(...)`
  **continues to point to blind normalization without a single change** — it matters
  `ocr_gs.py` to normalize your own reference and to change it below would have altered your figures in silence.
* **The file states what it measures and when.** Head with rule, date (`METRICA_DESDE = "2026-08-28"`), the why and the price measured.
* **The result is self-declared.** `evaluar()` returns **always the two readings** (`cer_acentos_pct`, `cer_ciego_pct`), the key `metrica` which says which one is copied in `cer_pct`, and `puntos_que_ocultaba_la_ciega`. **A CER table of this repository without that key is a table that cannot be joined with another**, that is exactly the problem that led to the commission.

### 5.2 The Regression of Shared Arnes — GREEN

| | result |
|---|---|
| **Level A**, the 2 917 cells: the pathway **blind** gives the same as the original file (`ocr_eval_ciego.py`, copy byte a byte taken *before* to touch it) | **2 917 / 2 917**, 0 discrepancies |
| **Level A**: the road **canonical** da `ocr_eval_d4.py::norm_acentos` | **2 917 / 2 917**, 0 discrepancies |
| **Level B**, 118 cells distributed by report: **integer dictionary** of `evaluar()`, `detalle` by sentence included | **118 / 118**, 0 discrepancies |
| API (`norm`, `norm_ciega`, `norm_acentos`, `lev`, `evaluar`, `ESPERADO`, `REFERENCIA`), `norm` she's still blind, `lev` unchanged | **OK** |

*(Level B is a sample and not 2 917 per cost: `detalle` by phrase
a slider window with a slider `lev` in pure Python, O(|output|·|phrase|(2) and
the entire corpus does not end in a reasonable time — it was measured by trying.)*

**Project Suite: `231 passed, 6 skipped, 1 failed`** before and after, with the same and only red expected (`test_ningun_motor_disponible_tiene_el_sondeo_caducado`, the order did not touch `filex/`.

### 5.3 Published figures remaining CADUCAS

Cuts, and no one changes a conclusion. **I don't correct them: they're not my files.**

| file | what a caduca | who should touch it |
|---|---|---|
| `bench/verificador-ghostscript.md` §5.5 | the table 3 rows pass to `spa` 2,04 / `eng` **16,33** / `spa+eng` 2,04, and the **«6,3 points»** they go on to **7,14**. The **«−0,1»** of `spa` disappears (it 0,00) | the author of G5 |
| `bench/ocrmypdf.md` | 3 steelcar cells: 78,48 % → **79,75 %**. No table in the report changes order | the author of that report |
| `bench/invocacion-aristas.md` §399 «Case 5» | published M3: `d2` 32,10 → **30,38**, `d4` 82,89 → **82,72** and 51,15 → **50,34**. **And there's something worse than the numbers: the point 3 compares his 51,15 % (M3) against the 19,30 / 18,62 / 36,91 / 41,78 / 61,41 % of `corpus-d4.md` (M2). It is a comparison between different metrics.** With M2 in the two, Tesseract is in **50,34 %** and **the conclusion — "the worst of the five" — remains** | the author of P2 |
| `CLAUDE.md` §5 | *«it's hard 32,10 points»* → **30,38** with the new canon (§4.2) | the integrator, via §8 |
| `CLAUDE.md` pitfall 10 | prescribes M2 and quote a number M3 (§8) | the integrator, via §8 |
| `bench/ocr-ppp-nativos.md` | **nothing.** 296 of 296 identical cells | — |
| `bench/gpu-fase2.md` | **not verifiable**: their text outputs no longer exist (§2) | — |

### 5.4 What was NOT done, and why

* **No adopted `ocr_eval_tildes.py`** despite being the most “complete”. His extra factor — the score — is self-defensible (a point missing)
  *is* an OCR error), **but it's a different decision, with a price 71 times bigger in cells and changing winners**, and cannot be stuck within the word “incentuated”». **If anyone wants it, he'll measure it as his own decision:
  there's already the 2×2 done in `07_factorial.py` and the missing corner.** [PENDING, by the way]
* **They didn't touch `ocr_eval_d4.py` nor `ocr_eval_tildes.py`.** Now that the canonical matches with the M2, **the real debt is from DELETED, not code**: `ocr_eval_d4.py` and its 5 copies could go through to import the shared harness. I don't 6 directories other than.
  [PENDING]
* **The GPU was not used or the lock was taken.** The order is arithmetic on text already on disk: 2 917 cells × 3 metrics in ~40 s of CPU.

### 5.5 And if the answer had been “not compensated”»?

It was a legitimate output and was close to being on the opposite side of the one I expected: **the blind metric is not hiding points in the published tables** —hide 4 cells of 628—, so the argument "we have to change it because the numbers are wrong" is **weak**. What sustains change is not the size of the hidden error, it is **comparability**: today there are two tables of CER
of the same repository measures with different evaluators **you can't get together without reading the code**, and there's already a published case where they got together anyway (`invocacion-aristas.md` §399, point 3). **The change costs 4 cells and close that.** That's the argument, and it's good for me to write because it's more honest than the one who's pitfall 10.

---

## 6. Compliance with the rules

| rule | how |
|---|---|
| A report file by agent | `bench/metrica-ocr.md`. No other `.md` of `bench/` touch |
| Marking MEA / PENDING | each claim §1-§5 |
| Two attempts at trouble | the complete regression on 2 917 cells **it's not over** (cubic slider window); second attempt: two levels (all cells for what is published, sample of 118 for the entire dictionary §5.2 |
| Explicit timeouts | `timeout` in all orders; no sludge was alive |
| Heredocs (pitfall 19) | **no script generated by shell.** The 8 `.py` written with the writing tool. with Unicode characters classes (`[^a-z0-9áéíóúüñ ]`, `À-ɏ`) this wasn't optional |
| No GPU, no lock | §5.4 |
| Disposable directory and census (R21) | no external engine was invoked, so there's no `cwd` to modify. Final inventory: `git status` = `bench/scripts/ocr_eval.py` modified + `bench/salidas-metrica-ocr/` new. **0 unexpected files in the root** |
| Do not version large regenerable outputs | `inventario.json` (854 KB) and `factorial.json` (760 KB) deleted, with its exact order in the `MANIFIESTO.md` |
| Corpus LFS (trampas) 34) | `git lfs checkout` when you start: `corpus/imagen/tipico.png` = **42 855 B**, no 130 |
| Shared Arnes | `mcp_probe_bin.py`, `mcp_probe.py`, `harness.sh`, `referencia.json`, `ocr_motor.py` **and open**. `ocr_eval_d4.py` and `ocr_eval_tildes.py` **copied**, not edited |

---

## 7. Open items leaving this report

1. **`bench/contrato-quinto-punto.md` §426 fixed an operating threshold (*«CER with tilds > 50 % = noise»*) without declaring an evaluator.** With M2 and M3 the same text can be left on both sides of 50 in the area of degradation. **We have to find out what he used and write it down.** [PENDING]
2. **`gpu-fase2.md` it's not auditable**: their OCR outputs are not on disk.
   Any number of yours that is quoted today is of faith. [PENDING]]
3. **The 5 copies `ocr_eval_d4.py` and the 4 of their wrappings could collapse** now that the canonical matches them. It is the work of their authors. [PENDING]
4. **`salidas-invocacion/ocr_eval_p2.py` it doesn't matter any script**: the batch produced by the 5» is not reproducible with an order. [PENDING]]
5. **Decide the score as your own decision**, with the 2×2 already built.
   [PENDING]

---

## 8. Proposed pitfalls — **NOT APPLIED** (numbered from the 52)

> I don't apply them **pitfall 10 we have to correct it**: proposal 52 he says how, but **I didn't touch it**.

**52. Pitfall 10 prescribes a rule and quotes the number of OTRA — MEASURED** (`bench/metrica-ocr.md` §4.5). Says *«preserves `[a-z0-9áéíóúüñ ]`»* (which is
`ocr_eval_d4.py`) and then *«hidden 6,3 points»*, but **that's it 6,3 produced it `ocr_eval_tildes.py`, which also preserves the score**. With the rule that the pitfall itself prescribes go out **7,14**. And his second example, the
*«−0,1»* of `spa` of the report of origin, **does not exist with the prescribed rule**:
is 0,00, and the −0,1 was the denominator (98 → 103 characters). **Proposed correction:** *«hidden **7,14** points with `[a-z0-9áéíóúüñ ]` (6,35 if you also keep the score) about `eng` in a three-phrase fixture, and **4 cells of the 628 published with the blind metric**; canonical metric is the accented from the 2026-08-28 and blind path lives after `--ciego`»*.

**53. «The accented evaluator" are metric DOS, and the big factor is not the accents: it is the PUNTUATION — MEASURED** (same as above §4, 2×2 complete 2 917 cells). `ocr_eval_d4.py` preserves `[a-z0-9áéíóúüñ ]`; `ocr_eval_tildes.py` also preserved `. , ; : ! ? ¿ ¡` **and the whole Latin block `À-ɏ`**. Separated, the accent factor moves **1 486 cells, median +0,168, max 7,14** and factor
score **2 260 cells, median +0,454, max 15,66**. **On the legacy corpus, whose reference has not only one diacritic, the accents move 14 cells of 1 295 and score 694.** Consequence: **to
`ocr_eval_tildes.py` I would have changed the winning engine in 21 families
`ocr-ppp-nativos.md`** —EasyOCR enters and leaves the podium as the final point is counted—and would have broken **125 of the 650 cells worth 0,00 %**. **When two normalizations differ, the EJES counts before calling them variants of the same, and builds the missing corner of the factorial: with three corners nothing can be attributed.**

**54. A number quoted between reports may come from another metric, and the text does not say so —** (same as above §4.2, §5.3). `CLAUDE.md` §5 date *«32,10 points»* on `escaneado_d2`; that document **he doesn't have a tilde in his reference** and the number comes out of M3: the **1,72 points** that separate it from canonical are
**100 % score**. Worse: `invocacion-aristas.md` §399 point 3 put the
**51,15 % (M3)** of Tesseract next to **19,30 / 18,62 / 36,91 / 41,78 / 61,41 % (M2)** of the other five engines **in the same sentence**. *(The conclusion will hold — with M2 in the two, 50,34 % remains the worst—but he endured for luck.)* **A CER table declares its evaluator or is not comparable, and the site where it is declared is the result itself**: that's why `evaluar()` return now
`metrica` in each cell.

**55. A "no moves" needs to know why it doesn't move — MEDO** (same as above §4.4). The 296 cells of `ocr-ppp-nativos.md` give identical CER with the blind metric and accented, and the comfortable explanation —*«those outputs don't have accents»*— is **FALSE**: 65 of the 1 295 the Legacy Corpus, if they bring them, 106 what happens is that **the REFERENCE does not have them** and the
accentuated hallucinations are rare, so just 3 cells move, and the three exactly **1,27 points = a character** (pitfall 9). **A null result with the wrong explanation is a null result that falls as soon as the corpus changes.**

**56. A regression that does not end is not a regression, and the arrangement is not to wait — MEASURE** (same as above §5.2). Check the entire dictionary of `evaluar()` on the 2 917 cells **it doesn't end**: the `detalle` by phrase is a window
slider with slider `lev` in Pure Python, **OR(|output|·|phrase|²)**, and they are ~24 G
operations. **It is divided into two levels with criterion, not by comfort:** all cells for **what is published** (standardization + global CER) and a stratified sample 118 for the rest. **Say which of the two levels supports each claim** — «2 917 / 2 917» and «118 / 118» they're not the same guarantee and mixing them is exactly what the pitfall 38 call to measure the wrong race.
