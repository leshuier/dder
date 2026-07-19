/* 婵咪媛咪工作室 · 厨房篇 — Three.js 3D 渲染 */
window.Kitchen3D = (() => {
  if (typeof THREE === "undefined") {
    return { ready: false, createIcon() { return null; } };
  }

  const loops = new Set();
  let rafOn = false;
  const CHOP_COLORS = {
    tomato: 0xe03131, egg: 0xfff9db, greenOnion: 0x40c057, rice: 0xf8f9fa,
    ham: 0xff8787, tofu: 0xfff9db, potato: 0xb08968, carrot: 0xff922b,
    chicken: 0xffa94d, beef: 0x862e2e, pork: 0xe59972, cucumber: 0x51cf66,
    garlic: 0xfff9db, onion: 0xffe8cc, mushroom: 0x9c36b5, eggplant: 0x5f3dc4,
    cabbage: 0x69db7c, bokchoy: 0x40c057, strawberry: 0xe03131, lemon: 0xffe066,
    bread: 0xe67700, pea: 0x2f9e44, noodle: 0xfab005, pasta: 0xfab005,
    cheese: 0xffe066, chocolate: 0x5c4033, beet: 0x862e9c, butter: 0xffe066,
    shrimp: 0xff8787, nori: 0x212529, seaweed: 0x2b8a3e, oil: 0xffd43b,
    salt: 0xf8f9fa, sugar: 0xffffff, miso: 0xc92a2a, curry: 0xfab005,
    mapo: 0x862e2e, honey: 0xffd43b, soy: 0x862e2e, vinegar: 0xfff9db,
    milk: 0xffffff, dashi: 0xffd8a8, cream: 0xfff4e6, flour: 0xfff9db,
    tomatoSauce: 0xe03131, default: 0xc4956a,
  };

  function mat(color, opts = {}) {
    return new THREE.MeshStandardMaterial({
      color,
      roughness: opts.roughness ?? 0.42,
      metalness: opts.metalness ?? 0.06,
      ...opts,
    });
  }

  const TEX = {};
  let ENV_MAP = null;

  function canvasTex(draw, size = 256) {
    const c = document.createElement("canvas");
    c.width = c.height = size;
    const ctx = c.getContext("2d");
    draw(ctx, size);
    const t = new THREE.CanvasTexture(c);
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    if (THREE.SRGBColorSpace) t.colorSpace = THREE.SRGBColorSpace;
    return t;
  }

  function getTex(name, draw, size) {
    if (!TEX[name]) TEX[name] = canvasTex(draw, size);
    return TEX[name];
  }

  function initEnvMap(renderer) {
    if (ENV_MAP) return ENV_MAP;
    const pmrem = new THREE.PMREMGenerator(renderer);
    pmrem.compileEquirectangularShader();
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 256;
    const ctx = c.getContext("2d");
    const sky = ctx.createLinearGradient(0, 0, 0, 256);
    sky.addColorStop(0, "#fff9f0");
    sky.addColorStop(0.35, "#ffe8cc");
    sky.addColorStop(0.72, "#f5e0c8");
    sky.addColorStop(1, "#b8956a");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, 512, 256);
    ctx.fillStyle = "rgba(255,255,255,0.42)";
    ctx.beginPath();
    ctx.ellipse(360, 72, 72, 48, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(255,220,180,0.28)";
    ctx.beginPath();
    ctx.ellipse(100, 110, 58, 38, 0, 0, Math.PI * 2);
    ctx.fill();
    for (let i = 0; i < 60; i++) {
      ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.08})`;
      ctx.fillRect(Math.random() * 512, Math.random() * 120, 2, 2);
    }
    const eq = new THREE.CanvasTexture(c);
    if (THREE.SRGBColorSpace) eq.colorSpace = THREE.SRGBColorSpace;
    ENV_MAP = pmrem.fromEquirectangular(eq).texture;
    eq.dispose();
    pmrem.dispose();
    return ENV_MAP;
  }

  function dishAlbedoMap(key) {
    const seed = key.split("").reduce((a, c) => a + c.charCodeAt(0), 0);
    const rnd = seeded(seed);
    return getTex("dish_alb_" + key, (ctx, s) => {
      const hue = (seed * 37) % 360;
      const base = `hsl(${hue}, 42%, 58%)`;
      ctx.fillStyle = base;
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 120; i++) {
        const h = (hue + rnd() * 40 - 20 + 360) % 360;
        ctx.fillStyle = `hsla(${h}, 50%, ${45 + rnd() * 20}%, ${0.12 + rnd() * 0.2})`;
        ctx.beginPath();
        ctx.arc(rnd() * s, rnd() * s, 4 + rnd() * 18, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.strokeStyle = "rgba(255,255,255,0.08)";
      for (let y = 0; y < s; y += 6) {
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(s, y + Math.sin(y * 0.08 + seed) * 3);
        ctx.stroke();
      }
    });
  }

  function applyDishSurface(g, key) {
    /* 仅用于无专属 builder 的 fallback 菜品，避免覆盖已设好的食材颜色 */
    const map = dishAlbedoMap(key);
    g.traverse((o) => {
      if (!o.isMesh || !o.material) return;
      const m = o.material;
      if (m.transparent && m.opacity < 0.5) return;
      if (m.metalness > 0.5) return;
      if (o.parent?.type === "Group" && o.parent !== g) return;
      if (!m.map && m.roughness > 0.3) {
        m.map = map;
        m.needsUpdate = true;
        bindEnv(m, 0.32);
      }
    });
  }

  function layerMesh(mesh, order, opts = {}) {
    mesh.renderOrder = order;
    if (opts.depthWrite === false && mesh.material) mesh.material.depthWrite = false;
    if (opts.polygonOffset && mesh.material) {
      mesh.material.polygonOffset = true;
      mesh.material.polygonOffsetFactor = opts.factor ?? -1;
      mesh.material.polygonOffsetUnits = opts.units ?? -1;
    }
    return mesh;
  }

  const INTERIOR = {
    tomato: 0xff8787, egg: 0xfff9db, greenOnion: 0xf1f3f5, rice: 0xffffff,
    ham: 0xffa8a8, tofu: 0xfff9db, potato: 0xfff4e6, carrot: 0xffa94d,
    chicken: 0xffe8cc, beef: 0x862e2e, pork: 0xffc9c9, cucumber: 0xd3f9d8,
    garlic: 0xffffff, onion: 0xfff3bf, mushroom: 0xf3d9fa, eggplant: 0xd0bfff,
    cabbage: 0xd3f9d8, bokchoy: 0xe6fcf5, strawberry: 0xff8787, lemon: 0xfff3bf,
    bread: 0xffe066, pea: 0xb2f2bb, default: 0xfff4e6,
  };

  function bindEnv(material, intensity = 0.42) {
    if (!material || !ENV_MAP) return material;
    material.envMap = ENV_MAP;
    material.envMapIntensity = intensity;
    return material;
  }

  function matPhysical(color, opts = {}) {
    const m = new THREE.MeshPhysicalMaterial({
      color,
      roughness: opts.roughness ?? 0.45,
      metalness: opts.metalness ?? 0.02,
      clearcoat: opts.clearcoat ?? 0,
      clearcoatRoughness: opts.clearcoatRoughness ?? 0.25,
      sheen: opts.sheen ?? 0,
      sheenRoughness: opts.sheenRoughness ?? 0.5,
      sheenColor: opts.sheenColor,
      transmission: opts.transmission ?? 0,
      thickness: opts.thickness ?? 0.4,
      ior: opts.ior ?? 1.45,
      transparent: opts.transparent,
      opacity: opts.opacity,
      bumpMap: opts.bumpMap,
      bumpScale: opts.bumpScale,
      map: opts.map,
      emissive: opts.emissive,
      emissiveIntensity: opts.emissiveIntensity,
    });
    return bindEnv(m, opts.envIntensity ?? 0.38);
  }

  function matCeramic(color = 0xffffff) {
    const speck = getTex("ceramic", (ctx, s) => {
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 220; i++) {
        ctx.fillStyle = `rgba(200,190,180,${Math.random() * 0.1})`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 1.5, 1.5);
      }
    });
    return bindEnv(mat(color, { map: speck, roughness: 0.28, metalness: 0.04, envMapIntensity: 0.55 }), 0.55);
  }

  function matWood(base = 0xc4956a) {
    const grain = getTex("wood", (ctx, s) => {
      const g = ctx.createLinearGradient(0, 0, s, 0);
      g.addColorStop(0, "#8b5e3c");
      g.addColorStop(0.35, "#c4956a");
      g.addColorStop(0.65, "#a0714f");
      g.addColorStop(1, "#7a4f32");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, s, s);
      ctx.strokeStyle = "rgba(60,35,18,.18)";
      ctx.lineWidth = 1;
      for (let y = 0; y < s; y += 2) {
        ctx.beginPath();
        ctx.moveTo(0, y + Math.sin(y * 0.18) * 2.5);
        ctx.lineTo(s, y + Math.sin(y * 0.12 + 0.8) * 2.5);
        ctx.stroke();
      }
      for (let i = 0; i < 40; i++) {
        ctx.fillStyle = `rgba(90,55,30,${Math.random() * 0.12})`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 3, 1);
      }
    });
    const bump = getTex("wood_bump", (ctx, s) => {
      ctx.fillStyle = "#8080ff";
      for (let y = 0; y < s; y += 4) {
        const v = 118 + Math.sin(y * 0.15) * 18;
        ctx.fillStyle = `rgb(${v},${v},255)`;
        ctx.fillRect(0, y, s, 2);
      }
    });
    return bindEnv(mat(base, { map: grain, bumpMap: bump, bumpScale: 0.012, roughness: 0.72, metalness: 0.01 }), 0.22);
  }

  function matOrganic(color, rough = 0.62) {
    const bump = getTex("bump_org", (ctx, s) => {
      for (let i = 0; i < 480; i++) {
        const v = 108 + Math.random() * 55;
        ctx.fillStyle = `rgb(${v},${v},255)`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 2, 2);
      }
    });
    return bindEnv(mat(color, { roughness: rough, metalness: 0.02, bumpMap: bump, bumpScale: 0.022 }), 0.28);
  }

  function matSkin(color, opts = {}) {
    return matPhysical(color, {
      roughness: opts.roughness ?? 0.38,
      clearcoat: 0.32,
      clearcoatRoughness: 0.28,
      sheen: 0.52,
      sheenRoughness: 0.42,
      sheenColor: new THREE.Color(0xffffff),
      transmission: opts.juicy ? 0.14 : 0.06,
      thickness: opts.juicy ? 0.65 : 0.35,
      ior: 1.38,
      envIntensity: 0.48,
    });
  }

  function matMeatReal(color) {
    const hex = new THREE.Color(color).getHexString();
    const map = getTex("meat_" + hex, (ctx, s) => {
      ctx.fillStyle = "#" + hex;
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 18; i++) {
        ctx.strokeStyle = `rgba(255,235,210,${0.15 + Math.random() * 0.25})`;
        ctx.lineWidth = 1 + Math.random() * 3;
        ctx.beginPath();
        const y0 = Math.random() * s;
        ctx.moveTo(0, y0);
        ctx.bezierCurveTo(s * 0.3, y0 + (Math.random() - 0.5) * 30, s * 0.7, y0 + (Math.random() - 0.5) * 30, s, y0 + (Math.random() - 0.5) * 12);
        ctx.stroke();
      }
      for (let i = 0; i < 80; i++) {
        ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.08})`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 1, 1);
      }
    });
    const bump = getTex("meat_bump", (ctx, s) => {
      for (let i = 0; i < 300; i++) {
        const v = 112 + Math.random() * 40;
        ctx.fillStyle = `rgb(${v},${v},255)`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 2, 2);
      }
    });
    return bindEnv(mat(color, { map, bumpMap: bump, bumpScale: 0.016, roughness: 0.58, metalness: 0.03 }), 0.2);
  }

  function matEggShell() {
    const map = getTex("egg_shell", (ctx, s) => {
      ctx.fillStyle = "#fff9db";
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 180; i++) {
        ctx.fillStyle = `rgba(180,170,150,${Math.random() * 0.35})`;
        ctx.beginPath();
        ctx.arc(Math.random() * s, Math.random() * s, Math.random() * 2.5, 0, Math.PI * 2);
        ctx.fill();
      }
    });
    return bindEnv(mat(0xfff9db, { map, roughness: 0.62, metalness: 0.01, bumpScale: 0.008 }), 0.32);
  }

  function matBreadCrust() {
    const map = getTex("bread_crust", (ctx, s) => {
      const g = ctx.createLinearGradient(0, 0, 0, s);
      g.addColorStop(0, "#c92a2a");
      g.addColorStop(0.4, "#e67700");
      g.addColorStop(1, "#fab005");
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 120; i++) {
        ctx.fillStyle = `rgba(90,40,10,${Math.random() * 0.25})`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 2, 2);
      }
    });
    return bindEnv(mat(0xe67700, { map, roughness: 0.78, metalness: 0.01 }), 0.18);
  }

  function matBreadCrumb() {
    const map = getTex("bread_crumb", (ctx, s) => {
      ctx.fillStyle = "#ffe066";
      ctx.fillRect(0, 0, s, s);
      for (let i = 0; i < 200; i++) {
        ctx.fillStyle = `rgba(255,255,255,${Math.random() * 0.35})`;
        ctx.fillRect(Math.random() * s, Math.random() * s, 1.5, 1.5);
      }
    });
    return bindEnv(mat(0xffe066, { map, roughness: 0.68 }), 0.15);
  }

  function matLiquidReal(color) {
    return matPhysical(color, {
      roughness: 0.06,
      metalness: 0,
      transmission: 0.55,
      thickness: 0.35,
      ior: 1.33,
      transparent: true,
      opacity: 0.95,
      envIntensity: 0.65,
    });
  }

  function matOilFilm(color = 0xff922b) {
    return matPhysical(color, {
      roughness: 0.04,
      metalness: 0.08,
      transmission: 0.35,
      thickness: 0.08,
      transparent: true,
      opacity: 0.38,
      ior: 1.47,
      envIntensity: 0.85,
    });
  }

  /** 烹饪锅内汤底 — 不透明，避免透视到黑色锅底 */
  function matBroth(color) {
    return matPhysical(color, {
      roughness: 0.42,
      metalness: 0.02,
      sheen: 0.25,
      sheenColor: new THREE.Color(0xfff3bf),
      envIntensity: 0.4,
    });
  }

  function matBrothSheen(color) {
    return mat(color, {
      roughness: 0.18,
      metalness: 0.06,
      transparent: true,
      opacity: 0.55,
    });
  }

  function seeded(seed) {
    let s = seed % 2147483647;
    if (s <= 0) s += 2147483646;
    return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
  }

  function tubeStrand(g, color, y, seed, opts = {}) {
    const rnd = seeded(seed);
    const pts = [];
    const segs = opts.segs || 14;
    const ox = (opts.offsetX || 0);
    for (let i = 0; i <= segs; i++) {
      const t = i / segs;
      pts.push(new THREE.Vector3(
        ox + Math.sin(t * Math.PI * 2.8 + seed) * (opts.spread || 0.14),
        y + t * (opts.height || 0.1) + Math.sin(t * 6 + seed) * 0.015,
        Math.cos(t * Math.PI * 2.2 + seed * 0.6) * (opts.spread || 0.12) + (rnd() - 0.5) * 0.02
      ));
    }
    const curve = new THREE.CatmullRomCurve3(pts);
    const geo = new THREE.TubeGeometry(curve, 36, opts.radius || 0.011, 12, false);
    const m = new THREE.Mesh(geo, matPhysical(color, { roughness: 0.48, sheen: 0.15, sheenColor: new THREE.Color(0xffffff) }));
    g.add(m);
    return m;
  }

  function addSesame(g, y, n = 12, seed = 1) {
    const rnd = seeded(seed);
    for (let i = 0; i < n; i++) {
      const s = new THREE.Mesh(new THREE.SphereGeometry(0.008, 6, 6), mat(0xfff9db, { roughness: 0.65 }));
      s.scale.set(1.6, 0.55, 1);
      s.position.set((rnd() - 0.5) * 0.5, y + rnd() * 0.04, (rnd() - 0.5) * 0.4);
      s.rotation.set(rnd(), rnd(), rnd());
      g.add(s);
    }
  }

  function addOilSheen(g, y, r = 0.34, color = 0xff922b) {
    const sheen = new THREE.Mesh(
      new THREE.CircleGeometry(r, 40),
      matOilFilm(color)
    );
    sheen.rotation.x = -Math.PI / 2;
    sheen.position.y = y;
    g.add(sheen);
    const spec = new THREE.Mesh(
      new THREE.CircleGeometry(r * 0.35, 24),
      mat(0xffffff, { transparent: true, opacity: 0.12, roughness: 0.05 })
    );
    spec.rotation.x = -Math.PI / 2;
    spec.position.set(-r * 0.2, y + 0.002, r * 0.15);
    g.add(spec);
  }

  function addContactShadow(scene, y = -0.34, rx = 0.52, opacity = 0.26) {
    const sh = new THREE.Mesh(
      new THREE.CircleGeometry(rx, 40),
      new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity })
    );
    sh.rotation.x = -Math.PI / 2;
    sh.position.y = y;
    sh.scale.set(1.15, 1, 0.72);
    scene.add(sh);
    return sh;
  }

  function enableShadows(root, cast = true, receive = true) {
    root.traverse((o) => {
      if (o.isMesh) {
        o.castShadow = cast;
        o.receiveShadow = receive;
      }
    });
  }

  function addGarnishHerb(g, x, y, z) {
    for (let i = -1; i <= 1; i++) {
      const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.018, 0.08, 5), matOrganic(0x40c057, 0.65));
      leaf.position.set(x + i * 0.025, y, z);
      leaf.rotation.z = i * 0.35;
      leaf.rotation.x = -0.6;
      g.add(leaf);
    }
  }

  function matMeat(color) {
    return matMeatReal(color);
  }

  function matGlass(tint = 0xffffff, opacity = 0.35) {
    return bindEnv(new THREE.MeshPhysicalMaterial({
      color: tint,
      roughness: 0.04,
      metalness: 0,
      transmission: 0.88,
      thickness: 0.55,
      transparent: true,
      opacity,
      ior: 1.52,
      envMapIntensity: 0.75,
    }), 0.75);
  }

  function matLiquid(color) {
    return matLiquidReal(color);
  }

  function matMetal(color, rough = 0.22) {
    return bindEnv(mat(color, { roughness: rough, metalness: 0.92 }), 0.85);
  }

  function matYolk() {
    return matPhysical(0xffc107, {
      roughness: 0.28,
      transmission: 0.22,
      thickness: 0.45,
      emissive: 0x331100,
      emissiveIntensity: 0.1,
      envIntensity: 0.35,
    });
  }

  function deformSphere(r, sx, sy, sz) {
    const geo = new THREE.SphereGeometry(r, 40, 32);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
      const n = 0.97 + Math.sin(x * 9 + y * 7) * 0.025 + Math.cos(z * 8) * 0.02;
      pos.setXYZ(i, x * sx * n, y * sy * n, z * sz * n);
    }
    geo.computeVertexNormals();
    return geo;
  }

  function addStem(g, y, scale = 1) {
    const star = new THREE.Group();
    for (let i = 0; i < 5; i++) {
      const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.04 * scale, 0.14 * scale, 4), matOrganic(0x2f9e44, 0.7));
      leaf.position.y = y + 0.06 * scale;
      leaf.rotation.y = (i / 5) * Math.PI * 2;
      leaf.rotation.x = 0.55;
      star.add(leaf);
    }
    g.add(star);
  }

  function addSpecHighlight(g, x, y, z, r = 0.06) {
    const hi = new THREE.Mesh(
      new THREE.SphereGeometry(r, 10, 10),
      mat(0xffffff, { transparent: true, opacity: 0.28, roughness: 0.1 })
    );
    hi.position.set(x, y, z);
    g.add(hi);
  }

  function buildTomatoModel(g) {
    const body = new THREE.Mesh(deformSphere(0.4, 1, 0.9, 1.02), matSkin(0xe03131, { juicy: true }));
    body.position.y = -0.02;
    g.add(body);
    const calyx = new THREE.Group();
    for (let i = 0; i < 6; i++) {
      const petal = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.12, 5), matOrganic(0x2f9e44, 0.68));
      petal.position.y = 0.36;
      petal.rotation.y = (i / 6) * Math.PI * 2;
      petal.rotation.x = 0.75;
      calyx.add(petal);
    }
    g.add(calyx);
    addStem(g, 0.34 * 0.9);
    addSpecHighlight(g, -0.1, 0.12, 0.14, 0.05);
    g.userData.foodColor = 0xe03131;
    return g;
  }

  function buildEggModel(g) {
    const shell = new THREE.Mesh(deformSphere(0.38, 1, 1.15, 1), matEggShell());
    g.add(shell);
    const white = new THREE.Mesh(deformSphere(0.34, 1, 1.12, 1), matPhysical(0xfff9db, { roughness: 0.55, transmission: 0.12, thickness: 0.3 }));
    white.scale.set(0.92, 0.92, 0.92);
    g.add(white);
    const yolk = new THREE.Mesh(new THREE.SphereGeometry(0.18, 24, 20), matYolk());
    yolk.position.set(0.04, -0.02, 0.06);
    yolk.scale.set(1.1, 0.85, 1);
    g.add(yolk);
    addSpecHighlight(g, -0.08, 0.15, 0.1, 0.04);
    g.userData.foodColor = 0xfff9db;
    return g;
  }

  function buildCarrotModel(g) {
    addStem(g, 0.38, 0.85);
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.22, 0.78, 16), matOrganic(0xff922b, 0.55));
    body.position.y = -0.08;
    body.rotation.x = Math.PI;
    g.add(body);
    for (let i = 0; i < 4; i++) {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(0.14 - i * 0.02, 0.008, 6, 20), mat(0xe8590c, { transparent: true, opacity: 0.35 }));
      ring.rotation.x = Math.PI / 2;
      ring.position.y = -0.05 - i * 0.12;
      g.add(ring);
    }
    g.userData.foodColor = 0xff922b;
    return g;
  }

  function buildMeatSlab(g, color, w = 0.9) {
    const slab = new THREE.Mesh(new THREE.BoxGeometry(w, 0.22, 0.48), matMeatReal(color));
    g.add(slab);
    const fat = new THREE.Mesh(new THREE.BoxGeometry(w * 0.22, 0.225, 0.48), matPhysical(0xfff4e6, { roughness: 0.62, sheen: 0.2 }));
    fat.position.x = -w * 0.32;
    g.add(fat);
    for (let i = 0; i < 4; i++) {
      const mar = new THREE.Mesh(new THREE.BoxGeometry(w * 0.55, 0.008, 0.035), mat(0xffffff, { transparent: true, opacity: 0.14 }));
      mar.position.set(0.05, 0.02 + i * 0.035, (i - 1.5) * 0.1);
      g.add(mar);
    }
    g.userData.foodColor = color;
    return g;
  }

  function buildBreadModel(g, d) {
    const w = d.w || 0.9, h = d.h || 0.35, dep = d.d || 0.5;
    const crust = new THREE.Mesh(new THREE.BoxGeometry(w, h, dep), matBreadCrust());
    crust.position.y = -0.02;
    g.add(crust);
    const top = new THREE.Mesh(new THREE.BoxGeometry(w * 0.92, h * 0.35, dep * 0.88), matBreadCrumb());
    top.position.y = h * 0.28;
    g.add(top);
    const split = new THREE.Mesh(new THREE.BoxGeometry(0.012, h * 0.7, dep * 0.75), mat(0xffe066, { transparent: true, opacity: 0.25 }));
    split.position.set(0, h * 0.05, 0);
    g.add(split);
    addSpecHighlight(g, 0, h * 0.35, dep * 0.2, 0.08);
    g.userData.foodColor = 0xe67700;
    return g;
  }

  function buildTofuModel(g) {
    const block = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.42, 0.52), mat(0xfff9db, { roughness: 0.68 }));
    g.add(block);
    ctxLines(g, 0.68, 0.42);
    g.userData.foodColor = 0xfff9db;
    return g;
  }

  function ctxLines(g, w, h) {
    [-0.18, 0, 0.18].forEach((x) => {
      const ln = new THREE.Mesh(new THREE.BoxGeometry(0.012, h, 0.52), mat(0xffe066, { transparent: true, opacity: 0.35 }));
      ln.position.x = x;
      g.add(ln);
    });
  }

  function buildShrimpModel(g) {
    const body = new THREE.Mesh(deformSphere(0.14, 1.6, 0.75, 0.85), matOrganic(0xff8787, 0.45));
    body.rotation.z = Math.PI / 2;
    body.position.x = 0.02;
    g.add(body);
    const tail = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.18, 8), matOrganic(0xff8787, 0.5));
    tail.rotation.z = -Math.PI / 2;
    tail.position.x = -0.28;
    g.add(tail);
    const antenna = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.004, 0.22, 6), mat(0xfa5252));
    antenna.rotation.z = 0.8;
    antenna.position.set(0.2, 0.08, 0.05);
    g.add(antenna);
    g.userData.foodColor = 0xff8787;
    return g;
  }

  function buildStrawberryModel(g) {
    addStem(g, 0.28, 0.7);
    const berry = new THREE.Mesh(deformSphere(0.3, 0.95, 1.1, 0.9), matSkin(0xe03131, { juicy: true }));
    berry.position.y = -0.04;
    g.add(berry);
    const rnd = seeded(17);
    for (let i = 0; i < 28; i++) {
      const seed = new THREE.Mesh(new THREE.SphereGeometry(0.01, 6, 6), mat(0xfff3bf, { roughness: 0.75 }));
      const a = rnd() * Math.PI * 2;
      const lat = (rnd() - 0.5) * 0.8;
      seed.position.set(Math.cos(a) * 0.18, lat * 0.22, Math.sin(a) * 0.16);
      g.add(seed);
    }
    g.userData.foodColor = 0xe03131;
    return g;
  }

  function buildMushroomModel(g, color) {
    const cap = new THREE.Mesh(deformSphere(0.34, 1.05, 0.55, 1.05), matOrganic(color, 0.48));
    cap.position.y = 0.16;
    g.add(cap);
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 0.26, 14), mat(0xfff4e6, { roughness: 0.7 }));
    stem.position.y = -0.02;
    g.add(stem);
    g.userData.foodColor = color;
    return g;
  }

  function buildBottleModel(g, d) {
    const h = d.tall ? 0.72 : 0.62;
    const body = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.19, h, 24), matGlass(d.glass || 0xffffff, 0.42));
    g.add(body);
    const liquid = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.13, h * 0.45, 20), matLiquid(d.color));
    liquid.position.y = -h * 0.12;
    g.add(liquid);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.12, 12), matGlass(0xffffff, 0.5));
    neck.position.y = h / 2 + 0.04;
    g.add(neck);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 0.08, 12), mat(0x868e96, { roughness: 0.55 }));
    cap.position.y = h / 2 + 0.12;
    g.add(cap);
    if (d.label) {
      const label = new THREE.Mesh(new THREE.BoxGeometry(0.22, h * 0.35, 0.01), mat(d.label, { roughness: 0.85 }));
      label.position.z = 0.19;
      g.add(label);
    }
    g.userData.foodColor = d.color;
    return g;
  }

  function buildOnionModel(g) {
    const layers = [0.38, 0.32, 0.26];
    layers.forEach((r, i) => {
      const ring = new THREE.Mesh(
        new THREE.SphereGeometry(r, 32, 24, 0, Math.PI * 2, 0, Math.PI * 0.85),
        matOrganic(i === 0 ? 0xffe8cc : 0xfff3bf, 0.55 + i * 0.05)
      );
      ring.position.y = -0.04 + i * 0.02;
      g.add(ring);
    });
    const root = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.05, 0.08, 10), mat(0xd0bfff));
    root.position.y = -0.36;
    g.add(root);
    g.userData.foodColor = 0xffe8cc;
    return g;
  }

  function buildGreenOnionModel(g) {
    for (let i = -2; i <= 2; i++) {
      const white = i === 0;
      const stalk = new THREE.Mesh(
        new THREE.CylinderGeometry(0.035, 0.045, 0.82, 10),
        matOrganic(white ? 0xffffff : 0x40c057, white ? 0.58 : 0.62)
      );
      stalk.position.set(i * 0.1, 0.02, (i % 2) * 0.02);
      stalk.rotation.z = i * 0.12;
      g.add(stalk);
      if (!white) {
        const tip = new THREE.Mesh(new THREE.ConeGeometry(0.04, 0.12, 6), matOrganic(0x2f9e44, 0.65));
        tip.position.set(i * 0.1, 0.48, (i % 2) * 0.02);
        tip.rotation.z = i * 0.12;
        g.add(tip);
      }
    }
    g.userData.foodColor = 0x40c057;
    return g;
  }

  function buildRiceModel(g) {
    const mound = new THREE.Mesh(
      new THREE.SphereGeometry(0.42, 32, 24, 0, Math.PI * 2, 0, Math.PI / 2),
      mat(0xf8f9fa, { roughness: 0.82 })
    );
    mound.position.y = -0.08;
    g.add(mound);
    const rnd = seeded(42);
    for (let i = 0; i < 28; i++) {
      const grain = new THREE.Mesh(
        new THREE.CylinderGeometry(0.006, 0.008, 0.028, 4),
        mat(i % 3 ? 0xffffff : 0xe9ecef, { roughness: 0.75 })
      );
      grain.position.set((rnd() - 0.5) * 0.55, -0.02 + rnd() * 0.14, (rnd() - 0.5) * 0.45);
      grain.rotation.set(rnd() * 2, rnd() * 2, rnd() * 2);
      g.add(grain);
    }
    g.userData.foodColor = 0xdee2e6;
    return g;
  }

  function buildPotatoModel(g) {
    const body = new THREE.Mesh(deformSphere(0.36, 1.05, 1.18, 0.92), matOrganic(0xb08968, 0.68));
    g.add(body);
    for (let i = 0; i < 5; i++) {
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.018, 6, 6), mat(0x8b6914, { roughness: 0.8 }));
      const a = (i / 5) * Math.PI * 2;
      eye.position.set(Math.cos(a) * 0.22, 0.04 + (i % 2) * 0.08, Math.sin(a) * 0.2);
      g.add(eye);
    }
    g.userData.foodColor = 0xb08968;
    return g;
  }

  function buildCucumberModel(g) {
    const body = new THREE.Mesh(
      new THREE.CylinderGeometry(0.12, 0.14, 0.88, 20),
      matSkin(0x40c057)
    );
    body.position.y = 0.02;
    g.add(body);
    for (let i = 0; i < 8; i++) {
      const bump = new THREE.Mesh(new THREE.SphereGeometry(0.016, 6, 6), matOrganic(0x2f9e44, 0.55));
      bump.position.set(0.13, -0.32 + i * 0.09, 0);
      g.add(bump);
    }
    g.userData.foodColor = 0x40c057;
    return g;
  }

  function buildLemonModel(g) {
    const body = new THREE.Mesh(deformSphere(0.36, 1, 0.88, 1.05), matSkin(0xffe066));
    g.add(body);
    const nub = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.04, 0.06, 8), matOrganic(0x2f9e44, 0.6));
    nub.position.y = 0.34;
    g.add(nub);
    addSpecHighlight(g, -0.12, 0.1, 0.16, 0.05);
    g.userData.foodColor = 0xffe066;
    return g;
  }

  function buildGarlicModel(g) {
    const bulb = new THREE.Mesh(deformSphere(0.32, 1, 0.95, 1), mat(0xfff9db, { roughness: 0.62 }));
    g.add(bulb);
    for (let i = 0; i < 6; i++) {
      const clove = new THREE.Mesh(deformSphere(0.1, 0.85, 1.1, 0.9), mat(0xffffff, { roughness: 0.55 }));
      const a = (i / 6) * Math.PI * 2;
      clove.position.set(Math.cos(a) * 0.2, -0.04 + (i % 2) * 0.06, Math.sin(a) * 0.18);
      g.add(clove);
    }
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.025, 0.14, 6), matOrganic(0xced4da, 0.7));
    stem.position.y = 0.32;
    g.add(stem);
    g.userData.foodColor = 0xf8f9fa;
    return g;
  }

  function buildEggplantModel(g) {
    const body = new THREE.Mesh(deformSphere(0.28, 0.88, 1.42, 0.88), matSkin(0x5f3dc4));
    body.position.y = -0.04;
    g.add(body);
    const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.1, 0.08, 10), matOrganic(0x2f9e44, 0.65));
    cap.position.y = 0.36;
    g.add(cap);
    addSpecHighlight(g, -0.08, 0.18, 0.1, 0.04);
    g.userData.foodColor = 0x5f3dc4;
    return g;
  }

  function buildCabbageModel(g) {
    for (let layer = 0; layer < 4; layer++) {
      const r = 0.38 - layer * 0.06;
      const leaf = new THREE.Mesh(
        new THREE.SphereGeometry(r, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.72),
        matOrganic(layer % 2 ? 0x69db7c : 0x40c057, 0.58 + layer * 0.04)
      );
      leaf.position.y = -0.06 + layer * 0.03;
      g.add(leaf);
    }
    g.userData.foodColor = 0x69db7c;
    return g;
  }

  function buildBokchoyModel(g) {
    for (let i = -1; i <= 1; i++) {
      const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.62, 8), matOrganic(0x40c057, 0.55));
      leaf.position.set(i * 0.14, 0.08, 0);
      leaf.rotation.z = i * 0.22;
      g.add(leaf);
      const vein = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.5, 0.012), mat(0xffffff, { transparent: true, opacity: 0.35 }));
      vein.position.set(i * 0.14, 0.06, 0.02);
      vein.rotation.z = i * 0.22;
      g.add(vein);
    }
    const base = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.18, 0.2), mat(0xffffff, { roughness: 0.72 }));
    base.position.y = -0.24;
    g.add(base);
    g.userData.foodColor = 0x40c057;
    return g;
  }

  function buildNoodleBundleModel(g, color = 0xfab005) {
    for (let i = 0; i < 9; i++) {
      tubeStrand(g, color, -0.12 + (i % 3) * 0.04, i * 17 + 3, {
        spread: 0.11 + (i % 3) * 0.02,
        height: 0.14,
        radius: 0.012,
        offsetX: (i - 4) * 0.035,
      });
    }
    g.userData.foodColor = color;
    return g;
  }

  function buildCheeseModel(g) {
    const wedge = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.32, 3), mat(0xffe066, { roughness: 0.48 }));
    wedge.rotation.y = Math.PI / 6;
    g.add(wedge);
    for (let i = 0; i < 5; i++) {
      const hole = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.34, 10), mat(0xfff3bf, { roughness: 0.55 }));
      hole.position.set(-0.08 + i * 0.08, 0, 0.06 + (i % 2) * 0.06);
      g.add(hole);
    }
    g.userData.foodColor = 0xffe066;
    return g;
  }

  function buildChocolateModel(g) {
    const bar = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.32, 0.48), mat(0x5c4033, { roughness: 0.62 }));
    g.add(bar);
    for (let row = 0; row < 2; row++) {
      for (let col = 0; col < 3; col++) {
        const seg = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.04, 0.2), mat(0x862e2e, { roughness: 0.55 }));
        seg.position.set(-0.22 + col * 0.22, 0.17, -0.12 + row * 0.24);
        g.add(seg);
      }
    }
    g.userData.foodColor = 0x5c4033;
    return g;
  }

  function buildBeetModel(g) {
    addStem(g, 0.3, 0.75);
    const root = new THREE.Mesh(deformSphere(0.34, 1, 0.92, 1), matOrganic(0x862e9c, 0.55));
    root.position.y = -0.06;
    g.add(root);
    const tail = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.04, 0.2, 8), matOrganic(0x7048e8, 0.65));
    tail.position.set(0.08, -0.32, 0.05);
    tail.rotation.x = 0.4;
    g.add(tail);
    g.userData.foodColor = 0x862e9c;
    return g;
  }

  function buildPeaModel(g) {
    const pod = new THREE.Mesh(deformSphere(0.28, 1.45, 0.72, 0.92), matSkin(0x40c057));
    g.add(pod);
    for (let i = -1; i <= 1; i++) {
      const pea = new THREE.Mesh(new THREE.SphereGeometry(0.08, 14, 12), matOrganic(0x2f9e44, 0.52));
      pea.position.set(i * 0.12, 0.02, 0.06);
      g.add(pea);
    }
    g.userData.foodColor = 0x40c057;
    return g;
  }

  function buildNoriModel(g, color = 0x212529) {
    const sheet = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.018, 0.58), mat(color, { roughness: 0.88 }));
    g.add(sheet);
    for (let i = 0; i < 4; i++) {
      const fold = new THREE.Mesh(new THREE.BoxGeometry(0.82, 0.006, 0.012), mat(color, { transparent: true, opacity: 0.6 }));
      fold.position.y = 0.008;
      fold.position.z = -0.22 + i * 0.14;
      g.add(fold);
    }
    g.userData.foodColor = color;
    return g;
  }

  function buildButterModel(g) {
    const block = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.26, 0.42), mat(0xffe066, { roughness: 0.38 }));
    g.add(block);
    const wrap = new THREE.Mesh(new THREE.BoxGeometry(0.64, 0.28, 0.44), mat(0xffffff, { transparent: true, opacity: 0.22, roughness: 0.9 }));
    wrap.position.y = 0.002;
    g.add(wrap);
    addSpecHighlight(g, 0.1, 0.1, 0.12, 0.05);
    g.userData.foodColor = 0xffe066;
    return g;
  }

  function buildJarModel(g, d) {
    const jarH = d.tall ? 0.68 : 0.55;
    const jarR = d.wide ? 0.34 : 0.28;
    const jarM = new THREE.Mesh(new THREE.CylinderGeometry(jarR, jarR + 0.02, jarH, 24), matCeramic(d.color));
    g.add(jarM);
    const lidColor = d.lid || 0xadb5bd;
    const lid = new THREE.Mesh(new THREE.CylinderGeometry(jarR + 0.02, jarR + 0.02, 0.08, 24), mat(lidColor, { roughness: 0.45 }));
    lid.position.y = jarH / 2;
    g.add(lid);
    if (d.band) {
      const band = new THREE.Mesh(new THREE.CylinderGeometry(jarR + 0.01, jarR + 0.01, 0.12, 24), mat(d.band));
      band.position.y = 0.05;
      g.add(band);
    }
    if (d.capColor) {
      const top = new THREE.Mesh(new THREE.SphereGeometry(jarR * 0.55, 14, 14), mat(d.capColor));
      top.position.y = jarH / 2 + 0.02;
      g.add(top);
    }
    g.userData.foodColor = d.color;
    return g;
  }

  const FOOD_REAL = {
    tomato: buildTomatoModel,
    egg: buildEggModel,
    carrot: buildCarrotModel,
    chicken: (g) => buildMeatSlab(g, 0xffa94d, 0.9),
    beef: (g) => buildMeatSlab(g, 0x862e2e, 0.95),
    pork: (g) => buildMeatSlab(g, 0xffa8a8, 0.85),
    ham: (g) => buildMeatSlab(g, 0xff8787, 0.88),
    bread: (g) => buildBreadModel(g, { w: 0.9, h: 0.35, d: 0.5 }),
    tofu: buildTofuModel,
    shrimp: buildShrimpModel,
    strawberry: buildStrawberryModel,
    mushroom: (g) => buildMushroomModel(g, 0x9c36b5),
    onion: buildOnionModel,
    greenOnion: buildGreenOnionModel,
    rice: buildRiceModel,
    potato: buildPotatoModel,
    cucumber: buildCucumberModel,
    lemon: buildLemonModel,
    garlic: buildGarlicModel,
    eggplant: buildEggplantModel,
    cabbage: buildCabbageModel,
    bokchoy: buildBokchoyModel,
    noodle: (g) => buildNoodleBundleModel(g, 0xfab005),
    pasta: (g) => buildNoodleBundleModel(g, 0xfab005),
    cheese: buildCheeseModel,
    chocolate: buildChocolateModel,
    beet: buildBeetModel,
    pea: buildPeaModel,
    nori: (g) => buildNoriModel(g, 0x212529),
    seaweed: (g) => buildNoriModel(g, 0x2b8a3e),
    butter: buildButterModel,
    oil: (g) => buildBottleModel(g, { shape: "bottle", color: 0xffd43b, glass: 0xffe066, tall: true, label: 0x74c0fc }),
    salt: (g) => buildJarModel(g, { color: 0xf8f9fa, band: 0xdee2e6, wide: true }),
    sugar: (g) => buildJarModel(g, { color: 0xffffff, band: 0xfff3bf, lid: 0xfab005 }),
    miso: (g) => buildJarModel(g, { color: 0x5f3dc4, tall: true, capColor: 0x862e9c }),
    curry: (g) => buildJarModel(g, { color: 0xfab005, band: 0xe67700, lid: 0x862e2e }),
    mapo: (g) => buildJarModel(g, { color: 0x862e2e, band: 0xe03131, tall: true }),
    honey: (g) => buildBottleModel(g, { color: 0xffd43b, glass: 0xffe066 }),
    soy: (g) => buildBottleModel(g, { color: 0x862e2e, glass: 0x5c4033, tall: true, label: 0x3d2314 }),
    vinegar: (g) => buildBottleModel(g, { color: 0xffffff, glass: 0xe7f5ff, label: 0x74c0fc }),
    milk: (g) => buildBottleModel(g, { color: 0xffffff, glass: 0xf8f9fa, label: 0xdee2e6 }),
    dashi: (g) => buildBottleModel(g, { color: 0xffd8a8, glass: 0xffe8cc, label: 0xffa94d }),
    cream: (g) => buildBottleModel(g, { color: 0xffe8cc, glass: 0xffffff, label: 0xfab005 }),
    flour: (g) => buildJarModel(g, { color: 0xffffff, wide: true, band: 0xe9ecef }),
    tomatoSauce: (g) => buildBottleModel(g, { color: 0xe03131, glass: 0xffffff, label: 0xe03131 }),
  };

  function addLights(scene, intense = 1) {
    scene.add(new THREE.HemisphereLight(0xfff8ef, 0x8b7355, 0.52 * intense));
    scene.add(new THREE.AmbientLight(0xfff4e6, 0.28 * intense));
    const key = new THREE.DirectionalLight(0xffffff, 1.18 * intense);
    key.position.set(2.8, 4.5, 3.2);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.camera.near = 0.5;
    key.shadow.camera.far = 12;
    key.shadow.camera.left = key.shadow.camera.bottom = -2.5;
    key.shadow.camera.right = key.shadow.camera.top = 2.5;
    key.shadow.bias = -0.0012;
    key.shadow.normalBias = 0.02;
    scene.add(key);
    const fill = new THREE.DirectionalLight(0xffe8cc, 0.52 * intense);
    fill.position.set(-2.4, 2, -2.2);
    scene.add(fill);
    const rim = new THREE.PointLight(0xffd43b, 0.42 * intense, 14);
    rim.position.set(0, 2.4, -2.2);
    scene.add(rim);
    return { key, rim, fill };
  }

  function startLoop() {
    if (rafOn) return;
    rafOn = true;
    let last = performance.now();
    const tick = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      loops.forEach((fn) => fn(dt));
      if (loops.size) requestAnimationFrame(tick);
      else rafOn = false;
    };
    requestAnimationFrame(tick);
  }

  function foodDef(id) {
    const map = {
      tomato: { shape: "sphere", color: 0xe03131, stem: true },
      egg: { shape: "egg", color: 0xffe066 },
      oil: { shape: "bottle", color: 0xffd43b, glass: 0xffe066, tall: true, label: 0x74c0fc },
      salt: { shape: "jar", color: 0xf8f9fa, band: 0xdee2e6, wide: true },
      sugar: { shape: "jar", color: 0xffffff, band: 0xfff3bf, lid: 0xfab005 },
      greenOnion: { shape: "leek", color: 0x40c057 },
      rice: { shape: "mound", color: 0xf8f9fa },
      ham: { shape: "slab", color: 0xff8787 },
      tofu: { shape: "box", color: 0xfff9db, w: 0.7, h: 0.45, d: 0.55 },
      potato: { shape: "potato", color: 0xb08968 },
      carrot: { shape: "cone", color: 0xff922b },
      chicken: { shape: "slab", color: 0xffa94d, w: 0.9 },
      beef: { shape: "slab", color: 0x862e2e, w: 0.95 },
      pork: { shape: "slab", color: 0xe59972, w: 0.85 },
      cucumber: { shape: "cylinder", color: 0x51cf66, h: 0.9, r: 0.14 },
      onion: { shape: "sphere", color: 0xffe8cc },
      lemon: { shape: "sphere", color: 0xffe066 },
      garlic: { shape: "sphere", color: 0xfff, scale: 0.75 },
      mushroom: { shape: "mushroom", color: 0x9c36b5 },
      eggplant: { shape: "eggplant", color: 0x5f3dc4 },
      cabbage: { shape: "sphere", color: 0x69db7c, scale: 0.95 },
      bokchoy: { shape: "bokchoy", color: 0x40c057 },
      butter: { shape: "box", color: 0xffe066, w: 0.65, h: 0.28, d: 0.45 },
      bread: { shape: "box", color: 0xe67700, w: 0.9, h: 0.35, d: 0.5, round: 0.12 },
      noodle: { shape: "noodles", color: 0xfab005 },
      pasta: { shape: "noodles", color: 0xfab005 },
      strawberry: { shape: "berry", color: 0xe03131 },
      shrimp: { shape: "shrimp", color: 0xff8787 },
      cheese: { shape: "wedge", color: 0xffe066 },
      chocolate: { shape: "box", color: 0x5c4033, w: 0.75, h: 0.35, d: 0.5 },
      beet: { shape: "sphere", color: 0x862e9c, stem: true },
      pea: { shape: "pod", color: 0x40c057 },
      nori: { shape: "slab", color: 0x212529, thin: true },
      seaweed: { shape: "slab", color: 0x2b8a3e, thin: true },
      miso: { shape: "jar", color: 0xc92a2a, tall: true, capColor: 0x862e2e },
      curry: { shape: "jar", color: 0xfab005, band: 0xe67700, lid: 0x862e2e },
      mapo: { shape: "jar", color: 0x862e2e, band: 0xe03131, tall: true },
      honey: { shape: "bottle", color: 0xffd43b, glass: 0xffe066 },
      soy: { shape: "bottle", color: 0x862e2e, glass: 0x5c4033, tall: true, label: 0x3d2314 },
      vinegar: { shape: "bottle", color: 0xffffff, glass: 0xe7f5ff, label: 0x74c0fc },
      milk: { shape: "bottle", color: 0xffffff, glass: 0xf8f9fa, label: 0xdee2e6 },
      dashi: { shape: "bottle", color: 0xffd8a8, glass: 0xffe8cc, label: 0xffa94d },
      cream: { shape: "bottle", color: 0xffe8cc, glass: 0xffffff, label: 0xfab005 },
      flour: { shape: "jar", color: 0xffffff, wide: true, band: 0xe9ecef },
      tomatoSauce: { shape: "bottle", color: 0xe03131, glass: 0xffffff, label: 0xe03131 },
    };
    return map[id] || { shape: "sphere", color: CHOP_COLORS.default, scale: 0.8 };
  }

  function buildFood(id) {
    if (FOOD_REAL[id]) {
      const g = new THREE.Group();
      FOOD_REAL[id](g);
      return g;
    }
    const d = foodDef(id);
    const g = new THREE.Group();
    const s = d.scale || 1;
    let mesh;

    switch (d.shape) {
      case "sphere":
        mesh = new THREE.Mesh(deformSphere(0.42 * s, 1, 1, 1), matOrganic(d.color, 0.58));
        if (d.stem) {
          const stem = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.18, 8), mat(0x2f9e44));
          stem.position.y = 0.48 * s;
          g.add(stem);
        }
        break;
      case "egg":
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.4, 32, 24), mat(d.color));
        mesh.scale.set(1, 1.18, 1);
        break;
      case "box":
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(d.w || 0.6, d.h || 0.4, d.d || 0.5),
          mat(d.color)
        );
        break;
      case "slab":
        mesh = new THREE.Mesh(
          new THREE.BoxGeometry(d.w || (d.thin ? 0.85 : 0.85), d.thin ? 0.06 : 0.28, d.thin ? 0.55 : 0.45),
          mat(d.color)
        );
        break;
      case "cylinder":
        mesh = new THREE.Mesh(
          new THREE.CylinderGeometry(d.r || 0.18, d.r || 0.18, d.h || 0.7, 24),
          mat(d.color)
        );
        break;
      case "cone":
        mesh = new THREE.Mesh(new THREE.ConeGeometry(0.28, 0.85, 24), mat(d.color));
        mesh.rotation.x = Math.PI;
        mesh.position.y = -0.1;
        break;
      case "bottle":
        return buildBottleModel(g, d);
      case "jar": {
        const jarH = d.tall ? 0.68 : 0.55;
        const jarR = d.wide ? 0.34 : 0.28;
        const jarM = new THREE.Mesh(new THREE.CylinderGeometry(jarR, jarR + 0.02, jarH, 20), mat(d.color));
        const lidColor = d.lid || 0xadb5bd;
        const lid = new THREE.Mesh(new THREE.CylinderGeometry(jarR + 0.02, jarR + 0.02, 0.08, 20), mat(lidColor));
        lid.position.y = jarH / 2;
        g.add(jarM, lid);
        if (d.band) {
          const band = new THREE.Mesh(new THREE.CylinderGeometry(jarR + 0.01, jarR + 0.01, 0.12, 20), mat(d.band));
          band.position.y = 0.05;
          g.add(band);
        }
        if (d.capColor) {
          const top = new THREE.Mesh(new THREE.SphereGeometry(jarR * 0.55, 12, 12), mat(d.capColor));
          top.position.y = jarH / 2 + 0.02;
          g.add(top);
        }
        mesh = null;
        break;
      }
      case "leek":
        for (let i = -1; i <= 1; i++) {
          const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.85, 8), mat(i === 0 ? 0xffffff : d.color));
          stalk.position.set(i * 0.12, 0.05, 0);
          stalk.rotation.z = i * 0.15;
          g.add(stalk);
        }
        mesh = null;
        break;
      case "mound":
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat(d.color));
        break;
      case "potato":
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.38, 24, 18), mat(d.color));
        mesh.scale.set(1, 1.15, 0.9);
        break;
      case "mushroom": {
        const capM = new THREE.Mesh(new THREE.SphereGeometry(0.35, 24, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat(d.color));
        capM.position.y = 0.18;
        const stemM = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.28, 12), mat(0xffe8cc));
        g.add(capM, stemM);
        mesh = null;
        break;
      }
      case "eggplant":
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 24), mat(d.color));
        mesh.scale.set(0.85, 1.35, 0.85);
        break;
      case "bokchoy": {
        const leaf = new THREE.Mesh(new THREE.ConeGeometry(0.38, 0.65, 8), mat(d.color));
        leaf.position.y = 0.1;
        const base = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.15, 0.18), mat(0xffffff));
        base.position.y = -0.22;
        g.add(leaf, base);
        mesh = null;
        break;
      }
      case "noodles":
        for (let i = 0; i < 6; i++) {
          const torus = new THREE.Mesh(new THREE.TorusGeometry(0.18 + i * 0.03, 0.025, 8, 24), mat(d.color));
          torus.rotation.x = Math.PI / 2;
          torus.position.y = i * 0.04 - 0.08;
          torus.rotation.z = i * 0.4;
          g.add(torus);
        }
        mesh = null;
        break;
      case "berry":
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.32, 24, 18), mat(d.color));
        mesh.scale.set(1, 1.15, 0.95);
        break;
      case "shrimp":
        mesh = new THREE.Mesh(new THREE.TorusKnotGeometry(0.18, 0.06, 64, 12, 2, 3), mat(d.color));
        break;
      case "wedge":
        mesh = new THREE.Mesh(new THREE.ConeGeometry(0.42, 0.35, 3), mat(d.color));
        mesh.rotation.y = Math.PI / 6;
        break;
      case "pod": {
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.28, 20, 16), mat(d.color));
        mesh.scale.set(1.4, 0.75, 0.9);
        break;
      }
      default:
        mesh = new THREE.Mesh(new THREE.SphereGeometry(0.38, 24, 24), mat(d.color));
    }
    if (mesh) {
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      g.add(mesh);
    }
    g.userData.foodColor = d.color;
    return g;
  }

  function buildTool(name) {
    const g = new THREE.Group();
    if (name === "knife") {
      const blade = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.05, 0.12), matMetal(0xe9ecef, 0.12));
      blade.position.set(0.14, 0, 0);
      const edge = new THREE.Mesh(new THREE.BoxGeometry(0.68, 0.012, 0.122), matMetal(0xffffff, 0.08));
      edge.position.set(0.14, -0.028, 0);
      g.add(blade, edge);
      const bolster = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.09, 0.11), matMetal(0xadb5bd, 0.35));
      bolster.position.set(-0.22, 0, 0);
      g.add(bolster);
      const handle = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.09, 0.11), matWood(0x5c4033));
      handle.position.set(-0.38, 0, 0);
      g.add(handle);
      const rivet = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.12, 8), matMetal(0x868e96, 0.3));
      rivet.rotation.z = Math.PI / 2;
      rivet.position.set(-0.32, 0, 0);
      g.add(rivet);
    } else if (name === "cutting-board") {
      const board = new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.11, 1), matWood());
      board.position.y = -0.05;
      g.add(board);
      const groove = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.015, 0.04), mat(0x8b5e3c, { transparent: true, opacity: 0.35 }));
      groove.position.set(0, 0.02, 0.35);
      g.add(groove);
    } else if (name === "wok") {
      const pts = [];
      for (let i = 0; i <= 16; i++) {
        const t = i / 16;
        pts.push(new THREE.Vector2(0.15 + t * 0.55, -0.35 + Math.sin(t * Math.PI) * 0.45));
      }
      const wok = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), matMetal(0x343a40, 0.18));
      wok.rotation.x = Math.PI;
      g.add(wok);
      const inner = new THREE.Mesh(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p.x * 0.88, p.y + 0.02)), 32), matMetal(0x212529, 0.35));
      inner.rotation.x = Math.PI;
      g.add(inner);
    } else if (name === "pot") {
      const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.48, 0.55, 28), matMetal(0x495057, 0.35));
      pot.position.y = 0.05;
      g.add(pot);
      const rim = new THREE.Mesh(new THREE.TorusGeometry(0.52, 0.018, 8, 32), matMetal(0x868e96, 0.25));
      rim.rotation.x = Math.PI / 2;
      rim.position.y = 0.31;
      g.add(rim);
    } else if (name === "frying-pan") {
      const pan = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.55, 0.08, 32), mat(0x495057, { metalness: 0.65 }));
      const handle = new THREE.Mesh(new THREE.BoxGeometry(0.45, 0.06, 0.08), mat(0x868e96));
      handle.position.set(0.75, 0, 0);
      g.add(pan, handle);
    } else if (name === "oven") {
      const body = new THREE.Mesh(new THREE.BoxGeometry(0.9, 0.75, 0.55), mat(0x495057));
      const door = new THREE.Mesh(new THREE.BoxGeometry(0.65, 0.45, 0.04), mat(0x212529, { emissive: 0x331100, emissiveIntensity: 0.15 }));
      door.position.set(0, -0.02, 0.28);
      g.add(body, door);
    } else {
      const plate = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.52, 0.06, 32), matCeramic());
      g.add(plate);
    }
    return g;
  }

  function addPlate(g, y = -0.28) {
    const plate = layerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.64, 0.58, 0.055, 40), matCeramic()), 1);
    plate.position.y = y;
    g.add(plate);
    const well = layerMesh(new THREE.Mesh(new THREE.CylinderGeometry(0.48, 0.5, 0.02, 36), matCeramic(0xf8f9fa)), 2, { polygonOffset: true, factor: -2, units: -2 });
    well.position.y = y + 0.032;
    g.add(well);
    const rim = layerMesh(new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.012, 8, 40), matCeramic(0xffffff)), 3, { depthWrite: false });
    rim.rotation.x = Math.PI / 2;
    rim.position.y = y + 0.042;
    g.add(rim);
    return plate;
  }

  function addBowl(g, liquidColor, y = -0.22) {
    const pts = [];
    for (let i = 0; i <= 16; i++) {
      const t = i / 16;
      pts.push(new THREE.Vector2(0.1 + t * 0.44, -0.2 + t * 0.38 + Math.sin(t * Math.PI) * 0.04));
    }
    const bowl = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), matCeramic(0xf8f9fa));
    bowl.position.y = y;
    g.add(bowl);
    if (liquidColor != null) {
      const liqPts = [];
      for (let i = 0; i <= 10; i++) {
        const t = i / 10;
        liqPts.push(new THREE.Vector2(0.08 + t * 0.34, -0.02 + t * 0.06));
      }
      const liq = new THREE.Mesh(new THREE.LatheGeometry(liqPts, 24), matLiquid(liquidColor));
      liq.position.y = y + 0.08;
      g.add(liq);
      const surface = new THREE.Mesh(new THREE.CircleGeometry(0.36, 28), matLiquid(liquidColor));
      surface.rotation.x = -Math.PI / 2;
      surface.position.y = y + 0.14;
      g.add(surface);
    }
    return bowl;
  }

  function addNoodles(g, color = 0xfab005, y = -0.08) {
    for (let i = 0; i < 11; i++) {
      tubeStrand(g, color, y + (i % 3) * 0.018, i * 13 + 7, {
        spread: 0.09 + (i % 4) * 0.015,
        height: 0.12,
        radius: 0.01 + (i % 2) * 0.002,
        offsetX: (i - 5) * 0.028,
        segs: 12,
      });
    }
    addOilSheen(g, y + 0.06, 0.28, color);
  }

  function addRiceMound(g, y = -0.12) {
    const rice = new THREE.Mesh(
      new THREE.SphereGeometry(0.32, 32, 24, 0, Math.PI * 2, 0, Math.PI / 2),
      mat(0xf8f9fa, { roughness: 0.8 })
    );
    rice.position.y = y;
    g.add(rice);
    const rnd = seeded(88);
    for (let i = 0; i < 22; i++) {
      const grain = new THREE.Mesh(
        new THREE.CylinderGeometry(0.005, 0.007, 0.022, 4),
        mat(i % 2 ? 0xffffff : 0xe9ecef, { roughness: 0.78 })
      );
      grain.position.set((rnd() - 0.5) * 0.38, y + 0.04 + rnd() * 0.1, (rnd() - 0.5) * 0.28);
      grain.rotation.set(rnd(), rnd(), rnd());
      g.add(grain);
    }
    addSesame(g, y + 0.08, 8, 33);
  }

  const DISH_BUILDERS = {
    "d-tomato-egg"(g) {
      addPlate(g);
      addOilSheen(g, -0.08, 0.32, 0xff922b);
      const tom = new THREE.Mesh(deformSphere(0.14, 1, 0.88, 1), matSkin(0xe03131));
      tom.position.set(-0.14, -0.06, 0.05);
      g.add(tom);
      const eggWhite = new THREE.Mesh(deformSphere(0.12, 1.1, 0.75, 1), mat(0xfff9db, { roughness: 0.5 }));
      eggWhite.position.set(0.16, -0.06, -0.04);
      g.add(eggWhite);
      const yolk = new THREE.Mesh(new THREE.SphereGeometry(0.06, 18, 16), matYolk());
      yolk.position.set(0.18, -0.02, -0.02);
      g.add(yolk);
      for (let i = -1; i <= 1; i++) {
        const sc = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.012, 0.14, 8), matOrganic(0x40c057, 0.65));
        sc.position.set(i * 0.06 - 0.02, -0.1, 0.12);
        sc.rotation.x = -0.5;
        sc.rotation.z = i * 0.25;
        g.add(sc);
      }
    },
    "d-fried-rice"(g) {
      addPlate(g);
      addRiceMound(g, -0.1);
      addOilSheen(g, -0.04, 0.36, 0xff922b);
      [[0xffe066, -0.05, 0.1, "box"], [0xff8787, 0.08, -0.06, "slab"], [0x40c057, -0.12, -0.1, "cyl"], [0xe03131, 0.02, 0.14, "sphere"]].forEach(([c, x, z, type]) => {
        let bit;
        if (type === "slab") bit = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.035, 0.06), matOrganic(c, 0.55));
        else if (type === "cyl") bit = new THREE.Mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.08, 8), matOrganic(c, 0.6));
        else if (type === "sphere") bit = new THREE.Mesh(deformSphere(0.035, 1, 0.9, 1), matOrganic(c, 0.52));
        else bit = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.04, 0.06), mat(c));
        bit.position.set(x, -0.02, z);
        g.add(bit);
      });
      addGarnishHerb(g, 0.14, -0.06, -0.12);
    },
    "d-miso"(g) {
      addBowl(g, 0xffd8a8, -0.2);
      const tofu = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.12), mat(0xfff9db));
      tofu.position.set(-0.1, -0.06, 0.06);
      g.add(tofu);
      const nori = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.02, 0.06), mat(0x2b8a3e));
      nori.position.set(0.1, -0.04, -0.05);
      g.add(nori);
    },
    "d-mapo"(g) {
      addPlate(g);
      const sauce = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.055, 36), matLiquid(0x862e2e));
      sauce.position.y = -0.1;
      g.add(sauce);
      addOilSheen(g, -0.07, 0.34, 0xe03131);
      [[-0.12, 0.08], [0.14, -0.06], [0, 0.12]].forEach(([x, z]) => {
        const cube = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.11, 0.13), mat(0xfff9db, { roughness: 0.72 }));
        cube.position.set(x, -0.01, z);
        g.add(cube);
      });
      const chili = new THREE.Mesh(new THREE.ConeGeometry(0.028, 0.07, 8), matOrganic(0xe03131, 0.48));
      chili.position.set(0.02, 0.03, 0.1);
      g.add(chili);
      addGarnishHerb(g, -0.16, -0.05, -0.1);
    },
    "d-ribs"(g) {
      addPlate(g);
      addOilSheen(g, -0.06, 0.38, 0x862e2e);
      [-0.24, 0, 0.24].forEach((x, i) => {
        const ribCurve = new THREE.CatmullRomCurve3([
          new THREE.Vector3(x, -0.02, -0.14),
          new THREE.Vector3(x + 0.02, 0.04, -0.04),
          new THREE.Vector3(x, 0.08, 0.08),
          new THREE.Vector3(x - 0.02, 0.02, 0.14),
        ]);
        const rib = new THREE.Mesh(
          new THREE.TubeGeometry(ribCurve, 24, 0.045 + i * 0.008, 10, false),
          matMeat(0x862e2e)
        );
        g.add(rib);
        const glaze = new THREE.Mesh(
          new THREE.TubeGeometry(ribCurve, 24, 0.048 + i * 0.008, 10, false),
          mat(0xe03131, { transparent: true, opacity: 0.35, roughness: 0.2 })
        );
        g.add(glaze);
        const bone = new THREE.Mesh(new THREE.CylinderGeometry(0.022, 0.028, 0.14, 10), mat(0xfff9db, { roughness: 0.55 }));
        bone.rotation.z = Math.PI / 2;
        bone.position.set(x, 0.1, 0.12);
        g.add(bone);
      });
      addSesame(g, -0.02, 10, 55);
    },
    "d-pancake"(g) {
      for (let i = 0; i < 4; i++) {
        const pan = new THREE.Mesh(
          new THREE.CylinderGeometry(0.38 - i * 0.018, 0.38 - i * 0.018, 0.042, 36),
          matOrganic(0xe67700, 0.62 + i * 0.03)
        );
        pan.position.y = -0.2 + i * 0.045;
        g.add(pan);
        if (i === 3) {
          const syrup = new THREE.Mesh(
            new THREE.SphereGeometry(0.08, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2),
            matLiquid(0xfab005)
          );
          syrup.position.set(0.06, 0.02, 0.04);
          g.add(syrup);
        }
      }
      [[-0.1, 0.08], [0.12, -0.04]].forEach(([x, z], i) => {
        const berryGrp = new THREE.Group();
        berryGrp.position.set(x, 0.06 + i * 0.02, z);
        const berry = new THREE.Mesh(deformSphere(0.065, 1, 1.12, 0.95), matOrganic(0xe03131, 0.5));
        berryGrp.add(berry);
        addStem(berryGrp, 0.06, 0.45);
        g.add(berryGrp);
      });
    },
    "d-curry"(g) {
      addPlate(g, -0.26);
      const ricePts = [];
      for (let i = 0; i <= 8; i++) {
        const t = i / 8;
        ricePts.push(new THREE.Vector2(0.05 + t * 0.18, -0.02 + t * 0.14));
      }
      const rice = new THREE.Mesh(new THREE.LatheGeometry(ricePts, 28), mat(0xffffff, { roughness: 0.78 }));
      rice.position.set(-0.22, -0.1, 0);
      g.add(rice);
      const rnd = seeded(77);
      for (let i = 0; i < 12; i++) {
        const g0 = new THREE.Mesh(new THREE.CylinderGeometry(0.004, 0.006, 0.018, 4), mat(0xf8f9fa));
        g0.position.set(-0.22 + (rnd() - 0.5) * 0.22, -0.02 + rnd() * 0.1, (rnd() - 0.5) * 0.14);
        g0.rotation.set(rnd(), rnd(), rnd());
        g.add(g0);
      }
      const curryPool = new THREE.Mesh(
        new THREE.SphereGeometry(0.28, 28, 20, 0, Math.PI * 2, 0, Math.PI / 2),
        matLiquid(0xfab005)
      );
      curryPool.position.set(0.22, -0.08, 0);
      g.add(curryPool);
      [[0xff922b, 0.28, 0.06], [0x862e2e, 0.18, -0.04], [0x40c057, 0.24, 0.1]].forEach(([c, x, z]) => {
        const chunk = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.08, 0.09), matOrganic(c, 0.58));
        chunk.position.set(x, -0.01, z);
        g.add(chunk);
      });
      addGarnishHerb(g, 0.3, 0.02, -0.08);
    },
    "d-pasta"(g) {
      addPlate(g);
      addNoodles(g, 0xfab005, -0.06);
      const sauce = new THREE.Mesh(deformSphere(0.14, 1.15, 0.55, 1.05), matOrganic(0xe03131, 0.48));
      sauce.position.set(0.08, -0.04, 0.1);
      g.add(sauce);
      addGarnishHerb(g, -0.12, -0.05, 0.08);
      addSesame(g, -0.02, 6, 21);
    },
    "d-sushi"(g) {
      const rice = new THREE.Mesh(new THREE.BoxGeometry(0.72, 0.12, 0.26), mat(0xffffff, { roughness: 0.75 }));
      rice.position.y = -0.1;
      g.add(rice);
      const nori = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.05, 0.28), mat(0x212529, { roughness: 0.85 }));
      nori.position.y = -0.02;
      g.add(nori);
      const shrimp = new THREE.Mesh(deformSphere(0.06, 1.5, 0.7, 0.8), matOrganic(0xff8787, 0.45));
      shrimp.rotation.z = Math.PI / 2;
      shrimp.position.set(-0.18, 0.02, 0);
      g.add(shrimp);
      const avo = new THREE.Mesh(deformSphere(0.06, 1, 0.65, 1.1), matOrganic(0x40c057, 0.55));
      avo.position.set(0.16, 0.02, 0);
      g.add(avo);
      const roe = new THREE.Mesh(new THREE.SphereGeometry(0.015, 6, 6), mat(0xff922b));
      roe.position.set(0, 0.06, 0.1);
      g.add(roe);
    },
    "d-veg"(g) {
      addPlate(g);
      [[0x40c057, -0.12], [0x69db7c, 0], [0x2f9e44, 0.12]].forEach(([c, x], i) => {
        const veg = new THREE.Mesh(new THREE.ConeGeometry(0.08, 0.28, 6), mat(c));
        veg.position.set(x, -0.02, (i - 1) * 0.08);
        g.add(veg);
      });
    },
    "d-noodle"(g) {
      addBowl(g, 0xffd8a8, -0.2);
      addNoodles(g, 0xe67700, -0.04);
      const chicken = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.06, 0.1), mat(0xffa94d));
      chicken.position.set(0.12, -0.02, 0.08);
      g.add(chicken);
    },
    "d-crepe"(g) {
      const crepe = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.04, 32), mat(0xe67700));
      crepe.rotation.x = 0.35;
      crepe.position.y = -0.08;
      g.add(crepe);
      const cream = new THREE.Mesh(new THREE.SphereGeometry(0.12, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffffff));
      cream.position.set(0.1, 0.02, 0.05);
      g.add(cream);
      const berry = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 10), mat(0xe03131));
      berry.position.set(-0.08, 0.04, -0.06);
      g.add(berry);
    },
    "d-borscht"(g) {
      addBowl(g, 0x862e9c, -0.2);
      [[0xff8787, -0.08, 0.1], [0xffffff, 0.1, -0.06], [0xff922b, 0, 0]].forEach(([c, x, z]) => {
        const bit = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.08, 0.08), mat(c));
        bit.position.set(x, -0.02, z);
        g.add(bit);
      });
    },
    "d-tart"(g) {
      const shell = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.32, 0.12, 5), mat(0xe67700));
      shell.position.y = -0.14;
      g.add(shell);
      const custard = new THREE.Mesh(new THREE.SphereGeometry(0.2, 16, 12, 0, Math.PI * 2, 0, Math.PI / 2), mat(0xffe066));
      custard.position.y = -0.06;
      g.add(custard);
      const burn = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.02, 12), mat(0x862e2e));
      burn.position.y = 0.02;
      g.add(burn);
    },
    "d-spring-roll"(g) {
      const rollCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.32, -0.08, 0),
        new THREE.Vector3(-0.1, -0.06, 0.04),
        new THREE.Vector3(0.12, -0.08, -0.02),
        new THREE.Vector3(0.32, -0.06, 0.02),
      ]);
      const wrapper = new THREE.Mesh(
        new THREE.TubeGeometry(rollCurve, 40, 0.11, 16, false),
        matOrganic(0xe67700, 0.68)
      );
      g.add(wrapper);
      const filling = new THREE.Mesh(
        new THREE.TubeGeometry(rollCurve, 40, 0.06, 12, false),
        matOrganic(0x40c057, 0.55)
      );
      g.add(filling);
      [-0.32, 0.32].forEach((x) => {
        const end = new THREE.Mesh(new THREE.CircleGeometry(0.06, 14), matOrganic(0xff922b, 0.52));
        end.rotation.y = x < 0 ? Math.PI / 2 : -Math.PI / 2;
        end.position.set(x, -0.08, 0);
        g.add(end);
      });
      addOilSheen(g, -0.02, 0.18, 0xff922b);
    },
    "d-steam-egg"(g) {
      addBowl(g, null, -0.2);
      const egg = new THREE.Mesh(deformSphere(0.3, 1, 0.55, 1), matPhysical(0xffe066, { roughness: 0.32, transmission: 0.08, thickness: 0.4 }));
      egg.position.y = -0.02;
      g.add(egg);
      addSpecHighlight(g, -0.08, 0.06, 0.1, 0.06);
      for (let i = 0; i < 5; i++) {
        const bubble = new THREE.Mesh(
          new THREE.SphereGeometry(0.012 + i * 0.003, 8, 8),
          matPhysical(0xffffff, { transparent: true, opacity: 0.18 + i * 0.04, transmission: 0.35, roughness: 0.05 })
        );
        bubble.position.set(-0.06 + i * 0.05, 0.03 + i * 0.015, -0.06 + (i % 2) * 0.08);
        g.add(bubble);
      }
    },
    "d-scallion-noodle"(g) {
      addBowl(g, null, -0.18);
      addNoodles(g, 0x495057, -0.06);
      for (let i = -1; i <= 1; i++) {
        const stalk = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.02, 0.22, 6), mat(i === 0 ? 0xffffff : 0x40c057));
        stalk.position.set(i * 0.08, 0.02, 0.12);
        stalk.rotation.x = -0.4;
        g.add(stalk);
      }
    },
    "d-hot-sour"(g) {
      addBowl(g, 0xffd8a8, -0.2);
      const mush = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 10, 0, Math.PI * 2, 0, Math.PI / 2), matOrganic(0x9c36b5, 0.55));
      mush.position.set(-0.1, -0.02, 0.08);
      g.add(mush);
      const tofu = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.08, 0.1), mat(0xfff9db));
      tofu.position.set(0.1, -0.02, -0.06);
      g.add(tofu);
    },
    "d-garlic-bread"(g) {
      const loaf = new THREE.Mesh(new THREE.BoxGeometry(0.75, 0.22, 0.32), matOrganic(0xe67700, 0.68));
      loaf.position.y = -0.1;
      g.add(loaf);
      const crust = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.06, 0.33), mat(0xc92a2a, { roughness: 0.75 }));
      crust.position.y = 0.02;
      g.add(crust);
      [[-0.2, 0.06], [0, 0.06], [0.2, 0.06], [-0.1, -0.02], [0.1, -0.02]].forEach(([x, z]) => {
        const dot = new THREE.Mesh(new THREE.SphereGeometry(0.028, 10, 10), mat(0xfff9db, { roughness: 0.55 }));
        dot.position.set(x, 0.04, z);
        g.add(dot);
      });
      addOilSheen(g, 0.04, 0.32, 0xff922b);
    },
    "d-fish-eggplant"(g) {
      addPlate(g);
      addOilSheen(g, -0.07, 0.36, 0xff922b);
      const eg1 = new THREE.Mesh(deformSphere(0.12, 0.85, 1.32, 0.85), matSkin(0x5f3dc4));
      eg1.position.set(-0.14, -0.04, 0.06);
      g.add(eg1);
      const eg2 = new THREE.Mesh(deformSphere(0.1, 0.85, 1.22, 0.85), matSkin(0x5f3dc4));
      eg2.position.set(0.14, -0.06, -0.04);
      g.add(eg2);
      const fishCurve = new THREE.CatmullRomCurve3([
        new THREE.Vector3(-0.28, -0.02, 0),
        new THREE.Vector3(-0.08, 0.06, 0.04),
        new THREE.Vector3(0.12, 0.04, -0.02),
        new THREE.Vector3(0.28, -0.02, 0.02),
      ]);
      const body = new THREE.Mesh(new THREE.TubeGeometry(fishCurve, 32, 0.055, 12, false), matMeatReal(0xc92a2a));
      g.add(body);
      const belly = new THREE.Mesh(new THREE.TubeGeometry(fishCurve, 32, 0.038, 10, false), matPhysical(0xfff9db, { roughness: 0.55 }));
      belly.position.y = -0.015;
      g.add(belly);
      const tail = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.14, 8), matMeatReal(0xc92a2a));
      tail.rotation.z = Math.PI / 2;
      tail.position.set(-0.34, -0.02, 0);
      g.add(tail);
      const eye = new THREE.Mesh(new THREE.SphereGeometry(0.018, 10, 10), mat(0x212529));
      eye.position.set(0.2, 0.02, 0.04);
      g.add(eye);
      addGarnishHerb(g, -0.18, -0.05, -0.12);
    },
    "d-chocolate-muffin"(g) {
      const base = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.36, 0.22, 32), matOrganic(0x5c4033, 0.72));
      base.position.y = -0.12;
      g.add(base);
      const top = new THREE.Mesh(new THREE.SphereGeometry(0.28, 24, 18, 0, Math.PI * 2, 0, Math.PI / 2), matOrganic(0x862e2e, 0.65));
      top.position.y = 0;
      g.add(top);
      [[-0.08, 0.06], [0.1, 0.04], [0, 0.08]].forEach(([x, z]) => {
        const chip = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.02, 0.05), mat(0xfab005, { roughness: 0.45 }));
        chip.position.set(x, 0.06, z);
        g.add(chip);
      });
      addSpecHighlight(g, -0.06, 0.1, 0.12, 0.04);
    },
    "d-fruit-cup"(g) {
      const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.28, 0.22, 32), matCeramic(0xffffff));
      cup.position.y = -0.14;
      g.add(cup);
      [[0xe03131, -0.1, 0.06, 0.09, true], [0xffe066, 0.08, -0.04, 0.08, false], [0xff8787, 0, 0.1, 0.07, true]].forEach(([c, x, z, r, juicy]) => {
        const fruit = new THREE.Mesh(deformSphere(r, 1, juicy ? 1.08 : 1, 0.95), juicy ? matSkin(c, { juicy: true }) : matSkin(c));
        fruit.position.set(x, 0.02, z);
        g.add(fruit);
      });
    },
  };

  function buildDish(key) {
    const g = new THREE.Group();
    const fn = DISH_BUILDERS[key];
    if (fn) fn(g);
    else {
      addPlate(g);
      const hue = (key.split("").reduce((a, c) => a + c.charCodeAt(0), 0) * 37) % 360;
      const c1 = new THREE.Color().setHSL(hue / 360, 0.65, 0.55);
      const c2 = new THREE.Color().setHSL((hue + 40) / 360, 0.6, 0.5);
      const m1 = new THREE.Mesh(new THREE.SphereGeometry(0.14, 18, 14), mat(c1.getHex()));
      m1.position.set(-0.1, -0.08, 0.05);
      g.add(m1);
      const m2 = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.1, 0.16), mat(c2.getHex()));
      m2.position.set(0.12, -0.06, -0.06);
      g.add(m2);
      applyDishSurface(g, key);
    }
    return g;
  }

  function buildMesh(kind, key) {
    if (kind === "food") return buildFood(key);
    if (kind === "dish") return buildDish(key);
    return buildTool(key);
  }

  function fitCamera(camera, obj, dist = 2.4) {
    const box = new THREE.Box3().setFromObject(obj);
    const size = box.getSize(new THREE.Vector3());
    const max = Math.max(size.x, size.y, size.z, 0.5);
    camera.position.set(max * 0.6, max * 0.55, dist);
    camera.lookAt(0, 0, 0);
  }

  function makeRenderer(canvas, w, h, maxDpr = 2.5) {
    const dpr = Math.min(window.devicePixelRatio || 1, maxDpr);
    const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    renderer.setSize(w, h, false);
    renderer.setPixelRatio(dpr);
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.setClearColor(0x000000, 0);
    if (THREE.SRGBColorSpace) {
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.22;
    }
    initEnvMap(renderer);
    return renderer;
  }

  function createIcon(kind, key, cls = "gfx-wrap") {
    const logical = cls.includes("result-dish") || cls.includes("plate-dish") ? 280
      : cls.includes("chop-piece") ? 80
      : cls.includes("chop-item") || cls.includes("chop-knife") ? 168
      : kind === "dish" ? 192
      : 128;
    const wrap = document.createElement("div");
    wrap.className = cls + " gfx-wrap gfx-3d";
    wrap.setAttribute("role", "img");
    wrap.dataset.gfxKind = kind;
    wrap.dataset.gfxKey = key;

    const canvas = document.createElement("canvas");
    canvas.width = logical;
    canvas.height = logical;
    wrap.appendChild(canvas);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 50);
    const renderer = makeRenderer(canvas, logical, logical, kind === "dish" || cls.includes("result-dish") ? 2.5 : 2);
    addLights(scene);
    const mesh = buildMesh(kind, key);
    enableShadows(mesh);
    scene.add(mesh);
    const shadowY = kind === "dish" ? -0.32 : kind === "tool" ? -0.28 : -0.36;
    addContactShadow(scene, shadowY, kind === "dish" ? 0.58 : 0.48);
    fitCamera(camera, mesh, kind === "tool" ? 2.8 : 2.2);

    let t = (key.split("").reduce((a, c) => a + c.charCodeAt(0), 0) % 628) / 100;
    mesh.rotation.y = t;
    if (kind === "dish") mesh.rotation.x = 0.12;
    else if (kind === "food") mesh.rotation.x = 0.08;
    const loop = (dt) => {
      t += dt;
      mesh.rotation.y += dt * 1.4;
      mesh.position.y = Math.sin(t * 2) * 0.03;
      renderer.render(scene, camera);
    };
    loops.add(loop);
    startLoop();
    loop(0);

    wrap._dispose3d = () => {
      loops.delete(loop);
      renderer.dispose();
      scene.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          if (Array.isArray(o.material)) o.material.forEach((m) => m.dispose());
          else o.material.dispose();
        }
      });
    };
    return wrap;
  }

  function mountChopScene(container, itemId) {
    if (!container) return { setProgress() {}, onChop() {}, dispose() {} };

    let w = Math.max(container.clientWidth || 0, 280);
    let h = Math.max(container.clientHeight || 0, 200);
    const canvas = document.createElement("canvas");
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
    container.innerHTML = "";
    container.appendChild(canvas);

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf5e6d3);
    scene.fog = new THREE.Fog(0xf5e6d3, 6, 14);

    const camera = new THREE.PerspectiveCamera(40, w / h, 0.05, 40);
    const renderer = makeRenderer(canvas, w, h);
    addLights(scene, 1.15);

    const board = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.14, 1.5), matWood());
    board.position.y = -0.07;
    board.receiveShadow = true;
    scene.add(board);

    const food = buildFood(itemId);
    food.position.y = 0.22;
    food.scale.setScalar(0.88);
    enableShadows(food);
    scene.add(food);

    const knife = buildTool("knife");
    knife.position.set(0.95, 0.55, 0.35);
    knife.rotation.z = -0.35;
    knife.rotation.y = -0.5;
    enableShadows(knife);
    scene.add(knife);

    const crumbs = new THREE.Group();
    const cutPieces = new THREE.Group();
    scene.add(crumbs, cutPieces);
    const skinColor = CHOP_COLORS[itemId] || CHOP_COLORS.default;
    const interiorColor = INTERIOR[itemId] || INTERIOR.default;
    const rnd = seeded(itemId.length * 97 + 3);

    let progress = 0;
    let knifeAnim = 0;
    let whiskSpin = 0;
    let chopMode = "slice";

    function fitChopCamera() {
      w = Math.max(container.clientWidth || 0, 280);
      h = Math.max(container.clientHeight || 0, 200);
      if (w < 16 || h < 16) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
      const box = new THREE.Box3().setFromObject(food);
      const center = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3());
      const maxDim = Math.max(size.x, size.y, size.z, 0.55);
      camera.position.set(center.x + maxDim * 0.35, center.y + maxDim * 0.55, maxDim * 2.05);
      camera.lookAt(center.x, center.y, center.z);
    }

    function spawnCrumb(mode) {
      const geo = mode === "dice"
        ? new THREE.BoxGeometry(0.08 + rnd() * 0.06, 0.08, 0.08)
        : new THREE.TetrahedronGeometry(0.06 + rnd() * 0.04);
      const m = new THREE.Mesh(geo, matOrganic(skinColor, 0.58));
      m.position.set((rnd() - 0.5) * 0.5, 0.14, (rnd() - 0.5) * 0.35);
      m.rotation.set(rnd() * 3, rnd() * 3, rnd() * 3);
      m.userData.vy = 0.015 + rnd() * 0.02;
      m.userData.vx = (rnd() - 0.5) * 0.02;
      m.castShadow = true;
      crumbs.add(m);
    }

    function spawnCutPiece(mode) {
      const grp = new THREE.Group();
      const sx = mode === "strip" ? 0.14 : 0.11;
      const sy = mode === "dice" ? 0.11 : 0.07;
      const sz = mode === "strip" ? 0.07 : 0.1;
      const shell = new THREE.Mesh(new THREE.BoxGeometry(sx, sy, sz), matSkin(skinColor));
      const flesh = new THREE.Mesh(
        new THREE.BoxGeometry(sx * 0.82, sy * 0.75, sz * 0.82),
        matPhysical(interiorColor, { roughness: 0.52, transmission: itemId === "tomato" ? 0.12 : 0.04, thickness: 0.25 })
      );
      flesh.position.y = -sy * 0.08;
      grp.add(shell, flesh);
      if (itemId === "egg") {
        const yolk = new THREE.Mesh(new THREE.SphereGeometry(0.025, 10, 8), matYolk());
        yolk.position.set(0, -0.01, 0.02);
        grp.add(yolk);
      }
      grp.position.set((rnd() - 0.5) * 0.45, 0.16 + rnd() * 0.06, (rnd() - 0.5) * 0.3);
      grp.rotation.set(rnd() * 0.8, rnd() * Math.PI * 2, rnd() * 0.8);
      grp.userData.spin = (rnd() - 0.5) * 2;
      cutPieces.add(grp);
    }

    const loop = (dt) => {
      knifeAnim = Math.max(0, knifeAnim - dt * 5);
      knife.position.y = 0.55 - knifeAnim * 0.35;
      knife.rotation.x = knifeAnim * 0.5;

      crumbs.children.forEach((c) => {
        c.position.y = Math.max(0.1, c.position.y - dt * 0.45);
        c.position.x += c.userData.vx;
        c.rotation.x += dt * 2;
        c.rotation.y += dt * 1.5;
      });
      cutPieces.children.forEach((p) => {
        p.rotation.y += dt * (p.userData.spin || 0.5);
      });

      food.rotation.y += dt * (whiskSpin > 0 ? whiskSpin * 4 : 0.12);
      const shrink = chopMode === "whisk" ? progress * 0.25 : progress * 0.38;
      food.scale.setScalar(Math.max(0.58, 0.92 - shrink));
      if (progress > 0.45) food.position.y = 0.2 - (progress - 0.45) * 0.08;

      renderer.render(scene, camera);
    };
    loops.add(loop);
    startLoop();

    requestAnimationFrame(() => fitChopCamera());
    const ro = typeof ResizeObserver !== "undefined"
      ? new ResizeObserver(() => fitChopCamera())
      : null;
    ro?.observe(container);
    window.addEventListener("resize", fitChopCamera);

    function dispose() {
      loops.delete(loop);
      ro?.disconnect();
      window.removeEventListener("resize", fitChopCamera);
      renderer.dispose();
      scene.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          if (Array.isArray(o.material)) o.material.forEach((m) => m.dispose());
          else o.material.dispose();
        }
      });
      container.innerHTML = "";
    }

    return {
      setProgress(p, mode) {
        progress = p;
        chopMode = mode || chopMode;
        whiskSpin = mode === "whisk" ? 1 + p * 2 : 0;
        if (mode === "whisk") food.rotation.z = p * 0.8;
      },
      onChop(mode) {
        knifeAnim = 1;
        chopMode = mode || chopMode;
        spawnCrumb(mode);
        spawnCutPiece(mode);
        if (mode !== "whisk") spawnCrumb(mode);
      },
      dispose,
    };
  }

  function cookChunk(id) {
    const color = CHOP_COLORS[id] || CHOP_COLORS.default;
    const g = new THREE.Group();
    let mesh;
    if (id === "egg" || id === "tomato" || id === "strawberry" || id === "lemon") {
      mesh = new THREE.Mesh(deformSphere(0.05, 1, 0.9, 1), matSkin(color, { juicy: id === "tomato" }));
    } else if (id === "rice" || id === "flour" || id === "noodle" || id === "pasta") {
      mesh = new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.04, 0.07), mat(color, { roughness: 0.75 }));
    } else if (id === "oil" || id === "dashi" || id === "milk" || id === "cream") {
      mesh = new THREE.Mesh(new THREE.SphereGeometry(0.035, 10, 8), matLiquidReal(color));
    } else {
      mesh = new THREE.Mesh(new THREE.BoxGeometry(0.075, 0.05, 0.065), matOrganic(color, 0.58));
    }
    mesh.castShadow = true;
    g.add(mesh);
    g.userData.foodColor = color;
    return g;
  }

  function buildWokMix(ingredientIds, opts = {}) {
    const g = new THREE.Group();
    g.name = "wokContents";
    const ids = ingredientIds?.length ? ingredientIds : ["default"];
    const rnd = seeded(ids.join("").length * 19 + 5);
    const liquidColor = opts.isSimmer ? 0xffd8a8 : 0xff922b;

    const broth = layerMesh(
      new THREE.Mesh(new THREE.CircleGeometry(0.265, 32), matBroth(liquidColor)),
      1, { polygonOffset: true, factor: 1, units: 1 }
    );
    broth.rotation.x = -Math.PI / 2;
    broth.position.y = -0.062;
    broth.name = "wokLiquid";
    g.add(broth);

    const surface = layerMesh(
      new THREE.Mesh(new THREE.CircleGeometry(0.255, 32), matBrothSheen(liquidColor)),
      2, { depthWrite: false, polygonOffset: true, factor: -1, units: -1 }
    );
    surface.rotation.x = -Math.PI / 2;
    surface.position.y = -0.056;
    surface.name = "wokSurface";
    g.add(surface);

    ids.slice(0, 5).forEach((id, i) => {
      const piece = cookChunk(id);
      const a = (i / Math.max(ids.length, 1)) * Math.PI * 2 + rnd() * 0.4;
      const r = 0.068 + (i % 3) * 0.034;
      piece.position.set(
        Math.cos(a) * r,
        -0.028 + (i % 2) * 0.01,
        Math.sin(a) * r
      );
      piece.rotation.set(rnd() * 0.25, rnd() * Math.PI * 2, rnd() * 0.2);
      piece.name = "wokIngredient";
      piece.userData.baseX = piece.position.x;
      piece.userData.baseZ = piece.position.z;
      piece.userData.baseY = piece.position.y;
      piece.userData.spin = (rnd() - 0.5) * 0.8;
      piece.traverse((o) => { if (o.isMesh) o.renderOrder = 3; });
      g.add(piece);
    });

    return g;
  }

  function mountCookScene(container, dishKey, opts = {}) {
    if (!container) return { setHeat() {}, setStirring() {}, setProgress() {}, dispose() {} };

    let w = Math.max(container.clientWidth || 0, 240);
    let h = Math.max(container.clientHeight || 0, 240);
    const canvas = document.createElement("canvas");
    canvas.style.width = "100%";
    canvas.style.height = "100%";
    canvas.style.display = "block";
    container.innerHTML = "";
    container.appendChild(canvas);

    const scene = new THREE.Scene();
    scene.background = null;
    const camera = new THREE.PerspectiveCamera(44, w / h, 0.05, 30);
    camera.position.set(0.1, 1.65, 1.45);
    camera.lookAt(0, -0.12, 0);

    const renderer = makeRenderer(canvas, w, h);
    addLights(scene, 1.05);
    const heatLight = new THREE.PointLight(0xff922b, 0, 8);
    heatLight.position.set(0, 0.35, 0.4);
    scene.add(heatLight);
    const sizzleLight = new THREE.PointLight(0xffe066, 0, 5);
    sizzleLight.position.set(0, 0.1, 0.2);
    scene.add(sizzleLight);
    const wokFill = new THREE.PointLight(0xffeedd, 0.55, 2.5);
    wokFill.position.set(0, 0.2, 0.15);
    scene.add(wokFill);

    let vessel;
    if (opts.isBake) {
      vessel = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.85, 1), matMetal(0x495057, 0.35));
      vessel.position.y = -0.05;
    } else {
      const pts = [];
      for (let i = 0; i <= 20; i++) {
        const t = i / 20;
        pts.push(new THREE.Vector2(0.14 + t * 0.58, -0.4 + Math.sin(t * Math.PI) * 0.48));
      }
      vessel = layerMesh(
        new THREE.Mesh(new THREE.LatheGeometry(pts, 48), matMetal(0x495057, 0.22)),
        0
      );
      vessel.rotation.x = Math.PI;
      vessel.position.y = -0.05;

      const innerPts = pts.map((p) => new THREE.Vector2(p.x * 0.93, p.y + 0.015));
      const inner = layerMesh(
        new THREE.Mesh(new THREE.LatheGeometry(innerPts, 40), mat(0x8b6914, { roughness: 0.88, metalness: 0.04, side: THREE.BackSide })),
        0
      );
      inner.rotation.x = Math.PI;
      inner.position.y = -0.048;
      scene.add(inner);
    }
    vessel.castShadow = true;
    vessel.receiveShadow = true;
    scene.add(vessel);

    let food;
    if (opts.isBake || opts.isRoll) {
      food = buildDish(dishKey);
      food.scale.setScalar(0.65);
      food.position.y = opts.isBake ? 0.0 : -0.02;
    } else {
      food = buildWokMix(opts.ingredients, { isSimmer: opts.isSimmer });
      food.position.y = -0.06;
    }
    enableShadows(food);
    scene.add(food);

    const steamParts = [];
    const bubbleParts = [];
    const steamGeo = new THREE.SphereGeometry(0.045, 10, 10);
    const bubbleGeo = new THREE.SphereGeometry(0.018, 8, 8);

    let heat = 0;
    let inZone = false;
    let cookProgress = 0;
    let stirring = false;
    let t = 0;

    function fitCookCamera() {
      w = Math.max(container.clientWidth || 0, 240);
      h = Math.max(container.clientHeight || 0, 240);
      if (w < 16 || h < 16) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h, false);
    }

    const loop = (dt) => {
      t += dt;
      const stirAngle = stirring ? t * 2.2 : t * 0.08;

      food.traverse((o) => {
        if (o.name === "wokIngredient") {
          o.rotation.y += dt * (o.userData.spin || 0.4) * (stirring ? 2 : 0.6);
          const warm = cookProgress * (inZone ? 1 : 0.35);
          const bx = o.userData.baseX || 0;
          const bz = o.userData.baseZ || 0;
          const orbitR = Math.hypot(bx, bz);
          const orbitA = Math.atan2(bz, bx) + stirAngle * (stirring ? 1.2 : 0.15);
          const clampR = Math.min(orbitR, 0.11);
          o.position.x = Math.cos(orbitA) * clampR;
          o.position.z = Math.sin(orbitA) * clampR;
          o.position.y = (o.userData.baseY || -0.028) + cookProgress * 0.012;
          o.traverse((m) => {
            if (m.isMesh && m.material?.emissive) {
              m.material.emissive.setRGB(warm * 0.45, warm * 0.18, warm * 0.02);
              m.material.emissiveIntensity = warm * 0.55;
            }
          });
        }
        if (o.name === "wokLiquid" && o.material?.color) {
          const base = opts.isSimmer ? 0xffd8a8 : 0xff922b;
          const c = new THREE.Color(base);
          c.lerp(new THREE.Color(0x862e2e), cookProgress * 0.35);
          o.material.color.copy(c);
        }
        if (o.name === "wokSurface") {
          o.material.opacity = 0.45 + cookProgress * 0.15;
        }
      });

      food.position.y = -0.06;
      food.position.x = 0;
      food.position.z = 0;
      food.rotation.y = 0;

      heatLight.intensity = (heat / 100) * 2.2;
      heatLight.color.setHSL(0.07 - heat / 500, 1, 0.48 + cookProgress * 0.08);
      sizzleLight.intensity = inZone && stirring ? 0.8 + cookProgress * 0.4 : inZone ? 0.25 : 0;

      const steamRate = inZone ? heat / 500 : heat / 1200;
      if (heat > 12 && Math.random() < steamRate + dt * 0.5) {
        const s = new THREE.Mesh(steamGeo, matPhysical(0xffffff, {
          transparent: true, opacity: 0.32, transmission: 0.5, roughness: 0.06, thickness: 0.12,
        }));
        s.position.set(
          food.position.x + (Math.random() - 0.5) * 0.28,
          food.position.y - 0.04 + Math.random() * 0.06,
          food.position.z + (Math.random() - 0.5) * 0.22
        );
        s.userData.life = 1;
        scene.add(s);
        steamParts.push(s);
      }
      if (inZone && heat >= (opts.targetLow ?? 35) && Math.random() < 0.08 + cookProgress * 0.06) {
        const b = new THREE.Mesh(bubbleGeo, matPhysical(0xffffff, { transparent: true, opacity: 0.45, roughness: 0.05 }));
        b.position.set(
          food.position.x + (Math.random() - 0.5) * 0.22,
          food.position.y - 0.05,
          food.position.z + (Math.random() - 0.5) * 0.18
        );
        b.userData.life = 0.6 + Math.random() * 0.4;
        b.userData.vy = 0.12 + Math.random() * 0.08;
        scene.add(b);
        bubbleParts.push(b);
      }

      for (let i = steamParts.length - 1; i >= 0; i--) {
        const s = steamParts[i];
        s.userData.life -= dt * 0.65;
        s.position.y += dt * 0.5;
        s.scale.setScalar(1 + (1 - s.userData.life) * 2.2);
        if (s.material.opacity != null) s.material.opacity = s.userData.life * 0.32;
        if (s.userData.life <= 0) {
          scene.remove(s);
          s.geometry.dispose();
          s.material.dispose();
          steamParts.splice(i, 1);
        }
      }
      for (let i = bubbleParts.length - 1; i >= 0; i--) {
        const b = bubbleParts[i];
        b.userData.life -= dt * 1.2;
        b.position.y += dt * b.userData.vy;
        b.scale.setScalar(1 + (0.6 - b.userData.life) * 0.8);
        if (b.userData.life <= 0) {
          scene.remove(b);
          b.geometry.dispose();
          b.material.dispose();
          bubbleParts.splice(i, 1);
        }
      }

      renderer.render(scene, camera);
    };
    loops.add(loop);
    startLoop();

    requestAnimationFrame(() => fitCookCamera());
    const ro = typeof ResizeObserver !== "undefined" ? new ResizeObserver(() => fitCookCamera()) : null;
    ro?.observe(container);
    window.addEventListener("resize", fitCookCamera);

    function dispose() {
      loops.delete(loop);
      ro?.disconnect();
      window.removeEventListener("resize", fitCookCamera);
      steamParts.forEach((s) => { s.geometry.dispose(); s.material.dispose(); });
      bubbleParts.forEach((b) => { b.geometry.dispose(); b.material.dispose(); });
      renderer.dispose();
      scene.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        if (o.material) {
          if (Array.isArray(o.material)) o.material.forEach((m) => m.dispose());
          else o.material.dispose();
        }
      });
      container.innerHTML = "";
    }

    return {
      setHeat(v, zone) {
        heat = v;
        inZone = !!zone;
      },
      setStirring(v) { stirring = v; },
      setProgress(p, zone) {
        cookProgress = p;
        inZone = !!zone;
      },
      dispose,
    };
  }

  function disposeAll() {
    document.querySelectorAll(".gfx-3d").forEach((el) => el._dispose3d?.());
    loops.clear();
    rafOn = false;
  }

  function chopColor(id) {
    const c = CHOP_COLORS[id] || CHOP_COLORS.default;
    return "#" + c.toString(16).padStart(6, "0");
  }

  return {
    ready: true,
    createIcon,
    mountChopScene,
    mountCookScene,
    disposeAll,
    chopColor,
  };
})();
