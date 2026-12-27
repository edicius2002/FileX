"""HTTP checks in the isolated network namespace of the Morphos container."""

import hashlib
import http.client
import io
import json
import time
from pathlib import Path

from PIL import Image, ImageChops

conn = http.client.HTTPConnection("127.0.0.1", 8080, timeout=30)
for i in range(25):
    try:
        conn.request("GET", "/api/v1/formats")
        response = conn.getresponse()
        body = response.read()
        print(response.status, body[:500])
        break
    except OSError:
        conn.close()
        time.sleep(0.5)
for k, filename, dst in [
    ("I1", "alpha.png", "webp"),
    ("I2", "tipico.png", "avif"),
    ("I3", "tipico.jpg", "png"),
]:
    path = Path("/in") / filename
    src = Image.open(path).convert("RGBA")
    body = (
        (
            f'--check\r\nContent-Disposition: form-data; name="targetFormat"\r\n\r\n{dst}\r\n--check\r\nContent-Disposition: form-data; name="uploadFile"; filename="{filename}"\r\nContent-Type: application/octet-stream\r\n\r\n'
        ).encode()
        + path.read_bytes()
        + b"\r\n--check--\r\n"
    )
    for i in range(3):
        conn.request(
            "POST",
            "/api/v1/upload",
            body,
            {"Content-Type": "multipart/form-data; boundary=check"},
        )
        response = conn.getresponse()
        data = response.read()
        out = Path("/out") / f"{k}-{i}.{dst}"
        out.write_bytes(data)
        line = {
            "case": k,
            "index": i,
            "status": response.status,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        }
        try:
            image = Image.open(io.BytesIO(data))
            line.update(format=image.format, dimensions=list(image.size))
            line["alpha_equal"] = (
                ImageChops.difference(
                    src.getchannel("A"), image.convert("RGBA").getchannel("A")
                ).getbbox()
                is None
            )
            line["identical_pixels"] = src.tobytes() == image.convert("RGBA").tobytes()
        except OSError:
            line["prefix"] = str(data[:55])
        print(json.dumps(line), flush=True)
