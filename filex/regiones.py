"""Geometry proposals for historical scans. Imported by the RapidOCR worker.

Coordinates are half-open in the original image. A signature is a candidate
zone, never a claim that someone signed. No crop or rotation changes the input.
"""

import math


MAX_REGIONES = 256
_LADO = 2048
PERFILES = ("historico_auto", "registro_historico", "manuscrito_latino",
            "tabla_historica", "documento_mixto", "formulario_historico")


def _runs(indices, gap=0):
    """Half-open occupied intervals, bridging at most gap missing pixels."""
    spans = []
    for value in indices:
        i = int(value)
        if not spans or i - spans[-1][1] > gap:
            spans.append([i, i + 1])
        else:
            spans[-1][1] = i + 1
    return spans


def _axes(rules):
    import numpy as np

    h, w = rules.shape
    hits = np.count_nonzero(rules, axis=1) >= max(16, w * .22)
    return [(a + b - 1) // 2 for a, b in _runs(np.flatnonzero(hits), max(1, h // 500))]


def _template(xs, ys, w, h):
    """Only accept the witnessed complete red two-entry register template."""
    def match(found, expected, size):
        if len(found) != len(expected):
            return []
        points = [min(found, key=lambda p: abs(p / size - e)) for e in expected]
        offsets = [p / size - e for p, e in zip(points, expected)]
        if (len(set(points)) != len(points) or max(map(abs, offsets)) > .022
                or max(offsets) - min(offsets) > .022):
            return []
        return points

    x = match(xs, [.085, .245, .363, .421, .496, .593, .688, .741, .805], w)
    y = match(ys, [.16, .212, .497, .798], h)
    return (x, y) if x and y else None


def _register(image):
    """Use red projections even when a thin divider has gaps in the scan."""
    import numpy as np

    h, w = image.shape[:2]
    if not 1.3 < w/h < 1.9:
        return None
    red = image[:, :, 2].astype(np.int16) - image[:, :, 1]
    xs = red[int(.22*h):int(.76*h)].mean(axis=0)
    ys = red[:, int(.12*w):int(.88*w)].mean(axis=1)

    def locate(signal, offsets):
        size = len(signal)
        baseline = np.median(signal)
        points = []
        for idx, offset in enumerate(offsets):
            left = (offsets[idx-1]+offset)/2 if idx else 0
            right = (offsets[idx+1]+offset)/2 if idx+1 < len(offsets) else 1
            start, end = round(size*max(left, offset-.022)), round(size*min(right, offset+.022))
            if end <= start:
                return []
            i = start + int(signal[start:end].argmax())
            if signal[i] < baseline + 7:
                return []
            points.append(i)
        return points

    # The passport register places the portrait on the opposite side.
    for columns, rows, portrait in (
        ([.085,.245,.363,.421,.496,.593,.688,.741,.805], [.16,.212,.497,.798], 3),
        ([.095,.215,.276,.302,.342,.394,.463,.521,.585,.639,.698,.747,.812],
         [.175,.217,.484,.772], 13),
    ):
        x, y = locate(xs, columns), locate(ys, rows)
        if x and y and min(b-a for a,b in zip(x, x[1:])) > .012*w:
            return x, y, portrait
    return None


def _card(image):
    """Identify portrait-format cards by their lower frame and upper diagonal."""
    import cv2
    import numpy as np

    h, w = image.shape[:2]
    if not (.5 < w/h < .85 and w >= 160):
        return None
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    edges = cv2.Canny(gray, 15, 45)
    # Handwriting on ruled forms can supply both slanted strokes and
    # horizontal rules. Require a pair of continuous portrait-frame sides.
    middle = edges[int(.61*h):int(.82*h)]
    if len(middle) < 8:
        return None
    joined = cv2.dilate(middle, np.ones((3, 3), np.uint8))
    kernel = np.ones((max(3, round(.055*h)), 1), np.uint8)

    def frame_sides(skew):
        # Compensate a small common slant on both sides. Widening the
        # search window instead also joined unrelated handwritten strokes.
        strip = joined
        if skew:
            affine = np.float32([[1, skew, -skew*len(middle)/2], [0, 1, 0]])
            strip = cv2.warpAffine(joined, affine, (w, len(middle)), flags=cv2.INTER_NEAREST)
        sides = cv2.morphologyEx(strip, cv2.MORPH_OPEN, kernel)
        coverage = .98 if skew else .93
        supported = np.flatnonzero(np.count_nonzero(sides, axis=0) >= coverage*len(middle))
        lefts = supported[(supported >= .07*w) & (supported < .46*w)]
        rights = supported[(supported >= .46*w) & (supported < .90*w)]
        return any(np.any((rights-x > .28*w) & (rights-x < .57*w)) for x in lefts)

    if not any(frame_sides(skew) for skew in (0, .01, -.01, .02, -.02, .03, -.03)):
        return None
    lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=max(20, h//20),
                           minLineLength=h*.115, maxLineGap=h*.014)
    if lines is None:
        return None
    upper, lower, angles = [], [], []
    for x, y, a, b in lines.reshape(-1, 4):
        angle = math.degrees(math.atan2(b-y, a-x))
        if max(y,b) < h*.52 and -65 <= angle <= -44:
            angles.append(angle)
        if abs(angle) <= 5 and .22*w < a-x < .62*w:
            if .50*h < y < .63*h:
                upper.append((int(x), int(y), int(a)))
            if .82*h < y < .96*h:
                lower.append((int(x), int(y), int(a)))
    for left, top, right in upper[:20]:
        for x, bottom, a in lower[:20]:
            if angles and min(right,a)-max(left,x) > .2*w:
                return top, bottom, float(round(np.median(angles), 2))
    if len(angles) >= 2:
        # Fragmented borders can still have strong orthogonal projections.
        # A skewed top and bottom may both split into short Hough segments.
        # The paired sides above and both horizontal peaks are still required.
        def peak(values, lo, hi):
            start, stop = int(len(values)*lo), int(len(values)*hi)
            return start + int(values[start:stop].argmax())

        vertical = np.count_nonzero(edges[int(.60*h):int(.82*h)], axis=0)
        left = peak(vertical, .03, .41)
        right = peak(vertical, .46, .91)
        if .25*w < right-left < .62*w and min(vertical[left], vertical[right]) >= h*.05:
            horizontal = np.count_nonzero(edges[:, left:right], axis=1)
            top, bottom = peak(horizontal, .50, .63), peak(horizontal, .82, .96)
            if min(horizontal[top], horizontal[bottom]) >= w*.08:
                return top, bottom, float(round(np.median(angles), 2))
    return None


def _angle(mask):
    """Principal ink axis, expressed as the CCW correction for OpenCV."""
    import cv2

    m = cv2.moments(mask, binaryImage=True)
    if m["m00"] < 12:
        return 0.
    dx, dy = m["mu20"] - m["mu02"], 2 * m["mu11"]
    total = m["mu20"] + m["mu02"]
    if total <= 0 or math.hypot(dx, dy) < .65 * total:
        return 0.
    degrees = math.degrees(math.atan2(dy, dx)) / 2
    return round(degrees, 2) if 1 <= abs(degrees) <= 70 else 0.


def _masks(image):
    import cv2
    import numpy as np

    h, w = image.shape[:2]
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                cv2.THRESH_BINARY_INV, 31, 7)
    red = cv2.subtract(image[:, :, 2], image[:, :, 1])
    red = cv2.threshold(red, min(254, int(np.median(red)) + 12), 255, cv2.THRESH_BINARY)[1]

    def rules(mask):
        horizontal = cv2.morphologyEx(mask, cv2.MORPH_OPEN,
                                      np.ones((1, max(19, w // 8 | 1)), np.uint8))
        vertical = cv2.morphologyEx(mask, cv2.MORPH_OPEN,
                                    np.ones((max(19, h // 8 | 1), 1), np.uint8))
        return horizontal, vertical

    rh, rv = rules(red)
    form = _template(_axes(rv.T), _axes(rh), w, h)
    hr, vr = rules(ink | red)
    xs, ys = _axes(vr.T), _axes(hr)
    # Short tables can occupy less than a quarter of a page. The local
    # threshold also misses thin rules on colored backgrounds. Require a
    # regular set of intersections before switching to the darker strokes.
    if len(ys) < 5 or len(xs) < 3:
        dark = cv2.threshold(gray, 140, 255, cv2.THRESH_BINARY_INV)[1]
        hr2, _ = rules(dark)
        ys2 = _axes(hr2)
        if len(ys2) >= 5 and len(ys2) >= len(ys):
            span = ys2[-1] - ys2[0] + 1
            vr2 = cv2.morphologyEx(dark, cv2.MORPH_OPEN,
                                   np.ones((max(19, span // 6 | 1), 1), np.uint8))
            xs2 = _axes(vr2[ys2[0]:ys2[-1]+1].T)
            if len(xs2) >= 3 and len(xs2)*len(ys2) <= 16384:
                near = cv2.dilate(hr2 & vr2, np.ones((9, 9), np.uint8))
                if (near[np.ix_(ys2, xs2)] != 0).mean() >= .8:
                    hr, vr, xs, ys = hr2, vr2, xs2, ys2
    # Rules are removed only from the detection mask. Keep even faint strokes
    # in the original image passed on to the reader.
    cleaned = ink.copy()
    if len(ys) >= 2:
        cleaned &= ~hr
    if len(xs) >= 2 and len(ys) >= 2:
        cleaned &= ~vr
    return cleaned, form, xs, ys, hr & vr


def _vertical(cajas, width, height, perfil):
    """Require multiple vertical Han boxes. Tall strips alone are ambiguous."""
    if perfil == "manuscrito_latino":
        return False
    votes = []
    for i, box in enumerate(cajas):
        if i >= 3000:
            break
        x0, y0, x1, y1 = box["bbox"]
        if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
            continue
        han = any("\u3400" <= c <= "\u9fff" for c in box["texto"][:1024])
        votes.append(han and y1 - y0 > 1.5 * (x1 - x0))
    return sum(votes) >= 2 and 2 * sum(votes) > len(votes)


def detectar(imagen, perfil, *, cajas=()):
    """Find text, empty cells, signature zones and marginal ink before retrying OCR."""
    import cv2
    import numpy as np

    if perfil not in PERFILES:
        raise ValueError("perfil histórico desconocido")
    if (not isinstance(imagen, np.ndarray) or imagen.dtype != np.uint8 or
            imagen.ndim != 3 or imagen.shape[2] != 3 or not imagen.size):
        raise ValueError("se requiere una imagen BGR de 8 bits")
    height, width = imagen.shape[:2]
    scale = min(1., _LADO / max(width, height))
    w, h = max(1, round(width * scale)), max(1, round(height * scale))
    image = imagen if scale == 1 else cv2.resize(imagen, (w, h), interpolation=cv2.INTER_AREA)
    ink, form, xs, ys, crossings = _masks(image)
    out = []
    margin = max(2, min(h, w) // 150)

    def full():
        if len(out) < MAX_REGIONES:
            return False
        if "regiones_truncadas" not in out[-1]["alertas"]:
            out[-1]["alertas"].append("regiones_truncadas")
        return True

    def emit(kind, rect, row=None, col=None, *, required=False, notices=()):
        x0, y0, x1, y1 = rect
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
        if x0 >= x1 or y0 >= y1 or full():
            return
        patch = ink[y0:y1, x0:x1]
        active = cv2.countNonZero(patch) >= 3
        if not active and not required:
            return
        warnings = list(notices)
        angle = _angle(patch) if active and kind not in ("retrato", "columna") else 0.
        if kind == "firma":
            warnings.append("revisar_firma")
        elif (kind in ("celda", "renglon", "margen") and perfil != "manuscrito_latino"
              and (x0 + x1) / 2 >= .60 * w and 14 <= abs(angle) <= 70):
            # Keep the cell identity even when a diagonal might be a signature.
            warnings.append("posible_firma_diagonal")
            if kind != "celda":
                kind = "firma"
        elif abs(angle) > 12:
            warnings.append("inclinacion_incierta")
            angle = 0.
        if not active and required:
            warnings.append("sin_tinta_detectada")
        bbox = [x0 * width // w, y0 * height // h,
                (x1 * width + w - 1) // w, (y1 * height + h - 1) // h]
        out.append(dict(id=f"r{len(out)+1:04d}", tipo=kind, bbox=bbox,
                        fila=row, columna=col, giro=angle, tinta=active, alertas=warnings))

    card = _card(image) if perfil not in ("manuscrito_latino", "tabla_historica") else None
    if card:
        top, bottom, angle = card
        emit("texto", (0, 0, w, round(.09*h)))
        emit("firma", (0, round(.08*h), w, top), required=True)
        out[-1]["giro"] = angle
        emit("retrato", (0, top, w, bottom), required=True, notices=("revisar_marco",))
        emit("margen", (0, bottom, w, h))
        return out

    register = (*form, 3) if form else _register(image)
    if register and perfil not in ("manuscrito_latino", "tabla_historica"):
        # The form has two entries. Their signature zones differ. Keep the
        # adjacent field crops intact even when the signature crosses a rule.
        x, y, portrait = register
        emit("margen", (0, 0, w, y[1]))
        edges = [0, *x, w]
        campos = ({1: "numero", 2: "nombre", 3: "retrato", 4: "ingresos", 7: "domicilio"}
                  if portrait == 3 else {13: "retrato"})
        for row in (1, 2):
            top, bottom = y[row], y[row + 1]
            for col, (left, right) in enumerate(zip(edges, edges[1:]), 1):
                kind = "retrato" if col == portrait else "celda"
                emit(kind, (left, top, right, bottom), row, col, required=True)
                if col in campos:
                    out[-1]["campo"] = campos[col]
            if portrait == 13:
                continue
            signature = ((round(.72*w), bottom-round(.12*h), w, bottom+round(.02*h))
                         if row == 1 else (round(.64*w), bottom, w, h))
            emit("firma", signature, row, required=True)
        emit("margen", (0, y[3], round(.64*w) if portrait == 3 else w, h))
        return out

    notices = ("plantilla_no_confirmada",) if perfil == "formulario_historico" else ()
    # A single closed box is insufficient evidence of a table. Require
    # supported intersections and avoid enumerating arbitrary noise as cells.
    if (perfil != "manuscrito_latino" and len(xs) >= 2 and len(ys) >= 2
            and len(xs) + len(ys) >= 5 and len(xs) * len(ys) <= 16384):
        near = cv2.dilate(crossings, np.ones((2*margin+1, 2*margin+1), np.uint8))
        corners = near[np.ix_(ys, xs)] != 0
        if corners.mean() >= .75:
            emit("margen", (0, 0, w, ys[0]))
            emit("margen", (0, ys[0], xs[0], ys[-1]))
            for row, (top, bottom) in enumerate(zip(ys, ys[1:]), 1):
                if (len(xs)-1)*(len(ys)-1) > MAX_REGIONES-4:
                    emit("renglon", (xs[0], top, xs[-1], bottom), row, required=True,
                         notices=("tabla_densa_por_filas",))
                    continue
                for col, (left, right) in enumerate(zip(xs, xs[1:]), 1):
                    if full():
                        return out
                    sure = corners[row-1:row+1, col-1:col+1].all()
                    emit("celda", (left, top, right, bottom), row, col, required=True,
                         notices=notices if sure else (*notices, "limites_inciertos"))
            emit("margen", (xs[-1], ys[0], w, ys[-1]))
            emit("margen", (0, ys[-1], w, h))
            return out

    if perfil in ("tabla_historica", "registro_historico"):
        notices = ("rejilla_no_confirmada",)
    cajas = list(cajas)
    vertical = _vertical(cajas, width, height, perfil)
    if perfil == "documento_mixto":
        # Conservar la tinta de las notas latinas fuera de columnas Han.
        columnas = []
        for caja in cajas:
            x0, y0, x1, y1 = caja["bbox"]
            if (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height
                    and y1-y0 > 1.5*(x1-x0)
                    and any("\u3400" <= c <= "\u9fff" for c in caja["texto"])):
                columnas.append((x0*w//width, y0*h//height,
                                 math.ceil(x1*w/width), math.ceil(y1*h/height)))
        if 2 <= len(columnas) < len(cajas):
            vertical = False
            notices = ("orden_mixto",)
            for col, rect in enumerate(sorted(columnas, key=lambda b: (-b[0], b[1])), 1):
                if full():
                    return out
                emit("columna", rect, col=col, required=True, notices=notices)
                a, b, c, d = rect
                ink[b:d, a:c] = 0
    mask = ink.T if vertical else ink
    occupied = np.flatnonzero(np.count_nonzero(mask, axis=1) >= 1)
    bands = _runs(occupied, max(2, min(h, w) // 250))
    if not vertical and len(bands) == 1 and bands[0][1]-bands[0][0] > .9*h:
        # A pre-cut line has no page footer. A second overlapping box here
        # duplicated fragments of the first handwritten number in D3462.
        if w >= 3*h:
            emit("renglon", (0, 0, w, h), row=1, required=True,
                 notices=("renglon_recortado",))
            return out
        avisos = (*notices, "segmentacion_incierta")
        if len(ys) >= 10 and len(xs) < 2:
            avisos += ("revisar_pauta",)
        emit("texto", (0, 0, w, h), required=True, notices=avisos)
        if w > h:
            emit("margen", (0, round(.8*h), round(.25*w), h), notices=("revisar_margen",))
        return out
    if vertical:
        bands.reverse()
    for i, (a, b) in enumerate(bands):
        if full():
            break
        positions = np.flatnonzero(np.any(mask[a:b], axis=0))
        if not len(positions):
            continue
        start, end = int(positions[0]) - margin, int(positions[-1]) + 1 + margin
        # Split interline whitespace instead of importing neighboring strokes.
        prev, following = (i+1, i-1) if vertical else (i-1, i+1)
        lo = max(a-margin, (a+bands[prev][1])//2) if 0 <= prev < len(bands) else a-margin
        hi = min(b+margin, (b+bands[following][0])//2) if 0 <= following < len(bands) else b+margin
        ordinal = len(out) + 1
        if vertical:
            emit("columna", (lo, start, hi, end), col=ordinal, notices=notices)
        else:
            edge = b <= .08 * h or a >= .92 * h or end <= .10 * w or start >= .90 * w
            emit("margen" if edge else "renglon", (start, lo, end, hi),
                 row=ordinal, notices=notices)
    if not out:
        # A ruled sheet or a very sparse page still needs visual review.
        emit("texto", (0, 0, w, h), required=True, notices=(*notices, "revisar_original"))
    return out
