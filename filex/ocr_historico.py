"""Evidencia privada por región para registros históricos y formularios."""

import hashlib
import json
from uuid import uuid4

from . import diagnostico_ocr, ocr_pdf, sidecar
from .ocr_documental import MAX_JSON, _check, _encode, _fingerprint, _hash
from .regiones import MAX_REGIONES, PERFILES


SCHEMA = "filex.ocr-regiones/1"
MAX_REINTENTOS = 16


def _asignar(regiones, cajas):
    """Asignar cada caja una vez. Marcar solapamientos, conservar las huérfanas."""
    grupos = {r["id"]: [] for r in regiones}
    fuera = []
    for i, caja in enumerate(cajas):
        x, y, dx, dy = caja["bbox"]
        cx, cy = (x+dx)/2, (y+dy)/2
        posibles = []
        for r in regiones:
            a, b, c, d = r["bbox"]
            if a <= cx < c and b <= cy < d:
                posibles.append(r)
        if not posibles:
            fuera.append(i)
            continue
        if len(posibles) > 1:
            for r in posibles:
                if "asignacion_ambigua" not in r["alertas"]:
                    r["alertas"].append("asignacion_ambigua")
        region = min(posibles, key=lambda r: r["tipo"] != "firma")
        a, b, c, d = region["bbox"]
        if not (a <= x and b <= y and c >= dx and d >= dy):
            if "cruza_limite" not in region["alertas"]:
                region["alertas"].append("cruza_limite")
        grupos[region["id"]].append(i)
    return grupos, fuera


def _lectura(motor, datos, indices):
    cajas = datos["cajas"]
    sep = " " if motor == "tesseract" else "\n"
    return dict(motor=motor, variante="original", estado=datos["estado"], indices=indices,
                texto=sep.join(cajas[i]["texto"] for i in indices))


def _contexto(region, regiones, ancho, alto):
    """No importar trazos de la fila superior o inferior al ampliar el recorte."""
    campos = {k: region[k] for k in ("id", "bbox", "tipo", "giro")}
    if region["tipo"] == "renglon":
        _, y, _, pie = region["bbox"]
        arriba, abajo = 0, alto
        for otra in regiones:
            _, a, _, b = otra["bbox"]
            if b <= y:
                arriba = max(arriba, (y+b)//2)
            if a >= pie:
                abajo = min(abajo, (a+pie)//2)
        campos["limite_contexto"] = [0, arriba, ancho, abajo]
    return campos


def _motor(resultado):
    _check(resultado.get("chars") == len(resultado["texto"]))
    datos = {k: resultado.get(k) for k in ("motor", "modelo", "idioma", "dispositivo",
                                           "proveedor", "version", "ms")}
    return dict(datos, estado="ok", texto=resultado["texto"], cajas=resultado["evidencia"]["cajas"])


def _prioridad(region):
    diag = region["diagnostico"]
    return (region["tipo"] != "firma", region.get("campo") not in ("nombre", "numero"),
            "tinta_sin_lectura" not in diag["alertas"],
            "cifras_distintas" not in diag["alertas"], region["tipo"] != "margen")


def _texto(pagina):
    if "nativo" in pagina:
        return pagina["nativo"]
    principal = pagina["rapidocr"]
    lineas = []
    indices = []
    for r in pagina["regiones"]:
        original = r["lecturas"][0]
        indices.extend(original["indices"])
        if original["texto"]:
            lineas.append(original["texto"])
        # Conservar la lectura inicial. Una propuesta de recuperación nunca
        # sustituye nombres, cifras o firmas ni se presenta como transcripción firme.
        if (pagina["recuperar_omisiones"] and r["tinta"] and r["tipo"] != "retrato"
                and "segmentacion_incierta" not in r["alertas"]
                and not any(c.isalnum() for c in original["texto"])):
            for opcion in reversed(r["lecturas"][1:]):
                literal = opcion["texto"]
                if opcion["estado"] == "ok" and any(c.isalnum() for c in literal):
                    lineas.append(f'[Revisar {r["id"]} · {opcion["motor"]}] {literal}')
                    break
    indices.extend(pagina["sin_region"]["rapidocr"])
    _check(sorted(indices) == list(range(len(principal["cajas"]))))
    lineas.extend(principal["cajas"][i]["texto"] for i in pagina["sin_region"]["rapidocr"])
    return "\n".join(lineas)


def render(documento, *, original=False):
    """Recrear el TXT o las lecturas iniciales desde el JSON sin ejecutar motores."""
    _check(documento["schema"] == SCHEMA and documento["profile"] in PERFILES)
    _check(_fingerprint(documento) == documento["evidence_sha256"])
    paginas = documento["pages"]
    _check(0 < len(paginas) <= ocr_pdf.MAX_PAGINAS)
    textos = []
    for n, pagina in enumerate(paginas, paginas[0]["pdf_page"]):
        _check(pagina["pdf_page"] == n)
        textos.append(pagina["rapidocr"]["texto"] if original and "rapidocr" in pagina
                      else _texto(pagina))
    texto = "\n\f\n".join(textos)
    if not original:
        _check(hashlib.sha256(texto.encode()).hexdigest() == documento["txt_sha256"])
    return texto


class DocumentoHistorico:
    def __init__(self, fuente, perfil, idioma, ppp, verificar, recuperar):
        self.digest = _hash(fuente)
        self.profile = perfil
        self.idioma = idioma
        self.ppp = ppp if fuente.suffix.lower() == ".pdf" else None
        self.verificar = verificar is not False
        self.recuperar = recuperar is not False
        self.restart()

    def restart(self):
        self.run = uuid4().hex
        self.paginas = []
        self.size = 0
        self.sin_tesseract = False

    def _contraste(self, registro, ruta, timeout):
        if not self.verificar:
            return dict(estado="sin_datos", cajas=[])
        if not self.sin_tesseract:
            try:
                res = registro.procesar("tesseract", ruta, dispositivo="cpu",
                                         timeout=timeout, evidencia=True, ppp=self.ppp)
            except (sidecar.TiempoAgotado, InterruptedError):
                raise
            except (sidecar.ErrorTrabajador, OSError):
                self.sin_tesseract = True
            else:
                if res.get("ok"):
                    _check(res.get("dispositivo") == "cpu" and res.get("proveedor") == "CPU")
                    return _motor(res)
        return dict(estado="error", cajas=[])

    def _recuperar(self, registro, ruta, resultado, regiones, timeout, cancelar):
        ancho, alto = resultado["evidencia"]["dimensiones"]
        pendientes = []
        for r in regiones:
            if not r["diagnostico"]["reintentar"]:
                continue
            if not r["giro"] and r["bbox"] == [0, 0, ancho, alto]:
                r["diagnostico"]["alertas"].append("recorte_identico")
                continue
            pendientes.append(r)
        pendientes.sort(key=_prioridad)
        for r in pendientes[MAX_REINTENTOS:]:
            r["diagnostico"]["alertas"].append("limite_de_reintentos")
        for inicio in range(0, min(len(pendientes), MAX_REINTENTOS), 4):
            cancelar()
            lote = pendientes[inicio:inicio+4]
            recortes = [_contexto(r, regiones, ancho, alto) for r in lote]
            res = registro.procesar("rapidocr", ruta, dispositivo=resultado["dispositivo"],
                                     timeout=timeout, evidencia=True, recortes=recortes)
            if not res.get("ok"):
                raise sidecar.ErrorTrabajador("falló el reintento de regiones")
            _check(res["dispositivo"] == resultado["dispositivo"]
                   and res["proveedor"] == resultado["proveedor"])
            alternativas = res["evidencia"]["alternativas"]
            _check(len(alternativas) == len(lote))
            for region, alternativa in zip(lote, alternativas):
                _check(region["id"] == alternativa["id"])
                region["lecturas"].append(dict(alternativa, motor="rapidocr", variante="contexto"))
                if alternativa["estado"] != "ok":
                    region["diagnostico"]["alertas"].append("recorte_no_disponible")
                region["diagnostico"]["requiere_revision"] = True

    def add(self, pagina, texto, resultado=None, *, registro=None, timeout=None, cancelar=None):
        datos = dict(pdf_page=pagina.numero)
        if pagina.imagen is None:
            datos["nativo"] = texto
        else:
            ruta = str(pagina.imagen)
            evidencia = resultado["evidencia"]
            regiones = evidencia["regiones"]
            _check(len(regiones) <= MAX_REGIONES and len({r["id"] for r in regiones}) == len(regiones))
            _check(evidencia["dimensiones"] == list(sidecar.dimensiones(ruta)))
            rapid = _motor(resultado)
            _check(texto == "\n".join(c["texto"] for c in rapid["cajas"]))
            tess = self._contraste(registro, ruta, timeout)
            cancelar()
            grupos_r, fuera_r = _asignar(regiones, rapid["cajas"])
            grupos_t, fuera_t = _asignar(regiones, tess["cajas"])
            for r in regiones:
                r["lecturas"] = [_lectura("rapidocr", rapid, grupos_r[r["id"]])]
                if self.verificar:
                    r["lecturas"].append(_lectura("tesseract", tess, grupos_t[r["id"]]))
                r["diagnostico"] = diagnostico_ocr.evaluar_region(r, r["lecturas"], contraste=self.verificar)
            if self.recuperar:
                self._recuperar(registro, ruta, resultado, regiones, timeout, cancelar)
            datos.update(image_sha256=_hash(pagina.imagen), dimensiones=evidencia["dimensiones"],
                         recuperar_omisiones=self.recuperar,
                         rapidocr=rapid, tesseract=tess, regiones=regiones,
                         sin_region=dict(rapidocr=fuera_r, tesseract=fuera_t),
                         comparacion=diagnostico_ocr.comparar(texto, tess["texto"])
                         if tess["estado"] == "ok" else None)
            datos["alertas"] = []
            if fuera_r or fuera_t:
                datos["alertas"].append("cajas_sin_region")
            if tess["estado"] == "error":
                datos["alertas"].append("contraste_no_disponible")
            if any("regiones_truncadas" in r["alertas"] for r in regiones):
                datos["alertas"].append("regiones_truncadas")
        salida = _texto(datos)
        _check("\0" not in salida and "\f" not in salida and len(salida.encode()) <= ocr_pdf.MAX_TEXTO)
        self.size += len(_encode(datos))
        _check(self.size <= MAX_JSON)
        self.paginas.append(datos)
        return salida

    def resumen(self):
        regiones = [r for p in self.paginas for r in p.get("regiones", [])]
        return dict(regiones=len(regiones),
                    regiones_para_revision=sum(r["diagnostico"]["requiere_revision"] for r in regiones),
                    regiones_reintentadas=sum(any(l["variante"] == "contexto" for l in r["lecturas"])
                                              for r in regiones),
                    paginas_con_alertas=sum(bool(p.get("alertas")) for p in self.paginas),
                    paginas_sin_contraste=sum(p.get("tesseract", {}).get("estado") == "error"
                                              for p in self.paginas))

    def encode(self, paginas, texto):
        _check([p.numero for p in paginas] == [p["pdf_page"] for p in self.paginas])
        doc = dict(schema=SCHEMA, source_sha256=self.digest, run_id=self.run,
                   profile=self.profile, requested_language=self.idioma, dpi=self.ppp,
                   verificar_cobertura=self.verificar, recuperar_omisiones=self.recuperar,
                   txt_sha256=hashlib.sha256(texto.encode()).hexdigest(), pages=self.paginas)
        doc["evidence_sha256"] = _fingerprint(doc)
        datos = _encode(doc)
        _check(len(datos) <= MAX_JSON and render(json.loads(datos)) == texto)
        return datos
