import { objeto, cadenas, invalido } from "./filex";

const estados = ["working", "completed", "cancelled", "failed"] as const;
const veredictos = ["ok", "ok_parcial", "aviso", "fallo"] as const;
type Veredicto = typeof veredictos[number];
export type Fallo = { indice: number; motivo?: string };
export interface Trabajo {
  job_id: string;
  estado: typeof estados[number];
  veredicto?: Veredicto;
  veredictos?: Record<Veredicto, number>;
  sondeo_ms?: number;
  aviso?: boolean;
  incierto?: boolean;
  ruta_salida?: string;
  bytes?: number;
  motivo?: string;
  motor?: string;
  idioma_pedido?: string;
  dispositivo?: string;
  dispositivo_pedido?: string;
  perfil_documental?: string;
  paginas?: number;
  paginas_nativas?: number;
  paginas_mixtas?: number;
  paginas_con_aviso?: number[];
  caracteres?: number;
  texto_nativo?: boolean;
  alternativa_cpu?: boolean;
  n?: number;
  convertidos?: number;
  fallidos?: number;
  hallazgos?: string[];
  sin_verificar?: {paso: number; controles: string[]}[];
  motores?: string[];
  fallos?: Fallo[];
  siguiente_pagina_fallos?: number;
}

function entero(x: unknown, min = 0): x is number {
  return typeof x === "number" && Number.isSafeInteger(x) && x >= min;
}

export function validarTrabajo(x: unknown): Trabajo {
  if (!objeto(x) || typeof x.job_id !== "string" || !/^[a-f0-9]{12}$/.test(x.job_id)
    || !estados.some(s => x.estado === s)) throw invalido();
  if ("veredicto" in x && !veredictos.some(v => x.veredicto === v)) throw invalido();
  const counts = x.veredictos;
  if (counts !== undefined && (!objeto(counts) || !veredictos.every(v => entero(counts[v])))) throw invalido();
  for (const key of ["n","convertidos","fallidos","bytes","paginas","paginas_nativas","paginas_mixtas","caracteres"]) {
    if (key in x && !entero(x[key])) throw invalido();
  }
  for (const key of ["sondeo_ms","siguiente_pagina_fallos"]) {
    if (key in x && !entero(x[key], 1)) throw invalido();
  }
  for (const key of ["aviso","incierto","texto_nativo","alternativa_cpu"]) {
    if (key in x && typeof x[key] !== "boolean") throw invalido();
  }
  for (const key of ["hallazgos","motores"]) {
    if (key in x && !cadenas(x[key])) throw invalido();
  }
  for (const key of ["ruta_salida","motivo","motor","idioma_pedido","dispositivo","dispositivo_pedido","perfil_documental"]) {
    if (key in x && typeof x[key] !== "string") throw invalido();
  }
  if ("paginas_con_aviso" in x && (!Array.isArray(x.paginas_con_aviso)
      || !x.paginas_con_aviso.every(n => entero(n, 1)))) throw invalido();
  if ("sin_verificar" in x && (!Array.isArray(x.sin_verificar) || !x.sin_verificar.every(
    p => objeto(p) && entero(p.paso, 1) && cadenas(p.controles)))) throw invalido();
  if ("fallos" in x && (!Array.isArray(x.fallos) || !x.fallos.every(
    f => objeto(f) && entero(f.indice, 1) && (!("motivo" in f) || typeof f.motivo === "string")))) throw invalido();
  return x as unknown as Trabajo;
}

export function estadoVisible(t: Trabajo, cancelando = false): string {
  if (t.incierto) return "Resultado incierto. Revisa la carpeta de salida.";
  if (t.estado === "working") return cancelando ? "Cancelación pendiente" : "Convirtiendo…";
  if (t.estado === "cancelled") return "Cancelado";
  if (t.estado === "failed" || t.veredicto === "fallo" || t.veredictos?.fallo) return "Conversión con fallos";
  if (!t.veredicto && !t.veredictos) return "Completado · Sin veredicto";
  if (t.veredicto === "ok_parcial" || t.veredictos?.ok_parcial || t.sin_verificar?.length)
    return "Completado con verificación parcial";
  if (t.veredicto === "aviso" || t.aviso || t.veredictos?.aviso) return "Completado con avisos";
  return "Conversión verificada";
}

export async function paginar(first: Trabajo, consultar: (p:number) => Promise<Trabajo>): Promise<Fallo[]> {
  let current = first;
  let page = 1;
  const all: Fallo[] = [];
  const seen = new Set<number>();
  while (true) {
    if (current.job_id !== first.job_id || current.estado !== first.estado
        || current.fallidos !== first.fallidos || current.n !== first.n) throw invalido();
    for (const f of current.fallos ?? []) {
      if (seen.has(f.indice) || f.indice > (first.n ?? 0)) throw invalido();
      seen.add(f.indice);
      all.push(f);
    }
    if (!current.siguiente_pagina_fallos) break;
    if (current.siguiente_pagina_fallos !== ++page || !current.fallos?.length ||
        all.length >= (first.fallidos ?? 0)) throw invalido();
    current = await consultar(page);
  }
  if (all.length !== (first.fallidos ?? 0)) throw invalido();
  return all;
}

export function reintentar(paths: string[], failures: Fallo[]): string[] {
  return failures.map(f => {
    const path = paths[f.indice - 1];
    if (!path) throw invalido();
    return path;
  });
}
