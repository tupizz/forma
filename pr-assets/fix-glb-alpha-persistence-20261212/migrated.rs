use sculta_core::Material;
fn main() {
    let _ = Material {
        name: String::new(), color: [1.0;4], metallic: 0.0, roughness: 0.5, emissive: [0.0;3],
        emissive_strength: 1.0, transmission: 0.0, ior: 1.5, double_sided: false,
        glb_alpha_mode: None, base_color_tex: None, emissive_tex: None,
    };
}