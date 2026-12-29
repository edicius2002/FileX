mod puente;

use puente::{ErrorPuente, Peticion, Respuesta, Sesion};
use std::sync::{Arc, Mutex};
use tauri::{AppHandle, Manager, State};

type Estado = Arc<Mutex<Option<Sesion>>>;

#[tauri::command]
async fn seleccionar_raices(
    app: AppHandle,
    estado: State<'_, Estado>,
) -> Result<bool, ErrorPuente> {
    let Some(input) = rfd::AsyncFileDialog::new()
        .set_title("FileX · Choose a folder to read")
        .pick_folder()
        .await
    else {
        return Ok(false);
    };
    let Some(output) = rfd::AsyncFileDialog::new()
        .set_title("FileX · Choose a folder for writing results")
        .pick_folder()
        .await
    else {
        return Ok(false);
    };
    let dir = app
        .path()
        .app_local_data_dir()
        .map_err(|_| ErrorPuente::SinSesion)?;
    let session = Sesion::nueva(
        input.path().into(),
        output.path().into(),
        dir.join("sessions"),
    );
    let shared = estado.inner().clone();
    tauri::async_runtime::spawn_blocking(move || {
        let mut current = shared.lock().map_err(|_| ErrorPuente::Ocupado)?;
        *current = Some(session);
        Ok(true)
    })
    .await
    .map_err(|_| ErrorPuente::Ocupado)?
}

#[tauri::command]
async fn solicitar(
    peticion: Peticion,
    estado: State<'_, Estado>,
) -> Result<Respuesta, ErrorPuente> {
    let shared = estado.inner().clone();
    tauri::async_runtime::spawn_blocking(move || {
        let mut current = shared.lock().map_err(|_| ErrorPuente::Ocupado)?;
        current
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
        .invoke_handler(tauri::generate_handler![seleccionar_raices, solicitar])
        .build(context)
        .expect("FileX desktop could not start")
        .run(move |_, event| {
            if matches!(event, tauri::RunEvent::Exit)
                && let Ok(mut current) = state.lock()
            {
                current.take();
            }
        });
}
