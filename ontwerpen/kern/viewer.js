// viewer.js - toont het 3D-net van asmodel.net() met three.js (r128). Gebruik: const v = maakViewer(element); v.zet(net);
function maakViewer(el) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(window.devicePixelRatio || 1);
  el.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xf3f5f7);
  const camera = new THREE.PerspectiveCamera(35, 1, 1, 10000);
  const controls = new THREE.OrbitControls(camera, renderer.domElement);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 0.75));
  const zon = new THREE.DirectionalLight(0xffffff, 0.75);
  zon.position.set(200, 300, 400);
  scene.add(zon);
  let groep = null, eersteKeer = true;

  function maat() {
    const w = el.clientWidth || 600, h = el.clientHeight || 300;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }
  window.addEventListener("resize", maat);
  maat();

  function zet(net) {
    if (groep) { scene.remove(groep); groep.traverse(o => o.geometry && o.geometry.dispose()); }
    groep = new THREE.Group();
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(net.positions, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(net.colors, 3));
    g.setIndex(net.indices);
    g.computeVertexNormals();
    groep.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.35, roughness: 0.45, side: THREE.DoubleSide })));
    for (const omtrek of net.spie || []) {
      const p = [], idx = [];
      const cx = omtrek.reduce((s, q) => s + q[0], 0) / omtrek.length;
      p.push(cx, omtrek[0][1], 0);
      omtrek.forEach(q => p.push(q[0], q[1], q[2]));
      for (let i = 1; i <= omtrek.length; i++) idx.push(0, i, i % omtrek.length + 1);
      const sg = new THREE.BufferGeometry();
      sg.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
      sg.setIndex(idx);
      groep.add(new THREE.Mesh(sg, new THREE.MeshBasicMaterial({ color: 0x2b3640, side: THREE.DoubleSide })));
    }
    const doos = new THREE.Box3().setFromObject(groep);
    const midden = doos.getCenter(new THREE.Vector3());
    groep.position.sub(midden);
    scene.add(groep);
    if (eersteKeer) {
      const L = doos.max.x - doos.min.x;
      camera.position.set(0.12 * L, 0.32 * L, 0.72 * L);
      controls.target.set(0, 0, 0);
      controls.update();
      eersteKeer = false;
    }
  }

  (function teken() { requestAnimationFrame(teken); renderer.render(scene, camera); })();
  return { zet };
}
