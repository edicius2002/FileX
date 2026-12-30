mod puente;

use puente::{ErrorPuente, Peticion, Respuesta, Sesion};
use std::{
    path::PathBuf,
    sync::{Arc, Mutex},
};
use tauri::{AppHandle, DragDropEvent, Emitter, Manager, State, WindowEvent};

#[derive(Default)]
struct Seleccion {
    archivos: Vec<PathBuf>,
    soltados: Vec<PathBuf>,
    salida: Option<PathBuf>,
    sesion: Option<Sesion>,
}

type Estado = Arc<Mutex<Seleccion>>;

// The Windows picker and CF_HDROP can return 8.3 aliases for long paths.
// Expand only the native selection, never a path supplied by the webview.
// Unlike canonicalize(), this preserves links for the worker's root checks.
#[cfg(windows)]
fn nombre_largo(path: PathBuf) -> PathBuf {
    use std::ffi::OsString;
    use std::os::windows::ffi::{OsStrExt, OsStringExt};
    use windows_sys::Win32::Storage::FileSystem::GetLongPathNameW;

    if !path.as_os_str().as_encoded_bytes().contains(&b'~') {
        return path;
    }
    let input: Vec<_> = path.as_os_str().encode_wide().chain([0]).collect();
    let mut buffer = vec![0u16; 32768];
    // SAFETY: input is NUL-terminated and buffer holds the stated number of WCHARs.
    let n = unsafe { GetLongPathNameW(input.as_ptr(), buffer.as_mut_ptr(), buffer.len() as u32) }
        as usize;
    if n == 0 || n >= buffer.len() {
        return path;
    }
    OsString::from_wide(&buffer[..n]).into()
}

impl Seleccion {
    fn agregar(&mut self, nuevos: Vec<PathBuf>) -> Result<(), ErrorPuente> {
        #[cfg(windows)]
        let nuevos: Vec<_> = nuevos.into_iter().map(nombre_largo).collect();
        if nuevos
            .iter()
            .any(|f| !f.is_absolute() || f.to_str().is_none() || !f.is_file())
        {
            return Err(ErrorPuente::PeticionInvalida);
        }
        for path in nuevos {
            if !self.archivos.contains(&path) {
                self.archivos.push(path);
                self.sesion = None;
            }
        }
        Ok(())
    }

    fn conservar(&mut self, archivos: &[PathBuf]) {
        let antes = self.archivos.len();
        self.archivos.retain(|p| archivos.contains(p));
        if self.archivos.len() != antes {
            self.sesion = None;
        }
    }

    fn elegir_salida(&mut self, dir: PathBuf) {
        #[cfg(windows)]
        let dir = nombre_largo(dir);
        if self.salida.as_ref() != Some(&dir) {
            self.salida = Some(dir);
            self.sesion = None;
        }
    }
}

#[tauri::command]
async fn seleccionar_archivos(
    soltar: bool,
    estado: State<'_, Estado>,
) -> Result<Vec<PathBuf>, ErrorPuente> {
    let nuevos = if soltar {
        std::mem::take(&mut estado.lock().map_err(|_| ErrorPuente::Ocupado)?.soltados)
    } else {
        rfd::AsyncFileDialog::new()
            .set_title("Elegir archivos")
            .pick_files()
            .await
            .unwrap_or_default()
            .into_iter()
            .map(|f| f.path().to_owned())
            .collect()
    };
    let mut s = estado.lock().map_err(|_| ErrorPuente::Ocupado)?;
    s.agregar(nuevos)?;
    Ok(s.archivos.clone())
}

#[tauri::command]
fn quitar_archivos(conservar: Vec<PathBuf>, estado: State<'_, Estado>) -> Result<(), ErrorPuente> {
    let mut s = estado.lock().map_err(|_| ErrorPuente::Ocupado)?;
    s.conservar(&conservar);
    Ok(())
}

#[tauri::command]
async fn seleccionar_salida(estado: State<'_, Estado>) -> Result<Option<PathBuf>, ErrorPuente> {
    let Some(dir) = rfd::AsyncFileDialog::new()
        .set_title("Guardar resultados en")
        .pick_folder()
        .await
    else {
        return Ok(None);
    };
    let mut s = estado.lock().map_err(|_| ErrorPuente::Ocupado)?;
    s.elegir_salida(dir.path().to_owned());
    Ok(s.salida.clone())
}

#[tauri::command]
async fn solicitar(
    app: AppHandle,
    peticion: Peticion,
    estado: State<'_, Estado>,
) -> Result<Respuesta, ErrorPuente> {
    let shared = estado.inner().clone();
    let dir = app
        .path()
        .app_local_data_dir()
        .map_err(|_| ErrorPuente::SinSesion)?;
    tauri::async_runtime::spawn_blocking(move || {
        let mut s = shared.lock().map_err(|_| ErrorPuente::Ocupado)?;
        if s.archivos.is_empty() || !peticion.autorizada(&s.archivos) {
            return Err(ErrorPuente::SinSesion);
        }
        if s.sesion.is_none() {
            let mut roots: Vec<PathBuf> = s
                .archivos
                .iter()
                .filter_map(|f| f.parent().map(PathBuf::from))
                .collect();
            roots.sort();
            roots.dedup();
            s.sesion = Some(Sesion::nueva(roots, s.salida.clone(), dir.join("sessions")));
        }
        s.sesion
            .as_mut()
            .ok_or(ErrorPuente::SinSesion)?
            .solicitar(&peticion)
    })
    .await
    .map_err(|_| ErrorPuente::Ocupado)?
}

pub fn run(context: tauri::Context<tauri::Wry>) {
    let state = Estado::default();
    tauri::Builder::default()
        .manage(state.clone())
        .on_window_event(|window, event| {
            if let WindowEvent::DragDrop(DragDropEvent::Drop { paths, .. }) = event {
                let shared = window.state::<Estado>();
                if let Ok(mut s) = shared.lock() {
                    s.soltados = paths.clone();
                    let _ = window.emit("archivos-soltados", ());
                }
            }
        })
        .invoke_handler(tauri::generate_handler![
            seleccionar_archivos,
            quitar_archivos,
            seleccionar_salida,
            solicitar
        ])
        .build(context)
        .expect("FileX desktop could not start")
        .run(move |_, event| {
            if matches!(event, tauri::RunEvent::Exit)
                && let Ok(mut current) = state.lock()
            {
                current.sesion.take();
            }
        });
}

#[cfg(test)]
mod tests {
    use super::*;

    #[cfg(windows)]
    #[test]
    fn short_picker_names_match_the_original_selection() {
        use std::ffi::OsString;
        use std::os::windows::ffi::{OsStrExt, OsStringExt};
        use windows_sys::Win32::Storage::FileSystem::GetShortPathNameW;

        fn short(path: &std::path::Path) -> PathBuf {
            let input: Vec<_> = path.as_os_str().encode_wide().chain([0]).collect();
            let mut output = vec![0u16; 32768];
            // SAFETY: NUL-terminated path and a writable buffer of the supplied length.
            let n = unsafe {
                GetShortPathNameW(input.as_ptr(), output.as_mut_ptr(), output.len() as u32)
            } as usize;
            assert!(n > 0 && n < output.len());
            OsString::from_wide(&output[..n]).into()
        }

        let root = nombre_largo(std::env::temp_dir())
            .join(format!("FileX con espacios {}", uuid::Uuid::new_v4()));
        std::fs::create_dir(&root).unwrap();
        let file = root.join("prueba larga.png");
        std::fs::write(&file, b"test").unwrap();
        let mut selection = Seleccion::default();
        selection.agregar(vec![short(&file), file.clone()]).unwrap();
        selection.elegir_salida(short(&root));
        std::fs::remove_file(&file).unwrap();
        std::fs::remove_dir(&root).unwrap();
        // Volumes without short names may return the original paths unchanged.
        assert_eq!(selection.archivos, [file]);
        assert_eq!(selection.salida, Some(root));
    }

    #[test]
    fn only_permission_changes_end_the_session() {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
        let first = root.join("src/lib.rs");
        let second = root.join("src/main.rs");
        let session = || {
            Some(Sesion::nueva(
                vec![root.join("src")],
                Some(root.clone()),
                root.join("state"),
            ))
        };
        let mut s = Seleccion::default();
        s.agregar(vec![first.clone()]).unwrap();
        s.elegir_salida(root.clone());
        s.sesion = session();
        s.agregar(vec![first.clone()]).unwrap();
        s.conservar(&[first.clone(), second.clone()]);
        s.elegir_salida(root.clone());
        assert!(s.agregar(vec![second.clone(), root.clone()]).is_err());
        assert_eq!(s.archivos.as_slice(), std::slice::from_ref(&first));
        assert!(s.sesion.is_some());

        s.agregar(vec![second]).unwrap();
        assert!(s.sesion.is_none());
        s.sesion = session();
        s.conservar(&[first]);
        assert!(s.sesion.is_none());
        s.sesion = session();
        s.elegir_salida(root.join("src"));
        assert!(s.sesion.is_none());
    }
}
