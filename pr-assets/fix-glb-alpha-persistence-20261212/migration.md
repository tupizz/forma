# Updating a Rust consumer

On Apple arm64 with Rust 1.100.1 the inline size of `Material` grows from 208 to 216 bytes.
Alignment stays at 8 bytes.
These sizes exclude separately allocated data and do not establish a stable ABI.

## Works before and after

```rust
use sculta_core::Material;

let material = Material {
    name: "Window".into(),
    ..Default::default()
};
let Material { name, color, .. } = material;
```

The [compiled consumer](consumer.rs) runs these statements, reads old JSON and verifies 480 material reloads.
Changing an existing exhaustive literal to use a default update preserves the previous behavior when the caller keeps the values it already supplied.
Use `..` in a pattern if the other fields are irrelevant.

## Only when targeting the revised library

The old [exhaustive initializer](literal.rs) fails with E0063.
Add one field as in [migrated.rs](migrated.rs).

```rust
use sculta_core::{Material, mesh::GlbAlphaMode};

let mut material = Material {
    glb_alpha_mode: None,
    ..Default::default()
};
material.glb_alpha_mode = Some(GlbAlphaMode::Mask { cutoff: 0.5 });
let Material { glb_alpha_mode, .. } = material;
```

A previously [exhaustive pattern](pattern.rs) fails with E0027.
Add the new binding, ignore it with `glb_alpha_mode: _`, or use the cross-version pattern above.
The field does not exist on the old library, so a literal that explicitly supplies it fails there with E0560.

## Existing JSON

```rust
use sculta_core::Material;
let m: Material = serde_json::from_str(
    r#"{"name":"Sample","color":[1,1,1,0.4],"metallic":0,"roughness":0.55}"#
).unwrap();
assert!(m.is_alpha_blended());
```

Old JSON can omit the new field.
The authored factors 1.0, 0.4 and 0.99999 produce OPAQUE, BLEND and OPAQUE on both builds.
The identical opaque GLB control compares an authored default against one loaded from the old four-field JSON representation.
An imported MASK carries its cutoff through JSON.
The caller must still restore texture handles separately.
The consumer tests JSON only, with no claim about binary serializers or ABI compatibility.
