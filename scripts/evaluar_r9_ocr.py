"""R9. Huecos intercalados, etiquetas de dos líneas y cifras partidas en escaneos.

Uso en PLAN-OCR-GPU.md. Se reutiliza la lectura en CPU y el control de prosa de R8.
"""
from scripts import evaluar_r8_ocr as r8
from scripts.evaluar_r7_ocr import Plano


# Inventario, p. 3. La fila 10 conserva el importe impreso, sin recalcularlo.
# Bienes Nacionales, código institucional, cantidad, precio, total y existencia.
DATOS = (
    ("", "239501000000", "50", "53.10", "2,655.00", "0"),
    ("", "239501000000", "50", "182.90", "9,145.00", "0"),
    ("", "239501000000", "50", "194.70", "9,735.00", "0"),
    ("", "232201000000", "4", "4,661.00", "18,644.00", "0"),
    ("", "235501000000", "1", "3,481.00", "3,481.00", "0"),
    ("01894", "261101001894", "1", "7,021.00", "7,021.00", "0"),
    ("01895", "261101001895", "1", "10,561.00", "10,561.00", "0"),
    ("01887", "261301001887", "1", "11,040.00", "11,040.00", "0"),
    ("", "235301000000", "8", "6,600.00", "52,800.00", "0"),
    ("", "235301000000", "4", "6,650.00", "26,599.98", "0"),
    ("01888", "261301001888", "1", "11,040.00", "11,040.00", "1"),
    ("01889", "261101001889", "1", "10,829.00", "10,829.00", "0"),
    ("01890", "261101001890", "1", "10,829.00", "10,829.00", "0"),
    ("01891", "261101001891", "1", "10,829.00", "10,829.00", "0"),
)
FECHAS = ["18/7/18"] * 8 + ["23/7/18"] * 6
INVENTARIO = [(f, f, b, c, None, n, None, u, t, e)
              for f, (b, c, n, u, t, e) in zip(FECHAS, DATOS, strict=True)]

# Tabla 11, sur, 1790 a 1820. Una posición por línea impresa del rótulo.
# Las dos primeras etiquetas ocupan dos líneas. Solo la segunda lleva cifras.
SUR = [
    (None,),
    (None, "319,728", "355,641", "404,569", "440,389"),
    (None,),
    (None, "747,610", "880,200", "974,600", "1,065,366"),
    (None, "395,005", "478,103", "555,500", "638,829"),
    (None, "249,073", "345,591", "415,115", "502,741"),
    (None, "82,548", "161,414", "201,937", "226,739"),
    (None, "73,677", "220,955", "406,511", "564,317"),
    (None, "35,691", "105,602", "261,727", "422,823"),
]

# Tabla 8. Las otras cinco columnas solo puntúan para el orden.
TOTALES = ["820,377"] * 2 + ["1,699,761"] + ["1,754,622"] * 3 + ["2,943,142"] + ["2,974,159"] * 5
AREAS = [(str(anio), total, *([None] * 5))
         for anio, total in zip(range(1790, 1901, 10), TOTALES, strict=True)]

MUESTRAS = {
    "ganaderia": (r8.GANADERIA, 3, 400, (252, 1543, 3035, 2133), INVENTARIO,
                  Plano(r8.TABLA.campos, (174, 336, 624, 886, 1882, 2006, 2242, 2426, 2608), 34, 561)),
    "sur": (r8.CENSO, 7, 300, (222, 1028, 1240, 1275), SUR,
            Plano(("rotulos",) + ("poblacion",) * 4, (433, 574, 719, 865), 19, 223)),
    "areas": (r8.CENSO, 4, 300, (392, 1336, 1832, 1665), AREAS,
              Plano(("anios", "totales") + ("otras",) * 5, (514, 664, 815, 974, 1132, 1287), 34, 310)),
    "dos": r8.MUESTRAS["dos"],
}

if __name__ == "__main__":
    r8.ejecutar(__doc__, MUESTRAS, fragmentos=True)
