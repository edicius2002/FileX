import { expect, it } from "vitest";
import { estadoVisible, paginar, validarTrabajo, reintentar } from "./trabajos";

const job_id = "123456789abc";
const base = { job_id, estado: "completed" };

it("muestraAvisoAunqueComplete", () => {
  const r = validarTrabajo({ ...base, veredicto: "aviso", hallazgos: ["aviso/P1"] });
  expect(estadoVisible(r)).toBe("Completado con avisos");
  expect(r.hallazgos).toEqual(["aviso/P1"]);
  expect(estadoVisible(validarTrabajo({ ...base, veredicto: "ok", aviso: true }))).toContain("avisos");
});

it("indicaCoberturaParcial", () => {
  expect(estadoVisible(validarTrabajo({ ...base, veredicto: "ok_parcial" }))).toContain("parcial");
  expect(estadoVisible(validarTrabajo(base))).toContain("Sin veredicto");
  expect(estadoVisible(validarTrabajo({ ...base, veredictos: { ok: 2, aviso: 0, fallo: 0, ok_parcial: 1 } }))).toContain("parcial");
});

it("listaFallosPaginados", async () => {
  const page = (p: number) => validarTrabajo({
    job_id, estado: "failed", fallidos: 41, n: 41, convertidos: 0,
    fallos: Array.from({length: p === 3 ? 1 : 20}, (_, i) => ({indice: 20 * (p - 1) + i + 1})),
    ...(p < 3 ? { siguiente_pagina_fallos: p + 1 } : {}),
  });
  const called: number[] = [];
  const all = await paginar(page(1), async p => { called.push(p); return page(p); });
  expect(called).toEqual([2, 3]);
  expect(all.map(f => f.indice)).toEqual(Array.from({length:41}, (_, i) => i + 1));
  expect(reintentar(["a","b","c"], [{indice:2}])).toEqual(["b"]);
  await expect(paginar(page(1), async () => page(1))).rejects.toThrow();
});

it("cancelacionPendiente", () => {
  const r = validarTrabajo({ job_id, estado: "working", motor_detenido: true });
  expect(estadoVisible(r, true)).toBe("Cancelación pendiente");
  expect(estadoVisible(validarTrabajo({ ...base, estado:"cancelled" }), true)).toBe("Cancelado");
  expect(() => validarTrabajo({ ...base, estado:"ok" })).toThrow();
  expect(() => validarTrabajo({ ...base, veredicto:"completed" })).toThrow();
});
