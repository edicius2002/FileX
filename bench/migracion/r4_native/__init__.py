"""Experimento R4. Un contexto por proceso, contadores para un trabajador."""

from contextlib import contextmanager
from unittest.mock import patch


@contextmanager
def activar():
    """Sustituye tres bucles mientras dure el contexto. Requiere filex_r4.

    llamadas cuenta cruces reales, incluso los que acaban en error.
    bytes_copiados suma las copias de datos para el cruce (ver README).
    """
    import filex_r4
    from filex import verificador as v

    stats = dict(llamadas=0, llamadas_png=0, llamadas_alph=0,
                 llamadas_vp8l=0, bytes_copiados=0, bytes_copiados_png=0,
                 bytes_copiados_webp=0, fallback_vp8l=0)
    png = v._desfiltrar_carril
    alph = v._alph_desfiltrar
    vp8l = v._vp8l_decodificar

    def carril(filtro, filt, previo):
        # El mismo auxiliar sirve para TIFF, con previo=None.
        if (not isinstance(filt, bytes) or not 1 <= filtro <= 4
                or previo is None or len(previo) != len(filt)):
            return png(filtro, filt, previo)
        stats["llamadas"] += 1
        stats["llamadas_png"] += 1
        if not isinstance(previo, bytes):
            stats["bytes_copiados"] += len(previo)
            stats["bytes_copiados_png"] += len(previo)
        return filex_r4.png(filtro, filt, bytes(previo))

    def plano(plano, an, al, filtro):
        if not 1 <= filtro <= 3 or not an or len(plano) != an * al:
            return alph(plano, an, al, filtro)
        stats["llamadas"] += 1
        stats["llamadas_alph"] += 1
        if not isinstance(plano, bytes):
            stats["bytes_copiados"] += len(plano)
            stats["bytes_copiados_webp"] += len(plano)
        return filex_r4.alph(bytes(plano), an, filtro)

    def decodificar(datos, an, al, plano_alfa=False):
        def original():
            stats["fallback_vp8l"] += 1
            return vp8l(datos, an, al, plano_alfa=plano_alfa)

        if not isinstance(datos, bytes) or len(datos) > v._MAX_BYTES_I2:
            return original()
        br = v._BitsLSB(datos)
        w, h = an, al
        if not plano_alfa:
            if len(datos) < 5 or br.leer(8) != 0x2F:
                return original()
            w, h = br.leer(14) + 1, br.leer(14) + 1
            br.leer(1)
            if br.leer(3):
                return original()
        if not w or not h or w * h > min(v._MAX_PIXELES_I2, 65536):
            return original()
        # Si hay transformaciones, caché o metacódigos, Python reinicia
        # desde los mismos bytes. En ningún caso vuelve a abrir la ruta.
        if br.leer(1) or br.leer(1) or br.leer(1):
            return original()

        tablas = []
        gasto = 0
        for n in v._ALFABETOS:
            tabla = v._leer_codigo_huffman(br, n)
            gasto += len(tabla[0])
            if gasto > v._PRESUPUESTO_TABLAS:
                raise ValueError("presupuesto de tablas Huffman agotado")
            tablas.append(tabla)
        stats["llamadas"] += 1
        stats["llamadas_vp8l"] += 1
        copiados = 4 * gasto + 2 * len(v._PLANOS)
        stats["bytes_copiados"] += copiados
        stats["bytes_copiados_webp"] += copiados
        px = filex_r4.vp8l(datos, (br.pos, br.acc, br.n), (w, h),
                           plano_alfa, tablas, v._PLANOS)
        return px if plano_alfa else (w, h, px)

    with (patch.object(v, "_desfiltrar_carril", carril),
          patch.object(v, "_alph_desfiltrar", plano),
          patch.object(v, "_vp8l_decodificar", decodificar)):
        yield stats
