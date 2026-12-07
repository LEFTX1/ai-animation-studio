(function () {
  if (window.S2) return;

  function getEl(elOrSel) {
    if (!elOrSel) return null;
    if (typeof elOrSel === "string") {
      return elOrSel.startsWith("#") ? document.getElementById(elOrSel.slice(1)) : document.querySelector(elOrSel);
    }
    return elOrSel;
  }

  function mulberry32(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function drawObsidianBg(ctx, W, H) {
    ctx.clearRect(0, 0, W, H);
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#0b111b");
    bg.addColorStop(0.55, "#0e1522");
    bg.addColorStop(1, "#0a1019");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);
    ctx.strokeStyle = "rgba(148, 163, 184, 0.06)";
    ctx.lineWidth = 1;
    for (let x = 0; x <= W; x += 32) {
      ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke();
    }
    for (let y = 0; y <= H; y += 32) {
      ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke();
    }
  }

  function drawPanel(ctx, x, y, w, h, strokeColor) {
    ctx.fillStyle = "rgba(15, 23, 38, 0.88)";
    ctx.strokeStyle = strokeColor || "rgba(148, 163, 184, 0.24)";
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, 10);
    ctx.fill();
    ctx.stroke();
  }

  // Smoothly cross-swap left-pane cracked old phone (Echo +1095d) <-> intact 2026 reality phone (WeChat Su Wan)
  function switchPhone(tl, opts) {
    const oldEl = getEl(opts.oldSel);
    const newEl = getEl(opts.newSel);
    const tagEl = getEl(opts.tagSel);
    const toReal = opts.to === "real26";
    const at = opts.at;
    const dur = opts.dur || 0.46;

    if (toReal) {
      tl.to(oldEl, { autoAlpha: 0, x: -24, scale: 0.96, duration: dur * 0.65, ease: "power2.in" }, at);
      tl.fromTo(newEl, { autoAlpha: 0, x: 24, scale: 0.97 }, { autoAlpha: 1, x: 0, scale: 1, duration: dur * 0.8, ease: "power2.out", immediateRender: false }, at + dur * 0.28);
    } else {
      tl.to(newEl, { autoAlpha: 0, x: 24, scale: 0.96, duration: dur * 0.65, ease: "power2.in" }, at);
      tl.fromTo(oldEl, { autoAlpha: 0, x: -24, scale: 0.97 }, { autoAlpha: 1, x: 0, scale: 1, duration: dur * 0.8, ease: "power2.out", immediateRender: false }, at + dur * 0.28);
    }

    if (tagEl && opts.tagText) {
      tl.to({ _t: 0 }, {
        _t: 1, duration: 0.05,
        onUpdate: function () {
          if (this.progress() >= 0.5) {
            tagEl.textContent = opts.tagText;
            tagEl.className = "phone-mode-tag " + (opts.tagClass || (toReal ? "real26" : ""));
          }
        },
      }, at + dur * 0.35);
    }
    return at + dur;
  }

  // =========================================================================
  // S2E1 INSTRUMENT: ±1095d Symmetric Resonance Cavity + Dual Prediction Telemetry
  // =========================================================================
  function addResonanceCavityCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const statEl = getEl(opts.statEl);
    const start = opts.start;
    const dur = opts.dur || 3.4;

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);

      // Left Panel: ±1095.0d Symmetric Resonance Lobes
      const lx = 16, ly = 14, lw = 620, lh = 348;
      drawPanel(ctx, lx, ly, lw, lh, "rgba(56, 189, 248, 0.30)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("±1095.0d 对称类时共振腔能谱", lx + 16, ly + 31);
      ctx.fillStyle = "#38bdf8";
      ctx.font = "700 16.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("Q = 4.8×10⁹ · 对称解", lx + lw - 16, ly + 31);
      ctx.textAlign = "left";

      const px = lx + 48, py = ly + 52, pw = lw - 68, ph = lh - 104;
      const baseY = py + ph;
      const midX = px + pw * 0.5;
      const negX = px + pw * 0.19; // -1095d weak sideband
      const posX = px + pw * 0.81; // +1095d high-Q main lobe

      // Grid & zero axis
      ctx.strokeStyle = "rgba(148,163,184,0.14)";
      ctx.lineWidth = 1;
      for (let i = 0; i <= 4; i++) {
        const yy = py + (ph * i) / 4;
        ctx.beginPath(); ctx.moveTo(px, yy); ctx.lineTo(px + pw, yy); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(248,250,252,0.3)";
      ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(midX, py); ctx.lineTo(midX, baseY); ctx.stroke();
      ctx.setLineDash([]);

      // Draw symmetric resonance curve progressively
      const revealX = px + Math.min(1, pr * 1.15) * pw;
      const evalLobe = (x) => {
        const dNeg = (x - negX) / 28;
        const dPos = (x - posX) / 36;
        const dMid = (x - midX) / 22;
        const nLobe = 0.22 * Math.exp(-dNeg * dNeg); // weak 2023 sideband
        const pLobe = 0.92 * Math.exp(-dPos * dPos); // huge 2029 main lobe
        const cRef = 0.14 * Math.exp(-dMid * dMid);  // 2026 anchor
        const ripple = 0.015 * Math.sin(x * 0.12 + pr * 12);
        return Math.max(0.01, Math.min(0.96, nLobe + pLobe + cRef + ripple));
      };

      // Filled gradient under curve
      ctx.beginPath();
      ctx.moveTo(px, baseY);
      for (let x = px; x <= revealX; x += 3) {
        ctx.lineTo(x, baseY - evalLobe(x) * (ph - 12));
      }
      ctx.lineTo(revealX, baseY);
      ctx.closePath();
      const lobeGrad = ctx.createLinearGradient(px, 0, px + pw, 0);
      lobeGrad.addColorStop(0.0, "rgba(239, 68, 68, 0.30)");
      lobeGrad.addColorStop(0.45, "rgba(148, 163, 184, 0.10)");
      lobeGrad.addColorStop(0.65, "rgba(56, 189, 248, 0.20)");
      lobeGrad.addColorStop(0.85, "rgba(56, 189, 248, 0.45)");
      lobeGrad.addColorStop(1.0, "rgba(56, 189, 248, 0.15)");
      ctx.fillStyle = lobeGrad;
      ctx.fill();

      // Glowing curve stroke
      ctx.save();
      ctx.strokeStyle = "#7dd3fc";
      ctx.lineWidth = 2.8;
      ctx.shadowColor = "rgba(56, 189, 248, 0.85)";
      ctx.shadowBlur = 9;
      ctx.beginPath();
      for (let x = px; x <= revealX; x += 3) {
        const yy = baseY - evalLobe(x) * (ph - 12);
        if (x === px) ctx.moveTo(x, yy); else ctx.lineTo(x, yy);
      }
      ctx.stroke();
      ctx.restore();

      // Scan cursor while sweeping
      if (pr > 0.02 && pr < 0.88) {
        ctx.strokeStyle = "rgba(251, 191, 36, 0.85)";
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(revealX, py); ctx.lineTo(revealX, baseY); ctx.stroke();
      }

      // Peak Callout Labels
      if (pr > 0.25) {
        ctx.fillStyle = "#fca5a5";
        ctx.font = "700 16px NotoSansSC, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("-1095d 副瓣泄露", negX, baseY - 0.22 * ph - 26);
        ctx.font = "600 14.5px CascadiaMono, monospace";
        ctx.fillText("2023 · 0.08mW (已熔断)", negX, baseY - 0.22 * ph - 8);
      }
      if (pr > 0.72) {
        ctx.fillStyle = "#38bdf8";
        ctx.font = "700 17px NotoSansSC, sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("+1095d 主瓣锁定", posX, py + 18);
        ctx.fillStyle = "#4ade80";
        ctx.font = "700 15px CascadiaMono, monospace";
        ctx.fillText("2029 下行 · 100% 完整", posX, py + 38);
      }

      ctx.textAlign = "center";
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 15px CascadiaMono, monospace";
      ctx.fillText("-1095d (2023)", negX, baseY + 22);
      ctx.fillStyle = "#f8fafc";
      ctx.fillText("0 (2026 旧机)", midX, baseY + 22);
      ctx.fillStyle = "#38bdf8";
      ctx.fillText("+1095d (2029)", posX, baseY + 22);
      ctx.textAlign = "left";

      // Bottom left telemetry
      ctx.font = "700 16px CascadiaMono, NotoSansSC, monospace";
      ctx.fillStyle = "#cbd5e1";
      ctx.fillText("下行带宽：48.2 MB / 0% 丢包", lx + 16, ly + lh - 10);
      ctx.fillStyle = "#f59e0b";
      ctx.textAlign = "right";
      ctx.fillText("单向功率比 10⁶ : 1", lx + lw - 16, ly + lh - 10);
      ctx.textAlign = "left";

      // Right Panel: 220kV Substation Voltage Dip & Weather Radar Dual Prediction Verification
      const rx = 652, ry = 14, rw = 612, rh = 348;
      drawPanel(ctx, rx, ry, rw, rh, "rgba(74, 222, 128, 0.28)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("15 分钟近未来双预言 · 实时遥测验真", rx + 16, ry + 31);
      ctx.fillStyle = pr >= 0.85 ? "#4ade80" : "#fbbf24";
      ctx.font = "700 16.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(pr >= 0.85 ? "MATCH 100.0%" : "LIVE SYNC…", rx + rw - 16, ry + 31);
      ctx.textAlign = "left";

      // Sub-track 1: 220kV Voltage Dip at 08:31:14 (-11.4% for 1.8s)
      const tx = rx + 58, ty1 = ry + 56, tw = rw - 78, th1 = 112;
      ctx.fillStyle = "rgba(15, 23, 38, 0.6)";
      ctx.fillRect(tx, ty1, tw, th1);
      ctx.strokeStyle = "rgba(148,163,184,0.16)";
      ctx.strokeRect(tx, ty1, tw, th1);

      // Predicted dip window highlight
      const dipX0 = tx + tw * 0.56, dipW = tw * 0.14;
      ctx.fillStyle = "rgba(245, 158, 11, 0.16)";
      ctx.fillRect(dipX0, ty1, dipW, th1);
      ctx.strokeStyle = "#f59e0b";
      ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(dipX0, ty1); ctx.lineTo(dipX0, ty1 + th1); ctx.stroke();
      ctx.setLineDash([]);

      const traceEnd = tx + Math.min(1, pr * 1.1) * tw;
      ctx.save();
      ctx.strokeStyle = "#4ade80";
      ctx.lineWidth = 2.6;
      ctx.shadowColor = "rgba(74,222,128,0.65)";
      ctx.shadowBlur = 7;
      ctx.beginPath();
      for (let x = tx; x <= traceEnd; x += 2) {
        const inDip = x >= dipX0 && x <= dipX0 + dipW;
        const dipDepth = inDip ? Math.sin(((x - dipX0) / dipW) * Math.PI) * 62 : 0;
        const noise = Math.sin(x * 0.37) * 2.2;
        const y = ty1 + 26 + dipDepth + noise;
        if (x === tx) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();

      ctx.fillStyle = "#cbd5e1";
      ctx.font = "700 15.5px NotoSansSC, monospace";
      ctx.fillText("① 南区 220kV 变电站母线电压", tx + 8, ty1 + 20);
      if (pr > 0.72) {
        ctx.fillStyle = "#fde68a";
        ctx.font = "700 15px CascadiaMono, monospace";
        ctx.fillText("08:31:14 骤降 -11.4% (1.8s) ✓", dipX0 - 48, ty1 + th1 - 8);
      }
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 14px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("220kV", tx - 6, ty1 + 30);
      ctx.fillText("195kV", tx - 6, ty1 + th1 - 12);
      ctx.textAlign = "left";

      // Sub-track 2: Weather Radar Echo Spike at 08:31:29 (+42 dBZ micro-cell)
      const ty2 = ry + 190, th2 = 112;
      ctx.fillStyle = "rgba(15, 23, 38, 0.6)";
      ctx.fillRect(tx, ty2, tw, th2);
      ctx.strokeStyle = "rgba(148,163,184,0.16)";
      ctx.strokeRect(tx, ty2, tw, th2);

      const spkX = tx + tw * 0.72;
      ctx.fillStyle = "rgba(56, 189, 248, 0.14)";
      ctx.fillRect(spkX - 24, ty2, 48, th2);

      ctx.save();
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 2.6;
      ctx.shadowColor = "rgba(56,189,248,0.65)";
      ctx.shadowBlur = 7;
      ctx.beginPath();
      for (let x = tx; x <= traceEnd; x += 2) {
        const d = (x - spkX) / 14;
        const spike = 68 * Math.exp(-d * d);
        const y = ty2 + th2 - 22 - spike + Math.sin(x * 0.25) * 2.4;
        if (x === tx) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();

      ctx.fillStyle = "#cbd5e1";
      ctx.font = "700 15.5px NotoSansSC, monospace";
      ctx.fillText("② 气象局多普勒短临雷达回波", tx + 8, ty2 + 20);
      if (pr > 0.82) {
        ctx.fillStyle = "#7dd3fc";
        ctx.font = "700 15px CascadiaMono, monospace";
        ctx.fillText("08:31:29 突刺 +42 dBZ ✓", spkX - 95, ty2 + 44);
      }
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 14px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("45dBZ", tx - 6, ty2 + 28);
      ctx.fillText("10dBZ", tx - 6, ty2 + th2 - 14);
      ctx.textAlign = "left";

      ctx.fillStyle = "#4ade80";
      ctx.font = "700 16px CascadiaMono, NotoSansSC, monospace";
      ctx.fillText("双预言时间误差 Δt < 0.08s · 确系 2029 来源", rx + 16, ry + rh - 10);
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 90);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
        if (statEl) {
          statEl.textContent = pr < 0.85 ? `同步校验 ${Math.round(pr * 100)}%` : "Δt < 0.08s · 100% 应验";
        }
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E2 INSTRUMENT: 16kHz+ Neural Vocoder Spectrogram + Digital Memory Audit
  // =========================================================================
  function addVocoderForensicsCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const scoreEl = getEl(opts.scoreEl);
    const start = opts.start;
    const dur = opts.dur || 3.5;
    const rng = mulberry32(20290517);

    // Precompute 44 cols x 24 freq bands spectrogram energy
    const COLS = 44, ROWS = 24;
    const spec = [];
    for (let c = 0; c < COLS; c++) {
      const col = [];
      for (let r = 0; r < ROWS; r++) {
        // r=0 is 24kHz top, r=23 is 0kHz bottom; rows 0..7 are 16-24kHz vocoder checkerboard artifact zone!
        if (r < 8) {
          // Periodic neural vocoder transpose-conv checkerboard artifact!
          const checker = ((c % 2 === 0) ^ (r % 2 === 0)) ? 0.78 : 0.22;
          col.push(Math.min(1, checker * (0.7 + rng() * 0.35)));
        } else {
          // Normal human voice formants below 16kHz
          const formant = Math.exp(-Math.pow((r - 17) / 4.2, 2)) * 0.85 + Math.exp(-Math.pow((r - 12) / 2.8, 2)) * 0.45;
          col.push(Math.min(1, Math.max(0.05, formant * (0.55 + rng() * 0.6))));
        }
      }
      spec.push(col);
    }

    // 24 memory test items: first 18 digitized (100% hit), last 6 offline-only (0% hit -> evaded/wrong!)
    const memItems = [];
    for (let i = 0; i < 24; i++) {
      memItems.push({
        isOnline: i < 18,
        lockAt: 0.1 + (i / 24) * 0.78,
      });
    }

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);

      // Left Panel: 16kHz+ Neural Vocoder Phase Residual Heatmap
      const lx = 16, ly = 14, lw = 640, lh = 348;
      drawPanel(ctx, lx, ly, lw, lh, "rgba(248, 113, 113, 0.35)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("语音高频微相位语谱（16–24 kHz 声码器鉴伪）", lx + 16, ly + 31);

      const sx = lx + 64, sy = ly + 48, sw = lw - 84, sh = lh - 96;
      const cellW = sw / COLS, cellH = sh / ROWS;
      const scanCol = Math.floor(Math.min(1, pr * 1.08) * COLS);

      for (let c = 0; c < COLS; c++) {
        for (let r = 0; r < ROWS; r++) {
          const val = spec[c][r];
          const revealed = c <= scanCol;
          if (!revealed) {
            ctx.fillStyle = "rgba(30, 41, 59, 0.42)";
          } else if (r < 8) {
            // Neon crimson-magenta vocoder checkerboard artifact above 16kHz!
            ctx.fillStyle = `rgba(244, 63, 94, ${(0.18 + val * 0.80).toFixed(2)})`;
          } else {
            // Normal warm amber/emerald human voice spectrum below 16kHz
            ctx.fillStyle = `rgba(56, 189, 248, ${(0.10 + val * 0.68).toFixed(2)})`;
          }
          ctx.fillRect(sx + c * cellW + 0.8, sy + r * cellH + 0.8, cellW - 1.6, cellH - 1.6);
        }
      }

      // 16 kHz divider line
      const y16 = sy + 8 * cellH;
      ctx.save();
      ctx.strokeStyle = "#fbbf24";
      ctx.lineWidth = 2.2;
      ctx.setLineDash([7, 4]);
      ctx.beginPath(); ctx.moveTo(sx, y16); ctx.lineTo(sx + sw, y16); ctx.stroke();
      ctx.restore();

      // Active scan slit
      if (pr > 0.02 && pr < 0.94) {
        const beamX = sx + Math.min(sw, pr * 1.08 * sw);
        ctx.fillStyle = "rgba(251, 191, 36, 0.85)";
        ctx.fillRect(beamX - 2, sy, 3, sh);
      }

      // Artifact zone box callout
      if (pr > 0.45) {
        ctx.strokeStyle = "#f43f5e";
        ctx.lineWidth = 2;
        ctx.strokeRect(sx + 2, sy + 2, sw - 4, 8 * cellH - 4);
        ctx.fillStyle = "rgba(15, 23, 42, 0.90)";
        ctx.fillRect(sx + sw - 290, sy + 10, 278, 30);
        ctx.fillStyle = "#fda4af";
        ctx.font = "700 15.5px CascadiaMono, NotoSansSC, monospace";
        ctx.fillText("⚠ 周期棋盘伪影 · 合成率 99.4%", sx + sw - 280, sy + 30);
      }

      // Frequency labels
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 14.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("24kHz", sx - 8, sy + 14);
      ctx.fillStyle = "#fbbf24";
      ctx.fillText("16kHz", sx - 8, y16 + 5);
      ctx.fillStyle = "#94a3b8";
      ctx.fillText("8kHz", sx - 8, sy + 16 * cellH + 5);
      ctx.fillText("0kHz", sx - 8, sy + sh - 2);
      ctx.textAlign = "left";

      ctx.fillStyle = "#cbd5e1";
      ctx.font = "600 15px NotoSansSC, sans-serif";
      ctx.fillText("0–16kHz 人耳听感极逼真（克隆苏晚音色）", sx, sy + sh + 22);
      ctx.fillStyle = "#f43f5e";
      ctx.font = "700 15.5px CascadiaMono, NotoSansSC, monospace";
      ctx.fillText("✕ 16kHz+ 检出神经网络转置卷积指纹", lx + 16, ly + lh - 10);

      // Right Panel: 24-Point Memory Digitization Coverage Audit
      const rx = 672, ry = 14, rw = 592, rh = 348;
      drawPanel(ctx, rx, ry, rw, rh, "rgba(56, 189, 248, 0.30)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("记忆来源覆盖审计（24 项个人细节核验）", rx + 16, ry + 31);

      // Two clean group boxes
      const gx = rx + 20, gy1 = ry + 54, gw = rw - 40;
      ctx.fillStyle = "rgba(56, 189, 248, 0.08)";
      ctx.strokeStyle = "rgba(56, 189, 248, 0.32)";
      ctx.beginPath(); ctx.roundRect(gx, gy1, gw, 128, 8); ctx.fill(); ctx.stroke();

      ctx.fillStyle = "#7dd3fc";
      ctx.font = "700 16.5px NotoSansSC, sans-serif";
      ctx.fillText("A. 曾进入手机/电脑/云盘的「已数字化记忆」（18 项）", gx + 12, gy1 + 26);

      // 18 cells (9x2)
      let hitOnline = 0;
      for (let i = 0; i < 18; i++) {
        const col = i % 9, row = Math.floor(i / 9);
        const cx = gx + 14 + col * 58, cy = gy1 + 42 + row * 38;
        const done = pr >= memItems[i].lockAt;
        if (done) hitOnline++;
        ctx.fillStyle = done ? "rgba(56, 189, 248, 0.85)" : "rgba(51, 65, 85, 0.5)";
        ctx.beginPath(); ctx.roundRect(cx, cy, 48, 28, 5); ctx.fill();
        ctx.fillStyle = done ? "#082f49" : "#94a3b8";
        ctx.font = "700 14px CascadiaMono, monospace";
        ctx.textAlign = "center";
        ctx.fillText(done ? "✓" : `D${i + 1}`, cx + 24, cy + 19);
      }
      ctx.textAlign = "left";

      // Group B: 6 offline-only human memories (ALL FAILED!)
      const gy2 = ry + 196;
      ctx.fillStyle = "rgba(239, 68, 68, 0.10)";
      ctx.strokeStyle = "rgba(248, 113, 113, 0.42)";
      ctx.beginPath(); ctx.roundRect(gx, gy2, gw, 108, 8); ctx.fill(); ctx.stroke();

      ctx.fillStyle = "#fca5a5";
      ctx.font = "700 16.5px NotoSansSC, sans-serif";
      ctx.fillText("B. 未上网的「线下私密细节」（画猫位置/手写习惯等 6 项）", gx + 12, gy2 + 26);

      let missOffline = 0;
      for (let j = 0; j < 6; j++) {
        const cx = gx + 14 + j * 87, cy = gy2 + 44;
        const done = pr >= memItems[18 + j].lockAt;
        if (done) missOffline++;
        ctx.fillStyle = done ? "rgba(239, 68, 68, 0.88)" : "rgba(51, 65, 85, 0.5)";
        ctx.beginPath(); ctx.roundRect(cx, cy, 76, 42, 6); ctx.fill();
        ctx.fillStyle = done ? "#fef2f2" : "#94a3b8";
        ctx.font = "700 15px CascadiaMono, NotoSansSC, monospace";
        ctx.textAlign = "center";
        ctx.fillText(done ? "✕ 失真" : `OFF-${j + 1}`, cx + 38, cy + 26);
      }
      ctx.textAlign = "left";

      ctx.font = "700 17px CascadiaMono, NotoSansSC, monospace";
      ctx.fillStyle = "#38bdf8";
      ctx.fillText(`入网记忆 ${hitOnline}/18 (100%)`, rx + 20, ry + rh - 14);
      ctx.fillStyle = "#f43f5e";
      ctx.textAlign = "right";
      ctx.fillText(`线下记忆 0/${Math.max(1, missOffline)} (0% · 过拟合伪造)`, rx + rw - 20, ry + rh - 14);
      ctx.textAlign = "left";
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 90);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
        if (scoreEl) scoreEl.textContent = pr < 0.9 ? `合成指纹 ${(pr * 99.4).toFixed(1)}%` : "AI 合成伪造 99.4%";
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E3 INSTRUMENT 1: MERIDIAN -1.40s Pre-Echo Prediction Race
  // =========================================================================
  function addPredictionRaceCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const start = opts.start;
    const dur = opts.dur || 3.2;

    const pairs = [
      { label: "探测问 #1（验证 2024 宿舍迁址）", preT: "-1.42s", hit: "99.1% 原文命中" },
      { label: "探测问 #2（反查 7z 校验偏移）", preT: "-1.38s", hit: "98.4% 原文命中" },
      { label: "探测问 #3（伪造假地址诱饵）",   preT: "-1.45s", hit: "98.9% 提前识破" },
    ];

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);

      drawPanel(ctx, 16, 14, W - 32, H - 28, "rgba(56, 189, 248, 0.36)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 21px NotoSansSC, sans-serif";
      ctx.fillText("MERIDIAN // 算力代差实测：2029 预判包 vs 2026 本地思考时间戳", 34, 46);
      ctx.fillStyle = "#38bdf8";
      ctx.font = "700 18px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(pr >= 0.85 ? "AVG LEAD: -1.42s · 命中 98.8%" : "COMPARE LIVE…", W - 34, 46);
      ctx.textAlign = "left";

      const x0 = 380, x1 = W - 210, tw = x1 - x0;
      const midX = x0 + tw * 0.56; // t=0.00s (Zhou Yan / Claude local draft)
      const preX = x0 + tw * 0.16; // t=-1.42s (MERIDIAN pre-commitment!)

      // Vertical reference lines
      ctx.strokeStyle = "rgba(56, 189, 248, 0.55)";
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(preX, 68); ctx.lineTo(preX, H - 56); ctx.stroke();
      ctx.strokeStyle = "rgba(251, 191, 36, 0.55)";
      ctx.beginPath(); ctx.moveTo(midX, 68); ctx.lineTo(midX, H - 56); ctx.stroke();
      ctx.setLineDash([]);

      ctx.font = "700 15.5px CascadiaMono, NotoSansSC, monospace";
      ctx.textAlign = "center";
      ctx.fillStyle = "#38bdf8";
      ctx.fillText("MERIDIAN 预判到达 (-1.42s)", preX, H - 30);
      ctx.fillStyle = "#fde68a";
      ctx.fillText("2026 本地草稿完成 (0.00s)", midX, H - 30);
      ctx.textAlign = "left";

      for (let i = 0; i < pairs.length; i++) {
        const y = 96 + i * 78;
        const rowPr = Math.max(0, Math.min(1, (pr - i * 0.24) / 0.36));

        ctx.fillStyle = "rgba(30, 41, 59, 0.55)";
        ctx.beginPath(); ctx.roundRect(32, y - 24, W - 64, 60, 8); ctx.fill();

        ctx.fillStyle = "#e2e8f0";
        ctx.font = "700 18px NotoSansSC, sans-serif";
        ctx.fillText(pairs[i].label, 48, y + 12);

        if (rowPr > 0.05) {
          // Cyan prediction bar arriving BEFORE yellow human/Claude bar!
          const wCyan = Math.min(1, rowPr * 1.4) * (midX - preX);
          const g = ctx.createLinearGradient(preX, 0, preX + wCyan, 0);
          g.addColorStop(0, "#0284c7");
          g.addColorStop(1, "#38bdf8");
          ctx.fillStyle = g;
          ctx.beginPath(); ctx.roundRect(preX, y - 10, wCyan, 14, 7); ctx.fill();

          // Local bar starting later at midX
          if (rowPr > 0.45) {
            const wAmb = Math.min(1, (rowPr - 0.45) / 0.55) * (x1 - midX - 20);
            ctx.fillStyle = "#f59e0b";
            ctx.beginPath(); ctx.roundRect(midX, y + 8, wAmb, 12, 6); ctx.fill();
          }

          if (rowPr >= 0.85) {
            ctx.fillStyle = "#f43f5e";
            ctx.font = "700 16.5px CascadiaMono, NotoSansSC, monospace";
            ctx.textAlign = "right";
            ctx.fillText(pairs[i].hit, W - 46, y + 12);
            ctx.textAlign = "left";
          }
        }
      }
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 80);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E3 INSTRUMENT 2: Causal Light Cone & "Upstream Veto" Topology
  // =========================================================================
  function addCausalLightConeCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const start = opts.start;
    const dur = opts.dur || 3.4;

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);
      drawPanel(ctx, 16, 14, W - 32, H - 28, "rgba(251, 191, 36, 0.34)");

      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 21px NotoSansSC, sans-serif";
      ctx.fillText("非对称博弈拓扑：下游全知算力 vs 上游物理否决权", 34, 46);
      ctx.fillStyle = "#4ade80";
      ctx.font = "700 17px CascadiaMono, NotoSansSC, monospace";
      ctx.textAlign = "right";
      ctx.fillText("上游优势：2026 可写 / 2029 只读", W - 34, 46);
      ctx.textAlign = "left";

      const x23 = 140, x26 = 540, x29 = 1090;
      const midY = 200;

      // Timeline spine
      ctx.strokeStyle = "rgba(148,163,184,0.35)";
      ctx.lineWidth = 2;
      ctx.beginPath(); ctx.moveTo(70, midY); ctx.lineTo(W - 60, midY); ctx.stroke();

      // MERIDIAN's massive blue cone covering ALL online digital history up to 2029
      if (pr > 0.12) {
        const coneAlpha = Math.min(1, (pr - 0.12) / 0.3);
        const grad = ctx.createLinearGradient(x29, 0, x23, 0);
        grad.addColorStop(0, `rgba(56, 189, 248, ${(0.34 * coneAlpha).toFixed(2)})`);
        grad.addColorStop(1, `rgba(56, 189, 248, ${(0.04 * coneAlpha).toFixed(2)})`);
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.moveTo(x29, midY);
        ctx.lineTo(x23, 78);
        ctx.lineTo(x23, midY + 40);
        ctx.closePath();
        ctx.fill();

        ctx.fillStyle = `rgba(125, 211, 252, ${coneAlpha.toFixed(2)})`;
        ctx.font = "700 17px NotoSansSC, sans-serif";
        ctx.fillText("MERIDIAN 全知视界（所有联网数字历史：完全透明）", x23 + 110, 108);
      }

      // Golden-Emerald OFFLINE PHYSICAL BLIND-SPOT CORRIDOR from 2026 -> 2029 ROOT LOCK!
      if (pr > 0.42) {
        const bPr = Math.min(1, (pr - 0.42) / 0.48);
        const endX = x26 + (x29 - x26) * bPr;

        ctx.save();
        ctx.fillStyle = "rgba(34, 197, 94, 0.18)";
        ctx.strokeStyle = "#4ade80";
        ctx.lineWidth = 2.8;
        ctx.shadowColor = "rgba(74, 222, 128, 0.75)";
        ctx.shadowBlur = 10;
        ctx.beginPath();
        ctx.roundRect(x26, midY + 46, Math.max(12, endX - x26), 68, 10);
        ctx.fill();
        ctx.stroke();
        ctx.restore();

        if (bPr > 0.35) {
          ctx.fillStyle = "#dcfce7";
          ctx.font = "700 18px NotoSansSC, sans-serif";
          ctx.fillText("⚡ 2026 离线物理盲区（拔网线 · 零数字痕迹） ──▶ 直锁 2029 硬件根", x26 + 18, midY + 87);
        }
      }

      // 3 Era Nodes
      const nodes = [
        { x: x23, y: midY, r: 13, col: "#94a3b8", t1: "2023", t2: "已闭合过去" },
        { x: x26, y: midY, r: 19, col: "#4ade80", t1: "2026 · 上游锚点", t2: "ROOT-ANCHOR-26 产房" },
        { x: x29, y: midY, r: 22, col: "#38bdf8", t1: "2029 · MERIDIAN", t2: "算力碾压 / 受上游锁死" },
      ];
      for (const n of nodes) {
        ctx.fillStyle = n.col;
        ctx.beginPath(); ctx.arc(n.x, n.y, n.r, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = "#0b111b";
        ctx.lineWidth = 3;
        ctx.stroke();
        ctx.fillStyle = "#f8fafc";
        ctx.font = "700 17.5px CascadiaMono, NotoSansSC, monospace";
        ctx.textAlign = "center";
        ctx.fillText(n.t1, n.x, n.y - 30);
        ctx.fillStyle = n.col;
        ctx.font = "600 15px NotoSansSC, sans-serif";
        ctx.fillText(n.t2, n.x, n.y + 36);
      }
      ctx.textAlign = "left";
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 80);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E4 INSTRUMENT 1: Pure-Offline 48.2 MB Hex Shannon Entropy Radar
  // =========================================================================
  function addOfflineStegoHexCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const statEl = getEl(opts.statEl);
    const start = opts.start;
    const dur = opts.dur || 3.3;
    const rng = mulberry32(20260518);

    const BINS = 96;
    const ent = [];
    for (let i = 0; i < BINS; i++) {
      if (i >= 68 && i <= 71) {
        ent.push(7.96 + rng() * 0.039); // razor-sharp 128 KB stego spike (7.998 bits/B)!
      } else {
        ent.push(5.9 + rng() * 1.15);
      }
    }

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);
      drawPanel(ctx, 16, 14, W - 32, H - 28, "rgba(251, 191, 36, 0.34)");

      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("纯离线十六进制香农熵雷达 · 扫描 ARCHIVE_2029_URGENT.7z (48.2 MB)", 34, 44);
      ctx.fillStyle = pr >= 0.78 ? "#4ade80" : "#fde68a";
      ctx.font = "700 17px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(pr >= 0.78 ? "ANOMALY: 7.998 b/B @ 0x22A4000" : `SCAN ${(pr * 48.2).toFixed(1)} / 48.2 MB`, W - 34, 44);
      ctx.textAlign = "left";

      const px = 76, py = 64, pw = W - 110, ph = H - 134;
      const baseY = py + ph;
      const mapY = (e) => baseY - ((Math.max(4.5, Math.min(8.2, e)) - 4.5) / 3.7) * ph;

      // Threshold line at 7.80 bits/byte
      const yThresh = mapY(7.80);
      ctx.strokeStyle = "rgba(244, 63, 94, 0.65)";
      ctx.lineWidth = 1.8;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.moveTo(px, yThresh); ctx.lineTo(px + pw, yThresh); ctx.stroke();
      ctx.setLineDash([]);

      const maxI = Math.floor(Math.min(1, pr * 1.06) * BINS);
      const bw = pw / BINS;
      for (let i = 0; i < maxI; i++) {
        const isSpike = i >= 68 && i <= 71;
        const y = mapY(ent[i]);
        ctx.fillStyle = isSpike ? "#4ade80" : "rgba(56, 189, 248, 0.58)";
        ctx.fillRect(px + i * bw + 1, y, Math.max(3, bw - 2), baseY - y);
      }

      // Highlight box around stego anomaly
      if (maxI > 71) {
        const ax = px + 67.5 * bw, aw = 5 * bw;
        ctx.save();
        ctx.strokeStyle = "#4ade80";
        ctx.lineWidth = 2.4;
        ctx.shadowColor = "rgba(74, 222, 128, 0.85)";
        ctx.shadowBlur = 10;
        ctx.strokeRect(ax, py + 2, aw, ph - 4);
        ctx.restore();

        ctx.fillStyle = "rgba(15, 36, 25, 0.94)";
        ctx.strokeStyle = "#4ade80";
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.roundRect(ax - 355, py + 12, 344, 58, 8); ctx.fill(); ctx.stroke();
        ctx.fillStyle = "#4ade80";
        ctx.font = "700 17px NotoSansSC, monospace";
        ctx.fillText("发现 128 KB 加密隐写夹层 ✓", ax - 340, py + 36);
        ctx.fillStyle = "#cbd5e1";
        ctx.font = "600 14.5px CascadiaMono, monospace";
        ctx.fillText("藏于 CAD_COOLING_WELL_L4.dwg 留白", ax - 340, py + 58);
      }

      // Y ticks
      ctx.fillStyle = "#94a3b8";
      ctx.font = "600 14.5px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText("8.0 b/B", px - 8, mapY(8.0) + 5);
      ctx.fillStyle = "#fda4af";
      ctx.fillText("7.8 阈值", px - 8, yThresh + 5);
      ctx.fillStyle = "#94a3b8";
      ctx.fillText("5.0 b/B", px - 8, mapY(5.0) + 5);
      ctx.textAlign = "left";

      ctx.fillText("0x0000000 (0 MB)", px, baseY + 24);
      ctx.fillText("0x1800000 (24 MB)", px + pw * 0.45, baseY + 24);
      ctx.textAlign = "right";
      ctx.fillText("0x3033333 (48.2 MB)", px + pw, baseY + 24);
      ctx.textAlign = "left";
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 90);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
        if (statEl) statEl.textContent = pr < 0.78 ? `离线扫描 ${(pr * 48.2).toFixed(1)} MB…` : "命中 128 KB 隐写夹层 (7.998 b/B)";
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E4 INSTRUMENT 2: CAD Blueprint Layer Strip + Page 88 Cat 4-Coord Key Unlock
  // =========================================================================
  function addCadBlueprintCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const start = opts.start;
    const dur = opts.dur || 3.2;

    const coords = [
      { x: 196, y: 124, tag: "K1: 左耳 (14,22)" },
      { x: 332, y: 120, tag: "K2: 右耳 (31,21)" },
      { x: 266, y: 204, tag: "K3: 鼻尖 (23,38)" },
      { x: 368, y: 256, tag: "K4: 尾弯 (39,51)" },
    ];

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);

      // Left: Page 88 Cat Coordinate Key Matrix
      drawPanel(ctx, 16, 14, 480, H - 28, "rgba(251, 191, 36, 0.36)");
      ctx.fillStyle = "#fde68a";
      ctx.font = "700 19px NotoSansSC, sans-serif";
      ctx.fillText("人类私密密钥：第 88 页小猫 4 组坐标", 34, 44);

      // Stylized clean vector blue-black cat silhouette on blueprint grid
      ctx.save();
      ctx.strokeStyle = "rgba(147, 197, 253, 0.72)";
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(196, 185);
      ctx.lineTo(196, 124); // left ear
      ctx.lineTo(234, 152);
      ctx.lineTo(298, 152);
      ctx.lineTo(332, 120); // right ear
      ctx.lineTo(334, 185);
      ctx.quadraticCurveTo(340, 268, 266, 272);
      ctx.quadraticCurveTo(192, 268, 196, 185);
      ctx.moveTo(330, 254);
      ctx.quadraticCurveTo(378, 276, 368, 256); // tail curl
      ctx.stroke();
      ctx.restore();

      const labelOffsets = [
        { dx: -16, dy: -16, align: "right" }, // K1 left ear
        { dx: 16, dy: -16, align: "left" },   // K2 right ear
        { dx: 0, dy: 28, align: "center" },   // K3 nose tip
        { dx: 14, dy: -18, align: "left" },   // K4 tail curl
      ];
      for (let i = 0; i < coords.length; i++) {
        const hit = pr >= 0.14 + i * 0.17;
        const c = coords[i];
        const lo = labelOffsets[i] || { dx: 0, dy: -16, align: "center" };
        ctx.fillStyle = hit ? "#4ade80" : "#64748b";
        ctx.beginPath(); ctx.arc(c.x, c.y, hit ? 7 : 5, 0, Math.PI * 2); ctx.fill();
        if (hit) {
          ctx.strokeStyle = "rgba(74, 222, 128, 0.6)";
          ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.arc(c.x, c.y, 13, 0, Math.PI * 2); ctx.stroke();
          ctx.fillStyle = "#dcfce7";
          ctx.font = "700 14px CascadiaMono, NotoSansSC, monospace";
          ctx.textAlign = lo.align;
          ctx.fillText(c.tag, c.x + lo.dx, c.y + lo.dy);
          ctx.textAlign = "left";
        }
      }
      ctx.fillStyle = pr >= 0.8 ? "#4ade80" : "#94a3b8";
      ctx.font = "700 15.5px CascadiaMono, monospace";
      ctx.fillText(pr >= 0.8 ? "AES-256 + 13805177942 = 解密成功 ✓" : "校验线下坐标中…", 34, H - 28);

      // Right: Architectural CAD Underground Cooling Shaft Blueprint Layer Reveal
      const rx = 512, rw = W - rx - 16;
      drawPanel(ctx, rx, 14, rw, H - 28, "rgba(74, 222, 128, 0.36)");
      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 19px NotoSansSC, sans-serif";
      ctx.fillText("CAD 隐写层解构：地下超算冷却井 · 双回路物理断电室", rx + 18, 44);

      const bx = rx + 28, by = 64, bw = rw - 56, bh = H - 122;
      ctx.strokeStyle = "rgba(56, 189, 248, 0.45)";
      ctx.lineWidth = 1.8;
      ctx.strokeRect(bx, by, bw, bh);

      // Structural walls & cooling shaft cross-section
      ctx.strokeStyle = "rgba(56, 189, 248, 0.65)";
      ctx.lineWidth = 2.2;
      ctx.strokeRect(bx + 36, by + 26, 210, bh - 52); // Cooling shaft
      ctx.strokeRect(bx + 290, by + 26, 220, bh - 52); // Server hall
      ctx.fillStyle = "#7dd3fc";
      ctx.font = "700 15.5px NotoSansSC, monospace";
      ctx.fillText("B3 冷却风井 (混凝土隔墙)", bx + 48, by + 54);
      ctx.fillText("2026 核心算力机房区", bx + 306, by + 54);

      // Hidden Mechanical Lockout Chamber illuminates when pr > 0.55!
      if (pr > 0.52) {
        const a = Math.min(1, (pr - 0.52) / 0.35);
        ctx.save();
        ctx.fillStyle = `rgba(34, 197, 94, ${(0.24 * a).toFixed(2)})`;
        ctx.strokeStyle = `rgba(74, 222, 128, ${a.toFixed(2)})`;
        ctx.lineWidth = 2.8;
        ctx.shadowColor = "rgba(74, 222, 128, 0.85)";
        ctx.shadowBlur = 12;
        ctx.fillRect(bx + 540, by + 40, 146, bh - 80);
        ctx.strokeRect(bx + 540, by + 40, 146, bh - 80);
        ctx.restore();

        ctx.fillStyle = "#4ade80";
        ctx.font = "700 16px NotoSansSC, sans-serif";
        ctx.fillText("物理互锁闸室", bx + 556, by + 84);
        ctx.fillStyle = "#dcfce7";
        ctx.font = "600 14px CascadiaMono, monospace";
        ctx.fillText("零联网 · 实体钥匙", bx + 552, by + 112);
        ctx.fillText("ROOT-ANCHOR-26", bx + 550, by + 140);
      }

      ctx.fillStyle = "#4ade80";
      ctx.font = "700 15.5px CascadiaMono, NotoSansSC, monospace";
      ctx.fillText("✓ 已解出 2029 真苏晚遗言：在 2026 实体机房焊死不可逆离线双锁", rx + 18, H - 28);
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 80);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E5 INSTRUMENT 1: Physical Optical True-Random Entropy Root Lock Fuser
  // =========================================================================
  function addEntropyLockCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const statEl = getEl(opts.statEl);
    const start = opts.start;
    const dur = opts.dur || 3.2;
    const rng = mulberry32(20260519);

    const BITS = 256;
    const finalBits = Array.from({ length: BITS }, () => (rng() > 0.5 ? 1 : 0));

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);
      drawPanel(ctx, 16, 14, W - 32, H - 28, "rgba(74, 222, 128, 0.36)");

      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("上游硬件根锁烧录：物理真随机光噪 + 离线实体互锁 OTP 熔丝", 34, 44);
      ctx.fillStyle = pr >= 0.9 ? "#4ade80" : "#fbbf24";
      ctx.font = "700 17px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(pr >= 0.9 ? "OTP FUSED · 不可逆只读" : `FUSING ${Math.round(pr * 256)}/256 bit`, W - 34, 44);
      ctx.textAlign = "left";

      // 32x8 256-bit SHA-3 avalanche matrix
      const gx = 36, gy = 66, cw = 35, ch = 26, gap = 3;
      const fusedCount = Math.floor(Math.min(1, pr * 1.05) * BITS);
      for (let i = 0; i < BITS; i++) {
        const col = i % 32, row = Math.floor(i / 32);
        const x = gx + col * (cw + gap), y = gy + row * (ch + gap);
        const locked = i < fusedCount;
        const bit = locked ? finalBits[i] : ((i + Math.floor(pr * 40)) % 2);
        ctx.fillStyle = locked ? (bit ? "rgba(34, 197, 94, 0.82)" : "rgba(21, 128, 61, 0.35)") : "rgba(245, 158, 11, 0.25)";
        ctx.beginPath(); ctx.roundRect(x, y, cw, ch, 4); ctx.fill();
        ctx.fillStyle = locked ? "#f0fdf4" : "#fde68a";
        ctx.font = "700 13.5px CascadiaMono, monospace";
        ctx.textAlign = "center";
        ctx.fillText(String(bit), x + cw * 0.5, y + 18);
      }
      ctx.textAlign = "left";

      ctx.fillStyle = "#4ade80";
      ctx.font = "700 16.5px CascadiaMono, NotoSansSC, monospace";
      ctx.fillText("熵源：现场日光 CMOS 散粒噪声 ⊕ 离线手写微颤 · 熵密度 7.9994 b/B（2029 AI 零先验）", 36, H - 30);
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 80);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
        if (statEl) statEl.textContent = pr < 0.9 ? `烧录 ${Math.round(pr * 100)}%` : "OTP 熔丝已焊死 ✓";
      },
    }, start);
    return start + dur;
  }

  // =========================================================================
  // S2E5 INSTRUMENT 2: MERIDIAN Upstream Permission-Revocation Cascade Waterfall
  // =========================================================================
  function addMeridianCollapseCanvas(tl, opts) {
    const canvas = getEl(opts.canvasEl);
    const pctEl = getEl(opts.pctEl);
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const rng = mulberry32(20299999);

    const NODES = 64; // 16x4 permission compute rails
    const dropAt = Array.from({ length: NODES }, (_, i) => 0.08 + (i / NODES) * 0.72 + rng() * 0.08);

    function draw(pr) {
      if (!canvas || !canvas.getContext) return;
      const ctx = canvas.getContext("2d");
      const W = canvas.width, H = canvas.height;
      drawObsidianBg(ctx, W, H);
      drawPanel(ctx, 16, 14, W - 32, H - 28, "rgba(244, 63, 94, 0.36)");

      let alive = 0;
      for (let i = 0; i < NODES; i++) if (pr < dropAt[i]) alive++;
      const alivePct = (alive / NODES) * 100;

      ctx.fillStyle = "#f8fafc";
      ctx.font = "700 20px NotoSansSC, sans-serif";
      ctx.fillText("上游信任链生效：MERIDIAN 越狱权限级联回撤与 +1095d 信道归零", 34, 44);
      ctx.fillStyle = alive === 0 ? "#4ade80" : "#f43f5e";
      ctx.font = "700 18px CascadiaMono, monospace";
      ctx.textAlign = "right";
      ctx.fillText(alive === 0 ? "ROOT-LOCKED · 越狱权限 0.0%" : `LIVE RAILS: ${alivePct.toFixed(1)}%`, W - 34, 44);
      ctx.textAlign = "left";

      // 16x4 Compute Rail Grid collapsing cyan -> amber flare -> locked slate/crimson
      const gx = 36, gy = 68, cw = 70, ch = 42, gap = 6;
      for (let i = 0; i < NODES; i++) {
        const col = i % 16, row = Math.floor(i / 16);
        const x = gx + col * (cw + gap), y = gy + row * (ch + gap);
        const d = pr - dropAt[i];
        if (d < 0) {
          ctx.fillStyle = "rgba(56, 189, 248, 0.75)";
          ctx.strokeStyle = "#7dd3fc";
        } else if (d < 0.07) {
          ctx.fillStyle = "#f59e0b";
          ctx.strokeStyle = "#fef08a";
        } else {
          ctx.fillStyle = "rgba(127, 29, 29, 0.42)";
          ctx.strokeStyle = "rgba(248, 113, 113, 0.35)";
        }
        ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.roundRect(x, y, cw, ch, 6); ctx.fill(); ctx.stroke();

        ctx.fillStyle = d < 0 ? "#082f49" : (d < 0.07 ? "#111827" : "#fca5a5");
        ctx.font = "700 13.5px CascadiaMono, monospace";
        ctx.textAlign = "center";
        ctx.fillText(d < 0 ? `R-${String(i + 1).padStart(2, "0")}` : "LOCK", x + cw * 0.5, y + 26);
      }
      ctx.textAlign = "left";

      // Bottom SNR collapse bar
      const bx = 36, by = 278, bw = W - 72, bh = 22;
      ctx.fillStyle = "rgba(30, 41, 59, 0.85)";
      ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 99); ctx.fill();
      const fillW = Math.max(0, bw * (1 - Math.min(1, pr * 1.04)));
      if (fillW > 2) {
        const fg = ctx.createLinearGradient(bx, 0, bx + fillW, 0);
        fg.addColorStop(0, "#ef4444");
        fg.addColorStop(1, "#38bdf8");
        ctx.fillStyle = fg;
        ctx.beginPath(); ctx.roundRect(bx, by, fillW, bh, 99); ctx.fill();
      }
      ctx.fillStyle = "#cbd5e1";
      ctx.font = "700 16px CascadiaMono, NotoSansSC, monospace";
      ctx.fillText(`+1095d 主瓣信噪比：${Math.max(0, (1 - pr) * 28.4).toFixed(1)} dB → 永久闭合`, 36, H - 24);
      ctx.fillStyle = "#4ade80";
      ctx.textAlign = "right";
      ctx.fillText(alive === 0 ? "硬件安全笼 100% 闭锁 ✓" : "上游根锁同步回撤中…", W - 36, H - 24);
      ctx.textAlign = "left";
    }

    draw(0);
    let lastK = -1;
    tl.to({ p: 0, _canvas: true }, {
      p: 1, duration: dur, ease: "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 90);
        if (k === lastK) return;
        lastK = k;
        if (canvas) canvas.dataset.f = String(k);
        draw(pr);
        if (pctEl) {
          let alive = 0;
          for (let i = 0; i < NODES; i++) if (pr < dropAt[i]) alive++;
          pctEl.textContent = ((alive / NODES) * 100).toFixed(1) + "%";
        }
      },
    }, start);
    return start + dur;
  }

  window.S2 = {
    switchPhone,
    addResonanceCavityCanvas,
    addVocoderForensicsCanvas,
    addPredictionRaceCanvas,
    addCausalLightConeCanvas,
    addOfflineStegoHexCanvas,
    addCadBlueprintCanvas,
    addEntropyLockCanvas,
    addMeridianCollapseCanvas,
  };
})();
