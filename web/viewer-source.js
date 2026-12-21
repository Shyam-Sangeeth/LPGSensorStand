import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
{
  // Sizes from lpg-stand.scad with A = 269.1, B = 17 (measured): the sleeve goes through the board. World: mm, z up,
  // z = 0 at the board's top.
  // It takes cylinders with B from 5 to 27 mm: the face stands at 29 with no cylinder, so yours pushes it 12 mm down.
  const A = 269.1, B = 17, reach = 29 - B, cupLow = -4, cupH = 31, pocketFloor = 31 - 10.1;
  const springZ = -32, springLen = cupLow + (cupH - 10.1 - 2.5) - springZ;   // it stands in the housing under the board
  const BOARD = 406.4, BT = 17;            // 16 in square, 17 mm MDF
  const SP = 17;                           // an MDF spacer, 60 mm square, between each load-cell holder and the board
  const FLOOR = -BT - SP - 24.3;           // the spacers and load-cell feet hold the board's underside 41.3 mm up
  const box = document.getElementById("view"), msg = document.getElementById("vmsg");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.localClippingEnabled = true;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  box.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(renderer), 0.04).texture;
  const camera = new THREE.PerspectiveCamera(35, 1, 1, 6000);
  camera.up.set(0, 0, 1);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  const home = () => { camera.position.set(300, -430, 260); controls.target.set(40, 0, 30); controls.update(); };
  home();
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404050, 0.5));
  const sun = new THREE.DirectionalLight(0xffffff, 2.2);
  sun.position.set(260, -320, 700);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, { left: -480, right: 480, top: 480, bottom: -480, near: 10, far: 2000 });
  sun.shadow.bias = -0.0004;
  scene.add(sun);
  const fill = new THREE.DirectionalLight(0xffffff, 0.5); fill.position.set(-300, 300, 200); scene.add(fill);

  const clip = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);  // "cut open" removes the half nearest the viewer
  const mats = [];                                               // materials that "cut open" clips
  const std = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.05, side: THREE.DoubleSide, ...extra });
  const mat = (color, extra = {}) => { const m = std(color, extra); mats.push(m); return m; };
  const root = new THREE.Group(); scene.add(root);

  // ---------- textures drawn on canvases ----------
  const tex = (w, h, draw, srgb = true) => {
    const c = document.createElement("canvas"); c.width = w; c.height = h;
    draw(c.getContext("2d"), w, h);
    const t = new THREE.CanvasTexture(c);
    if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    return t;
  };
  let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  // MDF, sealed with clear varnish: an even brown with fine fibre speckle, no grain; the cut edges a little darker
  const mdfTop = tex(1024, 1024, (g, w, h) => {
    g.fillStyle = "#b88a5c"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 26000; i++) {
      const d = rnd() < 0.5; g.fillStyle = d ? `rgba(110,72,38,${0.08 + rnd() * 0.14})` : `rgba(230,195,150,${0.06 + rnd() * 0.12})`;
      g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2.2, 1 + rnd() * 1.2);
    }
    for (let i = 0; i < 40; i++) {   // faint blotches, as varnish soaks in unevenly
      const x = rnd() * w, y = rnd() * h, r = g.createRadialGradient(x, y, 1, x, y, 40 + rnd() * 80);
      r.addColorStop(0, "rgba(120,80,45,.07)"); r.addColorStop(1, "rgba(120,80,45,0)"); g.fillStyle = r; g.fillRect(x - 120, y - 120, 240, 240);
    }
  });
  mdfTop.wrapS = mdfTop.wrapT = THREE.RepeatWrapping; mdfTop.repeat.set(1 / BOARD, 1 / BOARD); mdfTop.offset.set(0.5, 0.5);
  const mdfSide = tex(256, 64, (g, w, h) => {
    g.fillStyle = "#9c7046"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? "70,45,22" : "205,165,120"},${0.1 + rnd() * 0.15})`; g.fillRect(rnd() * w, rnd() * h, 1 + rnd() * 2, 1); }
    g.fillStyle = "rgba(80,52,28,.35)"; g.fillRect(0, 0, w, 6); g.fillRect(0, h - 6, w, 6);   // denser skins at the faces
  });
  mdfSide.wrapS = mdfSide.wrapT = THREE.RepeatWrapping; mdfSide.repeat.set(1 / 120, 1 / BT);
  const tile = tex(512, 512, (g, w, h) => {
    g.fillStyle = "#d6d2ca"; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(${rnd() < 0.5 ? 255 : 90},${rnd() < 0.5 ? 250 : 90},${rnd() < 0.5 ? 240 : 85},.05)`; g.fillRect(rnd() * w, rnd() * h, 2, 2); }
    g.strokeStyle = "#a9a49b"; g.lineWidth = 6; g.strokeRect(0, 0, w, h);
  });
  tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.repeat.set(1800 / 600, 1800 / 600);
  // perfboard: 2.54 mm grid of tinned pads, 10 px per mm (x across, y along)
  const perf = (wmm, hmm, base) => tex(wmm * 10, hmm * 10, (g, w, h) => {
    g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let x = (w % 25.4) / 2 + 12.7; x < w; x += 25.4)
      for (let y = (h % 25.4) / 2 + 12.7; y < h; y += 25.4) {
        g.fillStyle = "#c9b57a"; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill();
        g.fillStyle = "#1a1a1a"; g.beginPath(); g.arc(x, y, 4.5, 0, 7); g.fill();
      }
  });
  const label = (w, h, bg, lines) => tex(w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    for (const [txt, x, y, size, col, rot = 0, weight = 600] of lines) {
      g.save(); g.translate(x, y); g.rotate(rot); g.fillStyle = col; g.font = `${weight} ${size}px Inter, Arial, sans-serif`;
      g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 0, 0); g.restore();
    }
  });

  // ---------- helpers ----------
  const add = (parent, geo, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); parent.add(o); return o; };
  const cube = (parent, w, d, h, m, x, y, z) => add(parent, new THREE.BoxGeometry(w, d, h), m, x, y, z);  // centre
  const cylZ = (r, h, seg = 32) => new THREE.CylinderGeometry(r, r, h, seg).rotateX(Math.PI / 2);
  const lathe = (pts, seg = 96) => new THREE.LatheGeometry(pts.map(([r, z]) => new THREE.Vector2(r, z)), seg).rotateX(Math.PI / 2);
  // a face-textured box: material array order +x, -x, +y, -y, +z, -z
  const tbox = (parent, w, d, h, side, topMat, x, y, z) => add(parent, new THREE.BoxGeometry(w, d, h), [side, side, side, side, topMat, side], x, y, z);
  const wires = new THREE.Group(); root.add(wires);
  const wire = (pts, color, r = 0.5, parent = wires) => {
    const m = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y, z]) => new THREE.Vector3(x, y, z)), false, "centripetal", 0.5), Math.max(24, pts.length * 14), r, 8, false),
      std(color, { roughness: 0.45 }));
    parent.add(m); return m;
  };
  const COL = { red: 0xc62828, black: 0x1f1f1f, yellow: 0xf2c200, green: 0x2e9b45, white: 0xeeeeee, brown: 0x7a4a24, blue: 0x2a5bd7 };

  // ---------- floor and board ----------
  const floor = add(scene, new THREE.PlaneGeometry(1800, 1800), new THREE.MeshStandardMaterial({ map: tile, roughness: 0.35, metalness: 0 }), 40, 0, FLOOR);
  floor.receiveShadow = true;
  const sq = new THREE.Shape(); const h = BOARD / 2;
  sq.moveTo(-h, -h); sq.lineTo(h, -h); sq.lineTo(h, h); sq.lineTo(-h, h); sq.lineTo(-h, -h);
  const hole = new THREE.Path(); hole.absarc(0, 0, 27, 0, Math.PI * 2, true); sq.holes.push(hole);   // Ø54, for the sleeve
  const mdfMats = [mat(0xffffff, { map: mdfTop, roughness: 0.6 }), mat(0xffffff, { map: mdfSide, roughness: 0.85 })];
  const board = add(root, new THREE.ExtrudeGeometry(sq, { depth: BT, bevelEnabled: false, curveSegments: 32 }), mdfMats, 0, 0, -BT);

  // grease ring in the cup's well, around the face
  const ring = new THREE.Shape(); ring.absarc(0, 0, 17.2, 0, Math.PI * 2, false);
  const inner = new THREE.Path(); inner.absarc(0, 0, 8.75, 0, Math.PI * 2, true); ring.holes.push(inner);
  const grease = new THREE.Mesh(new THREE.ExtrudeGeometry(ring, { depth: 2.2, bevelEnabled: false, curveSegments: 48 }),
    mat(0xf4dfa0, { roughness: 0.12, transparent: true, opacity: 0.85 }));

  // ---------- the DYP L06 sensor (datasheet sizes: puck 33.8 x 7.9, face 17.5 standing 4.2 proud) ----------
  const sensor = new THREE.Group();
  add(sensor, lathe([[0.01, 0], [16.3, 0], [16.9, 0.6], [16.9, 7.3], [16.4, 7.9], [9.2, 7.9], [9.0, 8.1], [0.01, 8.1]]), mat(0x1c1d20, { roughness: 0.5 }));
  add(sensor, lathe([[0.01, 7.9], [8.75, 7.9], [8.75, 11.8], [8.45, 12.1], [0.01, 12.1]]), mat(0x3a3d42, { roughness: 0.25, metalness: 0.35 }));
  add(sensor, new THREE.CylinderGeometry(1.9, 2.2, 3.6, 20).rotateZ(Math.PI / 2), mat(0x151515, { roughness: 0.7 }), 18.4, 0, 1.9);
  const sLabel = label(512, 512, "#f4f4f2", [["DYP", 256, 170, 90, "#c8102e", 0, 800], ["L062MCW", 256, 270, 64, "#111"], ["Liquid level sensor", 256, 350, 34, "#333", 0, 500], ["3.3-5V  I2C", 256, 400, 34, "#333", 0, 500]]);
  add(sensor, new THREE.CircleGeometry(13, 48).rotateX(Math.PI), mat(0xffffff, { map: sLabel, roughness: 0.6 }), 0, 0, -0.03);

  // ---------- the cylinder: domestic 14.2 kg size, red steel ----------
  const R = A / 2, Rb = A / 2 + 15;
  const H1 = B + 34, H2 = H1 + 430, HT = 95;          // body: bottom dome to H1, straight to H2, top dome HT tall
  const cylMats = [];
  const paint = (color, extra = {}) => { const m = mat(color, { roughness: 0.32, metalness: 0.25, ...extra }); cylMats.push(m); return m; };
  const cyl = new THREE.Group(); root.add(cyl);
  const red = paint(0xc0141c);
  const bodyPts = [];
  for (let i = 0; i <= 24; i++) { const r = Rb * i / 24; bodyPts.push([Math.max(r, 0.01), B + 34 * (r / Rb) ** 2]); }
  bodyPts.push([Rb, H2]);
  for (let i = 1; i <= 20; i++) { const t = (i / 20) * Math.acos(34 / Rb); bodyPts.push([Rb * Math.cos(t), H2 + HT * Math.sin(t)]); }
  const top = H2 + HT * Math.sin(Math.acos(34 / Rb));
  bodyPts.push([34, top + 6], [0.01, top + 6]);
  add(cyl, lathe(bodyPts, 128), red);
  add(cyl, new THREE.TorusGeometry(Rb + 0.2, 1.4, 8, 128), red, 0, 0, (H1 + H2) / 2);                  // weld seam
  add(cyl, lathe([[R - 3, 0], [R, 0], [R, B + 28], [R - 3, B + 28], [R - 3, 0]], 128), red);                     // foot ring
  add(cyl, new THREE.TorusGeometry(R - 1.5, 1.8, 8, 128), red, 0, 0, 1.2);                             // its rolled edge
  for (let i = 0; i < 3; i++)                                                                         // ventilation holes
    add(cyl, new THREE.CylinderGeometry(R + 0.3, R + 0.3, 18, 12, 1, true, i * 2.094 + 0.6, 0.22).rotateX(Math.PI / 2), paint(0x150808, { roughness: 0.9 }), 0, 0, 30);
  // valve guard (shroud): a ring with three hand holes, and the brass valve with its cap
  const sz0 = top - 40, sh = 150, sr = 112;
  add(cyl, new THREE.CylinderGeometry(sr, sr, 70, 96, 1, true).rotateX(Math.PI / 2), red, 0, 0, sz0 + 35);
  for (let i = 0; i < 3; i++)
    add(cyl, new THREE.CylinderGeometry(sr, sr, sh - 70, 32, 1, true, i * 2.094 + 0.55, 1.55).rotateX(Math.PI / 2), red, 0, 0, sz0 + 70 + (sh - 70) / 2);
  add(cyl, new THREE.TorusGeometry(sr, 3, 10, 128), red, 0, 0, sz0 + sh);
  for (let i = 0; i < 3; i++) {                                                                        // stays to the dome
    const a = i * 2.094 + 1.3;
    add(cyl, new THREE.BoxGeometry(70, 6, 30), red, Math.cos(a) * (sr - 30), Math.sin(a) * (sr - 30), sz0 + 8).rotation.z = a;
  }
  const brass = mat(0xc9a13b, { metalness: 0.9, roughness: 0.3 });
  add(cyl, cylZ(14, 42, 24), brass, 0, 0, top + 6 + 21);
  add(cyl, new THREE.CylinderGeometry(9, 9, 22, 6).rotateZ(Math.PI / 2), brass, 16, 0, top + 30);
  add(cyl, cylZ(17, 24, 32), paint(0xf2b705, { roughness: 0.5, metalness: 0 }), 0, 0, top + 6 + 42 + 12);
  cyl.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });

  // ---------- inside the electronics box: the PCB (pcb/ folder) in lpg-stand.scad's box for it ----------
  // A KiCad point (x, y) on the board, h above its underside, is at world (PX + y, x - PY, PZ + h).
  const PX = BOARD / 2 + 4.4, PY = 54.5, PZ = 9;
  const pcbEdge = std(0x2b6e3f, { roughness: 0.6 });
  const plastic = std(0x111111, { roughness: 0.6 });
  // the board and its parts, as KiCad exports them (glTF: metres, y up)
  const pcbParts = new THREE.Group(); root.add(pcbParts);
  pcbParts.matrixAutoUpdate = false;
  pcbParts.matrix.set(0, 0, 1000, PX, 1000, 0, 0, -PY, 0, 1000, 0, PZ, 0, 0, 0, 1);
  new GLTFLoader().load("pcb.glb", (g) => {
    g.scene.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    pcbParts.add(g.scene);
  });
  // its top face: KiCad's own top view of the board (solder mask, silkscreen, pads), on the board's outline
  const outline = new THREE.Shape([[0, 0], [58, 0], [58, 8], [68, 8], [68, 0], [120, 0], [120, 50], [0, 50]].map(([x, y]) => new THREE.Vector2(x, y)));
  for (const [x, y] of [[3.5, 3.5], [116.5, 3.5], [3.5, 46.5], [116.5, 46.5]]) { const p = new THREE.Path(); p.absarc(x, y, 1.6, 0, Math.PI * 2, true); outline.holes.push(p); }
  const topGeo = new THREE.ShapeGeometry(outline, 24);
  { const uv = topGeo.attributes.uv, pos = topGeo.attributes.position;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, pos.getX(i) / 120, 1 - pos.getY(i) / 50); }
  const topTex = new THREE.TextureLoader().load("pcb-top.jpg");
  topTex.colorSpace = THREE.SRGBColorSpace; topTex.anisotropy = 8;
  const pcbTop = new THREE.Mesh(topGeo, std(0xffffff, { map: topTex, roughness: 0.5 }));
  pcbTop.matrixAutoUpdate = false; pcbTop.receiveShadow = true;
  pcbTop.matrix.set(0, 1, 0, PX, 1, 0, 0, -PY, 0, 0, 1, PZ + 1.62, 0, 0, 0, 1);
  root.add(pcbTop);
  const pcbZ = PZ + 1.6;                                  // the board's top face
  // ESP-01 on a 2 x 4 female header (U2), antenna end towards the HX711
  const espTex = tex(143, 248, (g, w, hh) => {
    g.fillStyle = "#14233f"; g.fillRect(0, 0, w, hh);
    g.strokeStyle = "#b8963e"; g.lineWidth = 5; g.beginPath(); g.moveTo(14, 58);
    for (let i = 0; i < 5; i++) { g.lineTo(14 + i * 24, 14); g.lineTo(26 + i * 24, 14); g.lineTo(26 + i * 24, 50); g.lineTo(38 + i * 24, 50); }
    g.stroke();
    for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
      g.fillStyle = "#c9a646"; g.beginPath(); g.arc(34.5 + i * 25.4, 233 - r * 25.4, 8, 0, 7); g.fill();
      g.fillStyle = "#111"; g.beginPath(); g.arc(34.5 + i * 25.4, 233 - r * 25.4, 3.5, 0, 7); g.fill();
    }
    g.fillStyle = "#e8e8e8"; g.font = "700 15px Arial"; g.textAlign = "center"; g.fillText("ESP-01", 71, 186);
  });
  cube(root, 10.16, 5.08, 8.5, plastic, PX + 18.81, 93.73 - PY, pcbZ + 4.25);            // female header
  cube(root, 10.16, 5.08, 2.5, plastic, PX + 18.81, 93.73 - PY, pcbZ + 8.5 + 1.25);      // the module's pin spacer
  const espZ = pcbZ + 8.5 + 2.5;
  tbox(root, 14.3, 24.8, 1, std(0x14233f), std(0xffffff, { map: espTex, roughness: 0.5 }), PX + 18.7, 103.35 - PY, espZ + 0.5);
  cube(root, 5, 5, 0.9, std(0x1a1a1a, { roughness: 0.4 }), PX + 18.7, 101.5 - PY, espZ + 1.45);        // ESP8266
  cube(root, 4, 5, 1.2, std(0x1a1a1a, { roughness: 0.4 }), PX + 18.7, 96.6 - PY, espZ + 1.6);           // flash
  // HX711 module on its two pin sockets (U3A, U3B); its E+ to B+ row is on U3A, towards the board's middle
  const hxTop = tex(200, 340, (g, w, hh) => {
    g.fillStyle = "#2a7a3b"; g.fillRect(0, 0, w, hh);
    const inL = ["E+", "E-", "A-", "A+", "B-", "B+"], outL = ["GND", "DT", "SCK", "VCC"];
    g.fillStyle = "#f2f2f2"; g.font = "600 13px Arial"; g.textAlign = "center";
    inL.forEach((t, i) => { const x = 36.5 + i * 25.4; g.fillStyle = "#c9a646"; g.beginPath(); g.arc(x, 15, 8, 0, 7); g.fill(); g.fillStyle = "#f2f2f2"; g.fillText(t, x, 42); });
    outL.forEach((t, i) => { const x = 61.9 + i * 25.4; g.fillStyle = "#c9a646"; g.beginPath(); g.arc(x, 325, 8, 0, 7); g.fill(); g.fillStyle = "#f2f2f2"; g.fillText(t, x, 300); });
    g.font = "700 20px Arial"; g.fillText("HX711", 100, 250);
  });
  const hxZ = pcbZ + 8.5 + 2.5;
  cube(root, 15.24, 2.5, 2.5, plastic, PX + 37.35, 80 - PY, pcbZ + 8.5 + 1.25);
  cube(root, 10.16, 2.5, 2.5, plastic, PX + 34.81, 110.48 - PY, pcbZ + 8.5 + 1.25);
  tbox(root, 20, 34, 1.6, std(0x2a7a3b), std(0xffffff, { map: hxTop, roughness: 0.5 }), PX + 37.35, 95.24 - PY, hxZ + 0.8).rotation.z = Math.PI;
  const chipTop = label(100, 250, "#151515", [["HX711", 50, 125, 26, "#bbb", -Math.PI / 2]]);
  tbox(root, 4, 10, 1.5, std(0x151515), std(0xffffff, { map: chipTop, roughness: 0.6 }), PX + 37.35, 94.24 - PY, hxZ + 1.6 + 0.75).rotation.z = Math.PI;
  // F1: the 5 x 20 mm glass fuse in its two clips, at KiCad (20, 43), along the board's x
  { const fx = PX + 43, fy = 20 - PY, fz = pcbZ + 7, tin = std(0xcfd2d6, { metalness: 0.85, roughness: 0.3 });
    add(root, new THREE.CylinderGeometry(2.45, 2.45, 9.2, 32), std(0xdfe9f2, { transparent: true, opacity: 0.45, roughness: 0.1, metalness: 0 }), fx, fy, fz);
    for (const s of [-1, 1]) {
      add(root, new THREE.CylinderGeometry(2.55, 2.55, 5.4, 32), tin, fx, fy + s * 7.3, fz);
      for (const c of [-1, 1]) cube(root, 0.3, 4, 8.5, tin, fx + c * 2.85, fy + s * 8.4, pcbZ + 4.25);
      cube(root, 6, 4, 0.3, tin, fx, fy + s * 8.4, fz - 2.65);
    } }
  // the sensor's JST XH plug in J1
  cube(root, 12.2, 4.6, 3.5, std(0xf1efe6, { roughness: 0.5 }), PX + 15.75, 64 - PY, PZ + 8.6 + 1.75);
  // cable gland (PG7) in the far end wall, where J2's openings face, and the mains cord
  const glandMat = std(0x26282b, { roughness: 0.6 });
  const GX = BOARD / 2 + 29.4;
  add(root, new THREE.CylinderGeometry(8.2, 8.2, 3, 6), glandMat, GX, -71.2, 17);
  add(root, new THREE.CylinderGeometry(7.4, 7.4, 4, 6), glandMat, GX, -76.9, 17);
  add(root, new THREE.CylinderGeometry(6.4, 5.6, 6.5, 32), glandMat, GX, -82.1, 17);
  wire([[GX, -68, 17], [GX, -78, 17], [GX, -90, 16.5], [GX, -110, 10], [GX, -130, -14], [GX, -146, FLOOR + 4], [GX, -170, FLOOR + 3.1], [GX + 5.6, -340, FLOOR + 3.1]], 0xf4f4f0, 3);
  // its two cores into J2: neutral (blue) in pin 1 at KiCad y 22.46, live (brown) in pin 2 at 27.54; the openings face the board's end
  wire([[GX, -68.5, 17.6], [GX + 1, -61, 17.2], [PX + 27.54, -55, 15.6], [PX + 27.54, -51.8, 15.6]], COL.brown, 0.65);
  wire([[GX, -68.5, 16.4], [GX - 1, -61, 16.6], [PX + 22.46, -55, 15.6], [PX + 22.46, -51.8, 15.6]], COL.blue, 0.65);

  // ---------- load cells: 34 x 34 aluminium, a tongue cut free by a U-shaped slot, a strain gauge under silicone ----------
  const cellShape = new THREE.Shape();
  { const r = 2, s = 17; cellShape.moveTo(-s + r, -s); cellShape.lineTo(s - r, -s); cellShape.quadraticCurveTo(s, -s, s, -s + r); cellShape.lineTo(s, s - r);
    cellShape.quadraticCurveTo(s, s, s - r, s); cellShape.lineTo(-s + r, s); cellShape.quadraticCurveTo(-s, s, -s, s - r); cellShape.lineTo(-s, -s + r);
    cellShape.quadraticCurveTo(-s, -s, -s + r, -s); }
  const slot = new THREE.Path(); slot.moveTo(12, -6.6); slot.lineTo(-7.6, -6.6); slot.lineTo(-7.6, 6.6); slot.lineTo(12, 6.6);
  slot.lineTo(12, 5); slot.lineTo(-6, 5); slot.lineTo(-6, -5); slot.lineTo(12, -5); slot.lineTo(12, -6.6); cellShape.holes.push(slot);
  for (const [x, y] of [[-13, -13], [-13, 13]]) { const p = new THREE.Path(); p.absarc(x, y, 1.7, 0, Math.PI * 2, true); cellShape.holes.push(p); }
  const cellGeo = new THREE.ExtrudeGeometry(cellShape, { depth: 6.2, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.2, bevelSegments: 1, curveSegments: 12 }).translate(0, 0, -6.4);
  const alu = std(0xc3c8ce, { metalness: 0.85, roughness: 0.32 });
  const LC = BOARD / 2 - 35;
  const spSq = new THREE.Shape(); spSq.moveTo(-30, -30); spSq.lineTo(30, -30); spSq.lineTo(30, 30); spSq.lineTo(-30, 30); spSq.lineTo(-30, -30);
  const spacerGeo = new THREE.ExtrudeGeometry(spSq, { depth: SP, bevelEnabled: false });
  const cellPos = [[-LC, -LC], [LC, -LC], [LC, LC], [-LC, LC]];   // 1 front left, then round
  const cellWires = [];
  for (const [cx, cy] of cellPos) {
    add(root, spacerGeo, mdfMats, cx, cy, -BT - SP);
    const c = new THREE.Group(); c.position.set(cx, cy, -BT - SP - 4); root.add(c);
    add(c, cellGeo, alu);
    add(c, cylZ(4, 1.4, 24), alu, 0, 0, -7.1);                               // centre bump, faces the floor
    cube(c, 4.5, 6, 0.1, std(0xc99a2e, { metalness: 0.4, roughness: 0.4 }), 9, 0, -6.65);
    add(c, new THREE.SphereGeometry(3.4, 20, 12).scale(1.1, 1.25, 0.35), std(0xf4f4f0, { roughness: 0.9 }), 9.5, 0, -6.6);
    c.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    cellWires.push([cx, cy]);
  }
  // a small joining board under the board, near the box: the twelve cell wires join here, four go on to the HX711
  tbox(root, 24, 20, 1.6, pcbEdge, std(0xffffff, { map: perf(24, 20, "#2b6e3f") }), 150, -32, -BT - 0.8);
  const cellCols = [COL.red, COL.white, COL.black];
  cellPos.forEach(([cx, cy], n) => {
    const s = Math.sign(cy), px = 140 + n * 5.5;
    cellCols.forEach((col, j) => {
      const o = (j - 1) * 1.1, ex = cx + 20.5;
      const pts = cx > 0
        // out of the holder's slot, up the spacer's side, then along the board's underside
        ? [[ex - 8, cy + o, -25.2 - SP], [ex + 1, cy + o, -24.5 - SP], [cx + 31.5, cy + o, -23 - SP], [cx + 32, cy + o, -BT - 4],
           [cx + 32, cy + o - s * 4, -19.4], [cx + 32, cy + o - s * 36, -19.4], [ex + 7 + o, s * 128, -19.4], [166 + o, s * 96, -19.4], [px + j * 1.4, s > 0 ? -24 : -40, -19]]
        : [[ex - 8, cy + o, -25.2 - SP], [ex + 1, cy + o, -24.5 - SP], [cx + 31.5, cy + o, -23 - SP], [cx + 32, cy + o, -BT - 4],
           [cx + 34, cy + o - s * 3, -19.4], [px - 30, s * (40 + n * 3) + o, -19.4], [px + j * 1.4, s > 0 ? -24 : -40, -19]];
      wire(pts, col, 0.45);
    });
  });
  // four wires from the joining board to J3's E+, E-, A-, A+ (on to the HX711 through the PCB): along the bracket's
  // groove, up the plate's hole and the board's notch, into J3's openings, which face the notch
  const X = PX + 2.8, Xc = PX + 0.8, Yh = 63 - PY;     // where the sensor's and the cells' wires come up, through the hole and the notch
  [COL.red, COL.black, COL.white, COL.green].forEach((col, k) => {
    const y = Yh - 2 + k * 1.1, ex = PX + 4 + k * 3.5;
    wire([[156 + k * 1.5, -26, -19.2], [166, -8 + k, -19], [176, y, -18.6], [Xc - 4, y, -18.6], [Xc, y, -17], [Xc, y, 11.5],
          [Xc + 1, 13.5, 13.8], [ex, 13.5, 14.6], [ex, 15.6, 14.6]], col, 0.45);
  });

  // ---------- the sensor's four wires (red VCC, black GND, yellow SCL, green SDA): cup, spring, board, box ----------
  const sensorWires = [COL.red, COL.black, COL.yellow, COL.green].map((col) => {
    const m = new THREE.Mesh(new THREE.BufferGeometry(), std(col, { roughness: 0.45 })); wires.add(m); return m;
  });
  function routeCable(cupZ, sensorZ) {
    const f = pocketFloor;
    const base = [[16, sensorZ + 1.9], [18.6, sensorZ + 1.9], [19.6, cupZ + f + 0.2], [18.8, cupZ + f - 1.3], [10, cupZ + f - 1.3],
                  [3, cupZ + f - 1.3], [0, cupZ + f - 4], [0, cupZ + 2], [0, springZ], [0, springZ - 1.5], [4, springZ - 1.6],
                  [33, springZ - 1.6], [40, springZ - 4], [46, -BT - 6], [52, -BT - 2.5], [60, -BT - 2],
                  [165, -BT - 2], [176, -BT - 1.6], [X - 4, -BT - 1.6], [X, -BT], [X, 3], [X, 12]];
    sensorWires.forEach((m, i) => {
      const off = (i - 1.5) * 1.0;
      const pts = base.map(([x, z]) => new THREE.Vector3(x, off + (x <= 60 ? 0 : x >= 170 ? Yh : ((x - 60) / 110) * Yh), z));
      // up out of the notch and down into the plug on J1 (pins 1 to 4 along KiCad y 12 to 19.5)
      const px = PX + 12 + i * 2.5;
      pts.push(new THREE.Vector3(X + 1, Yh + off, 19), new THREE.Vector3(px, 64 - PY, 25), new THREE.Vector3(px, 64 - PY, PZ + 8.6 + 3.5));
      m.geometry.dispose();
      m.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, false, "centripetal"), 300, 0.48, 8, false);
    });
  }

  // ---------- printed parts from model.json (each part's triangles from the STL files, base64 float32 x,y,z) ----------
  const geo = (b64) => {
    const bin = atob(b64), u8 = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(u8.buffer), 3));
    g.computeVertexNormals();
    return g;
  };
  const petg = (color) => mat(color, { roughness: 0.45, metalness: 0 });
  const parts = {};
  fetch("model.json").then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((m) => {
      parts.sleeve = add(root, geo(m.sleeve), petg(0x3b74c4));
      parts.cup = new THREE.Group(); root.add(parts.cup);
      add(parts.cup, geo(m.cup), petg(0xe8742c));
      grease.position.z = cupH - 2.2; parts.cup.add(grease);
      parts.sensor = sensor; root.add(sensor);
      parts.spring = add(root, geo(m.spring), mat(0xc4cad2, { metalness: 0.9, roughness: 0.25 }), 0, 0, springZ);
      add(root, geo(m.base), petg(0x3b74c4));
      const gb = geo(m.guide_block);
      parts.guides = [0, 90, 180, 270].map((a) => { const g = add(root, gb, petg(0xe8742c)); g.rotation.z = a * Math.PI / 180; return g; });
      parts.box = add(root, geo(m.box), petg(0xf1f1ec));
      parts.lid = add(root, geo(m.lid), petg(0xe6e6e0));
      add(root, geo(m.bracket), petg(0xf1f1ec));
      add(root, geo(m.feet_holder), petg(0x3b74c4));
      add(root, geo(m.feet_foot), petg(0x2b2f33));
      root.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
      msg.remove();
      update(true);
    }).catch(() => { msg.textContent = "The 3D model couldn't load. Reload the page to try again."; });

  // state: t = how far the cylinder is lowered (0 lifted, 1 set down), e = pulled apart (0 to 1)
  const ui = { cyl: document.getElementById("vcyl"), cut: document.getElementById("vcut"), exp: document.getElementById("vexp"),
               show: document.getElementById("vshow"), see: document.getElementById("vsee"), cab: document.getElementById("vcab"),
               state: document.getElementById("vstate") };
  let e = 0, eGoal = 0;
  function update(now) {
    if (!parts.cup) return;
    const t = ui.cyl.value / 100;
    const lift = (1 - t) * 90;                                  // cylinder height above its seated position
    const push = Math.min(reach, Math.max(0, reach - lift));    // how far its bottom pushes the sensor down
    const cupZ = cupLow - push;
    ui.state.textContent = t === 0 ? "lifted off" : push >= reach ? "set down" : push > 0 ? "touching" : "lowering";
    cyl.position.z = lift; cyl.visible = ui.show.checked;
    const see = ui.see.checked;
    for (const m of cylMats) { m.transparent = see; m.opacity = see ? 0.16 : 1; m.depthWrite = !see; m.needsUpdate = true; }
    cyl.traverse((o) => { if (o.isMesh) o.castShadow = !see; });
    eGoal = ui.exp.checked ? 1 : 0; if (now || reduce) e = eGoal;
    parts.cup.position.z = cupZ + e * 55;
    sensor.position.z = cupZ + pocketFloor + e * 95;
    parts.spring.scale.z = (springLen - push) / springLen;
    parts.lid.position.z = e * 45;
    for (const g of parts.guides) { const a = g.rotation.z; g.position.set(Math.cos(a) * e * 40, Math.sin(a) * e * 40, 0); }
    for (const m of mats) m.clippingPlanes = ui.cut.checked ? [clip] : [];
    routeCable(parts.cup.position.z, sensor.position.z);
    wires.visible = ui.cab.checked;
  }
  for (const el of [ui.cyl, ui.cut, ui.exp, ui.show, ui.see, ui.cab]) el.addEventListener("input", () => update(false));
  document.getElementById("vreset").addEventListener("click", home);

  const size = () => { const w = box.clientWidth, hgt = box.clientHeight; renderer.setSize(w, hgt, false); renderer.domElement.style.width = "100%"; renderer.domElement.style.height = "100%"; camera.aspect = w / hgt; camera.updateProjectionMatrix(); };
  const ro = new ResizeObserver(size); ro.observe(box); size();
  (function tick() {
    if (e !== eGoal) { e += Math.sign(eGoal - e) * 0.05; if (Math.abs(e - eGoal) < 0.05) e = eGoal; update(false); }
    controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick);
  })();
}
