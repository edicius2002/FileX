import { describe, expect, it } from "vitest";
import config from "../src-tauri/tauri.conf.json";
import pkg from "../package.json";

describe("desktop development build", () => {
  it("uses the same loopback server and port in Vite and Tauri", () => {
    const url = new URL(config.build.devUrl);
    expect(url.hostname).toBe("127.0.0.1");
    expect(pkg.scripts.dev).toContain(`--host ${url.hostname}`);
    expect(pkg.scripts.dev).toContain(`--port ${url.port} --strictPort`);
  });

  it("keeps packaging disabled and limits resources to local assets", () => {
    expect(config.bundle.active).toBe(false);
    expect(config.app.security.csp).toContain("default-src 'self'");
    expect(config.app.security.capabilities).toEqual([{
      identifier: "desktop-drop", windows: ["main"],
      permissions: ["core:event:allow-listen", "core:event:allow-unlisten"],
    }]);
  });
});
