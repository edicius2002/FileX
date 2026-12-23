#!/usr/bin/env python3
"""Comprobaciones de integridad del repositorio. Biblioteca estándar, sin
dependencias — la misma decisión que `pyproject.toml` toma para `filex`.

    python3 ci/integridad.py            # todas
    python3 ci/integridad.py --lista    # qué comprueba y por qué
    python3 ci/integridad.py citas      # sólo una

**Cada comprobación sale de un defecto REAL, encontrado a mano el 01/09.** No
hay ninguna inventada «por si acaso»: las ocho de este fichero son las ocho que
un barrido manual destapó, y el barrido costó una tarde. Ése es el punto —
encontrarlas a mano no escala, y el repositorio ya demostró que un defecto
documental sobrevive **nueve días** si nadie lo busca a propósito.

Dos severidades, y la diferencia importa:

- `FALLO`  rompe la CI. Es algo que hoy está bien y no puede empeorar.
- `AVISO`  informa y **no** rompe. Es algo que hoy ya está mal y cuyo arreglo
           es trabajo, no un `sed`. Un aviso que se queda en aviso para siempre
           es deuda que al menos está contada.

Poner en `FALLO` algo que ya falla deja la CI roja desde el primer día, y una
CI que siempre está roja no la mira nadie: es la trampa 51 —un umbral generoso
no es más seguro, es una regresión con mejor pinta— aplicada al propio arnés.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ESTADO = RAIZ / "ESTADO-Y-REPARTO.md"
CLAUDE = RAIZ / "CLAUDE.md"
LEEME = RAIZ / "README.md"

# Directorios que no son contenido del repositorio.
EXCLUIDOS = {".git", "repos", ".ccb", "node_modules", ".claude"}

VERDE, ROJO, AMBAR, GRIS, FIN = (
    ("\033[32m", "\033[31m", "\033[33m", "\033[90m", "\033[0m")
    if sys.stdout.isatty() and os.name != "nt" else ("", "", "", "", "")
)

_COMPROBACIONES = []


def comprobacion(nombre, porque, severidad="FALLO"):
    def envoltorio(f):
        _COMPROBACIONES.append((nombre, porque, severidad, f))
        return f
    return envoltorio


def _md():
    """Los .md VERSIONADOS, y sale de `git ls-files`, no de un `rglob`.

    Recorrer el árbol entero tarda minutos —`repos/` son clones y los venvs
    pesan gigas— y además metería en la comprobación ficheros que no son del
    repositorio. Lo que se comprueba es lo que se publica."""
    for rel in _git("ls-files", "-z", "*.md").stdout.split("\x00"):
        if not rel:
            continue
        if EXCLUIDOS & set(pathlib.PurePosixPath(rel).parts):
            continue
        p = RAIZ / rel
        if p.exists():
            yield p


def _git(*args):
    return subprocess.run(("git",) + args, cwd=RAIZ, capture_output=True,
                          text=True, errors="replace")


# --------------------------------------------------------------- trinquete --

HEREDADO = RAIZ / "ci" / "heredado.json"


def _evidencia():
    """Rutas cuyo contenido binario es evidencia forense IRREPRODUCIBLE.

    No es una lista de perdon: cada linea exige un motivo y el documento que lo
    sostiene, y sin motivo la linea no cuenta. La regla §6 —«no versiones
    salidas binarias regenerables»— tiene la palabra *regenerables* dentro, y
    `bench/salidas-competidores/MANIFIESTO-retirado.md` dice literalmente que
    esos contenedores «cambian de version, asi que sus fallos no se regeneran».
    Borrarlos destruiria la evidencia de la tesis central del proyecto."""
    f = RAIZ / "ci" / "evidencia-irreproducible.txt"
    fuera = []
    if f.exists():
        for linea in f.read_text(encoding="utf-8").splitlines():
            linea = linea.split("#")[0].strip()
            if linea and len(linea.split(None, 1)) == 2:
                fuera.append(linea.split(None, 1)[0])
    return fuera


def _heredado():
    import json
    if not HEREDADO.exists():
        return {}
    return json.loads(HEREDADO.read_text(encoding="utf-8"))


def _trinquete(clave, actuales, unidad):
    """Compara contra la deuda CONGELADA, no contra cero.

    El repositorio llega a la CI con deuda ya contraída: 10 binarios sueltos y
    20 directorios de salidas sin `MANIFIESTO.md`. Poner esas dos en `FALLO`
    contra cero deja la CI roja el primer día, y una CI siempre roja no la mira
    nadie —trampa 51: un umbral generoso no es más seguro, es una regresión con
    mejor pinta—. Pero dejarlas en `AVISO` para siempre es peor: la deuda deja
    de contarse y crece sin que nadie lo note.

    El trinquete hace las dos cosas y sólo aprieta:

    - lo que ya estaba **no rompe**, pero sale contado en cada pasada;
    - lo **NUEVO** rompe, siempre;
    - lo **ARREGLADO** rompe también, y pide encoger la lista. Sin esta tercera
      mitad el trinquete se afloja solo: alguien arregla un fichero, la lista
      sigue perdonándolo, y el hueco queda disponible para el siguiente.
    """
    base = set(_heredado().get(clave, []))
    actuales = set(actuales)
    nuevos = sorted(actuales - base)
    resueltos = sorted(base - actuales)

    problemas = []
    if nuevos:
        problemas += ["NUEVO: %s" % x for x in nuevos]
    if resueltos:
        problemas += ["ARREGLADO, quítalo de ci/heredado.json: %s" % x
                      for x in resueltos]
    detalle = "%d %s heredados · %d nuevos · %d arreglados" % (
        len(actuales & base), unidad, len(nuevos), len(resueltos))
    return not problemas, detalle, problemas


# ---------------------------------------------------------------- 1. citas --

def _ajenas():
    """Hashes que NO son de este repositorio y por eso no tienen que resolver."""
    f = RAIZ / "ci" / "citas-ajenas.txt"
    fuera = {}
    if f.exists():
        for linea in f.read_text(encoding="utf-8").splitlines():
            linea = linea.split("#")[0].strip()
            if linea:
                partes = linea.split(None, 1)
                fuera[partes[0].lower()] = partes[1] if len(partes) > 1 else ""
    return fuera


@comprobacion(
    "citas",
    "El filter-repo del 31/08 mató 16 citas de hash en 9 ficheros y NO hubo un "
    "solo error: un hash muerto se lee igual que uno vivo.",
)
def citas():
    # Dos formas, y la segunda se anadio el 04/09 porque FALTABA: el patron
    # original exige la palabra «commit» PEGADA al hash entrecomillado, asi que
    # `git show 23b8d3c:FICHERO.md` no se miraba — y ese hash llevaba muerto
    # desde que se borraron las ramas `ccb/w*`. La comprobacion publicaba
    # «0 muertas» con dos citas muertas delante. Es la trampa 120, y su leccion
    # general: cuando una comprobacion nace de un incidente, el patron que se le
    # escribe describe ESE incidente y no la clase entera.
    #
    # No se amplia mas, y esta medido por que: buscar todo [0-9a-f]{7,40} marca
    # `sha256`, `md5` y componentes de huella —la trampa 102 ya lo pago, con una
    # sonda que dio «243 hashes, 0 vivos»—. Y la tabla vieja->nueva de
    # `salidas-publicacion/MANIFIESTO.md` queda fuera A PROPOSITO: alli el hash
    # muerto esta declarado como muerto, que es justo lo que ese fichero es.
    patron = re.compile(
        r"(?:commit|revisi[oó]n)e?s? +`([0-9a-f]{7,40})`"
        r"|git +(?:show|log|diff) +`?([0-9a-f]{7,40})`?", re.I)
    ajenas = _ajenas()
    muertas, vivas, saltadas = [], 0, 0
    for p in _md():
        for n, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for grupos in patron.findall(linea):
                h = grupos[0] or grupos[1]
                if h.lower() in ajenas:
                    saltadas += 1
                    continue
                if _git("cat-file", "-e", h).returncode == 0:
                    vivas += 1
                else:
                    muertas.append("%s:%d  `%s`" % (p.relative_to(RAIZ), n, h))
    detalle = "%d vivas · %d ajenas declaradas · %d muertas" % (
        vivas, saltadas, len(muertas))
    return not muertas, detalle, muertas


# ----------------------------------------------------------- 2. inventario --

_FILA = re.compile(r"^\| (~~)?\*\*[ABCN][0-9]+")


def _seccion_3():
    dentro, filas = False, []
    for linea in ESTADO.read_text(encoding="utf-8").splitlines():
        if linea.startswith("## 3. Open work inventory"):
            dentro = True
            continue
        if linea.startswith("## 4. Work allocation"):
            break
        if dentro:
            filas.append(linea)
    return filas


@comprobacion(
    "inventario",
    "El recuento declarado en §3 y el que da el grep tienen que coincidir. La "
    "línea estuvo TRES DÍAS diciendo 95 filas con la leyenda diciendo 107.",
)
def inventario():
    filas = [l for l in _seccion_3() if _FILA.match(l)]
    cuenta = {e: 0 for e in "🔴🟡🟢⚫"}
    for l in filas:
        for e in re.findall(r"🔴|🟡|🟢|⚫", l):
            cuenta[e] += 1
    medido = "%d ⚫ · %d 🔴 · %d 🟡 · %d 🟢" % (
        cuenta["⚫"], cuenta["🔴"], cuenta["🟡"], cuenta["🟢"])

    texto = ESTADO.read_text(encoding="utf-8")
    m = re.search(r"Expected count: `([^`]+)` across \*\*(\d+)\*\* rows", texto)
    if not m:
        return False, "Missing the expected inventory count", []
    if not filas:
        return False, "Missing inventory rows in section 3", []
    declarado, filas_declaradas = m.group(1), int(m.group(2))

    problemas = []
    if declarado != medido:
        problemas.append("declara `%s` y mide `%s`" % (declarado, medido))
    if filas_declaradas != len(filas):
        problemas.append("declara %d filas y hay %d" % (filas_declaradas, len(filas)))
    return not problemas, "%s sobre %d filas" % (medido, len(filas)), problemas


@comprobacion(
    "un-emoji-por-fila",
    "Una fila = un identificador = exactamente un emoji de estado. Sin esto el "
    "grep no significa nada, que es como estaba antes del barrido del 23/08.",
)
def un_emoji_por_fila():
    malas = []
    for l in [l for l in _seccion_3() if _FILA.match(l)]:
        n = len(re.findall(r"🔴|🟡|🟢|⚫", l))
        if n != 1:
            malas.append("%d emojis: %s" % (n, l[:110]))
    return not malas, "%d filas, todas con un emoji" % len(
        [l for l in _seccion_3() if _FILA.match(l)]), malas


# -------------------------------------------------------------- 3. trampas --

@comprobacion(
    "trampas",
    "El número de trampas se cita en tres sitios. §10 de ESTADO decía 24 con "
    "102 en el fichero: setenta y ocho de desfase, y nadie lo vio.",
)
def trampas():
    numeros = [int(m) for m in re.findall(r"^(\d+)\. ", CLAUDE.read_text(encoding="utf-8"),
                                          re.M)]
    if not numeros:
        return False, "no encuentro trampas numeradas en CLAUDE.md", []
    ultima = max(numeros)
    problemas = []

    # Las trampas se numeran sin huecos y sin repetir: renumerar desplaza citas
    # de ocho documentos, y este fichero ya lo pagó una vez el 22/08.
    faltan = sorted(set(range(1, ultima + 1)) - set(numeros))
    repes = sorted({n for n in numeros if numeros.count(n) > 1})
    if faltan:
        problemas.append("huecos en la numeración: %s" % faltan)
    if repes:
        problemas.append("números repetidos: %s" % repes)

    # TODOS los .md versionados, no solo README y ESTADO — ampliado el 04/09.
    # `CONTRIBUTING.md` decia «las **107 trampas ya pagadas**» con doce de
    # diferencia y nadie lo veia, porque la comprobacion solo miraba dos ficheros
    # y ademas el patron viejo no toleraba que la negrita abarcara la palabra.
    #
    # El patron exige «ya pagadas», y eso NO es decoracion: sin ese anclaje,
    # `saturacion-herramientas.md` marca dos veces con «las 28 trampas DEL
    # EXPERIMENTO», que es otro sentido de la palabra. MEDIDO: con el anclaje,
    # 0 falsos positivos; sin el, 2. Es la trampa 106 —un umbral generoso no es
    # mas seguro— en su version barata: aqui solo costaba un rojo, no un borrado.
    cita = re.compile(r"\b(?:the\s+|las\s+)?\*{0,2}(\d+)\*{0,2}\s+"
                      r"(?:documented pitfalls|trampas ya pagadas)\b", re.I)
    for fichero in _md():
        for n in cita.findall(fichero.read_text(encoding="utf-8")):
            if int(n) != ultima:
                problemas.append("%s cita %s trampas y hay %d"
                                 % (fichero.relative_to(RAIZ), n, ultima))
    return not problemas, "%d trampas, sin huecos" % ultima, problemas


# ------------------------------------------------------------- 4. informes --

@comprobacion(
    "informes-registrados",
    "Siete informes no figuraban en la tabla de §1, entre ellos el resultado de "
    "la ronda 2. Un inventario que no registra el trabajo hecho hace que el "
    "proyecto se planifique como si no existiera.",
)
def informes_registrados():
    # DOS defectos que encontró worker11 el 04/09 y verificó el maestro, y los dos
    # son de esta comprobación, no de su objeto:
    #
    # (a) Salía de `glob`, no de `git ls-files`. Es la trampa 104 sin corregir
    #     justo aquí, mientras sus dos vecinas -`_md()` y `manifiestos`- ya la
    #     habían pagado: contaba informes sin commitear y se perdía los
    #     versionados que no estuvieran en el disco de quien la corre.
    # (b) El detalle decía SIEMPRE «todos citados», incluso con `fuera` lleno.
    #     Un recuento honesto con una nota falsa al lado -la trampa 44- dentro
    #     del fichero que existe para comprobar esas cosas.
    texto = ESTADO.read_text(encoding="utf-8")
    informes = sorted(p for p in _md() if p.parent == RAIZ / "bench")
    fuera = [p.name for p in informes if p.name not in texto]
    estado = "todos citados" if not fuera else "%d SIN citar" % len(fuera)
    return not fuera, "%d informes, %s" % (len(informes), estado), fuera


@comprobacion(
    "manifiestos",
    "Regla §6: si generas salidas, borra las grandes y deja un MANIFIESTO.md "
    "con la orden exacta que las reproduce. Sin él, un activo podado parece un "
    "bloqueo — la trampa 95, que es más cara que un falso rojo.",
)
def manifiestos():
    # Sale de `git ls-files`, no de `glob`: un directorio que sólo contiene
    # otro vacío EXISTE en mi disco y NO existe en un clon, porque git no
    # versiona directorios vacíos. Midiendo el árbol de trabajo, el trinquete
    # daba `bench/salidas-marker` por arreglado en el runner y rompía la CI.
    # Lo que se comprueba es lo que se publica -- la misma corrección que `_md()`.
    versionados, con_manifiesto = set(), set()
    for rel in _git("ls-files", "-z", "bench/salidas-*").stdout.split("\x00"):
        if not rel:
            continue
        partes = rel.split("/")
        if len(partes) < 2:
            continue
        d = "%s/%s" % (partes[0], partes[1])
        versionados.add(d)
        # `MANIFIESTO*.md`, no el nombre exacto: `salidas-competidores` tiene un
        # `MANIFIESTO-retirado.md` y `salidas-ocrmypdf` un `MANIFIESTO-img.md`,
        # los dos escritos a proposito y los dos invisibles para una comparacion
        # de igualdad. La comprobacion daba DOS falsos positivos por exigir un
        # nombre en vez de una funcion.
        hoja = rel[len(d) + 1:]
        if "/" not in hoja and hoja.startswith("MANIFIESTO") and hoja.endswith(".md"):
            con_manifiesto.add(d)
    sin = sorted(versionados - con_manifiesto)
    return _trinquete("manifiestos", sin, "sin MANIFIESTO")


# ---------------------------------------------------------------- 5. peso ---

@comprobacion(
    "secretos",
    "Borrar el historial no borra el residuo de la herramienta que lo borró: "
    "fast-export.original conservaba las 48 ocurrencias de la credencial "
    "dentro de .git. Trampa 102.",
)
def secretos():
    patrones = [re.compile(p) for p in (
        r"FileXBench\w+",
        r"(?i)(password|contrase[nñ]a|token|api[_-]?key)\s*[:=]\s*[\"']?[A-Za-z0-9_\-]{12,}",
    )]
    # Lo que el propio repositorio declara como redactado no es un secreto.
    permitido = re.compile(r"REDACTADA|<secreto>|xxx|CAMBIAME|\.\.\.")
    hallazgos = []
    r = _git("ls-files", "-z")
    for rel in r.stdout.split("\0"):
        if not rel or rel.endswith((".png", ".jpg", ".pdf", ".gif", ".zip")):
            continue
        p = RAIZ / rel
        try:
            texto = p.read_text(encoding="utf-8", errors="strict")
        except (UnicodeDecodeError, OSError):
            continue
        for n, linea in enumerate(texto.splitlines(), 1):
            if permitido.search(linea):
                continue
            for pat in patrones:
                if pat.search(linea):
                    hallazgos.append("%s:%d" % (rel, n))
                    break
    return not hallazgos, "%d hallazgos" % len(hallazgos), hallazgos[:20]


@comprobacion(
    "binarios",
    "El repositorio ya pagó una vez este error: 986 MB de pack, 99,9 % binario. "
    "Las salidas regenerables no se versionan; el corpus va en LFS.",
)
def binarios():
    TOPE = 512 * 1024
    lfs = set()
    r = _git("lfs", "ls-files", "-n")
    if r.returncode == 0:
        lfs = {l.strip() for l in r.stdout.splitlines() if l.strip()}
    # Hay binarios que NO son «salidas regenerables» y por tanto la regla §6 no
    # les aplica: son evidencia forense de software de terceros que cambia de
    # versión. Se declaran uno a uno en `ci/evidencia-irreproducible.txt`, con su
    # motivo y el documento que lo sostiene. Es lo contrario de ampliar el
    # umbral: la lista no perdona, EXIGE una razón escrita.
    evidencia = _evidencia()
    gordos = []
    for rel in _git("ls-files", "-z").stdout.split("\0"):
        if not rel or rel in lfs:
            continue
        if any(rel.startswith(x) for x in evidencia):
            continue
        p = RAIZ / rel
        try:
            if p.stat().st_size > TOPE and b"\0" in p.open("rb").read(8192):
                gordos.append(rel)
        except OSError:
            continue
    ok, detalle, problemas = _trinquete("binarios", gordos, "binarios sueltos")
    return ok, "%s · %d rutas declaradas evidencia" % (detalle, len(evidencia)), problemas


# ---------------------------------------------------------------- 6. curso --

@comprobacion(
    "en-curso",
    "Tres cabeceras seguían diciendo «en curso», y la nota «hay un agente "
    "escribiéndolo ahora» de phys-multimotor.md sobrevivió NUEVE DÍAS al "
    "agente. Trampa 44: una nota falsa al lado de un campo honesto.",
    severidad="AVISO",
)
def en_curso():
    patron = re.compile(r"(?i)^#{2,4} .*\b(en curso|in progress)\b")
    abiertas = []
    for p in _md():
        for n, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if patron.match(linea):
                abiertas.append("%s:%d  %s" % (p.relative_to(RAIZ), n, linea[:80]))
    return not abiertas, "%d cabeceras «en curso»" % len(abiertas), abiertas


# ------------------------------------------------------------------- main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("solo", nargs="*", help="nombres de comprobación a ejecutar")
    ap.add_argument("--lista", action="store_true", help="qué comprueba y por qué")
    args = ap.parse_args()

    if args.lista:
        for nombre, porque, sev, _ in _COMPROBACIONES:
            print("%s%-22s%s [%s]\n    %s\n" % (VERDE, nombre, FIN, sev, porque))
        return 0

    pendientes = [c for c in _COMPROBACIONES
                  if not args.solo or c[0] in args.solo]
    if args.solo and not pendientes:
        print("no hay ninguna comprobación llamada %s" % args.solo, file=sys.stderr)
        return 2

    rotas, avisadas = [], []
    for nombre, _porque, severidad, f in pendientes:
        try:
            ok, detalle, problemas = f()
        except Exception as e:                                   # noqa: BLE001
            ok, detalle, problemas = False, "la comprobación reventó", [repr(e)]
        if ok:
            print("%s  OK  %s%-22s%s %s" % (VERDE, FIN, nombre, GRIS, detalle) + FIN)
        else:
            marca, color = ((" AVISO", AMBAR) if severidad == "AVISO"
                            else ("  MAL ", ROJO))
            print("%s%s%s %-22s %s" % (color, marca, FIN, nombre, detalle))
            for x in problemas[:12]:
                print("        %s%s%s" % (GRIS, x, FIN))
            if len(problemas) > 12:
                print("        %s… y %d más%s" % (GRIS, len(problemas) - 12, FIN))
            (avisadas if severidad == "AVISO" else rotas).append(nombre)

    print()
    if rotas:
        print("%sFALLA:%s %s" % (ROJO, FIN, ", ".join(rotas)))
    if avisadas:
        print("%sAVISA:%s %s  (no rompe la CI: es deuda contada, no regresión)"
              % (AMBAR, FIN, ", ".join(avisadas)))
    if not rotas and not avisadas:
        print("%sTodo en orden.%s" % (VERDE, FIN))
    return 1 if rotas else 0


if __name__ == "__main__":
    sys.exit(main())
