use sculta_core::{import::read_glb_parts, math::Vec3, primitives::make_box, Material, Scene};
use std::{
    env, fs,
    hint::black_box,
    io::{self, BufRead, Write},
    time::Instant,
};

fn add(s: &mut Scene, name: String, dims: [f64; 3], pos: [f64; 3], m: Material) {
    let mut mesh = make_box(dims[0], dims[1], dims[2], 1);
    mesh.translate(Vec3::new(pos[0], pos[1], pos[2]));
    mesh.materials = vec![m];
    for f in &mut mesh.faces {
        f.mat_id = 0;
    }
    s.set_part(name, mesh).expect("solid");
}

fn setup(case: &str) -> Scene {
    let mut s = Scene::new();
    if case == "library" {
        let oak = Material {
            name: "Oak".into(),
            color: [0.41, 0.25, 0.15, 1.],
            ..Default::default()
        };
        for i in 0..=8 {
            add(
                &mut s,
                format!("Side{i}"),
                [0.022, 0.35, 2.4],
                [i as f64 * 0.75, 0., 1.2],
                oak.clone(),
            );
        }
        for i in 0..48 {
            let x = (i % 8) as f64 * 0.75;
            let z = (i / 8) as f64 * 0.4;
            add(
                &mut s,
                format!("Shelf{i}"),
                [0.72, 0.35, 0.025],
                [x + 0.375, 0., z + 0.0125],
                oak.clone(),
            );
            for j in 0..12 {
                let id = i * 12 + j;
                let h = 0.23 + (id * 37 % 100) as f64 * 0.001;
                let c = |k: usize| 0.1 + ((id * k) % 187) as f32 / 240.;
                let m = Material {
                    name: format!("Binding{id:03}"),
                    color: [c(43), c(67), c(31), 1.],
                    ..Default::default()
                };
                add(
                    &mut s,
                    format!("Book{id:03}"),
                    [0.047, 0.23, h],
                    [x + 0.055 + j as f64 * 0.058, 0., z + 0.025 + h / 2.],
                    m,
                );
            }
        }
    } else if case == "default" || case == "legacy" {
        let mat = if case == "default" {
            Material::default()
        } else {
            serde_json::from_str(r#"{"name":"default","color":[0.78,0.80,0.84,1.0],"metallic":0.0,"roughness":0.55}"#).unwrap()
        };
        assert_eq!(mat, Material::default());
        add(&mut s, "Plain".into(), [1.; 3], [0.; 3], mat);
    } else {
        for (name, mut mesh) in
            read_glb_parts(&fs::read(format!("{case}.glb")).unwrap(), None).unwrap()
        {
            if name == "Leaf" {
                mesh.translate(Vec3::new(0., 0., 0.07));
            }
            s.set_part(name, mesh).unwrap();
        }
    }
    s
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let s = setup(&args[1]);
    let export = || s.export_scene_glb_bytes(true).unwrap();
    let first = export();
    assert_eq!(export(), first);
    fs::write(&args[2], &first).unwrap();
    println!("ready {} {}", first.len(), std::mem::size_of::<Material>());
    io::stdout().flush().unwrap();
    for line in io::stdin().lock().lines() {
        let count: usize = line.unwrap().parse().unwrap();
        let start = Instant::now();
        for _ in 0..count {
            black_box(export());
        }
        let elapsed = start.elapsed().as_nanos();
        println!("{elapsed}");
        io::stdout().flush().unwrap();
    }
    assert_eq!(first, export());
}
