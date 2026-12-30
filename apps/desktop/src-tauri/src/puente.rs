//! Native owner of one persistent FileX interpreter per authorized session.
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::{
    io::{BufRead, BufReader, Read, Write},
    path::{Path, PathBuf},
    process::{Child, Command, Stdio},
    sync::mpsc::{self, Sender},
    thread,
    time::{Duration, Instant},
};
use uuid::Uuid;

const MAX_REQUEST: usize = 65536;
const MAX_REPLY: u64 = 1024 * 1024;

#[derive(Debug, Serialize)]
#[serde(rename_all = "snake_case")]
pub enum ErrorPuente {
    SinSesion,
    PeticionInvalida,
    PythonNoDisponible,
    Desconectado,
    RespuestaInvalida,
    Ocupado,
}

#[derive(Deserialize, Serialize)]
#[serde(rename_all = "snake_case")]
enum Metodo {
    Inspect,
    InspectBatch,
    ListTargets,
    Convert,
    Batch,
    Ocr,
    Job,
}

#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Peticion {
    id: String,
    version: u8,
    metodo: Metodo,
    args: Map<String, Value>,
}

#[derive(Serialize, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Respuesta {
    id: String,
    version: u8,
    #[serde(skip_serializing_if = "Option::is_none")]
    resultado: Option<Map<String, Value>>,
    #[serde(skip_serializing_if = "Option::is_none")]
    error: Option<String>,
}

impl Peticion {
    pub fn autorizada(&self, archivos: &[PathBuf]) -> bool {
        let selected = |v: &Value| {
            v.as_str()
                .is_some_and(|p| archivos.iter().any(|f| f == Path::new(p)))
        };
        match self.metodo {
            Metodo::Inspect => self.args.get("ruta").is_some_and(selected),
            Metodo::Convert | Metodo::Ocr => self.args.get("entrada").is_some_and(selected),
            Metodo::InspectBatch | Metodo::Batch => self
                .args
                .get("entradas")
                .and_then(Value::as_array)
                .is_some_and(|items| {
                    !items.is_empty()
                        && (!matches!(self.metodo, Metodo::InspectBatch) || items.len() <= 32)
                        && items.iter().all(selected)
                }),
            Metodo::Job | Metodo::ListTargets => true,
        }
    }

    fn codificar(&self) -> Result<Vec<u8>, ErrorPuente> {
        if self.version != 1
            || !(1..=64).contains(&self.id.len())
            || !self
                .id
                .bytes()
                .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
        {
            return Err(ErrorPuente::PeticionInvalida);
        }
        let mut bytes = serde_json::to_vec(self).map_err(|_| ErrorPuente::PeticionInvalida)?;
        bytes.push(b'\n');
        if bytes.len() > MAX_REQUEST {
            return Err(ErrorPuente::PeticionInvalida);
        }
        Ok(bytes)
    }

    fn leer(&self, raw: &[u8]) -> Result<Respuesta, ErrorPuente> {
        let res: Respuesta =
            serde_json::from_slice(raw).map_err(|_| ErrorPuente::RespuestaInvalida)?;
        if res.version != 1 || res.id != self.id || res.error.is_some() == res.resultado.is_some() {
            return Err(ErrorPuente::RespuestaInvalida);
        }
        Ok(res)
    }
}

type Intercambio = (Vec<u8>, Sender<Vec<u8>>);

struct Proceso {
    child: Child,
    canal: Option<Sender<Intercambio>>,
}

// Only the launcher can select a loose installation. Packaged builds otherwise
// use the selected interpreter's installed wheel, even in a document folder.
fn configurar_paquete(command: &mut Command, home: Option<PathBuf>) -> Result<(), ErrorPuente> {
    command.env_remove("PYTHONPATH").env_remove("PYTHONHOME");
    if let Some(root) = home {
        if !root.is_absolute()
            || !root.join("filex/__init__.py").is_file()
            || !root.join("filex/escritorio.py").is_file()
        {
            return Err(ErrorPuente::PythonNoDisponible);
        }
        let path = std::env::join_paths([root]).map_err(|_| ErrorPuente::PythonNoDisponible)?;
        command.env("PYTHONPATH", path).args(["-s", "-P"]);
    } else {
        command.arg("-I");
    }
    Ok(())
}

impl Proceso {
    fn iniciar(session: &Sesion) -> Result<Self, ErrorPuente> {
        // Both interpreter and working directory are trusted host inputs.
        let python = std::env::var_os("FILEX_PYTHON")
            .unwrap_or_else(|| if cfg!(windows) { "python" } else { "python3" }.into());
        let mut command = Command::new(python);
        #[cfg(windows)]
        {
            use std::os::windows::process::CommandExt;
            command.creation_flags(0x08000000); // CREATE_NO_WINDOW
        }
        let home = std::env::var_os("FILEX_HOME").map(PathBuf::from);
        #[cfg(any(test, all(debug_assertions, not(feature = "custom-protocol"))))]
        let home = home.or_else(|| Some(Path::new(env!("CARGO_MANIFEST_DIR")).join("../../..")));
        configurar_paquete(&mut command, home)?;
        command.args(["-X", "utf8", "-m", "filex.escritorio"]);
        for root in &session.lectura {
            command.arg("--lectura").arg(root);
        }
        if let Some(dir) = &session.escritura {
            command.arg("--escritura").arg(dir);
        }
        let mut child = command
            .arg("--estado")
            .arg(&session.estado)
            .arg("--sesion")
            .arg(&session.id)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .stderr(Stdio::piped())
            .spawn()
            .map_err(|_| ErrorPuente::PythonNoDisponible)?;
        let mut input = child.stdin.take().expect("piped stdin");
        let mut output = BufReader::new(child.stdout.take().expect("piped stdout"));
        // A Windows GUI process may have no console handle to inherit.
        let mut diagnostics = child.stderr.take().expect("piped stderr");
        thread::spawn(move || {
            let _ = std::io::copy(&mut diagnostics, &mut std::io::stderr());
        });
        let (tx, rx) = mpsc::channel::<Intercambio>();
        // Both read and write may block. The caller owns the deadline and child.
        thread::spawn(move || {
            for (bytes, reply) in rx {
                let mut line = Vec::new();
                if input.write_all(&bytes).is_err()
                    || output
                        .by_ref()
                        .take(MAX_REPLY)
                        .read_until(b'\n', &mut line)
                        .is_err()
                    || !line.ends_with(b"\n")
                    || reply.send(line).is_err()
                {
                    break;
                }
            }
        });
        Ok(Self {
            child,
            canal: Some(tx),
        })
    }

    fn enviar(&self, bytes: Vec<u8>) -> Result<Vec<u8>, ErrorPuente> {
        let (tx, rx) = mpsc::channel();
        self.canal
            .as_ref()
            .ok_or(ErrorPuente::Desconectado)?
            .send((bytes, tx))
            .map_err(|_| ErrorPuente::Desconectado)?;
        rx.recv_timeout(Duration::from_secs(90))
            .map_err(|_| ErrorPuente::Desconectado)
    }

    fn cerrar(&mut self) {
        if self.canal.take().is_none() {
            return;
        }
        // EOF tells Python to cancel and join workers before returning.
        let deadline = Instant::now() + Duration::from_secs(8);
        while Instant::now() < deadline {
            if let Ok(Some(_)) = self.child.try_wait() {
                return;
            }
            thread::sleep(Duration::from_millis(25));
        }
        let _ = self.child.kill();
        let _ = self.child.wait();
    }
}

impl Drop for Proceso {
    fn drop(&mut self) {
        self.cerrar();
    }
}

pub struct Sesion {
    id: String,
    lectura: Vec<PathBuf>,
    escritura: Option<PathBuf>,
    estado: PathBuf,
    proceso: Option<Proceso>,
}

impl Sesion {
    pub fn nueva(lectura: Vec<PathBuf>, escritura: Option<PathBuf>, estado: PathBuf) -> Self {
        Self {
            id: Uuid::new_v4().simple().to_string(),
            lectura,
            escritura,
            estado,
            proceso: None,
        }
    }

    pub fn solicitar(&mut self, req: &Peticion) -> Result<Respuesta, ErrorPuente> {
        let bytes = req.codificar()?;
        for _ in 0..2 {
            if self.proceso.is_none() {
                self.proceso = Some(Proceso::iniciar(self)?);
            }
            // Reconnect once using exactly the same session and request ID.
            // Python looks up any existing reservation before starting work.
            match self.proceso.as_ref().unwrap().enviar(bytes.clone()) {
                Ok(line) => return req.leer(&line),
                Err(_) => self.proceso = None,
            }
        }
        Err(ErrorPuente::Desconectado)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use serde_json::json;
    use std::sync::{Arc, Mutex};

    fn request(id: &str, metodo: &str, args: Value) -> Peticion {
        serde_json::from_value(json!({"id":id, "version":1, "metodo":metodo, "args":args})).unwrap()
    }

    #[test]
    fn limits_operations_to_selected_files() {
        let selected = [PathBuf::from("a.png"), PathBuf::from("b.png")];
        assert!(request("one", "inspect", json!({"ruta":"b.png"})).autorizada(&selected));
        assert!(!request("one", "convert", json!({"entrada":"c.png"})).autorizada(&selected));
        assert!(!request("one", "ocr", json!({"entrada":"c.png"})).autorizada(&selected));
        assert!(
            !request("one", "batch", json!({"entradas":["a.png","c.png"]})).autorizada(&selected)
        );
        assert!(
            request("one", "batch", json!({"entradas":["b.png","a.png"]})).autorizada(&selected)
        );
    }

    #[test]
    fn inspect_batch_checks_every_path_and_limits_only_inspections() {
        let selected: Vec<_> = (0..33).map(|i| PathBuf::from(format!("{i}.png"))).collect();
        let allowed = |entries: Value| {
            request("read", "inspect_batch", json!({"entradas": entries})).autorizada(&selected)
        };
        assert!(allowed(json!(&selected[..32])));
        assert!(!allowed(json!([])));
        assert!(!allowed(json!(["0.png", "other.png"])));
        assert!(!allowed(json!(["0.png", null])));
        assert!(!allowed(json!(selected)));
        assert!(request("write", "batch", json!({"entradas": selected})).autorizada(&selected));
    }

    #[test]
    fn rejects_invalid_requests_and_unrelated_replies() {
        assert!(
            serde_json::from_value::<Peticion>(json!({
                "version":1,"id":"a","metodo":"shell","args":{}
            }))
            .is_err()
        );
        let req = request("a", "list_targets", json!({"formato_origen":"png"}));
        for invalid in [
            r#"{"version":1,"id":"b","resultado":{}}"#,
            r#"{"version":1,"id":"a","resultado":{},"error":"x"}"#,
            r#"{"version":1,"id":"a"}"#,
            r#"{"version":2,"id":"a","resultado":{}}"#,
        ] {
            assert!(req.leer(invalid.as_bytes()).is_err());
        }
    }

    #[test]
    fn desktop_selects_installed_python_or_explicit_package() {
        let mut cmd = Command::new("python");
        configurar_paquete(&mut cmd, None).unwrap();
        assert_eq!(cmd.get_args().next().unwrap(), "-I");
        assert!(configurar_paquete(&mut cmd, Some(".".into())).is_err());
        let root = Path::new(env!("CARGO_MANIFEST_DIR"));
        assert!(configurar_paquete(&mut cmd, Some(root.into())).is_err());
        let mut cmd = Command::new("python");
        configurar_paquete(&mut cmd, Some(root.join("../../.."))).unwrap();
        assert!(cmd.get_args().any(|arg| arg == "-P"));
    }

    #[test]
    fn concurrent_queries_reconnect_and_close() {
        let base = std::env::temp_dir();
        #[cfg(windows)]
        let base = crate::nombre_largo(base);
        let tmp = base.join(Uuid::new_v4().to_string());
        let root = tmp.join("datos");
        std::fs::create_dir_all(&root).unwrap();
        let src = root.join("ejemplo.unknown");
        std::fs::write(&src, "PRIVADO").unwrap();
        let session = Sesion::nueva(vec![root.clone()], Some(root.clone()), tmp.join("state"));
        let shared = Arc::new(Mutex::new(session));
        let calls = ["a", "b"].map(|id| {
            let s = shared.clone();
            std::thread::spawn(move || {
                let req = request(id, "list_targets", json!({"formato_origen":"png"}));
                let mut guard = s.lock().unwrap();
                let res = guard.solicitar(&req).unwrap();
                assert_eq!(res.id, id);
                assert_eq!(res.resultado.unwrap()["origen"], "png");
                guard.proceso.as_ref().unwrap().child.id()
            })
        });
        let [a, b] = calls.map(|c| c.join().unwrap());
        assert_eq!(a, b);
        let mut session = shared.lock().unwrap();
        let write = request(
            "once",
            "batch",
            json!({
                "entradas":[src], "directorio_salida":root, "formato_destino":"pdf"
            }),
        );
        let first = session.solicitar(&write).unwrap().resultado.unwrap();
        session.proceso.as_mut().unwrap().child.kill().unwrap();
        let again = session.solicitar(&write).unwrap().resultado.unwrap();
        assert_eq!(again["job_id"], first["job_id"]);
        let mut worker = session.proceso.take().unwrap();
        worker.cerrar();
        assert!(worker.child.try_wait().unwrap().unwrap().success());
        std::fs::remove_dir_all(&tmp).unwrap();
    }
}
