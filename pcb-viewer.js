import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
{
  // The PCB on its own: KiCad's 3D export (pcb.glb) with KiCad's top view (pcb-top.jpg) as its surface, plus the parts
  // KiCad has no model for: the ESP-01 and HX711 modules, and the fuse in its clips. World: mm, z up, the board's
  // centre at the origin; a KiCad point (x, y) is at (x - 60, 25 - y).
  const box = document.getElementById("pcbview"), msg = document.getElementById("pcbmsg");
  if (box) {
    let started = false;
    new IntersectionObserver((es, ob) => {
      if (es.some((e) => e.isIntersecting) && !started) { started = true; ob.disconnect(); start(); }
    }, { rootMargin: "200px" }).observe(box);

    function start() {
      const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      box.appendChild(renderer.domElement);
      const scene = new THREE.Scene();
      scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(renderer), 0.04).texture;
      const camera = new THREE.PerspectiveCamera(30, 1, 1, 2000);
      camera.up.set(0, 0, 1);
      const controls = new OrbitControls(camera, renderer.domElement);
      controls.enableDamping = true; controls.minDistance = 40; controls.maxDistance = 600;
      const home = () => { camera.position.set(-22, -118, 92); controls.target.set(0, 2, 4); controls.update(); };
      home();
      scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 0.6));
      const sun = new THREE.DirectionalLight(0xffffff, 2.0); sun.position.set(-80, -120, 260); scene.add(sun);
      const fill = new THREE.DirectionalLight(0xffffff, 0.5); fill.position.set(120, 140, 120); scene.add(fill);

      const std = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, side: THREE.DoubleSide, ...extra });
      const add = (geo, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); scene.add(o); return o; };
      const cube = (w, d, h, m, x, y, z) => add(new THREE.BoxGeometry(w, d, h), m, x, y, z);
      const tbox = (w, d, h, side, top, x, y, z) => add(new THREE.BoxGeometry(w, d, h), [side, side, side, side, top, side], x, y, z);
      const tex = (w, h, draw) => {
        const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h);
        const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
      };
      const kx = (x) => x - 60, ky = (y) => 25 - y;     // KiCad -> world
      const T = 1.6;                                      // board thickness; z = 0 is its underside

      // the board and its parts from KiCad (glTF: metres, y up)
      const parts = new THREE.Group(); parts.matrixAutoUpdate = false;
      parts.matrix.set(1000, 0, 0, -60, 0, 0, -1000, 25, 0, 1000, 0, 0, 0, 0, 0, 1);
      scene.add(parts);
      new GLTFLoader().load("pcb.glb", (g) => { parts.add(g.scene); if (msg) msg.remove(); },
        undefined, () => { if (msg) msg.textContent = (window.lpgLang ? window.lpgLang.L : String)("The 3D board couldn't load. Reload the page to try again."); });
      // its top face: KiCad's top view, on the outline with the notch and the four holes
      const outline = new THREE.Shape([[0, 0], [58, 0], [58, 8], [68, 8], [68, 0], [120, 0], [120, 50], [0, 50]].map(([x, y]) => new THREE.Vector2(x, y)));
      for (const [x, y] of [[3.5, 3.5], [116.5, 3.5], [3.5, 46.5], [116.5, 46.5]]) { const p = new THREE.Path(); p.absarc(x, y, 1.6, 0, Math.PI * 2, true); outline.holes.push(p); }
      const topGeo = new THREE.ShapeGeometry(outline, 24);
      { const uv = topGeo.attributes.uv, pos = topGeo.attributes.position;
        for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / 120, 1 - pos.getY(i) / 50); }
      const topTex = new THREE.TextureLoader().load("pcb-top.jpg"); topTex.colorSpace = THREE.SRGBColorSpace; topTex.anisotropy = 8;
      const top = new THREE.Mesh(topGeo, std(0xffffff, { map: topTex, roughness: 0.5 }));
      top.matrixAutoUpdate = false; top.matrix.set(1, 0, 0, -60, 0, -1, 0, 25, 0, 0, 1, T + 0.02, 0, 0, 0, 1);
      scene.add(top);

      const plastic = std(0x111111, { roughness: 0.6 });
      // ESP-01 on a 2 x 4 female header (U2), antenna end to the right
      const espTex = tex(248, 143, (g, w, h) => {
        g.fillStyle = "#14233f"; g.fillRect(0, 0, w, h);
        g.strokeStyle = "#b8963e"; g.lineWidth = 5; g.beginPath(); g.moveTo(188, 14);
        for (let i = 0; i < 5; i++) { g.lineTo(234, 14 + i * 24); g.lineTo(234, 26 + i * 24); g.lineTo(198, 26 + i * 24); g.lineTo(198, 38 + i * 24); }
        g.stroke();
        for (const x of [17.6, 43]) for (let i = 0; i < 4; i++) {
          g.fillStyle = "#c9a646"; g.beginPath(); g.arc(x, 38 + i * 25.4, 8, 0, 7); g.fill();
          g.fillStyle = "#111"; g.beginPath(); g.arc(x, 38 + i * 25.4, 3.5, 0, 7); g.fill();
        }
        g.fillStyle = "#e8e8e8"; g.font = "700 16px Arial"; g.textAlign = "center"; g.fillText("ESP-01", 120, 132);
      });
      cube(5.08, 10.16, 8.5, plastic, kx(93.73), ky(18.81), T + 4.25);
      cube(5.08, 10.16, 2.5, plastic, kx(93.73), ky(18.81), T + 8.5 + 1.25);
      const espZ = T + 8.5 + 2.5;
      tbox(24.8, 14.3, 1, std(0x14233f), std(0xffffff, { map: espTex, roughness: 0.5 }), kx(103.35), ky(18.7), espZ + 0.5);
      cube(5, 5, 0.9, std(0x1a1a1a, { roughness: 0.4 }), kx(101.5), ky(18.7), espZ + 1.45);
      cube(5, 4, 1.2, std(0x1a1a1a, { roughness: 0.4 }), kx(96.6), ky(18.7), espZ + 1.6);
      // HX711 module on its two pin sockets (U3A, U3B): E+ to B+ on the left, GND DT SCK VCC on the right
      const hxTex = tex(345, 200, (g, w, h) => {
        g.fillStyle = "#2a7a3b"; g.fillRect(0, 0, w, h);
        const inL = ["E+", "E-", "A-", "A+", "B-", "B+"], outL = ["GND", "DT", "SCK", "VCC"];
        g.font = "600 13px Arial"; g.textAlign = "left"; g.textBaseline = "middle";
        inL.forEach((t, i) => { const y = 36.5 + i * 25.4; g.fillStyle = "#c9a646"; g.beginPath(); g.arc(20, y, 8, 0, 7); g.fill(); g.fillStyle = "#f2f2f2"; g.fillText(t, 34, y); });
        g.textAlign = "right";
        outL.forEach((t, i) => { const y = 36.5 + i * 25.4; g.fillStyle = "#c9a646"; g.beginPath(); g.arc(325, y, 8, 0, 7); g.fill(); g.fillStyle = "#f2f2f2"; g.fillText(t, 311, y); });
        g.font = "700 20px Arial"; g.textAlign = "center"; g.fillText("HX711", 172, 170);
      });
      cube(2.5, 15.24, 2.5, plastic, kx(80), ky(37.35), T + 8.5 + 1.25);
      cube(2.5, 10.16, 2.5, plastic, kx(110.48), ky(34.81), T + 8.5 + 1.25);
      const hxZ = T + 8.5 + 2.5;
      tbox(34.5, 20, 1.6, std(0x2a7a3b), std(0xffffff, { map: hxTex, roughness: 0.5 }), kx(95.24), ky(37.35), hxZ + 0.8);
      cube(10, 4, 1.5, std(0x151515, { roughness: 0.6 }), kx(96), ky(38), hxZ + 1.6 + 0.75);
      // F1: the 5 x 20 mm glass fuse in its two clips
      const FZ = T + 7, fx = kx(20), fy = ky(43);
      const tin = std(0xcfd2d6, { metalness: 0.85, roughness: 0.3 });
      const along = (geo) => geo.rotateZ(Math.PI / 2);   // cylinders lie along the board's x
      add(along(new THREE.CylinderGeometry(2.45, 2.45, 9.2, 32)), std(0xdfe9f2, { transparent: true, opacity: 0.45, roughness: 0.1, metalness: 0 }), fx, fy, FZ);
      add(along(new THREE.CylinderGeometry(0.15, 0.15, 9.2, 8)), std(0x555555), fx, fy, FZ);
      for (const s of [-1, 1]) {
        add(along(new THREE.CylinderGeometry(2.55, 2.55, 5.4, 32)), tin, fx + s * 7.3, fy, FZ);
        for (const c of [-1, 1]) cube(4, 0.3, FZ + 1.5, tin, fx + s * 8.4, fy + c * 2.85, (FZ + 1.5) / 2);
        cube(4, 6, 0.3, tin, fx + s * 8.4, fy, FZ - 2.65);
      }

      document.getElementById("pcbreset")?.addEventListener("click", home);
      const size = () => { const w = box.clientWidth, h = box.clientHeight; renderer.setSize(w, h, false); renderer.domElement.style.width = "100%"; renderer.domElement.style.height = "100%"; camera.aspect = w / h; camera.updateProjectionMatrix(); };
      new ResizeObserver(size).observe(box); size();
      let visible = true;
      new IntersectionObserver((es) => { visible = es.some((e) => e.isIntersecting); }).observe(box);
      (function tick() { if (visible) { controls.update(); renderer.render(scene, camera); } requestAnimationFrame(tick); })();
    }
  }
}
