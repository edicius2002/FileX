"""El grafo de conversión, con COSTE POR ARISTA.

La tesis del hito 1, tal como la fija `PLAN-ORQUESTADOR.md` §7:

    «Resuelve un destino en 2 saltos **y explica por qué rechaza un camino que
    rasteriza** cuando el destino admite texto. Lo segundo es lo que demuestra
    de verdad la tesis: **alcanzar es fácil, elegir bien no.**»

Por eso `camino()` no devuelve solo el camino: devuelve también los que
**descartó y por qué**. Un grafo que solo dice «sí, se puede» no vale más que la
tabla de un competidor.

**La arista mínima viable es `(origen, destino, motor, parametrización, build)`**
— MEDIDO por dos carriles independientes (`bench/aristas-nominales.md` §9.2 y
`bench/invocacion-aristas.md` §3.2):

* `svg→png` con `magick` es **real en Windows y nominal (rc=1) en el Debian del
  contenedor** — decide el `build`.
* `epub→pdf` es **real con Calibre y nominal con LibreOffice** — decide el motor.
* De las 33 semiaristas de salida muertas de ffmpeg, **19 son codificadores no
  compilados** (build) y **8 son parametrización**.

Una tabla `(origen, destino)` miente en alguna máquina. Por eso `Arista` lleva
las cinco.
"""

from __future__ import annotations

import heapq
from collections import deque
from dataclasses import dataclass, field

from . import formatos

#: Estados de una arista. **Solo `real` significa «se ejecutó y salió bien».**
#: El 41,0 % de las aristas que los catálogos declaran no existen: declarar
#: `nominal` como si fuera `real` es el fallo central del sector.
REAL = "real"
NOMINAL = "nominal"
SIN_SONDEAR = "sin_sondear"
MAX_SALTOS = 4

# FFmpeg genera GIF animado al convertir vídeo. ImageMagick escribe un PNG
# o BMP por fotograma y no existe la salida única que exige el contrato G1.
# Evitar también rodeos como GIF → JPEG → PNG, que aplanan toda la animación.
_SALIDAS_POR_FOTOGRAMA = {"png", "bmp"}


def _es_video(ext: str) -> bool:
    f = formatos.formato(ext)
    return f is not None and f.categoria == "video"


@dataclass(frozen=True)
class Arista:
    origen: str
    destino: str
    motor: str
    parametrizacion: str = "por_defecto"
    build: str = ""
    estado: str = SIN_SONDEAR
    #: Coste base del salto. Adimensional y comparable solo dentro del grafo.
    coste: float = 1.0
    #: ¿Este salto convierte texto en píxeles?
    rasteriza: bool = False
    #: Referencia a la medición que respalda la arista.
    evidencia: str = ""

    @property
    def clave(self) -> tuple:
        return (self.origen, self.destino, self.motor, self.parametrizacion, self.build)

    def __str__(self) -> str:
        return f"{self.origen}→{self.destino} [{self.motor}]"


@dataclass
class Paso:
    arista: Arista


@dataclass
class Camino:
    pasos: list[Paso] = field(default_factory=list)
    coste: float = 0.0

    @property
    def saltos(self) -> int:
        return len(self.pasos)

    @property
    def formatos(self) -> list[str]:
        if not self.pasos:
            return []
        return [self.pasos[0].arista.origen] + [p.arista.destino for p in self.pasos]

    @property
    def rasteriza(self) -> bool:
        return any(p.arista.rasteriza for p in self.pasos)

    @property
    def intermedios_con_perdida(self) -> list[str]:
        """El origen ya existe y el destino final lo ha pedido el usuario.

        Solo cuentan las codificaciones intermedias. Así mp4→mp3 no paga
        penalización, pero mp4→mp3→wav sí, aunque WAV sea sin pérdida.
        """
        return [p.arista.destino for p in self.pasos[:-1]
                if (f := formatos.formato(p.arista.destino)) and f.perdida]

    @property
    def riesgos_intermedios(self) -> list[str]:
        """Riesgos que dependen del adaptador y del contenido de la fuente.

        FFmpeg escribe WAV en PCM16 y FLAC con muestras enteras. Al renderizar
        el PDF de una imagen, Ghostscript devuelve RGB de 8 bits. Pueden alterar
        muestras aunque el formato intermedio admita más precisión.
        """
        riesgos = []
        epub_de_calibre = False
        for actual, siguiente in zip(self.pasos, self.pasos[1:]):
            a, b = actual.arista, siguiente.arista
            # La portada puede quedar como referencia en Markdown incluso
            # pasando por HTML o DOCX (PLAN-RONDAS.md, alternativas hacia PPTX).
            if a.motor == "doc_calibre" and a.destino == "epub":
                epub_de_calibre = True
                if b.motor == "doc_pandoc" and b.destino == "docx":
                    riesgos.append("Pandoc puede repetir el título y el autor del EPUB "
                                   "de Calibre en el cuerpo del DOCX")
            # Una presentación desde un libro existente necesita las imágenes
            # del EPUB. Fabricar ese libro solo para pasar a PPTX puede añadir
            # una portada gráfica que no estaba en el documento.
            if (a.destino == "epub" and a.origen not in ("azw3", "mobi")
                    and b.motor == "doc_pandoc" and b.destino == "pptx"):
                riesgos.append("el EPUB intermedio puede añadir una portada gráfica a la presentación")
            if (a.motor == "doc_pandoc" and (a.origen, a.destino) == ("epub", "pptx")
                    and b.destino != "odp"):
                riesgos.append("la primera diapositiva puede contener solo la portada gráfica del EPUB")
            if a.destino == "txt" and a.origen == "epub":
                riesgos.append("el texto plano intermedio pierde el formato y las imágenes del libro")
            if (epub_de_calibre and a.motor == "doc_pandoc" and a.origen == "epub"
                    and a.destino in ("html", "md") and b.destino == "odt"):
                riesgos.append("el HTML o Markdown intermedio puede separar las imágenes del "
                               "libro y repetir los metadatos al crear el ODT")
            if (a.motor == b.motor == "doc_pandoc" and a.destino == "html"
                    and b.destino == "epub"):
                riesgos.append("Pandoc puede repetir el título del HTML intermedio "
                               "en el cuerpo del EPUB")
            if epub_de_calibre and b.motor == "doc_pandoc" and (b.origen, b.destino) == ("md", "pptx"):
                if self.pasos[0].arista.origen == "txt":
                    riesgos.append("Calibre puede añadir una portada al texto de la presentación")
                riesgos.append("Pandoc puede fallar al crear PPTX si Markdown referencia "
                               "imágenes del EPUB de Calibre que no se trasladaron")
            # Un TIFF posterior al PNG ya no recupera las otras páginas.
            if (a.motor == "ghostscript" and a.origen == "pdf" and a.destino in ("png", "jpg")
                    and self.pasos[-1].arista.destino in ("ico", "bmp")):
                riesgos.append("al pasar de PDF a una imagen intermedia de una sola página "
                               "pueden perderse las páginas siguientes")
            if a.motor == "ffmpeg" and a.destino == "wav":
                riesgos.append("FFmpeg limita el WAV intermedio a 16 bits")
            elif a.motor == "ffmpeg" and a.destino == "flac":
                riesgos.append("FFmpeg puede redondear muestras flotantes al pasar por FLAC")
            elif a.destino == "pdf" and b.motor == "ghostscript" and b.rasteriza:
                origen = formatos.formato(a.origen)
                if origen and origen.categoria == "imagen":
                    riesgos.append("renderizar el PDF intermedio puede perder alfa y profundidad")
        return riesgos

    def __str__(self) -> str:
        return " → ".join(self.formatos) + "".join(
            f"\n    {i+1}. {p.arista}" for i, p in enumerate(self.pasos)
        )


@dataclass
class Decision:
    """Lo que el grafo decidió, con lo que descartó. Ninguna de las dos sobra."""

    camino: Camino | None
    rechazados: list[tuple[Camino, str]] = field(default_factory=list)
    motivo: str = ""          # por qué NO hay camino, cuando no lo hay
    aviso: str = ""           # hay camino, pero cuesta algo que hay que decir

    @property
    def hay(self) -> bool:
        return self.camino is not None


#: Cuánto se penaliza rasterizar hacia un destino que admite texto.
#: No es un número medido: es una POLÍTICA, y por eso está aquí arriba con su
#: nombre en vez de escondida en una comparación. Lo que sí está medido es que
#: la pérdida existe y es total: `resvg` entrega 0,00 % de tinta donde Inkscape
#: pone 14,02 % (`bench/aristas-nominales.md` §8.2).
PENALIZACION_RASTERIZAR = 1000.0

#: Coste por cada intermedio con pérdida en el coste publicado del camino.
PENALIZACION_PERDIDA = 4.0


class Grafo:
    def __init__(self, aristas: list[Arista] | None = None) -> None:
        self._por_origen: dict[str, list[Arista]] = {}
        self.aristas: list[Arista] = []
        for a in aristas or []:
            self.añadir(a)

    def añadir(self, a: Arista) -> None:
        self.aristas.append(a)
        self._por_origen.setdefault(a.origen, []).append(a)

    def desde(self, ext: str) -> list[Arista]:
        return self._por_origen.get(formatos.normaliza(ext), [])

    def destinos(self, ext: str) -> list[str]:
        """Destinos directos que el planificador puede intentar."""
        o = formatos.normaliza(ext)
        return sorted({a.destino for a in self.desde(o)
                       if a.estado != NOMINAL and a.destino != o})

    def _distancias(self, origen: str, *, sin_gif: bool = False) -> dict[str, int]:
        """Mínimo de saltos por destino sin enumerar todas las alternativas."""
        distancias = {origen: 0}
        frente = deque([origen])
        while frente:
            actual = frente.popleft()
            for d in self.destinos(actual):
                if sin_gif and d == "gif":
                    continue
                if d not in distancias:
                    distancias[d] = distancias[actual] + 1
                    frente.append(d)
        if not sin_gif and _es_video(origen) and "gif" in distancias:
            alternativas = self._distancias(origen, sin_gif=True)
            for destino in _SALIDAS_POR_FOTOGRAMA:
                distancias.pop(destino, None)
                if destino in alternativas:
                    distancias[destino] = alternativas[destino]
        return distancias

    def alcanzables(self, ext: str, *, max_saltos: int = MAX_SALTOS) -> list[str]:
        distancias = self._distancias(formatos.normaliza(ext))
        return sorted(d for d, n in distancias.items() if 0 < n <= max_saltos)

    # ------------------------------------------------------------ búsqueda

    def _coste_paso(self, a: Arista, conservar_texto: bool) -> float:
        c = a.coste
        if a.rasteriza and conservar_texto:
            # Rasterizar es barato en tiempo y carísimo en información. Un grafo
            # que solo mide saltos elige justo el camino que destruye el texto.
            c += PENALIZACION_RASTERIZAR
        if a.estado == NOMINAL:
            # Una arista que se sondeó y NO funcionó no se usa. Punto.
            c += float("inf")
        elif a.estado == SIN_SONDEAR:
            # A igual fidelidad se favorecen las aristas ya medidas.
            c += 2.0
        return c

    #: Tope de expansiones de la enumeración. Un grafo de conversión completo
    #: tendrá miles de aristas y buscar «todos los caminos» sin tope es una
    #: bomba de relojería. Si se agota, se dice — no se devuelve un resultado
    #: parcial como si fuera exhaustivo.
    TOPE_EXPANSIONES = 200_000
    #: Cuántas alternativas se conservan para poder EXPLICARLAS.
    TOPE_CANDIDATOS = 8

    def _enumerar(self, o: str, d: str, max_saltos: int) -> list[Camino]:
        """Todos los caminos simples `o → d`, hasta `max_saltos`, por coste.

        **No vale un Dijkstra a secas, y el fallo que lo demostró está en las
        pruebas:** la poda por dominancia descarta el camino alternativo ANTES de
        que llegue al destino, y entonces no queda nada que explicar. Un grafo
        que solo sabe el mejor camino no puede decir por qué rechazó el otro,
        que es justo la mitad del criterio de aceptación del hito 1.
        """
        fd = formatos.formato(d)
        conservar_texto = bool(fd and fd.texto)
        sin_gif = _es_video(o) and d in _SALIDAS_POR_FOTOGRAMA
        # Prioridad lexicográfica. Una medida de tiempo, por grande que sea,
        # no justifica rasterizar texto ni recodificar con pérdida adicional.
        mejores: list[tuple[int, int, int, float, int, int, Camino]] = []
        # Un camino que rasteriza cuesta +1000: NUNCA entra en los ocho más
        # baratos. Y es justo el rechazo que hay que EXPLICAR. MEDIDO
        # (`bench/hito5-documental.md` §5.3): en cuanto entró el motor
        # documental, ya había SIETE caminos `docx→pdf` que conservan el texto,
        # y el octavo tapaba al que rasteriza. El criterio de aceptación se
        # cumplía y el grafo no sabía decirlo.
        mejor_raster: Camino | None = None
        gasto = 0
        contador = 0
        pila: list[tuple[str, Camino, float]] = [(o, Camino(), 0.0)]

        while pila:
            actual, camino, coste = pila.pop()
            if actual == d:
                contador += 1
                perdidas = len(camino.intermedios_con_perdida)
                camino.coste = coste + PENALIZACION_PERDIDA * perdidas
                if camino.rasteriza and (mejor_raster is None
                                         or camino.coste < mejor_raster.coste):
                    mejor_raster = camino
                raster = int(conservar_texto and camino.rasteriza)
                # PCM16 puede ser exacto. Preferirlo a MP3 cuando no quede
                # una alternativa sin riesgo de cuantización.
                riesgos = len(camino.riesgos_intermedios)
                heapq.heappush(mejores, (-raster, -perdidas, -riesgos, -camino.coste,
                                         -camino.saltos, contador, camino))
                if len(mejores) > self.TOPE_CANDIDATOS:
                    heapq.heappop(mejores)          # fuera el más caro
                continue
            if camino.saltos >= max_saltos:
                continue
            visitados = camino.formatos
            ultimo = camino.saltos + 1 >= max_saltos
            for a in self.desde(actual):
                if sin_gif and a.destino == "gif":
                    continue
                if gasto >= self.TOPE_EXPANSIONES:
                    break
                paso = self._coste_paso(a, conservar_texto)
                if paso == float("inf"):
                    continue                        # arista sondeada y muerta
                if a.destino in visitados:
                    continue                        # sin ciclos
                gasto += 1
                # Conservar el presupuesto y el orden de exploración. Una rama
                # que agota los saltos fuera del destino se descartaría al salir
                # de la pila, sin aportar una alternativa.
                if ultimo and a.destino != d:
                    continue
                nuevo = Camino(pasos=camino.pasos + [Paso(a)], coste=coste + paso)
                pila.append((a.destino, nuevo, nuevo.coste))

        salida = [item[-1] for item in sorted(mejores, reverse=True)]
        if mejor_raster is not None and mejor_raster not in salida:
            salida.append(mejor_raster)   # se explica, no se elige: cuesta +1000
        return salida

    def camino(self, origen: str, destino: str, *, max_saltos: int = MAX_SALTOS) -> Decision:
        """Elige por texto, pérdidas intermedias, riesgos, coste y saltos.

        Devuelve también los caminos que descartó **y el motivo**, que es la
        mitad del criterio de aceptación del hito 1.
        """
        o = formatos.normaliza(origen)
        d = formatos.normaliza(destino)

        if o == d:
            return Decision(camino=None, motivo="origen y destino son el mismo formato")
        if not self.desde(o):
            return Decision(camino=None,
                            motivo=f"ningún motor disponible lee '{o}'")
        if not any(a.destino == d for a in self.aristas):
            return Decision(camino=None,
                            motivo=f"ningún motor disponible escribe '{d}'")

        encontrados = self._enumerar(o, d, max_saltos)

        if not encontrados:
            return Decision(camino=None, motivo=self._por_que_no(o, d, max_saltos))

        elegido = encontrados[0]
        rechazados = []
        fd = formatos.formato(d)

        # El caso que no es un rechazo y hay que decir igual: **el único camino
        # que existe rasteriza**. Callarlo sería entregar un PDF con la
        # geometría exacta y ni una letra seleccionable, que es justo el fallo
        # de `resvg` (rc=0, PNG válido, 0,00 % de tinta en la banda de texto).
        aviso = ""
        if elegido.rasteriza and fd is not None and fd.texto:
            inter = next(p.arista for p in elegido.pasos if p.arista.rasteriza)
            aviso = (f"el ÚNICO camino disponible rasteriza en '{inter}' y "
                     f"'{d}' admite texto: la salida no llevará texto "
                     f"seleccionable. No es un fallo del motor; es el precio "
                     f"del camino, y hace falta un motor que no rasterice.")
        perdidas = elegido.intermedios_con_perdida
        if perdidas:
            aviso = (aviso + " Se usa compresión con pérdida en el paso intermedio "
                     + ", ".join(perdidas) + ".").strip()
        riesgos = elegido.riesgos_intermedios
        for riesgo in riesgos:
            aviso = (aviso + " " + riesgo + ".").strip()
        for c in encontrados[1:]:
            if c.rasteriza and not elegido.rasteriza and fd is not None and fd.texto:
                inter = next(p.arista for p in c.pasos if p.arista.rasteriza)
                rechazados.append((
                    c,
                    f"rasteriza en '{inter}' y '{d}' admite texto: el resultado "
                    f"tendría la geometría correcta y ni una letra seleccionable",
                ))
            elif len(c.intermedios_con_perdida) > len(perdidas):
                rechazados.append((c, "pierde información al recodificar en "
                                    + ", ".join(c.intermedios_con_perdida)))
            elif len(c.riesgos_intermedios) > len(riesgos):
                rechazados.append((c, ". ".join(c.riesgos_intermedios)))
            else:
                rechazados.append((c, "válido, pero más caro"))
        return Decision(camino=elegido, rechazados=rechazados, aviso=aviso)

    def _por_que_no(self, o: str, d: str, max_saltos: int) -> str:
        """«Cuando no hay camino, explica por qué» — criterio de aceptación."""
        alcanzables = self._distancias(o)
        if d in alcanzables:
            if alcanzables[d] > max_saltos:
                return (f"de '{o}' a '{d}' se requieren al menos {alcanzables[d]} saltos "
                        f"y el límite es {max_saltos}")
            return f"se agotó el límite de {self.TOPE_EXPANSIONES} expansiones"
        escriben_d = [a for a in self.aristas if a.destino == d]
        if _es_video(o) and d in _SALIDAS_POR_FOTOGRAMA and "gif" in alcanzables:
            return (f"un GIF animado produciría un {d.upper()} por fotograma. "
                    "Indica el fotograma para extraer una imagen única con FFmpeg")
        if not escriben_d:
            return f"ningún motor disponible escribe '{d}'"
        faltan = sorted({a.origen for a in escriben_d} - alcanzables.keys())
        nominales = [a for a in escriben_d if a.estado == NOMINAL]
        extra = ""
        if nominales:
            extra = (f"; {len(nominales)} arista(s) hacia '{d}' están declaradas "
                     f"pero se sondearon y NO funcionan")
        return (f"'{d}' solo se escribe desde {faltan or 'formatos inalcanzables'}, "
                f"y desde '{o}' no se llega a ninguno{extra}")
