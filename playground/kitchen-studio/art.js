/* 婵咪媛咪工作室 · 厨房篇 — Canvas + SVG 精细绘制 */
window.KitchenArt = (() => {
  const S = 128;

  function cx(ctx) {
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
  }

  function gloss(ctx, x, y, w, h, a = 0.45) {
    const g = ctx.createRadialGradient(x, y, 0, x, y, Math.max(w, h));
    g.addColorStop(0, `rgba(255,255,255,${a})`);
    g.addColorStop(1, "rgba(255,255,255,0)");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(x, y, w, h, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  function shadow(ctx, fn) {
    ctx.save();
    ctx.shadowColor = "rgba(60,40,20,.22)";
    ctx.shadowBlur = 8;
    ctx.shadowOffsetY = 4;
    fn();
    ctx.restore();
  }

  function roundRect(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function sphere(ctx, x, y, r, hi, mid, lo, edge) {
    const g = ctx.createRadialGradient(x - r * 0.28, y - r * 0.32, r * 0.08, x, y, r);
    g.addColorStop(0, hi);
    g.addColorStop(0.55, mid);
    g.addColorStop(1, lo);
    shadow(ctx, () => {
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fill();
    });
    ctx.strokeStyle = edge || lo;
    ctx.lineWidth = 2;
    ctx.stroke();
    gloss(ctx, x - r * 0.32, y - r * 0.38, r * 0.42, r * 0.28, 0.5);
  }

  function bottle(ctx, x, y, w, h, liquid, glass, cap) {
    cx(ctx);
    shadow(ctx, () => {
      roundRect(ctx, x, y + 8, w, h - 8, 6);
      ctx.fillStyle = glass;
      ctx.fill();
    });
    roundRect(ctx, x + 4, y + 16, w - 8, h * 0.42, 4);
    ctx.fillStyle = liquid;
    ctx.fill();
    roundRect(ctx, x + w * 0.28, y, w * 0.44, 12, 3);
    ctx.fillStyle = cap;
    ctx.fill();
    ctx.strokeStyle = "rgba(0,0,0,.12)";
    ctx.lineWidth = 1.5;
    roundRect(ctx, x, y + 8, w, h - 8, 6);
    ctx.stroke();
    gloss(ctx, x + w * 0.25, y + 22, w * 0.22, h * 0.18, 0.35);
  }

  function jar(ctx, x, y, w, h, body, label, text) {
    cx(ctx);
    shadow(ctx, () => {
      roundRect(ctx, x, y, w, h, 8);
      ctx.fillStyle = body;
      ctx.fill();
    });
    ctx.strokeStyle = "rgba(0,0,0,.1)";
    ctx.lineWidth = 2;
    roundRect(ctx, x, y, w, h, 8);
    ctx.stroke();
    ctx.fillStyle = label;
    ctx.beginPath();
    ctx.arc(x + w / 2, y + h * 0.55, w * 0.22, 0, Math.PI * 2);
    ctx.fill();
    if (text) {
      ctx.fillStyle = "#666";
      ctx.font = "bold 14px sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(text, x + w / 2, y + h * 0.55);
    }
    gloss(ctx, x + w * 0.28, y + h * 0.2, w * 0.2, h * 0.12, 0.4);
  }

  function drawPlate(ctx, x, y, rx, ry) {
    const g = ctx.createRadialGradient(x, y - ry * 0.2, 0, x, y, rx);
    g.addColorStop(0, "#fff");
    g.addColorStop(0.7, "#f1f3f5");
    g.addColorStop(1, "#dee2e6");
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#ced4da";
    ctx.lineWidth = 2.5;
    ctx.stroke();
    ctx.fillStyle = "rgba(255,255,255,.6)";
    ctx.beginPath();
    ctx.ellipse(x, y - ry * 0.15, rx * 0.72, ry * 0.55, 0, 0, Math.PI * 2);
    ctx.fill();
  }

  const CHOP_COLORS = {
    tomato: "#e03131", egg: "#fab005", greenOnion: "#40c057", rice: "#dee2e6",
    ham: "#ff8787", tofu: "#ffe066", potato: "#9775fa", carrot: "#ff922b",
    chicken: "#ffa94d", beef: "#862e2e", pork: "#ffa8a8", cucumber: "#40c057",
    garlic: "#f8f9fa", onion: "#fab005", mushroom: "#9c36b5", eggplant: "#5f3dc4",
    cabbage: "#69db7c", bokchoy: "#40c057", strawberry: "#e03131", lemon: "#fab005",
    bread: "#e67700", pea: "#2f9e44", default: "#c4956a",
  };

  const food = {
    tomato(ctx) {
      cx(ctx);
      ctx.fillStyle = "#2f9e44";
      ctx.beginPath();
      ctx.moveTo(58, 28);
      ctx.quadraticCurveTo(64, 14, 70, 28);
      ctx.quadraticCurveTo(64, 22, 58, 28);
      ctx.fill();
      sphere(ctx, 64, 62, 30, "#ff6b6b", "#e03131", "#c92a2a", "#a61e1e");
      ctx.strokeStyle = "rgba(255,255,255,.25)";
      ctx.lineWidth = 1.2;
      for (let i = 0; i < 5; i++) {
        const a = (i / 5) * Math.PI * 2 - Math.PI / 2;
        ctx.beginPath();
        ctx.moveTo(64, 62);
        ctx.lineTo(64 + Math.cos(a) * 28, 62 + Math.sin(a) * 28);
        ctx.stroke();
      }
    },
    egg(ctx) {
      cx(ctx);
      const g = ctx.createRadialGradient(52, 48, 4, 64, 58, 38);
      g.addColorStop(0, "#fff9db");
      g.addColorStop(0.5, "#ffe066");
      g.addColorStop(1, "#fab005");
      shadow(ctx, () => {
        ctx.fillStyle = g;
        ctx.beginPath();
        ctx.ellipse(64, 58, 28, 34, 0, 0, Math.PI * 2);
        ctx.fill();
      });
      ctx.strokeStyle = "#f08c00";
      ctx.lineWidth = 2;
      ctx.stroke();
      gloss(ctx, 54, 44, 18, 14, 0.55);
    },
    oil(ctx) { bottle(ctx, 46, 18, 36, 78, "#ffd43b", "rgba(116,192,252,.35)", "#868e96"); },
    salt(ctx) { jar(ctx, 38, 32, 52, 64, "#f8f9fa", "#dee2e6", "盐"); },
    sugar(ctx) { jar(ctx, 38, 32, 52, 64, "#fff", "#fff3bf", "糖"); },
    greenOnion(ctx) {
      cx(ctx);
      for (let i = -1; i <= 1; i++) {
        const g = ctx.createLinearGradient(64 + i * 10, 20, 64 + i * 10, 100);
        g.addColorStop(0, "#69db7c");
        g.addColorStop(0.35, "#40c057");
        g.addColorStop(1, "#fff");
        ctx.fillStyle = g;
        ctx.save();
        ctx.translate(64, 60);
        ctx.rotate(i * 0.18);
        roundRect(ctx, -5, -42, 10, 84, 5);
        ctx.fill();
        ctx.restore();
      }
    },
    rice(ctx) {
      drawPlate(ctx, 64, 72, 38, 18);
      for (let i = 0; i < 28; i++) {
        const px = 34 + (i * 17) % 60;
        const py = 52 + (i * 13) % 28;
        ctx.fillStyle = i % 3 ? "#f8f9fa" : "#fff";
        ctx.beginPath();
        ctx.ellipse(px, py, 4 + (i % 2), 2.5, (i % 5) * 0.3, 0, Math.PI * 2);
        ctx.fill();
      }
    },
    ham(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(24, 48, 104, 48);
      g.addColorStop(0, "#ffc9c9");
      g.addColorStop(0.15, "#fff");
      g.addColorStop(0.3, "#ffa8a8");
      g.addColorStop(1, "#ff8787");
      shadow(ctx, () => { roundRect(ctx, 22, 48, 84, 32, 10); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#fa5252";
      ctx.lineWidth = 2;
      ctx.stroke();
      for (let i = 0; i < 4; i++) {
        ctx.fillStyle = "rgba(255,255,255,.35)";
        ctx.beginPath();
        ctx.ellipse(38 + i * 16, 64, 5, 3, 0, 0, Math.PI * 2);
        ctx.fill();
      }
    },
    tofu(ctx) {
      cx(ctx);
      shadow(ctx, () => { roundRect(ctx, 30, 36, 68, 52, 8); ctx.fillStyle = "#fff9db"; ctx.fill(); });
      ctx.strokeStyle = "#ffe066";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.strokeStyle = "rgba(255,224,102,.45)";
      [46, 64, 82].forEach((x) => { ctx.beginPath(); ctx.moveTo(x, 36); ctx.lineTo(x, 88); ctx.stroke(); });
      gloss(ctx, 44, 44, 20, 12, 0.35);
    },
    miso(ctx) {
      jar(ctx, 36, 28, 56, 56, "#5f3dc4", "#862e9c", "");
      ctx.fillStyle = "#862e9c";
      ctx.beginPath();
      ctx.ellipse(64, 72, 24, 16, 0, 0, Math.PI * 2);
      ctx.fill();
    },
    seaweed(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(20, 40, 108, 40);
      g.addColorStop(0, "#1b6b3a");
      g.addColorStop(0.5, "#2b8a3e");
      g.addColorStop(1, "#1b6b3a");
      roundRect(ctx, 18, 40, 92, 48, 4);
      ctx.fillStyle = g;
      ctx.fill();
      ctx.strokeStyle = "#094d2e";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.strokeStyle = "rgba(105,219,124,.45)";
      for (let y = 48; y < 82; y += 8) {
        ctx.beginPath(); ctx.moveTo(22, y); ctx.lineTo(106, y); ctx.stroke();
      }
    },
    dashi(ctx) { bottle(ctx, 44, 20, 40, 76, "#ffd8a8", "rgba(255,232,204,.9)", "#ffa94d"); },
    flour(ctx) { jar(ctx, 34, 38, 60, 58, "#fff", "#f8f9fa", ""); ctx.fillStyle = "#f1f3f5"; ctx.beginPath(); ctx.moveTo(38, 58); ctx.quadraticCurveTo(64, 44, 90, 58); ctx.fill(); },
    milk(ctx) { bottle(ctx, 46, 22, 36, 74, "rgba(116,192,252,.35)", "#fff", "#868e96"); },
    strawberry(ctx) {
      cx(ctx);
      ctx.fillStyle = "#2f9e44";
      ctx.beginPath();
      ctx.moveTo(52, 34);
      ctx.quadraticCurveTo(64, 18, 76, 34);
      ctx.fill();
      const g = ctx.createRadialGradient(58, 50, 4, 64, 58, 34);
      g.addColorStop(0, "#ff8787");
      g.addColorStop(1, "#c92a2a");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 96);
      ctx.bezierCurveTo(28, 72, 32, 38, 64, 42);
      ctx.bezierCurveTo(96, 38, 100, 72, 64, 96);
      ctx.fill();
      [[52, 54], [72, 50], [64, 66]].forEach(([x, y]) => {
        ctx.fillStyle = "rgba(255,255,255,.35)";
        ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();
      });
    },
    butter(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(30, 48, 98, 48);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#fab005");
      shadow(ctx, () => { roundRect(ctx, 28, 48, 72, 36, 8); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#f08c00";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.strokeStyle = "rgba(240,140,0,.35)";
      ctx.beginPath(); ctx.moveTo(28, 66); ctx.lineTo(100, 66); ctx.stroke();
    },
    potato(ctx) {
      cx(ctx);
      const g = ctx.createRadialGradient(52, 48, 4, 64, 58, 32);
      g.addColorStop(0, "#e5dbff");
      g.addColorStop(1, "#9775fa");
      shadow(ctx, () => { ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(64, 58, 26, 32, 0, 0, Math.PI * 2); ctx.fill(); });
      ctx.strokeStyle = "#7950f2";
      ctx.lineWidth = 2;
      ctx.stroke();
      [[54, 50], [72, 56], [58, 68]].forEach(([x, y]) => {
        ctx.fillStyle = "rgba(121,80,242,.25)";
        ctx.beginPath(); ctx.ellipse(x, y, 4, 2.5, 0, 0, Math.PI * 2); ctx.fill();
      });
    },
    carrot(ctx) {
      cx(ctx);
      ctx.fillStyle = "#40c057";
      ctx.beginPath();
      ctx.moveTo(58, 26);
      ctx.quadraticCurveTo(64, 12, 70, 26);
      ctx.fill();
      const g = ctx.createLinearGradient(64, 28, 64, 98);
      g.addColorStop(0, "#ffc078");
      g.addColorStop(1, "#e8590c");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 98);
      ctx.lineTo(46, 32);
      ctx.quadraticCurveTo(64, 24, 82, 32);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#d9480f";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      gloss(ctx, 58, 38, 10, 18, 0.3);
    },
    curry(ctx) { jar(ctx, 38, 34, 52, 58, "#fab005", "#e67700", ""); ctx.fillStyle = "#862e9c"; [[48, 52], [72, 52]].forEach(([x, y]) => { roundRect(ctx, x, y, 14, 14, 3); ctx.fill(); }); },
    honey(ctx) {
      cx(ctx);
      ctx.fillStyle = "#868e96";
      roundRect(ctx, 52, 16, 24, 14, 4);
      ctx.fill();
      const g = ctx.createLinearGradient(64, 24, 64, 96);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#fab005");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(40, 28);
      ctx.lineTo(88, 28);
      ctx.lineTo(96, 96);
      ctx.lineTo(32, 96);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#f08c00";
      ctx.lineWidth = 2;
      ctx.stroke();
    },
    lemon(ctx) {
      sphere(ctx, 64, 58, 28, "#fff3bf", "#ffe066", "#fab005", "#f08c00");
      ctx.strokeStyle = "rgba(255,255,255,.35)";
      ctx.lineWidth = 1;
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(64, 58);
        ctx.lineTo(64 + Math.cos(a) * 26, 58 + Math.sin(a) * 26);
        ctx.stroke();
      }
    },
    chicken(ctx) {
      cx(ctx);
      const g = ctx.createRadialGradient(52, 50, 4, 64, 58, 32);
      g.addColorStop(0, "#fff4e6");
      g.addColorStop(1, "#ffa94d");
      shadow(ctx, () => { ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(64, 58, 34, 24, 0, 0, Math.PI * 2); ctx.fill(); });
      ctx.strokeStyle = "#fd7e14";
      ctx.lineWidth = 2;
      ctx.stroke();
      gloss(ctx, 52, 48, 16, 10, 0.4);
    },
    noodle(ctx) {
      drawPlate(ctx, 64, 78, 36, 14);
      ctx.strokeStyle = "#fab005";
      ctx.lineWidth = 3.5;
      cx(ctx);
      for (let i = 0; i < 5; i++) {
        ctx.beginPath();
        ctx.moveTo(28 + i * 2, 48 + i * 4);
        ctx.bezierCurveTo(48, 36 + i * 3, 80, 52 + i * 2, 100, 44 + i * 4);
        ctx.stroke();
      }
    },
    soy(ctx) { bottle(ctx, 46, 18, 36, 78, "rgba(134,46,46,.75)", "#5c4033", "#3d2314"); },
    pork(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(20, 56, 108, 56);
      g.addColorStop(0, "#ffc9c9");
      g.addColorStop(0.5, "#ffa8a8");
      g.addColorStop(1, "#ff8787");
      shadow(ctx, () => { roundRect(ctx, 18, 52, 92, 28, 8); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#fa5252";
      ctx.lineWidth = 2;
      ctx.stroke();
      for (let i = 0; i < 5; i++) {
        ctx.strokeStyle = "rgba(255,255,255,.25)";
        ctx.beginPath();
        ctx.moveTo(26 + i * 16, 52);
        ctx.lineTo(26 + i * 16, 80);
        ctx.stroke();
      }
    },
    vinegar(ctx) { bottle(ctx, 46, 18, 36, 78, "rgba(255,255,255,.85)", "rgba(116,192,252,.25)", "#74c0fc"); },
    pasta(ctx) {
      drawPlate(ctx, 64, 78, 34, 12);
      ctx.strokeStyle = "#fab005";
      ctx.lineWidth = 4;
      cx(ctx);
      [[32, 50], [36, 58]].forEach(([x, y], i) => {
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.bezierCurveTo(64, 28 + i * 6, 96, 48 + i * 4, 98, y + 4);
        ctx.stroke();
      });
    },
    tomatoSauce(ctx) { bottle(ctx, 46, 20, 36, 72, "#e03131", "#fff", "#adb5bd"); },
    cheese(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 28, 64, 96);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#fab005");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(28, 96);
      ctx.lineTo(64, 28);
      ctx.lineTo(100, 96);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#f08c00";
      ctx.lineWidth = 2;
      ctx.stroke();
      [[48, 68], [64, 62], [78, 72]].forEach(([x, y]) => {
        ctx.fillStyle = "rgba(240,140,0,.35)";
        ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.fill();
      });
    },
    shrimp(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(36, 48, 92, 72);
      g.addColorStop(0, "#ffc9c9");
      g.addColorStop(1, "#fa5252");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(28, 68);
      ctx.quadraticCurveTo(64, 28, 100, 68);
      ctx.quadraticCurveTo(64, 82, 28, 68);
      ctx.fill();
      ctx.strokeStyle = "#e03131";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.strokeStyle = "#c92a2a";
      ctx.lineWidth = 2.5;
      ctx.beginPath(); ctx.moveTo(88, 44); ctx.lineTo(108, 28); ctx.stroke();
    },
    nori(ctx) {
      cx(ctx);
      roundRect(ctx, 20, 32, 88, 56, 4);
      ctx.fillStyle = "#212529";
      ctx.fill();
      roundRect(ctx, 26, 38, 76, 44, 3);
      ctx.fillStyle = "rgba(43,138,62,.35)";
      ctx.fill();
      ctx.strokeStyle = "#343a40";
      ctx.lineWidth = 2;
      ctx.stroke();
    },
    cucumber(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 16, 64, 108);
      g.addColorStop(0, "#69db7c");
      g.addColorStop(0.5, "#40c057");
      g.addColorStop(1, "#2f9e44");
      shadow(ctx, () => { roundRect(ctx, 52, 14, 24, 92, 12); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#2b8a3e";
      ctx.lineWidth = 2;
      ctx.stroke();
      gloss(ctx, 58, 28, 6, 20, 0.35);
    },
    bokchoy(ctx) {
      cx(ctx);
      ctx.fillStyle = "#fff";
      roundRect(ctx, 56, 78, 16, 18, 4);
      ctx.fill();
      const g = ctx.createLinearGradient(64, 24, 64, 78);
      g.addColorStop(0, "#69db7c");
      g.addColorStop(1, "#40c057");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.moveTo(64, 78);
      ctx.lineTo(36, 38);
      ctx.quadraticCurveTo(64, 22, 92, 38);
      ctx.closePath();
      ctx.fill();
      ctx.strokeStyle = "#2f9e44";
      ctx.lineWidth = 1.5;
      ctx.stroke();
    },
    garlic(ctx) {
      cx(ctx);
      sphere(ctx, 64, 62, 22, "#fff", "#f8f9fa", "#dee2e6", "#ced4da");
      ctx.fillStyle = "#f1f3f5";
      ctx.beginPath();
      ctx.moveTo(54, 36);
      ctx.quadraticCurveTo(64, 22, 74, 36);
      ctx.fill();
    },
    beef(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(16, 58, 112, 58);
      g.addColorStop(0, "#5c1111");
      g.addColorStop(0.5, "#862e2e");
      g.addColorStop(1, "#5c1111");
      shadow(ctx, () => { roundRect(ctx, 14, 52, 100, 26, 8); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#3d0a0a";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fillStyle = "rgba(255,255,255,.12)";
      roundRect(ctx, 14, 52, 18, 26, 4);
      ctx.fill();
    },
    cream(ctx) { bottle(ctx, 44, 20, 40, 76, "#ffe8cc", "#fff", "#dee2e6"); },
    beet(ctx) {
      sphere(ctx, 64, 62, 24, "#da77f2", "#862e9c", "#5f3dc4", "#4c2a85");
      ctx.fillStyle = "#40c057";
      ctx.beginPath();
      ctx.moveTo(56, 34);
      ctx.quadraticCurveTo(64, 18, 72, 34);
      ctx.fill();
    },
    cabbage(ctx) {
      cx(ctx);
      sphere(ctx, 64, 58, 30, "#b2f2bb", "#69db7c", "#40c057", "#2f9e44");
      ctx.strokeStyle = "rgba(255,255,255,.3)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(64, 28);
      ctx.quadraticCurveTo(48, 58, 64, 88);
      ctx.quadraticCurveTo(80, 58, 64, 28);
      ctx.stroke();
    },
    mapo(ctx) { jar(ctx, 38, 34, 52, 58, "#862e2e", "#5c1111", ""); ctx.fillStyle = "#e03131"; ctx.beginPath(); ctx.arc(64, 58, 10, 0, Math.PI * 2); ctx.fill(); },
    onion(ctx) {
      sphere(ctx, 64, 62, 26, "#fff3bf", "#ffe8cc", "#fab005", "#f08c00");
      ctx.strokeStyle = "rgba(255,255,255,.4)";
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(64, 36);
      ctx.quadraticCurveTo(50, 58, 64, 78);
      ctx.quadraticCurveTo(78, 58, 64, 36);
      ctx.stroke();
    },
    mushroom(ctx) {
      cx(ctx);
      const cap = ctx.createRadialGradient(52, 38, 4, 64, 42, 28);
      cap.addColorStop(0, "#f3d9fa");
      cap.addColorStop(1, "#9c36b5");
      ctx.fillStyle = cap;
      ctx.beginPath();
      ctx.ellipse(64, 42, 30, 20, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#7b2a8a";
      ctx.lineWidth = 2;
      ctx.stroke();
      roundRect(ctx, 52, 42, 24, 36, 6);
      ctx.fillStyle = "#ffe8cc";
      ctx.fill();
      ctx.strokeStyle = "#fab005";
      ctx.lineWidth = 1.5;
      ctx.stroke();
    },
    eggplant(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 28, 64, 98);
      g.addColorStop(0, "#7950f2");
      g.addColorStop(1, "#3b2d7a");
      shadow(ctx, () => { ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(64, 58, 20, 34, 0, 0, Math.PI * 2); ctx.fill(); });
      ctx.strokeStyle = "#2b1d5c";
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.fillStyle = "#40c057";
      ctx.beginPath();
      ctx.ellipse(64, 26, 8, 5, 0, 0, Math.PI * 2);
      ctx.fill();
      gloss(ctx, 56, 40, 8, 16, 0.25);
    },
    chocolate(ctx) {
      cx(ctx);
      shadow(ctx, () => { roundRect(ctx, 26, 42, 76, 44, 6); ctx.fillStyle = "#5c4033"; ctx.fill(); });
      ctx.strokeStyle = "#3d2314";
      ctx.lineWidth = 2;
      ctx.stroke();
      [[34, 50], [56, 50], [78, 50]].forEach(([x, y]) => {
        roundRect(ctx, x, y, 18, 14, 3);
        ctx.fillStyle = "#862e2e";
        ctx.fill();
      });
    },
    bread(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 36, 64, 88);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      shadow(ctx, () => { roundRect(ctx, 20, 44, 88, 40, 18); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#d9480f";
      ctx.lineWidth = 2;
      ctx.stroke();
      gloss(ctx, 64, 50, 28, 10, 0.35);
    },
    pea(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 28, 64, 98);
      g.addColorStop(0, "#69db7c");
      g.addColorStop(1, "#2f9e44");
      shadow(ctx, () => { ctx.fillStyle = g; ctx.beginPath(); ctx.ellipse(64, 58, 22, 28, 0, 0, Math.PI * 2); ctx.fill(); });
      ctx.strokeStyle = "#1b6b3a";
      ctx.lineWidth = 2;
      ctx.stroke();
      [[52, 52], [76, 56], [58, 70]].forEach(([x, y]) => {
        sphere(ctx, x, y, 6, "#b2f2bb", "#69db7c", "#40c057", "#2f9e44");
      });
    },
  };

  const dish = {
    "d-tomato-egg"(ctx) {
      drawPlate(ctx, 64, 78, 40, 16);
      sphere(ctx, 44, 58, 14, "#ff8787", "#e03131", "#c92a2a", "#a61e1e");
      const eg = ctx.createRadialGradient(72, 52, 2, 78, 56, 16);
      eg.addColorStop(0, "#fff9db");
      eg.addColorStop(1, "#fab005");
      ctx.fillStyle = eg;
      ctx.beginPath();
      ctx.ellipse(78, 56, 18, 14, 0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#40c057";
      ctx.beginPath();
      ctx.moveTo(28, 82);
      ctx.quadraticCurveTo(64, 72, 100, 82);
      ctx.lineWidth = 4;
      ctx.strokeStyle = "#40c057";
      ctx.stroke();
    },
    "d-fried-rice"(ctx) {
      drawPlate(ctx, 64, 78, 40, 16);
      for (let i = 0; i < 22; i++) {
        const px = 32 + (i * 19) % 64;
        const py = 52 + (i * 11) % 24;
        const colors = ["#ffe066", "#ff8787", "#40c057", "#f8f9fa"];
        ctx.fillStyle = colors[i % colors.length];
        ctx.beginPath();
        ctx.arc(px, py, 3 + (i % 2), 0, Math.PI * 2);
        ctx.fill();
      }
    },
    "d-miso"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(255,216,168,.85)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 28, 18, 0, 0, Math.PI * 2);
      ctx.fill();
      roundRect(ctx, 38, 48, 16, 14, 3);
      ctx.fillStyle = "#fff9db";
      ctx.fill();
      roundRect(ctx, 74, 50, 20, 8, 2);
      ctx.fillStyle = "#2b8a3e";
      ctx.fill();
    },
    "d-mapo"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      [[42, 54], [74, 54]].forEach(([x, y]) => { roundRect(ctx, x, y, 16, 16, 4); ctx.fillStyle = "#fff9db"; ctx.fill(); });
      ctx.fillStyle = "rgba(134,46,46,.75)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 24, 14, 0, 0, Math.PI * 2);
      ctx.fill();
    },
    "d-ribs"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      [32, 54, 76].forEach((x, i) => {
        const g = ctx.createLinearGradient(x, 48, x, 72);
        g.addColorStop(0, "#862e2e");
        g.addColorStop(1, "#5c1111");
        roundRect(ctx, x, 48 - i, 14, 26 + i * 2, 5);
        ctx.fillStyle = g;
        ctx.fill();
      });
    },
    "d-pancake"(ctx) {
      const g = ctx.createRadialGradient(64, 48, 8, 64, 52, 36);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.ellipse(64, 52, 38, 30, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#d9480f";
      ctx.lineWidth = 2.5;
      ctx.stroke();
      sphere(ctx, 48, 48, 8, "#ff8787", "#e03131", "#c92a2a", "#a61e1e");
      sphere(ctx, 80, 52, 8, "#ff8787", "#e03131", "#c92a2a", "#a61e1e");
    },
    "d-curry"(ctx) {
      drawPlate(ctx, 40, 78, 22, 10);
      ctx.fillStyle = "#fff";
      ctx.beginPath();
      ctx.ellipse(40, 78, 22, 10, 0, 0, Math.PI * 2);
      ctx.fill();
      const g = ctx.createRadialGradient(88, 52, 4, 88, 56, 28);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.ellipse(88, 56, 28, 24, 0, 0, Math.PI * 2);
      ctx.fill();
      roundRect(ctx, 82, 52, 10, 10, 2);
      ctx.fillStyle = "#ff922b";
      ctx.fill();
    },
    "d-pasta"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.strokeStyle = "#fab005";
      ctx.lineWidth = 4;
      cx(ctx);
      ctx.beginPath();
      ctx.moveTo(28, 54);
      ctx.bezierCurveTo(64, 38, 96, 50, 100, 58);
      ctx.stroke();
      ctx.fillStyle = "rgba(224,49,49,.7)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 20, 12, 0, 0, Math.PI * 2);
      ctx.fill();
    },
    "d-sushi"(ctx) {
      roundRect(ctx, 22, 48, 84, 32, 8);
      ctx.fillStyle = "#fff";
      ctx.fill();
      roundRect(ctx, 22, 40, 84, 14, 6);
      ctx.fillStyle = "#212529";
      ctx.fill();
      sphere(ctx, 38, 62, 6, "#ffc9c9", "#ff8787", "#fa5252", "#e03131");
      roundRect(ctx, 58, 56, 16, 14, 3);
      ctx.fillStyle = "#40c057";
      ctx.fill();
    },
    "d-veg"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      [[38, 58], [64, 52], [90, 58]].forEach(([x, y], i) => {
        ctx.fillStyle = i === 1 ? "#69db7c" : "#40c057";
        ctx.beginPath();
        ctx.moveTo(x, y + 18);
        ctx.lineTo(x - 8, y - 8);
        ctx.lineTo(x + 8, y - 8);
        ctx.closePath();
        ctx.fill();
      });
    },
    "d-noodle"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(255,216,168,.55)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 26, 14, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#495057";
      ctx.lineWidth = 3;
      cx(ctx);
      ctx.beginPath();
      ctx.moveTo(28, 52);
      ctx.bezierCurveTo(64, 42, 96, 54, 100, 58);
      ctx.stroke();
      ctx.strokeStyle = "#40c057";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(32, 58);
      ctx.bezierCurveTo(64, 50, 92, 58, 96, 62);
      ctx.stroke();
    },
    "d-crepe"(ctx) {
      const g = ctx.createRadialGradient(64, 48, 8, 64, 52, 40);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.ellipse(64, 52, 42, 28, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,255,255,.45)";
      ctx.beginPath();
      ctx.moveTo(28, 54);
      ctx.quadraticCurveTo(64, 38, 100, 54);
      ctx.fill();
      sphere(ctx, 50, 50, 6, "#ff8787", "#e03131", "#c92a2a", "#a61e1e");
    },
    "d-borscht"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(134,46,140,.78)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 28, 18, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#ff8787";
      ctx.fillRect(38, 52, 8, 8);
      ctx.fillStyle = "#fff";
      ctx.fillRect(72, 54, 12, 6);
    },
    "d-tart"(ctx) {
      ctx.fillStyle = "#e67700";
      ctx.beginPath();
      ctx.moveTo(28, 88);
      ctx.quadraticCurveTo(64, 28, 100, 88);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "#ffe066";
      ctx.beginPath();
      ctx.ellipse(64, 58, 20, 14, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(134,46,46,.35)";
      ctx.beginPath();
      ctx.arc(64, 58, 6, 0, Math.PI * 2);
      ctx.fill();
    },
    "d-spring-roll"(ctx) {
      const g = ctx.createLinearGradient(28, 52, 100, 52);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      roundRect(ctx, 24, 52, 80, 24, 12);
      ctx.fillStyle = g;
      ctx.fill();
      roundRect(ctx, 30, 56, 68, 16, 8);
      ctx.fillStyle = "rgba(64,192,87,.55)";
      ctx.fill();
    },
    "d-steam-egg"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(255,224,102,.88)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 30, 20, 0, 0, Math.PI * 2);
      ctx.fill();
      gloss(ctx, 58, 50, 14, 10, 0.35);
    },
    "d-scallion-noodle"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.strokeStyle = "#495057";
      ctx.lineWidth = 3;
      cx(ctx);
      ctx.beginPath();
      ctx.moveTo(26, 54);
      ctx.bezierCurveTo(64, 42, 98, 52, 102, 58);
      ctx.stroke();
      ctx.strokeStyle = "#40c057";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(30, 60);
      ctx.bezierCurveTo(64, 50, 94, 60, 98, 64);
      ctx.stroke();
    },
    "d-hot-sour"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(255,216,168,.8)";
      ctx.beginPath();
      ctx.ellipse(64, 58, 28, 16, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#e599f7";
      ctx.fillRect(36, 52, 10, 10);
      ctx.fillStyle = "#fff9db";
      ctx.fillRect(74, 54, 12, 8);
    },
    "d-garlic-bread"(ctx) {
      const g = ctx.createLinearGradient(64, 44, 64, 88);
      g.addColorStop(0, "#ffe066");
      g.addColorStop(1, "#e67700");
      roundRect(ctx, 20, 48, 88, 36, 14);
      ctx.fillStyle = g;
      ctx.fill();
      [[32, 64], [64, 64], [88, 64]].forEach(([x]) => {
        ctx.fillStyle = "#fff";
        ctx.beginPath();
        ctx.arc(x, 64, 3, 0, Math.PI * 2);
        ctx.fill();
      });
    },
    "d-fish-eggplant"(ctx) {
      drawPlate(ctx, 64, 80, 38, 14);
      ctx.fillStyle = "rgba(95,61,196,.85)";
      ctx.beginPath();
      ctx.ellipse(48, 58, 14, 22, -0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(80, 58, 12, 18, 0.15, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#862e2e";
      ctx.lineWidth = 2.5;
      cx(ctx);
      ctx.beginPath();
      ctx.moveTo(24, 62);
      ctx.quadraticCurveTo(64, 48, 104, 62);
      ctx.stroke();
    },
    "d-chocolate-muffin"(ctx) {
      ctx.fillStyle = "#5c4033";
      ctx.beginPath();
      ctx.moveTo(28, 88);
      ctx.quadraticCurveTo(64, 24, 100, 88);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "rgba(134,46,46,.5)";
      ctx.beginPath();
      ctx.ellipse(64, 52, 18, 10, 0, 0, Math.PI * 2);
      ctx.fill();
      sphere(ctx, 52, 48, 4, "#ffe066", "#fab005", "#f08c00", "#e67700");
      sphere(ctx, 76, 50, 3, "#ffe066", "#fab005", "#f08c00", "#e67700");
    },
    "d-fruit-cup"(ctx) {
      ctx.fillStyle = "#fff";
      ctx.beginPath();
      ctx.ellipse(64, 78, 32, 14, 0, 0, Math.PI * 2);
      ctx.fill();
      sphere(ctx, 44, 56, 10, "#ff8787", "#e03131", "#c92a2a", "#a61e1e");
      sphere(ctx, 64, 52, 9, "#fff3bf", "#ffe066", "#fab005", "#f08c00");
      sphere(ctx, 82, 56, 8, "#ffc9c9", "#ff8787", "#fa5252", "#e03131");
    },
  };

  const tool = {
    knife(ctx) {
      cx(ctx);
      const blade = ctx.createLinearGradient(70, 40, 118, 52);
      blade.addColorStop(0, "#f1f3f5");
      blade.addColorStop(1, "#adb5bd");
      ctx.fillStyle = blade;
      ctx.beginPath();
      ctx.moveTo(68, 48);
      ctx.lineTo(118, 44);
      ctx.lineTo(118, 56);
      ctx.lineTo(68, 52);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = "#868e96";
      roundRect(ctx, 44, 44, 26, 12, 3);
      ctx.fill();
      ctx.fillStyle = "#495057";
      roundRect(ctx, 14, 46, 32, 8, 2);
      ctx.fill();
      gloss(ctx, 90, 48, 12, 4, 0.5);
    },
    "cutting-board"(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(16, 24, 112, 88);
      g.addColorStop(0, "#d4a574");
      g.addColorStop(0.5, "#c4956a");
      g.addColorStop(1, "#a0714f");
      shadow(ctx, () => { roundRect(ctx, 12, 28, 104, 56, 8); ctx.fillStyle = g; ctx.fill(); });
      ctx.strokeStyle = "#8b5e3c";
      ctx.lineWidth = 2.5;
      ctx.stroke();
      ctx.fillStyle = "rgba(139,94,60,.25)";
      ctx.beginPath();
      ctx.ellipse(24, 78, 6, 4, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.ellipse(104, 78, 6, 4, 0, 0, Math.PI * 2);
      ctx.fill();
    },
    wok(ctx) {
      cx(ctx);
      const outer = ctx.createRadialGradient(64, 40, 8, 64, 52, 52);
      outer.addColorStop(0, "#868e96");
      outer.addColorStop(0.6, "#495057");
      outer.addColorStop(1, "#212529");
      ctx.fillStyle = outer;
      ctx.beginPath();
      ctx.ellipse(64, 56, 52, 36, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#141922";
      ctx.beginPath();
      ctx.ellipse(64, 50, 40, 26, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#868e96";
      roundRect(ctx, 4, 50, 14, 10, 3);
      ctx.fill();
      gloss(ctx, 48, 38, 20, 10, 0.2);
    },
    pot(ctx) {
      cx(ctx);
      const g = ctx.createLinearGradient(64, 28, 64, 96);
      g.addColorStop(0, "#868e96");
      g.addColorStop(1, "#343a40");
      shadow(ctx, () => { roundRect(ctx, 28, 36, 72, 56, 10); ctx.fillStyle = g; ctx.fill(); });
      ctx.fillStyle = "#212529";
      ctx.beginPath();
      ctx.ellipse(64, 36, 36, 12, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#868e96";
      roundRect(ctx, 8, 44, 12, 18, 4);
      ctx.fill();
      roundRect(ctx, 108, 44, 12, 18, 4);
      ctx.fill();
    },
    "frying-pan"(ctx) {
      cx(ctx);
      ctx.fillStyle = "#495057";
      ctx.beginPath();
      ctx.ellipse(52, 56, 38, 28, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "#212529";
      ctx.beginPath();
      ctx.ellipse(52, 52, 28, 18, 0, 0, Math.PI * 2);
      ctx.fill();
      roundRect(ctx, 88, 52, 28, 10, 4);
      ctx.fillStyle = "#868e96";
      ctx.fill();
    },
    oven(ctx) {
      cx(ctx);
      shadow(ctx, () => { roundRect(ctx, 20, 20, 88, 88, 8); ctx.fillStyle = "#495057"; ctx.fill(); });
      roundRect(ctx, 28, 32, 72, 48, 4);
      ctx.fillStyle = "#141922";
      ctx.fill();
      ctx.fillStyle = "#fab005";
      ctx.beginPath();
      ctx.arc(40, 96, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.beginPath();
      ctx.arc(88, 96, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = "rgba(255,212,59,.15)";
      roundRect(ctx, 32, 36, 64, 40, 3);
      ctx.fill();
    },
    plate(ctx) {
      drawPlate(ctx, 64, 64, 46, 32);
    },
  };

  function paintFallback(ctx, id) {
    cx(ctx);
    sphere(ctx, 64, 64, 28, "#dee2e6", "#ced4da", "#adb5bd", "#868e96");
    ctx.fillStyle = "#495057";
    ctx.font = "bold 22px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(String(id).slice(0, 1).toUpperCase(), 64, 66);
  }

  function paint(ctx, kind, id, size = S) {
    ctx.clearRect(0, 0, size, size);
    ctx.save();
    const scale = size / S;
    if (scale !== 1) ctx.scale(scale, scale);
    const map = kind === "food" ? food : kind === "dish" ? dish : tool;
    const fn = map[id];
    if (fn) fn(ctx);
    else paintFallback(ctx, id);
    ctx.restore();
  }

  function svgDefs() {
    return `<defs>
      <radialGradient id="ka-shine" cx="30%" cy="25%"><stop offset="0%" stop-color="#fff" stop-opacity=".65"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/></radialGradient>
      <filter id="ka-soft" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-opacity=".18"/></filter>
    </defs>`;
  }

  function svgPlate(content, vb = "0 0 128 128") {
    return `<svg viewBox="${vb}" xmlns="http://www.w3.org/2000/svg">${svgDefs()}
      <ellipse cx="64" cy="72" rx="44" ry="18" fill="#f1f3f5" stroke="#ced4da" stroke-width="2.5" filter="url(#ka-soft)"/>
      <ellipse cx="64" cy="68" rx="32" ry="12" fill="url(#ka-shine)"/>
      ${content}
    </svg>`;
  }

  function chopColor(id) {
    return CHOP_COLORS[id] || CHOP_COLORS.default;
  }

  return {
    S,
    paint,
    paintFood: (ctx, id, size) => paint(ctx, "food", id, size),
    paintDish: (ctx, id, size) => paint(ctx, "dish", id, size),
    paintTool: (ctx, id, size) => paint(ctx, "tool", id, size),
    svgPlate,
    svgDefs,
    chopColor,
  };
})();

window.StageFx = (() => {
  let canvas, ctx, particles = [], raf = null, running = false;

  function resize() {
    if (!canvas) return;
    const rect = canvas.parentElement.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = rect.width * dpr;
    canvas.height = rect.height * dpr;
    canvas.style.width = rect.width + "px";
    canvas.style.height = rect.height + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function attach(el) {
    canvas = el;
    ctx = canvas.getContext("2d");
    resize();
    window.addEventListener("resize", resize);
  }

  function spawn(p) {
    particles.push(p);
    if (!running) {
      running = true;
      raf = requestAnimationFrame(loop);
    }
  }

  function burst(clientX, clientY, color, n = 14) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = clientX - rect.left;
    const y = clientY - rect.top;
    for (let i = 0; i < n; i++) {
      const a = (Math.PI * 2 * i) / n + Math.random() * 0.4;
      const sp = 2 + Math.random() * 4;
      spawn({
        type: "crumb",
        x, y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 2,
        life: 1,
        decay: 0.018 + Math.random() * 0.02,
        size: 3 + Math.random() * 5,
        color: color || "#c4956a",
        rot: Math.random() * Math.PI,
        vr: (Math.random() - 0.5) * 0.3,
      });
    }
  }

  function steam(clientX, clientY, intensity = 1) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = clientX - rect.left + (Math.random() - 0.5) * 30;
    const y = clientY - rect.top;
    for (let i = 0; i < Math.ceil(intensity * 2); i++) {
      spawn({
        type: "steam",
        x, y,
        vx: (Math.random() - 0.5) * 0.6,
        vy: -1.2 - Math.random() * 1.5,
        life: 1,
        decay: 0.012,
        size: 8 + Math.random() * 14,
        color: "rgba(255,255,255,.55)",
      });
    }
  }

  function spark(clientX, clientY) {
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const x = clientX - rect.left;
    const y = clientY - rect.top;
    for (let i = 0; i < 6; i++) {
      spawn({
        type: "spark",
        x, y,
        vx: (Math.random() - 0.5) * 3,
        vy: -2 - Math.random() * 3,
        life: 1,
        decay: 0.04,
        size: 2 + Math.random() * 3,
        color: "#ffd43b",
      });
    }
  }

  function loop() {
    if (!ctx || !canvas) return;
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    ctx.clearRect(0, 0, w, h);
    particles = particles.filter((p) => p.life > 0);
    for (const p of particles) {
      p.x += p.vx;
      p.y += p.vy;
      p.vy += p.type === "crumb" ? 0.18 : p.type === "steam" ? -0.02 : 0.05;
      p.life -= p.decay;
      if (p.type === "crumb") {
        p.vx *= 0.96;
        ctx.save();
        ctx.translate(p.x, p.y);
        ctx.rotate(p.rot + (p.vr || 0));
        ctx.globalAlpha = p.life;
        ctx.fillStyle = p.color;
        ctx.fillRect(-p.size / 2, -p.size / 2, p.size, p.size * 0.7);
        ctx.restore();
      } else if (p.type === "steam") {
        ctx.globalAlpha = p.life * 0.5;
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size * p.life, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1;
      } else {
        ctx.globalAlpha = p.life;
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
        ctx.fill();
        ctx.globalAlpha = 1;
      }
    }
    if (particles.length) raf = requestAnimationFrame(loop);
    else running = false;
  }

  function clear() {
    particles = [];
    if (ctx && canvas) ctx.clearRect(0, 0, canvas.clientWidth, canvas.clientHeight);
    if (raf) cancelAnimationFrame(raf);
    running = false;
  }

  return { attach, resize, burst, steam, spark, clear };
})();
