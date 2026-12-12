use sculta_core::{export::write_glb_bytes, import::read_glb_parts, Material, PolyMesh};
fn main() {
    let m = Material {
        name: "Window".into(),
        ..Default::default()
    };
    let Material { name, color, .. } = m;
    assert_eq!(name, "Window");
    println!(
        "Material bytes {} align {} default color {:?}",
        std::mem::size_of::<Material>(),
        std::mem::align_of::<Material>(),
        color
    );
    for a in ["1.0", "0.4", "0.99999"] {
        let json =
            format!(r#"{{"name":"Sample","color":[1,1,1,{a}],"metallic":0,"roughness":0.55}}"#);
        let legacy: Material = serde_json::from_str(&json).unwrap();
        assert_eq!(legacy.is_alpha_blended(), a == "0.4");
        let saved = serde_json::to_string(&legacy).unwrap();
        assert!(!saved.contains("glb_alpha_mode"));
        let mut mesh = sculta_core::primitives::make_box(1., 1., 1., 1);
        mesh.materials.push(legacy);
        for f in &mut mesh.faces {
            f.mat_id = 0;
        }
        let bytes = write_glb_bytes(&mesh, true).unwrap();
        let len = u32::from_le_bytes(bytes[12..16].try_into().unwrap()) as usize;
        let doc: serde_json::Value = serde_json::from_slice(&bytes[20..20 + len]).unwrap();
        let mode = doc["materials"][0]["alphaMode"]
            .as_str()
            .unwrap_or("OPAQUE");
        println!("legacy {a} -> {mode}");
        assert_eq!(mode, if a == "0.4" { "BLEND" } else { "OPAQUE" });
    }
    let parts = read_glb_parts(&std::fs::read("atlas.glb").unwrap(), None).unwrap();
    let mut table = PolyMesh::new();
    for (name, mesh) in parts {
        let i: usize = name[5..].parse().unwrap();
        let m = &mesh.materials[0];
        let json = serde_json::to_string(m).unwrap();
        let mut reloaded: Material = serde_json::from_str(&json).unwrap();
        assert!(reloaded.base_color_tex.is_none());
        reloaded.base_color_tex.clone_from(&m.base_color_tex);
        assert_eq!(&reloaded, m);
        if i < 5 {
            println!("{name} {json}");
        }
        #[cfg(candidate)]
        assert_eq!(
            reloaded.glb_alpha_mode,
            Some(sculta_core::mesh::GlbAlphaMode::Mask {
                cutoff: [0., 0.5, 0.5001, 1., 1.25][i % 5]
            })
        );
        table.add_material(reloaded);
    }
    println!("slots {}", table.materials.len());
    assert_eq!(table.materials.len(), if cfg!(candidate) { 5 } else { 1 });
}
