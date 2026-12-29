import { invoke } from "@tauri-apps/api/core";

export type Metodo = "inspect" | "list_targets" | "convert" | "batch" | "ocr" | "job";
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
