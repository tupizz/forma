
#[cfg(test)]
mod camera_reference {
    use super::*;
    use super::super::render_camera_png_bytes;
    use crate::mesh::Material;

    #[test]
    fn reference() {
        let camera = Camera { eye:[0.;3], target:[0.,10000.,0.], up:[0.,0.,1.],
            width:256,height:256,ortho_height:None,fov_y_degrees:Some(90.) };
        let make = |points:&[[f64;3]], rgba:Vec<[f32;4]>| {
            let mut m=PolyMesh::new();
            for &p in points {m.add_vert(Vec3::from_array(p));}
            m.add_face((0..points.len()).collect::<Vec<_>>(),7,None);
            m.materials.push(Material::default());
            m.materials.push(Material {color:[0.75,1.,0.875,0.8],..Default::default()});
            m.faces[0].mat_id=1;
            m.faces[0].colors=rgba;
            m
        };
        let r=[1.,0.,0.,0.]; let g=[0.,1.,0.,1.]; let b=[0.,0.,1.,1.];
        let p=[0.,0.,-0.5]; let q=[0.75,2.,0.5]; let s=[-0.75,2.,0.5];
        let cases=[
            (vec![p,q,s], vec![[0.375,1.,0.],q,s,[-0.375,1.,0.]],vec![[0.5,0.5,0.,0.5],g,b,[0.5,0.,0.5,0.5]]),
            (vec![[-0.75,0.,-0.5],[0.75,0.,-0.5],[0.,4.,0.5]],vec![[0.5625,1.,-0.25],[0.,4.,0.5],[-0.5625,1.,-0.25]],vec![[0.,0.75,0.25,1.],b,[0.75,0.,0.25,0.25]]),
            (vec![p,[0.5,1.,-0.25],s], vec![[0.5,1.,-0.25],s,[-0.375,1.,0.]],vec![g,b,[0.5,0.,0.5,0.5]])];
        for (i,(original,points,colors)) in cases.into_iter().enumerate() {
            for (name,src,dst) in [("gradient",vec![r,g,b],colors),("missing",vec![],vec![]),("partial",vec![g],vec![])] {
                let input=make(&original,src);
                let manual=make(&points,dst.clone());
                let cut=Frame::new(&camera,&input).unwrap().clip(&input).unwrap();
                assert_eq!(cut.faces.len(),1);
                assert_eq!(cut.faces[0].mat_id,1);
                assert_eq!(cut.faces[0].colors,dst);
                let image=render_camera_png_bytes(&input,&camera).unwrap();
                let expected=render_camera_png_bytes(&manual,&camera).unwrap();
                assert!(image==expected);
                let path=std::env::var("REFERENCE").unwrap();
                std::fs::write(format!("{path}/{i}-{name}.png"),image).unwrap();
                std::fs::write(format!("{path}/{i}-{name}-manual.png"),expected).unwrap();
                println!("case {i} {name} identical");
            }
        }
    }
}
