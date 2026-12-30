import { invoke, isTauri } from "@tauri-apps/api/core";
import { listen } from "@tauri-apps/api/event";
import { cadenas, formatosComunes, inspeccion, inspeccionarLista, invalido, Rechazo, solicitar } from "./filex";
import { estadoVisible, paginar, reintentar, validarTrabajo, type Fallo, type Trabajo } from "./trabajos";
import { capacidadesOcr, construirOcr, iniciarOcr, resumenOcr, type CatalogoOcr } from "./ocr";
import { opcionesOcr, setupOcr } from "./formularioOcr";
import "./styles.css";

const el = (id: string) => document.getElementById(id)!;
const button = (id: string) => el(id) as HTMLButtonElement;
const format = el("format") as HTMLSelectElement;
const quality = el("quality") as HTMLSelectElement;
const name = (path: string) => path.split(/[\\/]/).pop() ?? path;
const extension = (path: string) => /\.([a-z0-9]{1,16})$/i.exec(name(path))?.[1]?.toLowerCase() ?? "";
const wait = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));
const native = isTauri();

let inputs: string[] = [];
let output = "";
let ocrMode = false;
let catalog: CatalogoOcr | null = null;
let working = false;
let selecting = false;
let cancelling = false;
let active = "";
let failed: string[] = [];
let recover: (() => Promise<void>) | null = null;
const metadata = new Map<string, string>();

function note(message = "") {
  el("notice").textContent = message;
  el("notice").hidden = !message;
}

function describe(error: unknown) {
  if (error instanceof Error) return error.message;
  if (error === "python_no_disponible") return "No se encontró Python. Comprueba FILEX_PYTHON.";
  if (error === "peticion_invalida") return "Selecciona archivos locales o reduce el tamaño del lote.";
  return "No se pudo conectar con FileX. Revisa el intérprete y las carpetas elegidas.";
}

function controls() {
  const locked = working || selecting || !!recover;
  const ready = inputs.length === 1 && !!catalog;
  button("convert-mode").disabled = button("ocr-mode").disabled = locked;
  el("conversion-settings").hidden = ocrMode;
  el("ocr-settings").hidden = !ocrMode || !ready;
  (el("ocr-settings") as HTMLFieldSetElement).disabled = locked;
  el("ocr-empty").hidden = !ocrMode || ready;
  for (const id of ["add","clear","folder"]) button(id).disabled = locked || !native;
  for (const b of document.querySelectorAll<HTMLButtonElement>(".remove")) b.disabled = locked;
  format.disabled = locked || !format.value;
  quality.disabled = locked;
  el("image-settings").hidden = !["jpg","webp","avif"].includes(format.value);
  button("run").disabled = locked || !output || !inputs.length || (ocrMode ? !ready : !format.value);
  button("run").hidden = working;
  button("run").querySelector("span")!.textContent = ocrMode ? "Iniciar OCR" : inputs.length > 1
    ? "Convertir " + inputs.length + " archivos" : "Convertir";
  button("cancel").hidden = !working;
  button("cancel").disabled = !active || cancelling;
  button("cancel").textContent = cancelling ? "Cancelación pendiente" : "Cancelar trabajo";
  button("retry").hidden = !failed.length || locked;
  button("resume").hidden = !recover || working;
}

function mode(ocr: boolean) {
  ocrMode = ocr;
  document.body.classList.toggle("ocr", ocr);
  button("ocr-mode").setAttribute("aria-pressed", String(ocr));
  button("convert-mode").setAttribute("aria-pressed", String(!ocr));
  document.querySelector("h1")!.textContent = ocr ? "Extraer texto" : "Convertir archivos";
  document.querySelector(".intro")!.textContent = ocr
    ? "Reconoce un PDF, PNG o JPEG en tu equipo. Guarda el texto en un archivo nuevo."
    : "Elige uno o varios archivos y comprueba el resultado de la conversión.";
  document.querySelector("#drop strong")!.textContent = ocr ? "Arrastra tu documento aquí" : "Arrastra tus archivos aquí";
  el("result").hidden = true;
  failed = [];
  note();
  controls();
}
button("convert-mode").onclick = () => mode(false);
button("ocr-mode").onclick = () => mode(true);

function drawFiles() {
  el("count").textContent = String(inputs.length);
  el("drop").hidden = inputs.length > 0;
  el("list").hidden = !inputs.length;
  el("clear").hidden = !inputs.length;
  button("add").querySelector("span")!.textContent = inputs.length ? "Añadir archivos" : "Elegir archivos";
  el("list").replaceChildren(...inputs.map(path => {
    const li = document.createElement("li");
    const badge = document.createElement("span");
    badge.className = "badge";
    badge.textContent = extension(path).toUpperCase() || "?";
    const file = document.createElement("div");
    file.className = "file";
    const title = document.createElement("strong");
    title.className = "name";
    title.textContent = name(path);
    title.title = path;
    const info = document.createElement("small");
    info.textContent = metadata.get(path) ?? "Inspeccionando…";
    file.append(title, info);
    const remove = document.createElement("button");
    remove.className = "remove";
    remove.textContent = "×";
    remove.setAttribute("aria-label", "Quitar " + name(path));
    remove.onclick = () => select(() => retain(inputs.filter(p => p !== path)));
    li.append(badge, file, remove);
    return li;
  }));
  controls();
}

async function retain(paths: string[]) {
  await invoke("quitar_archivos", { conservar: paths });
  return paths;
}

async function inspect(paths: string[], changed = false) {
  if (paths.length > 1) return inspeccionarLista(paths, metadata);
  const path = paths[0];
  if (!path) return;
  try {
    const info = await solicitar("inspect", { ruta:path }, x => ({
      description: inspeccion(x), catalog: capacidadesOcr(x),
    }));
    metadata.set(path, info.description);
    if (inputs.length === 1 && /\.(png|jpe?g|pdf)$/i.test(path)) {
      catalog = info.catalog;
      if (catalog) setupOcr(catalog, extension(path) === "pdf", changed);
    }
  } catch {
    metadata.set(path, "No se pudo inspeccionar");
  }
}

async function select(action: () => Promise<unknown>) {
  if (selecting || working || recover) return;
  selecting = true;
  note();
  controls();
  try {
    const next = await action();
    if (next === null) return;
    if (!cadenas(next)) throw invalido();
    const changed = inputs.length !== next.length || inputs[0] !== next[0];
    inputs = next;
    catalog = null;
    failed = [];
    metadata.clear();
    el("result").hidden = true;
    const previous = format.value;
    format.replaceChildren(new Option(inputs.length ? "Consultando formatos…" : "Selecciona archivos primero", ""));
    drawFiles();
    if (!inputs.length) return;
    const sources = inputs.map(extension);
    const options = sources.includes("") ? [] : await formatosComunes(sources);
    if (options.length) {
      format.replaceChildren(...options.map(d => new Option(d.toUpperCase(), d)));
      if (options.includes(previous)) format.value = previous;
      else if (options.includes("webp")) format.value = "webp";
    } else {
      format.replaceChildren(new Option("Sin formatos comunes",""));
      if (!ocrMode) note("No hay un destino común disponible. Revisa las extensiones y los motores instalados.");
    }
    await inspect(inputs, changed);
  } catch (error) {
    note(describe(error));
    if (!format.value && inputs.length) format.replaceChildren(new Option("Sin conexión", ""));
  } finally {
    selecting = false;
    drawFiles();
  }
}

const pick = (soltar: boolean) => select(() => invoke("seleccionar_archivos", { soltar }));
button("add").onclick = () => pick(false);
button("clear").onclick = () => select(() => retain([]));
button("folder").onclick = () => select(async () => {
  const folder = await invoke<unknown>("seleccionar_salida");
  if (folder === null) return null;
  if (typeof folder !== "string" || !folder) throw invalido();
  output = folder;
  button("folder").querySelector("span")!.textContent = folder;
  button("folder").title = folder;
  return inputs;
});
format.onchange = () => {
  quality.value = "";
  controls();
};

function show(title: string, level: string, details: string[] = []) {
  el("result").hidden = false;
  el("result").dataset.level = level;
  el("status").textContent = title;
  el("details").replaceChildren(...details.map(text => {
    const p = document.createElement("p");
    p.textContent = text;
    return p;
  }));
}

function report(t: Trabajo, paths: string[], failures: Fallo[]) {
  const details: string[] = [];
  if (t.veredictos) {
    const v = t.veredictos;
    details.push(`${t.convertidos} de ${t.n} convertidos · ${v.ok} verificados · ${v.aviso} con avisos · ${v.ok_parcial} parciales · ${v.fallo} fallidos`);
    if (t.estado === "cancelled") details.push("Los archivos pendientes no se han procesado.");
  }
  if (t.ruta_salida) details.push(t.ruta_salida);
  if (t.bytes !== undefined) details.push(t.bytes.toLocaleString("es-PE") + " bytes");
  if (ocrMode) details.push(...resumenOcr(t));
  else if (t.motivo) details.push("Motivo · " + t.motivo.replaceAll("_", " "));
  if (t.motores?.length) details.push("Motores · " + t.motores.join(" → "));
  if (t.aviso) details.push("El motor ha comunicado un aviso. Revisa el resultado.");
  for (const h of t.hallazgos ?? []) details.push("Hallazgo · " + h);
  for (const p of t.sin_verificar ?? []) details.push("Paso " + p.paso + " sin verificar · " + p.controles.join(", "));
  for (const f of failures) {
    const path = paths[f.indice - 1];
    if (!path) throw invalido();
    details.push(`#${f.indice} · ${name(path)} · ${f.motivo?.replaceAll("_", " ") ?? "Error de conversión"}`);
  }
  if (!ocrMode && !t.incierto && t.estado === "failed") {
    failed = t.n === undefined && paths.length === 1 ? paths : reintentar(paths, failures);
    if (failed.length) details.push("Corrige los archivos en su ubicación original antes de reintentar.");
  }
  const status = estadoVisible(t).replace("Conversión", ocrMode ? "Lectura" : "Conversión");
  show(status, status.endsWith(" verificada") ? "ok" : "warning", details);
  el("result").scrollIntoView({block: "nearest"});
}

async function query(id: string, page = 1) {
  const t = await solicitar("job", { job_id:id, accion:"resultado", pagina_fallos:page }, validarTrabajo);
  if (t.job_id !== id) throw invalido();
  return t;
}

function start(paths: string[]) {
  if (working || selecting || recover || !paths.length || !output ||
      (ocrMode ? paths.length !== 1 || !catalog : !format.value)) return;
  const id = crypto.randomUUID();
  const target = format.value;
  const params = el("image-settings").hidden || !quality.value ? {} : {calidad: Number(quality.value)};
  const single = paths.length === 1;
  const first = paths[0]!;
  const ocr = ocrMode ? opcionesOcr(first, output) : null;
  if (ocr) {
    try { construirOcr(ocr); }
    catch (error) {
      note(describe(error));
      el("notice").scrollIntoView({block:"nearest"});
      return;
    }
  }
  const separator = output.includes("\\") ? "\\" : "/";
  const filename = name(first).replace(/\.[^.]+$/, "") + "." + target;
  const args = single
    ? {entrada:first, salida: output.replace(/[\\/]$/, "") + separator + filename, parametros:params}
    : {entradas:paths, directorio_salida:output, formato_destino:target, parametros:params};
  let known = "";
  async function execute() {
    const retrying = failed.length > 0;
    working = true;
    cancelling = false;
    failed = [];
    recover = null;
    note();
    controls();
    show(ocr ? "Preparando OCR…" : "Preparando conversión…", "working");
    try {
      if (retrying) {
        await inspect(paths);
        drawFiles();
      }
      const initial = known ? await query(known) :
        ocr ? await iniciarOcr(ocr, id) :
        await solicitar(single ? "convert" : "batch", args, validarTrabajo, id);
      known = active = initial.job_id;
      controls();
      let t = initial;
      if (t.estado !== "working") t = await query(known);
      while (t.estado === "working") {
        show(ocr && !cancelling ? "Reconociendo texto…" : estadoVisible(t, cancelling), "working");
        await wait(t.sondeo_ms ?? 1000);
        t = await query(known);
      }
      active = "";
      controls();
      const failures = await paginar(t, p => query(known, p));
      report(t, paths, failures);
    } catch (error) {
      if (!(error instanceof Rechazo) && error !== "peticion_invalida") recover = execute;
      show(recover ? "Conexión interrumpida" : ocr ? "No se pudo iniciar el OCR" : "No se pudo convertir",
           "warning", [describe(error)]);
    } finally {
      active = "";
      working = false;
      controls();
    }
  }
  void execute();
}

el("ocr-settings").addEventListener("input", () => {
  note();
  el("result").hidden = true;
});
button("run").onclick = () => start([...inputs]);
button("retry").onclick = () => start([...failed]);
button("resume").onclick = () => { if (recover) void recover(); };
button("cancel").onclick = async () => {
  if (!active || cancelling) return;
  const id = active;
  cancelling = true;
  controls();
  show("Cancelación pendiente", "working");
  try {
    await solicitar("job", { job_id:id, accion:"cancelar" }, validarTrabajo);
  } catch (error) {
    if (active === id) {
      note(describe(error));
      cancelling = false;
      controls();
    }
  }
};

controls();
if (native) {
  void listen("archivos-soltados", () => pick(true)).catch(() => note("Usa Elegir archivos para añadir entradas."));
} else {
  note("Abre FileX en la aplicación de escritorio para seleccionar y convertir archivos.");
}
