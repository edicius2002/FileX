import { cadenas, invalido, objeto, solicitar } from "./filex";
import { validarTrabajo, type Trabajo } from "./trabajos";

export interface OpcionesOcr {
  entrada: string;
  carpeta: string;
  motor: string;
  dispositivo: "auto" | "cpu" | "cuda";
  idioma: string;
  formato: "txt" | "pdf";
  ppp: number;
  paginas: string;
  capa: "conservar" | "completar" | "forzar";
  confirmado?: boolean;
  perfil?: string;
  filas?: boolean;
  local?: boolean;
}

export interface CatalogoOcr {
  motores: string[];
  idiomas: string[];
  perfiles: string[];
}

export function capacidadesOcr(x: unknown): CatalogoOcr | null {
  if (!objeto(x) || !("motores_ocr" in x)) return null;
  if (!cadenas(x.motores_ocr) || !cadenas(x.idiomas_ocr) || !cadenas(x.perfiles_ocr)
      || !x.motores_ocr.length || !x.idiomas_ocr.length) throw invalido();
  return { motores:x.motores_ocr, idiomas:x.idiomas_ocr, perfiles:x.perfiles_ocr };
}

export function construirOcr(op: OpcionesOcr): Record<string, unknown> {
  const pdf = /\.pdf$/i.test(op.entrada);
  const buscable = op.formato === "pdf";
  const tess = op.motor === "tesseract";
  const paginas = op.paginas.trim();
  if (!pdf && !/\.(png|jpe?g)$/i.test(op.entrada)) throw new Error("Elige un PNG, JPEG o PDF.");
  if (tess && op.dispositivo !== "cpu") throw new Error("Tesseract requiere CPU.");
  if (buscable && (!tess || op.local)) throw new Error("El PDF buscable requiere Tesseract en CPU sin perfil local.");
  if (tess && op.filas) throw new Error("Tesseract no admite el modo por filas.");
  if (!Number.isInteger(op.ppp) || op.ppp < 72 || op.ppp > 400) throw new Error("Elige entre 72 y 400 ppp.");
  if (!pdf && (paginas || op.capa !== "conservar")) throw new Error("Las páginas solo se aplican a PDF.");
  if (paginas) {
    const match = /^([1-9]\d{0,9})(?:-([1-9]\d{0,9}))?$/.exec(paginas);
    const first = Number(match?.[1]);
    const last = Number(match?.[2] ?? first);
    if (!match || first > last || last > 2147483647 || last - first >= 100)
      throw new Error("Elige una página o un intervalo de hasta 100 páginas, por ejemplo 2-4.");
  }
  if (op.capa === "forzar" && !op.confirmado) throw new Error("Confirma la rasterización del PDF.");
  if (op.capa === "completar" && buscable) throw new Error("Completar texto requiere salida TXT.");
  if (op.perfil) {
    if (op.motor !== "rapidocr" || buscable || op.filas || op.local || op.capa === "completar")
      throw new Error("El perfil documental requiere RapidOCR a TXT sin otros ajustes de lectura.");
    if (op.perfil.startsWith("chino_") && op.idioma !== "auto" && !op.idioma.startsWith("zh-"))
      throw new Error("Elige un idioma chino o automático para este perfil.");
  }
  const filename = op.entrada.split(/[\\/]/).pop()!.replace(/\.[^.]+$/, "") + ".ocr." + op.formato;
  const salida = op.carpeta.replace(/[\\/]$/, "") + (op.carpeta.includes("\\") ? "\\" : "/") + filename;
  return {
    entrada: op.entrada, salida, motor:op.motor, dispositivo:op.dispositivo, idioma:op.idioma, ppp:op.ppp,
    ...(paginas && {paginas}),
    ...(op.perfil && {perfil_documental:op.perfil}),
    ...(op.filas && {por_filas:true}),
    ...(op.local && {perfil_local:true}),
    ...(op.capa === "completar" && {completar_texto:true}),
    ...(op.capa === "forzar" && {forzar_ocr:true}),
  };
}

export function iniciarOcr(opciones: OpcionesOcr, id = crypto.randomUUID()): Promise<Trabajo> {
  return solicitar("ocr", construirOcr(opciones), validarTrabajo, id);
}

const motivos: Record<string,string> = {
  ocr_no_disponible: "Comprueba el motor, los modelos locales y el dispositivo. Si elegiste CUDA, FileX no cambia a CPU sin permiso.",
  ocr_no_validado: "Revisa el archivo, las páginas y los recursos de OCR. Para sustituir texto nativo en un PDF buscable, confirma la rasterización.",
  ocr_fallido: "Comprueba el intérprete y los archivos del motor local.",
  destino_existente: "Ya existe el destino. Elige otra carpeta.",
};

export function resumenOcr(t: Trabajo): string[] {
  const info: string[] = [];
  if (t.motivo) info.push(motivos[t.motivo] ?? t.motivo.replaceAll("_", " "));
  if (t.motor) info.push([t.motor, t.dispositivo?.toUpperCase(), t.idioma_pedido, t.perfil_documental].filter(Boolean).join(" · "));
  if (t.paginas !== undefined) {
    info.push([t.paginas === 1 ? "1 página" : t.paginas + " páginas",
      t.paginas_nativas ? t.paginas_nativas + " con texto nativo conservado" : "",
      t.paginas_mixtas ? t.paginas_mixtas + " con texto combinado" : "",
      t.caracteres !== undefined ? t.caracteres + " caracteres" : ""].filter(Boolean).join(" · "));
  }
  if (t.alternativa_cpu) info.push("Se usó CPU como alternativa en modo automático.");
  if (t.paginas_con_aviso?.length) info.push("Comprueba la lectura y el orden en las páginas " + t.paginas_con_aviso.join(", ") + ".");
  if (t.perfil_documental) info.push("Perfil experimental. Coteja las cifras y el orden con el original.");
  return info;
}
