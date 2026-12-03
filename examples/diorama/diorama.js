import * as THREE from "three";
import { SVGRenderer } from "three/addons/renderers/SVGRenderer.js";

// Original low-poly world. The renderer uses real 3D geometry and camera
// projection, but draws vector paths on CPU instead of requiring WebGL.
window.createDiorama = function(host) {
  const scene = new THREE.Scene();
  const camera = new THREE.OrthographicCamera(-4.6, 4.6, 4.25, -4.25, 0.1, 80);
  const renderer = new SVGRenderer();
  renderer.setSize(700,646);
  renderer.setQuality("high");
  renderer.setPrecision(1);
  renderer.setClearColor(0x243f52, 1);
  host.appendChild(renderer.domElement);
  host.dataset.renderer = "three-svg-cpu";
  scene.add(new THREE.AmbientLight(0xffffff,1.05));
  const light=new THREE.DirectionalLight(0xffffff,2.0);
  light.position.set(5,9,6);scene.add(light);
  const mat=(color)=>new THREE.MeshLambertMaterial({color,flatShading:true});
  const soil=mat(0x956040), grass=mat(0x6fa467), bark=mat(0x8e5837);
  const leaf=[mat(0x80c879),mat(0x4e9c68),mat(0xb0d482)];
  const stone=mat(0xa7b3b7), seedMat=mat(0xf1b960), waterMat=mat(0x7bd6e8);
  function mesh(geo,material,x,y,z,parent=scene){
    const m=new THREE.Mesh(geo,material);m.position.set(x,y,z);parent.add(m);return m;
  }
  mesh(new THREE.BoxGeometry(6.4,.75,5.5),soil,0,-.45,0);
  mesh(new THREE.BoxGeometry(6.4,.15,5.5),grass,0,0,0);
  for(const [x,z,s] of [[-2.3,1.5,.22],[2.4,-1.6,.35],[2.1,1.7,.2],[-2.4,-1.9,.25]]){
    mesh(new THREE.DodecahedronGeometry(s,0),stone,x,s*.55,z);
  }
  const seed=mesh(new THREE.IcosahedronGeometry(.42,0),seedMat,0,.12,0);
  seed.scale.set(1.25,.65,.8);
  const plant=new THREE.Group();plant.position.y=.07;scene.add(plant);
  mesh(new THREE.CylinderGeometry(.14,.25,2.7,8),bark,0,1.35,0,plant);
  function branch(a,b,r){
    const v=new THREE.Vector3(...a),w=new THREE.Vector3(...b),d=w.clone().sub(v);
    const m=mesh(new THREE.CylinderGeometry(r*.55,r,d.length(),6),bark,0,0,0,plant);
    m.position.copy(v.add(w).multiplyScalar(.5));m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),d.normalize());
  }
  branch([0,1.2,0],[-.85,2.3,.25],.115);branch([0,1.55,0],[.9,2.65,-.35],.11);
  const crowns=[[0,3.05,0,1.15],[-.92,2.55,.22,.75],[.95,2.9,-.32,.78],[.2,2.55,.8,.66]];
  crowns.forEach(([x,y,z,r],i)=>mesh(new THREE.IcosahedronGeometry(r,0),leaf[i%3],x,y,z,plant));
  const drops=[];
  for(let i=0;i<5;i++) drops.push(mesh(new THREE.OctahedronGeometry(.16,0),waterMat,-1.1+i*.55,2.7+i*.12,.5));
  const sun=mesh(new THREE.IcosahedronGeometry(.48,0),mat(0xffd785),-2.5,3.1,-1.3);
  const clamp=x=>Math.max(0,Math.min(1,x));
  const ease=x=>{x=clamp(x);return x*x*(3-2*x);};
  function draw(i,p,t){
    const growth=i===0?.03:i===1?.08+.52*ease(p):.60+.40*ease(p);
    plant.scale.setScalar(growth);plant.visible=i>0;
    seed.visible=i===0;seed.position.y=.17+.06*Math.sin(t*2);
    sun.visible=i>0;
    drops.forEach((m,k)=>{m.visible=i===1;m.position.y=.4+2.5*(1-((p*1.6+k*.17)%1));});
    const angle=.72+Math.min(t,90)*.028;
    camera.position.set(10*Math.cos(angle),7,10*Math.sin(angle));
    camera.lookAt(0,1.25,0);camera.updateMatrixWorld();
    renderer.render(scene,camera);
  }
  draw(0,0,0);
  return {draw,backend:"three-svg-cpu"};
};
