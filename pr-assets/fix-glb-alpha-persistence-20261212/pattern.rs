use sculta_core::Material;
fn main() {
    let Material {
        name,
        color,
        metallic,
        roughness,
        emissive,
        emissive_strength,
        transmission,
        ior,
        double_sided,
        base_color_tex,
        emissive_tex,
    } = Material::default();
    drop((
        name,
        color,
        metallic,
        roughness,
        emissive,
        emissive_strength,
        transmission,
        ior,
        double_sided,
        base_color_tex,
        emissive_tex,
    ));
}
