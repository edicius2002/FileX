"""Extracción de las cargas contrastadas con los índices por el lector de FileX."""
from filex.verificador import _avi_opendml, _SinCobertura


def cargas(datos: bytes) -> list[bytes]:
    """Mantiene el contrato de una sola pista de la ronda 8."""
    unica, = cargas_por_pista(datos)
    return unica


def cargas_por_pista(datos: bytes) -> list[list[bytes]]:
    """Copia los cuadros únicamente para el contraste de píxeles con FFmpeg."""
    cuadros = []
    try:
        _avi_opendml(datos, cuadros)
    except _SinCobertura as e:
        raise ValueError(str(e)) from e
    return cuadros
