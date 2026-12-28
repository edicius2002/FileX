"""Capture aligned recognition evidence before confidence filtering."""


def status(text, score, threshold):
    if not text.strip():
        return "empty"
    return "low" if score < threshold else "kept"


def natural_columns(boxes):
    # RapidOCR's cropper already rotates upright vertical writing into reading
    # order. Only override the extra half-turn on pages of parallel columns.
    tall, long = [], []
    for i, box in enumerate(boxes):
        x, y = zip(*box)
        w, h = max(x) - min(x), max(y) - min(y)
        if w > 0 and h >= 3 * w:
            tall.append(i)
            if h >= 9 * w:
                long.append(i)
    if len(long) < 6 or len(tall) * 4 < len(boxes) * 3:
        return []
    return long


class NoDetection(RuntimeError):
    """A particular orientation has no text boxes to recognize."""


def attach(reader, capture, orient=False):
    from rapidocr.utils.process_img import map_boxes_to_original

    recognize = reader.recognize_txt
    finish = reader.build_final_output
    detect = reader.detect_and_crop
    classify = reader.cls_and_rotate

    def before_cls(img, ops):
        images, det = detect(img, ops)
        capture["natural"] = natural_columns(det.boxes.tolist()) if orient else []
        return images, det

    def classify_columns(images):
        ids = capture["natural"]
        # The classifier may replace elements in the input list.
        saved = {i: images[i] for i in ids}
        rotated, result = classify(images)
        for i, original in saved.items():
            rotated[i] = original
        return rotated, result

    def before_rec(images):
        capture["crops"] = images
        return recognize(images)

    def before_filter(img, det, cls, rec, crops, ops):
        if det.boxes is None:
            raise NoDetection("No text boxes")
        if rec.txts is None:
            raise RuntimeError("No recognition output; do not score an incomplete page")
        boxes = map_boxes_to_original(det.boxes.copy(), ops, *img.shape[:2]).tolist()
        scores = list(map(float, rec.scores))
        states = [
            status(t, s, reader.text_score)
            for t, s in zip(rec.txts, scores, strict=True)
        ]
        flips = [
            i
            for i, (label, score) in enumerate(cls.cls_res)
            if "180" in label and score > reader.text_cls.cls_thresh
        ]
        capture["pre"] = {
            "boxes": boxes,
            "scores": scores,
            "texts": list(rec.txts),
            "natural": capture["natural"],
            "classified_180": flips,
            "status": states,
            "threshold": reader.text_score,
            "shapes": [list(c.shape[:2]) for c in capture["crops"]],
        }
        return finish(img, det, cls, rec, crops, ops)

    reader.detect_and_crop = before_cls
    reader.cls_and_rotate = classify_columns
    reader.recognize_txt = before_rec
    reader.build_final_output = before_filter
