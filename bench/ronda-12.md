# Ronda 12 · OCR en MCP y en carpetas

23/12/2026. Windows x64, Python 3.11. Los recuentos de conversiones proceden
de la [ronda 11](ronda-11.md). El OCR se comprueba por separado.

## Integración y privacidad

Con el SDK MCP 2.4.0, un cliente por stdio anunció primero la carpeta A
y después la B mediante `notifications/roots/list_changed`. Se observaron
dos consultas de raíces para cuatro inspecciones. Tras la notificación se
denegó A y se admitió B. El SDK emitió un aviso de obsolescencia de roots.
Se mantiene pendiente la observación en el cliente interactivo original.

El monitor ejecutó Tesseract sobre un PNG sintético y guardó los 13
caracteres esperados en TXT. Se comprobó con un doble de motor el rechazo
de opciones y rutas antes del alta, la cancelación durante la lectura,
la preservación de una salida existente y la ausencia del texto de prueba
en los resultados del trabajo. El monitor excluye el directorio de salida.

```powershell
python -X utf8 -m unittest pruebas.test_ocr.SuperficiesOCR pruebas.test_hito4.ServidorReal pruebas.test_buscable_r11
python ci/paquete.py --sin-red
```

La instalación aislada del wheel 0.2.0 conservó los cinco archivos de sondeos.
El cliente real requiere el SDK y la prueba de PDF necesita Ghostscript y
Tesseract con español e inglés.

## PDF buscable

En la primera página del inventario de ganadería de R8 a 400 ppp, Tesseract
5.5.0 produjo 410 palabras. Ghostscript recuperó la capa y coincidieron las
frecuencias de caracteres por página tras normalizar Unicode e ignorar los
espacios. Se comprobó también un PDF sintético de dos páginas. El control
con datos simulados incluye una página vacía, un intervalo desplazado y una
cifra alterada. El cotejo detecta pérdidas de caracteres al generar el PDF.
La exactitud frente al original, las posiciones y el orden de selección
requieren controles independientes.

## Entorno y límites

En un contenedor desechable basado en `filex-c13:latest`, `msgconvert`
fallaba al cargar `Email::Address`. Tras instalar `libemail-address-perl`
1.913-1 pasaron `perl -c /usr/bin/msgconvert` y la consulta de ayuda.
La receta incorpora la dependencia. Falta reconstruir la imagen completa
y comprobar una conversión MSG real antes de anunciar esa ruta.

La lectura de 5.796 MiB libres quedó por debajo del mínimo de 6.000 MiB
para las pruebas GPU. El banco largo de CPU sigue pendiente de consolidación.
RapidOCR completó el primer caso D2 con 3 arranques, 20 lecturas calientes
y lotes de 1, 10 y 50. Hubo carga concurrente. No se extrapolan tiempos
aislados. Quedan fuera de esta medición Linux nativo y otro equipo físico.
