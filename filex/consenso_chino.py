"""Report OCR disagreements as source offsets without copying page text."""

from collections import Counter
from difflib import SequenceMatcher


# Bound quadratic work on repetitive pages after trimming common edges.
_MAX_PRODUCTO = 1_000_000
_MAX_PARES = 16_384
_MAX_INTERVALOS = 128


def _intervalos(a, b, posiciones, longitud):
    """Map compacted differences back to offsets in the primary reading."""
    izquierda = 0
    limite = min(len(a), len(b))
    while izquierda < limite and a[izquierda] == b[izquierda]:
        izquierda += 1
    i, j = len(a), len(b)
    while i > izquierda and j > izquierda and a[i - 1] == b[j - 1]:
        i -= 1
        j -= 1
    if (i - izquierda) * (j - izquierda) > _MAX_PRODUCTO:
        return [(0, longitud)]

    if i == izquierda or j == izquierda:
        # Pure insertions and deletions need no character alignment.
        cambios = [(izquierda, i)]
    else:
        x, y = a[izquierda:i], b[izquierda:j]
        # Each repeat may match every occurrence in the other string.
        frecuencias = Counter(x)
        if sum(frecuencias[c] for c in y) > _MAX_PARES:
            return [(0, longitud)]
        secuencia = SequenceMatcher(None, x, y, autojunk=False)
        cambios = [(izquierda + inicio, izquierda + fin)
                   for op, inicio, fin, _, _ in secuencia.get_opcodes() if op != "equal"]
        if len(cambios) > _MAX_INTERVALOS:
            return [(0, longitud)]
    return [(posiciones[inicio], posiciones[fin - 1] + 1 if fin > inicio else posiciones[inicio])
            for inicio, fin in cambios]


def comparar(principal: str, variantes: dict[str, str]) -> list[dict]:
    """Group dissenting models by half-open Python string interval.

    Ignore whitespace only. Empty intervals mark possible omissions before
    the next visible character or at the end. Expensive alignments flag
    the entire page for that model.
    """
    original = "".join(principal.split())
    posiciones = [i for i, c in enumerate(principal) if not c.isspace()]
    posiciones.append(len(principal))
    grupos = {}
    for motor, texto in variantes.items():
        otro = "".join(texto.split())
        if original == otro:
            continue
        for intervalo in _intervalos(original, otro, posiciones, len(principal)):
            grupos.setdefault(intervalo, []).append(motor)
    return [dict(inicio=inicio, fin=fin, motores=sorted(motores))
            for (inicio, fin), motores in sorted(grupos.items())]
