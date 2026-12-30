import { expect, it } from "vitest";
import { destinos, respuesta } from "../src/filex";

it("requires a matching response and a list of formats", () => {
  const reply = { version: 1, id: "123", resultado: { origen: "png", destinos: ["webp"] } };
  expect(respuesta(reply, "123", destinos)).toEqual(["webp"]);
  for (const bad of [
    {...reply, id: "abc"}, {...reply, version: 2}, {...reply, error: "error"},
    {...reply, resultado: {origen: "png", destinos: [true]}},
    {...reply, resultado: {origen: "png", destinos: ["../file"]}},
  ]) {
    expect(() => respuesta(bad, "123", destinos)).toThrow();
  }
});
