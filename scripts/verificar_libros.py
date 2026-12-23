"""Interfaz de las pruebas históricas del lector de libros de FileX."""
from filex.libros import Muestra, _palmdoc, _texto_palmdoc, desglosar_muestra


def leer_muestra(datos, formato):
    """Devuelve título y texto del cuerpo, incluida la tabla de contenidos."""
    libro = desglosar_muestra(datos, formato)
    return libro.titulo, (libro.texto + " " + libro.indice).rstrip()
