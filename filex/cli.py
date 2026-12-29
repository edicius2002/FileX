"""`filex entrada.x salida.y` — la primera de las cuatro superficies.

Las otras tres (MCP, watcher, API HTTP) usan el mismo núcleo. **Ninguna lleva su
propia copia de la validación** (R10): la CLI de kordoc ignora su variable de
confinamiento justamente porque allí la validación vivía en la capa MCP.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from . import __version__, formatos, perfiles
from .nucleo import FileX


def _fmt_ms(ms: float) -> str:
    return f"{ms:.0f} ms" if ms >= 1 else f"{ms:.2f} ms"


def _resumen(cuentas):
    return " · ".join(f"{n} {k}" for k, n in sorted(cuentas.items()))


def _inventario(fx: FileX, args) -> int:
    datos = {}
    for m in fx.motores.values():
        filas = getattr(m, "certificados", {})
        datos[m.nombre] = dict(
            disponible=m.disponible, build=m.build, total=len(m.aristas),
            motivo="" if m.disponible else m.motivo_ausencia or f"falta el ejecutable '{m.binario}'",
            estados=dict(Counter(a.estado for a in m.aristas)),
            certificacion=dict(Counter(f["veredicto"] for f in filas.values())),
            importadas=sum(f["importada"] for f in filas.values()))
    if args.json:
        print(json.dumps(dict(filex=__version__, python=sys.version.split()[0],
                              motores=datos, total=len(fx.grafo.aristas)), ensure_ascii=False, indent=2))
        return 0
    print(f"FileX {__version__} · Python {sys.version.split()[0]}\n\nMOTORES")
    for nombre, d in datos.items():
        if not d["disponible"]:
            print(f"  ✗ {nombre:<14} no disponible — {d['motivo']}")
            continue
        print(f"  ✓ {d['build']} · {d['total']} aristas · {_resumen(d['estados'])}")
        print(f"    Certificación compatible: {_resumen(d['certificacion']) or 'pendiente'}"
              f" · {d['importadas']} registros importados")
    print(f"\nGRAFO: {len(fx.grafo.aristas)} aristas. Las medidas incluyen referencias históricas.")
    print("Ejecuta filex certificar para comprobar las muestras de esta instalación.")
    return 0


def _certificar(fx: FileX, args) -> int:
    try:
        if args.raiz:
            raise ValueError("certificar trabaja en temporales propios y no admite --raiz")
        if args.completar and not args.importar:
            raise ValueError("--completar requiere --importar")
        informe = perfiles.leer(args.importar) if args.importar else None
        if args.motor:
            if args.motor not in fx.motores:
                raise ValueError(f"motor desconocido: {args.motor}")
            seleccion = [m for m in fx.disponibles if m.nombre == args.motor]
        elif informe is not None and not args.completar:
            nombres = informe.get("motores")
            if not isinstance(nombres, dict) or not nombres:
                raise ValueError("informe sin motores")
            if not nombres.keys() <= {m.nombre for m in fx.disponibles}:
                raise ValueError("el informe contiene motores ausentes, selecciona uno con --motor")
            seleccion = [fx.motores[n] for n in nombres]
        else:
            seleccion = fx.disponibles
        if not seleccion:
            print("Sin motores disponibles para certificar. Consulta filex motores.", file=sys.stderr)
            return 1
        resultado = perfiles.procesar(fx, seleccion, timeout=args.timeout,
                                      repetir=args.repetir, importar=informe, completar=args.completar)
        if args.exportar:
            perfiles.escribir(args.exportar, resultado)
    except (ValueError, OSError) as exc:
        print(f"No se pudo certificar: {exc}", file=sys.stderr)
        return 2 if isinstance(exc, ValueError) else 1

    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    fallo = False
    for nombre, motor in resultado["motores"].items():
        resumen = motor["resumen"]
        if not resumen.keys() & perfiles.POSITIVOS or resumen.keys() & perfiles.REINTENTAR:
            fallo = True
        if not args.json:
            print(f"{nombre} · {_resumen(resumen)}")
            print(f"  {motor['evaluadas']} evaluadas · {motor['reutilizadas']} reutilizadas")
            for par, fila in motor["aristas"].items():
                if fila["veredicto"] != "ok":
                    print(f"  {par}  {fila['veredicto']}  {fila['motivo']}")
    if not args.json:
        if fx.ausentes and not args.motor:
            print("Sin evaluar por ausencia de motor: " + ", ".join(m.nombre for m in fx.ausentes))
        print("Alcance: una muestra por conversión directa, con parámetros predeterminados.")
    return int(fallo)


def _destinos(fx: FileX, args) -> int:
    ext = formatos.normaliza(args.formato)
    if not formatos.conocido(ext):
        print(f"formato desconocido: '{ext}'", file=sys.stderr)
        return 2
    d = fx.destinos(ext)
    if not d:
        print(f"desde '{ext}' no se llega a ningún destino con los motores disponibles")
        return 1
    print(f"desde '{ext}' ({len(d)} destinos):")
    print("  " + "  ".join(d))
    return 0


def _ocr(fx: FileX, args) -> int:
    from . import gpu, ocr, sidecar
    from .confinamiento import Denegado

    try:
        datos = ocr.reconocer(fx, args.entrada, args.salida, motor=args.motor,
                              dispositivo=args.dispositivo, idioma=args.idioma,
                              timeout=args.timeout if args.timeout is not None else (
                                  600.0 if args.chino_historico or args.perfil_documental
                                  or args.revision_chino or args.chino_v2 or args.experimental else 120.0),
                              ppp=args.ppp,
                              paginas=args.paginas, forzar_ocr=args.forzar_ocr,
                              perfil_local=args.perfil_local, por_filas=args.por_filas,
                              completar_texto=args.completar_texto, chino_historico=args.chino_historico,
                              experimental=args.experimental, campo_agn=args.campo_agn,
                              perfil_documental=args.perfil_documental, salida_json=args.salida_json,
                              revision_chino=args.revision_chino, contrastar_chino=args.contrastar_chino,
                              chino_v2=args.chino_v2, giro_chino=args.giro_chino,
                              verificar_cobertura=args.verificar_cobertura,
                              recuperar_omisiones=args.recuperar_omisiones)
    except (KeyboardInterrupt, InterruptedError):
        codigo, motivo = 130, "OCR cancelado"
    except FileExistsError:
        codigo, motivo = 1, "la salida ya existe"
    except (ocr.ErrorOCR, sidecar.ErrorTrabajador, gpu.GpuOcupada, Denegado) as exc:
        codigo, motivo = 1, str(exc)
    except FileNotFoundError:
        variables = ("FILEX_PY_OCR y FILEX_PY_VLM" if args.chino_historico else "FILEX_PY_OCR")
        codigo, motivo = 1, f"falta un archivo o el intérprete OCR. Comprueba {variables}."
    except OSError:
        codigo, motivo = 1, "no se pudo acceder a los archivos o iniciar el trabajador OCR"
    except ValueError as exc:
        codigo, motivo = 2, str(exc)
    else:
        if args.json:
            print(json.dumps(datos, ensure_ascii=False, indent=2))
        else:
            print(f"{args.salida} [{datos['veredicto']}] · {datos['motor']} "
                  f"({datos['dispositivo']}) · {len(datos['paginas'])} página(s), "
                  f"{datos['caracteres']} caracteres")
            if datos["motor"] != "txtwrite":
                print(f"Proveedor {datos['proveedor']} · versión {datos['version']} · "
                      f"modelo {datos['modelo']}")
                if datos["idioma"]:
                    print(f"Idioma pedido {args.idioma} · configuración del motor {datos['idioma']}")
            if perfil := datos.get("perfil_local"):
                print(f"Perfil OCR {perfil['estado']} · {perfil['huella']}")
            if datos.get("chino_v2"):
                print(f"Chino V2 · {datos['chino_v2']} · giro {datos.get('giro_chino') or '0'}")
            if datos.get("ruta_libro"):
                print(f"Lectura alternativa {datos['ruta_libro']}")
            if datos.get("ruta_json"):
                print(f"Evidencia local {datos['ruta_json']}")
            if datos.get("ruta_revision"):
                print(f"Visor privado {datos['ruta_revision']} · {datos['alertas_revision']} avisos")
            if datos.get("contraste_chino"):
                print(f"Segunda lectura {datos['contraste_chino']} · {datos['proveedor_contraste']}")
                if datos.get("aviso_contraste"):
                    print(datos["aviso_contraste"])
            if "regiones" in datos:
                print(f"{datos['regiones']} regiones · {datos['regiones_reintentadas']} releídas · "
                      f"{datos['regiones_para_revision']} para revisar")
            if datos["aviso"]:
                print(datos["aviso"])
            for fila in datos["paginas"]:
                if diferencias := fila.get("discrepancias"):
                    tramos = ", ".join(f"[{d['inicio']},{d['fin']})" for d in diferencias)
                    print(f"Página {fila['pagina']} · revisar posiciones desde cero {tramos}")
        return 0
    if args.json:
        print(json.dumps(dict(ok=False, veredicto="fallo", motivo=motivo,
                              motor=args.motor, dispositivo_pedido=args.dispositivo,
                              idioma_pedido=args.idioma),
                         ensure_ascii=False))
    else:
        print(f"No se pudo completar el OCR. {motivo}", file=sys.stderr)
    return codigo


def _plan(fx: FileX, args) -> int:
    if args.pagina is not None:
        dec = fx.planificar(args.entrada, args.salida, {"pagina": args.pagina})
    elif args.fotograma is None:
        dec = fx.planificar(args.entrada, args.salida)
    else:
        dec = fx.planificar(args.entrada, args.salida, {"fotograma": args.fotograma})
    if not dec.hay:
        print(f"NO HAY CAMINO — {dec.motivo}")
        return 1
    print(f"CAMINO ({dec.camino.saltos} salto(s), coste {dec.camino.coste:.1f}):")
    print("  " + str(dec.camino).replace("\n", "\n  "))
    if dec.aviso:
        print(f"\nAVISO  {dec.aviso}")
    # Solo se enseñan los descartes que ENSEÑAN algo: con 156 aristas salen
    # siete «válido pero más caro» por consulta, y eso es ruido.
    interesantes = [(c, m) for c, m in dec.rechazados
                    if "rasteriza" in m or "pierde" in m]
    mostrar = (interesantes or dec.rechazados)[:4]
    for c, motivo in mostrar:
        print(f"\nDESCARTADO  {' → '.join(c.formatos)}\n  porque {motivo}")
    resto = len(dec.rechazados) - len(mostrar)
    if resto > 0:
        print(f"\n(+{resto} camino(s) válido(s) y más caro(s))")
    return 0


def _convertir(fx: FileX, args) -> int:
    pedido = {}
    if args.params:
        try:
            pedido = json.loads(args.params)
        except json.JSONDecodeError as e:
            print(f"--params no es JSON válido: {e}", file=sys.stderr)
            return 2
        # `json.loads` acepta cualquier valor JSON, no solo objetos: sin este
        # chequeo, `--params 42` o `--params '[1,2]'` llegaban como un `int` o
        # una `list` hasta `dict(pedido or {})` en el núcleo y reventaban con
        # un traceback de Python (MEDIDO). `--params null` es la excepción que
        # confirma la regla: se queda fuera porque `None` cae en `pedido or {}`.
        if pedido is not None and not isinstance(pedido, dict):
            print(f"--params debe ser un objeto JSON ({{...}}), no "
                  f"{type(pedido).__name__}", file=sys.stderr)
            return 2

    for clave in ("fotograma", "pagina"):
        valor = getattr(args, clave)
        if valor is None:
            continue
        pedido = pedido or {}
        if clave in pedido:
            print(f"indica {clave} una sola vez, en --{clave} o --params", file=sys.stderr)
            return 2
        pedido[clave] = valor
    conv = fx.convertir(args.entrada, args.salida, pedido, timeout=args.timeout)

    if args.json:
        print(json.dumps({
            "entrada": conv.entrada, "salida": conv.salida,
            "ok": conv.ok, "veredicto": conv.veredicto, "motivo": conv.motivo, "aviso": conv.aviso,
            "camino": conv.camino.formatos if conv.camino else [],
            "saltos": [{
                "arista": str(s.arista), "motor": s.arista.motor,
                "rc": s.rc, "ms": round(s.ms, 1), "veredicto": s.veredicto,
                "cobertura": s.cobertura, "hallazgos": s.hallazgos,
                "sobrantes": s.sobrantes,
                **({"video": s.video} if s.video else {}),
            } for s in conv.saltos],
            "descartados": [{"camino": c.formatos, "motivo": m}
                            for c, m in conv.rechazados],
        }, ensure_ascii=False, indent=1))
        return 0 if conv.ok else 1

    if not conv.ok:
        print(f"NO CONVERTIDO — {conv.motivo}")
        # `conv.camino` puede existir con `formatos == []` (p. ej. origen y
        # destino en el mismo formato, saltos=0): sin este segundo chequeo
        # imprimía "camino intentado: " con nada detrás (MEDIDO).
        if conv.camino and conv.camino.formatos:
            print(f"  camino intentado: {' → '.join(conv.camino.formatos)}")
        for s in conv.saltos:
            if s.err and args.verboso:
                print(f"  [{s.arista.motor}] {s.err.strip().splitlines()[-1][:200]}")
        return 1

    print(f"{conv.salida}   [{conv.veredicto}]")
    if conv.aviso:
        print(f"  aviso: {conv.aviso}")
    for s in conv.saltos:
        cob = s.cobertura or {}
        cubiertos = sum(1 for k, v in cob.items() if k[0].isdigit() and v)
        print(f"  {s.arista}  rc={s.rc}  {_fmt_ms(s.ms)}  "
              f"contrato {cubiertos}/{len([k for k in cob if k[0].isdigit()])} "
              f"→ {s.veredicto}")
        if s.video:
            print(f"      codificador: {s.video['codec_video_real']}")
            if s.video.get("perfil_video"):
                escala = "CQ" if s.video.get("nvenc") else "CRF"
                print(f"      perfil: {s.video['perfil_video']} ({escala} {s.video['calidad_constante']})")
            if s.video.get("degradado_motivo"):
                print(f"      {s.video['degradado_de']}: {s.video['degradado_motivo']}")
        for h in s.hallazgos:
            print(f"      [{h.get('severidad')}] {h.get('regla')}: {h.get('mensaje')}")
        if s.sobrantes:
            # El punto 5 en lenguaje humano.
            print(f"      punto 5: el motor escribió {len(s.sobrantes)} fichero(s) "
                  f"no declarado(s): {', '.join(sorted(s.sobrantes))}")
    for c, motivo in conv.rechazados:
        if args.verboso or "rasteriza" in motivo or "pierde" in motivo:
            print(f"  descartado {' → '.join(c.formatos)}: {motivo}")
    return 0


def _exportar_paginas(fx: FileX, args) -> int:
    conv = fx.exportar_paginas(args.entrada, args.salida, args.formato, timeout=args.timeout)
    paginas = []
    previo = None
    for s in conv.saltos:
        informe = dict(motor=s.arista.motor, veredicto=s.veredicto, cobertura=s.cobertura,
                       hallazgos=s.hallazgos, rc=s.rc)
        if s.arista.destino == "pdf":
            previo = informe
        else:
            paginas.append(dict(informe, pagina=len(paginas) + 1,
                                salida=s.ruta if conv.ok else None))
    if args.json:
        print(json.dumps(dict(entrada=conv.entrada, salida=conv.salida, ok=conv.ok,
                              veredicto=conv.veredicto, motivo=conv.motivo,
                              pdf_intermedio=previo, paginas=paginas), ensure_ascii=False, indent=1))
    elif not conv.ok:
        print(f"NO EXPORTADO — {conv.motivo}", file=sys.stderr)
    else:
        print(f"{conv.salida}   [{conv.veredicto}]")
        for p in paginas:
            print(f"  {p['salida']}   [{p['veredicto']}]")
        for s in conv.saltos:
            for h in s.hallazgos:
                if h.get("severidad") == "aviso":
                    print(f"  {h['regla']} — {h['mensaje']}")
    return 0 if conv.ok else 1


def _resumen_grupos(grupos, directorio, reintentos):
    """Merge interleaved batches, retaining original one-based input order."""
    cuentas = Counter()
    fallos = []
    muestras = []
    n = extras = 0
    for desplazamiento, grupo in enumerate(grupos):
        n += grupo["n"]
        cuentas.update(grupo["veredictos"])
        extras += grupo.get("reintentos_realizados", 0)
        malos = {f["indice"] for f in grupo["fallos"]}
        for f in grupo["fallos"]:
            indice = (f["indice"] - 1) * len(grupos) + desplazamiento + 1
            fallos.append({**f, "indice": indice})
        buenos = (i for i in range(1, grupo["n"] + 1) if i not in malos)
        for i, ruta in zip(buenos, grupo["primeras_rutas"]):
            muestras.append(((i - 1) * len(grupos) + desplazamiento, ruta))
    return {"n": n, "convertidos": sum(g["convertidos"] for g in grupos), "fallidos": len(fallos),
            "veredictos": dict(cuentas), "fallos": sorted(fallos, key=lambda f: f["indice"]),
            **({"reintentos_realizados": extras} if reintentos else {}),
            "directorio_salida": directorio,
            "primeras_rutas": [ruta for _, ruta in sorted(muestras)[:5]]}


def _lote(fx: FileX, args) -> int:
    """Use one engine registry and the same batch worker as HTTP and MCP."""
    import os
    from tempfile import TemporaryDirectory

    from .confinamiento import MENSAJE_OPACO, Denegado
    from .servicio import COMPLETADO, FALLIDO, Servicio, Trabajos

    def error(texto, codigo=2):
        if args.json:
            print(json.dumps({"error": texto}, ensure_ascii=False))
        else:
            print(texto, file=sys.stderr)
        return codigo

    if not formatos.conocido(args.formato):
        return error("formato de destino desconocido")
    formato = formatos.normaliza(args.formato)
    if args.trabajadores > 1:
        imagenes = {"png", "jpg", "webp", "bmp"}
        if formato not in imagenes or any(
                formatos.normaliza(Path(e).suffix) not in imagenes - {formato}
                for e in args.entradas):
            return error("el lote paralelo requiere imágenes PNG, JPG, WebP o BMP en formatos distintos")
    try:
        directorio = args.directorio
        if fx.confinamiento is not None:
            directorio = fx.confinamiento.resolver(directorio, escritura=True)
        if not os.path.isdir(directorio):
            return error("se necesita una carpeta de salida existente", 1)
        with TemporaryDirectory() as tmp:
            servicio = Servicio(fx, Trabajos(tmp))
            # Detect collisions before the worker can replace an earlier output.
            nombres = set()
            for indice, entrada in enumerate(args.entradas, 1):
                salida = servicio._salida_de(entrada, directorio, formato)
                fx.validar_nombre_salida(salida)
                nombre = os.path.basename(salida)
                clave = os.path.normcase(nombre)
                if clave in nombres:
                    return error(f"destino repetido en la entrada {indice}")
                if os.path.lexists(salida):
                    return error(f"ya existe el destino de la entrada {indice}", 1)
                nombres.add(clave)
            # Use the service's cancellable jobs, one per worker. Do not create
            # an independent thread pool outside the invocation registry.
            trabajos = []
            cantidad = min(args.trabajadores, len(args.entradas))
            try:
                for i in range(cantidad):
                    inicio = servicio.batch(args.entradas[i::cantidad], directorio,
                                            formato, reintentos=args.reintentos)
                    if "error" in inicio:
                        return error(inicio["error"])
                    trabajos.append(servicio.trabajos.get(inicio["job_id"]))
                for trabajo in trabajos:
                    while trabajo.hilo.is_alive():
                        trabajo.hilo.join(0.2)
            except KeyboardInterrupt:
                return error("lote cancelado", 130)
            finally:
                activos = [t for t in trabajos if t.hilo.is_alive()]
                for t in activos:
                    servicio.job(t.id, "cancelar")
                for t in activos:
                    t.hilo.join()
            if any(not t.resultado or "veredictos" not in t.resultado for t in trabajos):
                return error("el lote terminó sin resultado", 1)
            # The local result includes every failure, without RPC pagination.
            if cantidad == 1:
                resultado, estado, ms = trabajo.resultado, trabajo.estado, trabajo.ms
            else:
                resultado = _resumen_grupos([t.resultado for t in trabajos], directorio,
                                            args.reintentos)
                estado = COMPLETADO if all(t.estado == COMPLETADO for t in trabajos) else FALLIDO
                ms = (max(t.fin for t in trabajos) - min(t.creado for t in trabajos)) * 1000
    except Denegado:
        return error(MENSAJE_OPACO, 1)
    except OSError:
        return error("no se pudo preparar el lote", 1)

    if args.json:
        print(json.dumps({"estado": estado, "ms": round(ms, 1),
                          **resultado}, ensure_ascii=False))
    else:
        print(f"{resultado['convertidos']} de {resultado['n']} convertidos · "
              f"{_resumen(resultado['veredictos'])}")
        for fallo in resultado["fallos"]:
            print(f"  entrada {fallo['indice']}: {fallo['motivo']}")
    return 0 if estado == COMPLETADO else 1


def _seleccion(comando: argparse.ArgumentParser) -> None:
    seleccion = comando.add_mutually_exclusive_group()
    seleccion.add_argument("--fotograma", type=int, metavar="N",
                           help="extraer un cuadro de vídeo o GIF a PNG, JPG o BMP, desde 1")
    seleccion.add_argument("--pagina", type=int, metavar="N",
                           help="elegir la página al rasterizar un PDF con Ghostscript, desde 1")


def construir_parser(*, solo_conversion: bool = False, solo_lote: bool = False) -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="filex",
        description="Conversor universal con verificación obligatoria de la salida.",
        epilog="La verificación no es opcional y no es un paso posterior: el "
               "punto 5 del contrato no se puede comprobar a posteriori.",
    )
    p.add_argument("--version", action="version", version=f"filex {__version__}")
    p.add_argument("--raiz", action="append", default=None,
                   help="raíz permitida (lista blanca). Repetible. Sin ninguna, "
                        "no hay confinamiento y se avisa.")
    sub = p.add_subparsers(dest="orden")

    c = sub.add_parser("convertir", help="convertir un fichero")
    c.add_argument("entrada")
    c.add_argument("salida")
    c.add_argument("--params", help='JSON: {"ancho":800,"calidad":90,"copia":true}')
    c.add_argument("--timeout", type=float, default=120.0)
    c.add_argument("--json", action="store_true")
    c.add_argument("-v", "--verboso", action="store_true")
    _seleccion(c)
    c.set_defaults(func=_convertir)

    e = sub.add_parser("exportar-paginas", help="exportar cada página de un PDF, PPTX u ODP como imagen")
    e.add_argument("entrada")
    e.add_argument("salida", help="carpeta nueva para las imágenes numeradas")
    e.add_argument("--formato", choices=("png", "jpg"), default="png")
    e.add_argument("--timeout", type=float, default=120.0, help="segundos por invocación")
    e.add_argument("--json", action="store_true")
    e.set_defaults(func=_exportar_paginas)

    # Una conversión conocida no necesita cargar las dependencias de las
    # demás órdenes. La ayuda global y el parser público siguen completos.
    if solo_conversion:
        return p

    lote = sub.add_parser("lote", help="convertir varias entradas en el mismo proceso")
    lote.add_argument("formato", help="extensión de destino")
    lote.add_argument("directorio", help="carpeta existente, rechaza destinos existentes al inicio")
    lote.add_argument("entradas", nargs="+", help="rutas o '-' para leer una ruta por línea de stdin")
    lote.add_argument("--reintentos", type=int, default=0, help="reintentar fallos transitorios (0 a 2)")
    lote.add_argument("--trabajadores", type=int, choices=range(1, 5), default=1,
                      help="lotes de imágenes en paralelo (PNG, JPG, WebP o BMP, por defecto 1)")
    lote.add_argument("--json", action="store_true")
    lote.set_defaults(func=_lote)
    if solo_lote:
        return p

    from .idiomas_ocr import IDIOMAS
    from .ocr import (
        CHINO_HISTORICO,
        CHINO_V2,
        EXPERIMENTALES,
        CAMPOS_AGN,
        DISPOSITIVOS,
        ENTORNOS,
        GIROS_CHINO,
        PERFILES,
    )
    o = sub.add_parser("ocr", help="extraer texto de PNG, JPEG o PDF mixto o escaneado")
    o.add_argument("entrada")
    o.add_argument("salida", help="TXT UTF-8 o PDF buscable nuevo con --motor tesseract (CPU)")
    o.add_argument("--motor", choices=tuple(ENTORNOS), default="rapidocr")
    o.add_argument("--experimental", choices=EXPERIMENTALES,
                   help="Segunda lectura en JSON privado. CPU por defecto, CUDA con --dispositivo cuda.")
    o.add_argument("--campo-agn", choices=CAMPOS_AGN,
                   help="Usar la imagen completa como recorte de un solo campo AGN.")
    o.add_argument("--perfil-documental", choices=PERFILES,
                   help="TXT experimental. Los perfiles chino_* usan PP. Los demás analizan regiones "
                        "con RapidOCR y contraste Tesseract. Sin lector manuscrito especializado.")
    o.add_argument("--verificar-cobertura", action=argparse.BooleanOptionalAction,
                   help="Contrastar con Tesseract en perfiles regionales (activado por defecto).")
    o.add_argument("--recuperar-omisiones", action=argparse.BooleanOptionalAction,
                   help="Releer hasta 16 regiones por página (activado en perfiles regionales).")
    o.add_argument("--chino-v2", choices=CHINO_V2,
                   help="OCR chino a TXT. medio añade relectura selectiva con Medium. "
                        "libro conserva el TXT principal y añade .libro.txt con otro orden. "
                        "libro-medio combina ambas opciones.")
    o.add_argument("--giro-chino", choices=GIROS_CHINO,
                   help="Corrección horaria en grados con --chino-v2 (por defecto 0). "
                        "auto prueba cuatro orientaciones por imagen.")
    o.add_argument("--salida-json", metavar="RUTA",
                   help="Evidencia privada .json con --perfil-documental, --revision-chino o --chino-v2.")
    o.add_argument("--revision-chino", action="store_true",
                   help="Crear TXT, JSON y visor HTML privado editable. Usa chino_auto por defecto.")
    o.add_argument("--contrastar-chino", action="store_true",
                   help="Añadir otra lectura PP al visor de --revision-chino. Requiere más tiempo.")
    o.add_argument("--chino-historico", choices=CHINO_HISTORICO, nargs="?", const="v6",
                   help="TXT vertical experimental. Por defecto v6 con CUDA y alternativa CPU. "
                        "Consenso compara v6, v6-server y GLM sin sustituir texto.")
    o.add_argument("--idioma", choices=IDIOMAS, default="auto",
                   help="auto conserva la configuración del motor. zh-Hans es chino simplificado "
                        "y zh-Hant, tradicional. RapidOCR y PaddleOCR usan su modelo multilingüe.")
    o.add_argument("--dispositivo", choices=DISPOSITIVOS, default="auto",
                   help="auto usa CPU en modos experimentales e intenta CUDA con RapidOCR habitual.")
    o.add_argument("--ppp", type=int, default=200, help="resolución PDF, de 72 a 400 (200)")
    o.add_argument("--paginas", metavar="N[-M]",
                   help="página o intervalo inclusivo de un PDF (ej. 3 o 2-4, máximo 100 páginas)")
    o.add_argument("--forzar-ocr", action="store_true",
                   help="ignorar la capa de texto del PDF y reconocer todas las páginas elegidas")
    o.add_argument("--por-filas", action="store_true",
                   help="orden experimental para tablas escaneadas, no para prosa en columnas")
    o.add_argument("--completar-texto", action="store_true",
                   help="PDF a TXT, leer también las imágenes y añadir líneas nativas ausentes")
    o.add_argument("--perfil-local", action="store_true",
                   help="validar el motor con Ghostscript y pesos locales antes del OCR, "
                        "con conexiones de Python bloqueadas en el trabajador")
    o.add_argument("--timeout", type=float,
                   help="segundos por página, motor e invocación del rasterizador "
                        "(120 o 600 en los modos de OCR chino)")
    o.add_argument("--json", action="store_true", help="metadatos sin la transcripción")
    o.set_defaults(func=_ocr)

    m = sub.add_parser("motores", help="qué motores hay y qué aristas aportan")
    m.add_argument("--json", action="store_true")
    m.set_defaults(func=_inventario)

    cert = sub.add_parser("certificar", help="probar conversiones directas y guardar los resultados")
    cert.add_argument("--motor", help="limitar a un motor de la lista de filex motores")
    cert.add_argument("--timeout", type=float, default=60.0, help="segundos por invocación")
    cert.add_argument("--json", action="store_true")
    cert.add_argument("--exportar", type=Path, metavar="INFORME", help="guardar informe JSON")
    cert.add_argument("--completar", action="store_true",
                      help="con --importar, medir localmente lo que falte o sea incompatible")
    modo = cert.add_mutually_exclusive_group()
    modo.add_argument("--repetir", action="store_true", help="volver a medir incluso los éxitos")
    modo.add_argument("--importar", type=Path, metavar="INFORME",
                      help="reutilizar un informe compatible de confianza sin convertir")
    cert.set_defaults(func=_certificar)

    d = sub.add_parser("destinos", help="a qué formatos se llega desde uno dado")
    d.add_argument("formato")
    d.set_defaults(func=_destinos)

    pl = sub.add_parser("plan", help="qué camino se elegiría, y qué se descarta")
    pl.add_argument("entrada")
    pl.add_argument("salida")
    _seleccion(pl)
    pl.set_defaults(func=_plan)
    return p


def _consola_utf8() -> None:
    """La consola de Windows es cp1252 y revienta con una flecha.

    Un conversor que no puede imprimir el nombre de un formato no es un
    conversor. `errors="replace"` para que, si el terminal no puede pintar el
    glifo, salga un interrogante y no una excepcion.
    """
    for f in (sys.stdout, sys.stderr):
        try:
            f.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


_ORDENES = {"convertir", "exportar-paginas", "lote", "motores", "destinos", "plan", "certificar", "ocr"}


def main(argv=None) -> int:
    """Punto de entrada del CLI. Códigos de salida — interfaz para terceros:

    - **0**: éxito. Incluye mostrar la ayuda (sin subcomando y sin 2 argumentos
      posicionales), `--version`/`-h`, y `convertir` cuando `ok` es verdadero
      —lo que abarca los veredictos `ok`, `ok_parcial` y `aviso` por igual:
      un `rc==0` NO garantiza una conversión perfecta, solo que se completó;
      el matiz vive en `veredicto` (texto) o en la clave `"veredicto"` (JSON).
    - **1**: fallo de NEGOCIO — la operación se entendió pero no se pudo
      completar: conversión rechazada (`convertir`), sin camino (`plan`), o
      un formato conocido sin destinos alcanzables con los motores presentes
      (`destinos`) o fallo de lectura, motor o publicación (`ocr`).
    - **130**: cancelación del OCR o del lote.
    - **2**: error de USO/ENTRADA — lo que argparse ya genera por su cuenta
      (`-h`/`--version` son excepción con 0), más `--params` no siendo JSON
      válido *o* siendo JSON válido pero no un objeto (ambos, MEDIDO, antes
      de esta ronda el segundo caso no se validaba y reventaba con un
      traceback), un formato desconocido en `destinos`, y no poder arrancar
      `FileX` (p. ej. `--raiz` inválido).

    **Hallazgo sin corregir** (`bench/pulido-cli.md` §1): un formato de
    destino que NINGÚN motor conoce da `2` en `destinos` (falla la validación
    léxica contra el vocabulario) pero `1` en `convertir`/`plan` (nunca
    consultan ese vocabulario: piden un camino al grafo y lo tratan como
    cualquier destino inalcanzable). Es la MISMA equivocación del usuario con
    dos códigos distintos — no se cambia aquí porque un script que ya
    dependa de uno de los dos se rompería sin aviso.
    """
    _consola_utf8()
    argv = list(argv if argv is not None else sys.argv[1:])

    # `filex a.png b.webp` sin subcomando: la forma corta del hito 1.
    # TIENE que detectarse ANTES de `parse_args`: los subparsers de argparse
    # validan el primer positional contra {convertir,motores,destinos,plan}
    # en cuanto lo ven, así que con un nombre de fichero ahí `parse_args`
    # aborta con `SystemExit(2)` ("invalid choice") antes de que el código
    # de más abajo pudiera mirar `args.orden is None` — la forma corta
    # estaba MUERTA desde el commit del hito 1 (MEDIDO: nunca se ejecutó).
    # La raíz es una opción global y su valor no es el archivo de entrada.
    inicio = 0
    prefijo_valido = True
    while inicio < len(argv):
        if argv[inicio] == "--raiz":
            if inicio + 1 >= len(argv) or argv[inicio + 1].startswith("-"):
                prefijo_valido = False  # argparse debe mostrar la ayuda global ante un error
            inicio += 2
        elif argv[inicio].startswith("--raiz="):
            inicio += 1
        else:
            break
    resto = [a for a in argv[inicio:] if not a.startswith("-")]
    if len(resto) == 2 and resto[0] not in _ORDENES:
        argv.insert(inicio, "convertir")

    orden = argv[inicio] if inicio < len(argv) else None
    if prefijo_valido and orden == "lote":
        p = construir_parser(solo_lote=True)
    else:
        p = construir_parser(solo_conversion=prefijo_valido and orden in ("convertir", "exportar-paginas"))
    args = p.parse_args(argv)
    if args.orden is None:
        p.print_help()
        return 0

    entrada = args.entrada if args.orden == "convertir" else None
    if args.orden == "lote":
        if args.entradas == ["-"]:
            args.entradas = [line.rstrip("\r\n") for line in sys.stdin]
        if not args.entradas or any(e in ("", "-") or "\0" in e for e in args.entradas):
            p.error("indica rutas no vacías o '-' como única entrada para leer stdin")
        if len({formatos.normaliza(Path(e).suffix) for e in args.entradas}) == 1:
            entrada = args.entradas[0]
    try:
        if entrada is not None:
            fx = FileX(raices_lectura=args.raiz, entrada_unica=entrada)
        else:
            fx = FileX(raices_lectura=args.raiz)
    except ValueError as e:
        print(f"no se puede arrancar: {e}", file=sys.stderr)
        return 2
    if args.raiz is None and args.orden in ("convertir", "exportar-paginas", "lote", "ocr"):
        print("aviso: sin --raiz no hay lista blanca (denegar por defecto está "
              "desactivado)", file=sys.stderr)
    return args.func(fx, args)


if __name__ == "__main__":
    raise SystemExit(main())
