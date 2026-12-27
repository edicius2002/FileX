"""Stage verified OCR output on each target volume and publish without replacement."""

from contextlib import ExitStack, contextmanager
import os
from pathlib import Path
import tempfile

from .confinamiento import Denegado, _ruta_real_de_fd


@contextmanager
def _directory(fx, parent):
    real = (fx.confinamiento.resolver(str(parent), escritura=True)
            if fx.confinamiento else os.path.realpath(parent))
    if os.name == "nt":
        yield Path(real)
        return
    fd = os.open(real, os.O_DIRECTORY | os.O_RDONLY)
    try:
        if _ruta_real_de_fd(fd) != real:
            raise Denegado()
        yield Path(f"/proc/self/fd/{fd}")
    finally:
        os.close(fd)


def _owned(path, identity):
    try:
        return os.path.samestat(path.lstat(), identity)
    except FileNotFoundError:
        return False


def _remove(path, identity):
    if _owned(path, identity):
        path.unlink()


def _verify(stream, data):
    stream.seek(0)
    if stream.read(len(data) + 1) != data:
        raise ValueError("OCR output verification failed")


def publish(fx, outputs, check):
    """Close streams before removing Windows links. Roll back only our own inodes."""
    with ExitStack() as directories, ExitStack() as rollback:
        staged = []
        with ExitStack() as cleanup, ExitStack() as files:
            for path, data in outputs:
                check()
                parent = directories.enter_context(_directory(fx, path.parent))
                stream = files.enter_context(tempfile.NamedTemporaryFile(
                    dir=parent, prefix=".filex-", delete=False))
                identity = os.fstat(stream.fileno())
                tmp = Path(stream.name)
                cleanup.callback(_remove, tmp, identity)
                if os.name == "nt" and Path(_ruta_real_de_fd(stream.fileno())) != tmp:
                    raise Denegado()
                stream.write(data)
                stream.flush()
                _verify(stream, data)
                staged.append((tmp, parent / path.name, identity, stream, data, path))
            for tmp, target, identity, *_ in staged:
                check()
                if not _owned(tmp, identity):
                    raise Denegado()
                rollback.callback(_remove, target, identity)
                os.link(tmp, target)
            for _, target, identity, stream, data, path in staged:
                check()
                if not _owned(path, identity) or not _owned(target, identity):
                    raise Denegado()
                _verify(stream, data)
        check()
        rollback.pop_all()
