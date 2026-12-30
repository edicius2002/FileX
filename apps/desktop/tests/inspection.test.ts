import { invoke } from "@tauri-apps/api/core";
import { beforeEach, expect, it, vi } from "vitest";
import { inspeccionarLista } from "../src/filex";

vi.mock("@tauri-apps/api/core", () => ({ invoke: vi.fn() }));
const send = vi.mocked(invoke);
const calls: string[][] = [];

beforeEach(() => {
  calls.length = 0;
  send.mockReset();
  send.mockImplementation(async (_, args) => {
    const { peticion } = args as {peticion: {id: string; metodo: string; args: {entradas: string[]}}};
    const paths = peticion.args.entradas;
    calls.push(paths);
    if (peticion.metodo !== "inspect_batch" ||
        new TextEncoder().encode(JSON.stringify(peticion)).length >= 65536) throw new Error();
    const elementos = paths.map(path => path === "missing" ? null :
      {firma: "png", ancho: 3, alto: 2, tiene_alfa: true, aviso: path === "wrong.jpg"});
    return {version: 1, id: peticion.id, resultado: {elementos}};
  });
});

it("keeps input order, individual errors and extension warnings across groups", async () => {
  const paths = Array.from({length: 100}, (_, i) => "file " + i);
  paths[31] = "missing";
  paths[32] = "wrong.jpg";
  const info = new Map<string, string>();
  await inspeccionarLista(paths, info);
  expect(calls.map(c => c.length)).toEqual([32, 32, 32, 4]);
  expect([...info.keys()]).toEqual(paths);
  expect(info.get("missing")).toBe("No se pudo inspeccionar");
  expect(info.get("wrong.jpg")).toMatch(/Comprueba la extensión/);
  expect(info.get("file 99")).toBe("PNG · 3 × 2 px · Transparencia");
});

it("counts UTF-8 and escaped path bytes before issuing a group", async () => {
  const paths = Array.from({length: 7}, (_, i) => "C:\\" + "中文\\".repeat(2500) + i);
  const info = new Map<string, string>();
  await inspeccionarLista(paths, info);
  expect(calls.map(c => c.length)).toEqual([3, 3, 1]);
  expect([...info.values()].every(v => v.startsWith("PNG"))).toBe(true);
});

it("does not associate a short reply with the wrong files", async () => {
  const info = new Map<string, string>();
  send.mockImplementationOnce(async (_, args) => ({
    version: 1, id: (args as {peticion: {id:string}}).peticion.id, resultado: {elementos: [{}]},
  }));
  await inspeccionarLista(["a", "b"], info);
  expect([...info.values()]).toEqual(["No se pudo inspeccionar", "No se pudo inspeccionar"]);
});
