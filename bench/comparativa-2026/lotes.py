"""Repeat batch with the invalid source at varying positions over local HTTP."""

import json
import threading
import time
import urllib.request
from pathlib import Path

from filex import api
from filex.nucleo import FileX

work = Path(".venv-compara").resolve()
folder = work / "R" / "lotes"
folder.mkdir(exist_ok=False)
fx = FileX(raices_lectura=[str(work / "inputs")], raices_escritura=[str(folder)])
srv = api.construir(fx, host="127.0.0.1", puerto=0)
threading.Thread(target=srv.serve_forever, daemon=True).start()


def get(path, args=None):
    req = urllib.request.Request(
        f"http://127.0.0.1:{srv.server_port}/" + path,
        data=json.dumps(args).encode() if args else None,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.load(response)


try:
    for pos in [0, 4]:
        out = folder / str(pos)
        out.mkdir()
        names = sorted(str(p) for p in (work / "inputs/B1").glob("*.png"))
        names.insert(pos, names.pop())
        task = get(
            "lote",
            {
                "entradas": names,
                "directorio_salida": str(out),
                "formato_destino": "webp",
            },
        )
        for _ in range(900):
            r = get("trabajos/" + task["job_id"] + "?accion=resultado")
            if r.get("estado") != "working":
                break
            time.sleep(0.2)
        print(
            pos,
            r.get("estado"),
            r.get("convertidos"),
            r.get("fallidos"),
            "10.png" in json.dumps(r),
            sorted(p.name for p in out.glob("*.webp")),
        )
        (out / "result.json").write_text(json.dumps(r), encoding="utf8")
finally:
    srv.shutdown()
    srv.server_close()
