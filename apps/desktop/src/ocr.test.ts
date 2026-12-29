import { describe, expect, it, vi } from "vitest";
import { capacidadesOcr, construirOcr, iniciarOcr, resumenOcr, type OpcionesOcr } from "./ocr";
import { validarTrabajo } from "./trabajos";

const options: OpcionesOcr = {
  entrada: "/in/muestra.pdf", carpeta: "/out", formato: "txt", motor: "rapidocr",
  dispositivo: "auto", idioma: "es", ppp: 200, paginas: "2-4", capa: "conservar",
};

describe("OCR local", () => {
  it("conserva el texto nativo y limita las páginas", () => {
    const req = construirOcr(options);
    expect(req.salida).toBe("/out/muestra.ocr.txt");
    expect(req.paginas).toBe("2-4");
    expect(req).not.toHaveProperty("forzar_ocr");
    for (const paginas of ["0","1,2","4-2","1-101","2147483648"]) {
      expect(() => construirOcr({...options, paginas})).toThrow();
    }
    expect(() => construirOcr({...options, ppp: 401})).toThrow();
  });

  it("exige confirmación para rasterizar y Tesseract en CPU para PDF", () => {
    const force = {...options, motor:"tesseract", dispositivo:"cpu", formato:"pdf", capa:"forzar"} as const;
    expect(() => construirOcr(force)).toThrow(/rasteriz/i);
    const confirmed = {...force, confirmado:true};
    expect(construirOcr(confirmed)).toMatchObject({salida:"/out/muestra.ocr.pdf", forzar_ocr:true});
    expect(() => construirOcr({...confirmed, dispositivo:"cuda"})).toThrow();
    expect(() => construirOcr({...confirmed, motor:"easyocr"})).toThrow();
    expect(() => construirOcr({...confirmed, capa:"completar"})).toThrow();
  });

  it("valida perfiles y limita las opciones a las admitidas", () => {
    expect(capacidadesOcr({firma:"png", motores_ocr:["rapidocr"], idiomas_ocr:["auto"],
      perfiles_ocr:["chino_auto"]})?.perfiles).toEqual(["chino_auto"]);
    expect(capacidadesOcr({firma:"texto"})).toBeNull();
    expect(() => capacidadesOcr({firma:"png", motores_ocr:[42]})).toThrow();
    expect(() => construirOcr({...options, perfil:"chino_auto"})).toThrow();
    expect(() => construirOcr({...options, perfil:"historico_auto", filas:true})).toThrow();
    expect(construirOcr({...options, perfil:"chino_auto", idioma:"zh-Hant"}))
      .toMatchObject({perfil_documental:"chino_auto", idioma:"zh-Hant"});
  });

  it("envía el dispositivo solicitado y reutiliza el identificador", async () => {
    const id = crypto.randomUUID();
    const invoke = vi.fn(async () => ({version:1,id,resultado:{job_id:"123456789abc",estado:"working"}}));
    vi.stubGlobal("window",{__TAURI_INTERNALS__:{invoke}});
    try {
      await iniciarOcr({...options, dispositivo:"cuda"}, id);
      expect(invoke).toHaveBeenCalledWith("solicitar", {peticion: expect.objectContaining({
        id, metodo:"ocr", args:expect.objectContaining({dispositivo:"cuda"})
      })}, undefined);
    } finally {
      vi.unstubAllGlobals();
    }
  });

  it("distingue CPU alternativa y páginas nativas sin transcripción", () => {
    const result = {job_id:"123456789abc", estado:"completed", paginas:3, paginas_nativas:1,
      dispositivo:"cpu", alternativa_cpu:true, motor:"rapidocr", texto:"PRIVADO", paginas_con_aviso:[3]};
    const summary = resumenOcr(validarTrabajo(result)).join(" ");
    expect(summary).toMatch(/CPU como alternativa/);
    expect(summary).toContain("1 con texto nativo");
    expect(summary).not.toContain("PRIVADO");
    expect(() => validarTrabajo({...result, paginas_con_aviso:["PRIVADO"]})).toThrow();
  });
});
