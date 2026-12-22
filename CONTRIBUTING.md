# Cómo se trabaja en FileX

Proyecto de investigación **en español**. Informes, comentarios y mensajes de commit,
en español.

Este fichero es la versión corta y operativa. Las reglas completas —y las **129 trampas ya
pagadas**— están en [`CLAUDE.md`](CLAUDE.md), que es el documento más útil del repositorio
si vas a tocar algo. El inventario de trabajo, con su estado fila a fila, vive en
[`ESTADO-Y-REPARTO.md`](ESTADO-Y-REPARTO.md).

---

## 1. Alcance de la integración continua

| Flujo | Qué comprueba |
|---|---|
| [Integridad](.github/workflows/integridad.yml) | Nueve comprobaciones de documentación y evidencia. |
| [Linux](.github/workflows/suite.yml) | Descubrimiento completo con Python 3.11, 3.12 y 3.13. El trabajo de deriva compara la medición semanal con [linux-apto.json](ci/linux-apto.json). |
| [Windows](.github/workflows/windows-tests.yml) | Descubrimiento completo en NTFS con Python 3.11. La medición manual conserva las trazas por módulo para contrastar [windows-hosted-apto.json](ci/windows-hosted-apto.json). |
| [GPU en Windows](.github/workflows/windows-gpu.yml) | Flujo manual para un equipo autoalojado. Las pruebas de GPU se solicitan explícitamente. |

Windows descarga únicamente `trivial.png`, `tipico.png` y `tipico.jpg` de Git LFS para
probar conversiones reales con ImageMagick. Linux omite la descarga de Git LFS. Documenta
por separado los casos que requieren el resto del corpus, contenedores o GPU.
Añade los módulos nuevos a los inventarios
y contrasta los resultados del ejecutor. Los flujos instalan AnyIO para las pruebas
de sesiones MCP. Con Python 3.11 también ejecutan `python ci/paquete.py`. Si ya tienes
setuptools 77 o posterior y wheel, puedes usar `python ci/paquete.py --sin-red`.

Para contrastar las capacidades de una instalación, usa `python -m filex motores --json` y
`python -m filex certificar --repetir`. La certificación usa muestras locales y la suite
comprueba otras propiedades del código. Informa ambos resultados por separado. Los
informes de un equipo y su caché son datos locales. Para publicar mediciones reproducibles,
sigue las reglas de las secciones 3 y 4.

---

## 2. Los carriles

El reparto **no se turna, se reparte por recurso**. Es exclusión **estructural** en vez de
cooperativa, que es la lección de las trampas 33 y 90: si dos agentes nunca quieren la
misma tarjeta, no hay lock que coordinar.

| Carril | Recurso | Módulos que POSEE |
|---|---|---|
| `gpu/…` | La RTX 3060, con lock | `filex/gpu.py`, `filex/sidecar.py`, `bench/lib/harness.sh` |
| `cpu/…` | CPU y Docker | `filex/verificador.py`, `filex/motores.py`, `filex/api.py`, `filex/nucleo.py` |
| `nucleo/…` | Ninguno exclusivo | Cambios que cruzan carriles: se acuerdan antes |
| `orden/…` | Ninguno | Sólo documentación e inventario |

**Nadie toca los módulos de otro carril.** Y **un fichero de salida por agente**: dos
agentes no escriben nunca el mismo fichero.

Nombra la rama por su carril: `gpu/psm-suelo-ppp`, `cpu/g6-y-acuerdo-ocr`.

---

## 3. Marca cada afirmación MEDIDO o PENDIENTE

No es opcional: es lo que hace útil este repositorio.

- **MEDIDO** — hay un número, con `n`, y la orden que lo reproduce.
- **PENDIENTE** — se cree, se deduce o se ha leído en una documentación. No vale como base
  de una decisión.

**Reporta los fallos como fallos.** Un «no se pudo instalar» documentado mide el coste real
de integración, que es justo lo que hay que saber. Y **refutar una conclusión propia es el
resultado más valioso que puedes traer**: varios de los mejores hallazgos de aquí son
autocorrecciones.

---

## 4. El recuento de una suite necesita CUATRO declaraciones

Un `0 failed` no significa nada por sí solo. Hace falta decir las cuatro cosas, y esto está
medido (trampas 94 y 101):

1. **El intérprete.** Un `414 passed` con Python de WSL y un `408 passed` con el
   `python.exe` de Windows **miden cosas distintas**: las seis pruebas `win32` sólo corren
   con el segundo.
2. **El entorno.** Sin demonio de Docker, 12 pruebas **se saltan**: el hito 5 entero y la
   cancelación real de contenedor. Con Docker, aquel mismo día (31/08/2026):
   `420 passed · 2 skipped · 0 failed`. *(Las tres cifras de este punto y del anterior son
   del 31/08/2026 y muestran cómo cambia la cobertura según el entorno.)*
3. **Qué quedó fuera, y por qué.** Un salto honesto se declara; uno silencioso es un
   agujero.
4. **El estado de la máquina.** `test_cancelacion_procesos` dio **2 failed** en una tanda de
   544 s con la CPU al 50 %, y **15 passed en tres pasadas seguidas** con la máquina
   tranquila. Y el lock de GPU tomado por otro hace caer una prueba **que debe caer**.

Pega las cuatro en el PR. La plantilla ya las pide.

---

## 5. Antes de creerte un rojo

Tres formas de falso rojo, las tres pagadas:

- **El corpus son punteros de LFS.** Un worktree nuevo da `15 failed, 136 passed` sin que
  nadie haya tocado el código. `git lfs checkout` lo arregla, del almacén local y sin red
  (trampa 34).
- **El activo que juzgas no está versionado.** Las 53 salidas del patrón oro no existen en
  un clon: `referencia.json` trae la ruta absoluta y se remapea por nombre base
  (trampa 89).
- **El activo está PODADO CON SU ORDEN.** Mira el `MANIFIESTO.md` antes que el disco. Un
  rojo se investiga; un **bloqueo** se acepta, y esa asimetría lo hace más caro
  (trampa 95).

Y antes de culpar a un cambio: `git diff --stat <antes> <después> -- filex/ pruebas/`. Si
sale vacío, «lo rompió el merge» es imposible.

---

## 6. Peso del repositorio

**No versiones salidas binarias regenerables.** El repositorio ya pagó una vez este error:
986 MB de pack, 99,9 % binario.

Si generas salidas, **borra las grandes al terminar** y deja un `MANIFIESTO.md` con nombre,
`sha256`, tamaño y **la orden exacta que las reproduce**.

**Pero la palabra que manda es «regenerables».** `bench/salidas-competidores/` es
**evidencia forense irreproducible** —esos contenedores cambian de versión y sus fallos no
se vuelven a producir—, y borrarla destruiría la prueba de la tesis del proyecto. Si tu
salida es de esa clase, decláralo en `ci/evidencia-irreproducible.txt` **con su motivo y el
documento que lo sostiene**: la lista no perdona, exige una razón escrita (trampa 106).

`ci/integridad.py` lo comprueba con un **trinquete**: la deuda heredada se congela en
`ci/heredado.json` y no rompe nada, pero **lo nuevo rompe**. Y lo **arreglado** también,
para obligar a encoger la lista: sin esa tercera mitad el trinquete se afloja solo.

**Hoy las dos listas de `ci/heredado.json` están vacías** —la deuda de 3 binarios sueltos y
17 directorios sin manifiesto que se congeló el 01/09/2026 quedó cerrada—, así que cualquier
binario suelto o directorio de salidas sin manifiesto que aparezca a partir de ahora **rompe
la CI**, que es lo que se pretendía.

El manifiesto puede llamarse `MANIFIESTO-loquesea.md`: la comprobación acepta el prefijo,
no el nombre exacto.

El `corpus/` está en Git LFS. Ejecuta `git lfs pull` para reproducir las pruebas con archivos reales.

---

## 7. El flujo de un cambio

```sh
git switch -c gpu/lo-que-sea        # el prefijo es el carril
python3 -X utf8 ci/integridad.py    # comprueba documentación y evidencia
# … el trabajo, y su informe en bench/ …
git commit                          # PRONTO y a menudo: ver abajo
```

**Si vienes de fuera**, el camino es el corriente en GitHub: haz un *fork*, trabaja en una
rama con el prefijo de su carril, y abre el PR contra `main` rellenando la plantilla.

**Si tu sesión es la de un agente automatizado**, tu entrega es **la rama commiteada** y no
el PR: `gh auth` vive en el `home` de cada sesión, así que una sesión de agente **no tiene
credenciales de GitHub** — `git push` responde *«could not read Username»* y `gh auth
status` dice *«not logged into any host»*. Se midió el 01/09/2026, cuando una sesión terminó
su encargo entero y no pudo entregarlo. Quien tenga las credenciales empuja la rama, abre el
PR y lo fusiona cuando la CI pasa.

> **Commitea pronto y a menudo.** Ese mismo día caducaron dos sesiones con trabajo en el
> disco: una lo tenía todo commiteado y se recogió sin perder nada; la otra eran 18 ficheros
> sin commitear que hubo que rescatar con `git stash -u`. **Lo que se pierde cuando cae una
> sesión no es el trabajo: es el trabajo sin commitear.**

En el PR:

- **El informe va en `bench/`, uno por agente**, y se registra en la tabla de §1 de
  `ESTADO-Y-REPARTO.md`. `ci/integridad.py` falla si no está.
- **Mueve las filas del inventario** que cierres, y actualiza la línea «Salida esperada
  hoy». La CI comprueba que el recuento declarado y el medido coincidan.
- **Si añades una trampa**, va **al final**, nunca en medio: renumerar desplaza citas de
  ocho documentos y este repositorio ya lo pagó una vez. Actualiza el número en `README.md`
  y en §10 de `ESTADO-Y-REPARTO.md`; la CI comprueba que los tres coincidan y que no haya
  huecos.
- **Si citas un commit de TU PROPIA rama, dilo en el PR: el `--squash` lo mata.** Al fusionar con `--squash` y borrar la rama, esos commits dejan de ser alcanzables y la cita muere — y **no lo ves en tu máquina**, donde tu rama sigue viva. O se archiva la rama, o se cita algo que sobreviva. Trampa 115.
- **No cites un hash sin comprobarlo.** `git cat-file -e <hash>`. La CI lo hace por ti, y
  si el hash es de otro repositorio decláralo en `ci/citas-ajenas.txt` con una línea que
  diga de dónde sale.

---

## 8. Reglas de invocación que no se negocian

Salen de la evidencia, no del gusto. Están enteras en `CLAUDE.md` §5.

- Motores como **proceso separado, sin shell**, argumentos en array y `stdin=DEVNULL`.
- **Verificar la salida siempre**, en cinco puntos — y el quinto **no se puede verificar a
  posteriori**: hay que estar mirando cuando el motor escribe.
- **Timeouts explícitos, y DENTRO de la orden.** Un tope que sólo mata al cliente no es un
  tope: tres `soffice` colgados sobrevivieron 37 minutos al `taskkill` del padre.
- **Directorio de trabajo desechable por conversión.** Hay motores que escriben en el `cwd`.
- **Sondear capacidades en ejecución, no deducirlas.** `av1_nvenc` aparece listado y no
  funciona.
- **Nunca devolver `stderr` crudo al modelo.**
- **Dos intentos por problema**, luego documenta el error exacto y sigue. Nada de bucles de
  reintento.
