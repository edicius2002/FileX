# Verificación de imágenes y documentos empaquetados

**MEDIDO el 22/12/2026** en Windows x64, Python 3.11.18, ImageMagick
7.1.2-38 y Docker 29.7.2 con `filex-c13@3def4d4b4071`.

```sh
python -X utf8 -m unittest pruebas.test_verificacion_cobertura
python -m filex certificar --repetir
```

Frente a 0.1.0, 20 salidas de imagen y 24 conversiones documentales pasaron
de parciales a completas. Las 16 pruebas del módulo incluyen controles de
geometría, compresión RLE8, máscara ICO, transparencia GIF, estructura XML,
relaciones entre archivos y conservación de signos y cifras de las celdas.

Al comparar el texto de documentos se normalizan Unicode y espacios. Esto
permite detectar pérdida de caracteres y cambios de orden, pero no evalúa
maquetación ni separaciones entre palabras. Hubo cuatro diferencias al convertir
HTML a DOCX, EPUB y ODT y al convertir EPUB a DOCX. Pandoc había incorporado
un título o fecha al cuerpo. Solo se acepta ese prefijo si coincide con el
metadato de origen, aparece en la posición y estructura previstas y todo el
cuerpo esperado sigue presente.

**PENDIENTE** · Cinco conversiones de Calibre con MOBI o AZW3 mantienen
verificación parcial. Las variantes de documentos que no permiten extraer
texto comparable requieren comprobación independiente.
