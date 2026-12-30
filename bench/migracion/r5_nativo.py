"""Aceptación de los diálogos de FileX en un escritorio privado de Windows.

Ejecutar desde la raíz con pywin32, Playwright, Git LFS, ImageMagick en PATH
y el host con custom-protocol. Véase docs/migracion/r5-nativo.md.
No cambia el escritorio activo ni envía entrada global.
"""
from __future__ import annotations

import os
from pathlib import Path
import shutil
import sys
import time
import uuid


def comprobar(page, raiz: Path, elegir):
    def archivo(subdir, nombre, fixture):
        ruta = raiz / subdir / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path("corpus/imagen") / fixture, ruta)
        return ruta

    png = archivo("área uno", "Lámina.雪 01.PNG", "alpha.png")
    jpg = archivo("área dos", "Foto 02.jpg", "tipico.jpg")
    vecino = archivo("área uno", "vecino.png", "trivial.png")
    subdir = "subcarpeta larga/" * 12
    while len(str(raiz / subdir)) <= 260:
        subdir += "subcarpeta larga/"
    largo = archivo(subdir, "prueba larga.png", "trivial.png")
    assert len(str(largo)) > 260
    firmas = {
        png: "PNG · 200 × 200 px · Transparencia",
        jpg: "JPEG · 1920 × 1080 px",
        largo: "PNG · 64 × 64 px",
    }

    def solicitar(metodo, **args):
        return page.evaluate("""async ([metodo, args]) => {
          const peticion = {metodo, args, version:1, id: crypto.randomUUID()};
          try { return await window.__TAURI_INTERNALS__.invoke("solicitar", {peticion}); }
          catch (e) { return e; }
        }""", [metodo, args])

    def verificar(*archivos):
        page.wait_for_selector("#add:enabled")
        filas = page.eval_on_selector_all("#list li", """rows => rows.map(li => {
            const name = li.querySelector('.name');
            return [name.title, name.textContent, li.querySelector('small').textContent];
        })""")
        print("Selección", [(nombre, texto) for _, nombre, texto in filas], flush=True)
        assert filas == [[str(p), p.name, firmas[p]] for p in archivos], filas
        assert page.is_disabled("#run")

    def destinos(ext):
        return set(solicitar("list_targets", formato_origen=ext)["resultado"]["destinos"])

    page.wait_for_selector("#add:enabled")
    assert solicitar("inspect", ruta=str(png)) == "sin_sesion"
    elegir(png)
    verificar(png)
    assert solicitar("inspect", ruta=str(vecino)) == "sin_sesion"
    assert solicitar("inspect_batch", entradas=[str(png), str(vecino)]) == "sin_sesion"
    elegir(png)
    verificar(png)
    elegir(jpg)
    verificar(png, jpg)
    comunes = destinos("png") & destinos("jpg")
    opciones = page.eval_on_selector_all("#format option", "opts => opts.map(o => o.value)")
    print("Formatos comunes", sorted(comunes), "Interfaz", opciones, flush=True)
    assert comunes, "Sin destinos comunes. Comprueba ImageMagick en PATH."
    assert sorted(comunes) == opciones
    page.eval_on_selector(".remove", "el => el.click()")
    verificar(jpg)
    assert solicitar("inspect", ruta=str(png)) == "sin_sesion"
    assert "resultado" in solicitar("inspect", ruta=str(jpg))
    page.eval_on_selector("#clear", "el => el.click()")
    verificar()
    assert solicitar("inspect", ruta=str(jpg)) == "sin_sesion"
    print("Permisos y duplicados correctos. Ruta larga de", len(str(largo)), "caracteres.", flush=True)
    elegir(largo)
    verificar(largo)
    elegir(largo)
    verificar(largo)


def main():
    import win32con as c
    import win32event
    import win32gui
    import win32process
    import win32service
    import pywintypes
    from playwright.sync_api import sync_playwright

    if not __debug__:
        raise RuntimeError("Usa Python sin -O para comprobar las aserciones.")
    exe = Path("target/debug/filex-desktop.exe").resolve(strict=True)
    nombre = "FileXR5" + uuid.uuid4().hex[:12]
    raiz = (Path(".filex-cache/r5-nativo") / nombre).resolve()
    raiz.mkdir(parents=True)
    print(raiz, flush=True)
    env = dict(os.environ, FILEX_PYTHON=os.environ.get("FILEX_PYTHON", sys.executable),
               FILEX_CACHE_DIR=str(raiz / "cache"), FILEX_CERROJO_DIR=str(raiz / "locks"),
               WEBVIEW2_USER_DATA_FOLDER=str(raiz / "webview"),
               WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS="--disable-gpu --disable-background-networking "
               "--remote-debugging-address=127.0.0.1 --remote-debugging-port=0")
    inicio = win32process.STARTUPINFO()
    inicio.lpDesktop = nombre
    inicio.dwFlags = c.STARTF_USESHOWWINDOW
    inicio.wShowWindow = c.SW_HIDE
    escritorio = win32service.CreateDesktop(nombre, 0, 0x1FF, None)

    def ventanas():
        for h in escritorio.EnumDesktopWindows():
            try:
                if win32process.GetWindowThreadProcessId(h)[1] == pid:
                    yield h, win32gui.GetClassName(h), win32gui.GetWindowText(h)
            except pywintypes.error as error:
                if error.winerror != 1400:  # Una ventana transitoria ya se cerró.
                    raise

    def elegir(ruta):
        page.eval_on_selector("#add", "el => el.click()")
        for _ in range(100):
            time.sleep(.15)
            for h, clase, titulo in ventanas():
                if clase != "#32770" or titulo != "Elegir archivos":
                    continue
                controles = []

                def buscar(w, _):
                    if win32gui.GetClassName(w) == "Edit" and win32gui.IsWindowVisible(w):
                        controles.append(w)
                    return True

                win32gui.EnumChildWindows(h, buscar, None)
                if not controles:
                    continue
                campo, = controles
                win32gui.SendMessage(campo, c.WM_SETTEXT, 0, str(ruta))
                win32gui.PostMessage(h, c.WM_COMMAND, c.IDOK, win32gui.GetDlgItem(h, c.IDOK))
                page.wait_for_selector("#add:enabled")
                return
        raise TimeoutError("No se abrió el selector nativo.")

    proceso = None
    try:
        proceso, _, pid, _ = win32process.CreateProcess(
            str(exe), f'"{exe}"', None, None, False, c.CREATE_NO_WINDOW, env, str(raiz), inicio)
        for _ in range(150):
            time.sleep(.2)
            puertos = list((raiz / "webview").rglob("DevToolsActivePort"))
            if puertos and puertos[0].stat().st_size:
                break
            if win32event.WaitForSingleObject(proceso, 0) == 0:
                raise RuntimeError("FileX se cerró durante el arranque.")
        else:
            raise TimeoutError("WebView2 no publicó su puerto temporal.")
        puerto = int(puertos[0].read_text().splitlines()[0])
        with sync_playwright() as pw:
            navegador = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{puerto}", timeout=20000)
            page = navegador.contexts[0].pages[0]
            page.set_default_timeout(20000)
            page.wait_for_url("http://tauri.localhost/")
            comprobar(page, raiz, elegir)
    finally:
        if proceso:
            for h, clase, titulo in ventanas():
                if clase == "#32770" or titulo == "FileX":
                    win32gui.PostMessage(h, c.WM_CLOSE, 0, 0)
            if win32event.WaitForSingleObject(proceso, 12000) != 0:
                win32process.TerminateProcess(proceso, 1)
        escritorio.CloseDesktop()


if __name__ == "__main__":
    main()
