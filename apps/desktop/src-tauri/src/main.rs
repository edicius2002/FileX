#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn context() -> tauri::Context<tauri::Wry> {
    tauri::generate_context!()
}

fn main() {
    tauri::Builder::default()
        .run(context())
        .expect("FileX desktop could not start");
}

#[cfg(all(test, feature = "custom-protocol"))]
#[test]
fn desktop_embeds_the_built_frontend() {
    let app = context();
    let assets = app.assets();
    let index = assets
        .get(&"index.html".into())
        .expect("missing index.html");
    let html = std::str::from_utf8(&index).unwrap();
    assert!(!html.contains("/src/main.ts"));
    for suffix in [".js", ".css"] {
        assert!(
            assets.iter().any(|(path, bytes)| {
                path.ends_with(suffix) && html.contains(path.as_ref()) && !bytes.is_empty()
            }),
            "no bundled {suffix} asset referenced by index.html"
        );
    }
}
