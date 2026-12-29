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
    if nuevos
        .iter()
        .any(|f| !f.is_file() || !f.is_absolute() || f.to_str().is_none())
    {
        return Err(ErrorPuente::PeticionInvalida);
    }
    for path in nuevos {
        if !s.archivos.contains(&path) {
            s.archivos.push(path);
            s.sesion = None;
        }
    }
    Ok(s.archivos.clone())
}

#[tauri::command]
fn quitar_archivos(conservar: Vec<PathBuf>, estado: State<'_, Estado>) -> Result<(), ErrorPuente> {
    let mut s = estado.lock().map_err(|_| ErrorPuente::Ocupado)?;
    s.archivos.retain(|p| conservar.contains(p));
    s.sesion = None;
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
    s.salida = Some(dir.path().to_owned());
    s.sesion = None;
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
