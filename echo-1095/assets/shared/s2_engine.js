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

  // v6.0: Full-Bleed Cinematic Dawn Day Transition Card (zero abrupt jump cuts!)
  function addDayTransition(tl, opts) {
    const cardEl = getEl(opts.cardSel);
    const camEl = opts.camSel ? getEl(opts.camSel) : null;
    const at = opts.at;
    const hold = opts.hold || 2.1;

    if (cardEl) {
      tl.fromTo(cardEl, { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.55, ease: "power2.inOut", immediateRender: false }, at);
    }
    if (camEl) {
      tl.to(camEl, { autoAlpha: 0, duration: 0.35, ease: "power2.in" }, at + 0.18);
    }
    addSfxCue(tl, "day-chime", at + 0.35, 1.2);
    if (typeof opts.onMid === "function") {
      tl.to({ _dm: 0 }, { _dm: 1, duration: 0.04, onUpdate: function () { if (this.progress() >= 0.5) opts.onMid(); } }, at + 0.65);
    }
    const outAt = at + 0.55 + hold;
    if (camEl) {
      tl.to(camEl, { autoAlpha: 1, duration: 0.45, ease: "power2.out" }, outAt);
    }
    if (cardEl) {
      tl.to(cardEl, { autoAlpha: 0, duration: 0.65, ease: "power2.inOut" }, outAt + 0.08);
    }
    return outAt + 0.78;
  }

  // v6.0: Smooth Windows Desktop App Switcher (Claude Workbench <-> Standalone 企联 Enterprise IM Window!)
  function switchDesktopApp(tl, opts) {
    const claudeEl = getEl(opts.claudeSel);
    const imEl = getEl(opts.imSel);
    const tbClaude = getEl(opts.tbClaudeSel);
    const tbIm = getEl(opts.tbImSel);
    const toIm = opts.to === "im";
    const at = opts.at;

    if (toIm) {
      if (claudeEl) tl.to(claudeEl, { autoAlpha: 0, scale: 0.985, duration: 0.34, ease: "power2.in" }, at);
      if (imEl) tl.fromTo(imEl, { autoAlpha: 0, scale: 0.985 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "power3.out", immediateRender: false }, at + 0.14);
    } else {
      if (imEl) tl.to(imEl, { autoAlpha: 0, scale: 0.985, duration: 0.34, ease: "power2.in" }, at);
      if (claudeEl) tl.fromTo(claudeEl, { autoAlpha: 0, scale: 0.985 }, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "power3.out", immediateRender: false }, at + 0.14);
    }
    tl.to({ _sw: 0 }, {
      _sw: 1, duration: 0.04,
      onUpdate: function () {
        if (this.progress() < 0.5) return;
        if (tbClaude) tbClaude.className = toIm ? "tb-icon" : "tb-icon active";
        if (tbIm) tbIm.className = toIm ? "tb-icon tb-im-wrap active" : "tb-icon tb-im-wrap";
      },
    }, at + 0.14);
    return at + 0.62;
  }

  // v6.0: 1ms Transient Oscilloscope Forensic Scan (S2E2 — exposes 4.2ms mechanical contact bounce + 99.8% load!)
  function addBounceOscilloscope(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const scanEl = getEl(opts.scanEl);
    const badgeEl = getEl(opts.badgeEl);
    const calloutEl = getEl(opts.calloutEl);
    const loadPath = getEl(opts.loadPathEl);
    const loadPct = getEl(opts.loadPctEl);

    if (scanEl) {
      gsap.set(scanEl, { attr: { x1: 72, x2: 72 }, opacity: 0.95 });
      tl.to(scanEl, { attr: { x1: 960, x2: 960 }, duration: dur, ease: "none" }, start);
    }
    if (calloutEl) {
      gsap.set(calloutEl, { opacity: 0, scale: 0.92, transformOrigin: "center center" });
      tl.to(calloutEl, { opacity: 1, scale: 1, duration: 0.42, ease: "power3.out" }, start + dur * 0.56);
    }
    if (loadPath) {
      const plen = opts.loadLen || 840;
      gsap.set(loadPath, { strokeDasharray: plen, strokeDashoffset: plen });
      tl.to(loadPath, { strokeDashoffset: 0, duration: dur * 0.85, ease: "power2.inOut" }, start + 0.12);
    }
    if (loadPct) {
      let lastK = -1;
      tl.to({ _lp: 0 }, {
        _lp: 1, duration: dur * 0.85, ease: "power2.out",
        onUpdate: function () {
          const k = Math.round(this.progress() * 40);
          if (k === lastK) return;
          lastK = k;
          const v = (54.2 + this.progress() * 45.6).toFixed(1);
          loadPct.textContent = `${v}% 满载`;
        },
      }, start + 0.12);
    }
    if (badgeEl) {
      tl.to({ _ob: 0 }, {
        _ob: 1, duration: 0.08,
        onUpdate: function () {
          if (this.progress() >= 0.5) {
            badgeEl.textContent = "4.2ms 机械触点回弹 · 非进水拉弧 ⚠";
            badgeEl.className = "s2-deck-badge danger";
          }
        },
      }, start + dur * 0.82);
    }
    return start + dur;
  }

  // v6.0: Season-1 Ink-Materialization Callback — Live Blue-Black Fountain Pen Drawing Key + 7-4-9 on Page 88 (S2E3!)
  function addPage88KeyDraw(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const keyPaths = Array.from(document.querySelectorAll(opts.keyPathSel || ".p88-key-stroke"));
    const codeEl = getEl(opts.codeEl);
    const noteEl = getEl(opts.noteEl);

    addSfxCue(tl, "ink-pen", start + 0.15, 1.8);
    keyPaths.forEach((p, idx) => {
      const len = Number(p.getAttribute("data-len") || 160);
      gsap.set(p, { strokeDasharray: len, strokeDashoffset: len, opacity: 1 });
      tl.to(p, { strokeDashoffset: 0, duration: dur * 0.42, ease: "power2.inOut" }, start + idx * 0.24);
    });
    if (codeEl) {
      gsap.set(codeEl, { opacity: 0, y: 4 });
      tl.to(codeEl, { opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }, start + dur * 0.48);
    }
    if (noteEl) {
      gsap.set(noteEl, { opacity: 0, y: 6 });
      tl.to(noteEl, { opacity: 1, y: 0, duration: 0.65, ease: "power2.out" }, start + dur * 0.68);
    }
    return start + dur;
  }

  // v6.0: B3 3D Cutaway Coupled Thermal Deadlock (Phase A: 184s @ 125°C; Phase B: Collapse to 41s @ 85°C YJ-2604-B!)
  function addThermalDeadlock(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const tempEl = getEl(opts.tempEl);
    const secEl = getEl(opts.secEl);
    const busPathEl = getEl(opts.busPathEl);
    const badgeEl = getEl(opts.badgeEl);
    const targetSec = opts.targetSec !== undefined ? opts.targetSec : 184;
    const startSec = opts.startSec !== undefined ? opts.startSec : 0;
    const startDeg = opts.startDeg !== undefined ? opts.startDeg : 42;
    const targetDeg = opts.targetDeg !== undefined ? opts.targetDeg : 115;
    const collapseMode = Boolean(opts.collapseMode);

    if (busPathEl && !collapseMode) {
      gsap.set(busPathEl, { strokeDasharray: 620, strokeDashoffset: 620 });
      tl.to(busPathEl, { strokeDashoffset: 0, duration: dur * 0.62, ease: "power2.inOut" }, start + 0.12);
    }
    let lastK = -1;
    tl.to({ _td: 0 }, {
      _td: 1, duration: dur, ease: collapseMode ? "power3.inOut" : "none",
      onUpdate: function () {
        const pr = this.progress();
        const k = Math.round(pr * 48);
        if (k === lastK) return;
        lastK = k;
        const sec = Math.round(startSec + (targetSec - startSec) * pr);
        const deg = Math.round(startDeg + (targetDeg - startDeg) * pr);
        if (secEl) secEl.textContent = `${sec} 秒`;
        if (tempEl) tempEl.textContent = `${deg}°C`;
      },
    }, start);
    if (badgeEl && opts.endBadge) {
      tl.to({ _tb: 0 }, {
        _tb: 1, duration: 0.06,
        onUpdate: function () {
          if (this.progress() >= 0.5) {
            badgeEl.textContent = opts.endBadge;
            badgeEl.className = "s2-deck-badge danger";
          }
        },
      }, start + dur * 0.84);
    }
    return start + dur;
  }

  // v6.0: Golden Causal Rewrite Ripple (S2E5 — physical padlock slam instantaneously rewrites 2029!)
  function addCausalRipple(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 2.8;
    const rings = Array.from(document.querySelectorAll(opts.ringSel || ".causal-ripple-ring"));
    const statusEl = getEl(opts.statusEl);
    const subEl = getEl(opts.subEl);

    rings.forEach((r, idx) => {
      gsap.set(r, { attr: { r: 22 }, opacity: 0 });
      tl.to(r, { opacity: 0.9, duration: 0.18, ease: "power2.out" }, start + idx * 0.34);
      const endOp = idx === rings.length - 1 ? 0.35 : 0;
      const endR = idx === rings.length - 1 ? 132 : 260;
      tl.to(r, { attr: { r: endR }, opacity: endOp, duration: 1.55, ease: "power2.out" }, start + idx * 0.34 + 0.08);
    });
    if (statusEl) {
      tl.to({ _cr: 0 }, {
        _cr: 1, duration: 0.08,
        onUpdate: function () {
          if (this.progress() >= 0.5) {
            statusEl.textContent = opts.newStatus || "2029.05.19 · 全站运行正常 · 危局归零 ✓";
            statusEl.style.color = "#4ade80";
          }
        },
      }, start + dur * 0.52);
    }
    if (subEl && opts.newSub) {
      tl.to({ _cs: 0 }, {
        _cs: 1, duration: 0.08,
        onUpdate: function () {
          if (this.progress() >= 0.5) subEl.textContent = opts.newSub;
        },
      }, start + dur * 0.56);
    }
    return start + dur;
  }

  // ==================== v7.0 HIGH-TECH REUSABLE VISUAL MODULES (M1 - M4 + PC WECHAT + 7Z UNLOCK) ====================

  // Live Desk Lighting Backdrop Switcher (BG-01 .. BG-06 smooth color-temp crossfade)
  function switchBgLighting(tl, opts) {
    const fromEl = getEl(opts.fromSel);
    const toEl = getEl(opts.toSel);
    const at = opts.at;
    const dur = opts.dur || 1.1;
    if (toEl) {
      tl.fromTo(toEl, { opacity: 0 }, { opacity: opts.toOpacity !== undefined ? opts.toOpacity : 1, duration: dur, ease: "power2.inOut", immediateRender: false }, at);
    }
    if (fromEl) {
      tl.to(fromEl, { opacity: 0, duration: dur, ease: "power2.inOut" }, at);
    }
    return at + dur;
  }

  // Module M1: Same-Angle Locked Image Sequence Evolution (crossfade / clip-path wipe / rapid flash + micro parallax + blur focus)
  function addImageSequence(tl, opts) {
    const stageEl = getEl(opts.stageSel);
    const frameSels = opts.frameSels || [];
    const captionSels = opts.captionSels || [];
    const frameDurs = opts.frameDurs || [];
    const defaultDur = opts.frameDur || 2.8;
    const xfade = opts.crossfade !== undefined ? opts.crossfade : 0.55;
    const mode = opts.mode || "crossfade"; // "crossfade" | "wipe" | "flash"
    const parallax = opts.parallax !== undefined ? opts.parallax : 0.045;
    const at = opts.at;
    const fadeIn = opts.fadeIn !== undefined ? opts.fadeIn : 0.45;
    const fadeOut = opts.fadeOut !== undefined ? opts.fadeOut : 0.5;
    const keepOpen = Boolean(opts.keepOpen);

    const frames = frameSels.map(getEl).filter(Boolean);
    const caps = captionSels.map(getEl);

    if (stageEl) {
      tl.fromTo(stageEl, { autoAlpha: 0 }, { autoAlpha: 1, duration: fadeIn, ease: "power2.out", immediateRender: false }, at);
    }

    let cur = at + (mode === "flash" ? 0.05 : fadeIn * 0.35);
    for (let i = 0; i < frames.length; i++) {
      const f = frames[i];
      const fDur = Number(frameDurs[i] !== undefined ? frameDurs[i] : defaultDur);
      const cap = caps[i] || null;
      const dxStart = i % 2 === 0 ? -12 : 12;
      const dxEnd = i % 2 === 0 ? 12 : -12;
      const sStart = 1.02;
      const sEnd = 1.02 + parallax;

      if (mode === "flash") {
        addSfxCue(tl, "shutter-flash", cur, 0.14);
        tl.fromTo(
          f,
          { opacity: 0, scale: 1.06 },
          { opacity: 1, scale: 1.01, duration: 0.12, ease: "power2.out", immediateRender: false },
          cur
        );
        if (i < frames.length - 1) {
          tl.to(f, { opacity: 0, duration: 0.1, ease: "power2.in" }, cur + Math.max(0.16, fDur - 0.1));
        }
        cur += fDur;
      } else if (mode === "wipe" && i > 0) {
        tl.fromTo(
          f,
          { opacity: 1, clipPath: "inset(0 100% 0 0)", scale: sStart },
          { clipPath: "inset(0 0% 0 0)", duration: xfade, ease: "power2.inOut", immediateRender: false },
          cur
        );
        tl.to(f, { scale: sEnd, duration: fDur + xfade, ease: "none" }, cur);
        if (cap) {
          tl.fromTo(cap, { autoAlpha: 0, y: 12 }, { autoAlpha: 1, y: 0, duration: 0.42, ease: "power3.out", immediateRender: false }, cur + 0.15);
          if (i < frames.length - 1) {
            tl.to(cap, { autoAlpha: 0, y: -8, duration: 0.32, ease: "power2.inOut" }, cur + fDur - 0.18);
          }
        }
        cur += fDur;
      } else {
        const enterDur = i === 0 ? Math.min(0.42, xfade) : xfade;
        tl.fromTo(
          f,
          { opacity: i === 0 ? 1 : 0, scale: sStart, x: dxStart },
          { opacity: 1, duration: enterDur, ease: "power2.inOut", immediateRender: false },
          cur
        );
        tl.fromTo(
          f,
          { scale: sStart, x: dxStart },
          { scale: sEnd, x: dxEnd, duration: fDur + xfade, ease: "none", immediateRender: false },
          cur
        );
        if (cap) {
          tl.fromTo(cap, { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: 0.42, ease: "power3.out", immediateRender: false }, cur + 0.16);
          if (i < frames.length - 1) {
            tl.to(cap, { autoAlpha: 0, y: -8, duration: 0.32, ease: "power2.inOut" }, cur + fDur - 0.22);
          }
        }
        if (i < frames.length - 1) {
          tl.to(f, { opacity: 0, duration: xfade, ease: "power2.inOut" }, cur + fDur);
        }
        cur += fDur;
      }
    }

    if (opts.onEndCapHide && caps[frames.length - 1]) {
      tl.to(caps[frames.length - 1], { autoAlpha: 0, duration: 0.32 }, cur - 0.15);
    }

    if (stageEl && !keepOpen) {
      tl.to(stageEl, { autoAlpha: 0, duration: fadeOut, ease: "power2.inOut" }, cur);
      return cur + fadeOut;
    }
    return cur;
  }

  // Module M2: Isometric Route Map + Deterministic SVG stroke-dashoffset Route Drawing + Waypoint Pulse Rings
  function addIsometricRouteMap(tl, opts) {
    const start = opts.start;
    const routes = opts.routes || []; // [{ pathSel, len, delay, dur }]
    const waypoints = opts.waypoints || []; // [{ elSel, pulseSel, delay }]
    let maxEnd = start;

    for (let i = 0; i < routes.length; i++) {
      const r = routes[i];
      const pEl = getEl(r.pathSel);
      const len = Number(r.len || (pEl && pEl.dataset ? pEl.dataset.len : 480) || 480);
      const t0 = start + (r.delay || 0);
      const dur = r.dur || 2.0;
      if (pEl) {
        gsap.set(pEl, { strokeDasharray: len, strokeDashoffset: len });
        tl.to(pEl, { strokeDashoffset: 0, duration: dur, ease: "power2.inOut" }, t0);
      }
      if (t0 + dur > maxEnd) maxEnd = t0 + dur;
    }

    for (let i = 0; i < waypoints.length; i++) {
      const wp = waypoints[i];
      const el = getEl(wp.elSel);
      const pulse = getEl(wp.pulseSel);
      const t0 = start + (wp.delay || 0);
      if (el) {
        tl.fromTo(el, { autoAlpha: 0, scale: 0.85 }, { autoAlpha: 1, scale: 1, duration: 0.38, ease: "power3.out", immediateRender: false }, t0);
      }
      if (pulse) {
        tl.fromTo(pulse, { attr: { r: 8 }, opacity: 0.9 }, { attr: { r: 26 }, opacity: 0, duration: 1.15, ease: "power2.out", immediateRender: false }, t0 + 0.06);
      }
      if (t0 + 0.6 > maxEnd) maxEnd = t0 + 0.6;
    }
    return maxEnd;
  }

  // Module M3: 2.5D UI Sandwich Compositor (Base Nano-3 Plate + Mid Crisp HTML/SVG or Vector Ink + Top Glare/Hand + Rack-Focus)
  function addUiSandwich(tl, opts) {
    const start = opts.start;
    const container = getEl(opts.containerSel);
    const midEl = getEl(opts.midSel);
    const inkSels = opts.inkPathSels || [];
    const focusShifts = opts.focusShifts || []; // [{ elSel, fromBlur, toBlur, delay, dur }]
    let maxEnd = start;

    if (container) {
      tl.fromTo(container, { autoAlpha: 0 }, { autoAlpha: 1, duration: opts.fadeIn || 0.45, ease: "power2.out", immediateRender: false }, start);
    }
    if (midEl && opts.revealMid) {
      const mAt = start + (opts.midDelay || 0.35);
      tl.fromTo(midEl, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false }, mAt);
      if (mAt + 0.5 > maxEnd) maxEnd = mAt + 0.5;
    }
    if (inkSels.length) {
      addSfxCue(tl, "ink-pen", start + (opts.inkDelay || 0.25), opts.inkDur || 1.8);
      for (let i = 0; i < inkSels.length; i++) {
        const item = inkSels[i];
        const sel = typeof item === "string" ? item : item.sel;
        const pEl = getEl(sel);
        const len = typeof item === "object" && item.len ? item.len : 180;
        const d0 = start + (opts.inkDelay || 0.25) + i * (opts.inkStagger || 0.28);
        const dDur = typeof item === "object" && item.dur ? item.dur : 0.95;
        if (pEl) {
          gsap.set(pEl, { strokeDasharray: len, strokeDashoffset: len, opacity: 1 });
          tl.to(pEl, { strokeDashoffset: 0, duration: dDur, ease: "power2.inOut" }, d0);
        }
        if (d0 + dDur > maxEnd) maxEnd = d0 + dDur;
      }
    }
    for (let i = 0; i < focusShifts.length; i++) {
      const fs = focusShifts[i];
      const fEl = getEl(fs.elSel);
      const t0 = start + (fs.delay || 0);
      const d = fs.dur || 1.2;
      if (fEl) {
        tl.fromTo(
          fEl,
          { filter: `blur(${fs.fromBlur || 0}px)` },
          { filter: `blur(${fs.toBlur || 0}px)`, duration: d, ease: "power2.inOut", immediateRender: false },
          t0
        );
      }
      if (t0 + d > maxEnd) maxEnd = t0 + d;
    }
    return maxEnd;
  }

  // Module M4a: Forensic Laser Wipe Comparison & Target Lock HUD (for Ep5 core matching / general comparisons)
  function addForensicWipeHud(tl, opts) {
    const start = opts.start;
    const dur = opts.dur || 3.4;
    const topLayer = getEl(opts.topLayerSel);
    const barEl = getEl(opts.barSel);
    const targets = (opts.targetSels || []).map(getEl).filter(Boolean);
    const verdictEl = getEl(opts.verdictSel);

    let lastK = -1;
    tl.to(
      { _fw: 0 },
      {
        _fw: 1,
        duration: dur,
        ease: "power1.inOut",
        onUpdate: function () {
          const pr = this.progress();
          const k = Math.round(pr * 72);
          if (k === lastK) return;
          lastK = k;
          // Sweep left->right->center smoothly
          const pct = pr < 0.65 ? (pr / 0.65) * 92 + 4 : 96 - ((pr - 0.65) / 0.35) * 46;
          if (topLayer) topLayer.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
          if (barEl) barEl.style.left = `${pct.toFixed(1)}%`;
        },
      },
      start
    );

    for (let i = 0; i < targets.length; i++) {
      const tAt = start + dur * (0.14 + (i / Math.max(1, targets.length)) * 0.62);
      tl.fromTo(targets[i], { autoAlpha: 0, scale: 1.45 }, { autoAlpha: 1, scale: 1, duration: 0.24, ease: "power3.out", immediateRender: false }, tAt);
    }
    if (verdictEl) {
      tl.fromTo(verdictEl, { autoAlpha: 0, y: 8 }, { autoAlpha: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false }, start + dur * 0.85);
    }
    return start + dur;
  }

  // Module M4b: Photo-Anchored Node Graph (Graph + Micro-Photo Evidence Fusion, zero dry PPT boxes!)
  function addPhotoNodeGraph(tl, opts) {
    const start = opts.start;
    const nodes = (opts.nodeSels || []).map(getEl).filter(Boolean);
    const links = opts.links || []; // [{ sel, len, delay, dur }]
    const verdict = getEl(opts.verdictSel);
    let maxEnd = start;

    for (let i = 0; i < nodes.length; i++) {
      const t0 = start + i * (opts.stagger || 0.52);
      tl.fromTo(nodes[i], { autoAlpha: 0, y: 14, scale: 0.96 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.46, ease: "power3.out", immediateRender: false }, t0);
      if (t0 + 0.46 > maxEnd) maxEnd = t0 + 0.46;
    }
    for (let i = 0; i < links.length; i++) {
      const l = links[i];
      const pEl = getEl(l.sel);
      const len = Number(l.len || 180);
      const t0 = start + (l.delay !== undefined ? l.delay : 0.35 + i * 0.5);
      const dur = l.dur || 0.55;
      if (pEl) {
        gsap.set(pEl, { strokeDasharray: len, strokeDashoffset: len });
        tl.to(pEl, { strokeDashoffset: 0, duration: dur, ease: "power2.inOut" }, t0);
      }
      if (t0 + dur > maxEnd) maxEnd = t0 + dur;
    }
    if (verdict) {
      const vAt = maxEnd + 0.18;
      tl.fromTo(verdict, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: 0.45, ease: "power3.out", immediateRender: false }, vAt);
      maxEnd = vAt + 0.45;
    }
    return maxEnd;
  }

  // Desktop 7z Archive Password Typing & Unlock Progress Bar (deterministic, non-chat)
  function addPasswordUnlock(tl, opts) {
    const start = opts.start;
    const pwd = String(opts.password || "13805177942");
    const modalEl = getEl(opts.modalSel);
    const inputEl = getEl(opts.inputSel);
    const barEl = getEl(opts.barSel);
    const statusEl = getEl(opts.statusSel);
    const typeDur = opts.typeDur || 1.65;
    const unpackDur = opts.unpackDur || 1.15;

    if (modalEl) {
      tl.fromTo(modalEl, { autoAlpha: 0, scale: 0.96, y: 10 }, { autoAlpha: 1, scale: 1, y: 0, duration: 0.36, ease: "power3.out", immediateRender: false }, start);
    }
    const typeStart = start + 0.42;
    addSfxCue(tl, "shutter-flash", typeStart, 0.08);
    let lastN = -1;
    tl.to(
      { _pw: 0 },
      {
        _pw: 1,
        duration: typeDur,
        ease: "none",
        onUpdate: function () {
          const n = Math.min(pwd.length, Math.floor(this.progress() * (pwd.length + 0.25)));
          if (n === lastN) return;
          lastN = n;
          if (inputEl) inputEl.textContent = pwd.slice(0, n);
        },
      },
      typeStart
    );
    const unpackStart = typeStart + typeDur + 0.26;
    if (barEl) {
      tl.fromTo(barEl, { width: "0%" }, { width: "100%", duration: unpackDur, ease: "power2.inOut", immediateRender: false }, unpackStart);
    }
    if (statusEl) {
      tl.to(
        { _st: 0 },
        {
          _st: 1,
          duration: 0.06,
          onUpdate: function () {
            if (this.progress() >= 0.5) {
              statusEl.textContent = opts.verifiedText || "校验通过 · 已解压 2 份归档文件 ✓";
              statusEl.className = "s2-unlock-status ok";
            }
          },
        },
        unpackStart + unpackDur * 0.92
      );
    }
    addSfxCue(tl, "zip-unlock", unpackStart + unpackDur * 0.92, 0.42);
    const doneAt = unpackStart + unpackDur + 0.55;
    if (modalEl && opts.autoClose !== false) {
      tl.to(modalEl, { autoAlpha: 0, scale: 0.97, duration: 0.32, ease: "power2.in" }, doneAt);
      return doneAt + 0.36;
    }
    return doneAt;
  }

  // WeChat PC Merged-Forward Chat History Independent Sub-Window (silky spring open + sequential group reveals)
  function addWxForwardModal(tl, opts) {
    const start = opts.start;
    const modalEl = getEl(opts.modalSel);
    const itemSels = opts.itemSels || [];
    const stagger = opts.stagger || 1.15;
    const holdAfter = opts.holdAfter !== undefined ? opts.holdAfter : 2.2;
    const closeAfter = opts.closeAfter !== false;

    if (modalEl) {
      tl.fromTo(
        modalEl,
        { autoAlpha: 0, scale: 0.94, y: 18 },
        { autoAlpha: 1, scale: 1, y: 0, duration: 0.42, ease: "power3.out", immediateRender: false },
        start
      );
    }
    let t = start + 0.48;
    for (let i = 0; i < itemSels.length; i++) {
      const it = getEl(itemSels[i]);
      if (it) {
        tl.fromTo(it, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: 0.34, ease: "power2.out", immediateRender: false }, t);
      }
      t += stagger;
    }
    const endHold = t + holdAfter;
    if (modalEl && closeAfter) {
      tl.to(modalEl, { autoAlpha: 0, scale: 0.96, y: 10, duration: 0.34, ease: "power2.in" }, endHold);
      return endHold + 0.38;
    }
    return endHold;
  }

  // Seek-Safe Deterministic Phone Viewport Auto-Scroll + Timed Manual Scroll-Back to Anchor Bubble!
  function addEchoScrollBack(tl, opts) {
    const vp = getEl(opts.vpSel);
    const anchorSel = opts.anchorSel;
    const scrollBackStart = opts.scrollBackStart;
    const scrollBackDur = opts.scrollBackDur || 1.6;
    const offsetPad = opts.offsetPad !== undefined ? opts.offsetPad : 165;
    const fallbackDelta = opts.fallbackDelta !== undefined ? opts.fallbackDelta : 340;
    const prevOnUp = tl.eventCallback("onUpdate");

    tl.eventCallback("onUpdate", function () {
      if (typeof prevOnUp === "function") prevOnUp.apply(this, arguments);
      if (!vp || vp.scrollHeight === undefined) return;
      const curT = tl.time ? tl.time() : 0;
      const maxScroll = Math.max(0, vp.scrollHeight - vp.clientHeight);
      if (curT < scrollBackStart) {
        if (Math.abs(vp.scrollTop - maxScroll) > 0.5) vp.scrollTop = maxScroll;
      } else {
        const anchorEl = getEl(anchorSel);
        const anchorTop = anchorEl && anchorEl.offsetTop !== undefined ? Math.max(0, anchorEl.offsetTop - offsetPad) : Math.max(0, maxScroll - fallbackDelta);
        const targetTop = Math.min(maxScroll, anchorTop);
        const u = Math.max(0, Math.min(1, (curT - scrollBackStart) / scrollBackDur));
        const ease = u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u);
        const desired = maxScroll + (targetTop - maxScroll) * ease;
        if (Math.abs(vp.scrollTop - desired) > 0.5) vp.scrollTop = desired;
      }
    });
  }

  window.S2 = {
    switchPhone,
    addOpeningPrologue,
    addClosingEndCard,
    addDayTransition,
    switchDesktopApp,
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
    addBounceOscilloscope,
    addPage88KeyDraw,
    addThermalDeadlock,
    addCausalRipple,
    // v7.0 High-Tech Modules
    switchBgLighting,
    addImageSequence,
    addIsometricRouteMap,
    addUiSandwich,
    addForensicWipeHud,
    addPhotoNodeGraph,
    addPasswordUnlock,
    addWxForwardModal,
    addEchoScrollBack,
  };
})();
