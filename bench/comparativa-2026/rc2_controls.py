"""Compare local non-OCR fixtures and replay archived outputs without editing them."""

import json
import sys
from collections import Counter
from pathlib import Path

from evaluar import audit, digest, interfaces, office, rtf_positions
from referencia import jobs, root

from filex import contrato

HERE = Path(__file__).parent


def read(path):
    return json.loads(path.read_bytes())


def check_local(run, services):
    baseline = read(HERE / "filex.json")["base"]
    current = audit(run)
    assert set(current) == {"I1", "I2", "I3", "V1", "A1", "D1", "G1", "G2"}
    for case, row in current.items():
        old = baseline[case]
        assert row["source"] == old["source"] and row["verdict"] == old["verdict"], case
        changed = sorted(k for k in old.keys() | row.keys() if old.get(k) != row.get(k))
        print(case, row["verdict"], row["sha256"], changed)
    assert current["I1"]["alpha_equal"] and current["I2"]["avif"]
    assert current["I2"]["same_pixel_count"] and current["I3"]["same_pixel_count"]
    assert current["I3"]["rgb_diff_pixels"] == baseline["I3"]["rgb_diff_pixels"]
    for case in ("A1", "V1", "G1"):
        assert current[case]["sha256"] == baseline[case]["sha256"]
    assert current["D1"]["pages"] == baseline["D1"]["pages"]
    assert rtf_positions(root / "base/G2.rtf") == baseline["G2"]["positions"]
    positions = current["G2"]["positions"]
    assert (
        current["G2"]["image"]
        and min(positions) >= 0
        and positions == sorted(positions)
    )

    inputs = read(HERE / "controles.json")["inputs"]
    batch = {p: v for p, v in inputs.items() if "inputs/B1/" in p}
    assert len(batch) == 10
    for path, record in batch.items():
        assert digest(Path(path).read_bytes()) == record["sha256"]
    checks = interfaces(services)
    for kind in ("http", "mcp"):
        assert checks[f"{kind}-I1"]["identical"]
        assert checks[f"{kind}-D1"]["pages"] == current["D1"]["pages"]
        result = checks[f"{kind}-B1"]
        assert (
            result["identical"] and len(result["names"]) == result["convertidos"] == 9
        )
        assert result["fallidos"] == 1
        assert read(services / f"{kind}-B1.json")["fallos"][0]["indice"] == 10
    assert checks["G3"] == ["pptx", "png", "jpg"]
    assert read(services / "sin-gs-G3.json")["veredicto"] == "aviso"
    for i in (1, 2, 3):
        result = read(services / "alternativas" / f"G3segunda{i}.json")
        assert not result["ok"] and "Ghostscript" in result["motivo"]
    print("B1 G3 X1 passed")


def check_archive():
    records = read(HERE / "replay.json")
    counts = Counter()
    changes = set()
    for row in records:
        case = row["case"]
        src, ext = jobs[case]
        dest = root.parent / row["path"]
        assert digest(dest.read_bytes()) == row["sha256"], row["path"]
        result = contrato.verificar(str(dest), str(src), {"destino": ext}, None)
        issues = [
            [h["regla"], h["severidad"]]
            for h in result["hallazgos"]
            if h["severidad"] != "informativo"
        ]
        counts[case, result["veredicto"]] += 1
        if result["veredicto"] != row["verdict"] or issues != [
            h[:2] for h in row["issues"]
        ]:
            assert row["verdict"] == "ok_parcial" and result["veredicto"] == "aviso"
            assert issues == [["P1", "aviso"]] and len(office(dest)) == 1
            changes.add(row["path"])
    assert len(records) == 52
    assert changes == {f"B/trans-out/D1{s}.pdf" for s in ("", "b", "c")}
    print(counts, sorted(changes))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so assertions are enabled.")
    check_local(root / sys.argv[1], root / sys.argv[2])
    check_archive()
