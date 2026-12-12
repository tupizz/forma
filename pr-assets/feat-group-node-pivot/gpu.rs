use sculta_core::{Scene, instancing::GlbSceneOptions};
use sculta_lang::{eval_script, Dialect};

fn main() {
    let mut scene = Scene::new();
    let code = r#"
        _p = box(1,2,3,at=(1,0,0))
        inst(_p,at=[(4*i,1,3) for i in range(64)],rot=(0,0,90),scale=(2,1,1),name="row")
        inst(_p,at=[(4*i,11,3) for i in range(64)],rot=(0,0,90),scale=(2,1,1),name="rowB")
        inst(_p,at=[(-12,21,3)],rot=(0,0,90),scale=(2,1,1),name="single")
        group("bank",["row"],pivot=(120,2,1))
        group("bank/B","rowB",pivot="base")
        group("bank/C","single",pivot="center")
    "#;
    eval_script(&mut scene, Dialect::Pipe, code).expect("scene");
    for (name, opts) in [
        ("named", GlbSceneOptions::default()),
        ("gpu", GlbSceneOptions::realtime()),
        ("separate", GlbSceneOptions {deduplicate:false, ..GlbSceneOptions::realtime()}),
    ] {
        let bytes = scene.export_scene_glb_bytes_with_options(opts).expect("export");
        assert_eq!(bytes, scene.export_scene_glb_bytes_with_options(opts).expect("repeat"));
        std::fs::write(format!("{name}.glb"),bytes).expect("write");
    }
}
