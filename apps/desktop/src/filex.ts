import { invoke } from "@tauri-apps/api/core";

export type Metodo = "inspect" | "inspect_batch" | "list_targets" | "convert" | "batch" | "ocr" | "job";
export const invalido = () => new Error("FileX devolvió una respuesta inesperada.");
export function objeto(x: unknown): x is Record<string,unknown> {
  return x !== null && typeof x === "object" && !Array.isArray(x);
}
export function cadenas(x: unknown): x is string[] {
  return Array.isArray(x) && x.every(v => typeof v === "string");
}

const errores: Record<string,string> = {
  destino_repetido: "Dos archivos producirían el mismo nombre. Renombra uno o retíralo de la lista.",
  destino_existente: "Ya existe un archivo de salida. Elige otra carpeta para conservarlo.",
  operacion_rechazada: "Revisa los archivos, el formato y los permisos de la carpeta.",
  peticion_invalida: "Comprueba las opciones o reduce el tamaño del lote.",
  conflicto: "El identificador pertenece a otro trabajo.",
  desconocido: "El trabajo no pertenece a esta sesión.",
  ocupado: "FileX está ocupado. Vuelve a consultar el trabajo.",
};
export class Rechazo extends Error {}

export function respuesta<T>(reply: unknown, id: string, validar: (dato: unknown) => T): T {
  if (!objeto(reply) || reply.version !== 1 || reply.id !== id ||
      ("resultado" in reply) === ("error" in reply)) throw invalido();
  if ("error" in reply) {
    if (typeof reply.error !== "string") throw invalido();
    throw new Rechazo(errores[reply.error] ?? "FileX no pudo procesar la solicitud.");
  }
  return validar(reply.resultado);
}

export async function solicitar<T>(metodo: Metodo, args: Record<string,unknown>,
                                  validar: (dato: unknown) => T, id = crypto.randomUUID()): Promise<T> {
  const peticion = { version: 1, id, metodo, args };
  const reply = await invoke<unknown>("solicitar", { peticion });
  return respuesta(reply, id, validar);
}

export function destinos(x: unknown): string[] {
  if (!objeto(x) || typeof x.origen !== "string" || !cadenas(x.destinos) ||
      !x.destinos.every(d => /^[a-z0-9]{1,16}$/i.test(d))) throw invalido();
  return x.destinos;
}

export function inspeccion(x: unknown): string {
  if (!objeto(x)) throw invalido();
  const items = [typeof x.firma === "string" ? x.firma.toUpperCase() : "Firma desconocida"];
  if (typeof x.ancho === "number" && typeof x.alto === "number") items.push(x.ancho + " × " + x.alto + " px");
  if (x.tiene_alfa === true) items.push("Transparencia");
  if (x.aviso === true) items.push("Comprueba la extensión");
  return items.join(" · ");
}

export async function formatosComunes(origenes: string[]): Promise<string[]> {
  const sets = await Promise.all([...new Set(origenes)].map(o =>
    solicitar("list_targets", {formato_origen: o}, destinos)));
  return (sets[0] ?? []).filter(d => sets.every(list => list.includes(d))).sort();
}

// Leave room for the JSONL envelope, UUID and delimiter within 65,536 bytes.
function* grupos(paths: string[]) {
  const encoder = new TextEncoder();
  let chunk: string[] = [];
  let size = 0;
  for (const path of paths) {
    const bytes = encoder.encode(JSON.stringify(path)).length + 1;
    if (chunk.length && (chunk.length === 32 || size + bytes > 65000)) {
      yield chunk;
      chunk = [];
      size = 0;
    }
    chunk.push(path);
    size += bytes;
  }
  if (chunk.length) yield chunk;
}

export async function inspeccionarLista(paths: string[], metadata: Map<string, string>) {
  const error = "No se pudo inspeccionar";
  for (const entradas of grupos(paths)) {
    try {
      const rows = await solicitar("inspect_batch", { entradas }, x => {
        if (!objeto(x) || !Array.isArray(x.elementos) || x.elementos.length !== entradas.length)
          throw invalido();
        return x.elementos.map(row => row === null ? error : inspeccion(row));
      });
      entradas.forEach((path, i) => metadata.set(path, rows[i]!));
    } catch {
      for (const path of entradas) metadata.set(path, error);
    }
  }
}
