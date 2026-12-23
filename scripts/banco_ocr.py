"""Banco sintético de OCR. Ejecutar desde el clon con el Python de .venv-ocr.

python scripts/banco_ocr.py --motor rapidocr --dispositivo cuda --grupo todos
Los motores se ejecutan en sus entornos privados. No se envían documentos.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import random
import re
import statistics
import sys
import tempfile

if __package__:
    from . import comparar_ocr as banco
else:
    import comparar_ocr as banco


VERSION = "sintetico-1"
TIPOS = ("factura", "agenda", "articulo", "bilingue", "tabla", "columnas", "carta", "inventario")
CONDICIONES = ("limpio", "reducido", "inclinado", "desenfoque", "sombra", "ruido")
CIFRAS = re.compile(r"[+-]?[0-9]+(?:[.,:/-][0-9]+)*%?")
CIUDADES = ("Lima", "Tacna", "Cusco", "Huánuco", "Iquitos", "Huaraz", "Cañete", "Piura")
NOMBRES = ("Inés", "Óscar", "María", "Andrés", "Ángela", "Mónica", "César", "Raúl")
APELLIDOS = ("Núñez", "Díaz", "Peña", "Muñoz", "León", "Valdés", "Ruiz", "Ríos")
ARTICULOS = ("lápices", "cuadernos", "carpetas", "reglas", "plumas", "cajas", "sobres", "libros")
TEMAS = ("la señal", "el ruido", "la presión", "la duración", "la energía", "la emisión")


@dataclass(frozen=True)
class Caso:
    doc: str
    tipo: str
    condicion: str
    grupo: str
    fuente: str
    titulo: str
    filas: tuple

    @property
    def referencia(self):
        # Tablas de izquierda a derecha por fila. Columnas de arriba abajo.
        filas = zip(*self.filas) if self.tipo == "columnas" else self.filas
        return " ".join([self.titulo] + [celda for fila in filas for celda in fila])


def crear(tipo, condicion, variante, fuente):
    doc = f"{tipo}-{condicion}-{variante}"
    r = random.Random(VERSION + doc)
    n = r.randint(10000, 99999)
    fecha = f"{r.randint(1, 28):02}/{r.randint(1, 12):02}/2026"
    ciudad = r.choice(CIUDADES)
    nombre = r.choice(NOMBRES) + " " + r.choice(APELLIDOS)
    a, b, c = r.sample(ARTICULOS, 3)
    x, y, z = r.sample(range(12, 95), 3)
    hora = f"{r.randint(8, 17):02}:{r.choice(('00', '15', '30', '45'))}"
    if tipo == "factura":
        titulo = f"Factura electrónica F-{n}"
        importe = x * (100 * y + z)
        texto = [f"Fecha de emisión {fecha}", f"Cliente {nombre}", f"Destino {ciudad}",
                 f"Cantidad {x} cajas de {a}", f"Precio unitario S/ {y},{z:02}",
                 f"Total S/ {importe // 100},{importe % 100:02}"]
    elif tipo == "agenda":
        titulo = f"Reunión de coordinación {n}"
        texto = [f"{ciudad}, {fecha}", f"Inicio a las {hora} en el salón {z}",
                 f"Responsable {nombre}", f"Participan {x} estudiantes de música.",
                 f"Traer {y} {a} y también {b}.", "¿Quién abrirá el salón?"]
    elif tipo == "articulo":
        titulo = f"Análisis de {r.choice(TEMAS)}"
        texto = [f"Estudio {n} en {ciudad}", f"Autoría de {nombre}",
                 f"Se midieron {x} muestras durante {y} días.",
                 f"El índice varió un {z},{x}% en el último mes.",
                 f"Media = {x}.{z} + {y}.05", "La hipótesis exige una segunda medición."]
    elif tipo == "bilingue":
        titulo = f"Shipping notice {n}"
        texto = [f"Delivery date {fecha}", f"Ship to {ciudad} at {hora}",
                 f"Please check all {x} boxes before signing.", f"Recibe {nombre}",
                 f"Hay {y} paquetes de {a}.", "Confirme la recepción por escrito."]
    elif tipo == "tabla":
        titulo = f"Movimientos de almacén {n}"
        texto = [("Artículo", "Entrada", "Salida", "Saldo")]
        for producto, cantidad in zip((a, b, c), (x, y, z)):
            baja = r.randint(1, cantidad - 1)
            texto.append((producto, str(cantidad), str(baja), str(cantidad - baja)))
    elif tipo == "columnas":
        titulo = f"Boletín regional {n}"
        texto = [("Primera sección", "Segunda sección"), (ciudad, nombre),
                 (f"Llegaron {x} cajas.", f"Pidió {y} {b}."),
                 (f"Contienen {a}.", f"Se entregan el {fecha}."),
                 ("El envío es urgente.", f"Quedan {z} {c}.")]
    elif tipo == "carta":
        titulo = f"Solicitud de envío {n}"
        texto = [f"{ciudad}, {fecha}", f"A la atención de {nombre}",
                 f"¿Podría enviar {x} {a} y {y} {b}?",
                 f"El miércoles abriremos a las {hora}.",
                 "Favor de verificar la dirección.", "Gracias por su colaboración."]
    elif tipo == "inventario":
        titulo = f"Registro de máquinas {n}"
        texto = [f"Sede {ciudad}", f"Serie O0I1-{x}B8-{z}S5", f"Próxima revisión {fecha}",
                 f"Umbral inferior -{x}.{z} V", f"Umbral superior +{y}.{x} V",
                 f"Técnico {nombre}"]
    else:
        raise ValueError(tipo)
    filas = tuple((f,) if isinstance(f, str) else f for f in texto)
    return Caso(doc, tipo, condicion, "desarrollo" if variante == 0 else "evaluacion",
                fuente, titulo, filas)


def casos(grupo):
    for i, tipo in enumerate(TIPOS):
        for j, condicion in enumerate(CONDICIONES):
            for k in range(5):
                caso = crear(tipo, condicion, k, (i + j + k) % 3)
                if grupo in ("todos", caso.grupo):
                    yield caso


def fuentes(carpeta):
    raiz = carpeta or (Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
                       if os.name == "nt" else Path("/usr/share/fonts/truetype/liberation2"))
    for nombres in (("arial.ttf", "times.ttf", "cour.ttf"),
                    ("LiberationSans-Regular.ttf", "LiberationSerif-Regular.ttf",
                     "LiberationMono-Regular.ttf")):
        rutas = [raiz / n for n in nombres]
        if all(f.is_file() for f in rutas):
            return rutas
    raise ValueError("faltan las tres fuentes Arial/Times/Courier o Liberation en --fuentes")


def renderizar(caso, tipografias, ruta):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont

    hoja = Image.new("L", (1000, 580), 255)
    dibujo = ImageDraw.Draw(hoja)
    fuente = str(tipografias[caso.fuente])

    def escribir(x, y, ancho, texto, tam):
        for pt in range(tam, 15, -1):
            # Fijar la composición del banco original. Pillow elige RAQM
            # automáticamente cuando encuentra sus bibliotecas en el PATH.
            letra = ImageFont.truetype(fuente, pt, layout_engine=ImageFont.Layout.BASIC)
            if dibujo.textlength(texto, font=letra) <= ancho:
                dibujo.text((x, y), texto, font=letra, fill=20)
                return
        raise ValueError(f"texto fuera del margen en {caso.doc}")

    escribir(60, 42, 880, caso.titulo, 42)
    for i, fila in enumerate(caso.filas):
        y = 128 + 65 * i
        ancho = 900 // len(fila)
        if caso.tipo == "tabla":
            dibujo.line((50, y - 8, 950, y - 8), fill=115, width=2)
        for j, celda in enumerate(fila):
            escribir(60 + ancho * j, y, ancho - 24, celda, 31)

    efecto = caso.condicion
    if efecto == "reducido":
        hoja = hoja.resize((450, 261), Image.Resampling.LANCZOS)
    elif efecto == "inclinado":
        hoja = hoja.rotate(4 if caso.doc[-1] in "023" else -4,
                           resample=Image.Resampling.BICUBIC, expand=True, fillcolor=255)
    elif efecto == "desenfoque":
        hoja = hoja.filter(ImageFilter.GaussianBlur(1.65))
    elif efecto == "sombra":
        gris = Image.linear_gradient("L").rotate(90).resize(hoja.size)
        hoja = Image.composite(hoja, hoja.point(lambda p: 90 + p * 0.23), gris)
    elif efecto == "ruido":
        r = random.Random(VERSION + caso.doc)
        ruido = Image.frombytes("L", hoja.size, r.randbytes(hoja.width * hoja.height))
        hoja = Image.blend(hoja, ruido, 0.32)
    elif efecto != "limpio":
        raise ValueError(efecto)
    hoja.save(ruta)
    return hoja.size


def evaluar(referencia, texto):
    normalizar = banco.ocr_eval.norm_acentos
    lev = banco.ocr_eval.lev
    ref, obtenido = normalizar(referencia), normalizar(texto)
    cambios = lev(ref, obtenido)
    palabras = ref.split()
    cifras, leidas = CIFRAS.findall(referencia), CIFRAS.findall(texto)
    return dict(chars_ref=len(ref), chars_salida=len(obtenido), distancia=cambios,
                cer_pct=round(100 * cambios / len(ref), 2), palabras_ref=len(palabras),
                cambios_palabras=lev(palabras, obtenido.split()), cifras_ref=len(cifras),
                cambios_cifras=lev(cifras, leidas), cifras_exactas=cifras == leidas)


def evaluar_caso(caso, texto):
    m = evaluar(caso.referencia, texto)
    if caso.tipo == "columnas":
        # Diagnóstico de orden de lectura, sin sustituir la referencia principal.
        por_filas = " ".join([caso.titulo] + [s for f in caso.filas for s in f])
        m["distancia_por_filas"] = evaluar(por_filas, texto)["distancia"]
    return m


def agrupar(filas, indice):
    grupos = defaultdict(list)
    for fila in filas:
        caso = indice[fila["doc"]]
        for llave in ("total", caso.tipo, caso.condicion, caso.grupo):
            grupos[llave].extend(fila["mediciones"])
    salida = {}
    for llave, lecturas in grupos.items():
        def media(campo, divisor):
            return round(100 * statistics.mean(m[campo] / m[divisor] for m in lecturas), 2)

        salida[llave] = dict(lecturas=len(lecturas), cer_pct=media("distancia", "chars_ref"),
                             wer_pct=media("cambios_palabras", "palabras_ref"),
                             error_cifras_pct=media("cambios_cifras", "cifras_ref"),
                             lecturas_cifras_exactas=sum(m["cifras_exactas"] for m in lecturas))
        if llave == "columnas":
            salida[llave]["cer_por_filas_pct"] = media("distancia_por_filas", "chars_ref")
    return salida


def ejecutar(args):
    from PIL import __version__ as pillow, features

    fuentes_usadas = fuentes(args.fuentes)
    indice = {c.doc: c for c in casos(args.grupo) if not args.tipo or c.tipo == args.tipo}
    referencias = {k: c.referencia for k, c in indice.items()}
    muestras = []
    with tempfile.TemporaryDirectory(prefix="filex-banco-") as tmp:
        base = Path(tmp)
        for doc, caso in indice.items():
            ruta = base / (doc + ".png")
            ancho, alto = renderizar(caso, fuentes_usadas, ruta)
            muestras.append(dict(doc=doc, familia=caso.tipo, condicion=caso.condicion,
                                 grupo=caso.grupo, fuente=caso.fuente, ancho=ancho, alto=alto,
                                 sha256=hashlib.sha256(ruta.read_bytes()).hexdigest(),
                                 referencia_sha256=hashlib.sha256(referencias[doc].encode()).hexdigest()))
        if len({m["referencia_sha256"] for m in muestras}) != len(muestras):
            raise ValueError("referencia repetida en el banco")
        muestras.sort(key=lambda m: -(m["ancho"] * m["alto"]))
        resultados = []
        for motor in args.motor:
            python = banco.ocr.python_ocr(motor, args.dispositivo)
            resultado = banco.medir(motor, python, base, muestras, args.repeticiones,
                                    args.dispositivo, args.esperar_gpu,
                                    evaluar=lambda m, texto: evaluar_caso(indice[m["doc"]], texto))
            if resultado["completo"]:
                resultado["grupos"] = agrupar(resultado["filas"], indice)
            resultados.append(resultado)
    return dict(banco=VERSION, grupo=args.grupo, tipo=args.tipo, metrica="acentos",
                repeticiones=args.repeticiones, pillow=pillow, freetype=features.version("freetype2"),
                composicion="BASIC",
                fuentes=[dict(nombre=f.name, sha256=hashlib.sha256(f.read_bytes()).hexdigest())
                         for f in fuentes_usadas], muestras=muestras, resultados=resultados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--grupo", choices=("desarrollo", "evaluacion", "todos"), default="desarrollo")
    p.add_argument("--tipo", choices=TIPOS, help="Limitar a una de las ocho familias")
    p.add_argument("--motor", action="append", required=True, choices=tuple(banco.ocr.ENTORNOS))
    p.add_argument("--dispositivo", choices=("cpu", "cuda"), default="cpu")
    p.add_argument("--repeticiones", type=int, default=1)
    p.add_argument("--esperar-gpu", type=int, default=0, metavar="SEGUNDOS")
    p.add_argument("--fuentes", type=Path)
    args = p.parse_args()
    if len(set(args.motor)) != len(args.motor) or not set(args.motor) <= set(
            banco.PROVEEDORES[args.dispositivo]):
        p.error("motor duplicado o incompatible con el dispositivo")
    if len(args.motor) > 1 and os.environ.get("FILEX_PY_OCR"):
        p.error("desactiva FILEX_PY_OCR para usar entornos independientes")
    if args.repeticiones < 1 or not 0 <= args.esperar_gpu <= 86400 or (
            args.esperar_gpu and args.dispositivo != "cuda"):
        p.error("repeticiones o tiempo de espera incompatibles")
    try:
        informe = ejecutar(args)
    except ImportError:
        p.error("usa el Python del entorno de RapidOCR con Pillow instalado")
    except (OSError, ValueError) as exc:
        p.error(str(exc))
    print(json.dumps(informe, ensure_ascii=True, indent=2))
    return 0 if all(r["completo"] for r in informe["resultados"]) else 1


if __name__ == "__main__":
    sys.exit(main())
