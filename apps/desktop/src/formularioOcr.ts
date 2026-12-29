import { type CatalogoOcr, type OpcionesOcr } from "./ocr";

const el = (id:string) => document.getElementById(id)!;
const input = (id:string) => el(id) as HTMLInputElement;
const select = (id:string) => el(id) as HTMLSelectElement;
const motor = select("engine");
const output = select("ocr-format");
const device = select("device");
const language = select("language");
const profile = select("profile");
const layer = select("layer");
const confirm = input("confirm-raster");
const engines: Record<string,string> = {
  rapidocr:"RapidOCR", easyocr:"EasyOCR", paddleocr:"PaddleOCR", tesseract:"Tesseract",
};
const languages: Record<string,string> = {
  auto:"Automático", es:"Español", en:"Inglés", "es+en":"Español e inglés",
  "zh-Hans":"Chino simplificado", "zh-Hant":"Chino tradicional",
  "zh-Hans+en":"Chino simplificado e inglés", "zh-Hant+en":"Chino tradicional e inglés",
};

function fill(control: HTMLSelectElement, keys: string[], labels: Record<string,string>) {
  const previous = control.value;
  control.replaceChildren(...keys.map(k => new Option(labels[k] ?? k.replaceAll("_", " "), k)));
  if (keys.includes(previous)) control.value = previous;
}

function render() {
  const tess = motor.value === "tesseract";
  const rapid = motor.value === "rapidocr";
  if (!tess) output.value = "txt";
  if (tess) device.value = "cpu";
  device.disabled = tess;
  const pdf = output.value === "pdf";
  const isProfile = rapid && !!profile.value;
  el("profiles").hidden = !rapid;
  el("profile-hint").hidden = !isProfile;
  el("extra").hidden = pdf || isProfile;
  el("rows-field").hidden = tess;
  for (const option of language.options) {
    option.disabled = isProfile && profile.value.startsWith("chino_")
      && option.value !== "auto" && !option.value.startsWith("zh-");
  }
  if (language.selectedOptions[0]?.disabled) language.value = "auto";
  layer.options[1]!.disabled = pdf || isProfile;
  if (layer.value === "completar" && (pdf || isProfile)) layer.value = "conservar";
  el("raster").hidden = layer.value !== "forzar";
  el("layer-hint").textContent = pdf
    ? "El PDF buscable se genera en escala de grises. Si ya contiene texto, selecciona Forzar OCR para sustituirlo."
    : "Se conserva el orden del intervalo elegido. Máximo de 100 páginas.";
  el("ocr-hint").textContent = (tess ? "Tesseract usa CPU. " : "PDF buscable selecciona Tesseract y CPU. ")
    + (rapid || motor.value === "paddleocr" ? "El modelo es multilingüe. " : "")
    + "Solo se usan modelos locales. No se descargan durante la conversión.";
}

export function setupOcr(catalog: CatalogoOcr, pdf: boolean, changed: boolean) {
  fill(motor, catalog.motores, engines);
  fill(language, catalog.idiomas, languages);
  fill(profile, ["", ...catalog.perfiles], { "":"General" });
  output.options[1]!.disabled = !catalog.motores.includes("tesseract");
  el("pdf-settings").hidden = !pdf;
  if (changed) {
    input("pages").value = "";
    layer.value = "conservar";
    confirm.checked = false;
  }
  render();
}

el("ocr-settings").addEventListener("change", e => {
  if (e.target === output && output.value === "pdf") motor.value = "tesseract";
  if (e.target === motor && motor.value !== "tesseract") device.value = "auto";
  if (e.target !== confirm) confirm.checked = false;
  render();
});
input("pages").oninput = () => { confirm.checked = false; };

export function opcionesOcr(entrada:string, carpeta:string): OpcionesOcr {
  const pdf = /\.pdf$/i.test(entrada);
  return {
    entrada, carpeta, motor:motor.value, dispositivo:device.value as OpcionesOcr["dispositivo"],
    formato:output.value as OpcionesOcr["formato"], idioma:language.value,
    perfil:el("profiles").hidden ? "" : profile.value,
    paginas:pdf ? input("pages").value : "", ppp:pdf ? input("dpi").valueAsNumber : 200,
    capa:pdf ? layer.value as OpcionesOcr["capa"] : "conservar",
    confirmado:confirm.checked,
    filas:!el("extra").hidden && !el("rows-field").hidden && input("rows").checked,
    local:!el("extra").hidden && input("local-profile").checked,
  };
}
