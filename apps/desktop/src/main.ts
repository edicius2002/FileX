import { isTauri } from "@tauri-apps/api/core";
import { conectar } from "./bridge";
import "./styles.css";

const status = document.querySelector<HTMLElement>("#status")!;
const button = document.querySelector<HTMLButtonElement>("#connect")!;
const detail = document.querySelector<HTMLElement>("#detail")!;

if (isTauri()) {
  button.hidden = false;
  button.addEventListener("click", async () => {
    button.disabled = true;
    status.textContent = "Connecting to FileX…";
    detail.textContent = "";
    try {
      const formats = await conectar();
      status.textContent = formats === null ? "Selection cancelled" : "Python connected";
      if (formats !== null) {
        detail.textContent = formats.length ? "PNG → " + formats.join(" · ") : "No PNG targets available.";
      }
    } catch {
      status.textContent = "Could not connect to FileX";
      detail.textContent = "Check the Python installation and choose data folders outside the app’s state directory.";
    } finally {
      button.disabled = false;
    }
  });
} else {
  status.textContent = "Open the Tauri app to connect to Python.";
}
