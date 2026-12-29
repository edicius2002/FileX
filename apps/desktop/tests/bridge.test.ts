import { expect, it } from "vitest";
import { leerDestinos } from "../src/bridge";

it("requires a matching response and a list of formats", () => {
  const reply = {version: 1, id: "123", resultado: {origen: "png", destinos: ["webp"]}};
  expect(leerDestinos(reply, "123")).toEqual(["webp"]);
  for (const bad of [
    {...reply, id: "abc"}, {...reply, version: 2}, {...reply, error: "error"},
    {...reply, resultado: {origen: "png", destinos: [true]}},
    {...reply, resultado: {origen: "pdf", destinos: []}},
  ]) {
    expect(() => leerDestinos(bad, "123")).toThrow();
  }
});
