import { invoke } from "@tauri-apps/api/core";

function record(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

export function leerDestinos(reply: unknown, id: string): string[] {
  if (!record(reply) || reply.version !== 1 || reply.id !== id || "error" in reply
    || !record(reply.resultado) || reply.resultado.origen !== "png") {
    throw new Error("Invalid desktop response");
  }
  const formats = reply.resultado.destinos;
  if (!Array.isArray(formats) || !formats.every((f) => typeof f === "string")) {
    throw new Error("Invalid format list");
  }
  return formats;
}

export async function conectar(): Promise<string[] | null> {
  const selected = await invoke<boolean>("seleccionar_raices");
  if (!selected) return null;
  const id = crypto.randomUUID();
  const peticion = { version: 1, id, metodo: "list_targets", args: { formato_origen: "png" } };
  return leerDestinos(await invoke<unknown>("solicitar", { peticion }), id);
}
