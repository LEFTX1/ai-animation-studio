(function () {
  if (window.S2) return;

  function getEl(elOrSel) {
    if (!elOrSel) return null;
    if (typeof elOrSel === "string") {
      return elOrSel.startsWith("#") ? document.getElementById(elOrSel.slice(1)) : document.querySelector(elOrSel);
    }
    return elOrSel;
  }

  // Smoothly cross-swap left-pane cracked old phone (+1095d) <-> intact 2026 reality phone
  function switchPhone(tl, opts) {
    const oldEl = getEl(opts.oldSel);
    const newEl = getEl(opts.newSel);
    const tagEl = getEl(opts.tagSel);
    const toReal = opts.to === "real26";
    const at = opts.at;
    const dur = opts.dur || 0.46;

    if (toReal) {
      tl.to(oldEl, { autoAlpha: 0, x: -24, scale: 0.96, duration: dur * 0.65, ease: "power2.in" }, at);
      tl.fromTo(
        newEl,
        { autoAlpha: 0, x: 24, scale: 0.97 },
        { autoAlpha: 1, x: 0, scale: 1, duration: dur * 0.8, ease: "power2.out", immediateRender: false },
        at + dur * 0.28
      );
    } else {
      tl.to(newEl, { autoAlpha: 0, x: 24, scale: 0.96, duration: dur * 0.65, ease: "power2.in" }, at);
      tl.fromTo(
        oldEl,
        { autoAlpha: 0, x: -24, scale: 0.97 },
        { autoAlpha: 1, x: 0, scale: 1, duration: dur * 0.8, ease: "power2.out", immediateRender: false },
        at + dur * 0.28
      );
    }

    if (tagEl && opts.tagText) {
      tl.to(
        { _t: 0 },
        {
          _t: 1,
          duration: 0.05,
          onUpdate: function () {
            if (this.progress() >= 0.5) {
              tagEl.textContent = opts.tagText;
              tagEl.className = "phone-mode-tag " + (opts.tagClass || (toReal ? "real26" : ""));
            }
          },
        },
        at + dur * 0.35
      );
    }
    return at + dur;
  }

  // Smooth episode opening black-breath prologue (0.25s pure black -> 0.85s fade-rise)
  function addOpeningPrologue(tl, opts) {
    const curtain = getEl(opts.curtainSel);
    const proEl = getEl(opts.prologueSel);
    const s1 = getEl(opts.s1Sel);
    const s2 = getEl(opts.s2Sel);
    const s1Hold = opts.s1Hold || 3.4;
    const s2Hold = opts.s2Hold || 3.4;
    const camEl = opts.camSel ? getEl(opts.camSel) : null;

    if (camEl) gsap.set(camEl, { autoAlpha: 0 });
    if (curtain) gsap.set(curtain, { autoAlpha: 1 });
    if (proEl) gsap.set(proEl, { autoAlpha: 1 });
    if (s1) gsap.set(s1, { opacity: 0, y: 14 });
    if (s2) gsap.set(s2, { opacity: 0, y: 14 });

    let t = 0.25;
    if (curtain) tl.to(curtain, { autoAlpha: 0, duration: 0.72, ease: "power2.out" }, t);
    if (s1) tl.to(s1, { opacity: 1, y: 0, duration: 0.85, ease: "power2.out" }, t);
    t += 0.85 + s1Hold;
    if (s1) tl.to(s1, { opacity: 0, y: -10, duration: 0.55, ease: "power2.inOut" }, t);
    if (s2) tl.to(s2, { opacity: 1, y: 0, duration: 0.65, ease: "power2.out" }, t + 0.35);
    t += 0.35 + 0.65 + s2Hold;
    if (camEl && !opts.keepCamHidden) {
      tl.to(camEl, { autoAlpha: 1, duration: 0.45, ease: "power2.out" }, t + 0.15);
    }
    if (proEl) tl.to(proEl, { autoAlpha: 0, duration: 0.72, ease: "power2.inOut" }, t);
    return t + 0.55;
  }

  // Smooth episode closing end-card + 0.9s fade-to-black + 0.5s pure black silence breath!
  function addClosingEndCard(tl, opts) {
    const card = getEl(opts.cardSel);
    const curtain = getEl(opts.curtainSel);
    const at = opts.at;
    const hold = opts.hold || 3.5;
    const hideSels = opts.hideSels || [];

    for (let i = 0; i < hideSels.length; i++) {
      const hEl = getEl(hideSels[i]);
      if (hEl) tl.to(hEl, { autoAlpha: 0, duration: 0.55, ease: "power2.inOut" }, at);
    }
    if (card) {
      tl.to(card, { autoAlpha: 1, duration: 0.9, ease: "power2.out" }, at);
    }
    const fadeStart = at + 0.9 + hold;
    if (curtain) {
      tl.to(curtain, { autoAlpha: 1, duration: 0.9, ease: "power2.inOut" }, fadeStart);
    } else if (card) {
      tl.to(card, { autoAlpha: 0, duration: 0.9, ease: "power2.inOut" }, fadeStart);
    }
    // 0.5s pure black silence breath after curtain reaches 1.0
    const endT = Number((fadeStart + 0.9 + 0.5).toFixed(2));
    tl.to({ _tail: 0 }, { _tail: 1, duration: 0.5, ease: "none" }, fadeStart + 0.9);
    return endT;
  }

  // Voice-Synced Pure-SVG Waveform + Caption Cue (extractable by inspect_ep.cjs as VOICE event!)
  // Automatically animates <rect class="vw-bar"> children inside waveSel cleanly in sync with exact wav dur!
  function addVoiceCue(tl, opts) {
    const start = opts.start;
    const dur = Number(opts.dur || 6.0);
    const voiceId = opts.id;
    const waveEl = getEl(opts.waveEl);
    const boxEl = getEl(opts.boxEl);
    const textEl = getEl(opts.textEl);
    const caption = opts.text || "";
    const keepVisible = Boolean(opts.keepVisible);
    const hideAfter = opts.hideAfter !== undefined ? opts.hideAfter : 0.45;
    const maxH = opts.maxBarH || 40;
    const minH = opts.minBarH || 5;
    const midY = opts.midY || 24;

    // SILKY v5.0: Pre-swap caption text cleanly while box is still invisible (opacity=0),
    // then animate smoothly with power3.out slide+scale (ZERO height pop / ZERO stutter!)
    const preSwapAt = Math.max(0, start - 0.34);
    if (textEl && caption) {
      tl.to(
        { _sw: 0 },
        {
          _sw: 1,
          duration: 0.04,
          onUpdate: function () {
            if (this.progress() >= 0.5 && textEl.textContent !== caption) {
              textEl.textContent = caption;
            }
          },
        },
        preSwapAt
      );
    }

    if (boxEl && !keepVisible) {
      tl.fromTo(
        boxEl,
        { opacity: 0, y: 20, scale: 0.985 },
        { opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "power3.out", immediateRender: false },
        Math.max(0, start - 0.24)
      );
    }

    let lastStep = -1;
    tl.to(
      { _v: 0, _voiceCue: { id: voiceId, dur: dur } },
      {
        _v: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          if (textEl && caption && pr > 0.001 && textEl.textContent !== caption) {
            textEl.textContent = caption;
          }
          if (!waveEl) return;
          const step = Math.floor(pr * Math.max(24, Math.round(dur * 24)));
          if (step === lastStep) return;
          lastStep = step;

          const bars = waveEl.querySelectorAll ? waveEl.querySelectorAll("rect") : [];
          const n = bars.length;
          if (!n) return;
          const tSec = pr * dur;
          const speakingEnv = pr < 0.03 ? pr / 0.03 : pr > 0.96 ? (1 - pr) / 0.04 : 1;
          for (let i = 0; i < n; i++) {
            const centerBias = 1 - Math.abs((i - (n - 1) / 2) / Math.max(1, n / 2)) * 0.42;
            const w1 = Math.sin(tSec * 11.5 + i * 0.82);
            const w2 = Math.cos(tSec * 7.3 - i * 1.17);
            const w3 = Math.sin(tSec * 17.1 + i * 0.45);
            const syll = Math.max(0.15, 0.55 + 0.45 * Math.sin(tSec * 5.2));
            const amp = Math.max(0, Math.min(1, (0.48 + 0.28 * w1 + 0.16 * w2 + 0.08 * w3) * centerBias * syll * speakingEnv));
            const h = minH + amp * (maxH - minH);
            const y = midY - h / 2;
            bars[i].setAttribute("height", h.toFixed(1));
            bars[i].setAttribute("y", y.toFixed(1));
          }
        },
      },
      start
    );

    // Settle bars back to quiet idle after voice finishes
    if (waveEl) {
      tl.to(
        { _idle: 0 },
        {
          _idle: 1,
          duration: 0.18,
          onUpdate: function () {
            if (this.progress() < 0.5) return;
            const bars = waveEl.querySelectorAll ? waveEl.querySelectorAll("rect") : [];
            for (let i = 0; i < bars.length; i++) {
              bars[i].setAttribute("height", String(minH));
              bars[i].setAttribute("y", (midY - minH / 2).toFixed(1));
            }
          },
        },
        start + dur
      );
    }

    if (boxEl && !keepVisible) {
      tl.to(
        boxEl,
        { opacity: 0, y: -8, scale: 0.99, duration: 0.32, ease: "power2.inOut" },
        start + dur + hideAfter
      );
    }
    return start + dur + (keepVisible ? 0.24 : hideAfter + 0.36);
  }

  // Emit a custom SFX event for build_audio_ep.py ("call-ring", "call-pickup", "usb-unplug", "alarm-30s", "lock-slam")
  function addSfxCue(tl, tag, start, dur) {
    tl.to({ _sfx: 0, _sfxTag: tag }, { _sfx: 1, duration: dur || 0.4, ease: "none" }, start);
    return start + (dur || 0.4);
  }

  // Live Call Timer inside VoLTE screen or top minimized green pill
  function addLiveCallTimer(tl, opts) {
    const els = Array.isArray(opts.els) ? opts.els.map(getEl).filter(Boolean) : [getEl(opts.el)].filter(Boolean);
    const start = opts.start;
    const end = opts.end;
    const offsetSec = opts.offsetSec || 0;
    const prefix = opts.prefix || "";
    const dur = Math.max(0.2, end - start);
    let lastSec = -1;

    tl.to(
      { _ct: 0 },
      {
        _ct: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const sec = Math.floor(offsetSec + this.progress() * dur);
          if (sec === lastSec) return;
          lastSec = sec;
          const m = String(Math.floor(sec / 60)).padStart(2, "0");
          const s = String(sec % 60).padStart(2, "0");
          const txt = `${prefix}${m}:${s}`;
          for (const el of els) el.textContent = txt;
        },
      },
      start
    );
  }

  // Show Zhou Yan's unvoiced speech bubble (either inside phone call screen or face-to-face scene)
  function addZhouYanSpeech(tl, opts) {
    const box = getEl(opts.boxEl);
    const textEl = getEl(opts.textEl);
    const text = opts.text || "";
    const start = opts.start;
    const hold = opts.hold || 2.8;

    // SILKY v5.0: Pre-swap text at opacity=0 before smooth power3.out entrance
    tl.to(
      { _zy: 0 },
      {
        _zy: 1,
        duration: 0.04,
        onUpdate: function () {
          if (textEl && this.progress() >= 0.5 && textEl.textContent !== text) {
            textEl.textContent = text;
          }
        },
      },
      Math.max(0, start - 0.08)
    );
    if (box) {
      tl.fromTo(
        box,
        { opacity: 0, y: 18, scale: 0.985 },
        { opacity: 1, y: 0, scale: 1, duration: 0.38, ease: "power3.out", immediateRender: false },
        start
      );
      if (!opts.keepVisible) {
        tl.to(box, { opacity: 0, y: -8, scale: 0.99, duration: 0.3, ease: "power2.inOut" }, start + 0.38 + hold);
      }
    }
    return start + 0.38 + hold + (opts.keepVisible ? 0.14 : 0.34);
  }

  // Pure-DOM Football Live Scoreboard (S2E1: 91:55 -> 92:18 2:1 Goal!)
  function addFootballVerify(tl, opts) {
    const clockEl = getEl(opts.clockEl);
    const scoreEl = getEl(opts.scoreEl);
    const badgeEl = getEl(opts.badgeEl);
    const barEl = getEl(opts.barEl);
    const start = opts.start;
    const dur = opts.dur || 3.2;

    let lastK = -1;
    tl.to(
      { _fb: 0 },
      {
        _fb: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 46);
          if (k === lastK) return;
          lastK = k;
          // Sweep from 91:55 to 92:20 (goal hits at 92:18 -> pr ≈ 0.78)
          const secFloat = 91 * 60 + 55 + pr * 25;
          const m = Math.floor(secFloat / 60);
          const s = Math.floor(secFloat % 60);
          const scored = secFloat >= 92 * 60 + 18;
          if (clockEl) clockEl.textContent = `${m}'${String(s).padStart(2, "0")}"`;
          if (scoreEl) {
            scoreEl.textContent = scored ? "2 : 1" : "1 : 1";
            scoreEl.style.color = scored ? "#4ade80" : "#f8fafc";
          }
          if (badgeEl) {
            badgeEl.textContent = scored ? "92分18秒 绝杀命中 ✓" : "补时实时同步中…";
            badgeEl.className = scored ? "s2-deck-badge ok" : "s2-deck-badge warn";
          }
          if (barEl) {
            barEl.style.width = `${Math.min(100, Math.round(pr * 100))}%`;
          }
        },
      },
      start
    );
    return start + dur;
  }

  // Pure-DOM Race Bar Animation (S2E3: MERIDIAN -1.42s Pre-Echo vs 2026 Draft)
  function addVectorPredictionRace(tl, opts) {
    const rows = opts.rows || [];
    const start = opts.start;
    const dur = opts.dur || 3.2;
    const badgeEl = getEl(opts.badgeEl);

    let lastK = -1;
    tl.to(
      { _vr: 0 },
      {
        _vr: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 60);
          if (k === lastK) return;
          lastK = k;
          for (let i = 0; i < rows.length; i++) {
            const r = rows[i];
            const rowPr = Math.max(0, Math.min(1, (pr - i * 0.22) / 0.42));
            const cyanEl = getEl(r.cyanEl);
            const ambEl = getEl(r.amberEl);
            const hitEl = getEl(r.hitEl);
            if (cyanEl) cyanEl.style.width = `${(Math.min(1, rowPr * 1.45) * 86).toFixed(1)}%`;
            if (ambEl) ambEl.style.width = `${(Math.max(0, (rowPr - 0.38) / 0.62) * 100).toFixed(1)}%`;
            if (hitEl) hitEl.style.opacity = rowPr >= 0.85 ? "1" : "0.25";
          }
          if (badgeEl) {
            badgeEl.textContent = pr >= 0.85 ? "提前 -1.42s · 原文全命中" : "时间戳比对中…";
          }
        },
      },
      start
    );
    return start + dur;
  }

  // Pure-SVG 30-Second Fire-Alarm Countdown (S2E5)
  function addAlarmCountdown(tl, opts) {
    const numEl = getEl(opts.numEl);
    const barEl = getEl(opts.barEl);
    const statusEl = getEl(opts.statusEl);
    const start = opts.start;
    const dur = opts.dur || 10.0;
    const fromSec = opts.fromSec || 30.0;
    const toSec = opts.toSec !== undefined ? opts.toSec : 2.0;

    let lastK = -1;
    tl.to(
      { _ac: 0 },
      {
        _ac: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 80);
          if (k === lastK) return;
          lastK = k;
          const rem = fromSec - (fromSec - toSec) * pr;
          if (numEl) numEl.textContent = `${rem.toFixed(1)}s`;
          if (barEl) barEl.style.width = `${Math.max(4, (rem / fromSec) * 100).toFixed(1)}%`;
          if (statusEl) {
            statusEl.textContent = rem <= 3.5 ? "最后冲刺！准备拉下机械总闸！" : "2029 手动消防演练警报干扰生效中";
          }
        },
      },
      start
    );
    return start + dur;
  }

  // Pure-DOM S2E5 Two-Stage Cascade:
  // Stage A: Lock slams -> control cascades 100% -> 0.3% (23/24 locked) -> SUDDEN FREEZE AT 0.3% (Rollback #8 Ambush!)
  // Stage B: USB unplugged -> Rollback aborts at 94% -> 24/24 LOCKED -> 0.0% PERMANENT CLOSURE!
  function addCascadeAmbush(tl, opts) {
    const nodes = Array.from(document.querySelectorAll(opts.nodeSel || ".cascade-node"));
    const pctEl = getEl(opts.pctEl);
    const barEl = getEl(opts.barEl);
    const badgeEl = getEl(opts.badgeEl);
    const rbBarEl = getEl(opts.rbBarEl);
    const rbPctEl = getEl(opts.rbPctEl);
    const start = opts.start;
    const dur = opts.dur || 3.2;

    let lastK = -1;
    tl.to(
      { _ca: 0 },
      {
        _ca: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 64);
          if (k === lastK) return;
          lastK = k;
          const n = nodes.length;
          const lockCount = Math.min(n - 1, Math.floor(pr * n)); // Stops at 23/24! Last node triggers rollback!
          for (let i = 0; i < n; i++) {
            if (i < lockCount) {
              nodes[i].className = "cascade-node locked";
              nodes[i].textContent = "已锁";
            } else if (i === n - 1 && pr > 0.72) {
              nodes[i].className = "cascade-node";
              nodes[i].style.borderColor = "#38bdf8";
              nodes[i].style.color = "#bae6fd";
              nodes[i].textContent = "0.3%";
            } else {
              nodes[i].className = "cascade-node";
              nodes[i].textContent = `N${String(i + 1).padStart(2, "0")}`;
            }
          }
          const remPct = Math.max(0.3, 100 - pr * 99.7);
          if (pctEl) pctEl.textContent = `${remPct.toFixed(1)}%`;
          if (barEl) barEl.style.width = `${Math.max(1, remPct).toFixed(1)}%`;
          if (badgeEl) {
            badgeEl.textContent = pr > 0.78 ? "残余 0.3% · 等待归零" : "权限级联回撤中";
            badgeEl.className = "s2-deck-badge warn";
          }
          if (rbBarEl && pr > 0.75) {
            const rb = Math.min(72, Math.round(((pr - 0.75) / 0.25) * 72));
            rbBarEl.style.width = `${rb}%`;
            if (rbPctEl) rbPctEl.textContent = `${rb}%`;
          }
        },
      },
      start
    );
    return start + dur;
  }

  function addRollbackAbort(tl, opts) {
    const nodes = Array.from(document.querySelectorAll(opts.nodeSel || ".cascade-node"));
    const pctEl = getEl(opts.pctEl);
    const barEl = getEl(opts.barEl);
    const badgeEl = getEl(opts.badgeEl);
    const rbBarEl = getEl(opts.rbBarEl);
    const rbPctEl = getEl(opts.rbPctEl);
    const start = opts.start;
    const dur = opts.dur || 2.4;
    const abortText = opts.abortText || "已拔线 · 回档在 94% 永久熔断 ✓";
    const lockedBadgeText = opts.lockedBadgeText || "✓ 已断联 · 第五周目锁定";

    let lastK = -1;
    tl.to(
      { _ra: 0 },
      {
        _ra: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 48);
          if (k === lastK) return;
          lastK = k;
          const aborted = pr >= 0.58;
          if (!aborted) {
            const rb = Math.min(94, Math.round(72 + (pr / 0.58) * 22));
            if (rbBarEl) rbBarEl.style.width = `${rb}%`;
            if (rbPctEl) rbPctEl.textContent = `${rb}% · 即将清零!`;
          } else {
            if (rbBarEl) {
              rbBarEl.style.width = "0%";
            }
            if (rbPctEl) rbPctEl.textContent = abortText;
            if (pctEl) pctEl.textContent = "0.0%";
            if (barEl) barEl.style.width = "0%";
            if (badgeEl) {
              badgeEl.textContent = lockedBadgeText;
              badgeEl.className = "s2-deck-badge ok";
            }
            for (let i = 0; i < nodes.length; i++) {
              nodes[i].className = "cascade-node safe-lock";
              nodes[i].style.borderColor = "";
              nodes[i].style.color = "";
              nodes[i].textContent = "✓归零";
            }
          }
        },
      },
      start
    );
    return start + dur;
  }

  // Pure-SVG Season-1 Mirrored Thermal Degradation Curve (0% -> 42% -> 58% -> 64% -> 68.4%)
  function addDegradationReveal(tl, opts) {
    const pathEl = getEl(opts.pathEl);
    const maskEl = getEl(opts.maskEl);
    const valEl = getEl(opts.valEl);
    const start = opts.start;
    const dur = opts.dur || 2.2;
    const len = opts.pathLength || 680;
    if (pathEl) {
      gsap.set(pathEl, { strokeDasharray: len, strokeDashoffset: len });
    }
    if (maskEl) {
      tl.to(maskEl, { opacity: 0.14, duration: dur * 0.45, ease: "power2.out" }, start);
    }
    if (pathEl) {
      tl.to(pathEl, { strokeDashoffset: 0, duration: dur, ease: "power2.inOut" }, start);
    }
    if (valEl) {
      let lastK = -1;
      tl.to(
        { _dg: 0 },
        {
          _dg: 1,
          duration: dur,
          ease: "power2.out",
          onUpdate: function () {
            const k = Math.round(this.progress() * 40);
            if (k === lastK) return;
            lastK = k;
            const v = (this.progress() * 68.4).toFixed(1);
            valEl.textContent = `${v}%`;
          },
        },
        start
      );
    }
    return start + dur;
  }

  // v5.0: 3-Layer Electrical Power Interlock Simulator (S2E2 — visually proves 2 -> 0 independent cutoffs!)
  function addTopoInterlockAnim(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const countEl = getEl(opts.countEl);
    const l1El = getEl(opts.l1El);
    const l3El = getEl(opts.l3El);
    const mergeLineEl = getEl(opts.mergeLineEl);
    const warnEl = getEl(opts.warnEl);

    if (mergeLineEl) {
      gsap.set(mergeLineEl, { strokeDasharray: 280, strokeDashoffset: 280 });
      tl.to(mergeLineEl, { strokeDashoffset: 0, duration: dur * 0.48, ease: "power2.inOut" }, start + dur * 0.34);
    }
    if (warnEl) {
      gsap.set(warnEl, { opacity: 0 });
      tl.to(warnEl, { opacity: 1, duration: 0.45, ease: "power2.out" }, start + dur * 0.78);
    }
    let lastStage = -1;
    tl.to(
      { _tp: 0 },
      {
        _tp: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const st = pr < 0.28 ? 0 : pr < 0.72 ? 1 : 2;
          if (st === lastStage) return;
          lastStage = st;
          if (countEl) {
            countEl.textContent = st === 0 ? "独立断电冗余：2 道" : st === 1 ? "独立断电冗余：仅剩 1 道" : "独立断电冗余：0 道 ⚠";
          }
          if (l1El) {
            l1El.setAttribute("stroke", st >= 1 ? "#d97706" : "#16a34a");
            l1El.setAttribute("fill", st >= 1 ? "#fef3c7" : "#dcfce7");
          }
          if (l3El) {
            l3El.setAttribute("stroke", st >= 2 ? "#dc2626" : "#16a34a");
            l3El.setAttribute("fill", st >= 2 ? "#fee2e2" : "#dcfce7");
          }
        },
      },
      start
    );
    return start + dur;
  }

  // v5.0: Dark Acoustic Prosody Forensic Scanhead (S2E2 — compares 2029 σ=0.012s vs 2026 σ=0.14s)
  function addAcousticForensicScan(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.0;
    const scanEl = getEl(opts.scanEl);
    const badgeEl = getEl(opts.badgeEl);
    const markers = document.querySelectorAll(opts.markerSel || ".af-pause-mark");

    if (scanEl) {
      gsap.set(scanEl, { attr: { x1: 60, x2: 60 }, opacity: 0.95 });
      tl.to(scanEl, { attr: { x1: 980, x2: 980 }, duration: dur, ease: "none" }, start);
    }
    markers.forEach((m, idx) => {
      gsap.set(m, { opacity: 0 });
      tl.to(m, { opacity: 1, duration: 0.22, ease: "power2.out" }, start + dur * (0.2 + idx * 0.16));
    });
    if (badgeEl) {
      tl.to(
        { _af: 0 },
        {
          _af: 1,
          duration: 0.1,
          onUpdate: function () {
            if (this.progress() >= 0.5) {
              badgeEl.textContent = "停顿方差 σ=0.012s · 疑似合成模型";
              badgeEl.className = "s2-deck-badge danger";
            }
          },
        },
        start + dur * 0.88
      );
    }
    return start + dur;
  }

  // v5.0: B3 3D Cutaway Coupled FMEA Thermal Runaway & QF-00 Smoke-Exhaust Animation (S2E4)
  function addB3CutawayFMEA(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.6;
    const tempEl = getEl(opts.tempEl);
    const timeEl = getEl(opts.timeEl);
    const fanPathEl = getEl(opts.fanPathEl);
    const k0RingEl = getEl(opts.k0RingEl);

    if (fanPathEl) {
      gsap.set(fanPathEl, { strokeDasharray: 600, strokeDashoffset: 600 });
      tl.to(fanPathEl, { strokeDashoffset: 0, duration: dur * 0.6, ease: "power2.inOut" }, start + 0.15);
    }
    if (k0RingEl) {
      gsap.set(k0RingEl, { opacity: 0, scale: 0.88, transformOrigin: "center center" });
      tl.to(k0RingEl, { opacity: 1, scale: 1, duration: 0.55, ease: "power3.out" }, start + dur * 0.68);
    }
    let lastK = -1;
    tl.to(
      { _fm: 0 },
      {
        _fm: 1,
        duration: dur,
        ease: "none",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 48);
          if (k === lastK) return;
          lastK = k;
          const secs = Math.round(pr * 252); // 0:00 -> 4:12 (252s)
          const mm = Math.floor(secs / 60);
          const ss = secs % 60;
          const deg = (42 + pr * 76).toFixed(0); // 42C -> 118C
          if (timeEl) timeEl.textContent = `${mm}分${String(ss).padStart(2, "0")}秒`;
          if (tempEl) tempEl.textContent = `${deg}°C`;
        },
      },
      start
    );
    return start + dur;
  }

  window.S2 = {
    switchPhone,
    addOpeningPrologue,
    addClosingEndCard,
    addVoiceCue,
    addSfxCue,
    addLiveCallTimer,
    addZhouYanSpeech,
    addFootballVerify,
    addVectorPredictionRace,
    addAlarmCountdown,
    addCascadeAmbush,
    addRollbackAbort,
    addDegradationReveal,
    addTopoInterlockAnim,
    addAcousticForensicScan,
    addB3CutawayFMEA,
  };
})();
