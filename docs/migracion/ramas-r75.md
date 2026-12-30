# R7.5 · Auditoría de ramas antes de integrar

**Integrar la línea de `main` hasta `1bac256` y conservar el trabajo de migración.** Fuera de esas dos líneas quedan dos fuentes de material distinto que merece revisión por separado, el piloto local `ocr/espanol-historico` y las pruebas y herramientas de `origin/integra/cobertura`. Las otras divergencias tienen equivalentes en la historia común. No se recomienda fusionar ramas antiguas en bloque ni eliminar referencias a partir de este inventario.

## Cortes y alcance

La comparación fija `nucleo/migracion-base` en `aa84db9` (R3) y `main` en `1bac256`. Excluye el trabajo de R4 a R7 sin registrar en ese corte y cualquier integración posterior. El inventario inicial contó 35 ramas locales y 22 referencias de seguimiento remoto, además del alias `origin/HEAD` hacia `origin/main`. Ambas copias de `main` coincidían.

El 30 de diciembre se contrastó el inventario con `git ls-remote --heads origin`. GitHub confirmó `1bac256` para `main` y 24 ramas. Se trajeron las dos referencias ausentes del inventario inicial sin cambiar ramas locales. La punta `3196a0b` de `origin/ocr-chino/v2-integracion` ya era antepasada de ambos cortes por #46. La punta `c191917` de `origin/dependabot/github_actions/acciones-7663241d60` solo actualiza acciones en cuatro flujos de CI. Su revisión queda separada.

El último antepasado común es `8da7911` (#47). Desde allí, migración suma 24 commits y toca 101 rutas. La otra línea suma siete commits, tres de fusión y cuatro de contenido, y toca 24 rutas. Ambas cambian `filex/cli.py`, `filex/mcp.py`, `filex/ocr.py` y `filex/servicio.py`. Esta intersección identifica dónde revisar contratos, sin predecir los conflictos del árbol R7.

| Aporte acumulado de main | Commits de contenido | Qué preservar al integrar |
| --- | --- | --- |
| #48 | `af6c8d7` | Herramientas de evaluación OCR R6, reglas y pruebas |
| #49 | `661e1e6`, `52045fc` | Segunda lectura opcional en CLI y MCP, diagnóstico vertical y revisión |
| #50 | `e29ef5a` | CUDA explícita en los cinco modos experimentales, comprobación del dispositivo y CPU para el modo automático experimental |

Las tres ramas de esas entregas ya están en `main`. Aplicar también sus parches por separado duplicaría trabajo. Revisar la carga diferida de la CLI, la firma y descripción de MCP, la propagación de opciones por el servicio separado y el comportamiento del OCR habitual sin opciones experimentales. Comprobar el paquete instalado con y sin motores opcionales.

## Las 35 ramas locales

Las columnas R3 y main indican cuántos commits de la punta faltan en la historia de cada corte, incluidas las fusiones. Cero significa que Git alcanza la punta desde el corte o que son idénticos. El número por sí solo no determina si falta una función. La última columna compara la referencia del mismo nombre bajo `origin/`. Un guion indica que no se encontró en la copia local.

| Rama local | Punta | R3 | main | Evidencia | origin |
| --- | --- | --- | --- | --- | --- |
| `cpu/r1-audio` | `1e82798` | 3 | 3 | Parches | — |
| `cpu/r1-n40` | `86309bd` | 3 | 3 | Parches | — |
| `cpu/r10-formatos` | `84b3dd6` | 2 | 2 | Parches | — |
| `cpu/r10-ocr` | `b0dd657` | 2 | 2 | Parches | — |
| `cpu/r10-rutas` | `cd6f166` | 2 | 2 | Parches | — |
| `cpu/r9-contenedores` | `43a9858` | 1 | 1 | Parches | — |
| `cpu/r9-libros` | `11fd0d9` | 1 | 1 | Parches | — |
| `cpu/r9-ocr` | `e21a9ac` | 1 | 1 | Parches | — |
| `edicius2002/organize-sequential-work` | `de26516` | 0 | 0 | Historia | Igual |
| `feat/ocr-chino-historico` | `9b6f51c` | 0 | 0 | Historia | Igual |
| `gpu/r1-columnas` | `40a5ba6` | 3 | 3 | Parches | — |
| `integracion/ocr-cpu-28` | `e1deda8` | 0 | 0 | Historia | Igual |
| `integracion/ocr-experimental-mcp` | `52045fc` | 4 | 0 | #49 | Igual |
| `integracion/ocr-r6-5149` | `af6c8d7` | 1 | 0 | #48 | Igual |
| `integration/comparativa-cuda` | `eed1cf8` | 2 | 2 | Árbol #36 | Igual |
| `integration/fiabilidad` | `6e69e0a` | 1 | 1 | Parches | Igual |
| `integration/ocr-gpu` | `b7cc6b9` | 1 | 1 | Parches | Igual |
| `main` | `1bac256` | 7 | 0 | #48 a #50 | Igual |
| `nucleo/base-estable-0.1.0` | `38e6895` | 4 | 4 | Árbol #34 | Igual |
| `nucleo/migracion-base` | `aa84db9` | 0 | 24 | Migración | — |
| `nucleo/r1-matriz` | `f6ed2ab` | 0 | 0 | Historia | `ee30cb4` |
| `nucleo/r10-p1` | `455b639` | 0 | 0 | Historia | — |
| `nucleo/r11-p1` | `0ad3213` | 0 | 0 | Historia | — |
| `nucleo/r12-ocr` | `ee30cb4` | 0 | 0 | Historia | — |
| `nucleo/r13-ocr` | `60284f0` | 0 | 0 | Historia | Igual |
| `nucleo/r9-fidelidad` | `d615d96` | 0 | 0 | Historia | — |
| `ocr-chino/primera-version` | `40c8302` | 0 | 0 | Historia | Igual |
| `ocr-chino/r1-pilotos` | `b37f020` | 0 | 0 | Historia | — |
| `ocr-chino/r2-pilotos` | `336978c` | 0 | 0 | Historia | — |
| `ocr-chino/r3-pilotos` | `5335885` | 0 | 0 | Historia | — |
| `ocr-chino/r4-integracion` | `07f9a83` | 0 | 0 | Historia | Igual |
| `ocr/espanol-historico` | `671e1c2` | 1 | 1 | Piloto R9 | — |
| `ocr/experimental-cuda` | `e29ef5a` | 6 | 0 | #50 | Igual |
| `orden/english-docs` | `793a3af` | 0 | 0 | Historia | Igual |
| `piloto/ocr-r4-tanda1-01` | `9173d67` | 0 | 0 | Historia | — |

De las 35 puntas, 17 ya son alcanzables desde R3 y 20 desde main. De las 14 que quedan fuera de ambas historias, 11 suman 20 parches que tienen equivalentes en ambos cortes según `git cherry`. Otras dos reproducen árboles completos de la historia común, aunque los parches individuales difieren tras agrupar commits.

| Punta | Commit integrado | Árbol idéntico |
| --- | --- | --- |
| `38e6895` | `15ff7c3` (#34) | `8f196583dfbd` |
| `eed1cf8` | `03d3c9c` (#36) | `a577907e2cb1` |

La equivalencia histórica deja abierta la posibilidad de cambios posteriores. La decimocuarta rama, `671e1c2`, contiene el piloto descrito más abajo.

## Las 22 referencias del inventario inicial

Quince referencias coinciden en nombre y punta con la local. La decimosexta, `origin/nucleo/r1-matriz`, apunta a `ee30cb4`, también punta local de `nucleo/r12-ocr`. Los dos cortes incluyen tanto esa revisión como `f6ed2ab`. Las otras seis carecen de rama local homónima.

| Referencia | Punta | R3 | main | Evidencia |
| --- | --- | --- | --- | --- |
| `origin/archivo/ronda-14-worker1` | `790364f` | 6 | 6 | B3, las 11 rutas cambiadas coinciden con #15 |
| `origin/archivo/ronda-14-worker2` | `93ceb73` | 2 | 2 | C36, C28 y C16, las 11 rutas cambiadas coinciden con #15 |
| `origin/edicius2002/filex-ci-publica` | `a712bd1` | 0 | 0 | Historia |
| `origin/filex-ci-windows-trazas` | `1da9148` | 0 | 0 | Historia |
| `origin/integra/cobertura` | `84fc094` | 43 | 43 | 34 commits sin fusión y nueve fusiones, requiere selección |
| `origin/orden/ronda-4` | `c6d5dce` | 0 | 0 | Historia |

Para los dos trabajos de la ronda 14 se comparó cada ruta modificada desde `49a102c` con su versión en `82cf1f3` (#15). La coincidencia incluye modo y objeto Git en las 22 rutas. El resto del árbol podía incluir otros trabajos.

## Material para revisar por separado

### Distribución y regresiones en `84fc094`

Desde `474227b`, la rama toca 197 rutas. En cada corte faltan 180, dos siguen en la versión de partida y 15 cambiaron de otra forma. Esta comparación de archivos permite localizar pruebas y herramientas. Para decidir qué código sigue haciendo falta hay que comparar comportamientos.

1. **Distribución documental en R8.** Estudiar `docker/c13.lock.json`, `docker/construir_c13.py` y `docker/verificar_c13.py` de `c5a9fb8`. La rama comprueba la identidad de una imagen local para Linux amd64 y ejecuta pruebas sin red de Pandoc, LibreOffice y Calibre. La receta de R3 ya fija la base por digest. Revalidar la imagen final y sus motores en el entorno de destino antes de anunciar capacidades. El registro antiguo corresponde a una imagen sin publicar.
2. **HTTP.** En R3, `_cuerpo` puede consumir el cuerpo y llamar a `_rechazo`, que vuelve a leerlo. Revisar las pruebas de `f29e4dc` para distinguir el rechazo anterior a la lectura del posterior y comprobar el reinicio por solicitud con conexión persistente. No hay evidencia que vincule este caso con el WebP ausente de A2.
3. **Windows y documentos.** R3 ya copia la entrada documental desde un descriptor validado mediante `_copiar_documento` en `filex/nucleo.py`. Contrastar la duplicación del descriptor en Windows con `c790bdf` y los alias de rutas cortas con `ed2bf09`. Conservar la comprobación de estabilidad de la fuente. En limpieza, probar la fecha futura con umbral cero y positivo de `bc1d1fe` antes de modificar la protección de directorios recientes.
4. **Cobertura y CLI.** Seleccionar casos de `pruebas/test_cob_*.py` y sus datos sintéticos, junto con `test_cr002_isobmff.py`. R3 ya maneja el prefijo `--raiz` en la forma corta y trata las ediciones AAC en `verificador.py`. Probar otras opciones con valor y comparar los veredictos antes de portar cambios. Descartar los sondeos antiguos como fuente de certificación actual.

### Revisión manuscrita en `671e1c2`

Desde `2bf71a6` el piloto añade 37 rutas en `bench/` y `pruebas/`, ausentes de ambos cortes. El informe `bench/ocr-espanol-historico.md` describe el visor R9 sin conexión, la separación entre propuestas y etiquetas y la validación de revisiones exportadas. El trabajo complementa el OCR regional de #47. La rama no modifica `filex/`.

Conservar el piloto para revisar el flujo de adjudicación y las pruebas con datos sintéticos. La reproducción completa requiere el lote privado, que queda fuera de Git. El informe indica que las mismas 28 referencias provisionales sirvieron para elegir y medir la regla. No extrapolar esa cifra a documentos nuevos ni incluir el lote en la distribución.

## Repetición de la auditoría

En PowerShell, usar las puntas de las tablas aunque las ramas hayan avanzado. Para cada punta, repetir la comparación con ambos cortes. `git cherry` omite fusiones y marca con `-` los parches equivalentes. Un `+` requiere revisar árboles o rutas antes de decidir.

```powershell
git for-each-ref --format="%(refname) %(objectname:short) %(symref)" refs/heads refs/remotes
git merge-base aa84db9 1bac256
git rev-list --left-right --count aa84db9...1bac256
$punta = '84fc094'
foreach ($corte in 'aa84db9','1bac256') {
    git rev-list --count "$corte..$punta"
    git cherry $corte $punta
    git diff --stat "$corte...$punta"
}
git rev-parse '38e6895^{tree}' '15ff7c3^{tree}' 'eed1cf8^{tree}' '03d3c9c^{tree}'
foreach ($punta in '790364f','93ceb73') {
    $rutas = git diff --name-only 49a102c $punta
    git diff --name-only $punta 82cf1f3 -- $rutas
}
```

Para cuantificar las rutas del piloto y de la rama de cobertura, enumerar `git diff --name-only` entre cada base y punta. Comparar las entradas de `git ls-tree -r` de esas rutas en la base, la punta y cada corte. Se revisó código e historia sin ejecutar los bancos, instalar motores ni cambiar referencias.
