//! Tests for per-corner vertex colors (`Face::colors`), `op_vcolor`, and glTF 2.0 `COLOR_0` export/import.

use sculta_core::export::write_glb_bytes;
use sculta_core::import::read_glb_bytes_with_opts;
use sculta_core::math::Vec3;
use sculta_core::ops::{op_vcolor, VColorParams};
use sculta_core::primitives::{make_box, make_sphere};
use sculta_core::selector::FaceSelector;
use sculta_core::{MeshInvariants, Scene};

fn parse_glb_json(glb: &[u8]) -> serde_json::Value {
    assert!(glb.len() >= 20 && &glb[0..4] == b"glTF", "invalid GLB header");
    let json_len = u32::from_le_bytes([glb[12], glb[13], glb[14], glb[15]]) as usize;
    let json_bytes = &glb[20..20 + json_len];
    serde_json::from_slice(json_bytes).expect("valid GLB JSON chunk")
}

#[test]
fn vcolor_height_gradient_and_glb_color0_roundtrip() {
    let cube = make_box(1.0, 1.0, 2.0, 1);
    let low = [0.2, 0.3, 0.4, 1.0];
    let high = [0.8, 0.9, 1.0, 1.0];
    let painted = op_vcolor(
        &cube,
        &VColorParams {
            low: Some(low),
            high: Some(high),
            axis: 2,
            ..Default::default()
        },
    )
    .expect("gradient vcolor");

    let inv = MeshInvariants::compute(&painted);
    assert!(inv.watertight && inv.non_manifold_edges == 0, "inv={inv:?}");

    // Verify top corners match `high` and bottom corners match `low`.
    let mut saw_low = false;
    let mut saw_high = false;
    for f in &painted.faces {
        assert_eq!(f.colors.len(), f.verts.len());
        for (&vi, &col) in f.verts.iter().zip(&f.colors) {
            let z = painted.verts[vi].z;
            if z < -0.9 {
                saw_low = true;
                for k in 0..4 {
                    assert!((col[k] - low[k]).abs() < 1e-5, "low mismatch: {col:?}");
                }
            } else if z > 0.9 {
                saw_high = true;
                for k in 0..4 {
                    assert!((col[k] - high[k]).abs() < 1e-5, "high mismatch: {col:?}");
                }
            }
        }
    }
    assert!(saw_low && saw_high);

    // Export single-part GLB and inspect COLOR_0 accessor.
    let glb = write_glb_bytes(&painted, true).expect("write_glb_bytes");
    let doc = parse_glb_json(&glb);
    let prim = &doc["meshes"][0]["primitives"][0];
    let col_acc_idx = prim["attributes"]["COLOR_0"]
        .as_u64()
        .expect("COLOR_0 attribute present") as usize;
    let pos_acc_idx = prim["attributes"]["POSITION"].as_u64().expect("POSITION") as usize;
    let col_acc = &doc["accessors"][col_acc_idx];
    let pos_acc = &doc["accessors"][pos_acc_idx];
    assert_eq!(col_acc["componentType"].as_u64(), Some(5123)); // UNSIGNED_SHORT
    assert_eq!(col_acc["normalized"].as_bool(), Some(true));
    assert_eq!(col_acc["type"].as_str(), Some("VEC4"));
    assert_eq!(col_acc["count"].as_u64(), pos_acc["count"].as_u64());

    // Plain uncolored mesh must NOT emit COLOR_0.
    let plain_glb = write_glb_bytes(&cube, true).expect("plain glb");
    let plain_doc = parse_glb_json(&plain_glb);
    assert!(plain_doc["meshes"][0]["primitives"][0]["attributes"]["COLOR_0"].is_null());

    // Roundtrip through GLB importer preserves Face::colors accurately.
    let imported = read_glb_bytes_with_opts(&glb, Some(true)).expect("read_glb_bytes");
    assert!(imported.faces.iter().all(|f| f.colors.len() == f.verts.len()));
    let mut rt_low = false;
    let mut rt_high = false;
    for f in &imported.faces {
        for (&vi, &col) in f.verts.iter().zip(&f.colors) {
            let z = imported.verts[vi].z;
            if z < -0.9 {
                rt_low = true;
                for k in 0..3 {
                    assert!((col[k] - low[k]).abs() < 2e-3, "rt low mismatch: {col:?}");
                }
            } else if z > 0.9 {
                rt_high = true;
                for k in 0..3 {
                    assert!((col[k] - high[k]).abs() < 2e-3, "rt high mismatch: {col:?}");
                }
            }
        }
    }
    assert!(rt_low && rt_high);
}

/// Linear mix used by the ramp tests: `a + (b - a) * t` per channel, as `op_vcolor` computes it.
fn mix4(a: [f32; 4], b: [f32; 4], t: f32) -> [f32; 4] {
    [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t]
}

fn assert_rgba_near(got: [f32; 4], want: [f32; 4], what: &str) {
    for k in 0..4 {
        assert!((got[k] - want[k]).abs() < 1e-5, "{what}: got {got:?}, want {want:?}");
    }
}

const GREEN: [f32; 4] = [0.3, 0.5, 0.2, 1.0];
const TAN: [f32; 4] = [0.65, 0.54, 0.39, 1.0];
const WHITE: [f32; 4] = [0.95, 0.95, 0.95, 1.0];

#[test]
fn vcolor_ramp_places_colour_stops_at_heights_in_model_units() {
    // A 30-high box spans z = -15..15; the stops sit at absolute heights, not at fractions of the box.
    let tower = make_box(10.0, 10.0, 30.0, 1);
    let painted = op_vcolor(
        &tower,
        &VColorParams { ramp: vec![(-20.0, GREEN), (0.0, TAN), (10.0, WHITE)], ..Default::default() },
    )
    .expect("ramp vcolor");
    let (mut saw_low, mut saw_high) = (false, false);
    for f in &painted.faces {
        assert_eq!(f.colors.len(), f.verts.len());
        for (&vi, &col) in f.verts.iter().zip(&f.colors) {
            if painted.verts[vi].z < 0.0 {
                // z = -15 is a quarter of the way from the stop at -20 to the stop at 0.
                assert_rgba_near(col, mix4(GREEN, TAN, 0.25), "bottom corner");
                saw_low = true;
            } else {
                // z = 15 is above the last stop, which holds.
                assert_rgba_near(col, WHITE, "top corner");
                saw_high = true;
            }
        }
    }
    assert!(saw_low && saw_high);

    // A ramp entirely above the part paints it with the first stop's colour.
    let above = op_vcolor(
        &tower,
        &VColorParams { ramp: vec![(100.0, GREEN), (200.0, WHITE)], ..Default::default() },
    )
    .expect("ramp above");
    assert!(above.faces.iter().all(|f| f.colors.iter().all(|&c| c == GREEN)));
}

#[test]
fn vcolor_ramp_with_two_stops_at_one_height_is_a_sharp_band_edge() {
    // Green up to z = 0, tan from z = 0 up: corners below the edge are green, corners above it tan.
    let sphere = make_sphere(1.0, 12, 9, 1);
    let banded = op_vcolor(
        &sphere,
        &VColorParams { ramp: vec![(0.0, GREEN), (0.0, TAN)], ..Default::default() },
    )
    .expect("banded");
    let (mut below, mut above) = (0, 0);
    for f in &banded.faces {
        for (&vi, &col) in f.verts.iter().zip(&f.colors) {
            let z = banded.verts[vi].z;
            if z < -1e-9 {
                assert_eq!(col, GREEN, "corner at z={z}");
                below += 1;
            } else if z > 1e-9 {
                assert_eq!(col, TAN, "corner at z={z}");
                above += 1;
            }
        }
    }
    assert!(below > 0 && above > 0);
}

#[test]
fn vcolor_ramp_rejects_bad_stops() {
    let cube = make_box(1.0, 1.0, 1.0, 1);
    let err = |ramp: Vec<(f64, [f32; 4])>| match op_vcolor(&cube, &VColorParams { ramp, ..Default::default() }) {
        Ok(_) => String::new(),
        Err(e) => e,
    };
    assert_eq!(err(vec![(0.0, GREEN)]), "vcolor: ramp needs at least 2 stops (got 1)");
    assert_eq!(err(vec![(1.0, GREEN), (0.0, TAN)]), "vcolor: ramp positions must not decrease (stop 2 at 0 is below stop 1 at 1)");
    assert_eq!(err(vec![(0.0, GREEN), (f64::NAN, TAN)]), "vcolor: ramp positions must be finite (stop 2)");
}

#[test]
fn vcolor_toon_steps_and_ao_directional_shading() {
    let sphere = make_sphere(1.0, 12, 8, 1);
    let toon = op_vcolor(
        &sphere,
        &VColorParams {
            color: Some([0.9, 0.6, 0.3, 1.0]),
            sun: Some(Vec3::new(0.0, 0.0, 1.0)),
            ambient: 0.3,
            steps: 3,
            ao: 0.25,
            ..Default::default()
        },
    )
    .expect("toon vcolor");

    let mut top_r = 0.0f32;
    let mut bot_r = 1.0f32;
    for (fi, f) in toon.faces.iter().enumerate() {
        let n = toon.face_normal(fi);
        if n.z > 0.8 {
            top_r = top_r.max(f.colors[0][0]);
        } else if n.z < -0.8 {
            bot_r = bot_r.min(f.colors[0][0]);
        }
    }
    assert!(top_r > 0.85, "sunlit top should stay bright, got {top_r}");
    assert!(bot_r < 0.25, "shadowed + AO underside should darken, got {bot_r}");
}

#[test]
fn vcolor_selective_faces_and_multiply_layering() {
    let cube = make_box(1.0, 1.0, 1.0, 1);
    let top_red = op_vcolor(
        &cube,
        &VColorParams {
            selector: Some(FaceSelector::parse_simple("top").expect("top")),
            color: Some([1.0, 0.0, 0.0, 1.0]),
            ..Default::default()
        },
    )
    .expect("top red");
    let layered = op_vcolor(
        &top_red,
        &VColorParams {
            color: Some([0.5, 0.5, 0.5, 1.0]),
            multiply: true,
            ..Default::default()
        },
    )
    .expect("multiply pass");

    let mut checked_top = false;
    let mut checked_other = false;
    for (fi, f) in layered.faces.iter().enumerate() {
        let n = layered.face_normal(fi);
        if n.z > 0.9 {
            checked_top = true;
            assert!((f.colors[0][0] - 0.5).abs() < 1e-5 && f.colors[0][1].abs() < 1e-5);
        } else {
            checked_other = true;
            assert!((f.colors[0][0] - 0.5).abs() < 1e-5 && (f.colors[0][1] - 0.5).abs() < 1e-5);
        }
    }
    assert!(checked_top && checked_other);
}

#[test]
fn scene_glb_exports_color0_only_for_colored_parts() {
    let mut scene = Scene::new();
    let colored = op_vcolor(
        &make_box(1.0, 1.0, 1.0, 1),
        &VColorParams {
            color: Some([0.3, 0.7, 0.9, 1.0]),
            ..Default::default()
        },
    )
    .expect("colored box");
    let plain = make_box(1.0, 1.0, 1.0, 2);
    scene.set_part("colored", colored).expect("set colored");
    scene.set_part("plain", plain).expect("set plain");

    let glb = scene.export_scene_glb_bytes(true).expect("scene glb");
    let doc = parse_glb_json(&glb);
    let meshes = doc["meshes"].as_array().expect("meshes array");
    let colored_count = meshes
        .iter()
        .filter(|m| !m["primitives"][0]["attributes"]["COLOR_0"].is_null())
        .count();
    let plain_count = meshes
        .iter()
        .filter(|m| m["primitives"][0]["attributes"]["COLOR_0"].is_null())
        .count();
    assert_eq!(colored_count, 1, "exactly one mesh should carry COLOR_0");
    assert_eq!(plain_count, 1, "uncolored mesh should omit COLOR_0");
}

#[test]
fn vcolor_validation_errors() {
    let cube = make_box(1.0, 1.0, 1.0, 1);
    assert!(op_vcolor(&cube, &VColorParams { axis: 3, ..Default::default() }).is_err());
    assert!(op_vcolor(&cube, &VColorParams { steps: 1, ..Default::default() }).is_err());
    assert!(op_vcolor(&cube, &VColorParams { ambient: 1.5, ..Default::default() }).is_err());
    assert!(op_vcolor(&cube, &VColorParams { ao: -0.1, ..Default::default() }).is_err());
    assert!(op_vcolor(&cube, &VColorParams { sun: Some(Vec3::ZERO), ..Default::default() }).is_err());
}
